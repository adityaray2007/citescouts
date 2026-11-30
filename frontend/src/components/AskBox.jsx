import { useState } from "react";

export const EXAMPLES = [
  "How reliable are AI chatbots at citing sources?",
  "Do mRNA vaccines show promise against pancreatic cancer?",
  "Effects of a four day work week on productivity",
];

export default function AskBox({ onAsk, busy = false, initial = "" }) {
  const [text, setText] = useState(initial);
  const submit = (value) => value.trim() && !busy && onAsk(value.trim());
  return (
    <div className="ask">
      <form
        className="ask-box"
        onSubmit={(e) => {
          e.preventDefault();
          submit(text);
        }}
      >
        <textarea
          rows="2"
          maxLength="500"
          value={text}
          aria-label="Your research question"
          placeholder="Ask a research question"
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) {
              e.preventDefault();
              submit(text);
            }
            if (e.key === "Escape") setText("");
          }}
        />
        <div className="ask-foot">
          <span>Enter to ask, Esc to clear</span>
          <button type="submit" className="button" disabled={busy || !text.trim()}>
            {busy ? "Researching" : "Research it"}
          </button>
        </div>
      </form>
      <div className="chips">
        {EXAMPLES.map((example) => (
          <button
            key={example}
            type="button"
            disabled={busy}
            onClick={() => {
              setText(example);
              submit(example);
            }}
          >
            {example}
          </button>
        ))}
      </div>
    </div>
  );
}
