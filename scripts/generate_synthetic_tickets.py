from __future__ import annotations

import csv
import random
from datetime import datetime, timedelta, timezone
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "data" / "sample_tickets.csv"
COUNT = 1000
SEED = 42

PLANS = ["Starter", "Pro", "Business", "Enterprise"]
CHANNELS = ["email", "chat", "web", "slack"]
STATUSES = ["PENDING"]

SCENARIOS = [
    (
        "BILLING",
        [
            ("Invoice total looks wrong", "The invoice total changed after our plan update and finance needs a corrected receipt."),
            ("Card was charged twice", "Our payment method was charged twice and we need help with a refund."),
            ("Tax ID missing from receipt", "The receipt does not include our tax ID and accounting cannot close the month."),
        ],
    ),
    (
        "BUG",
        [
            ("Report export fails", "The CSV export failed with an error after the latest release."),
            ("Dashboard saves the wrong filter", "The saved view keeps the wrong status filter after refresh."),
            ("Comment editor crashes", "The ticket comment editor crashes when we paste a long note."),
        ],
    ),
    (
        "FEATURE_REQUEST",
        [
            ("Request for custom ticket fields", "We would like to add custom fields for region and contract owner."),
            ("Can you add weekly digest emails", "Our team wants a weekly digest for unresolved customer issues."),
            ("Roadmap question for approval rules", "We need approval rules before replies go to enterprise customers."),
        ],
    ),
    (
        "ACCOUNT_ACCESS",
        [
            ("User cannot login after SSO change", "A teammate cannot access the workspace after we changed SSO settings."),
            ("Password reset email never arrives", "The password reset email does not arrive for one of our admins."),
            ("Permission issue for billing page", "A finance user needs access to invoices but receives a permission error."),
        ],
    ),
    (
        "PERFORMANCE",
        [
            ("Dashboard is slow for large queues", "The ticket dashboard is slow when loading more than five hundred tickets."),
            ("API timeout during sync", "The sync job times out several times a day and delays our support workflow."),
            ("Pages keep freezing", "The browser freezes when agents open a long customer thread."),
        ],
    ),
    (
        "INTEGRATION",
        [
            ("Slack integration is not syncing", "New ticket alerts are not syncing to Slack channels."),
            ("Webhook signature mismatch", "Our webhook endpoint receives signature mismatch errors after rotating the secret."),
            ("Salesforce sync missing accounts", "The Salesforce integration skipped several new customer accounts."),
        ],
    ),
    (
        "GENERAL_SUPPORT",
        [
            ("Question about workspace setup", "How do I invite a teammate and assign them to the support queue?"),
            ("Need help changing notification settings", "Where can I update email notifications for escalated tickets?"),
            ("Guidance for saved views", "Can you help us create saved views by team and status?"),
        ],
    ),
]


def main() -> None:
    random.seed(SEED)
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    base_time = datetime(2026, 1, 1, 9, 0, tzinfo=timezone.utc)
    with OUTPUT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "ticket_id",
                "customer_plan",
                "subject",
                "message",
                "channel",
                "created_at",
                "status",
                "priority",
                "category",
                "assigned_team",
                "summary",
                "suggested_reply",
                "confidence_score",
            ],
        )
        writer.writeheader()
        for index in range(1, COUNT + 1):
            category, templates = random.choice(SCENARIOS)
            subject, message = random.choice(templates)
            plan = random.choices(PLANS, weights=[35, 35, 20, 10], k=1)[0]
            channel = random.choice(CHANNELS)
            created_at = base_time + timedelta(minutes=index * random.randint(7, 31))
            writer.writerow(
                {
                    "ticket_id": f"TKT-SYN-{index:04d}",
                    "customer_plan": plan,
                    "subject": subject,
                    "message": message,
                    "channel": channel,
                    "created_at": created_at.isoformat(),
                    "status": "PENDING",
                    "priority": "",
                    "category": category,
                    "assigned_team": "",
                    "summary": "",
                    "suggested_reply": "",
                    "confidence_score": "",
                }
            )

    print(f"Wrote {COUNT} synthetic tickets to {OUTPUT}")


if __name__ == "__main__":
    main()
