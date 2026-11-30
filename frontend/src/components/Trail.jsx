import { useEffect, useRef } from "react";

const PHASES = [
  ["plan", "Plan"],
  ["search", "Search"],
  ["extract", "Quote"],
  ["write", "Write"],
  ["verify", "Verify"],
  ["repair", "Repair"],
];

export default function Trail({ events, running }) {
  const log = useRef(null);
  const last = events.at(-1);
  const current = last?.stage === "reflect" ? "search" : last?.stage;
  const seen = new Set(events.map((e) => e.stage));
  const sources = events.filter((e) => e.stage === "search" && e.data.sources).flatMap((e) => e.data.sources);
  const quotes = events.filter((e) => e.stage === "extract" && e.data.evidence).flatMap((e) => e.data.evidence);
  const plan = events.find((e) => e.stage === "plan" && e.data.sub_questions)?.data.sub_questions;

  useEffect(() => {
    log.current?.scrollTo({ top: log.current.scrollHeight });
  }, [events.length]);

  return (
    <div className="trail">
      <ol className="phases">
        {PHASES.map(([key, label]) => (
          <li key={key} className={running && current === key ? "active" : seen.has(key) ? "done" : ""}>
            {label}
          </li>
        ))}
      </ol>
      {running && <div className="scanbar" />}
      <p className="sr-only" aria-live="polite">
        {last?.message}
      </p>
      <div className="trail-grid">
        <div className="log" ref={log}>
          {events.map((e, i) => (
            <p key={i} className={e.stage === "reflect" ? "thought" : undefined}>
              {e.stage === "reflect" ? `Thinking: ${e.message}` : e.message}
            </p>
          ))}
          {running && <p className="cursor">Working</p>}
        </div>
        <div className="live">
          {plan && (
            <ol className="subs">
              {plan.map((s) => (
                <li key={s.id}>{s.question}</li>
              ))}
            </ol>
          )}
          <p className="tally">
            <b>{new Set(sources.map((s) => s.sid || s.title)).size}</b> sources read, <b>{quotes.length}</b> quotes
            confirmed
          </p>
          <ul className="quotes">
            {quotes.slice(-3).map((q) => (
              <li key={q.eid}>“{q.quote}”</li>
            ))}
          </ul>
        </div>
      </div>
    </div>
  );
}
