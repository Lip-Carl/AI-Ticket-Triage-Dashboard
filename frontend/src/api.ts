import type {
  Analytics,
  DemoRole,
  ImportResult,
  Observability,
  PromptConfig,
  PromptExperiment,
  ReviewAuditLog,
  Ticket,
  TicketCreatePayload,
  TicketFilters,
  TicketListResponse,
  TicketReviewPayload,
  TriageRun,
  TriageJob,
} from "./types";

const API_BASE = (import.meta.env.VITE_API_URL ?? "http://localhost:8000").replace(/\/$/, "");

function headers(role?: DemoRole, extra?: HeadersInit): HeadersInit {
  return { ...(extra ?? {}), "X-Demo-Role": role ?? "Admin" };
}

async function request<T>(path: string, init?: RequestInit, role?: DemoRole): Promise<T> {
  const response = await fetch(`${API_BASE}${path}`, init);
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    const message = typeof body.detail === "string" ? body.detail : `Request failed with ${response.status}`;
    throw new Error(message);
  }
  return response.json() as Promise<T>;
}

export async function fetchTickets(filters: TicketFilters): Promise<TicketListResponse> {
  const params = new URLSearchParams({
    limit: String(filters.limit ?? 50),
    offset: String(filters.offset ?? 0),
    sort_by: filters.sort_by ?? "created_at",
    sort_dir: filters.sort_dir ?? "desc",
  });
  Object.entries(filters).forEach(([key, value]) => {
    if (value !== undefined && value !== "" && key !== "limit" && key !== "offset") {
      params.set(key, String(value));
    }
  });
  return request<TicketListResponse>(`/api/tickets?${params.toString()}`);
}

export async function createTicket(payload: TicketCreatePayload): Promise<Ticket> {
  return request<Ticket>("/api/tickets", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}

export async function importTickets(file: File): Promise<ImportResult> {
  const formData = new FormData();
  formData.append("file", file);
  return request<ImportResult>("/api/tickets/import", {
    method: "POST",
    body: formData,
  });
}

export async function importTicketsAdvanced(file: File, options: { dryRun: boolean; idempotencyKey?: string }): Promise<ImportResult> {
  const formData = new FormData();
  formData.append("file", file);
  const params = new URLSearchParams();
  if (options.dryRun) params.set("dry_run", "true");
  if (options.idempotencyKey) params.set("idempotency_key", options.idempotencyKey);
  return request<ImportResult>(`/api/tickets/import?${params.toString()}`, {
    method: "POST",
    body: formData,
  });
}

export async function runTriage(ticketIds?: string[]): Promise<{ processed: number; tickets: Ticket[] }> {
  return request<{ processed: number; tickets: Ticket[] }>("/api/triage/run", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(ticketIds?.length ? { ticket_ids: ticketIds, limit: ticketIds.length } : { limit: 100 }),
  });
}

export async function updateReview(ticketId: string, payload: TicketReviewPayload): Promise<Ticket> {
  const role = (localStorage.getItem("demoRole") as DemoRole | null) ?? "Admin";
  return request<Ticket>(`/api/tickets/${encodeURIComponent(ticketId)}/review`, {
    method: "PATCH",
    headers: headers(role, { "Content-Type": "application/json" }),
    body: JSON.stringify(payload),
  });
}

export async function fetchAnalytics(): Promise<Analytics> {
  return request<Analytics>("/api/analytics");
}

export async function fetchPromptConfig(): Promise<PromptConfig> {
  return request<PromptConfig>("/api/prompt-config");
}

export async function updatePromptConfig(payload: { version: string; template: string }): Promise<PromptConfig> {
  const role = (localStorage.getItem("demoRole") as DemoRole | null) ?? "Admin";
  return request<PromptConfig>("/api/prompt-config", {
    method: "PUT",
    headers: headers(role, { "Content-Type": "application/json" }),
    body: JSON.stringify(payload),
  });
}

export async function fetchTriageRuns(): Promise<TriageRun[]> {
  const response = await request<{ items: TriageRun[] }>("/api/triage/runs?limit=8");
  return response.items;
}

export async function fetchAuditLogs(ticketId: string): Promise<ReviewAuditLog[]> {
  return request<ReviewAuditLog[]>(`/api/tickets/${encodeURIComponent(ticketId)}/audit-logs`);
}

export async function createTriageJob(ticketIds?: string[]): Promise<TriageJob> {
  return request<TriageJob>("/api/triage/jobs", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(ticketIds?.length ? { ticket_ids: ticketIds, limit: ticketIds.length } : { limit: 100 }),
  });
}

export async function fetchTriageJobs(): Promise<TriageJob[]> {
  const response = await request<{ items: TriageJob[] }>("/api/triage/jobs?limit=8");
  return response.items;
}

export async function cancelTriageJob(jobId: string): Promise<TriageJob> {
  return request<TriageJob>(`/api/triage/jobs/${encodeURIComponent(jobId)}/cancel`, { method: "POST" });
}

export async function retryFailedTriageJob(jobId: string): Promise<TriageJob> {
  return request<TriageJob>(`/api/triage/jobs/${encodeURIComponent(jobId)}/retry-failed`, { method: "POST" });
}

export async function fetchObservability(): Promise<Observability> {
  return request<Observability>("/api/analytics/observability");
}

export async function createPromptExperiment(payload: {
  name: string;
  candidate_version: string;
  candidate_template: string;
  sample_size: number;
}): Promise<PromptExperiment> {
  const role = (localStorage.getItem("demoRole") as DemoRole | null) ?? "Admin";
  return request<PromptExperiment>("/api/prompt-config/experiments", {
    method: "POST",
    headers: headers(role, { "Content-Type": "application/json" }),
    body: JSON.stringify(payload),
  });
}

export async function fetchPromptExperiments(): Promise<PromptExperiment[]> {
  return request<PromptExperiment[]>("/api/prompt-config/experiments");
}
