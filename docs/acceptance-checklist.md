# Acceptance Checklist

Use this checklist before presenting, releasing, or handing off the project.

## Local Runtime

- [ ] Backend starts at `http://localhost:8000`.
- [ ] Frontend starts at `http://localhost:5173`.
- [ ] `GET /health` returns `{"status":"ok"}`.
- [ ] API docs load at `http://localhost:8000/docs`.

## Demo Data

- [ ] `data/sample_tickets.csv` contains 1,000 synthetic tickets.
- [ ] CSV import succeeds from the dashboard.
- [ ] Import dry run returns validation results without writing tickets.
- [ ] Import with an `idempotency_key` does not duplicate tickets.

## Workflow

- [ ] Manual ticket creation works.
- [ ] Synchronous triage works in mock mode.
- [ ] Async triage job can be queued.
- [ ] Async job progress is visible in the UI.
- [ ] Failed-ticket retry endpoint is available.
- [ ] A reviewer can edit classification, summary, and reply.
- [ ] Review audit log records changed fields.
- [ ] Reviewer role is blocked from prompt changes.
- [ ] Manager/Admin escalation behavior is enforced.

## AI And Evaluation

- [ ] Mock mode works without `OPENAI_API_KEY`.
- [ ] Real AI mode is documented but does not require committed secrets.
- [ ] Prompt config can be read and updated by Admin.
- [ ] Prompt A/B experiment can be recorded.
- [ ] `python scripts/evaluate_mock_classifier.py --limit 200` writes an evaluation report.

## Observability

- [ ] Analytics panel shows category and priority breakdowns.
- [ ] Observability panel shows token estimate, mock cost, latency, confidence distribution, and job status.
- [ ] Triage runs include model, prompt version, processed count, failures, and average latency.

## Engineering Verification

- [ ] `python -m pytest backend/tests -q` passes.
- [ ] `python scripts/check_api_contract.py` passes.
- [ ] `npm run build` passes in `frontend`.
- [ ] `npm run e2e` passes in `frontend`.
- [ ] `npm audit --audit-level=high` returns no high vulnerabilities.
- [ ] `docker compose config --quiet` passes.
- [ ] `alembic upgrade head && alembic check` passes on a clean database.

## Delivery Hygiene

- [ ] `.env` is not committed.
- [ ] `.env.example` contains no secrets.
- [ ] Screenshots exist in `docs/screenshots`.
- [ ] README links to demo walkthrough, case study, and production upgrade notes.
- [ ] Known limitations are documented.
- [ ] License is present.
