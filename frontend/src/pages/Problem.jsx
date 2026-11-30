import { useEffect, useRef, useState } from "react";
import { Link } from "react-router-dom";
import PageHeader from "../components/PageHeader.jsx";

const STUDY = "https://doi.org/10.1038/s41598-023-41032-5";

// An invented reference, used only to show the shape. The names are placeholders.
const PARTS = [
  ["Author", "Example, A."],
  ["Year", "(2021)."],
  ["Title", "A very convincing title about your exact question."],
  ["Journal", "Journal of Examples, 12(3), 45–67."],
];

const FIGURES = [
  { title: "References that were invented", note: "Out of every 100 references", rows: [["GPT-3.5", 55], ["GPT-4", 18]] },
  { title: "Real references with significant errors", note: "Out of every 100 that did exist", rows: [["GPT-3.5", 43], ["GPT-4", 24]] },
];

const ANSWERS = [
  ["It invents a paper", "The reference list is built from records returned by the paper search. The model does not type it.", "/research", "Ask a question"],
  ["It misuses a real paper", "Code checks that each quote appears in the source text. A second model checks that the quote supports the claim.", "/fool", "Try to fool the checker"],
  ["You already have an answer", "Paste another chatbot's answer and each reference in it is looked up.", "/check", "Check citations"],
];

const LIMITS = [
  ["These are 2023 models.", "Newer models may do better. The figures are not their error rates."],
  ["The errors are mostly in reference details.", "Wrong authors, titles or dates. The study's error figures do not measure whether a paper supports a claim."],
  ["CiteScout does not solve everything.", "It mostly reads abstracts only, and the checking model can still be wrong."],
];

/** Adds "seen" once the block scrolls into view, which starts its animations. */
function Reveal({ children, className = "" }) {
  const ref = useRef(null);
  const [seen, setSeen] = useState(false);

  useEffect(() => {
    const watcher = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setSeen(true);
        watcher.disconnect();
      }
    }, { threshold: 0.2 });
    watcher.observe(ref.current);
    return () => watcher.disconnect();
  }, []);

  return (
    <section ref={ref} className={`reveal ${seen ? "seen" : ""} ${className}`}>
      {children}
    </section>
  );
}

function FakeReference() {
  const [round, setRound] = useState(0);
  return (
    <Reveal>
      <h2>How a fake reference is born</h2>
      <p className="lede">
        A chatbot writes by predicting which words come next. References follow a very regular pattern, so it can fill
        that pattern in even when no such paper exists.
      </p>
      <div className="forge" key={round}>
        <ol>
          {PARTS.map(([label, text], i) => (
            <li key={label} style={{ "--i": i }}>
              <span>{text}</span>
              <small>{label}</small>
            </li>
          ))}
        </ol>
        <strong>No such paper</strong>
      </div>
      <p className="forge-note">
        A made-up illustration.{" "}
        <button type="button" onClick={() => setRound((r) => r + 1)}>
          Play again
        </button>
      </p>
    </Reveal>
  );
}

export default function Problem() {
  return (
    <div className="page">
      <PageHeader title="Why this problem">
        Chatbots can write confident references that do not exist, or cite real papers for things they never said.
      </PageHeader>

      <FakeReference />

      <Reveal>
        <h2>Two ways it goes wrong</h2>
        <div className="failures">
          <article>
            <div className="sheet-art ghost" aria-hidden="true"><i /><i /><i /><b>?</b></div>
            <h3>The paper does not exist</h3>
            <p>It looks like a normal reference, but searching for it finds nothing.</p>
          </article>
          <article>
            <div className="sheet-art swapped" aria-hidden="true"><i /><i /><i /><b>≠</b></div>
            <h3>The paper never said that</h3>
            <p>Harder to catch: the title turns up in a search, so the citation looks fine until you read the paper.</p>
          </article>
        </div>
      </Reveal>

      <Reveal>
        <h2>What one study found</h2>
        <p className="lede">
          <a href={STUDY} target="_blank" rel="noreferrer">Walters and Wilder (2023)</a> asked ChatGPT for short
          literature reviews on 42 topics, collected 636 references from 84 papers, and searched for each one.
        </p>
      </Reveal>
      {FIGURES.map((figure) => (
        <Reveal key={figure.title} className="figure">
          <h3>{figure.title}</h3>
          <p>{figure.note}</p>
          <div className="grids">
            {figure.rows.map(([model, value]) => (
              <figure key={model}>
                <div className="dots" role="img" aria-label={`${model}: ${value} out of 100`}>
                  {Array.from({ length: 100 }, (_, i) => (
                    <i key={i} className={i < value ? "hit" : ""} style={{ "--i": i }} />
                  ))}
                </div>
                <figcaption>
                  <strong>{value}%</strong> {model}
                </figcaption>
              </figure>
            ))}
          </div>
        </Reveal>
      ))}

      <Reveal>
        <h2>What CiteScout does about it</h2>
        <ol className="answers">
          {ANSWERS.map(([when, what, to, action], i) => (
            <li key={when} style={{ "--i": i }}>
              <h3>{when}</h3>
              <p>{what}</p>
              <Link to={to}>{action}</Link>
            </li>
          ))}
        </ol>
      </Reveal>

      <Reveal>
        <h2>What these numbers do not show</h2>
        <ul className="limits">
          {LIMITS.map(([lead, rest], i) => (
            <li key={lead} style={{ "--i": i }}>
              <strong>{lead}</strong> {rest}
            </li>
          ))}
        </ul>
      </Reveal>
    </div>
  );
}
