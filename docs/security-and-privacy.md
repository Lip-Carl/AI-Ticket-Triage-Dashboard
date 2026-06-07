# Security And Privacy

This project is a public portfolio-safe demo. It is designed to run without real customer data or AI credentials.

## Data Privacy

- The sample dataset is synthetic.
- No real customer data is included.
- The README includes the note: "This project uses synthetic support tickets and does not contain real customer data."
- Screenshots should use only synthetic demo data.

## Secrets

- `.env` files are ignored by git.
- `.env.example` contains placeholders only.
- `OPENAI_API_KEY` must be supplied through environment variables.
- Do not paste API keys into README, screenshots, issue comments, or test fixtures.

## AI Provider Safety

- Public demos should use `AI_MODE=mock`.
- Real AI mode is optional and documented separately.
- AI result metadata is stored for traceability: model, prompt version, latency, token estimate, and confidence.
- Customer-facing replies are drafts and should be reviewed by a human.

## Demo RBAC

The role switcher uses a demo-only `X-Demo-Role` header.

This demonstrates workflow authorization boundaries, but it is not production authentication.

Production auth should use:

- OIDC or SSO identity provider
- verified server-side claims
- durable actor IDs in audit logs
- least-privilege role assignment

## Audit Logs

Review audit logs store changed fields and old/new values for triage review fields. In a production system, audit logs should also include:

- actor ID
- source IP or device context where appropriate
- retention policy
- tamper-resistant storage controls

## Dependency And Build Hygiene

Recommended checks:

```bash
npm audit --audit-level=high
python -m pytest backend/tests -q
npm run build
npm run e2e
```

## Public Demo Recommendations

- Use mock mode.
- Use synthetic tickets only.
- Disable or restrict real AI mode in public deployments.
- Do not expose stack traces or internal logs publicly.
- Rotate any key that may have been used during testing.
