from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "backend"))

from app.main import create_app  # noqa: E402


REQUIRED_ENDPOINTS = {
    ("POST", "/api/triage/jobs"),
    ("GET", "/api/triage/jobs/{job_id}"),
    ("POST", "/api/triage/jobs/{job_id}/cancel"),
    ("POST", "/api/triage/jobs/{job_id}/retry-failed"),
    ("GET", "/api/analytics/observability"),
    ("POST", "/api/prompt-config/experiments"),
    ("GET", "/api/tickets/{ticket_id}/audit-logs"),
    ("POST", "/api/tickets/import"),
}


def main() -> None:
    app = create_app(init_database=False)
    openapi = app.openapi()
    available = {
        (method.upper(), path)
        for path, methods in openapi["paths"].items()
        for method in methods.keys()
    }
    missing = sorted(REQUIRED_ENDPOINTS - available)
    output_path = ROOT / "docs" / "openapi.json"
    output_path.write_text(json.dumps(openapi, indent=2), encoding="utf-8")
    if missing:
        for method, path in missing:
            print(f"Missing contract endpoint: {method} {path}")
        raise SystemExit(1)
    print(f"OpenAPI contract verified. Wrote {output_path}")


if __name__ == "__main__":
    main()
