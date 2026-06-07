import type { ReviewAuditLog } from "../types";

type Props = {
  logs: ReviewAuditLog[];
};

function valueText(value: unknown): string {
  if (value == null || value === "") {
    return "empty";
  }
  if (typeof value === "object") {
    return JSON.stringify(value);
  }
  return String(value);
}

export function AuditLogPanel({ logs }: Props) {
  return (
    <section className="audit-panel" aria-label="Review audit log">
      <div className="section-title">
        <h2>Audit Log</h2>
      </div>
      <div className="audit-list">
        {logs.map((log) => (
          <div className="audit-item" key={log.id}>
            <strong>{log.action.replaceAll("_", " ")}</strong>
            <span>{new Date(log.created_at).toLocaleString()}</span>
            {log.changed_fields.map((field) => (
              <p key={field}>
                {field}: {valueText(log.old_values[field])} {"->"} {valueText(log.new_values[field])}
              </p>
            ))}
          </div>
        ))}
        {logs.length === 0 ? <p className="muted">No review edits recorded for this ticket.</p> : null}
      </div>
    </section>
  );
}
