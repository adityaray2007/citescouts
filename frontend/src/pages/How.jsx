import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { get } from "../api.js";
import PageHeader from "../components/PageHeader.jsx";
import { SCENES } from "../components/Scenes.jsx";
import { ILLUSTRATION, fromRun } from "../example.js";

// The steps happen in this order, so they are numbered.
const STEPS = [
  { title: "Guard", who: "Code", does: "Checks the question before any model sees it.",
    why: "Gibberish wastes free quota, and instructions such as “ignore your rules” should never reach a model." },
  { title: "Plan", who: "Gemini", prompt: "plan", does: "Splits your question into three smaller ones, each with search words.",
    why: "One broad search finds broad papers. Three narrow searches cover different sides of the question." },
  { title: "Search", who: "Code", does: "Asks three public paper indexes at once and drops duplicates.",
    why: "Sources come from real registries, so a model never gets the chance to invent one." },
  { title: "Quote", who: "Gemini", prompt: "extract", does: "Reads each abstract and copies the sentences that answer the sub-question.",
    why: "Everything written later must stand on these sentences and nothing else." },
  { title: "Confirm", who: "Code", does: "Looks for each quote, word for word, inside its paper.",
    why: "This is plain string matching, not AI. A model cannot talk its way past it." },
  { title: "Reflect", who: "Gemini", prompt: "reflect", does: "If nothing usable was found, it works out why and searches again.",
    why: "This is the ReAct loop: reason, act, observe. It can also give up and say so." },
  { title: "Write", who: "Gemini", prompt: "write", does: "Writes a short direct answer and a brief report, each sentence tied to its quotes.",
    why: "The reference list is built by code from registry records, never typed by a model." },
  { title: "Verify", who: "Groq and code", prompt: "verify", does: "A different company's model judges every sentence, and the short answer, against its quotes.",
    why: "A writer grading its own work tends to approve it. Code also checks every number." },
  { title: "Repair", who: "Gemini", prompt: "repair", does: "A weak sentence gets one rewrite and a second audit.",
    why: "If it still fails it is removed, and the report lists what was thrown out." },
];
const SECONDS = 8;

function Compare() {
  const lane = (title, tone, steps, end) => (
    <div className={`lane ${tone}`}>
      <h3>{title}</h3>
      <ol>
        {steps.map((s, i) => (
          <li key={s} style={{ "--i": i }}>
            {s}
          </li>
        ))}
      </ol>
      <p>{end}</p>
    </div>
  );
  return (
    <div className="lanes">
      {lane("Asking a chatbot", "plain", ["Question", "One answer"], "Nothing checks the references it gives you.")}
      {lane(
        "Asking CiteScout",
        "ours",
        ["Question", "Real papers", "Copied quotes", "Written claims", "Second opinion", "Checked answer"],
        "Every sentence can be traced to words in a paper.",
      )}
    </div>
  );
}

function Architecture() {
  const box = (x, y, w, title, sub) => (
    <g>
      <rect x={x} y={y} width={w} height="66" rx="8" />
      <text x={x + w / 2} y={y + 30}>{title}</text>
      <text x={x + w / 2} y={y + 51} className="sub">{sub}</text>
    </g>
  );
  const wires = [
    ["M200 168H340", 1.8],
    ["M560 150C615 150 605 53 660 53", 2.2],
    ["M560 162C615 162 605 131 660 131", 2.6],
    ["M560 176C615 176 605 209 660 209", 2],
    ["M560 190C615 190 605 287 660 287", 3],
  ];
  return (
    <div className="arch">
      <svg viewBox="0 0 900 340" role="img" aria-label="The React app talks to a Python server, which calls Gemini, Groq and three paper indexes, and saves each run">
        {wires.map(([d, dur]) => (
          <g key={d}>
            <path className="wire" d={d} />
            <circle r="6" className="packet">
              <animateMotion dur={`${dur}s`} repeatCount="indefinite" path={d} keyPoints="0;1;0" keyTimes="0;0.5;1" calcMode="linear" />
            </circle>
          </g>
        ))}
        {box(10, 135, 190, "React app", "this website")}
        {box(340, 135, 220, "Python server", "pipeline and checks")}
        {box(660, 20, 230, "Gemini", "plans, quotes, writes")}
        {box(660, 98, 230, "Groq", "audits the claims")}
        {box(660, 176, 230, "Paper indexes", "OpenAlex, arXiv, Crossref")}
        {box(660, 254, 230, "Disk", "saved runs and cache")}
      </svg>
      <p className="byline">The API keys stay on the server. The browser never sees them.</p>
    </div>
  );
}

export default function How() {
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  const [active, setActive] = useState(0);
  const [playing, setPlaying] = useState(!still);
  const [round, setRound] = useState(0);
  const [prompts, setPrompts] = useState({});
  const [example, setExample] = useState({ x: ILLUSTRATION, real: new Set(), run: null });

  useEffect(() => {
    get("/api/prompts").then(setPrompts).catch(() => {});
    // Walk through a real saved run, preferring one where a claim had to be repaired.
    get("/api/runs")
      .then((runs) => {
        const pick = runs.find((r) => r.metrics.repaired > 0 && r.metrics.final_claims >= 3) || runs.find((r) => r.metrics.final_claims >= 3);
        return pick && get(`/api/runs/${pick.id}`).then((run) => setExample({ ...fromRun(run), run }));
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    if (!playing) return undefined;
    const timer = setTimeout(() => setActive((i) => (i + 1) % STEPS.length), SECONDS * 1000);
    return () => clearTimeout(timer);
  }, [playing, active]);

  const go = (i) => {
    setPlaying(false);
    setActive((i + STEPS.length) % STEPS.length);
    setRound((r) => r + 1);
  };

  const step = STEPS[active];
  const Scene = SCENES[active];
  const isReal = example.real.has(active);

  return (
    <div className="page">
      <PageHeader title="How it works">
        Follow one question through nine steps. Models do the reading and writing, and code checks their work.
      </PageHeader>

      <Compare />

      <h2>Watch one question go through</h2>
      <section
        className="player"
        aria-label="Step by step walkthrough"
        onKeyDown={(e) => {
          if (e.key === "ArrowRight") go(active + 1);
          if (e.key === "ArrowLeft") go(active - 1);
        }}
      >
        <ol className="rail">
          {STEPS.map((s, i) => (
            <li key={s.title}>
              <button className={i < active ? "done" : i === active ? "active" : ""} aria-current={i === active ? "step" : undefined} onClick={() => go(i)}>
                <b>{i + 1}</b>
                <span>{s.title}</span>
              </button>
            </li>
          ))}
        </ol>
        {playing && <i className="countdown" key={active} style={{ animationDuration: `${SECONDS}s` }} />}

        <div className="theatre">
          <div className="explain" key={`text${active}`}>
            <p className="who">Done by {step.who}</p>
            <h3>{step.title}</h3>
            <p className="does">{step.does}</p>
            <h4>Why it matters</h4>
            <p>{step.why}</p>
          </div>
          <div className="stagebox" key={`scene${active}-${round}`} onPointerDown={() => setPlaying(false)}>
            <Scene x={example.x} />
            <p className="provenance">
              {isReal
                ? `From a real saved run, ${new Date(example.run.created).toLocaleDateString()}`
                : "Illustration, not from a real run"}
            </p>
          </div>
        </div>

        <div className="controls">
          <button className="quiet" onClick={() => go(active - 1)}>Previous</button>
          <button className="button" onClick={() => setPlaying((p) => !p)}>{playing ? "Pause" : "Play"}</button>
          <button className="quiet" onClick={() => go(active + 1)}>Next</button>
          <button className="quiet" onClick={() => { setRound((r) => r + 1); setPlaying(false); }}>Play this step again</button>
          {example.run && <Link to={`/research/${example.run.id}`}>Open the full run</Link>}
        </div>
        {step.prompt && prompts[step.prompt] && (
          <details key={step.prompt}>
            <summary>Read the exact prompt for this step</summary>
            <pre>{prompts[step.prompt]}</pre>
          </details>
        )}
      </section>

      <h2>What the verdicts mean</h2>
      <div className="legend">
        <div className="ok">
          <h3>Supported</h3>
          <p>The quote says all of it, including the numbers and who was studied.</p>
        </div>
        <div className="part">
          <h3>Partly supported</h3>
          <p>The core is there, but the sentence adds detail or stretches it.</p>
        </div>
        <div className="bad">
          <h3>Not supported</h3>
          <p>The quote does not say it, or says the opposite.</p>
        </div>
      </div>
      <p className="notice">
        Supported means the quoted words back the sentence. It does not mean the study is right, and CiteScout reads
        abstracts, not full papers. <Link to="/evidence">See where it has failed.</Link>
      </p>

      <h2>What runs where</h2>
      <Architecture />
    </div>
  );
}
