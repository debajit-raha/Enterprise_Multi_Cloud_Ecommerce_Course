#!/usr/bin/env python3
"""Local secret/marker/suppression scan for the environment lifecycle project.

This is a teaching guardrail, not a replacement for a dedicated secret scanner.
It skips runtime state, Python caches, the project scanner itself and binary
files. It never calls AWS or Terraform.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

SKIP_DIRS = {".lifecycle", "__pycache__", ".git", ".pytest_cache"}
SKIP_SUFFIXES = {".pyc", ".pyo", ".sqlite", ".db"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".ps1", ".cmd", ".txt", ".yml", ".yaml",
    ".toml", ".cfg", ".ini", "", ".gitignore",
}
MAX_FILE_BYTES = 1_000_000

# Build sensitive literals from fragments so this scanner does not flag itself.
FORBIDDEN_PATTERNS = [
    ("TODO/FIXME/HACK marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK")),
    ("lint/type suppression", re.compile("@ts-" + "ignore|@ts-" + "expect-error|# type: " + "ignore")),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("AWS secret access key assignment", re.compile(
        r"aws_secret_access_key\s*[:=]\s*['\"][A-Za-z0-9/+=]{20,}['\"]", re.IGNORECASE)),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("hardcoded password assignment", re.compile(
        r"(?i)\b(password|passwd|secret)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]")),
]


def main() -> int:
    project_root = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent
    if not project_root.is_dir():
        print(f"project root not found: {project_root}", file=sys.stderr)
        return 2
    findings: list[str] = []
    scanned = 0
    for path in sorted(project_root.rglob("*")):
        if any(part in SKIP_DIRS for part in path.relative_to(project_root).parts):
            continue
        if not path.is_file():
            continue
        if path.resolve() == Path(__file__).resolve():
            continue
        if path.suffix in SKIP_SUFFIXES:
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
        relative = path.relative_to(project_root)
        for line_number, line in enumerate(text.splitlines(), start=1):
            for label, pattern in FORBIDDEN_PATTERNS:
                if pattern.search(line):
                    findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"PROJECT SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"PROJECT SCAN PASSED: scanned {scanned} text files; "
        "no hardcoded secrets, TODO/FIXME/HACK markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
