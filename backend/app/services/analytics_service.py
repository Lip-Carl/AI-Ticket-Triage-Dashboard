import re
from collections import Counter

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Ticket, TicketStatus
from app.schemas import AnalyticsResponse

STOPWORDS = {
    "the",
    "and",
    "are",
    "for",
    "with",
    "this",
    "that",
    "from",
    "have",
    "has",
    "had",
    "our",
    "you",
    "your",
    "can",
    "cannot",
    "does",
    "please",
    "need",
    "needs",
    "not",
    "ticket",
    "issue",
    "support",
    "when",
    "after",
    "into",
    "using",
    "user",
    "users",
    "was",
    "were",
}


class AnalyticsService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_dashboard(self) -> AnalyticsResponse:
        return AnalyticsResponse(
            ticket_volume_by_category=self._group_counts(Ticket.category, "UNTRIAGED"),
            priority_breakdown=self._group_counts(Ticket.priority, "UNTRIAGED"),
            average_confidence_score=self._average_confidence(),
            review_queue_count=self._status_count(TicketStatus.PENDING.value),
            escalated_tickets_count=self._status_count(TicketStatus.ESCALATED.value),
            top_recurring_issue_keywords=self._top_keywords(),
        )

    def _group_counts(self, column, fallback: str) -> dict[str, int]:
        rows = self.db.execute(select(column, func.count(Ticket.ticket_id)).group_by(column)).all()
        return {str(key or fallback): count for key, count in rows}

    def _average_confidence(self) -> float | None:
        value = self.db.execute(select(func.avg(Ticket.confidence_score))).scalar()
        return round(float(value), 3) if value is not None else None

    def _status_count(self, status: str) -> int:
        return self.db.execute(select(func.count(Ticket.ticket_id)).where(Ticket.status == status)).scalar_one()

    def _top_keywords(self) -> list[dict[str, int | str]]:
        rows = self.db.execute(select(Ticket.subject, Ticket.message).limit(2000)).all()
        counter: Counter[str] = Counter()
        for subject, message in rows:
            words = re.findall(r"[a-zA-Z][a-zA-Z\-]{2,}", f"{subject} {message}".lower())
            counter.update(word for word in words if word not in STOPWORDS)
        return [{"keyword": word, "count": count} for word, count in counter.most_common(10)]
