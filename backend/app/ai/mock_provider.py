import re
from collections.abc import Iterable

from app.ai.base import AIProvider, TicketForTriage, TriageResult
from app.models import AssignedTeam, Category, Priority


CATEGORY_KEYWORDS: dict[str, tuple[str, ...]] = {
    Category.BILLING.value: (
        "invoice",
        "billing",
        "charged",
        "charge",
        "refund",
        "payment",
        "subscription",
        "receipt",
        "tax",
    ),
    Category.BUG.value: (
        "bug",
        "error",
        "broken",
        "crash",
        "fails",
        "failed",
        "exception",
        "wrong",
        "cannot save",
    ),
    Category.FEATURE_REQUEST.value: (
        "feature",
        "request",
        "would like",
        "can you add",
        "roadmap",
        "enhancement",
        "support for",
    ),
    Category.ACCOUNT_ACCESS.value: (
        "login",
        "password",
        "locked",
        "2fa",
        "two-factor",
        "access",
        "sso",
        "permission",
    ),
    Category.PERFORMANCE.value: (
        "slow",
        "timeout",
        "latency",
        "performance",
        "lag",
        "loading",
        "degraded",
        "freeze",
    ),
    Category.INTEGRATION.value: (
        "api",
        "webhook",
        "integration",
        "zapier",
        "slack",
        "salesforce",
        "oauth",
        "sync",
    ),
    Category.GENERAL_SUPPORT.value: ("question", "help", "how do i", "how to", "support", "guidance"),
}

CATEGORY_TEAM = {
    Category.BILLING.value: AssignedTeam.BILLING.value,
    Category.BUG.value: AssignedTeam.ENGINEERING.value,
    Category.FEATURE_REQUEST.value: AssignedTeam.PRODUCT.value,
    Category.ACCOUNT_ACCESS.value: AssignedTeam.SUPPORT.value,
    Category.PERFORMANCE.value: AssignedTeam.INFRASTRUCTURE.value,
    Category.INTEGRATION.value: AssignedTeam.ENGINEERING.value,
    Category.GENERAL_SUPPORT.value: AssignedTeam.SUPPORT.value,
}

URGENT_KEYWORDS = ("outage", "down", "production", "security", "breach", "all users", "blocked", "data loss")
HIGH_KEYWORDS = (
    "cannot",
    "failed",
    "broken",
    "major",
    "deadline",
    "customer impacted",
    "payment failed",
    "charged twice",
    "refund",
)
LOW_KEYWORDS = ("question", "how do i", "cosmetic", "minor", "typo", "nice to have")
PREMIUM_PLANS = {"business", "enterprise", "scale"}


def _normalize(text: str) -> str:
    return re.sub(r"\s+", " ", text.lower()).strip()


def _keyword_hits(text: str, keywords: Iterable[str]) -> int:
    return sum(1 for keyword in keywords if keyword in text)


class MockAIProvider(AIProvider):
    model_name = "mock-deterministic-v1"

    def triage(self, ticket: TicketForTriage, prompt_template: str, prompt_version: str) -> TriageResult:
        text = _normalize(f"{ticket.subject} {ticket.message}")
        category, category_hits = self._classify_category(text)
        priority, priority_hits = self._detect_priority(text, ticket.customer_plan)
        assigned_team = CATEGORY_TEAM[category]
        confidence = self._confidence(category_hits, priority_hits, ticket.customer_plan)
        token_estimate = max(1, (len(prompt_template) + len(ticket.subject) + len(ticket.message)) // 4)

        return TriageResult(
            category=category,
            priority=priority,
            assigned_team=assigned_team,
            summary=self._summary(ticket, category, priority),
            suggested_reply=self._reply(ticket, category, assigned_team),
            confidence_score=confidence,
            model=self.model_name,
            prompt_version=prompt_version,
            token_estimate=token_estimate,
        )

    def _classify_category(self, text: str) -> tuple[str, int]:
        scores = {
            category: _keyword_hits(text, keywords)
            for category, keywords in CATEGORY_KEYWORDS.items()
            if category != Category.GENERAL_SUPPORT.value
        }
        best_category, best_hits = max(scores.items(), key=lambda item: item[1])
        if best_hits == 0:
            general_hits = _keyword_hits(text, CATEGORY_KEYWORDS[Category.GENERAL_SUPPORT.value])
            return Category.GENERAL_SUPPORT.value, general_hits
        return best_category, best_hits

    def _detect_priority(self, text: str, customer_plan: str) -> tuple[str, int]:
        urgent_hits = _keyword_hits(text, URGENT_KEYWORDS)
        high_hits = _keyword_hits(text, HIGH_KEYWORDS)
        low_hits = _keyword_hits(text, LOW_KEYWORDS)
        premium_plan = customer_plan.strip().lower() in PREMIUM_PLANS

        if urgent_hits:
            return Priority.URGENT.value, urgent_hits
        if high_hits and premium_plan:
            return Priority.URGENT.value, high_hits
        if high_hits:
            return Priority.HIGH.value, high_hits
        if low_hits and not premium_plan:
            return Priority.LOW.value, low_hits
        return Priority.MEDIUM.value, 1 if premium_plan else 0

    def _confidence(self, category_hits: int, priority_hits: int, customer_plan: str) -> float:
        score = 0.58 + min(category_hits, 4) * 0.08 + min(priority_hits, 3) * 0.05
        if customer_plan.strip().lower() in PREMIUM_PLANS:
            score += 0.03
        return round(min(score, 0.97), 2)

    def _summary(self, ticket: TicketForTriage, category: str, priority: str) -> str:
        clean_subject = ticket.subject.strip().rstrip(".")
        return f"{priority.title()} {category.replace('_', ' ').title()} issue: {clean_subject}."

    def _reply(self, ticket: TicketForTriage, category: str, assigned_team: str) -> str:
        category_label = category.replace("_", " ").lower()
        return (
            "Hi, thanks for reaching out. We have reviewed your message about "
            f"{category_label} and routed it to our {assigned_team} team. "
            "We will follow up with the next update as soon as we have more detail."
        )
