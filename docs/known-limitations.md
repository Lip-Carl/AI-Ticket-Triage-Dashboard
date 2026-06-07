# Known Limitations

This project intentionally balances production-shaped architecture with portfolio demo simplicity.

## Background Jobs

Async triage uses FastAPI background tasks. This is suitable for local demos but not durable production job execution.

Production upgrade:

- queue system such as Celery, RQ, Dramatiq, or a managed queue
- separate worker process
- durable retry policy
- dead-letter queue
- job leasing or distributed locks

## Demo RBAC

The frontend role switcher sends `X-Demo-Role`. This is not authentication.

Production upgrade:

- OIDC-backed login
- server-verified claims
- role assignment from identity provider groups
- actor IDs in audit logs

## Mock AI Evaluation

The evaluation dataset is synthetic and deterministic. It is useful for demonstrating evaluation workflow, not for claiming production model quality.

Production upgrade:

- labeled real-world validation set
- prompt regression gates
- model output schema validation and repair
- fallback model policy

## Database Lifecycle

The app creates tables on startup for reviewer convenience while also providing Alembic migrations.

Production upgrade:

- run migrations explicitly
- remove startup `create_all`
- use managed PostgreSQL
- define backup and retention policies

## Frontend State

The app uses local component state and direct API calls. This is sufficient for the current scope.

Production upgrade:

- generated OpenAPI TypeScript client
- query cache such as TanStack Query or SWR
- route-level code splitting
- accessibility and keyboard-navigation audits

## Deployment

No hosted live URL is included yet. The project is currently local-first with Docker Compose support.

Recommended next step:

- deploy frontend to Vercel or Netlify
- deploy backend to Render, Railway, Fly.io, or similar
- use managed PostgreSQL
