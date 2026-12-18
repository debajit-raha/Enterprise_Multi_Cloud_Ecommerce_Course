#!/usr/bin/env python3
"""Offline secret/marker/suppression/Secret-manifest scan for reference 57.

Scans the OpenShift lab directory and ADR-0022 by default. Never contacts a
cluster, runs oc/kubectl apply, or calls a cloud API.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = LAB_ROOT.parents[1]
ADR_PATH = WORKSPACE_ROOT / "02_ARCHITECTURE" / "adr" / "ADR-0022-openshift-optional-runtime-decision.md"
DEFAULT_ROOTS = [LAB_ROOT]
EXTRA_FILES = [ADR_PATH]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".yml", ".yaml", ".txt", ".toml", ".cfg", ".ini", ".gitignore", "",
}
FORBIDDEN_NAMES = {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan", "kubeconfig", "config"}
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
        re.compile(r"(?i)\b(password|passwd|secret|client_secret|stringData)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
    ("committed Kubernetes Secret manifest", re.compile(r"^\s*kind:\s*Secret\s*$")),
    ("wildcard RBAC verb list", re.compile(r"\bverbs:\s*\[\s*['\"]?\*\s*['\"]?\s*\]")),
]
MANIFEST_ONLY_PATTERNS = [
    ("cluster-admin binding reference", re.compile("cluster-" + "admin")),
]


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]] if len(sys.argv) > 1 else [p.resolve() for p in DEFAULT_ROOTS]
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    paths: list[Path] = []
    for root in roots:
        paths.extend(sorted(path for path in root.rglob("*") if path.is_file()))
    paths.extend(path for path in EXTRA_FILES if path.is_file())
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    for path in sorted(set(paths)):
        relative_parts = path.relative_to(LAB_ROOT).parts if LAB_ROOT in path.parents else path.parts
        if any(part in SKIP_DIRS for part in relative_parts):
            continue
        if path.resolve() == self_path:
            continue
        if path.name in FORBIDDEN_NAMES or any(path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
            findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: forbidden state/secret/plan file")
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
            if path.suffix in {".yaml", ".yml"}:
                for label, pattern in MANIFEST_ONLY_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"OPENSHIFT LAB SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"OPENSHIFT LAB SCAN PASSED: scanned {scanned} text files; no secrets, committed Secret manifests, "
        "state/kubeconfig files, task markers, suppressions or wildcard RBAC found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
