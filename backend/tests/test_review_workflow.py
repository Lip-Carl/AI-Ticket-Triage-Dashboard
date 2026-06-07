from fastapi.testclient import TestClient


def test_reviewer_can_edit_ai_fields_and_mark_reviewed(client: TestClient) -> None:
    create_response = client.post(
        "/api/tickets",
        json={
            "ticket_id": "TKT-REVIEW-1",
            "customer_plan": "Pro",
            "subject": "Report export fails",
            "message": "The CSV export failed with an error after the latest release.",
            "channel": "email",
            "created_at": "2026-06-02T09:00:00+00:00",
        },
    )
    assert create_response.status_code == 201

    patch_response = client.patch(
        "/api/tickets/TKT-REVIEW-1/review",
        json={
            "status": "REVIEWED",
            "priority": "HIGH",
            "category": "BUG",
            "assigned_team": "Engineering",
            "summary": "CSV export regression after latest release.",
            "suggested_reply": "Hi, our Engineering team is investigating the export failure.",
            "confidence_score": 0.91,
        },
    )

    assert patch_response.status_code == 200
    body = patch_response.json()
    assert body["status"] == "REVIEWED"
    assert body["category"] == "BUG"
    assert body["assigned_team"] == "Engineering"
    assert body["suggested_reply"].startswith("Hi, our Engineering")
    assert body["reviewed_at"] is not None

    audit_response = client.get("/api/tickets/TKT-REVIEW-1/audit-logs")
    assert audit_response.status_code == 200
    audit_logs = audit_response.json()
    assert len(audit_logs) == 1
    assert "status" in audit_logs[0]["changed_fields"]
    assert audit_logs[0]["new_values"]["status"] == "REVIEWED"


def test_reviewer_can_escalate_ticket(client: TestClient) -> None:
    client.post(
        "/api/tickets",
        json={
            "ticket_id": "TKT-ESC-1",
            "customer_plan": "Enterprise",
            "subject": "Security concern with SSO",
            "message": "We suspect a security issue with SSO access.",
            "channel": "email",
            "created_at": "2026-06-02T10:00:00+00:00",
        },
    )

    response = client.patch("/api/tickets/TKT-ESC-1/review", json={"status": "ESCALATED"})

    assert response.status_code == 200
    assert response.json()["status"] == "ESCALATED"
    analytics = client.get("/api/analytics").json()
    assert analytics["escalated_tickets_count"] == 1
