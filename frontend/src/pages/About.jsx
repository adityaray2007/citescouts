import { useState } from "react";
import { Link } from "react-router-dom";
import PageHeader from "../components/PageHeader.jsx";
const TEAM = [
  { name: "Aditya Ray", id: "S24CSEU1020", role: "Team leader", verb: "Leads", icon: "hub", color: "var(--bad)",
    owns: "Architecture, the full pipeline, the planner and the verifier",
    work: "Live demo, introduction, architecture and results, final review" },
  { name: "Himanshu Shekhar", id: "S24CSEU1016", verb: "Searches", icon: "lens", color: "var(--part)",
    owns: "Paper search and evidence extraction",
    work: "Methodology for search and extraction, checking quotes against their papers" },
  { name: "Prashan Mishra", id: "S24CSEU1011", verb: "Writes", icon: "pen", color: "var(--ok)",
    owns: "Report writing, claim repair and the citation parser",
    work: "Prompt sheets and presentation slides" },
  { name: "Aayushman Mathpati", id: "S24CSEU1033", verb: "Verifies", icon: "shield", color: "#7fb4e0",
    owns: "Claim checking and the Fool it page",
    work: "Verification write-up, trying tricky claims and recording failures" },
  { name: "Shantanu Kumar", id: "S24CSEU1041", verb: "Tests", icon: "flask", color: "var(--chalk)",
    owns: "Testing, the benchmark and the reflection step",
    work: "Rerunning tests and benchmark, testing write-up, screenshots" },
];

// Line drawings, one per job. Every path is drawn with pathLength 1 so it can trace itself.
const ICONS = {
  hub: ["M32 22a10 10 0 1 0 .1 0", "M32 22V10 M41 37l11 8 M23 37l-11 8", "M32 4a3 3 0 1 0 .1 0 M55 45a3 3 0 1 0 .1 0 M9 45a3 3 0 1 0 .1 0"],
  lens: ["M27 9a18 18 0 1 0 .1 0", "M40 40l16 16", "M19 23h16 M19 31h10"],
  pen: ["M12 8h30l10 10v38H12z", "M20 24h20 M20 33h24 M20 42h12", "M40 52l18-22"],
  shield: ["M32 6l22 8v16c0 14-9 23-22 28C19 53 10 44 10 30V14z", "M21 31l8 8 15-17"],
  flask: ["M24 8h16 M27 8v18L12 52q-2 5 4 5h32q6 0 4-5L37 26V8", "M19 42h26", "M28 49h.1 M37 47h.1 M32 35h.1"],
};
const SECONDS = 3.2;

/** The five jobs as a relay: the light passes along the line and lifts each person in turn. */
function WorkSplit() {
  const [turn, setTurn] = useState(0);
  const [held, setHeld] = useState(false);
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const point = (i) => ({
    onMouseEnter: () => {
      setTurn(i);
      setHeld(true);
    },
    onMouseLeave: () => setHeld(false),
    onFocus: () => {
      setTurn(i);
      setHeld(true);
    },
    onBlur: () => setHeld(false),
  });

  return (
    <section className="split" aria-labelledby="split-title">
      <h2 id="split-title">Who does what</h2>
      <ol className="relay" style={{ "--at": turn }}>
        {TEAM.map((m, i) => (
          <li key={m.id} className={i === turn ? "on" : i < turn ? "past" : ""} style={{ "--c": m.color }}>
            <button type="button" aria-label={`Highlight ${m.name}`} {...point(i)}>
              <span />
              {m.verb}
            </button>
            {i === turn && !still && (
              /* The timer ring is the clock: the light moves on when it closes. */
              <svg viewBox="0 0 40 40" aria-hidden="true">
                <circle cx="20" cy="20" r="17" pathLength="1" onAnimationEnd={() => setTurn((i + 1) % TEAM.length)}
                  style={{ animationDuration: `${SECONDS}s`, animationPlayState: held ? "paused" : "running" }} />
              </svg>
            )}
          </li>
        ))}
      </ol>
      <ul className="team">
        {TEAM.map((m, i) => (
          <li key={m.id} className={i === turn ? "on" : ""} tabIndex={0} {...point(i)} style={{ "--c": m.color, "--i": i }}>
            <svg className="job" viewBox="0 0 64 64" aria-hidden="true" key={i === turn ? "on" : "off"}>
              {ICONS[m.icon].map((d, n) => (
                <path key={d} d={d} pathLength="1" style={{ "--n": n }} />
              ))}
            </svg>
            <div className="who">
              <h3>{m.name}</h3>
              <p>{m.id}</p>
              {m.role && <p className="role">{m.role}</p>}
            </div>
            <dl>
              <dt>Owns</dt>
              <dd>{m.owns}</dd>
              <dt>Work</dt>
              <dd>{m.work}</dd>
            </dl>
          </li>
        ))}
      </ul>
    </section>
  );
}

export default function About() {
  return (
    <div className="page">
      <PageHeader title="Cite Seers">
        Team T24, problem C24. SCSE4041 Prompt Engineering mini project at Bennett University, supervised by Dr. Sonal
        Kukreja Bhardwaj.
      </PageHeader>
      <WorkSplit />
      <h2>Why this problem</h2>
      <p className="lede">
        Chatbots can write confident references that do not exist, or cite real papers for things they never said.{" "}
        <Link to="/problem">See the problem explained</Link>.
      </p>
    </div>
  );
}
