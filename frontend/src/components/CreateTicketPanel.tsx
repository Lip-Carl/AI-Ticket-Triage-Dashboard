import { Plus } from "lucide-react";
import { useState } from "react";

import type { TicketCreatePayload } from "../types";

type Props = {
  creating: boolean;
  onCreate: (payload: TicketCreatePayload) => Promise<void>;
};

const initialForm: TicketCreatePayload = {
  customer_plan: "Pro",
  subject: "",
  message: "",
  channel: "email",
};

export function CreateTicketPanel({ creating, onCreate }: Props) {
  const [form, setForm] = useState<TicketCreatePayload>(initialForm);

  async function submit() {
    await onCreate(form);
    setForm(initialForm);
  }

  return (
    <section className="create-panel" aria-label="Create ticket">
      <div className="form-grid compact">
        <label>
          Plan
          <select value={form.customer_plan} onChange={(event) => setForm({ ...form, customer_plan: event.target.value })}>
            {["Starter", "Pro", "Business", "Enterprise"].map((plan) => (
              <option key={plan} value={plan}>{plan}</option>
            ))}
          </select>
        </label>
        <label>
          Channel
          <select value={form.channel} onChange={(event) => setForm({ ...form, channel: event.target.value })}>
            {["email", "chat", "web", "slack"].map((channel) => (
              <option key={channel} value={channel}>{channel}</option>
            ))}
          </select>
        </label>
      </div>
      <label className="field-block">
        Subject
        <input value={form.subject} onChange={(event) => setForm({ ...form, subject: event.target.value })} />
      </label>
      <label className="field-block">
        Message
        <textarea value={form.message} rows={4} onChange={(event) => setForm({ ...form, message: event.target.value })} />
      </label>
      <button className="primary-button full-width" type="button" disabled={creating || !form.subject || !form.message} onClick={submit}>
        <Plus size={18} aria-hidden="true" />
        Create Ticket
      </button>
    </section>
  );
}
