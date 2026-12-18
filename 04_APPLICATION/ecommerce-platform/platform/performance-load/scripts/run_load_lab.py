#!/usr/bin/env python3
"""Run the real local loopback performance/load lab and write JSON evidence.

Starts the local SQLite-WAL HTTP target on an ephemeral 127.0.0.1 port, runs the
selected configured profiles (smoke/crud/stress/soak), records actual measured
latency/error/throughput evidence, stops the target and removes temp files.
No cloud credential, cloud API, Kafka, DynamoDB or external network is used.
"""

from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from performance_load.harness import HttpClient, run_selected_profiles


def _load_config(path: Path) -> dict[str, Any]:
    config = json.loads(path.read_text(encoding="utf-8"))
    if config.get("schema_version") != 1 or config.get("reference") != "55":
        raise ValueError("profile config must declare schema_version 1 and reference 55")
    if not isinstance(config.get("profiles"), dict) or not config["profiles"]:
        raise ValueError("profile config must contain a non-empty profiles object")
    return config


def _start_target(db_path: Path, pool_size: int) -> tuple[subprocess.Popen[str], int]:
    environment = os.environ.copy()
    existing_pythonpath = environment.get("PYTHONPATH")
    environment["PYTHONPATH"] = (
        str(SRC_ROOT) if not existing_pythonpath else f"{SRC_ROOT}{os.pathsep}{existing_pythonpath}"
    )
    environment["PYTHONUNBUFFERED"] = "1"
    process = subprocess.Popen(
        [
            sys.executable,
            "-m",
            "performance_load.target",
            "--db",
            str(db_path),
            "--port",
            "0",
            "--pool-size",
            str(pool_size),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=environment,
    )
    line = process.stdout.readline() if process.stdout is not None else ""
    try:
        payload = json.loads(line)
    except json.JSONDecodeError as error:
        stderr = process.stderr.read() if process.stderr is not None else ""
        process.kill()
        raise RuntimeError(f"target did not report READY: {line!r}; stderr={stderr[-500:]}") from error
    if payload.get("status") != "READY" or payload.get("host") != "127.0.0.1":
        process.kill()
        raise RuntimeError(f"unexpected target readiness payload: {payload}")
    return process, int(payload["port"])


def _stop_target(process: subprocess.Popen[str]) -> None:
    if process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=5)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def _database_size_bytes(db_path: Path) -> int:
    total = 0
    for candidate in (db_path, Path(str(db_path) + "-wal"), Path(str(db_path) + "-shm")):
        if candidate.exists():
            total += candidate.stat().st_size
    return total


def _final_target_stats(host: str, port: int) -> dict[str, Any]:
    client = HttpClient(host, port)
    try:
        status, payload = client.request("GET", "/v1/outbox/stats")
        if status != 200:
            raise RuntimeError(f"final outbox stats returned status {status}")
        return payload
    finally:
        client.close()


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Run real local performance/load lab profiles")
    parser.add_argument("--config", default=str(PACKAGE_ROOT / "config" / "lab_profiles.json"))
    parser.add_argument("--validation", action="store_true", help="Run validation-scaled profiles from config.validation")
    parser.add_argument("--profile", action="append", default=[], help="Profile name to run (repeatable)")
    parser.add_argument("--all", action="store_true", help="Run all configured full profiles")
    parser.add_argument("--pool-size", type=int, default=8, help="Target SQLite connection-pool size")
    parser.add_argument("--db", default="", help="Optional existing/new SQLite DB path; default is a temporary disposable file")
    parser.add_argument("--output", default="", help="Optional JSON evidence output path")
    args = parser.parse_args(argv)

    config = _load_config(Path(args.config))
    if args.validation and (args.profile or args.all):
        print("--validation cannot be combined with --profile/--all", file=sys.stderr)
        return 2
    if args.validation:
        selected = None
    elif args.all:
        selected = None
    elif args.profile:
        selected = args.profile
    else:
        selected = ["smoke"]

    temp_root: Path | None = None
    if args.db:
        db_path = Path(args.db).resolve()
        db_path.parent.mkdir(parents=True, exist_ok=True)
    else:
        temp_root = Path(tempfile.mkdtemp(prefix="ecom-perf55-"))
        db_path = temp_root / "load-lab.sqlite3"

    process: subprocess.Popen[str] | None = None
    try:
        process, port = _start_target(db_path, args.pool_size)
        run_result = run_selected_profiles(
            "127.0.0.1",
            port,
            config,
            validation=args.validation,
            only_profiles=selected if selected is not None else None,
        )
        final_stats = _final_target_stats("127.0.0.1", port)
        db_size = _database_size_bytes(db_path)
        evidence: dict[str, Any] = {
            "reference": "55",
            "mode": run_result["mode"],
            "local_only": True,
            "host": {
                "bind_host": "127.0.0.1",
                "platform": platform.platform(),
                "python_version": platform.python_version(),
                "sqlite_version": sqlite3.sqlite_version,
                "pool_size": args.pool_size,
            },
            "target": {
                "database_engine": "sqlite-wal",
                "database_role": "temporary disposable local database",
                "database_size_bytes": db_size,
            },
            "profiles": run_result["results"],
            "final_outbox_stats": final_stats,
            "overall_passed": run_result["overall_passed"],
            "cloud_actions": "NOT EXECUTED",
            "note": (
                "Measured from actual local loopback HTTP requests against the SQLite-WAL target; "
                "lab acceptance thresholds only, not production/cloud SLO or capacity claims."
            ),
        }
        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(json.dumps(evidence, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(
            json.dumps(
                {
                    "mode": evidence["mode"],
                    "overall_passed": evidence["overall_passed"],
                    "profiles": [
                        {
                            "profile": item["profile"],
                            "total_requests": item["total_requests"],
                            "errors": item["errors"],
                            "throughput_rps": item["throughput_rps"],
                            "p50_ms": item["latency_ms"]["p50"],
                            "p95_ms": item["latency_ms"]["p95"],
                            "p99_ms": item["latency_ms"]["p99"],
                            "slo_passed": item["lab_slo"]["passed"],
                        }
                        for item in evidence["profiles"]
                    ],
                    "final_outbox_stats": final_stats,
                    "database_size_bytes": db_size,
                    "output": args.output or None,
                    "cloud_actions": "NOT EXECUTED",
                },
                indent=2,
                sort_keys=True,
            )
        )
        return 0 if evidence["overall_passed"] else 1
    finally:
        if process is not None:
            _stop_target(process)
        if temp_root is not None:
            shutil.rmtree(temp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
