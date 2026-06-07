from __future__ import annotations

import argparse
import csv
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.ai.base import TicketForTriage  # noqa: E402
from app.ai.mock_provider import MockAIProvider  # noqa: E402
from app.repositories.prompts import DEFAULT_PROMPT_TEMPLATE, DEFAULT_PROMPT_VERSION  # noqa: E402


def expected_priority(subject: str, message: str, plan: str) -> str:
    text = f"{subject} {message}".lower()
    premium = plan.lower() in {"business", "enterprise", "scale"}
    if any(term in text for term in ("outage", "down", "production", "security", "breach", "all users", "data loss")):
        return "URGENT"
    if any(term in text for term in ("cannot login", "charged twice", "refund", "failed", "crashes", "permission error")):
        return "URGENT" if premium else "HIGH"
    if any(term in text for term in ("question", "how do i", "where can i", "guidance")) and not premium:
        return "LOW"
    return "MEDIUM"


def load_rows(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def evaluate(path: Path, limit: int | None) -> dict:
    rows = load_rows(path)
    if limit:
        rows = rows[:limit]
    provider = MockAIProvider()
    category_confusion: dict[str, Counter[str]] = defaultdict(Counter)
    priority_confusion: dict[str, Counter[str]] = defaultdict(Counter)
    confidence_by_category: dict[str, list[float]] = defaultdict(list)
    category_correct = 0
    priority_correct = 0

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
            DEFAULT_PROMPT_TEMPLATE,
            DEFAULT_PROMPT_VERSION,
        )
        expected_category = row["category"]
        expected_prio = row.get("priority") or expected_priority(row["subject"], row["message"], row["customer_plan"])
        category_confusion[expected_category][result.category] += 1
        priority_confusion[expected_prio][result.priority] += 1
        confidence_by_category[result.category].append(result.confidence_score)
        category_correct += int(expected_category == result.category)
        priority_correct += int(expected_prio == result.priority)

    total = len(rows)
    return {
        "dataset": str(path),
        "evaluated": total,
        "category_accuracy": round(category_correct / total, 4) if total else 0,
        "priority_accuracy": round(priority_correct / total, 4) if total else 0,
        "average_confidence_by_predicted_category": {
            category: round(sum(values) / len(values), 4)
            for category, values in sorted(confidence_by_category.items())
        },
        "category_confusion_matrix": {key: dict(value) for key, value in sorted(category_confusion.items())},
        "priority_confusion_matrix": {key: dict(value) for key, value in sorted(priority_confusion.items())},
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Evaluate the deterministic mock classifier on synthetic tickets.")
    parser.add_argument("--dataset", default=str(ROOT / "data" / "sample_tickets.csv"))
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--output", default=str(ROOT / "docs" / "evaluation" / "mock-evaluation.json"))
    args = parser.parse_args()

    report = evaluate(Path(args.dataset), args.limit)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))
    print(f"Wrote evaluation report to {output_path}")


if __name__ == "__main__":
    main()
