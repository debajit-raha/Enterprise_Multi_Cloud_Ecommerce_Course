#!/usr/bin/env python3
"""Run real SQLite EXPLAIN QUERY PLAN checks for the load lab hot queries.

Creates a temporary SQLite WAL database (or uses --db) and verifies that hot
read/list/outbox queries use an index/primary key rather than an unexpected
full table scan. This is local SQLite evidence, not PostgreSQL/DynamoDB proof.
"""

from __future__ import annotations

import argparse
import json
import platform
import shutil
import sqlite3
import sys
import tempfile
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from performance_load.schema import apply_schema, configure_connection, query_plan_report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify local SQLite query plans use indexes")
    parser.add_argument("--db", default="", help="Optional SQLite database path; default temporary disposable file")
    parser.add_argument("--output", default="", help="Optional JSON report path")
    args = parser.parse_args(argv)
    temp_root: Path | None = None
    if args.db:
        db_path = Path(args.db).resolve()
        db_path.parent.mkdir(parents=True, exist_ok=True)
    else:
        temp_root = Path(tempfile.mkdtemp(prefix="ecom-perf55-plan-"))
        db_path = temp_root / "plan-check.sqlite3"
    connection: sqlite3.Connection | None = None
    try:
        connection = sqlite3.connect(str(db_path), isolation_level=None)
        configure_connection(connection)
        apply_schema(connection)
        report = query_plan_report(connection)
        passed = all(item["passed"] for item in report)
        payload = {
            "reference": "55",
            "local_only": True,
            "database_engine": "sqlite",
            "sqlite_version": sqlite3.sqlite_version,
            "platform": platform.platform(),
            "queries_checked": len(report),
            "queries_passed": sum(1 for item in report if item["passed"]),
            "overall_passed": passed,
            "plans": report,
            "note": "Local SQLite EXPLAIN QUERY PLAN evidence only; PostgreSQL EXPLAIN (ANALYZE, BUFFERS) and DynamoDB access review remain cloud/lab procedures.",
            "cloud_actions": "NOT EXECUTED",
        }
        if args.output:
            output_path = Path(args.output)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            output_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
        print(json.dumps(payload, indent=2, sort_keys=True))
        return 0 if passed else 1
    finally:
        if connection is not None:
            connection.close()
        if temp_root is not None:
            shutil.rmtree(temp_root, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(main())
