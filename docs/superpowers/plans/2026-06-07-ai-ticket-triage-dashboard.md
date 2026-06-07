# AI Ticket Triage Dashboard Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a portfolio-grade AI-assisted support ticket triage dashboard with a FastAPI backend, React TypeScript frontend, mock AI mode, OpenAI-compatible real mode, analytics, CSV ingestion, and tests.

**Architecture:** The backend is split into API routes, services, repositories, SQLAlchemy models, and AI provider adapters. The frontend is a dashboard-oriented Vite React app that consumes REST APIs and keeps review edits explicit. SQLite is the local default, with Docker Compose wiring PostgreSQL for a more production-shaped run.

**Tech Stack:** Python, FastAPI, SQLAlchemy, SQLite/PostgreSQL, pytest, React, TypeScript, Vite, lucide-react, Docker Compose.

---

### Task 1: Backend Foundation

**Files:**
- Create: `backend/app/config.py`
- Create: `backend/app/database.py`
- Create: `backend/app/models.py`
- Create: `backend/app/schemas.py`
- Create: `backend/app/main.py`
- Create: `backend/requirements.txt`

- [x] **Step 1: Define settings**

Use `pydantic-settings` to read `DATABASE_URL`, `AI_MODE`, `OPENAI_API_KEY`, `OPENAI_BASE_URL`, `OPENAI_MODEL`, and `CORS_ORIGINS`.

- [x] **Step 2: Define SQLAlchemy models**

Create `Ticket` and `PromptConfig` models. Keep AI result metadata on the ticket row for simple querying.

- [x] **Step 3: Define API schemas**

Create Pydantic request/response models for ticket creation, review updates, imports, triage runs, analytics, and prompt config.

- [x] **Step 4: Add FastAPI app factory**

Register route modules and initialize database tables at startup.

### Task 2: AI Triage and Ticket APIs

**Files:**
- Create: `backend/app/ai/base.py`
- Create: `backend/app/ai/mock_provider.py`
- Create: `backend/app/ai/openai_provider.py`
- Create: `backend/app/repositories/tickets.py`
- Create: `backend/app/repositories/prompts.py`
- Create: `backend/app/services/triage_service.py`
- Create: `backend/app/services/ticket_service.py`
- Create: `backend/app/services/analytics_service.py`
- Create: `backend/app/api/routes/tickets.py`
- Create: `backend/app/api/routes/triage.py`
- Create: `backend/app/api/routes/analytics.py`
- Create: `backend/app/api/routes/prompts.py`

- [x] **Step 1: Implement deterministic mock classifier**

Classify category, priority, team, confidence, summary, reply, model, prompt version, and token estimate from ticket text and plan.

- [x] **Step 2: Implement OpenAI-compatible adapter**

Call `/chat/completions` with JSON output instructions and parse a normalized triage result. Do not require a key unless `AI_MODE=real`.

- [x] **Step 3: Implement REST APIs**

Add ticket import, manual creation, list filters, triage run, review update, analytics, and prompt config endpoints.

### Task 3: Tests and Dataset

**Files:**
- Create: `backend/tests/conftest.py`
- Create: `backend/tests/test_mock_classifier.py`
- Create: `backend/tests/test_api_import_triage.py`
- Create: `backend/tests/test_review_workflow.py`
- Create: `scripts/generate_synthetic_tickets.py`
- Generate: `data/sample_tickets.csv`

- [x] **Step 1: Test mock classifier**

Verify deterministic category, priority, team, and confidence behavior.

- [x] **Step 2: Test import and triage API flow**

Upload a CSV, verify imported tickets, run triage, and assert metadata is saved.

- [x] **Step 3: Test review workflow**

Create a ticket, update reviewer-owned fields, and verify status/reply/classification changes.

- [x] **Step 4: Generate sample data**

Generate 1,000 deterministic synthetic support tickets.

### Task 4: Frontend Dashboard

**Files:**
- Create: `frontend/package.json`
- Create: `frontend/index.html`
- Create: `frontend/tsconfig.json`
- Create: `frontend/vite.config.ts`
- Create: `frontend/src/main.tsx`
- Create: `frontend/src/App.tsx`
- Create: `frontend/src/api.ts`
- Create: `frontend/src/types.ts`
- Create: `frontend/src/styles.css`
- Create: `frontend/src/components/*.tsx`

- [x] **Step 1: Build API client and types**

Keep fetch calls centralized and typed.

- [x] **Step 2: Build dashboard workflow**

Show KPIs, filters, table, detail review panel, import control, manual ticket form, and triage action.

- [x] **Step 3: Add operational loading and error states**

Keep actions visible and disable buttons while requests are active.

### Task 5: Delivery Docs and Verification

**Files:**
- Create: `.env.example`
- Create: `.gitignore`
- Create: `docker-compose.yml`
- Create: `backend/Dockerfile`
- Create: `frontend/Dockerfile`
- Create: `.dockerignore`
- Create: `README.md`

- [x] **Step 1: Document problem, business context, workflow, AI design, architecture, run commands, screenshots placeholders, and portfolio note**

- [x] **Step 2: Run backend tests**

Run `pytest`.

- [x] **Step 3: Run frontend build**

Run `npm run build`.
