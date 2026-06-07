from uuid import uuid4

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import PromptExperiment


class PromptExperimentRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def create(self, **data) -> PromptExperiment:
        experiment = PromptExperiment(experiment_id=f"EXP-{uuid4().hex[:12].upper()}", **data)
        self.db.add(experiment)
        self.db.commit()
        self.db.refresh(experiment)
        return experiment

    def list_recent(self, limit: int = 8) -> list[PromptExperiment]:
        return self.db.execute(
            select(PromptExperiment).order_by(PromptExperiment.created_at.desc()).limit(limit)
        ).scalars().all()
