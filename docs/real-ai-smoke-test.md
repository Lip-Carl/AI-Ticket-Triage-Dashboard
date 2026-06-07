# Real AI Mode Smoke Test

This project runs without an API key by default. To verify the OpenAI-compatible provider, run a local smoke test with a private key.

## Environment

```bash
AI_MODE=real
OPENAI_API_KEY=your-openai-compatible-api-key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
```

Do not commit `.env`.

## Smoke Test Steps

1. Start the backend.
2. Create one ticket through the UI or API.
3. Run triage for that ticket.
4. Confirm the response includes:
   - `ai_model`
   - `prompt_version`
   - `latency_ms`
   - `token_estimate`
   - `confidence_score`

## Sanitized Example Output

```json
{
  "ticket_id": "TKT-DEMO-REAL",
  "category": "INTEGRATION",
  "priority": "HIGH",
  "assigned_team": "Engineering",
  "summary": "Customer reports webhook delivery failures after rotating credentials.",
  "suggested_reply": "Hi, thanks for the detail. Our Engineering team is reviewing the webhook delivery issue and will follow up with the next update shortly.",
  "confidence_score": 0.86,
  "ai_model": "gpt-4o-mini",
  "prompt_version": "v1",
  "latency_ms": 1420,
  "token_estimate": 612
}
```

## Expected Failure Modes

- Missing key with `AI_MODE=real`: backend returns a service error.
- Provider timeout: async job records a ticket-level failure reason.
- Invalid JSON from provider: adapter normalization should prevent unhandled UI failure.
