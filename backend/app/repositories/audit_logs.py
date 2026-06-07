from __future__ import annotations

import json
from typing import Any

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import ReviewAuditLog


class AuditLogRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        ticket_id: str,
        action: str,
        changed_fields: list[str],
        old_values: dict[str, Any],
        new_values: dict[str, Any],
    ) -> ReviewAuditLog:
        log = ReviewAuditLog(
            ticket_id=ticket_id,
            action=action,
            changed_fields=json.dumps(changed_fields),
            old_values=json.dumps(old_values),
            new_values=json.dumps(new_values),
        )
        self.db.add(log)
        self.db.commit()
        self.db.refresh(log)
        return log

    def for_ticket(self, ticket_id: str) -> list[dict[str, Any]]:
        rows = self.db.execute(
            select(ReviewAuditLog)
            .where(ReviewAuditLog.ticket_id == ticket_id)
            .order_by(ReviewAuditLog.created_at.desc())
        ).scalars().all()
        return [
            {
                "id": row.id,
                "ticket_id": row.ticket_id,
                "action": row.action,
                "changed_fields": json.loads(row.changed_fields),
                "old_values": json.loads(row.old_values),
                "new_values": json.loads(row.new_values),
                "created_at": row.created_at,
            }
            for row in rows
        ]
