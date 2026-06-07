from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True)
class TicketForTriage:
    ticket_id: str
    customer_plan: str
    subject: str
    message: str
    channel: str
    created_at: datetime


@dataclass(frozen=True)
class TriageResult:
    category: str
    priority: str
    assigned_team: str
    summary: str
    suggested_reply: str
    confidence_score: float
    model: str
    prompt_version: str
    token_estimate: int


class AIProvider:
    def triage(self, ticket: TicketForTriage, prompt_template: str, prompt_version: str) -> TriageResult:
        raise NotImplementedError
