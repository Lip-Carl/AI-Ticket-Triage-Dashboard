from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import TriageRun, utc_now


class TriageRunRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def start(self, *, mode: str, model: str, prompt_version: str) -> TriageRun:
        run = TriageRun(
            run_id=f"RUN-{uuid4().hex[:12].upper()}",
            mode=mode,
            model=model,
            prompt_version=prompt_version,
            started_at=utc_now(),
        )
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)
        return run

    def finish(self, run: TriageRun, *, processed_count: int, failed_count: int, latencies: list[int]) -> TriageRun:
        run.processed_count = processed_count
        run.failed_count = failed_count
        run.average_latency_ms = round(sum(latencies) / len(latencies), 2) if latencies else None
        run.finished_at = utc_now()
        self.db.add(run)
        self.db.commit()
        self.db.refresh(run)
        return run

    def list_recent(self, limit: int = 10) -> list[TriageRun]:
        return self.db.execute(
            select(TriageRun).order_by(TriageRun.started_at.desc()).limit(limit)
        ).scalars().all()
