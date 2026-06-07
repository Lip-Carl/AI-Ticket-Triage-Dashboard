from __future__ import annotations

from collections.abc import Iterable
from datetime import datetime

from sqlalchemy import Select, asc, desc, func, or_, select
from sqlalchemy.orm import Session

from app.models import Ticket, TicketStatus, utc_now
from app.schemas import TicketCreate, TicketReviewUpdate


class TicketRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, payload: TicketCreate) -> Ticket:
        ticket = Ticket(
            ticket_id=payload.ticket_id,
            customer_plan=payload.customer_plan,
            subject=payload.subject,
            message=payload.message,
            channel=payload.channel,
            created_at=payload.created_at or utc_now(),
            status=TicketStatus.PENDING.value,
        )
        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)
        return ticket

    def bulk_create_skip_existing(self, payloads: Iterable[TicketCreate]) -> tuple[int, int, list[str]]:
        imported = 0
        skipped = 0
        errors: list[str] = []
        for payload in payloads:
            if self.get(payload.ticket_id):
                skipped += 1
                continue
            try:
                ticket = Ticket(
                    ticket_id=payload.ticket_id,
                    customer_plan=payload.customer_plan,
                    subject=payload.subject,
                    message=payload.message,
                    channel=payload.channel,
                    created_at=payload.created_at or utc_now(),
                    status=TicketStatus.PENDING.value,
                )
                self.db.add(ticket)
                imported += 1
            except Exception as exc:  # pragma: no cover - defensive SQLAlchemy guard
                errors.append(f"{payload.ticket_id}: {exc}")
        self.db.commit()
        return imported, skipped, errors

    def get(self, ticket_id: str) -> Ticket | None:
        return self.db.get(Ticket, ticket_id)

    def list(
        self,
        *,
        category: str | None = None,
        priority: str | None = None,
        status: str | None = None,
        assigned_team: str | None = None,
        search: str | None = None,
        sort_by: str = "created_at",
        sort_dir: str = "desc",
        limit: int = 100,
        offset: int = 0,
    ) -> tuple[list[Ticket], int]:
        query = select(Ticket)
        query = self._apply_filters(query, category, priority, status, assigned_team)
        if search:
            pattern = f"%{search.strip()}%"
            query = query.where(
                or_(
                    Ticket.ticket_id.ilike(pattern),
                    Ticket.subject.ilike(pattern),
                    Ticket.message.ilike(pattern),
                    Ticket.customer_plan.ilike(pattern),
                )
            )
        sort_column = self._sort_column(sort_by)
        order_clause = asc(sort_column) if sort_dir == "asc" else desc(sort_column)
        total = self.db.execute(select(func.count()).select_from(query.subquery())).scalar_one()
        rows = self.db.execute(
            query.order_by(order_clause, Ticket.ticket_id.asc()).limit(limit).offset(offset)
        ).scalars().all()
        return rows, total

    def by_ids(self, ticket_ids: Iterable[str]) -> list[Ticket]:
        ids = list(ticket_ids)
        if not ids:
            return []
        return self.db.execute(select(Ticket).where(Ticket.ticket_id.in_(ids))).scalars().all()

    def triage_candidates(self, limit: int) -> list[Ticket]:
        return self.db.execute(
            select(Ticket)
            .where(Ticket.status == TicketStatus.PENDING.value)
            .order_by(Ticket.created_at.desc())
            .limit(limit)
        ).scalars().all()

    def update_review(self, ticket: Ticket, payload: TicketReviewUpdate) -> Ticket:
        data = payload.model_dump(exclude_unset=True)
        for key, value in data.items():
            setattr(ticket, key, value.value if hasattr(value, "value") else value)
        if payload.status in {TicketStatus.REVIEWED, TicketStatus.ESCALATED}:
            ticket.reviewed_at = utc_now()
        ticket.updated_at = utc_now()
        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)
        return ticket

    def save_triage_result(
        self,
        ticket: Ticket,
        *,
        category: str,
        priority: str,
        assigned_team: str,
        summary: str,
        suggested_reply: str,
        confidence_score: float,
        ai_model: str,
        prompt_version: str,
        latency_ms: int,
        token_estimate: int,
        triaged_at: datetime,
    ) -> Ticket:
        ticket.category = category
        ticket.priority = priority
        ticket.assigned_team = assigned_team
        ticket.summary = summary
        ticket.suggested_reply = suggested_reply
        ticket.confidence_score = confidence_score
        ticket.ai_model = ai_model
        ticket.prompt_version = prompt_version
        ticket.latency_ms = latency_ms
        ticket.token_estimate = token_estimate
        ticket.triaged_at = triaged_at
        ticket.updated_at = utc_now()
        self.db.add(ticket)
        self.db.commit()
        self.db.refresh(ticket)
        return ticket

    def _apply_filters(
        self,
        query: Select[tuple[Ticket]],
        category: str | None,
        priority: str | None,
        status: str | None,
        assigned_team: str | None,
    ) -> Select[tuple[Ticket]]:
        if category:
            query = query.where(Ticket.category == category)
        if priority:
            query = query.where(Ticket.priority == priority)
        if status:
            query = query.where(Ticket.status == status)
        if assigned_team:
            query = query.where(Ticket.assigned_team == assigned_team)
        return query

    def _sort_column(self, sort_by: str):
        allowed = {
            "created_at": Ticket.created_at,
            "priority": Ticket.priority,
            "confidence_score": Ticket.confidence_score,
            "status": Ticket.status,
            "category": Ticket.category,
            "assigned_team": Ticket.assigned_team,
        }
        return allowed.get(sort_by, Ticket.created_at)
