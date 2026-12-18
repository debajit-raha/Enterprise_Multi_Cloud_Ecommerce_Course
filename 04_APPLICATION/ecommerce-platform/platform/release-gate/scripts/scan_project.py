#!/usr/bin/env python3
"""Offline secret/marker/suppression/workflow-safety scan for reference 56.

Scans the release-gate package and GitHub Actions workflow directory by default.
Never executes workflows, calls AWS or mutates release evidence.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
APP_ROOT = PROJECT_ROOT.parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_ROOTS = [PROJECT_ROOT, APP_ROOT / ".github" / "workflows"]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", "release-evidence"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".yml", ".yaml", ".txt", ".toml", ".cfg", ".ini", ".gitignore", "",
}
FORBIDDEN_NAMES = {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan"}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo", ".tfstate", ".tfplan"}
MAX_FILE_BYTES = 1_000_000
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
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|" + r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    (
        "hardcoded secret assignment",
        re.compile(r"(?i)\b(password|passwd|secret|client_secret)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
    ("static AWS credential variable", re.compile("AWS_ACCESS_KEY" + "_ID|AWS_SECRET_ACCESS" + "_KEY|AWS_SESSION" + "_TOKEN")),
    ("unsafe GitHub trigger", re.compile("pull_request" + "_target")),
    ("write-all workflow permission", re.compile("permissions:\\s*write" + "-all")),
]


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]] if len(sys.argv) > 1 else [p.resolve() for p in DEFAULT_ROOTS]
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    policy_definition_path = (PROJECT_ROOT / "config" / "release_gate_policy.json").resolve()
    for project_root in roots:
        for path in sorted(project_root.rglob("*")):
            relative_parts = path.relative_to(project_root).parts
            if any(part in SKIP_DIRS for part in relative_parts):
                continue
            if path.resolve() in {self_path, policy_definition_path}:
                continue
            if path.name in FORBIDDEN_NAMES or any(path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
                findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: forbidden state/secret/plan file")
                continue
            if not path.is_file():
                continue
            if path.name != ".gitignore" and path.suffix not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            scanned += 1
            relative = path.relative_to(WORKSPACE_ROOT)
            for line_number, line in enumerate(content.splitlines(), start=1):
                for label, pattern in FORBIDDEN_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"RELEASE-GATE SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"RELEASE-GATE SCAN PASSED: scanned {scanned} text files; no secrets, state/plan files, "
        "task markers, suppressions, static AWS credential variables or unsafe workflow tokens found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
