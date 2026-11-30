import PageHeader from "../components/PageHeader.jsx";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { get } from "../api.js";

export default function Library() {
  const [runs, setRuns] = useState(null);
  const [error, setError] = useState("");
  useEffect(() => {
    get("/api/runs").then(setRuns).catch((e) => setError(e.message));
  }, []);
  return (
    <div className="page">
      <PageHeader title="Saved runs">Open a saved run to read it or replay its steps without using any quota.</PageHeader>
      {error && <p className="error">{error}</p>}
      {runs?.length === 0 && (
        <p className="notice">
          Nothing saved yet. <Link to="/research">Ask a question</Link> to create the first run.
        </p>
      )}
      <ul className="runs">
        {runs?.map((run, i) => (
          <li key={run.id} style={{ "--i": i }}>
            <Link to={`/research/${run.id}`}>
              <span>{run.question}</span>
              <small>
                {run.metrics.final_claims} claims from {run.metrics.sources_read} sources,{" "}
                {new Date(run.created).toLocaleDateString()}
              </small>
            </Link>
          </li>
        ))}
      </ul>
    </div>
  );
}
