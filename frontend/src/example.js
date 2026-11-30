// The example walked through on the How it works page. Parts a saved run does not contain stay
// illustrative, and the page says which is which.

const TONES = { SUPPORTED: ["ok", "Supported"], PARTIALLY_SUPPORTED: ["part", "Partly"], UNSUPPORTED: ["bad", "Not supported"] };

export const ILLUSTRATION = {
  question: "How reliable are AI chatbots at citing sources?",
  subs: [
    { question: "How often are citations invented?", query: "fabricated citations language models" },
    { question: "Which errors are most common?", query: "citation errors chatbot references" },
    { question: "Does it affect academic work?", query: "AI references academic integrity" },
  ],
  titles: ["A study of invented references", "Citation errors in chatbot answers", "AI use in student writing"],
  source: "Example abstract",
  quote: "We found that 55% of GPT-3.5 citations were fabricated, compared with 18% of GPT-4 citations.",
  around: ["We analysed 636 citations produced by two models. ", " Many real citations also contained errors."],
  thought: "The first search returned off-topic papers, so use the field's own terms.",
  claims: [
    { text: "GPT-3.5 invented a majority of its citations.", evidence: "E1" },
    { text: "GPT-4 invented fewer.", evidence: "E1" },
    { text: "Real citations also contained errors.", evidence: "E2" },
  ],
  verdicts: [
    { text: "55% of GPT-3.5 citations were fabricated.", tone: "ok", label: "Supported" },
    { text: "All chatbots invent citations.", tone: "part", label: "Partly" },
    { text: "Chatbots never make mistakes.", tone: "bad", label: "Not supported" },
  ],
  repair: { before: "All chatbots invent citations.", why: "The source studied two models, not all chatbots.", after: "The two models studied invented some citations." },
};

/** Returns the example plus the set of step numbers that come from the real run. */
export function fromRun(run) {
  const x = { ...ILLUSTRATION, question: run.question };
  const real = new Set();

  if (run.plan?.sub_questions?.length === 3) {
    x.subs = run.plan.sub_questions;
    real.add(1);
  }
  const titles = Object.values(run.sources || {}).slice(0, 3).map((s) => s.title);
  if (titles.length === 3) {
    x.titles = titles;
    real.add(2);
  }
  const evidence = Object.values(run.evidence || {}).find((e) =>
    run.sources[e.source_id]?.abstract.includes(e.quote),
  );
  if (evidence) {
    const source = run.sources[evidence.source_id];
    const start = source.abstract.indexOf(evidence.quote);
    const end = start + evidence.quote.length;
    x.source = source.title;
    x.quote = evidence.quote;
    x.around = [
      `${start > 120 ? "…" : ""}${source.abstract.slice(Math.max(0, start - 120), start)}`,
      `${source.abstract.slice(end, end + 110)}…`,
    ];
    real.add(3).add(4);
  }
  const thought = run.trace?.find((t) => t.thought);
  if (thought) {
    x.thought = thought.thought;
    real.add(5);
  }
  if (run.claims?.length >= 3) {
    x.claims = run.claims.slice(0, 3).map((c) => ({ text: c.text, evidence: c.evidence_ids.join(", ") }));
    real.add(6);
  }
  const audited = [...(run.claims || []), ...(run.removed_claims || [])]
    .map((c) => ({ text: c.original?.text || c.text, verdict: c.original?.verdict || c.verdict }))
    .filter((c) => TONES[c.verdict])
    .sort((a, b) => (a.verdict === "SUPPORTED") - (b.verdict === "SUPPORTED"));
  if (audited.length >= 3) {
    // show the flagged ones first picked, then restore a mixed order
    x.verdicts = [audited.at(-1), audited[0], audited.at(-2)].map((c) => ({
      text: c.text,
      tone: TONES[c.verdict][0],
      label: TONES[c.verdict][1],
    }));
    real.add(7);
  }
  const repaired = run.claims?.find((c) => c.original) || run.removed_claims?.find((c) => c.original);
  if (repaired) {
    const kept = run.claims.includes(repaired);
    x.repair = { before: repaired.original.text, why: repaired.original.reason, after: kept ? repaired.text : "" };
    real.add(8);
  }
  return { x, real };
}
