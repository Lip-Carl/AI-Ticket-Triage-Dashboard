from fastapi.testclient import TestClient


def test_import_csv_and_run_triage(client: TestClient) -> None:
    csv_body = (
        "ticket_id,customer_plan,subject,message,channel,created_at\n"
        "TKT-CSV-1,Enterprise,Production API outage,"
        "\"The API is down for all users in production\",email,2026-06-01T10:00:00+00:00\n"
        "TKT-CSV-2,Starter,Need Slack integration help,"
        "\"The Slack integration is not syncing new messages\",chat,2026-06-01T11:00:00+00:00\n"
    )

    import_response = client.post(
        "/api/tickets/import",
        files={"file": ("tickets.csv", csv_body, "text/csv")},
    )
    assert import_response.status_code == 200
    assert import_response.json()["imported"] == 2

    triage_response = client.post(
        "/api/triage/run",
        json={"ticket_ids": ["TKT-CSV-1", "TKT-CSV-2"], "limit": 10},
    )
    assert triage_response.status_code == 200
    triage_body = triage_response.json()
    assert triage_body["processed"] == 2
    urgent_ticket = next(item for item in triage_body["tickets"] if item["ticket_id"] == "TKT-CSV-1")
    assert urgent_ticket["priority"] == "URGENT"
    assert urgent_ticket["category"] in {"BUG", "INTEGRATION", "PERFORMANCE"}
    assert urgent_ticket["ai_model"] == "mock-deterministic-v1"
    assert urgent_ticket["prompt_version"] == "v1"
    assert urgent_ticket["latency_ms"] >= 0
    assert urgent_ticket["token_estimate"] > 0

    runs_response = client.get("/api/triage/runs")
    assert runs_response.status_code == 200
    runs = runs_response.json()["items"]
    assert len(runs) == 1
    assert runs[0]["processed_count"] == 2
    assert runs[0]["failed_count"] == 0
    assert runs[0]["mode"] == "mock"


def test_ticket_filters_return_expected_subset(client: TestClient) -> None:
    client.post(
        "/api/tickets",
        json={
            "ticket_id": "TKT-FILTER-1",
            "customer_plan": "Business",
            "subject": "Password reset is blocked",
            "message": "A user cannot login after password reset.",
            "channel": "email",
            "created_at": "2026-06-01T10:00:00+00:00",
        },
    )
    client.post("/api/triage/run", json={"ticket_ids": ["TKT-FILTER-1"], "limit": 1})

    response = client.get("/api/tickets?category=ACCOUNT_ACCESS&priority=URGENT")

    assert response.status_code == 200
    assert response.json()["total"] == 1
    assert response.json()["items"][0]["ticket_id"] == "TKT-FILTER-1"


def test_ticket_search_sort_and_pagination(client: TestClient) -> None:
    for ticket_id, subject in [
        ("TKT-PAGE-1", "Slack sync issue"),
        ("TKT-PAGE-2", "Invoice receipt issue"),
    ]:
        client.post(
            "/api/tickets",
            json={
                "ticket_id": ticket_id,
                "customer_plan": "Pro",
                "subject": subject,
                "message": "Searchable demo message",
                "channel": "email",
                "created_at": "2026-06-01T10:00:00+00:00",
            },
        )

    response = client.get("/api/tickets?search=issue&sort_by=ticket_id&limit=1&offset=1")

    assert response.status_code == 422

    response = client.get("/api/tickets?search=issue&sort_by=created_at&sort_dir=asc&limit=1&offset=1")

    assert response.status_code == 200
    body = response.json()
    assert body["total"] == 2
    assert len(body["items"]) == 1
