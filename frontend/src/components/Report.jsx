import { useEffect, useRef, useState } from "react";
import Verdict, { SourceLink, VERDICTS } from "./Verdict.jsx";

/** Mark where the quote sits in the abstract, tolerating spacing, case, quote and dash styles. */
function Highlight({ text, quote }) {
  const pattern = quote
    .trim()
    .replace(/^[\s."']+|[\s."']+$/g, "")
    .replace(/[.*+?^${}()|[\]\\]/g, "\\$&")
    .replace(/["“”]/g, '["“”]')
    .replace(/['‘’]/g, "['‘’]")
    .replace(/[-‐‑‒–—−]/g, "[-‐‑‒–—−]")
    .replace(/\s+/g, "\\s+");
  const match = new RegExp(pattern, "i").exec(text);
  if (!match) return <p className="abstract">{text}</p>;
  return (
    <p className="abstract">
      {text.slice(0, match.index)}
      <mark>{match[0]}</mark>
      {text.slice(match.index + match[0].length)}
    </p>
  );
}

const STANCES = {
  yes: ["ok", "Yes"],
  no: ["bad", "No"],
  partly: ["part", "Partly"],
  mixed: ["part", "Evidence is mixed"],
  false_premise: ["bad", "The question assumes something wrong"],
  summary: ["none", "Short answer"],
  insufficient: ["none", "Not enough evidence"],
  not_checked: ["none", "Not checked"],
};

function ShortAnswer({ answer, read, selected, onSelect }) {
  const [tone, label] = STANCES[answer.stance] || STANCES.insufficient;
  const backed = answer.evidence_ids.length > 0;
  return (
    <section className={`answer ${tone}`}>
      <h2>{label}</h2>
      <p>{answer.text}</p>
      {backed ? (
        <button className="quiet" aria-pressed={selected} onClick={onSelect}>
          Show the evidence {answer.citations.map((n) => `[${n}]`).join("")}
        </button>
      ) : null}
      <small>
        {backed
          ? `Passed the audit. Rests on ${answer.citations.length} of ${read} sources read, abstracts only.`
          : `${read} sources read, abstracts only.`}
        {answer.original ? ` A first answer was rejected: ${answer.original.reason}` : ""}
      </small>
    </section>
  );
}

function Metrics({ m }) {
  const items = [
    [m.sources_read, "sources read"],
    [m.quotes_confirmed, "quotes confirmed"],
    [m.quotes_rejected, "quotes rejected"],
    [`${m.draft_supported} of ${m.draft_claims}`, "draft claims passed first time"],
    [m.repaired, "claims repaired"],
    [m.removed, "claims removed"],
    [`${m.seconds}s`, "total time"],
  ];
  return (
    <dl className="metrics">
      {items.map(([value, label]) => (
        <div key={label}>
          <dt>{label}</dt>
          <dd>{value}</dd>
        </div>
      ))}
    </dl>
  );
}

export default function Report({ result }) {
  const claims = Object.fromEntries(result.claims.map((c) => [c.id, c]));
  const [selected, setSelected] = useState(result.sections[0]?.claim_ids[0]);
  const [copied, setCopied] = useState("");
  const answer = result.answer; // runs saved before this feature have none
  const claim = selected === "A" ? answer : claims[selected];
  const panel = useRef(null);

  // Bring the highlighted words into view inside the side panel, without moving the page.
  useEffect(() => {
    const box = panel.current;
    const mark = box?.querySelector("mark");
    if (!mark) return;
    box.scrollTo({ top: mark.getBoundingClientRect().top - box.getBoundingClientRect().top + box.scrollTop - 150 });
  }, [selected]);

  const copy = () =>
    navigator.clipboard.writeText(result.markdown).then(
      () => setCopied("Copied"),
      () => setCopied("Copy failed, use Download"),
    );
  const download = () => {
    const link = document.createElement("a");
    link.href = URL.createObjectURL(new Blob([result.markdown], { type: "text/markdown" }));
    link.download = `citescout-${result.id}.md`;
    link.click();
    URL.revokeObjectURL(link.href);
  };

  return (
    <div className="report">
      {answer && (
        <ShortAnswer
          answer={answer}
          read={result.metrics.sources_read}
          selected={selected === "A"}
          onSelect={() => setSelected("A")}
        />
      )}
      <Metrics m={result.metrics} />
      {result.warnings.length > 0 && <p className="notice">{result.warnings.join(". ")}.</p>}

      <div className="report-grid">
        <article>
          <h2>{result.question}</h2>
          {result.sections.length > 0 && <p className="hint">Click a sentence to see the words it rests on.</p>}
          {result.sections.map((section) => (
            <section key={section.heading}>
              <h3>{section.heading}</h3>
              <p>
                {section.claim_ids.map((id) => {
                  const c = claims[id];
                  return (
                    <button
                      key={id}
                      className={`claim ${VERDICTS[c.verdict]?.[0]} ${selected === id ? "selected" : ""}`}
                      aria-pressed={selected === id}
                      onClick={() => setSelected(id)}
                    >
                      {c.text}
                      <sup>{c.citations.map((n) => `[${n}]`).join("")}</sup>
                    </button>
                  );
                })}
              </p>
            </section>
          ))}
          {result.gaps.length > 0 && (
            <section>
              <h3>Not covered by the evidence</h3>
              <ul>
                {result.gaps.map((gap) => (
                  <li key={gap}>{gap}</li>
                ))}
              </ul>
            </section>
          )}
          {result.references.length > 0 && (
            <section>
              <h3>References</h3>
              <ol className="refs">
                {result.references.map((r) => (
                  <li key={r.n} value={r.n}>
                    {r.authors.slice(0, 3).join(", ") || "Unknown author"} ({r.year || "no year"}).{" "}
                    <SourceLink url={r.url}>{r.title}</SourceLink>
                  </li>
                ))}
              </ol>
            </section>
          )}
          <div className="actions">
            <button className="button" onClick={download}>
              Download report
            </button>
            <button className="quiet" onClick={copy}>
              {copied || "Copy as text"}
            </button>
          </div>
        </article>

        {claim && (
          <aside className="inspector" key={claim.id} ref={panel}>
            <Verdict value={claim.verdict} />
            <p className="kind">
              {claim.type === "answer" ? "The short answer" : claim.type === "fact" ? "Reported by the source" : "CiteScout's interpretation"}
            </p>
            <p>{claim.reason}</p>
            {claim.original && (
              <p className="was">
                First draft: <s>{claim.original.text}</s> {claim.original.reason}
              </p>
            )}
            {claim.evidence_ids.map((eid) => {
              const evidence = result.evidence[eid];
              const source = result.sources[evidence.source_id];
              return (
                <div key={eid} className="source">
                  <h4>
                    <SourceLink url={source.url}>{source.title}</SourceLink>
                  </h4>
                  <p className="byline">
                    {source.authors.slice(0, 3).join(", ")} ({source.year || "no year"}), via {source.provider}
                  </p>
                  <Highlight text={source.abstract} quote={evidence.quote} />
                </div>
              );
            })}
          </aside>
        )}
      </div>

      {(result.removed_claims.length > 0 || result.rejected_quotes.length > 0) && (
        <details className="rejects">
          <summary>
            What was thrown out: {result.removed_claims.length} claims, {result.rejected_quotes.length} quotes
          </summary>
          {result.removed_claims.map((c) => (
            <p key={c.id}>
              <Verdict value={c.verdict} /> <s>{c.text}</s> {c.reason}
            </p>
          ))}
          {result.rejected_quotes.map((q, i) => (
            <p key={i}>
              <s>“{q.quote}”</s> {q.reason}
            </p>
          ))}
        </details>
      )}
    </div>
  );
}
