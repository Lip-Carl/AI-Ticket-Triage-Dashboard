from datetime import datetime, timezone

from app.ai.base import TicketForTriage
from app.ai.mock_provider import MockAIProvider
from app.models import AssignedTeam, Category, Priority
from app.repositories.prompts import DEFAULT_PROMPT_TEMPLATE, DEFAULT_PROMPT_VERSION


def test_mock_classifier_detects_billing_priority_and_team() -> None:
    ticket = TicketForTriage(
        ticket_id="TKT-1",
        customer_plan="Enterprise",
        subject="Invoice was charged twice",
        message="Our payment was charged twice and the finance team needs a refund today.",
        channel="email",
        created_at=datetime.now(timezone.utc),
    )

    result = MockAIProvider().triage(ticket, DEFAULT_PROMPT_TEMPLATE, DEFAULT_PROMPT_VERSION)

    assert result.category == Category.BILLING.value
    assert result.priority in {Priority.HIGH.value, Priority.URGENT.value}
    assert result.assigned_team == AssignedTeam.BILLING.value
    assert result.confidence_score >= 0.75
    assert result.prompt_version == DEFAULT_PROMPT_VERSION


def test_mock_classifier_defaults_general_support_for_low_signal_ticket() -> None:
    ticket = TicketForTriage(
        ticket_id="TKT-2",
        customer_plan="Starter",
        subject="Question about workspace setup",
        message="How do I invite a teammate to our workspace?",
        channel="chat",
        created_at=datetime.now(timezone.utc),
    )

    result = MockAIProvider().triage(ticket, DEFAULT_PROMPT_TEMPLATE, DEFAULT_PROMPT_VERSION)

    assert result.category == Category.GENERAL_SUPPORT.value
    assert result.priority == Priority.LOW.value
    assert result.assigned_team == AssignedTeam.SUPPORT.value
