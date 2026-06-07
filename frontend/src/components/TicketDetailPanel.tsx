import { Save, Sparkles } from "lucide-react";
import { useEffect, useState } from "react";

import { assignedTeams, categories, priorities, statuses, type Ticket, type TicketReviewPayload } from "../types";

type Props = {
  ticket: Ticket | null;
  saving: boolean;
  triaging: boolean;
  onSave: (ticketId: string, payload: TicketReviewPayload) => Promise<void>;
  onTriage: (ticketId: string) => Promise<void>;
};

type FormState = {
  status: Ticket["status"];
  priority: NonNullable<Ticket["priority"]>;
  category: NonNullable<Ticket["category"]>;
  assigned_team: NonNullable<Ticket["assigned_team"]>;
  summary: string;
  suggested_reply: string;
  confidence_score: number;
};

const fallbackForm: FormState = {
  status: "PENDING",
  priority: "MEDIUM",
  category: "GENERAL_SUPPORT",
  assigned_team: "Support",
  summary: "",
  suggested_reply: "",
  confidence_score: 0.6,
};

export function TicketDetailPanel({ ticket, saving, triaging, onSave, onTriage }: Props) {
  const [form, setForm] = useState<FormState>(fallbackForm);

  useEffect(() => {
    if (!ticket) {
      setForm(fallbackForm);
      return;
    }
    setForm({
      status: ticket.status,
      priority: ticket.priority ?? "MEDIUM",
      category: ticket.category ?? "GENERAL_SUPPORT",
      assigned_team: ticket.assigned_team ?? "Support",
      summary: ticket.summary ?? "",
      suggested_reply: ticket.suggested_reply ?? "",
      confidence_score: ticket.confidence_score ?? 0.6,
    });
  }, [ticket]);

  if (!ticket) {
    return (
      <aside className="detail-panel">
        <div className="empty-detail">
          <h2>Select a Ticket</h2>
          <p>Review classification, ownership, and reply draft from the queue.</p>
        </div>
      </aside>
    );
  }

  return (
    <aside className="detail-panel">
      <div className="detail-header">
        <div>
          <span>{ticket.ticket_id}</span>
          <h2>{ticket.subject}</h2>
        </div>
        <button className="icon-button" type="button" title="Run AI triage" disabled={triaging} onClick={() => onTriage(ticket.ticket_id)}>
          <Sparkles size={18} aria-hidden="true" />
        </button>
      </div>

      <div className="message-box">
        <span>{ticket.customer_plan} · {ticket.channel}</span>
        <p>{ticket.message}</p>
      </div>

      <div className="form-grid">
        <label>
          Status
          <select data-testid="review-status" value={form.status} onChange={(event) => setForm({ ...form, status: event.target.value as FormState["status"] })}>
            {statuses.map((status) => (
              <option key={status} value={status}>{status}</option>
            ))}
          </select>
        </label>
        <label>
          Priority
          <select data-testid="review-priority" value={form.priority} onChange={(event) => setForm({ ...form, priority: event.target.value as FormState["priority"] })}>
            {priorities.map((priority) => (
              <option key={priority} value={priority}>{priority}</option>
            ))}
          </select>
        </label>
        <label>
          Category
          <select data-testid="review-category" value={form.category} onChange={(event) => setForm({ ...form, category: event.target.value as FormState["category"] })}>
            {categories.map((category) => (
              <option key={category} value={category}>{category.replaceAll("_", " ")}</option>
            ))}
          </select>
        </label>
        <label>
          Team
          <select data-testid="review-team" value={form.assigned_team} onChange={(event) => setForm({ ...form, assigned_team: event.target.value as FormState["assigned_team"] })}>
            {assignedTeams.map((team) => (
              <option key={team} value={team}>{team}</option>
            ))}
          </select>
        </label>
      </div>

      <label className="field-block">
        Summary
        <textarea data-testid="review-summary" value={form.summary} rows={3} onChange={(event) => setForm({ ...form, summary: event.target.value })} />
      </label>
      <label className="field-block">
        Suggested Reply
        <textarea data-testid="review-reply" value={form.suggested_reply} rows={7} onChange={(event) => setForm({ ...form, suggested_reply: event.target.value })} />
      </label>
      <label className="confidence-control">
        Confidence
        <input
          type="range"
          min="0"
          max="1"
          step="0.01"
          value={form.confidence_score}
          onChange={(event) => setForm({ ...form, confidence_score: Number(event.target.value) })}
        />
        <strong>{Math.round(form.confidence_score * 100)}%</strong>
      </label>

      <div className="metadata">
        <span>Model: {ticket.ai_model ?? "n/a"}</span>
        <span>Prompt: {ticket.prompt_version ?? "n/a"}</span>
        <span>Latency: {ticket.latency_ms ?? 0} ms</span>
        <span>Tokens: {ticket.token_estimate ?? 0}</span>
      </div>

      <button
        className="primary-button full-width"
        data-testid="save-review"
        type="button"
        disabled={saving}
        onClick={() => onSave(ticket.ticket_id, form)}
      >
        <Save size={18} aria-hidden="true" />
        Save Review
      </button>
    </aside>
  );
}
