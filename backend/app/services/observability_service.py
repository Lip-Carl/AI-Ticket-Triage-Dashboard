from statistics import median

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models import Ticket, TriageJob, TriageRun
from app.schemas import ObservabilityResponse


MOCK_COST_PER_1K_TOKENS = 0.00015


class ObservabilityService:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self) -> ObservabilityResponse:
        latencies = [
            value
            for value in self.db.execute(select(Ticket.latency_ms).where(Ticket.latency_ms.is_not(None))).scalars().all()
            if value is not None
        ]
        total_tokens = self.db.execute(select(func.coalesce(func.sum(Ticket.token_estimate), 0))).scalar_one()
        run_counts = self.db.execute(select(func.count(TriageRun.run_id), func.coalesce(func.sum(TriageRun.failed_count), 0))).one()
        job_rows = self.db.execute(select(TriageJob.status, func.count(TriageJob.job_id)).group_by(TriageJob.status)).all()
        return ObservabilityResponse(
            total_token_estimate=int(total_tokens or 0),
            estimated_cost_usd=round((int(total_tokens or 0) / 1000) * MOCK_COST_PER_1K_TOKENS, 4),
            average_latency_ms=round(sum(latencies) / len(latencies), 2) if latencies else None,
            p50_latency_ms=self._percentile(latencies, 50),
            p95_latency_ms=self._percentile(latencies, 95),
            confidence_distribution=self._confidence_distribution(),
            job_status_breakdown={str(status): count for status, count in job_rows},
            triage_run_failure_rate=round((run_counts[1] / max(run_counts[0], 1)), 4),
        )

    def _percentile(self, values: list[int], percentile: int) -> float | None:
        if not values:
            return None
        if percentile == 50:
            return float(median(values))
        values = sorted(values)
        index = min(len(values) - 1, round((percentile / 100) * (len(values) - 1)))
        return float(values[index])

    def _confidence_distribution(self) -> dict[str, int]:
        scores = self.db.execute(select(Ticket.confidence_score).where(Ticket.confidence_score.is_not(None))).scalars().all()
        buckets = {"0-50": 0, "50-70": 0, "70-85": 0, "85-100": 0}
        for score in scores:
            if score is None:
                continue
            percent = score * 100
            if percent < 50:
                buckets["0-50"] += 1
            elif percent < 70:
                buckets["50-70"] += 1
            elif percent < 85:
                buckets["70-85"] += 1
            else:
                buckets["85-100"] += 1
        return buckets
