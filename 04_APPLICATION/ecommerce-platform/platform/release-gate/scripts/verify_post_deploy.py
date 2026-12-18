#!/usr/bin/env python3
"""Post-deploy smoke verifier for approved release URLs.

Calls only the explicitly supplied approved health URLs with standard-library
HTTP GET, records actual status/latency, and does not call AWS or modify any
resource. Local tests point it at a temporary loopback HTTP server; cloud URLs
are NOT EXECUTED by local validation.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def probe_url(url: str, timeout_seconds: float) -> dict[str, Any]:
    started = time.perf_counter()
    result: dict[str, Any] = {"url": url, "passed": False}
    try:
        request = Request(url, headers={"Accept": "application/json", "User-Agent": "ecom-release-gate/56"})
        # Explicit approved URL input only; this helper never discovers endpoints.
        with urlopen(request, timeout=timeout_seconds) as response:
            status = int(response.status)
            raw = response.read(65536)
        elapsed_ms = round((time.perf_counter() - started) * 1000.0, 3)
        result.update({"status": status, "latency_ms": elapsed_ms})
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            payload = None
        result["json_status"] = payload.get("status") if isinstance(payload, dict) else None
        result["passed"] = status == 200 and result["json_status"] in {"UP", "ok", "OK"}
        if not result["passed"]:
            result["error"] = "expected HTTP 200 with JSON status UP/ok"
    except HTTPError as error:
        result.update({"status": error.code, "error": f"HTTPError {error.code}", "latency_ms": round((time.perf_counter() - started) * 1000.0, 3)})
    except (URLError, TimeoutError, OSError) as error:
        result.update({"status": None, "error": f"{type(error).__name__}: {error}", "latency_ms": round((time.perf_counter() - started) * 1000.0, 3)})
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Post-deploy smoke probe for approved release URLs")
    parser.add_argument("--url", action="append", default=[], help="Approved health URL (repeatable)")
    parser.add_argument("--bundle", default="", help="Optional release bundle with deployment.smoke_urls")
    parser.add_argument("--timeout-seconds", type=float, default=10.0)
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)
    urls = list(args.url)
    bundle_path = Path(args.bundle) if args.bundle else None
    if bundle_path is not None and bundle_path.is_file():
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        deployment = bundle.get("deployment", {})
        if isinstance(deployment, dict):
            configured = deployment.get("smoke_urls", [])
            if isinstance(configured, list):
                urls.extend(str(item) for item in configured if isinstance(item, str))
    urls = list(dict.fromkeys(urls))
    if not urls:
        print("no smoke URLs supplied", file=sys.stderr)
        return 2
    results = [probe_url(url, args.timeout_seconds) for url in urls]
    passed = all(item["passed"] for item in results)
    payload = {
        "reference": "56",
        "checked_at": utc_now(),
        "smoke_passed": passed,
        "checks": results,
        "checks_count": len(results),
        "cloud_actions": "EXECUTED_ONLY_WHEN_CALLED_BY_APPROVED_WORKFLOW",
        "note": "Smoke probes only check the supplied approved URLs; they do not prove complete service correctness or zero cost.",
    }
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
