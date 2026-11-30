import PageHeader from "../components/PageHeader.jsx";
import { useCallback, useEffect, useRef, useState } from "react";
import { Link, useLocation, useNavigate, useParams } from "react-router-dom";
import { get, streamResearch } from "../api.js";
import AskBox from "../components/AskBox.jsx";
import KoiPond from "../components/KoiPond.jsx";
import Report from "../components/Report.jsx";
import Trail from "../components/Trail.jsx";

/** Rebuild the progress events of a saved run, so it can be played back. */
function replayEvents(r) {
  const ev = (stage, message, data = {}, type = "result") => ({ type, stage, message, data });
  const subs = r.plan.sub_questions;
  const events = [ev("plan", `${subs.length} sub-questions`, { sub_questions: subs })];
  const shown = new Set();
  const sources = Object.values(r.sources);
  let read = 0;
  for (const step of r.trace) {
    if (step.thought) {
      events.push(ev("reflect", step.thought));
      continue;
    }
    events.push(ev("search", `Searching: ${step.query}`));
    const found = Object.values(r.evidence).filter(
      (e) => e.sub_question === step.sub_question && !shown.has(e.eid),
    );
    const evidence = step.quotes ? found : [];
    evidence.forEach((e) => shown.add(e.eid));
    read += step.sources;
    events.push(ev("search", `${step.sources} sources with abstracts`, { sources: sources.slice(0, read) }));
    events.push(ev("extract", `${step.quotes} quotes confirmed`, { evidence }));
  }
  if (r.metrics.draft_claims) {
    events.push(ev("write", `${r.metrics.draft_claims} claims drafted`));
    events.push(ev("verify", `${r.metrics.draft_supported} passed the audit first time`));
    if (r.metrics.repaired || r.metrics.removed)
      events.push(ev("repair", `${r.metrics.repaired} repaired, ${r.metrics.removed} removed`));
  }
  return events;
}

export default function Research() {
  const { runId } = useParams();
  const location = useLocation();
  const navigate = useNavigate();
  const [events, setEvents] = useState([]);
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [running, setRunning] = useState(false);
  const [saved, setSaved] = useState(false);
  const controller = useRef(null);
  const timer = useRef(null);

  const stop = useCallback(() => {
    controller.current?.abort();
    clearInterval(timer.current);
    setRunning(false);
  }, []);

  const reset = () => {
    stop();
    setEvents([]);
    setResult(null);
    setError("");
    setSaved(false);
  };

  const ask = async (question) => {
    reset();
    if (runId) navigate("/research", { replace: true });
    setRunning(true);
    const mine = new AbortController();
    controller.current = mine;
    try {
      await streamResearch(
        question,
        (event) => {
          if (event.type === "done") setResult(event.data.result);
          else if (event.type === "error") setError(event.message);
          else setEvents((list) => [...list, event]);
        },
        mine.signal,
      );
    } catch (e) {
      if (e.name !== "AbortError") setError(e.message);
    }
    if (controller.current === mine) setRunning(false);
  };

  // A question handed over from the home page. The timeout keeps React's double mount from sending it twice.
  useEffect(() => {
    const question = location.state?.question;
    if (!question) return undefined;
    const handoff = setTimeout(() => {
      navigate(location.pathname, { replace: true, state: null });
      ask(question);
    }, 0);
    return () => clearTimeout(handoff);
  }, [location.state]);

  useEffect(() => {
    if (!runId) return;
    reset();
    get(`/api/runs/${runId}`)
      .then((run) => {
        setResult(run);
        setSaved(true);
      })
      .catch((e) => setError(e.message));
  }, [runId]);

  useEffect(() => stop, [stop]);

  const replay = () => {
    const all = replayEvents(result);
    const full = result;
    setResult(null);
    setEvents([]);
    setRunning(true);
    let i = 0;
    timer.current = setInterval(() => {
      if (i < all.length) {
        const next = all[i++];
        setEvents((list) => [...list, next]);
      } else {
        clearInterval(timer.current);
        setRunning(false);
        setResult(full);
      }
    }, 650);
  };

  const idle = !running && !result && !error && events.length === 0;

  return (
    <div className={idle ? "ask-screen" : "page"}>
      {idle && (
        <div className="backdrop">
          <KoiPond margin={30} />
        </div>
      )}
      <div className={idle ? "pond-inner" : ""}>
        {idle && <h1 className="ask-title">Ask the papers.</h1>}
        {!idle && <PageHeader title={saved ? "Saved run" : "Research"} />}
        {saved && result && (
          <p className="notice">
            Recorded on {new Date(result.created).toLocaleString()}. This is not running live.{" "}
            <button className="quiet" onClick={replay}>
              Replay the steps
            </button>
          </p>
        )}
        {saved && running && <p className="notice">Replaying a saved run.</p>}
        {!saved && <AskBox onAsk={ask} busy={running} />}
        {running && !saved && (
          <button className="quiet" onClick={stop}>
            Stop this run
          </button>
        )}
      </div>

      {events.length > 0 || running ? <Trail events={events} running={running} /> : null}
      {error && (
        <p className="error" role="alert">
          {error}
        </p>
      )}
      {result && <Report key={result.id} result={result} />}
      {result && (
        <p className="permalink">
          <Link to="/library">All saved runs</Link>
        </p>
      )}
    </div>
  );
}
