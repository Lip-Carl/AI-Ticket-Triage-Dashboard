from datetime import datetime
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field

from app.models import AssignedTeam, Category, Priority, TicketStatus, TriageJobStatus, TriageJobTicketStatus


def new_ticket_id() -> str:
    return f"TKT-{uuid4().hex[:10].upper()}"


class TicketBase(BaseModel):
    customer_plan: str = Field(min_length=1, max_length=40)
    subject: str = Field(min_length=1, max_length=240)
    message: str = Field(min_length=1, max_length=6000)
    channel: str = Field(min_length=1, max_length=40)
    created_at: datetime | None = None


class TicketCreate(TicketBase):
    ticket_id: str = Field(default_factory=new_ticket_id, min_length=3, max_length=64)


class TicketRead(BaseModel):
    ticket_id: str
    customer_plan: str
    subject: str
    message: str
    channel: str
    created_at: datetime
    status: TicketStatus
    priority: Priority | None
    category: Category | None
    assigned_team: AssignedTeam | None
    summary: str | None
    suggested_reply: str | None
    confidence_score: float | None
    ai_model: str | None
    prompt_version: str | None
    latency_ms: int | None
    token_estimate: int | None
    triaged_at: datetime | None
    reviewed_at: datetime | None
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TicketReviewUpdate(BaseModel):
    status: TicketStatus | None = None
    priority: Priority | None = None
    category: Category | None = None
    assigned_team: AssignedTeam | None = None
    summary: str | None = Field(default=None, max_length=2000)
    suggested_reply: str | None = Field(default=None, max_length=6000)
    confidence_score: float | None = Field(default=None, ge=0, le=1)


class TicketListResponse(BaseModel):
    items: list[TicketRead]
    total: int
    limit: int
    offset: int


class ImportResult(BaseModel):
    imported: int
    skipped: int
    errors: list[str] = Field(default_factory=list)
    batch_id: str | None = None
    dry_run: bool = False
    total_rows: int = 0
    valid_rows: int = 0
    idempotency_key: str | None = None
    duplicate_ticket_ids: list[str] = Field(default_factory=list)


class TriageRunRequest(BaseModel):
    ticket_ids: list[str] | None = None
    limit: int = Field(default=50, ge=1, le=500)


class TriageRunResponse(BaseModel):
    processed: int
    failed: int = 0
    run: "TriageRunRead | None" = None
    tickets: list[TicketRead]


class TriageRunRead(BaseModel):
    run_id: str
    mode: str
    model: str
    prompt_version: str
    processed_count: int
    failed_count: int
    average_latency_ms: float | None
    started_at: datetime
    finished_at: datetime | None

    model_config = ConfigDict(from_attributes=True)


class TriageRunListResponse(BaseModel):
    items: list[TriageRunRead]


class TriageJobCreate(BaseModel):
    ticket_ids: list[str] | None = None
    limit: int = Field(default=100, ge=1, le=1000)


class TriageJobTicketRead(BaseModel):
    id: int
    job_id: str
    ticket_id: str
    status: TriageJobTicketStatus
    failure_reason: str | None
    retry_count: int
    latency_ms: int | None
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class TriageJobRead(BaseModel):
    job_id: str
    status: TriageJobStatus
    mode: str
    model: str
    prompt_version: str
    total_count: int
    processed_count: int
    failed_count: int
    cancel_requested: bool
    retry_of_job_id: str | None
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    tickets: list[TriageJobTicketRead] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class TriageJobListResponse(BaseModel):
    items: list[TriageJobRead]


class ReviewAuditLogRead(BaseModel):
    id: int
    ticket_id: str
    action: str
    changed_fields: list[str]
    old_values: dict[str, Any]
    new_values: dict[str, Any]
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PromptConfigRead(BaseModel):
    version: str
    template: str
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class PromptConfigUpdate(BaseModel):
    version: str = Field(min_length=1, max_length=40)
    template: str = Field(min_length=20, max_length=8000)


class AnalyticsResponse(BaseModel):
    ticket_volume_by_category: dict[str, int]
    priority_breakdown: dict[str, int]
    average_confidence_score: float | None
    review_queue_count: int
    escalated_tickets_count: int
    top_recurring_issue_keywords: list[dict[str, Any]]


class ObservabilityResponse(BaseModel):
    total_token_estimate: int
    estimated_cost_usd: float
    average_latency_ms: float | None
    p50_latency_ms: float | None
    p95_latency_ms: float | None
    confidence_distribution: dict[str, int]
    job_status_breakdown: dict[str, int]
    triage_run_failure_rate: float


class PromptExperimentCreate(BaseModel):
    name: str = Field(default="Prompt comparison", min_length=1, max_length=120)
    candidate_version: str = Field(min_length=1, max_length=40)
    candidate_template: str = Field(min_length=20, max_length=8000)
    sample_size: int = Field(default=100, ge=10, le=1000)


class PromptExperimentRead(BaseModel):
    experiment_id: str
    name: str
    baseline_prompt_version: str
    candidate_prompt_version: str
    sample_size: int
    baseline_category_accuracy: float
    candidate_category_accuracy: float
    baseline_priority_accuracy: float
    candidate_priority_accuracy: float
    baseline_avg_confidence: float
    candidate_avg_confidence: float
    baseline_token_estimate: int
    candidate_token_estimate: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
