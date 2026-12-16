#!/usr/bin/env python3
"""Offline local validation for reference 47 AWS Console/CLI verification guide and bundle.
Never calls AWS and requires no AWS credentials."""
from pathlib import Path
import re
import subprocess

APP_ROOT = Path(__file__).resolve().parents[2]
BUNDLE = Path(__file__).resolve().parent
WS = APP_ROOT.parents[1]
DOC = APP_ROOT / "docs" / "47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md"


def main() -> None:
    assert DOC.is_file(), f"missing doc: {DOC}"
    doc = DOC.read_text()

    mermaid = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    assert len(mermaid) >= 6, f"expected at least 6 mermaid diagrams, found {len(mermaid)}"
    for idx, block in enumerate(mermaid, 1):
        stripped = block.strip()
        non_comment = [line.strip() for line in stripped.splitlines() if line.strip() and not line.strip().startswith("%%")]
        assert non_comment and non_comment[0].startswith(("flowchart", "sequenceDiagram", "graph", "stateDiagram")), f"mermaid block {idx} invalid start"
        assert "```" not in stripped, f"mermaid block {idx} has nested fence"

    required = [
        "AWS Console", "AWS CLI", "Terraform state", "VPC", "subnets", "route tables", "security groups",
        "NAT gateway", "Elastic IP", "VPC endpoints", "ECR", "ECS", "Fargate", "tasks", "ALB",
        "target groups", "target health", "RDS", "DynamoDB", "GSI", "streams", "S3", "KMS",
        "Secrets Manager", "API Gateway", "CloudFront", "WAF", "Route 53", "ACM", "CloudWatch Logs Insights",
        "metrics", "alarms", "dashboard", "X-Ray", "Budgets", "Cost Explorer", "residual",
        "JWT", "429", "rate_limited", "/health/live", "/health/ready", "normal vs error",
        "NOT EXECUTED", "read-only", "reference 52", "approval", "evidence-template.md",
    ]
    missing = [item for item in required if item.lower() not in doc.lower()]
    assert not missing, f"doc missing required topics: {missing}"

    # Read-only script syntax and static no-mutation guard.
    script = BUNDLE / "readonly-stack-checks.sh"
    subprocess.run(["bash", "-n", str(script)], check=True)
    script_text = script.read_text()
    assert "sts get-caller-identity" in script_text
    assert 'ACTUAL_ACCOUNT_ID" != "$EXPECTED_ACCOUNT_ID' in script_text
    assert "get-secret-value" not in script_text, "read-only script must never print secret values"
    mutating_patterns = [
        r"\baws(?:_ro)?\b[^\n]*(?:create-|delete-|put-|update-|terminate-|start-|stop-|run-|modify-|attach-|detach-|execute-command|destroy)",
        r"\b(?:put-secret-value|delete-secret|create-secret)\b",
    ]
    for pattern in mutating_patterns:
        found = re.findall(pattern, script_text)
        assert not found, f"read-only script appears to contain mutating calls: {found}"

    # Every '### File N: `path`' full section in doc 47 must match the current workspace file exactly.
    sections = list(re.finditer(
        r"^### File \d+: `([^`]+)`\n\nFull workspace-relative path: `([^`]+)`\n\nStatus: `([^`]*)`.*?\n\n````[a-z]*\n(.*?)\n````\n",
        doc, re.S | re.M))
    assert len(sections) >= 4, f"expected at least 4 full-file sections in doc 47, found {len(sections)}"
    bad = []
    for match in sections:
        path = WS / match.group(2)
        if not path.is_file() or path.read_text().rstrip() != match.group(4):
            bad.append(match.group(2))
    assert not bad, f"doc full-file sections do not match workspace: {bad}"

    # Routing/path and smoke-command accuracy checks after reference-46 audit fix.
    for required_literal in [
        "/v1/products?limit=1",
        "ANY /v1/{proxy+}",
        "/v1/payments",
        'EDGE_URL="${EDGE_URL%/}"',
        "CloudFormation",
        "describe-load-balancers --names tf-aws-dev-public",
        "APPROVED_BURST",
        "grant_type=client_credentials",
    ]:
        assert required_literal in doc, f"doc missing corrected literal: {required_literal}"
    assert "STATE_BUCKET" in script_text and "KMS_KEY_ID" in script_text, "script must include state bucket and KMS rotation checks"
    assert "max_by(imageDetails" in script_text, "script must use max_by for latest ECR image"

    evidence = BUNDLE / "evidence-template.md"
    evidence_text = evidence.read_text()
    for token in ["PENDING", "Sign-off", "429", "JWT", "teardown"]:
        assert token.lower() in evidence_text.lower(), f"evidence template missing {token}"

    print(
        "OK: reference 47 local bundle validated: "
        f"{len(mermaid)} mermaid diagrams, {len(sections)} exact full-file sections, "
        "read-only script bash -n and no-mutation guard passed, evidence template present, no AWS calls"
    )


if __name__ == "__main__":
    main()
