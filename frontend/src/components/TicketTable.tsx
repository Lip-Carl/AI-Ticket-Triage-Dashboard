import { CircleAlert, CircleCheck, CircleDot } from "lucide-react";

import { LoadingSkeleton } from "./LoadingSkeleton";
import type { Ticket } from "../types";

type Props = {
  tickets: Ticket[];
  selectedTicketId: string | null;
  loading: boolean;
  onSelect: (ticketId: string) => void;
};

function statusIcon(status: Ticket["status"]) {
  if (status === "REVIEWED") {
    return <CircleCheck size={16} aria-hidden="true" />;
  }
  if (status === "ESCALATED") {
    return <CircleAlert size={16} aria-hidden="true" />;
  }
  return <CircleDot size={16} aria-hidden="true" />;
}

export function TicketTable({ tickets, selectedTicketId, loading, onSelect }: Props) {
  return (
    <div className="table-shell">
      <table>
        <thead>
          <tr>
            <th>Ticket</th>
            <th>Plan</th>
            <th>Category</th>
            <th>Priority</th>
            <th>Team</th>
            <th>Status</th>
            <th>Confidence</th>
          </tr>
        </thead>
        <tbody>
          {tickets.map((ticket) => (
            <tr
              className={ticket.ticket_id === selectedTicketId ? "selected" : ""}
              key={ticket.ticket_id}
              onClick={() => onSelect(ticket.ticket_id)}
            >
              <td>
                <button className="ticket-button" type="button" title={`Open ${ticket.ticket_id}`}>
                  <strong>{ticket.subject}</strong>
                  <span>{ticket.ticket_id}</span>
                </button>
              </td>
              <td>{ticket.customer_plan}</td>
              <td>{ticket.category?.replaceAll("_", " ") ?? "Untriaged"}</td>
              <td>
                <span className="pill" data-priority={ticket.priority ?? "NONE"}>
                  {ticket.priority ?? "n/a"}
                </span>
              </td>
              <td>{ticket.assigned_team ?? "n/a"}</td>
              <td>
                <span className="status">
                  {statusIcon(ticket.status)}
                  {ticket.status}
                </span>
              </td>
              <td>{ticket.confidence_score == null ? "n/a" : `${Math.round(ticket.confidence_score * 100)}%`}</td>
            </tr>
          ))}
        </tbody>
      </table>
      {loading ? <LoadingSkeleton rows={6} /> : null}
      {!loading && tickets.length === 0 ? <div className="table-state">No tickets match the current filters.</div> : null}
    </div>
  );
}
