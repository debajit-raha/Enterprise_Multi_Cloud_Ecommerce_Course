#!/usr/bin/env python3
"""Offline local validation for reference 44 AWS account bundle and markdown guide.
Does not call AWS or require credentials."""
from pathlib import Path
import json
import re
import subprocess
import sys

APP_ROOT = Path(__file__).resolve().parents[2]
BUNDLE = Path(__file__).resolve().parent
DOC = APP_ROOT / "docs" / "44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md"


def main():
    assert DOC.is_file(), f"missing doc: {DOC}"
    doc = DOC.read_text()
    mermaid = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    assert len(mermaid) >= 5, f"expected at least 5 mermaid diagrams, found {len(mermaid)}"
    for idx, block in enumerate(mermaid, 1):
        stripped = block.strip()
        non_comment = [line.strip() for line in stripped.splitlines() if line.strip() and not line.strip().startswith("%%")]
        assert non_comment and non_comment[0].startswith(("flowchart", "sequenceDiagram", "graph", "stateDiagram")), f"mermaid block {idx} invalid start"
        assert "```" not in stripped, f"mermaid block {idx} has nested fence"
    required = [
        "root MFA", "Organizations", "OU", "IAM Identity Center", "Permission set",
        "AWS CLI v2", "aws sts get-caller-identity", "aws organizations",
        "CloudTrail", "CloudWatch", "Budgets", "Cost Anomaly Detection", "Cost Explorer",
        "tag policy", "SCP", "teardown", "approval", "NOT EXECUTED",
    ]
    missing = [item for item in required if item.lower() not in doc.lower()]
    assert not missing, f"doc missing required topics: {missing}"

    tag = json.loads((BUNDLE / "tag-policy.json").read_text())
    assert "tags" in tag and {"env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"}.issubset(tag["tags"])
    scp = json.loads((BUNDLE / "scp-guardrails.template.json").read_text())
    assert scp["Version"] == "2012-10-17" and len(scp["Statement"]) >= 5
    assert any(s.get("Sid") == "DenyLeaveAndCloseAccount" for s in scp["Statement"])
    profiles = (BUNDLE / "cli-profiles.example").read_text()
    for required_profile in ["[profile course-dev]", "[sso-session ecom-course]", "sso_start_url", "sso_role_name"]:
        assert required_profile in profiles
    checklist = (BUNDLE / "approval-checklist.md").read_text()
    assert "PENDING" in checklist and "No Terraform or AWS resource creation" in checklist
    script = BUNDLE / "verify-aws-account-setup.sh"
    subprocess.run(["bash", "-n", str(script)], check=True)
    script_text = script.read_text()
    assert "--include-cost-explorer" in script_text
    assert "aws --profile \"$PROFILE\" --region \"$REGION\"" in script_text
    # Ensure the preflight script contains no mutating AWS CLI operations.
    mutating = re.findall(r"\baws\b[^\n]*(create-|delete-|put-|update-|terminate-|start-|stop-|run-|modify-|attach-|detach-)", script_text)
    assert not mutating, f"preflight script appears to contain mutating calls: {mutating}"
    print(f"OK: reference 44 local bundle validated: {len(mermaid)} mermaid diagrams, tag/SCP JSON valid, profile template present, read-only script bash -n passed, no mutating AWS calls")


if __name__ == "__main__":
    main()
