from fastapi.testclient import TestClient


def create_demo_ticket(client: TestClient, ticket_id: str = "TKT-JOB-1") -> None:
    response = client.post(
        "/api/tickets",
        json={
            "ticket_id": ticket_id,
            "customer_plan": "Enterprise",
            "subject": "Production API outage",
            "message": "The API is down for all users in production.",
            "channel": "email",
            "created_at": "2026-06-02T10:00:00+00:00",
        },
    )
    assert response.status_code == 201


def test_async_triage_job_progress_and_observability(client: TestClient) -> None:
    create_demo_ticket(client)

    job_response = client.post("/api/triage/jobs", json={"ticket_ids": ["TKT-JOB-1"], "limit": 1})

    assert job_response.status_code == 202
    job = job_response.json()
    assert job["total_count"] == 1
    assert job["status"] in {"QUEUED", "RUNNING", "COMPLETED"}

    job_detail = client.get(f"/api/triage/jobs/{job['job_id']}").json()
    assert job_detail["total_count"] == 1
    assert len(job_detail["tickets"]) == 1

    observability = client.get("/api/analytics/observability")
    assert observability.status_code == 200
    assert "total_token_estimate" in observability.json()


def test_import_dry_run_and_idempotency_key(client: TestClient) -> None:
    csv_body = (
        "ticket_id,customer_plan,subject,message,channel,created_at\n"
        "TKT-DRY-1,Pro,Webhook error,\"Webhook signature mismatch\",email,2026-06-01T10:00:00+00:00\n"
    )

    dry_run = client.post(
        "/api/tickets/import?dry_run=true&idempotency_key=dry-run-key",
        files={"file": ("tickets.csv", csv_body, "text/csv")},
    )
    assert dry_run.status_code == 200
    assert dry_run.json()["dry_run"] is True
    assert dry_run.json()["imported"] == 0

    first_import = client.post(
        "/api/tickets/import?idempotency_key=import-key",
        files={"file": ("tickets.csv", csv_body, "text/csv")},
    )
    second_import = client.post(
        "/api/tickets/import?idempotency_key=import-key",
        files={"file": ("tickets.csv", csv_body, "text/csv")},
    )

    assert first_import.status_code == 200
    assert second_import.status_code == 200
    assert first_import.json()["batch_id"] == second_import.json()["batch_id"]
    assert second_import.json()["imported"] == 1


def test_demo_rbac_blocks_prompt_update_for_reviewer(client: TestClient) -> None:
    response = client.put(
        "/api/prompt-config",
        headers={"X-Demo-Role": "Reviewer"},
        json={"version": "reviewer-v2", "template": "This prompt is intentionally long enough for validation."},
    )

    assert response.status_code == 403


def test_prompt_experiment_records_comparison(client: TestClient) -> None:
    response = client.post(
        "/api/prompt-config/experiments",
        headers={"X-Demo-Role": "Admin"},
        json={
            "name": "Candidate prompt test",
            "candidate_version": "candidate-v1",
            "candidate_template": "Classify the ticket carefully and return concise JSON for operations review.",
            "sample_size": 10,
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["experiment_id"].startswith("EXP-")
    assert body["sample_size"] == 10
    assert body["candidate_prompt_version"] == "candidate-v1"
