#!/usr/bin/env python3
"""Offline secret/marker/suppression/state scan for the GCP portability slice.

This is a teaching guardrail rather than a full secret scanner. It scans the
GCP adapter package and the GCP Terraform root by default, skips binary and
cache directories, and never calls GCP or Terraform.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_ROOTS = [
    PROJECT_ROOT,
    WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform" / "environments" / "gcp-dev",
]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".terraform", ".mypy_cache"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".sqlite", ".db"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".ps1", ".cmd", ".txt", ".yml", ".yaml",
    ".toml", ".cfg", ".ini", ".hcl", ".tf", ".tftest", ".example", ".gitignore", "",
}
MAX_FILE_BYTES = 1_000_000

# Build forbidden literals from fragments so this scanner does not flag itself.
FORBIDDEN_PATTERNS = [
    ("task marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK")),
    (
        "lint/type suppression",
        re.compile(
            "#\\s*no" + "qa\\b|#\\s*type:\\s*" + "ignore\\b|@ts-" + "ignore|@ts-"
            + "expect-error|@Suppress" + "Warnings"
        ),
    ),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("GCP OAuth access token", re.compile(r"\b" + "ya" + r"29\.[0-9A-Za-z_-]{20,}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    (
        "hardcoded secret assignment",
        re.compile(r"(?i)\b(password|passwd|secret|client_secret|private_key)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
]
FORBIDDEN_NAMES = {"terraform.tfvars", "backend.hcl", "crash.log", "gcp-credentials.json", "application_default_credentials.json"}
FORBIDDEN_SUFFIXES = {".tfstate", ".tfstate.backup", ".tfplan"}


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]] if len(sys.argv) > 1 else [p.resolve() for p in DEFAULT_ROOTS]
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
            if path.name in FORBIDDEN_NAMES or any(path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
                findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: forbidden state/plan/secret file")
                continue
            if not path.is_file() or path.suffix in SKIP_SUFFIXES:
                continue
            if path.name != ".gitignore" and path.name != ".terraform.lock.hcl" and path.suffix not in TEXT_SUFFIXES:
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
        print(f"GCP SLICE SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"GCP SLICE SCAN PASSED: scanned {scanned} text files; no hardcoded secrets, "
        "state/plan/secret files, task markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
