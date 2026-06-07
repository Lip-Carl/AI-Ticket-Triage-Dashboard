import { FlaskConical } from "lucide-react";
import { useState } from "react";

import type { PromptExperiment } from "../types";

type Props = {
  experiments: PromptExperiment[];
  running: boolean;
  onRun: (payload: { name: string; candidate_version: string; candidate_template: string; sample_size: number }) => Promise<void>;
};

export function PromptExperimentPanel({ experiments, running, onRun }: Props) {
  const [candidateVersion, setCandidateVersion] = useState("candidate-v2");
  const [candidateTemplate, setCandidateTemplate] = useState(
    "Classify support tickets with strict operational routing, concise summaries, and JSON-only output for reviewer workflows.",
  );
  const latest = experiments[0];

  return (
    <section className="ops-panel" aria-label="Prompt experiments">
      <div className="section-title">
        <h2>Prompt A/B</h2>
      </div>
      <label className="field-block">
        Candidate Version
        <input value={candidateVersion} onChange={(event) => setCandidateVersion(event.target.value)} />
      </label>
      <label className="field-block">
        Candidate Prompt
        <textarea rows={5} value={candidateTemplate} onChange={(event) => setCandidateTemplate(event.target.value)} />
      </label>
      <button
        className="secondary-button full-width"
        type="button"
        disabled={running || candidateTemplate.trim().length < 20}
        onClick={() =>
          onRun({
            name: "Dashboard prompt comparison",
            candidate_version: candidateVersion,
            candidate_template: candidateTemplate,
            sample_size: 50,
          })
        }
      >
        <FlaskConical size={18} aria-hidden="true" />
        Run Experiment
      </button>
      {latest ? (
        <div className="experiment-result">
          <strong>{latest.experiment_id}</strong>
          <span>Category: {Math.round(latest.baseline_category_accuracy * 100)}% {"->"} {Math.round(latest.candidate_category_accuracy * 100)}%</span>
          <span>Priority: {Math.round(latest.baseline_priority_accuracy * 100)}% {"->"} {Math.round(latest.candidate_priority_accuracy * 100)}%</span>
          <span>Tokens: {latest.baseline_token_estimate} {"->"} {latest.candidate_token_estimate}</span>
        </div>
      ) : (
        <p className="muted">No prompt experiments yet.</p>
      )}
    </section>
  );
}
