from sqlalchemy import select, update
from sqlalchemy.orm import Session

from app.models import PromptConfig


DEFAULT_PROMPT_VERSION = "v1"
DEFAULT_PROMPT_TEMPLATE = """You classify support tickets for an internal operations team.
Return only JSON with these fields:
- category: one of BILLING, BUG, FEATURE_REQUEST, ACCOUNT_ACCESS, PERFORMANCE, INTEGRATION, GENERAL_SUPPORT
- priority: one of LOW, MEDIUM, HIGH, URGENT
- assigned_team: one of Billing, Engineering, Product, Support, Infrastructure
- summary: short internal summary under 30 words
- suggested_reply: concise customer-facing reply
- confidence_score: number between 0 and 1

Prefer practical routing decisions and avoid inventing facts that are not in the ticket."""


class PromptRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def ensure_default(self) -> PromptConfig:
        prompt = self.get_active()
        if prompt:
            return prompt
        prompt = PromptConfig(
            version=DEFAULT_PROMPT_VERSION,
            template=DEFAULT_PROMPT_TEMPLATE,
            is_active=True,
        )
        self.db.add(prompt)
        self.db.commit()
        self.db.refresh(prompt)
        return prompt

    def get_active(self) -> PromptConfig | None:
        return self.db.execute(
            select(PromptConfig).where(PromptConfig.is_active.is_(True)).order_by(PromptConfig.created_at.desc())
        ).scalars().first()

    def get_by_version(self, version: str) -> PromptConfig | None:
        return self.db.execute(select(PromptConfig).where(PromptConfig.version == version)).scalars().first()

    def activate(self, version: str, template: str) -> PromptConfig:
        self.db.execute(update(PromptConfig).values(is_active=False))
        prompt = self.get_by_version(version)
        if prompt:
            prompt.template = template
            prompt.is_active = True
        else:
            prompt = PromptConfig(version=version, template=template, is_active=True)
        self.db.add(prompt)
        self.db.commit()
        self.db.refresh(prompt)
        return prompt

    def create_inactive(self, version: str, template: str) -> PromptConfig:
        existing = self.get_by_version(version)
        if existing:
            existing.template = template
            existing.is_active = False
            self.db.add(existing)
            self.db.commit()
            self.db.refresh(existing)
            return existing
        prompt = PromptConfig(version=version, template=template, is_active=False)
        self.db.add(prompt)
        self.db.commit()
        self.db.refresh(prompt)
        return prompt


def ensure_default_prompt(db: Session) -> PromptConfig:
    return PromptRepository(db).ensure_default()
