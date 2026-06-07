from time import perf_counter, sleep

from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from app.ai.base import TicketForTriage
from app.ai.mock_provider import MockAIProvider
from app.ai.openai_provider import OpenAICompatibleProvider
from app.config import get_settings
from app.database import SessionLocal
from app.models import TriageJobStatus, TriageJobTicketStatus, utc_now
from app.repositories.prompts import PromptRepository
from app.repositories.tickets import TicketRepository
from app.repositories.triage_jobs import TriageJobRepository
from app.repositories.triage_runs import TriageRunRepository
from app.schemas import TriageJobRead


class TriageService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.ticket_repo = TicketRepository(db)
        self.prompt_repo = PromptRepository(db)
        self.run_repo = TriageRunRepository(db)
        self.job_repo = TriageJobRepository(db)
        self.settings = get_settings()

    def run(self, ticket_ids: list[str] | None, limit: int):
        prompt = self.prompt_repo.ensure_default()
        provider = self._provider()
        mode = "mock" if isinstance(provider, MockAIProvider) else "real"
        model = getattr(provider, "model_name", getattr(provider, "model", "unknown"))
        run = self.run_repo.start(mode=mode, model=model, prompt_version=prompt.version)
        tickets = self.ticket_repo.by_ids(ticket_ids) if ticket_ids else self.ticket_repo.triage_candidates(limit)
        updated = []
        failed_count = 0
        latencies: list[int] = []
        for ticket in tickets[:limit]:
            started = perf_counter()
            try:
                result = self._triage_ticket(provider, ticket, prompt.template, prompt.version)
                latency_ms = round((perf_counter() - started) * 1000)
                latencies.append(latency_ms)
                updated.append(
                    self.ticket_repo.save_triage_result(
                        ticket,
                        category=result.category,
                        priority=result.priority,
                        assigned_team=result.assigned_team,
                        summary=result.summary,
                        suggested_reply=result.suggested_reply,
                        confidence_score=result.confidence_score,
                        ai_model=result.model,
                        prompt_version=result.prompt_version,
                        latency_ms=latency_ms,
                        token_estimate=result.token_estimate,
                        triaged_at=utc_now(),
                    )
                )
            except Exception:
                failed_count += 1
        finished_run = self.run_repo.finish(
            run,
            processed_count=len(updated),
            failed_count=failed_count,
            latencies=latencies,
        )
        return updated, finished_run

    def create_job(self, ticket_ids: list[str] | None, limit: int):
        prompt = self.prompt_repo.ensure_default()
        provider = self._provider()
        mode = "mock" if isinstance(provider, MockAIProvider) else "real"
        model = getattr(provider, "model_name", getattr(provider, "model", "unknown"))
        tickets = self.ticket_repo.by_ids(ticket_ids) if ticket_ids else self.ticket_repo.triage_candidates(limit)
        return self.job_repo.create(
            ticket_ids=[ticket.ticket_id for ticket in tickets[:limit]],
            mode=mode,
            model=model,
            prompt_version=prompt.version,
        )

    def get_job(self, job_id: str):
        job, rows = self.job_repo.get_with_tickets(job_id)
        if not job:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Triage job not found")
        return self._job_read(job, rows)

    def list_jobs(self, limit: int = 8):
        return [self._job_read(job, rows) for job, rows in self.job_repo.list_recent(limit=limit)]

    def cancel_job(self, job_id: str):
        job = self.job_repo.get(job_id)
        if not job:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Triage job not found")
        return self.job_repo.request_cancel(job)

    def create_retry_failed_job(self, job_id: str):
        job = self.job_repo.get(job_id)
        if not job:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Triage job not found")
        failed_ticket_ids = self.job_repo.failed_ticket_ids(job_id)
        if not failed_ticket_ids:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="No failed tickets to retry")
        prompt = self.prompt_repo.ensure_default()
        provider = self._provider()
        mode = "mock" if isinstance(provider, MockAIProvider) else "real"
        model = getattr(provider, "model_name", getattr(provider, "model", "unknown"))
        return self.job_repo.create(
            ticket_ids=failed_ticket_ids,
            mode=mode,
            model=model,
            prompt_version=prompt.version,
            retry_of_job_id=job_id,
        )

    def _job_read(self, job, rows) -> TriageJobRead:
        return TriageJobRead.model_validate({**job.__dict__, "tickets": rows})

    def _triage_ticket(self, provider, ticket, prompt_template: str, prompt_version: str):
        triage_ticket = TicketForTriage(
            ticket_id=ticket.ticket_id,
            customer_plan=ticket.customer_plan,
            subject=ticket.subject,
            message=ticket.message,
            channel=ticket.channel,
            created_at=ticket.created_at,
        )
        return provider.triage(triage_ticket, prompt_template, prompt_version)

    def _provider(self):
        use_mock = self.settings.ai_mode == "mock" or (
            self.settings.ai_mode == "auto" and not self.settings.openai_api_key
        )
        if use_mock:
            return MockAIProvider()
        if not self.settings.openai_api_key:
            raise HTTPException(
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                detail="OPENAI_API_KEY is required when AI_MODE=real",
            )
        return OpenAICompatibleProvider(
            api_key=self.settings.openai_api_key,
            base_url=self.settings.openai_base_url,
            model=self.settings.openai_model,
        )


def process_triage_job(job_id: str) -> None:
    with SessionLocal() as db:
        service = TriageService(db)
        prompt = service.prompt_repo.ensure_default()
        provider = service._provider()
        job = service.job_repo.get(job_id)
        if not job:
            return
        service.job_repo.start(job)
        rows = service.job_repo.job_tickets(job_id)
        for row in rows:
            db.refresh(job)
            if job.cancel_requested:
                service.job_repo.mark_ticket(row, status=TriageJobTicketStatus.SKIPPED.value, failure_reason="Job cancelled")
                continue
            ticket = service.ticket_repo.get(row.ticket_id)
            if not ticket:
                service.job_repo.mark_ticket(row, status=TriageJobTicketStatus.FAILED.value, failure_reason="Ticket not found")
                continue
            started = perf_counter()
            try:
                result = service._triage_ticket(provider, ticket, prompt.template, prompt.version)
                latency_ms = round((perf_counter() - started) * 1000)
                service.ticket_repo.save_triage_result(
                    ticket,
                    category=result.category,
                    priority=result.priority,
                    assigned_team=result.assigned_team,
                    summary=result.summary,
                    suggested_reply=result.suggested_reply,
                    confidence_score=result.confidence_score,
                    ai_model=result.model,
                    prompt_version=result.prompt_version,
                    latency_ms=latency_ms,
                    token_estimate=result.token_estimate,
                    triaged_at=utc_now(),
                )
                service.job_repo.mark_ticket(row, status=TriageJobTicketStatus.SUCCEEDED.value, latency_ms=latency_ms)
            except Exception as exc:
                sleep(min(0.2 * (row.retry_count + 1), 1.0))
                row.retry_count += 1
                service.job_repo.mark_ticket(row, status=TriageJobTicketStatus.FAILED.value, failure_reason=str(exc)[:500])
            db.commit()
        final_status = TriageJobStatus.CANCELLED.value if job.cancel_requested else TriageJobStatus.COMPLETED.value
        service.job_repo.finish(job, final_status)
