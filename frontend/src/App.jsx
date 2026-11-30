import { useEffect, useState } from "react";
import { Link, NavLink, Route, Routes, useLocation } from "react-router-dom";
import { get } from "./api.js";
import { useLinkTransitions } from "./transition.js";
import Home from "./pages/Home.jsx";
import Research from "./pages/Research.jsx";
import Check from "./pages/Check.jsx";
import Fool from "./pages/Fool.jsx";
import How from "./pages/How.jsx";
import Evidence from "./pages/Evidence.jsx";
import Library from "./pages/Library.jsx";
import About from "./pages/About.jsx";
import Problem from "./pages/Problem.jsx";

const NAV = [
  ["/problem", "The problem"],
  ["/research", "Research"],
  ["/check", "Check citations"],
  ["/fool", "Fool it"],
  ["/how", "How it works"],
  ["/evidence", "Test results"],
  ["/library", "Saved runs"],
  ["/about", "Team"],
];

export function Mark() {
  // A sun with a bracketed citation block inside.
  return (
    <svg viewBox="0 0 32 32" width="32" height="32" aria-hidden="true">
      <circle cx="16" cy="16" r="15" fill="#c01322" />
      <path d="M12 9H9v14h3M20 9h3v14h-3" fill="none" stroke="#fff" strokeWidth="2.4" />
      <rect x="14" y="14" width="4" height="4" fill="#fff" />
    </svg>
  );
}

function Footer() {
  const [health, setHealth] = useState(null);
  const location = useLocation();
  useEffect(() => {
    get("/api/health").then(setHealth).catch(() => setHealth(false));
  }, [location.pathname]);
  return (
    <footer className="footer">
      {health === false && <p>The engine is offline. Start the API server, then reload.</p>}
      {health && (
        <p>
          Free-tier calls used today: Gemini {health.usage_today.gemini} of {health.daily_cap.gemini}, Groq{" "}
          {health.usage_today.groq} of {health.daily_cap.groq}.
        </p>
      )}
      <p>CiteScout reads abstracts only. Its verdicts can be wrong, so open the sources.</p>
    </footer>
  );
}

export default function App() {
  const location = useLocation();
  useLinkTransitions();
  useEffect(() => {
    window.scrollTo({ top: 0, behavior: "instant" });
  }, [location.pathname]);
  return (
    <>
      <header className={`nav ${location.pathname === "/" ? "on-dark" : ""}`}>
        <Link to="/" className="brand" aria-label="CiteScout home">
          <Mark />
          <span>CiteScout</span>
        </Link>
        <nav>
          {NAV.map(([to, label]) => (
            <NavLink key={to} to={to}>
              {label}
            </NavLink>
          ))}
        </nav>
      </header>
      <main key={location.pathname.split("/")[1]}>
        <Routes>
          <Route path="/" element={<Home />} />
          <Route path="/research" element={<Research />} />
          <Route path="/research/:runId" element={<Research />} />
          <Route path="/check" element={<Check />} />
          <Route path="/fool" element={<Fool />} />
          <Route path="/how" element={<How />} />
          <Route path="/evidence" element={<Evidence />} />
          <Route path="/library" element={<Library />} />
          <Route path="/about" element={<About />} />
          <Route path="/problem" element={<Problem />} />
          <Route path="*" element={<Home />} />
        </Routes>
      </main>
      <Footer />
    </>
  );
}
