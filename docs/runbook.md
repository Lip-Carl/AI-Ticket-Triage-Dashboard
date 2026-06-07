# Runbook

Operational notes for running, resetting, testing, and troubleshooting the demo.

## Start Locally

Backend:

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy ..\.env.example .env
uvicorn app.main:app --reload
```

Frontend:

```bash
cd frontend
npm install
npm run dev
```

Open:

```text
http://localhost:5173
```

## Seed Demo Data

With the backend running:

```bash
python scripts/seed_demo.py --triage-limit 100
```

The script imports `data/sample_tickets.csv`, skips duplicates, runs mock triage, and prints the dashboard URL.

## Reset Local SQLite Data

Stop the backend, then remove the local database:

```powershell
Remove-Item backend\triage.db -ErrorAction SilentlyContinue
```

Restart the backend. Tables and the default prompt are recreated on startup.

## Health Checks

Backend:

```bash
curl http://localhost:8000/health
```

Frontend:

```bash
curl http://localhost:5173
```

API docs:

```text
http://localhost:8000/docs
```

## Switch AI Modes

Mock mode:

```text
AI_MODE=mock
OPENAI_API_KEY=
```

Real mode:

```text
AI_MODE=real
OPENAI_API_KEY=your-openai-compatible-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

Use mock mode for public demos.

## Docker Compose

Start:

```bash
docker compose up --build
```

Stop:

```bash
docker compose down
```

Reset PostgreSQL demo volume:

```bash
docker compose down -v
```

## Verification Commands

Backend tests:

```bash
python -m pytest backend/tests -q
```

OpenAPI contract:

```bash
python scripts/check_api_contract.py
```

Frontend build:

```bash
cd frontend
npm run build
```

E2E tests:

```bash
cd frontend
npm run e2e
```

Alembic clean database check:

```powershell
cd backend
$env:DATABASE_URL='sqlite:///./alembic_check.db'
Remove-Item .\alembic_check.db -ErrorAction SilentlyContinue
alembic upgrade head
alembic check
Remove-Item .\alembic_check.db -ErrorAction SilentlyContinue
```

## Common Issues

### Frontend Shows `Failed to fetch`

Check:

- Backend is running on `http://localhost:8000`.
- `VITE_API_URL` points to the backend.
- `CORS_ORIGINS` includes the frontend URL.
- Custom header `X-Demo-Role` is allowed by backend CORS.

### Import Skips All Tickets

This usually means the dataset was already imported. Use a new idempotency key or reset the database.

### Real AI Mode Returns Service Error

Check:

- `AI_MODE=real`
- `OPENAI_API_KEY` is set in the backend environment.
- `OPENAI_BASE_URL` points to an OpenAI-compatible endpoint.

### Playwright Port Conflict

Stop processes using `5174` or `8010`, then rerun:

```powershell
netstat -ano | Select-String ':5174\s'
netstat -ano | Select-String ':8010\s'
```
