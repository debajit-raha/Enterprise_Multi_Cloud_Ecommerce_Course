#!/usr/bin/env python3
"""Offline secret/state/marker/suppression scan for reference 59 certification lab.

Scans the certification lab plus the preserved HashiCorp Terraform integration
modules and reference 58 isolated lab root. Never calls Docker, Packer, Vault,
Consul, Boundary, Nomad, AWS or any cloud API.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = LAB_ROOT.parents[3]
TF_ROOT = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform"
DEFAULT_ROOTS = [
    LAB_ROOT,
    TF_ROOT / "modules" / "consul",
    TF_ROOT / "modules" / "hashicorp-packer",
    TF_ROOT / "modules" / "boundary",
    TF_ROOT / "modules" / "nomad-lab",
    TF_ROOT / "labs" / "58-hashicorp-ecosystem",
]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".yml", ".yaml", ".txt", ".toml", ".cfg", ".ini",
    ".tf", ".tftpl", ".hcl", ".pkr", ".gitignore", "",
}
FORBIDDEN_NAMES = {
    "backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan",
    "packer-manifest.json", "crash.log",
}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo", ".tfstate", ".tfplan", ".log"}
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
        re.compile(r"(?i)\b(password|passwd|secret|client_secret|stringData)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
    ("literal Vault/ACL token assignment", re.compile(r"(?i)\btoken\s*=\s*['\"](?!env://)[^'\"\s]{8,}['\"]")),
]


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]] if len(sys.argv) > 1 else [p.resolve() for p in DEFAULT_ROOTS]
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    paths: list[Path] = []
    for root in roots:
        if (root / ".terraform").exists():
            paths.append(root / ".terraform")
        paths.extend(sorted(path for path in root.rglob("*") if path.is_file()))
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    for path in sorted(set(paths)):
        if path.name == ".terraform" and path.is_dir():
            findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: terraform cache residue")
            continue
        relative_parts = path.relative_to(WORKSPACE_ROOT).parts
        if any(part in SKIP_DIRS for part in relative_parts):
            continue
        if path.resolve() == self_path:
            continue
        if path.name in FORBIDDEN_NAMES or any(path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
            findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: forbidden state/secret/plan/cache file")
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
        print(f"HASHICORP CERTIFICATION LAB SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"HASHICORP CERTIFICATION LAB SCAN PASSED: scanned {scanned} text files; no secrets, state/plan/tfvars/cache files, "
        "task markers, suppressions or literal secret assignments found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
