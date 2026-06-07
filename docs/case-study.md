# Case Study: AI Ticket Triage Dashboard

## Problem

Support teams need to classify, route, summarize, and respond to a growing ticket queue. The hard part is not calling an AI model; it is embedding AI into a reviewable workflow with failure handling, auditability, evaluation, and operational visibility.

## Approach

The project treats AI as an internal workflow assistant. Tickets are imported or created, triaged by a provider adapter, reviewed by a human, and monitored through analytics and observability panels.

## Technical Highlights

- FastAPI backend with route, service, repository, and provider boundaries.
- SQLite default with PostgreSQL-compatible SQLAlchemy models.
- Mock AI mode for deterministic local demos.
- OpenAI-compatible provider for real model calls.
- Async triage jobs with progress, cancellation, failed-ticket tracking, and retry.
- Prompt versioning and prompt experiment records.
- Review audit logs and demo role-based workflow controls.
- Observability for token estimates, mock cost, latency, confidence distribution, and job status.
- CSV import dry-run and idempotency key support.
- OpenAPI contract check in CI.

## Tradeoffs

The async worker uses FastAPI background tasks instead of a distributed queue. That keeps the local demo simple and reviewable. A production version would move job execution to Celery, RQ, Dramatiq, or a managed queue so work survives process restarts.

The RBAC implementation uses a demo header, not production authentication. This keeps the portfolio project focused on workflow authorization while avoiding fake login security.

## What I Would Improve Next

- Replace in-process jobs with a durable queue and worker process.
- Add generated TypeScript client types from OpenAPI.
- Add Playwright end-to-end tests for the review and async job flows.
- Add hosted demo screenshots and a short GIF walkthrough.
