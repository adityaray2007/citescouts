import { Link } from "react-router-dom";
import { usePageChange } from "../transition.js";
import AskBox from "../components/AskBox.jsx";
import KoiPond from "../components/KoiPond.jsx";
import Hero from "../components/Hero.jsx";

const TOOLS = [
  {
    to: "/check",
    title: "Check a chatbot's citations",
    text: "Paste any answer with references. See which papers exist and which ones say what is claimed.",
    demo: [["ok", "Walters 2023, found"], ["bad", "Wrong authors"], ["bad", "DOI does not exist"]],
  },
  {
    to: "/fool",
    title: "Try to fool the checker",
    text: "Change a number or stretch a finding, then see whether the second model notices.",
    demo: [["none", "55% becomes 85%"], ["bad", "Not supported"]],
  },
  {
    to: "/how",
    title: "See how it works",
    text: "Follow a question through every step and read the exact prompts the engine sends.",
    demo: [["none", "Plan"], ["none", "Search"], ["none", "Quote"], ["none", "Verify"]],
  },
];

export default function Home() {
  const navigate = usePageChange();
  const ask = (question) => navigate("/research", { state: { question } });
  return (
    <>
      <Hero />

      <section className="pond" id="ask">
        <KoiPond />
        <div className="pond-inner">
          <h2>Ask the papers.</h2>
          <AskBox onAsk={ask} />
        </div>
      </section>

      <section className="tools">
        {TOOLS.map((tool) => (
          <Link key={tool.to} to={tool.to} className="tool">
            <div>
              <h3>{tool.title}</h3>
              <p>{tool.text}</p>
            </div>
            <ul>
              {tool.demo.map(([tone, label], i) => (
                <li key={label} className={`verdict ${tone}`} style={{ "--i": i }}>
                  {label}
                </li>
              ))}
            </ul>
          </Link>
        ))}
      </section>
    </>
  );
}
