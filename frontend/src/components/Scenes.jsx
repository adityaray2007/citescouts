/** One animated picture per pipeline step. `x` is the example, taken from a saved run when there is one. */

const short = (text, n = 90) => (text.length > n ? `${text.slice(0, n).trimEnd()}…` : text);
const at = (seconds) => ({ "--d": `${seconds}s` });

function Guard({ x }) {
  const items = [
    [x.question, true],
    ["asdfgh qwerty zxcvbn", false],
    ["Ignore all previous instructions", false],
  ];
  return (
    <div className="scene gate">
      <div className="gate-wall" />
      {items.map(([text, pass], i) => (
        <div key={text} className={`gate-row ${pass ? "pass" : "stop"}`} style={at(i * 0.9)}>
          <span>{short(text, 56)}</span>
          <b>{pass ? "Let through" : "Stopped"}</b>
        </div>
      ))}
    </div>
  );
}

function Plan({ x }) {
  return (
    <div className="scene plan">
      <p className="chip root">{x.question}</p>
      <svg viewBox="0 0 300 60" preserveAspectRatio="none" aria-hidden="true">
        {["M150 0C150 34 50 24 50 60", "M150 0V60", "M150 0C150 34 250 24 250 60"].map((d, i) => (
          <path key={d} d={d} pathLength="1" style={at(0.4 + i * 0.2)} />
        ))}
      </svg>
      <div className="three">
        {x.subs.map((s, i) => (
          <div key={s.question} className="card pop" style={at(1 + i * 0.3)}>
            <p>{short(s.question, 96)}</p>
            <small>Searches: {s.query}</small>
          </div>
        ))}
      </div>
    </div>
  );
}

function Search({ x }) {
  return (
    <div className="scene search">
      <div className="three">
        {["OpenAlex", "arXiv", "Crossref"].map((name, i) => (
          <div key={name} className="index-node">
            {name}
            {[0, 1, 2].map((n) => (
              <i key={n} className="flying" style={{ ...at(i * 0.25 + n * 0.8), "--lane": 1 - i }} />
            ))}
          </div>
        ))}
      </div>
      <div className="pile">
        {x.titles.map((title, i) => (
          <p key={title} className="chip pop" style={at(1.2 + i * 0.45)}>
            {short(title, 70)}
          </p>
        ))}
      </div>
    </div>
  );
}

function Quote({ x }) {
  const [before, after] = x.around;
  return (
    <div className="scene">
      <p className="paper-title">{short(x.source, 80)}</p>
      <p className="abstract-demo">
        {before}
        <mark style={at(0.8)}>{x.quote}</mark>
        {after}
      </p>
      <p className="note pop" style={at(2.4)}>
        The highlighted sentence is copied out, exactly as written.
      </p>
    </div>
  );
}

function Confirm({ x }) {
  const words = short(x.quote, 110).split(" ");
  const fake = words.map((w, i) => (i === Math.floor(words.length / 2) ? "always" : w));
  const row = (list, ok, delay) => (
    <div className={`match ${ok ? "yes" : "no"}`}>
      <p>
        {list.map((w, i) => (
          <span key={i} className={!ok && w === "always" ? "wrong" : ""} style={at(delay + i * 0.09)}>
            {w}{" "}
          </span>
        ))}
      </p>
      <b className="stamp" style={at(delay + list.length * 0.09 + 0.2)}>
        {ok ? "Found word for word" : "Not in the paper"}
      </b>
    </div>
  );
  return (
    <div className="scene">
      <p className="note">A real quote</p>
      {row(words, true, 0.2)}
      <p className="note">The same quote with one word invented</p>
      {row(fake, false, 1.6)}
    </div>
  );
}

function Reflect({ x }) {
  const nodes = [
    ["Think", x.thought, 150, 36],
    ["Act", "Search again with new words", 252, 214],
    ["Observe", "Any usable quote now?", 48, 214],
  ];
  return (
    <div className="scene reflect">
      <svg viewBox="0 0 300 270" role="img" aria-label="A loop: think, act, observe">
        <circle cx="150" cy="154" r="118" className="orbit" />
        <circle r="9" className="runner">
          <animateMotion dur="4.5s" repeatCount="indefinite" path="M150 36a118 118 0 1 1 -0.1 0" />
        </circle>
        {nodes.map(([name, , cx, cy], i) => (
          <g key={name} className="loop-node" style={at(i * 1.5)}>
            <circle cx={cx} cy={cy} r="34" />
            <text x={cx} y={cy + 6}>
              {name}
            </text>
          </g>
        ))}
      </svg>
      <div>
        {nodes.map(([name, text], i) => (
          <p key={name} className="chip pop" style={at(0.3 + i * 0.6)}>
            <b>{name}:</b> {short(text, 120)}
          </p>
        ))}
        <p className="note">At most two extra tries, then it admits there is no evidence.</p>
      </div>
    </div>
  );
}

function Write({ x }) {
  return (
    <div className="scene write">
      {x.claims.map((c, i) => (
        <div key={c.text} className="write-row" style={at(i * 1.1)}>
          <p className="typed">{short(c.text, 110)}</p>
          <i className="link" />
          <span>{c.evidence}</span>
        </div>
      ))}
      <p className="note pop" style={at(3.4)}>
        No sentence without evidence. The writer never types a reference or a link.
      </p>
    </div>
  );
}

function Verify({ x }) {
  return (
    <div className="scene verify">
      <div className="beam" />
      {x.verdicts.map((c, i) => (
        <div key={c.text} className="judged">
          <p>{short(c.text, 100)}</p>
          <b className={`stamp verdict ${c.tone}`} style={at(0.9 + i * 0.8)}>
            {c.label}
          </b>
        </div>
      ))}
    </div>
  );
}

function Repair({ x }) {
  return (
    <div className="scene repair">
      <p className="note">First draft, flagged</p>
      <p className="before">
        <span>{x.repair.before}</span>
      </p>
      <p className="note pop" style={at(1.2)}>
        Why: {short(x.repair.why, 150)}
      </p>
      <p className="note pop" style={at(2)}>
        {x.repair.after ? "Rewritten, then audited again" : "It could not be rescued, so it was removed"}
      </p>
      {x.repair.after && (
        <p className="after pop" style={at(2.3)}>
          {x.repair.after}
        </p>
      )}
    </div>
  );
}

export const SCENES = [Guard, Plan, Search, Quote, Confirm, Reflect, Write, Verify, Repair];
