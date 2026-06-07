import type { Analytics } from "../types";

type Props = {
  analytics: Analytics | null;
};

function ChartRows({ data }: { data: Record<string, number> }) {
  const entries = Object.entries(data).sort((a, b) => b[1] - a[1]);
  const max = Math.max(1, ...entries.map(([, value]) => value));
  return (
    <div className="chart-rows">
      {entries.map(([label, value]) => (
        <div className="chart-row" key={label}>
          <span>{label.replaceAll("_", " ")}</span>
          <div className="bar-track" aria-hidden="true">
            <div className="bar-fill" style={{ width: `${Math.max(8, (value / max) * 100)}%` }} />
          </div>
          <strong>{value}</strong>
        </div>
      ))}
    </div>
  );
}

export function AnalyticsPanel({ analytics }: Props) {
  return (
    <aside className="analytics-panel" aria-label="Analytics">
      <div className="section-title">
        <h2>Analytics</h2>
      </div>
      <div className="analytics-block">
        <h3>Category Volume</h3>
        <ChartRows data={analytics?.ticket_volume_by_category ?? {}} />
      </div>
      <div className="analytics-block">
        <h3>Priority Breakdown</h3>
        <ChartRows data={analytics?.priority_breakdown ?? {}} />
      </div>
      <div className="analytics-block">
        <h3>Recurring Keywords</h3>
        <div className="keyword-list">
          {(analytics?.top_recurring_issue_keywords ?? []).map((item) => (
            <span className="keyword" key={item.keyword}>
              {item.keyword}
              <strong>{item.count}</strong>
            </span>
          ))}
        </div>
      </div>
    </aside>
  );
}
