# Production Upgrade Notes

This repository is optimized for a public portfolio demo. The design leaves clear upgrade paths for production.

## Background Jobs

Current demo:

- FastAPI `BackgroundTasks`
- SQLite-friendly local job records
- simple cancel flag and failed-ticket retry

Production upgrade:

- Celery, RQ, Dramatiq, or a managed queue
- separate worker process
- durable retries with exponential backoff
- dead-letter queue
- distributed locking for duplicate job prevention

## Authentication And Authorization

Current demo:

- `X-Demo-Role` header
- Reviewer, Manager, Admin role simulation

Production upgrade:

- OIDC provider such as Auth0, Okta, Clerk, or Azure AD
- server-side authorization from verified identity claims
- audit log actor IDs
- role management in database or identity provider groups

## Database

Current demo:

- SQLite default for local review
- PostgreSQL through Docker Compose
- Alembic migrations included

Production upgrade:

- managed PostgreSQL
- migration-only schema management
- backups and PITR
- connection pooling
- row-level retention policies for audit logs

## AI Provider Reliability

Current demo:

- deterministic mock provider
- OpenAI-compatible provider
- token and latency metadata

Production upgrade:

- JSON schema validation and repair
- provider timeout budgets
- retry with jitter on retryable failures
- model fallback policy
- real labeled evaluation set
- prompt regression gates in CI

## Frontend

Current demo:

- React dashboard
- Playwright E2E for key flows

Production upgrade:

- generated TypeScript client from OpenAPI
- route-level code splitting
- error boundaries
- keyboard and accessibility audit
- hosted screenshots and smoke tests after deployment
