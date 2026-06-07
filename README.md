# AI Ticket Triage Dashboard

An AI-assisted internal operations tool for classifying support tickets, summarizing issues, detecting priority, suggesting ownership, and drafting customer replies.

This is a public, portfolio-safe demo for small SaaS and operations-heavy teams. It shows AI embedded inside a real review workflow instead of presented as a standalone chatbot.

> Portfolio note: This project uses synthetic support tickets and does not contain real customer data.

## Problem

Support queues grow faster than human reviewers can consistently categorize them. Teams need a repeatable way to route urgent issues, separate billing and engineering work, summarize noisy tickets, and prepare reply drafts while keeping a human in control.

## Business Context

The dashboard is designed for internal support, success, and operations teams that handle mixed inbound channels. The AI output is treated as a first pass. A reviewer can accept, edit, escalate, or mark each ticket as reviewed before action is taken.

## Workflow

1. Import tickets from CSV or create a ticket manually.
2. Run triage on pending tickets.
3. Review category, priority, assigned team, summary, confidence, and suggested reply.
4. Edit AI output where needed.
5. Mark tickets as `REVIEWED`, keep them `PENDING`, or move them to `ESCALATED`.
6. Monitor queue analytics and recurring issue keywords.
7. Inspect triage run history, prompt versions, and review audit logs.
8. Queue asynchronous triage jobs, retry failed tickets, compare prompt versions, and monitor cost/latency.

## AI Design

The backend uses an adapter interface with two providers:

- `MockAIProvider` uses deterministic keyword and plan-based rules. It requires no API key and is the default demo path.
- `OpenAICompatibleProvider` calls a `/chat/completions` endpoint with JSON output instructions. It supports OpenAI-compatible gateways by changing `OPENAI_BASE_URL`.

Every triage result stores:

- `ai_model`
- `prompt_version`
- `latency_ms`
- `token_estimate`
- `confidence_score`

Prompt configuration is stored in the database through `/api/prompt-config`. A default `v1` prompt is created at startup.

The project also includes an evaluation script for mock mode. It compares deterministic predictions against the synthetic dataset labels and produces accuracy metrics, confusion matrices, and confidence summaries.

## Advanced Engineering Features

- Asynchronous triage jobs with progress, cancellation, failed-ticket tracking, and retry.
- Partial success handling for ticket-level AI failures.
- Prompt A/B experiment records with accuracy, confidence, and token comparisons.
- Observability dashboard for token estimates, mock cost, p50/p95 latency, confidence distribution, and job status.
- CSV import dry-run, duplicate detection, import batch records, and idempotency keys.
- Demo RBAC with Reviewer, Manager, and Admin role boundaries.
- OpenAPI contract verification in CI.
- Architecture Decision Records and a written case study.

## Mock Mode vs Real AI Mode

Mock mode is enabled by default:

```bash
AI_MODE=mock
OPENAI_API_KEY=
```

Real AI mode:

```bash
AI_MODE=real
OPENAI_API_KEY=your-openai-compatible-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

`AI_MODE=auto` uses the real provider when `OPENAI_API_KEY` is set and falls back to mock mode when it is not.

## Architecture

```text
CSV / Manual Entry
      |
      v
React + TypeScript Dashboard
      |
      v
FastAPI REST API
      |
      +--> Ticket Service --> Ticket Repository --> SQLite / PostgreSQL
      |
      +--> Triage Service --> AI Provider Adapter
      |                         +--> Mock deterministic provider
      |                         +--> OpenAI-compatible provider
      |
      +--> Analytics Service --> Aggregations + recurring keywords
      |
      +--> Prompt Repository --> Prompt version/template
      |
      +--> Run + Audit Repositories --> Triage run history + review change logs
```

## Tech Stack

- Backend: Python, FastAPI, SQLAlchemy, Pydantic
- Database: SQLite by default, PostgreSQL in Docker Compose
- Frontend: React, TypeScript, Vite, lucide-react
- AI: mock provider plus OpenAI-compatible chat completions provider
- Tests: pytest, FastAPI TestClient
- Delivery: Docker Compose, GitHub Actions CI, Alembic migrations

## How To Run Locally

### Backend

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy ..\.env.example .env
uvicorn app.main:app --reload
```

The API will run at `http://localhost:8000`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The dashboard will run at `http://localhost:5173`.

For a guided reviewer path, see `docs/demo-script.md`.

### Import Sample Tickets

Use the dashboard `Import CSV` action and select:

```text
data/sample_tickets.csv
```

The repository includes 1,000 deterministic synthetic tickets. Regenerate them with:

```bash
python scripts/generate_synthetic_tickets.py
```

Seed a running local API and triage the first 100 tickets:

```bash
python scripts/seed_demo.py
```

## Docker Compose

```bash
docker compose up --build
```

Compose runs:

- Frontend: `http://localhost:5173`
- Backend: `http://localhost:8000`
- PostgreSQL: internal `db` service

The Compose setup defaults to mock AI mode, so no API key is required.

## API Overview

- `POST /api/tickets` - create a ticket manually
- `GET /api/tickets` - list tickets with category, priority, status, and team filters
- `GET /api/tickets?search=sync&sort_by=confidence_score&sort_dir=desc` - search and sort the queue
- `POST /api/tickets/import?dry_run=true&idempotency_key=demo-import` - dry-run or idempotent CSV import
- `POST /api/triage/run` - run AI triage for selected tickets or the pending queue
- `GET /api/triage/runs` - list recent triage run records
- `POST /api/triage/jobs` - queue an asynchronous triage job
- `GET /api/triage/jobs/{job_id}` - inspect async job progress and ticket-level failures
- `POST /api/triage/jobs/{job_id}/cancel` - request cancellation
- `POST /api/triage/jobs/{job_id}/retry-failed` - retry failed tickets
- `PATCH /api/tickets/{ticket_id}/review` - update human-reviewed classification and reply
- `GET /api/tickets/{ticket_id}/audit-logs` - list review change history
- `GET /api/analytics` - dashboard analytics
- `GET /api/analytics/observability` - cost, latency, confidence, and job status metrics
- `GET /api/prompt-config` - active prompt template
- `PUT /api/prompt-config` - activate a new prompt version
- `POST /api/prompt-config/experiments` - run a prompt comparison experiment
- `GET /health` - health check

## AI Evaluation

```bash
python scripts/evaluate_mock_classifier.py
```

The report is written to:

```text
docs/evaluation/mock-evaluation.json
```

It includes:

- category accuracy
- priority accuracy
- category confusion matrix
- priority confusion matrix
- average confidence by predicted category

## Database Migrations

Alembic migration files live in `backend/alembic`.

```bash
cd backend
alembic upgrade head
alembic check
```

The app still creates local SQLite tables on startup for reviewer-friendly demos.

## Tests

```bash
python -m pytest backend/tests -q
```

Covered flows:

- deterministic mock classifier behavior
- CSV import and triage API flow
- ticket filtering
- triage run history
- review, escalation, and audit-log updates

## CI

GitHub Actions workflow: `.github/workflows/ci.yml`

It runs:

- backend tests
- OpenAPI contract check
- Alembic migration check
- frontend production build
- frontend high-severity dependency audit
- Docker Compose config validation
- Playwright E2E for import, async job, review audit, and RBAC

## Production Upgrade Path

See `docs/production-upgrade-notes.md` for how to replace demo-friendly pieces with production infrastructure:

- FastAPI background tasks -> durable queue and worker
- demo role header -> OIDC-backed auth
- mock AI -> real provider with schema validation and fallback policy
- SQLite local default -> managed PostgreSQL

## Real AI Smoke Test

See `docs/real-ai-smoke-test.md` for private-key verification steps and sanitized expected output.

## Delivery Package

- `docs/acceptance-checklist.md` - release and handoff checklist
- `docs/runbook.md` - local operations, reset, health checks, and troubleshooting
- `docs/security-and-privacy.md` - data, secrets, AI mode, RBAC, and audit-log notes
- `docs/known-limitations.md` - explicit demo limitations and production upgrade paths
- `CHANGELOG.md` - release summary
- `Taskfile.yml` - optional task runner commands for install, test, build, e2e, seed, and verify
- `LICENSE` - MIT license

## Sample Screenshot Placeholders

Portfolio screenshots in `docs/screenshots/`:

![Dashboard](docs/screenshots/dashboard.png)

![Async jobs and observability](docs/screenshots/async-jobs-observability.png)

![Prompt experiment](docs/screenshots/prompt-ab-test.png)

## What This Project Demonstrates

- Clean REST API design with separated routes, services, repositories, and providers
- AI integration that works with and without secrets
- Deterministic local demo behavior for reviewers
- Human-in-the-loop review workflow
- CSV ingestion and synthetic data generation
- Prompt and model metadata tracking
- Triage run history with latency and failure counts
- Human review audit logs
- Search, sorting, and pagination for operational queues
- AI evaluation and confusion-matrix reporting
- Async jobs, failed-ticket retry, idempotent imports, and demo RBAC
- OpenAPI contract checking and architecture decision records
- Alembic migrations and CI workflow
- Dashboard analytics for internal operations
- Dockerized local delivery
