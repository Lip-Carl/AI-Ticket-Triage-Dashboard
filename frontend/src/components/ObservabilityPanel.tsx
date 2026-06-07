import type { Observability } from "../types";

type Props = {
  observability: Observability | null;
};

export function ObservabilityPanel({ observability }: Props) {
  const confidence = observability?.confidence_distribution ?? {};
  return (
    <section className="ops-panel" aria-label="Observability">
      <div className="section-title">
        <h2>Observability</h2>
      </div>
      <div className="metric-grid">
        <div>
          <span>Tokens</span>
          <strong>{observability?.total_token_estimate ?? 0}</strong>
        </div>
        <div>
          <span>Mock cost</span>
          <strong>${observability?.estimated_cost_usd.toFixed(4) ?? "0.0000"}</strong>
        </div>
        <div>
          <span>p50 latency</span>
          <strong>{observability?.p50_latency_ms ?? 0} ms</strong>
        </div>
        <div>
          <span>p95 latency</span>
          <strong>{observability?.p95_latency_ms ?? 0} ms</strong>
        </div>
      </div>
      <div className="keyword-list">
        {Object.entries(confidence).map(([bucket, count]) => (
          <span className="keyword" key={bucket}>
            {bucket}%<strong>{count}</strong>
          </span>
        ))}
      </div>
    </section>
  );
}
