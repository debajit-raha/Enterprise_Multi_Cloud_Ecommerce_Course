#!/usr/bin/env python3
"""Offline secret/marker/residue scan for the reference 61 streaming lab.

Teaching guardrail only, not a full secret scanner. Scans the package by
default, skips cache directories, forbids state/plan/tfvars/backend/DB/cache
residue and never calls a broker, Schema Registry, Confluent Cloud or AWS.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_ROOTS = [PROJECT_ROOT]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".txt", ".yml", ".yaml", ".toml", ".cfg",
    ".ini", ".gitignore", ".tf", "",
}
FORBIDDEN_NAMES = {
    "terraform.tfstate",
    "terraform.tfplan",
    "backend.hcl",
    "terraform.tfvars",
}
FORBIDDEN_SUFFIXES = {
    ".sqlite", ".sqlite3", ".db", ".db-wal", ".db-shm", ".sqlite-wal",
    ".sqlite-shm", ".tfstate", ".tfplan", ".pyc", ".pyo", ".log", ".pem",
    ".key", ".p12", ".jks",
}
MAX_FILE_BYTES = 1_000_000

# Fragments prevent the scanner from matching its own patterns.
FORBIDDEN_PATTERNS = [
    ("task marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK")),
    (
        "lint/type suppression",
        re.compile(
            "#\\s*no" + "qa\\b|#\\s*type:\\s*" + "ignore\\b|@Suppress" + "Warnings"
        ),
    ),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("GCP OAuth access token", re.compile(r"\b" + "ya" + r"29\.[0-9A-Za-z_-]{20,}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    (
        "Confluent cluster id",
        re.compile(r"\blkc-[a-z0-9]{4,}\b"),
    ),
    (
        "hardcoded secret assignment",
        re.compile(
            r"(?i)\b(password|passwd|secret|client_secret|api_key|sasl_password|"
            r"bootstrap\.servers)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"
        ),
    ),
]


def main() -> int:
    roots = (
        [Path(arg).resolve() for arg in sys.argv[1:]]
        if len(sys.argv) > 1
        else [path.resolve() for path in DEFAULT_ROOTS]
    )
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    for project_root in roots:
        for path in sorted(project_root.rglob("*")):
            relative_parts = path.relative_to(project_root).parts
            if any(part in SKIP_DIRS for part in relative_parts):
                continue
            if path.resolve() == self_path:
                continue
            if path.name in FORBIDDEN_NAMES or any(
                path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES
            ):
                findings.append(
                    f"{path.relative_to(WORKSPACE_ROOT)}: forbidden DB/state/cache/secret file"
                )
                continue
            if not path.is_file():
                continue
            if path.name != ".gitignore" and path.suffix not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            scanned += 1
            relative = path.relative_to(WORKSPACE_ROOT)
            for line_number, line in enumerate(text.splitlines(), start=1):
                for label, pattern in FORBIDDEN_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"STREAMING LAB SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"STREAMING LAB SCAN PASSED: scanned {scanned} text files; no hardcoded secrets, "
        "DB/state/plan/tfvars/backend/cache/log residue, task markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
