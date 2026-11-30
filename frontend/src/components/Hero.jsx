import { useState } from "react";
import { Link } from "react-router-dom";
import Cloud from "./Cloud.jsx";

const SLIDES = [
  { lead: "Every claim", word: "Sourced", art: "paper", cta: "Ask a question", to: "#ask",
    text: "CiteScout researches your question in published papers and keeps only what a source can back up." },
  { lead: "Fake references", word: "Exposed", art: "lens", cta: "Check citations", to: "/check",
    text: "Paste any chatbot answer. See which papers do not exist and which never said that." },
  { lead: "Bend the truth", word: "Fool it", art: "numbers", cta: "Try it", to: "/fool",
    text: "Change a number or stretch a finding, then watch a second model judge it." },
];
const SECONDS = 7;

function Art({ kind }) {
  return (
    <svg className="art" viewBox="0 0 300 300" aria-hidden="true" key={kind}>
      {kind === "paper" && (
        <>
          <path d="M70 34h114l46 48v184H70z M184 34v48h46" pathLength="1" />
          <path d="M96 112h82 M96 144h108 M96 176h60" pathLength="1" />
          <circle cx="196" cy="218" r="34" className="seal" />
          <path d="M180 218l12 12 22-25" pathLength="1" className="tick" />
        </>
      )}
      {kind === "lens" && (
        <>
          <circle cx="132" cy="128" r="86" pathLength="1" />
          <path d="M194 190l62 62" pathLength="1" className="handle" />
          <text x="132" y="152">[?]</text>
        </>
      )}
      {kind === "numbers" && (
        <>
          <text x="150" y="128">55%</text>
          <path d="M70 102l160-22" pathLength="1" className="strike" />
          <text x="150" y="236">85%</text>
          <path d="M112 248l76 34 M188 248l-76 34" pathLength="1" className="cross" />
        </>
      )}
    </svg>
  );
}

export default function Hero() {
  const [index, setIndex] = useState(0);
  const [paused, setPaused] = useState(false);
  const slide = SLIDES[index];
  const still = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  // The sun and clouds lean gently away from the pointer.
  const lean = (e) => {
    const box = e.currentTarget.getBoundingClientRect();
    e.currentTarget.style.setProperty("--mx", ((e.clientX - box.left) / box.width - 0.5).toFixed(3));
    e.currentTarget.style.setProperty("--my", ((e.clientY - box.top) / box.height - 0.5).toFixed(3));
  };

  // Hold the slide only while the button is being aimed at, so it cannot change under the click.
  // A mouse click leaves focus behind, so only keyboard focus counts.
  const hold = {
    onMouseEnter: () => setPaused(true),
    onMouseLeave: () => setPaused(false),
    onFocus: (e) => e.target.matches(":focus-visible") && setPaused(true),
    onBlur: () => setPaused(false),
  };

  const action = (
    <>
      <span className="ring">
        <svg viewBox="0 0 24 24" aria-hidden="true">
          <path d="M4 12h15M13 6l6 6-6 6" />
        </svg>
      </span>
      {slide.cta}
    </>
  );

  return (
    <section className="hero" onPointerMove={lean}>
      <div className="hero-inner">
        <div className="hero-copy">
          <div key={index} className="slide">
            <h1>
              <span>{slide.lead} </span>
              <strong>{slide.word}</strong>
            </h1>
            <p>{slide.text}</p>
          </div>
          {slide.to.startsWith("#") ? (
            <a className="go" href={slide.to} {...hold}>{action}</a>
          ) : (
            <Link className="go" to={slide.to} {...hold}>{action}</Link>
          )}
        </div>

        <div className="sky">
          <div className="sun">
            <Art kind={slide.art} />
          </div>
          <Cloud className="high" />
          <Cloud className="low" />
          <i className="moon" />
        </div>

        <div className="pager">
          <span>0{index + 1}</span>
          <div>
            {SLIDES.map((s, i) => (
              <button key={s.word} aria-label={`Show slide ${i + 1}: ${s.lead} ${s.word}`}
                aria-current={i === index} onClick={() => setIndex(i)}>
                {/* The bar is the clock: the slide changes when its fill finishes. */}
                <i key={i === index ? "on" : "off"}
                  className={i < index || (i === index && still) ? "full" : i === index ? "filling" : ""}
                  style={i === index && !still
                    ? { animationDuration: `${SECONDS}s`, animationPlayState: paused ? "paused" : "running" }
                    : undefined}
                  onAnimationEnd={() => setIndex((i + 1) % SLIDES.length)} />
              </button>
            ))}
          </div>
          <span>0{SLIDES.length}</span>
        </div>
      </div>
    </section>
  );
}
