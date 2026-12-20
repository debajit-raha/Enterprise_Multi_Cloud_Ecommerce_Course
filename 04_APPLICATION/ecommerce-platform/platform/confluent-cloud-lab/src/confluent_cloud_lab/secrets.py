"""Offline secret, marker and residue scanning for the reference 62 package.

This is a teaching guardrail, not a full secret scanner. It never calls a cloud
or broker API and reads only text files under the requested roots.
"""

from __future__ import annotations

import re
from pathlib import Path

SKIP_DIRS = {".git"}
RESIDUE_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"}
FORBIDDEN_NAMES = {
    "terraform.tfstate",
    "terraform.tfplan",
    "backend.hcl",
    "terraform.tfvars",
    "terraform.tfvars.json",
    ".terraform.lock.hcl",
}
FORBIDDEN_SUFFIXES = {
    ".sqlite", ".sqlite3", ".db", ".db-wal", ".db-shm", ".sqlite-wal",
    ".sqlite-shm", ".tfstate", ".tfplan", ".tfvars", ".pyc", ".pyo", ".log",
    ".pem", ".key", ".p12", ".jks",
}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".txt", ".yml", ".yaml", ".toml", ".cfg",
    ".ini", ".gitignore", ".tf", ".hcl", "",
}
MAX_FILE_BYTES = 1_000_000

FORBIDDEN_PATTERNS = [
    ("task marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK|PLACE" + "HOLDER")),
    (
        "lint/type suppression",
        re.compile(
            "#\\s*no" + "qa\\b|#\\s*type:\\s*" + "ignore\\b|@Suppress" + "Warnings|pragma:\\s*no\\s*cover"
        ),
    ),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("GCP OAuth access token", re.compile(r"\b" + "ya" + r"29\.[0-9A-Za-z_-]{20,}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    ("Confluent cluster id", re.compile(r"\blkc-[a-z0-9]{4,}\b")),
    (
        "hardcoded secret assignment",
        re.compile(
            r"(?i)\b(password|passwd|secret|client_secret|api_key|api_secret|"
            r"sasl_password|access_key|bootstrap\.servers)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"
        ),
    ),
]


def scan_project(
    roots: list[Path], skip_paths: tuple[Path, ...] = ()
) -> tuple[list[str], int]:
    """Return (findings, scanned_text_file_count)."""

    resolved_skips = {path.resolve() for path in skip_paths}
    findings: list[str] = []
    scanned = 0
    for root in roots:
        root = root.resolve()
        if not root.exists():
            findings.append(f"{root}: scan root does not exist")
            continue
        for path in sorted(root.rglob("*")):
            relative_parts = path.relative_to(root).parts
            if any(part in SKIP_DIRS for part in relative_parts):
                continue
            if path.is_dir():
                if path.name in RESIDUE_DIRS:
                    findings.append(f"{path}: forbidden residue directory")
                continue
            if path.resolve() in resolved_skips:
                continue
            if path.name in FORBIDDEN_NAMES or any(
                path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES
            ):
                findings.append(f"{path}: forbidden state/plan/tfvars/backend/cache/secret file")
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
            for line_number, line in enumerate(text.splitlines(), start=1):
                for label, pattern in FORBIDDEN_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{path}:{line_number}: {label}")
    return findings, scanned


def secret_boundary_errors(package_root: Path) -> list[str]:
    """Scan package files and assert secret-boundary config is intact."""

    findings, _ = scan_project([package_root])
    return list(findings)
