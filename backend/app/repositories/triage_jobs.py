from uuid import uuid4

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import TriageJob, TriageJobStatus, TriageJobTicket, TriageJobTicketStatus, utc_now


class TriageJobRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(
        self,
        *,
        ticket_ids: list[str],
        mode: str,
        model: str,
        prompt_version: str,
        retry_of_job_id: str | None = None,
    ) -> TriageJob:
        job = TriageJob(
            job_id=f"JOB-{uuid4().hex[:12].upper()}",
            mode=mode,
            model=model,
            prompt_version=prompt_version,
            total_count=len(ticket_ids),
            retry_of_job_id=retry_of_job_id,
        )
        self.db.add(job)
        self.db.flush()
        for ticket_id in ticket_ids:
            self.db.add(TriageJobTicket(job_id=job.job_id, ticket_id=ticket_id))
        self.db.commit()
        self.db.refresh(job)
        return job

    def get(self, job_id: str) -> TriageJob | None:
        return self.db.get(TriageJob, job_id)

    def get_with_tickets(self, job_id: str) -> tuple[TriageJob | None, list[TriageJobTicket]]:
        job = self.get(job_id)
        if not job:
            return None, []
        return job, self.job_tickets(job_id)

    def job_tickets(self, job_id: str) -> list[TriageJobTicket]:
        return self.db.execute(
            select(TriageJobTicket).where(TriageJobTicket.job_id == job_id).order_by(TriageJobTicket.id.asc())
        ).scalars().all()

    def failed_ticket_ids(self, job_id: str) -> list[str]:
        return [
            row.ticket_id
            for row in self.db.execute(
                select(TriageJobTicket).where(
                    TriageJobTicket.job_id == job_id,
                    TriageJobTicket.status == TriageJobTicketStatus.FAILED.value,
                )
            ).scalars().all()
        ]

    def list_recent(self, limit: int = 8) -> list[tuple[TriageJob, list[TriageJobTicket]]]:
        jobs = self.db.execute(select(TriageJob).order_by(TriageJob.created_at.desc()).limit(limit)).scalars().all()
        return [(job, self.job_tickets(job.job_id)) for job in jobs]

    def start(self, job: TriageJob) -> None:
        job.status = TriageJobStatus.RUNNING.value
        job.started_at = utc_now()
        self.db.add(job)
        self.db.commit()

    def request_cancel(self, job: TriageJob) -> TriageJob:
        job.cancel_requested = True
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job

    def mark_ticket(self, row: TriageJobTicket, *, status: str, latency_ms: int | None = None, failure_reason: str | None = None) -> None:
        row.status = status
        row.latency_ms = latency_ms
        row.failure_reason = failure_reason
        row.updated_at = utc_now()
        self.db.add(row)
        self.db.flush()

    def finish(self, job: TriageJob, status: str) -> TriageJob:
        counts = self.db.execute(
            select(TriageJobTicket.status, func.count(TriageJobTicket.id))
            .where(TriageJobTicket.job_id == job.job_id)
            .group_by(TriageJobTicket.status)
        ).all()
        by_status = {key: count for key, count in counts}
        job.processed_count = by_status.get(TriageJobTicketStatus.SUCCEEDED.value, 0)
        job.failed_count = by_status.get(TriageJobTicketStatus.FAILED.value, 0)
        job.status = status
        job.finished_at = utc_now()
        self.db.add(job)
        self.db.commit()
        self.db.refresh(job)
        return job
