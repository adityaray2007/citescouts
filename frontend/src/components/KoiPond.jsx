import { useEffect, useRef } from "react";

/**
 * Koi built from characters. Each fish is a chain: the head steers and every segment follows the one
 * ahead, so the body bends through turns. The shape is then snapped to a grid and filled with
 * citation characters. Fish dart away from the pointer.
 */
const CELL = 10;
const GLYPHS = "[1]%§2*3+=x";
const SEGMENTS = 14;
// Body half-width from nose to tail, in cells; the last values open into the tail fin.
const WIDTH = [0.9, 1.9, 2.7, 3.1, 3.1, 2.8, 2.3, 1.7, 1.1, 0.7, 0.5, 1.5, 2.8, 3.6];

const COATS = [
  { base: "#c9c4bc", patch: "#d9421c", spot: "#1d1a19" }, // red and white
  { base: "#8e1420", patch: "#e0303f", spot: "#f0773f" }, // deep red
  { base: "#d99a12", patch: "#f0bd3a", spot: "#a86d00" }, // gold
  { base: "#e8e1da", patch: "#6d6466", spot: "#d9421c" }, // white and grey
];

function makeFish(i, w, h) {
  const angle = i % 2 ? Math.PI + 0.3 : -0.25;
  const x = ((i * 0.618 + 0.08) % 1) * w;
  const y = ((i * 0.414 + 0.15) % 1) * h;
  const scale = [1.15, 0.95, 0.82, 1.05, 0.72][i % 5];
  const gap = CELL * 1.75 * scale;
  return {
    angle,
    scale,
    gap,
    speed: 34 + (i % 3) * 9,
    boost: 0,
    seed: i * 53 + 7,
    coat: COATS[i % COATS.length],
    body: Array.from({ length: SEGMENTS }, (_, n) => ({
      x: x - Math.cos(angle) * gap * n,
      y: y - Math.sin(angle) * gap * n,
    })),
  };
}

const turnToward = (from, to) => Math.atan2(Math.sin(to - from), Math.cos(to - from));

export default function KoiPond({ count = 5, margin = 90 }) {
  const ref = useRef(null);

  useEffect(() => {
    const canvas = ref.current;
    const ctx = canvas.getContext("2d");
    const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    let w = 0;
    let h = 0;
    let school = [];
    const pointer = { x: -999, y: -999 };
    const ripples = [];

    const resize = () => {
      const box = canvas.getBoundingClientRect();
      if (!box.width || (box.width === w && box.height === h)) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      w = box.width;
      h = box.height;
      canvas.width = w * dpr;
      canvas.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      const total = w < 700 ? 3 : w > 1500 ? count + 2 : count;
      school = Array.from({ length: total }, (_, i) => makeFish(i, w, h));
    };

    const place = (e) => {
      const box = canvas.getBoundingClientRect();
      return { x: e.clientX - box.left, y: e.clientY - box.top };
    };
    const move = (e) => Object.assign(pointer, place(e));
    const tap = (e) => {
      const p = place(e);
      if (p.x >= 0 && p.x <= w && p.y >= 0 && p.y <= h) ripples.push({ ...p, age: 0 });
    };

    const swim = (fish, now, dt) => {
      const head = fish.body[0];
      let turn = Math.sin(now / 1700 + fish.seed) * 0.55 + Math.sin(now / 900 + fish.seed * 3) * 0.25;
      // steer back before leaving the pond
      if (head.x < margin || head.x > w - margin || head.y < margin || head.y > h - margin) {
        turn = turnToward(fish.angle, Math.atan2(h / 2 - head.y, w / 2 - head.x)) * 1.1;
      }
      const away = Math.hypot(head.x - pointer.x, head.y - pointer.y);
      if (away < 150) {
        turn = turnToward(fish.angle, Math.atan2(head.y - pointer.y, head.x - pointer.x)) * 4;
        fish.boost = 110;
      }
      fish.boost *= 0.97;
      fish.angle += turn * dt;
      const wiggle = Math.sin(now / (190 - fish.boost * 0.7) + fish.seed) * 0.42;
      const velocity = (fish.speed + fish.boost) * dt;
      head.x += Math.cos(fish.angle + wiggle) * velocity;
      head.y += Math.sin(fish.angle + wiggle) * velocity;
      for (let i = 1; i < SEGMENTS; i++) {
        const lead = fish.body[i - 1];
        const part = fish.body[i];
        const a = Math.atan2(part.y - lead.y, part.x - lead.x);
        part.x = lead.x + Math.cos(a) * fish.gap;
        part.y = lead.y + Math.sin(a) * fish.gap;
      }
    };

    const paint = (fish, now) => {
      const cells = new Map();
      const add = (x, y, color, strength) => {
        const gx = Math.floor(x / CELL);
        const gy = Math.floor(y / CELL);
        const key = `${gx},${gy}`;
        if (!cells.has(key) || cells.get(key).strength < strength) cells.set(key, { gx, gy, color, strength });
      };
      for (let i = SEGMENTS - 1; i >= 0; i--) {
        const part = fish.body[i];
        const lead = fish.body[Math.max(0, i - 1)];
        const next = fish.body[Math.min(SEGMENTS - 1, i + 1)];
        const a = Math.atan2(lead.y - next.y, lead.x - next.x) + Math.PI / 2;
        const half = WIDTH[i] * CELL * fish.scale;
        const patch = Math.sin(i * 1.15 + fish.seed) > 0.25;
        for (let along = 0; along < 1; along += 0.34) {
        for (let s = -half; s <= half; s += CELL * 0.5) {
          const px = part.x + (next.x - part.x) * along;
          const py = part.y + (next.y - part.y) * along;
          const edge = Math.abs(s) / (half || 1);
          const spot = Math.sin(i * 2.7 + (s / CELL) * 1.9 + fish.seed) > 0.78;
          const color = spot ? fish.coat.spot : patch ? fish.coat.patch : fish.coat.base;
          const tail = i > 10;
          // the tail fin is forked: leave a notch in the middle of its tip
          if (i === SEGMENTS - 1 && (edge < 0.35 || along > 0)) continue;
          add(px + Math.cos(a) * s, py + Math.sin(a) * s, color, tail ? 0.55 : edge > 0.8 ? 0.7 : 1);
        }
        }
        if (i === 1) {
          for (const side of [-1, 1]) add(part.x + Math.cos(a) * half * 0.55 * side, part.y + Math.sin(a) * half * 0.55 * side, "#0c0809", 1.1);
        }
        // side fins that paddle
        if (i === 3 || i === 4) {
          const flap = 1 + Math.sin(now / 260 + fish.seed) * 0.35;
          for (const side of [-1, 1]) {
            for (let f = 1; f <= 3; f++) {
              const reach = (half + f * CELL * 0.8 * fish.scale * flap) * side;
              const back = f * CELL * 0.6;
              add(
                part.x + Math.cos(a) * reach + Math.cos(a + Math.PI / 2) * back,
                part.y + Math.sin(a) * reach + Math.sin(a + Math.PI / 2) * back,
                fish.coat.patch,
                0.4,
              );
            }
          }
        }
      }
      for (const { gx, gy, color, strength } of cells.values()) {
        const x = gx * CELL;
        const y = gy * CELL;
        ctx.fillStyle = color;
        ctx.globalAlpha = strength * 0.9;
        ctx.fillRect(x, y, CELL - 1, CELL - 1);
        ctx.fillStyle = "#fff";
        ctx.globalAlpha = 0.8;
        ctx.fillText(GLYPHS[Math.abs(gx * 7 + gy * 13) % GLYPHS.length], x + CELL / 2, y + CELL / 2);
      }
      ctx.globalAlpha = 1;
    };

    let frame;
    let last = performance.now();
    const draw = (now) => {
      const dt = Math.min(0.05, (now - last) / 1000);
      last = now;
      ctx.clearRect(0, 0, w, h);
      ctx.font = "600 8px 'Geist Mono Variable', monospace";
      ctx.textAlign = "center";
      ctx.textBaseline = "middle";
      for (let i = ripples.length - 1; i >= 0; i--) {
        const r = ripples[i];
        r.age += dt;
        if (r.age > 1.4) {
          ripples.splice(i, 1);
          continue;
        }
        ctx.strokeStyle = "#f2ece8";
        ctx.globalAlpha = (1 - r.age / 1.4) * 0.35;
        for (const lag of [0, 0.25]) {
          ctx.beginPath();
          ctx.arc(r.x, r.y, Math.max(0, r.age - lag) * 130, 0, Math.PI * 2);
          ctx.stroke();
        }
        ctx.globalAlpha = 1;
      }
      for (const fish of school) {
        if (!still) swim(fish, now, dt);
        paint(fish, now);
      }
      if (!still) frame = requestAnimationFrame(draw);
    };

    resize();
    const watcher = new ResizeObserver(() => {
      resize();
      if (still) draw(performance.now());
    });
    watcher.observe(canvas);
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerdown", tap);
    frame = requestAnimationFrame(draw);
    return () => {
      cancelAnimationFrame(frame);
      watcher.disconnect();
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerdown", tap);
    };
  }, [count, margin]);

  return <canvas ref={ref} className="drift" aria-hidden="true" />;
}
