# Demo Walkthrough

Use this path when showing the project to a technical interviewer or project stakeholder.

## 1. Start The App

```bash
cd backend
uvicorn app.main:app --reload
```

```bash
cd frontend
npm run dev
```

Open:

```text
http://localhost:5173
```

## 2. Seed The Queue

Use the dashboard `Import CSV` button and choose:

```text
data/sample_tickets.csv
```

Call out:

- 1,000 synthetic tickets
- no customer data
- idempotency key support
- dry-run import option

## 3. Run Async Triage

Click `Async Job`.

Call out:

- job progress
- ticket-level status
- cancellation control
- failed-ticket retry path
- mock AI mode works without keys

## 4. Review A Ticket

Select a ticket, edit priority/summary/reply, and click `Save Review`.

Call out:

- human-in-the-loop workflow
- AI fields are suggestions
- audit log records changed fields

## 5. Switch Roles

Switch to `Reviewer`, try to save the prompt, and observe the permission failure.

Call out:

- demo RBAC
- Admin-only prompt changes
- Manager/Admin escalation boundary

## 6. Run Prompt A/B

Use `Prompt A/B` to create a candidate prompt experiment.

Call out:

- prompt versioning
- evaluation-oriented AI iteration
- token and confidence comparisons

## 7. Inspect Observability

Review the Observability panel.

Call out:

- token estimate
- mock cost estimate
- p50/p95 latency
- confidence distribution
- job status breakdown

## 8. Close With Architecture

Show:

- `docs/case-study.md`
- `docs/adr/`
- `docs/openapi.json`
- backend tests and Playwright E2E
