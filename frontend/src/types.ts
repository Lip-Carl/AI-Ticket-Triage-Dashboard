export type TicketStatus = "PENDING" | "REVIEWED" | "ESCALATED";
export type DemoRole = "Reviewer" | "Manager" | "Admin";
export type Priority = "LOW" | "MEDIUM" | "HIGH" | "URGENT";
export type Category =
  | "BILLING"
  | "BUG"
  | "FEATURE_REQUEST"
  | "ACCOUNT_ACCESS"
  | "PERFORMANCE"
  | "INTEGRATION"
  | "GENERAL_SUPPORT";
export type AssignedTeam = "Billing" | "Engineering" | "Product" | "Support" | "Infrastructure";

export const statuses: TicketStatus[] = ["PENDING", "REVIEWED", "ESCALATED"];
export const priorities: Priority[] = ["LOW", "MEDIUM", "HIGH", "URGENT"];
export const categories: Category[] = [
  "BILLING",
  "BUG",
  "FEATURE_REQUEST",
  "ACCOUNT_ACCESS",
  "PERFORMANCE",
  "INTEGRATION",
  "GENERAL_SUPPORT",
];
export const assignedTeams: AssignedTeam[] = ["Billing", "Engineering", "Product", "Support", "Infrastructure"];

export type Ticket = {
  ticket_id: string;
  customer_plan: string;
  subject: string;
  message: string;
  channel: string;
  created_at: string;
  status: TicketStatus;
  priority: Priority | null;
  category: Category | null;
  assigned_team: AssignedTeam | null;
  summary: string | null;
  suggested_reply: string | null;
  confidence_score: number | null;
  ai_model: string | null;
  prompt_version: string | null;
  latency_ms: number | null;
  token_estimate: number | null;
  triaged_at: string | null;
  reviewed_at: string | null;
  updated_at: string;
};

export type TicketFilters = {
  category?: Category | "";
  priority?: Priority | "";
  status?: TicketStatus | "";
  assigned_team?: AssignedTeam | "";
  search?: string;
  sort_by?: "created_at" | "priority" | "confidence_score" | "status" | "category" | "assigned_team";
  sort_dir?: "asc" | "desc";
  limit?: number;
  offset?: number;
};

export type TicketListResponse = {
  items: Ticket[];
  total: number;
  limit: number;
  offset: number;
};

export type ImportResult = {
  imported: number;
  skipped: number;
  errors: string[];
  batch_id: string | null;
  dry_run: boolean;
  total_rows: number;
  valid_rows: number;
  idempotency_key: string | null;
  duplicate_ticket_ids: string[];
};

export type Analytics = {
  ticket_volume_by_category: Record<string, number>;
  priority_breakdown: Record<string, number>;
  average_confidence_score: number | null;
  review_queue_count: number;
  escalated_tickets_count: number;
  top_recurring_issue_keywords: Array<{ keyword: string; count: number }>;
};

export type TicketCreatePayload = {
  customer_plan: string;
  subject: string;
  message: string;
  channel: string;
};

export type TicketReviewPayload = {
  status?: TicketStatus;
  priority?: Priority;
  category?: Category;
  assigned_team?: AssignedTeam;
  summary?: string;
  suggested_reply?: string;
  confidence_score?: number;
};

export type PromptConfig = {
  version: string;
  template: string;
  is_active: boolean;
  created_at: string;
};

export type TriageRun = {
  run_id: string;
  mode: string;
  model: string;
  prompt_version: string;
  processed_count: number;
  failed_count: number;
  average_latency_ms: number | null;
  started_at: string;
  finished_at: string | null;
};

export type TriageJobTicket = {
  id: number;
  job_id: string;
  ticket_id: string;
  status: "PENDING" | "SUCCEEDED" | "FAILED" | "SKIPPED";
  failure_reason: string | null;
  retry_count: number;
  latency_ms: number | null;
  updated_at: string;
};

export type TriageJob = {
  job_id: string;
  status: "QUEUED" | "RUNNING" | "COMPLETED" | "FAILED" | "CANCELLED";
  mode: string;
  model: string;
  prompt_version: string;
  total_count: number;
  processed_count: number;
  failed_count: number;
  cancel_requested: boolean;
  retry_of_job_id: string | null;
  created_at: string;
  started_at: string | null;
  finished_at: string | null;
  tickets: TriageJobTicket[];
};

export type Observability = {
  total_token_estimate: number;
  estimated_cost_usd: number;
  average_latency_ms: number | null;
  p50_latency_ms: number | null;
  p95_latency_ms: number | null;
  confidence_distribution: Record<string, number>;
  job_status_breakdown: Record<string, number>;
  triage_run_failure_rate: number;
};

export type PromptExperiment = {
  experiment_id: string;
  name: string;
  baseline_prompt_version: string;
  candidate_prompt_version: string;
  sample_size: number;
  baseline_category_accuracy: number;
  candidate_category_accuracy: number;
  baseline_priority_accuracy: number;
  candidate_priority_accuracy: number;
  baseline_avg_confidence: number;
  candidate_avg_confidence: number;
  baseline_token_estimate: number;
  candidate_token_estimate: number;
  created_at: string;
};

export type ReviewAuditLog = {
  id: number;
  ticket_id: string;
  action: string;
  changed_fields: string[];
  old_values: Record<string, unknown>;
  new_values: Record<string, unknown>;
  created_at: string;
};
