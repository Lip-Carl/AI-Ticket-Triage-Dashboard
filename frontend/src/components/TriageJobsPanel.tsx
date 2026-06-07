import { RotateCcw, XCircle } from "lucide-react";

import type { TriageJob } from "../types";

type Props = {
  jobs: TriageJob[];
  onCancel: (jobId: string) => Promise<void>;
  onRetryFailed: (jobId: string) => Promise<void>;
};

function progress(job: TriageJob): number {
  if (job.total_count === 0) return 0;
  return Math.round(((job.processed_count + job.failed_count) / job.total_count) * 100);
}

export function TriageJobsPanel({ jobs, onCancel, onRetryFailed }: Props) {
  return (
    <section className="ops-panel" aria-label="Async triage jobs">
      <div className="section-title">
        <h2>Async Jobs</h2>
      </div>
      <div className="run-list">
        {jobs.map((job) => (
          <div className="run-item" key={job.job_id}>
            <div>
              <strong>{job.job_id}</strong>
              <span>{job.status} · {job.processed_count}/{job.total_count} processed · {job.failed_count} failed</span>
            </div>
            <div className="bar-track" aria-label={`${progress(job)} percent complete`}>
              <div className="bar-fill" style={{ width: `${Math.max(4, progress(job))}%` }} />
            </div>
            <div className="run-stats">
              <span>{job.mode}</span>
              <span>{job.model}</span>
              <span>prompt {job.prompt_version}</span>
            </div>
            <div className="inline-actions">
              <button className="secondary-button" type="button" disabled={job.status !== "RUNNING"} onClick={() => onCancel(job.job_id)}>
                <XCircle size={16} aria-hidden="true" />
                Cancel
              </button>
              <button className="secondary-button" type="button" disabled={job.failed_count === 0} onClick={() => onRetryFailed(job.job_id)}>
                <RotateCcw size={16} aria-hidden="true" />
                Retry Failed
              </button>
            </div>
          </div>
        ))}
        {jobs.length === 0 ? <p className="muted">No async jobs yet.</p> : null}
      </div>
    </section>
  );
}
