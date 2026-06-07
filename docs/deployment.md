# Deployment Notes

This project is intentionally runnable without an AI key. For a public demo, keep `AI_MODE=mock` unless you have a private backend environment for secrets.

## Recommended Portfolio Deployment

- Frontend: Vercel, Netlify, or any static host that can serve the Vite build.
- Backend: Render, Railway, Fly.io, or a small VM running the FastAPI container.
- Database: Managed PostgreSQL.

## Environment Variables

Backend:

```text
DATABASE_URL=postgresql+psycopg://...
AI_MODE=mock
OPENAI_API_KEY=
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
CORS_ORIGINS=https://your-frontend.example
```

Frontend:

```text
VITE_API_URL=https://your-backend.example
```

## Screenshot Checklist

Capture these views for the README or portfolio page:

- Main dashboard with seeded triaged tickets.
- Filtered urgent or high-priority queue.
- Review panel showing edited classification and customer reply.
- Triage run history and prompt editor.
- Analytics panel with recurring issue keywords.

## Demo Safety

- Use only `data/sample_tickets.csv`.
- Do not commit real `.env` files.
- Keep mock mode enabled for public links.
