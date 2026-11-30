/** A curled cloud: each lobe is a spiral that winds inward, joined by flowing tails. */
function spiral(cx, cy, r, turns = 1.55) {
  const points = [];
  for (let i = 0; i <= 70; i++) {
    const t = i / 70;
    const angle = Math.PI + t * turns * Math.PI * 2;
    const radius = r * (1 - t * 0.78);
    points.push(`${(cx + Math.cos(angle) * radius).toFixed(1)} ${(cy + Math.sin(angle) * radius).toFixed(1)}`);
  }
  return `L${points.join(" L")}`;
}

const CLOUD = [
  `M6 118 C40 96 66 130 98 116 ${spiral(132, 98, 34)}`,
  `M98 116 C104 20 214 6 224 78 ${spiral(204, 80, 30)}`,
  `M224 78 C238 44 306 54 300 104 ${spiral(272, 102, 28)}`,
  "M300 104 C330 96 352 126 318 134 L150 134 C112 134 118 158 78 154",
  "M44 142 C76 128 96 150 132 148 M184 156 L286 156",
];

export default function Cloud({ className }) {
  return (
    <svg className={`cloud ${className}`} viewBox="0 0 360 170" aria-hidden="true">
      {CLOUD.map((d, i) => (
        <path key={i} d={d} pathLength="1" style={{ "--i": i }} />
      ))}
    </svg>
  );
}
