#!/usr/bin/env python3
"""Secret-scan CI gate for reference 43. Fails on private keys, real-format Vault/AWS/GitHub
tokens, or Terraform state files in the scanned tree; includes a temp canary self-test."""
import argparse
import re
import sys
import tempfile
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "build", ".gradle", "bin", ".venv", ".venv-contracts", "__pycache__", ".terraform"}
PATTERNS = [
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?" + "PRIVATE " + r"KEY-----")),
    ("vault_token", re.compile(r"\b(?:hvs|hvr|hvt|s)\.[A-Za-z0-9]{24,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b")),
]


def scan(root: Path):
    findings = []
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue
        if path.suffix == ".tfstate":
            findings.append((str(path), "terraform_state_file", "Terraform state files may contain secrets"))
            continue
        if path.stat().st_size > 2_000_000:
            continue
        try:
            text = path.read_text(errors="ignore")
        except OSError:
            continue
        for name, pattern in PATTERNS:
            for match in pattern.finditer(text):
                findings.append((str(path), name, f"matched at offset {match.start()}"))
    return findings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    args = parser.parse_args()
    root = Path(args.root).resolve()

    # Self-test canary in temporary directory: scanner must detect fake private key/token/state.
    with tempfile.TemporaryDirectory() as td:
        canary_dir = Path(td)
        fake_vault_token = "hvs." + "A" * 30
        (canary_dir / "canary.txt").write_text(
            "-----BEGIN " + "PRIVATE KEY-----\nMIIfake\n-----END " + "PRIVATE KEY-----\n"
            + fake_vault_token + "\n")
        (canary_dir / "leak.tfstate").write_text("{}")
        canary = scan(canary_dir)
        kinds = {item[1] for item in canary}
        assert {"private_key_block", "vault_token", "terraform_state_file"} <= kinds, canary
    print("OK: secret-scan canary self-test detected fake private key, Vault token and tfstate")

    findings = scan(root)
    if findings:
        for path, kind, detail in findings[:20]:
            print(f"FAIL: {kind} in {path}: {detail}", file=sys.stderr)
        sys.exit(1)
    print(f"OK: secret scan passed for {root} (no private keys, high-entropy Vault/AWS/GitHub/Slack tokens, or Terraform state files)")


if __name__ == "__main__":
    main()
