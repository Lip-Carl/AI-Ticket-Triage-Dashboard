import csv
from datetime import datetime
from io import StringIO

from fastapi import HTTPException, UploadFile, status
from pydantic import ValidationError
from sqlalchemy.orm import Session

from app.repositories.audit_logs import AuditLogRepository
from app.repositories.import_batches import ImportBatchRepository
from app.repositories.tickets import TicketRepository
from app.schemas import ImportResult, TicketCreate, TicketRead, TicketReviewUpdate

MAX_IMPORT_ROWS = 5000


class TicketService:
    def __init__(self, db: Session) -> None:
        self.repo = TicketRepository(db)
        self.import_batches = ImportBatchRepository(db)

    def create_ticket(self, payload: TicketCreate):
        if self.repo.get(payload.ticket_id):
            raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="ticket_id already exists")
        return self.repo.create(payload)

    async def import_csv(self, file: UploadFile, *, dry_run: bool = False, idempotency_key: str | None = None) -> ImportResult:
        if not file.filename.lower().endswith(".csv"):
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only CSV files are supported")
        previous = self.import_batches.get_by_key(idempotency_key)
        if previous and not dry_run:
            return ImportResult(
                imported=previous.imported_count,
                skipped=previous.skipped_count,
                errors=[],
                batch_id=previous.batch_id,
                dry_run=previous.dry_run,
                total_rows=previous.total_rows,
                valid_rows=previous.valid_rows,
                idempotency_key=previous.idempotency_key,
            )
        content = await file.read()
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="CSV must be UTF-8 encoded") from exc

        reader = csv.DictReader(StringIO(text))
        required = {"ticket_id", "customer_plan", "subject", "message", "channel", "created_at"}
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"CSV must include columns: {', '.join(sorted(required))}",
            )

        payloads: list[TicketCreate] = []
        errors: list[str] = []
        duplicate_ticket_ids: list[str] = []
        total_rows = 0
        for row_number, row in enumerate(reader, start=2):
            total_rows += 1
            if row_number > MAX_IMPORT_ROWS + 1:
                errors.append(f"row {row_number}: import limit of {MAX_IMPORT_ROWS} rows reached")
                break
            try:
                payload = TicketCreate(
                    ticket_id=row["ticket_id"],
                    customer_plan=row["customer_plan"],
                    subject=row["subject"],
                    message=row["message"],
                    channel=row["channel"],
                    created_at=self._parse_datetime(row.get("created_at")),
                )
                if self.repo.get(payload.ticket_id):
                    duplicate_ticket_ids.append(payload.ticket_id)
                payloads.append(payload)
            except (ValidationError, ValueError) as exc:
                errors.append(f"row {row_number}: {exc}")
        if dry_run:
            imported = 0
            skipped = len(duplicate_ticket_ids)
            repo_errors: list[str] = []
        else:
            imported, skipped, repo_errors = self.repo.bulk_create_skip_existing(payloads)
        all_errors = errors + repo_errors
        batch = self.import_batches.create(
            filename=file.filename,
            idempotency_key=idempotency_key,
            dry_run=dry_run,
            total_rows=total_rows,
            valid_rows=len(payloads),
            imported_count=imported,
            skipped_count=skipped,
            error_count=len(all_errors),
        )
        return ImportResult(
            imported=imported,
            skipped=skipped,
            errors=all_errors,
            batch_id=batch.batch_id,
            dry_run=dry_run,
            total_rows=total_rows,
            valid_rows=len(payloads),
            idempotency_key=idempotency_key,
            duplicate_ticket_ids=duplicate_ticket_ids[:50],
        )

    def list_tickets(
        self,
        *,
        category: str | None,
        priority: str | None,
        status: str | None,
        assigned_team: str | None,
        search: str | None,
        sort_by: str,
        sort_dir: str,
        limit: int,
        offset: int,
    ) -> tuple[list[TicketRead], int]:
        return self.repo.list(
            category=category,
            priority=priority,
            status=status,
            assigned_team=assigned_team,
            search=search,
            sort_by=sort_by,
            sort_dir=sort_dir,
            limit=limit,
            offset=offset,
        )

    def update_review(self, ticket_id: str, payload: TicketReviewUpdate):
        ticket = self.repo.get(ticket_id)
        if not ticket:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
        old_values = self._snapshot_review_fields(ticket)
        updated = self.repo.update_review(ticket, payload)
        new_values = self._snapshot_review_fields(updated)
        changed_fields = [key for key, old_value in old_values.items() if old_value != new_values[key]]
        if changed_fields:
            AuditLogRepository(self.repo.db).create(
                ticket_id=ticket_id,
                action="review_update",
                changed_fields=changed_fields,
                old_values={key: old_values[key] for key in changed_fields},
                new_values={key: new_values[key] for key in changed_fields},
            )
        return updated

    def list_audit_logs(self, ticket_id: str):
        if not self.repo.get(ticket_id):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Ticket not found")
        return AuditLogRepository(self.repo.db).for_ticket(ticket_id)

    def _parse_datetime(self, value: str | None) -> datetime | None:
        if not value:
            return None
        return datetime.fromisoformat(value.replace("Z", "+00:00"))

    def _snapshot_review_fields(self, ticket) -> dict[str, str | float | None]:
        return {
            "status": ticket.status,
            "priority": ticket.priority,
            "category": ticket.category,
            "assigned_team": ticket.assigned_team,
            "summary": ticket.summary,
            "suggested_reply": ticket.suggested_reply,
            "confidence_score": ticket.confidence_score,
        }
