# Changelog

All notable changes to this portfolio project are documented here.

## 1.0.0 - 2026-06-07

### Added

- FastAPI backend with route, service, repository, and AI provider boundaries.
- React TypeScript dashboard with ticket queue, filters, review panel, analytics, and prompt controls.
- SQLite local default and PostgreSQL Docker Compose support.
- CSV ticket import and manual ticket creation.
- Synthetic dataset generator and 1,000-ticket sample CSV.
- Deterministic mock AI provider.
- OpenAI-compatible provider.
- AI triage metadata: model, prompt version, latency, token estimate, confidence score.
- Human review workflow with edited classification and suggested reply.
- Review audit logs.
- Triage run records.
- Asynchronous triage jobs with progress, cancellation, failed-ticket tracking, and retry endpoint.
- Prompt A/B experiment records.
- Observability metrics for token estimate, mock cost, latency, confidence distribution, and job status.
- CSV import dry-run and idempotency key support.
- Demo RBAC with Reviewer, Manager, and Admin roles.
- AI evaluation script and generated evaluation report.
- OpenAPI contract check script.
- Alembic migrations.
- GitHub Actions CI.
- Playwright E2E tests.
- Demo walkthrough, case study, ADRs, production upgrade notes, real AI smoke test, runbook, security/privacy notes, acceptance checklist, and known limitations.
- Portfolio screenshots.

### Known Limitations

- FastAPI background tasks are demo-friendly but not a durable production queue.
- Demo RBAC is not production authentication.
- Mock AI evaluation uses synthetic labels.
- No hosted live deployment is included yet.
