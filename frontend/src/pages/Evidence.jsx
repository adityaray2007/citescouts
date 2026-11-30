import PageHeader from "../components/PageHeader.jsx";
import { useEffect, useState } from "react";
import { get } from "../api.js";
import Verdict, { SOURCE_STATUS } from "../components/Verdict.jsx";

// Failures seen while building on 29 November 2026 (see evaluation/README.md).
const LOG = [
  ["A correct Hindi claim was flagged: the 4 in a model name was read as a quantity.", "The number check now ignores digits attached to names.", true],
  ["The citation parser returned a bare list and crashed the checker.", "Bare lists are accepted.", true],
  ["Wrong-paper DOIs showed as found because the parser left titles empty.", "Code now reads title, authors and year from the reference.", true],
  ["A claim citing two papers was judged against each one alone.", "It is judged once against all of them.", true],
  ["A carbon trading quote was accepted for a carbon taxation claim.", "The judge now sees the paper title and a subject rule.", false],
];

const sum = (rows, side, key) => rows.reduce((total, r) => total + (r[side]?.[key] || 0), 0);

function Compare({ rows, label, of, part }) {
  return (
    <div className="compare">
      <h3>{label}</h3>
      {[["baseline", "Single prompt"], ["pipeline", "CiteScout"]].map(([side, name]) => {
        const n = sum(rows, side, part);
        const total = sum(rows, side, of);
        return (
          <div key={side} className="bar">
            <span>{name}</span>
            <div>
              <i className={side} style={{ width: `${total ? (n / total) * 100 : 0}%` }} />
            </div>
            <b>
              {n} of {total}
            </b>
          </div>
        );
      })}
    </div>
  );
}

export default function Evidence() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    get("/api/evaluation").then(setData).catch((e) => setError(e.message));
  }, []);

  if (error) return <div className="page"><PageHeader title="Test results" /><p className="error">{error}</p></div>;
  if (!data) return <div className="page"><PageHeader title="Test results" /><div className="scanbar" /></div>;
  const { benchmark, verifier, citations } = data;
  const correct = verifier?.filter((c) => c.correct).length;

  return (
    <div className="page">
      <PageHeader title="Test results">Measured runs, including where it fails. These numbers are read from the saved result files.</PageHeader>

      {benchmark.length > 0 && (
        <>
          <h2>Single prompt against the full system, {benchmark.length} questions</h2>
          <Compare rows={benchmark} label="References confirmed in a public registry" part="found" of="references" />
          <Compare rows={benchmark} label="Cited claims judged supported" part="supported" of="cited_claims" />
          <div className="notice">
            <p>Read these with care. They are not an accuracy percentage.</p>
            <ul>
              <li>The single prompt had no search tool, so this compares a system with a bare prompt.</li>
              <li>A reference that could not be checked is not proven fake.</li>
              <li>CiteScout's references come from registry records, so finding them again is expected.</li>
              <li>The same judge model audits inside CiteScout, which favours it.</li>
              <li>One run per question, taken before the last two verifier changes.</li>
            </ul>
          </div>
        </>
      )}

      {verifier && (
        <>
          <h2>
            Verifier: {correct} of {verifier.length} hand-labelled cases correct
          </h2>
          <ul className="cases">
            {verifier.map((c, i) => (
              <li key={i} className={c.correct ? "" : "miss"}>
                <Verdict value={c.verdict} />
                <span>{c.claim}</span>
                <b>{c.correct ? (c.label === "ok" ? "Rightly passed" : "Caught") : "Missed"}</b>
              </li>
            ))}
          </ul>
        </>
      )}

      {citations && (
        <>
          <h2>Citation checker on our own earlier references</h2>
          <ul className="cases">
            {citations.items.map((c) => (
              <li key={c.id}>
                <Verdict value={c.source_status} map={SOURCE_STATUS} />
                <span>{c.reference}</span>
              </li>
            ))}
          </ul>
        </>
      )}

      <h2>What broke, and what we changed</h2>
      <table>
        <thead>
          <tr>
            <th>Problem seen</th>
            <th>Change</th>
            <th>Now</th>
          </tr>
        </thead>
        <tbody>
          {LOG.map(([problem, change, fixed]) => (
            <tr key={problem}>
              <td>{problem}</td>
              <td>{change}</td>
              <td className={`verdict ${fixed ? "ok" : "bad"}`}>{fixed ? "Fixed" : "Still fails"}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
