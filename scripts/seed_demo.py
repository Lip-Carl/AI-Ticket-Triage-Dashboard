from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]


def post_json(api_url: str, path: str, payload: dict) -> dict:
    request = Request(
        f"{api_url.rstrip('/')}{path}",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urlopen(request, timeout=60) as response:
        return json.loads(response.read().decode("utf-8"))


def upload_csv(api_url: str, path: Path) -> dict:
    boundary = "----triage-dashboard-seed"
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{path.name}"\r\n'
        "Content-Type: text/csv\r\n\r\n"
    ).encode("utf-8") + path.read_bytes() + f"\r\n--{boundary}--\r\n".encode("utf-8")
    request = Request(
        f"{api_url.rstrip('/')}/api/tickets/import",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        method="POST",
    )
    with urlopen(request, timeout=120) as response:
        return json.loads(response.read().decode("utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description="Seed the running local API with the synthetic demo dataset.")
    parser.add_argument("--api-url", default="http://localhost:8000")
    parser.add_argument("--dataset", default=str(ROOT / "data" / "sample_tickets.csv"))
    parser.add_argument("--triage-limit", type=int, default=100)
    args = parser.parse_args()

    try:
        import_result = upload_csv(args.api_url, Path(args.dataset))
        triage_result = post_json(args.api_url, "/api/triage/run", {"limit": args.triage_limit})
    except HTTPError as exc:
        raise SystemExit(f"API returned {exc.code}: {exc.read().decode('utf-8')}") from exc
    except URLError as exc:
        raise SystemExit(f"Could not reach {args.api_url}. Start the backend first.") from exc

    print(f"Imported {import_result['imported']} tickets, skipped {import_result['skipped']}.")
    print(f"Triaged {triage_result['processed']} tickets, failed {triage_result.get('failed', 0)}.")
    print("Dashboard: http://localhost:5173")


if __name__ == "__main__":
    main()
