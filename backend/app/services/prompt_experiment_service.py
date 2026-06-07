import csv
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy.orm import Session

from app.ai.base import TicketForTriage
from app.ai.mock_provider import MockAIProvider
from app.repositories.prompt_experiments import PromptExperimentRepository
from app.repositories.prompts import PromptRepository
from app.schemas import PromptExperimentCreate


DATASET = Path(__file__).resolve().parents[3] / "data" / "sample_tickets.csv"


class PromptExperimentService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.prompts = PromptRepository(db)
        self.repo = PromptExperimentRepository(db)

    def create(self, payload: PromptExperimentCreate):
        active = self.prompts.ensure_default()
        candidate = self.prompts.create_inactive(payload.candidate_version, payload.candidate_template)
        rows = self._load_rows(payload.sample_size)
        baseline = self._evaluate(rows, active.template, active.version)
        challenger = self._evaluate(rows, candidate.template, candidate.version)
        return self.repo.create(
            name=payload.name,
            baseline_prompt_version=active.version,
            candidate_prompt_version=candidate.version,
            sample_size=len(rows),
            baseline_category_accuracy=baseline["category_accuracy"],
            candidate_category_accuracy=challenger["category_accuracy"],
            baseline_priority_accuracy=baseline["priority_accuracy"],
            candidate_priority_accuracy=challenger["priority_accuracy"],
            baseline_avg_confidence=baseline["avg_confidence"],
            candidate_avg_confidence=challenger["avg_confidence"],
            baseline_token_estimate=baseline["token_estimate"],
            candidate_token_estimate=challenger["token_estimate"],
        )

    def list_recent(self):
        return self.repo.list_recent()

    def _load_rows(self, sample_size: int) -> list[dict[str, str]]:
        with DATASET.open("r", encoding="utf-8-sig", newline="") as handle:
            return list(csv.DictReader(handle))[:sample_size]

    def _evaluate(self, rows: list[dict[str, str]], prompt_template: str, prompt_version: str) -> dict[str, float | int]:
        provider = MockAIProvider()
        category_correct = 0
        priority_correct = 0
        confidence_total = 0.0
        token_total = 0
        for row in rows:
            created_at = datetime.fromisoformat(row["created_at"].replace("Z", "+00:00"))
            if created_at.tzinfo is None:
                created_at = created_at.replace(tzinfo=timezone.utc)
            result = provider.triage(
                TicketForTriage(
                    ticket_id=row["ticket_id"],
                    customer_plan=row["customer_plan"],
                    subject=row["subject"],
                    message=row["message"],
                    channel=row["channel"],
                    created_at=created_at,
                ),
                prompt_template,
                prompt_version,
            )
            category_correct += int(result.category == row["category"])
            priority_correct += int(result.priority == (row.get("priority") or self._expected_priority(row)))
            confidence_total += result.confidence_score
            token_total += result.token_estimate
        total = max(len(rows), 1)
        return {
            "category_accuracy": round(category_correct / total, 4),
            "priority_accuracy": round(priority_correct / total, 4),
            "avg_confidence": round(confidence_total / total, 4),
            "token_estimate": token_total,
        }

    def _expected_priority(self, row: dict[str, str]) -> str:
        text = f"{row['subject']} {row['message']}".lower()
        premium = row["customer_plan"].lower() in {"business", "enterprise", "scale"}
        if any(term in text for term in ("outage", "down", "production", "security", "breach", "all users", "data loss")):
            return "URGENT"
        if any(term in text for term in ("cannot login", "charged twice", "refund", "failed", "crashes", "permission error")):
            return "URGENT" if premium else "HIGH"
        if any(term in text for term in ("question", "how do i", "where can i", "guidance")) and not premium:
            return "LOW"
        return "MEDIUM"
