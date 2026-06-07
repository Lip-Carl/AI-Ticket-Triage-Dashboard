import { AlertTriangle, CheckCircle2, Gauge, Inbox, Percent } from "lucide-react";

import type { Analytics } from "../types";

type Props = {
  analytics: Analytics | null;
};

function formatPercent(value: number | null | undefined): string {
  if (value == null) {
    return "n/a";
  }
  return `${Math.round(value * 100)}%`;
}

export function KpiStrip({ analytics }: Props) {
  const items = [
    {
      label: "Review queue",
      value: analytics?.review_queue_count ?? 0,
      icon: Inbox,
      tone: "blue",
    },
    {
      label: "Escalated",
      value: analytics?.escalated_tickets_count ?? 0,
      icon: AlertTriangle,
      tone: "red",
    },
    {
      label: "Avg confidence",
      value: formatPercent(analytics?.average_confidence_score),
      icon: Percent,
      tone: "green",
    },
    {
      label: "High priority",
      value: (analytics?.priority_breakdown.HIGH ?? 0) + (analytics?.priority_breakdown.URGENT ?? 0),
      icon: Gauge,
      tone: "amber",
    },
    {
      label: "Reviewed",
      value: analytics ? Math.max(0, Object.values(analytics.ticket_volume_by_category).reduce((a, b) => a + b, 0) - analytics.review_queue_count) : 0,
      icon: CheckCircle2,
      tone: "gray",
    },
  ];

  return (
    <section className="kpi-strip" aria-label="Ticket metrics">
      {items.map((item) => {
        const Icon = item.icon;
        return (
          <div className="kpi" data-tone={item.tone} key={item.label}>
            <Icon size={18} aria-hidden="true" />
            <div>
              <span>{item.label}</span>
              <strong>{item.value}</strong>
            </div>
          </div>
        );
      })}
    </section>
  );
}
