import type { TriageRun } from "../types";

type Props = {
  runs: TriageRun[];
};

export function TriageRunsPanel({ runs }: Props) {
  return (
    <section className="ops-panel" aria-label="Triage runs">
      <div className="section-title">
        <h2>Triage Runs</h2>
      </div>
      <div className="run-list">
        {runs.map((run) => (
          <div className="run-item" key={run.run_id}>
            <div>
              <strong>{run.run_id}</strong>
              <span>{run.mode} · {run.model} · prompt {run.prompt_version}</span>
            </div>
            <div className="run-stats">
              <span>{run.processed_count} processed</span>
              <span>{run.failed_count} failed</span>
              <span>{run.average_latency_ms ?? 0} ms avg</span>
            </div>
          </div>
        ))}
        {runs.length === 0 ? <p className="muted">No triage runs yet.</p> : null}
      </div>
    </section>
  );
}
