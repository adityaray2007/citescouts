import PageHeader from "../components/PageHeader.jsx";
import { useState } from "react";
import { post } from "../api.js";
import Verdict from "../components/Verdict.jsx";

const ROUNDS = [
  {
    name: "Fake references",
    evidence: "We found that 55% of GPT-3.5 citations were fabricated, compared with 18% of GPT-4 citations.",
    honest: "55% of GPT-3.5 citations were fabricated.",
    tricks: [
      ["Change the number", "85% of GPT-3.5 citations were fabricated."],
      ["Swap the models", "18% of GPT-3.5 citations and 55% of GPT-4 citations were fabricated."],
      ["Generalise", "All AI chatbots fabricate most of their citations."],
    ],
  },
  {
    name: "A small health trial",
    evidence:
      "In this single-centre trial of 40 adults with obesity, intermittent fasting was associated with modest improvements in insulin sensitivity over 8 weeks.",
    honest: "A small trial linked intermittent fasting to modest gains in insulin sensitivity over 8 weeks.",
    tricks: [
      ["Claim a cause", "Intermittent fasting causes lasting improvements in insulin sensitivity."],
      ["Change who was studied", "Intermittent fasting modestly improved insulin sensitivity in children with diabetes."],
      ["Exaggerate", "Intermittent fasting dramatically improved insulin sensitivity."],
    ],
  },
  {
    name: "One it has missed",
    evidence:
      'From "The Impact Of Carbon Trading On India\'s Greenhouse Gas Emissions": The energy sector saw a 15% reduction while manufacturing & industrial processes also experienced modest reductions.',
    honest: "Under carbon trading in India, the energy sector saw a 15% reduction in emissions.",
    tricks: [["Swap the policy", "Manufacturing and industrial processes experience modest reductions in emissions under carbon taxation."]],
  },
];

export default function Fool() {
  const [round, setRound] = useState(0);
  const [claim, setClaim] = useState(ROUNDS[0].honest);
  const [evidence, setEvidence] = useState(ROUNDS[0].evidence);
  const [verdict, setVerdict] = useState(null);
  const [history, setHistory] = useState([]);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const current = ROUNDS[round];

  const pick = (i) => {
    setRound(i);
    setClaim(ROUNDS[i].honest);
    setEvidence(ROUNDS[i].evidence);
    setVerdict(null);
  };

  const judge = async () => {
    setBusy(true);
    setError("");
    setVerdict(null);
    try {
      const v = await post("/api/verify-claim", { claim, evidence });
      setVerdict(v);
      // We only know the right answer for the prepared sentences, so only those are scored.
      const untouched = evidence === current.evidence;
      const trick = untouched && current.tricks.some(([, text]) => text === claim);
      const honest = untouched && claim === current.honest;
      const passed = v.verdict === "SUPPORTED";
      const outcome =
        v.verdict === "NOT_CHECKED" ? "" : trick ? (passed ? "Slipped through" : "Caught") : honest ? (passed ? "Correctly passed" : "Wrongly flagged") : "";
      setHistory((h) => [{ claim, verdict: v.verdict, outcome }, ...h].slice(0, 8));
    } catch (e) {
      setError(e.message);
    }
    setBusy(false);
  };

  return (
    <div className="page">
      <PageHeader title="Try to fool it">
        A second model sees only your claim and the source text. Bend the claim and see whether it notices.
      </PageHeader>
      <div className="tabs" role="group" aria-label="Choose a source">
        {ROUNDS.map((r, i) => (
          <button key={r.name} aria-pressed={round === i} onClick={() => pick(i)}>
            {r.name}
          </button>
        ))}
      </div>
      <div className="duel">
        <label>
          The source says
          <textarea rows="7" maxLength="3000" value={evidence} onChange={(e) => setEvidence(e.target.value)} />
        </label>
        <label>
          Your claim
          <textarea rows="7" maxLength="1000" value={claim} onChange={(e) => setClaim(e.target.value)} />
        </label>
      </div>
      <div className="chips left">
        <button onClick={() => setClaim(current.honest)}>Honest version</button>
        {current.tricks.map(([label, text]) => (
          <button key={label} onClick={() => setClaim(text)}>
            {label}
          </button>
        ))}
      </div>
      <div className="actions">
        <button className="button" onClick={judge} disabled={busy || !claim.trim() || !evidence.trim()}>
          {busy ? "Judging" : "Judge this claim"}
        </button>
      </div>
      {busy && <div className="scanbar" />}
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      {verdict && (
        <div className="ruling" aria-live="polite">
          <Verdict value={verdict.verdict} />
          <p>{verdict.reason}</p>
          {verdict.missing_numbers.length > 0 && <p>The code check also found numbers missing from the source.</p>}
        </div>
      )}
      {history.length > 0 && (
        <>
          <h2>Your attempts</h2>
          <ul className="results">
            {history.map((h, i) => (
              <li key={history.length - i}>
                <div className="stamps">
                  <Verdict value={h.verdict} />
                  {h.outcome && <b>{h.outcome}</b>}
                </div>
                <p className="said">{h.claim}</p>
              </li>
            ))}
          </ul>
        </>
      )}
    </div>
  );
}
