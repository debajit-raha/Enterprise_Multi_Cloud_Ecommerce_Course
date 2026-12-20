"""Deterministic offline scenarios for reference 62.

Every scenario is local/offline, returns honest pass counts, and always reports
cloudActions=NOT EXECUTED and executed=False.
"""

from __future__ import annotations

import copy
import tempfile
from pathlib import Path
from typing import Any

from .approval import evaluate_approval, sample_complete_approval
from .contracts import (
    EXPECTED_ACLS,
    EXPECTED_SERVICE_ACCOUNTS,
    EXPECTED_SUBJECTS,
    EXPECTED_TEARDOWN_ORDER,
    EXPECTED_TOPICS,
    LabConfig,
    load_config,
    validate_configs,
)
from .identity import evaluate_identity
from .network import evaluate_network, network_static_errors
from .paths import PACKAGE_ROOT
from .planner import build_plan, validate_plan
from .schema_gate import evaluate_schema_gate
from .secrets import scan_project
from .terraform_static import static_terraform_errors, teardown_order_errors


def _scenario(name: str, checks: list[tuple[str, bool, str]]) -> dict[str, Any]:
    passed = sum(1 for _, ok, _ in checks if ok)
    failures = [
        {"check": check, "detail": detail}
        for check, ok, detail in checks
        if not ok
    ]
    return {
        "name": name,
        "passed": passed == len(checks),
        "checksPassed": passed,
        "checksTotal": len(checks),
        "failures": failures,
        "cloudActions": "NOT EXECUTED",
        "executed": False,
    }


def scenario_approval_gate(config: LabConfig) -> dict[str, Any]:
    complete = evaluate_approval(sample_complete_approval())
    missing = sample_complete_approval()
    missing.pop("teardownOwner")
    incomplete = evaluate_approval(missing)
    bad_budget = sample_complete_approval()
    bad_budget["budgetCap"] = 0
    bad_budget = evaluate_approval(bad_budget)
    bad_hours = sample_complete_approval()
    bad_hours["timeBoxHours"] = -1
    bad_hours = evaluate_approval(bad_hours)
    no_lag = sample_complete_approval()
    no_lag["billingLagAcknowledged"] = False
    no_lag = evaluate_approval(no_lag)
    bad_date = sample_complete_approval()
    bad_date["officialDocsVerifiedOn"] = "2026-13-99"
    bad_date = evaluate_approval(bad_date)
    return _scenario("approval_gate", [
        ("complete record allowed", complete.allowed, str(complete.as_dict())),
        ("gate never executes", complete.executed is False and complete.cloud_actions == "NOT EXECUTED", "executed=false"),
        ("missing teardownOwner rejected", not incomplete.allowed and "teardownOwner" in incomplete.missing, str(incomplete.missing)),
        ("zero budget rejected", not bad_budget.allowed, str(bad_budget.errors)),
        ("negative time-box rejected", not bad_hours.allowed, str(bad_hours.errors)),
        ("billing lag acknowledgement required", not no_lag.allowed, str(no_lag.errors)),
        ("invalid docs date rejected", not bad_date.allowed, str(bad_date.errors)),
    ])


def scenario_topic_catalog(config: LabConfig) -> dict[str, Any]:
    errors = validate_configs(config)
    topic_errors = [error for error in errors if "topic" in error.lower() or "subject" in error.lower()]
    topics = config.topic_plan.get("topics", [])
    return _scenario("topic_catalog", [
        ("11 topics declared", len(topics) == EXPECTED_TOPICS, str(len(topics))),
        ("all cloud cleanup delete", all(t["cloudConfig"]["cleanup.policy"] == "delete" for t in topics), "delete"),
        ("no compaction config", all("compact" not in str(t["cloudConfig"]).lower() for t in topics), "no compact"),
        ("21 subjects mapped", sum(len(t.get("schemaSubjects", [])) for t in topics) == EXPECTED_SUBJECTS, "21"),
        ("reference 61 catalog parity", not topic_errors, str(topic_errors[:3])),
        ("contract metadata valid", not errors, str(errors[:3])),
    ])


def scenario_schema_gate(config: LabConfig) -> dict[str, Any]:
    result = evaluate_schema_gate(config)
    breaking = [case for case in result["cases"] if case["expected"] == "BREAKING"]
    compatible = [case for case in result["cases"] if case["expected"] == "COMPATIBLE"]
    return _scenario("schema_gate", [
        ("21 subjects registered", result["subjectsRegistered"] == EXPECTED_SUBJECTS, str(result["subjectsRegistered"])),
        ("8 evolution cases evaluated", len(result["cases"]) == 8, str(len(result["cases"]))),
        ("3 compatible accepted", result["compatibleCount"] == 3 and len(compatible) == 3, str(result["compatibleCount"])),
        ("5 breaking rejected", result["breakingCount"] == 5 and len(breaking) == 5, str(result["breakingCount"])),
        ("breaking version unchanged", all(case["rejected"] and case["versionBefore"] == case["versionAfter"] for case in breaking), "unchanged"),
        ("compatible version advanced by one", all(case["versionAfter"] == case["versionBefore"] + 1 for case in compatible), "+1"),
        ("no gate errors", not result["errors"], str(result["errors"][:3])),
        ("gate NOT EXECUTED for cloud", result["cloudActions"] == "NOT EXECUTED", result["cloudActions"]),
    ])


def scenario_identity(config: LabConfig) -> dict[str, Any]:
    result = evaluate_identity(config)
    names = {check["name"] for check in result["checks"]}
    negatives = [check for check in result["checks"] if check["name"].startswith("negative:")]
    return _scenario("identity_acl", [
        ("9 service accounts", result["serviceAccountCount"] == EXPECTED_SERVICE_ACCOUNTS, str(result["serviceAccountCount"])),
        ("63 ACL rows", result["aclRowCount"] == EXPECTED_ACLS, str(result["aclRowCount"])),
        ("all simulation checks passed", result["checksPassed"] == result["checksTotal"], f"{result['checksPassed']}/{result['checksTotal']}"),
        ("cross-service write denied", "negative:catalog-cannot-produce-orders" in names and all(c["passed"] for c in negatives), "denied"),
        ("analytics prefixed group scoped", "negative:analytics-prefix-group-extra-suffix" in names, "scoped"),
        ("no standing replay identity", "negative:operator-replay-not-standing" in names, "time-boxed only"),
        ("no ACL errors", not result["errors"], str(result["errors"][:3])),
        ("identity NOT EXECUTED for cloud", result["cloudActions"] == "NOT EXECUTED", result["cloudActions"]),
    ])


def scenario_network(config: LabConfig) -> dict[str, Any]:
    default = evaluate_network(None, config)
    missing = evaluate_network({"privateNetworkMode": "privatelink", "cloudProvider": "AWS"}, config)
    peering_ok = evaluate_network({
        "privateNetworkMode": "peering",
        "cloudProvider": "AWS",
        "region": "sample-region",
        "tierVerified": True,
        "regionAvailabilityVerified": True,
        "dnsDecision": "private DNS zone delegated to approved resolver",
        "cidrOrCustomerNetworkReference": "10.250.0.0/16",
        "approvedBy": "sample-approver",
        "approvalReference": "sample-approval",
    }, config)
    peering_gcp = evaluate_network({
        "privateNetworkMode": "peering",
        "cloudProvider": "GCP",
        "region": "sample-region",
        "tierVerified": True,
        "regionAvailabilityVerified": True,
        "dnsDecision": "private DNS zone delegated to approved resolver",
        "cidrOrCustomerNetworkReference": "10.250.0.0/16",
        "approvedBy": "sample-approver",
        "approvalReference": "sample-approval",
    }, config)
    return _scenario("private_network", [
        ("default disabled", default.allowed and default.mode == "disabled" and default.resources == (), str(default.as_dict())),
        ("privatelink incomplete rejected", not missing.allowed and bool(missing.missing), str(missing.missing)),
        ("AWS peering complete allowed locally", peering_ok.allowed and not peering_ok.executed, str(peering_ok.errors)),
        ("peering creates conditional resources only", peering_ok.resources == ("confluent_network", "confluent_peering"), str(peering_ok.resources)),
        ("non-AWS peering rejected by template limitation", not peering_gcp.allowed and bool(peering_gcp.errors), str(peering_gcp.errors)),
        ("all network decisions NOT EXECUTED", all(item.cloud_actions == "NOT EXECUTED" for item in (default, missing, peering_ok, peering_gcp)), "NOT EXECUTED"),
        ("network static errors empty", not network_static_errors(config), str(network_static_errors(config)[:2])),
    ])


def scenario_connectors(config: LabConfig) -> dict[str, Any]:
    connectors = config.contract.get("connectors", {})
    plan = config.connector_plan
    return _scenario("connectors_optional", [
        ("contract optional", connectors.get("optional") is True, "optional"),
        ("contract default disabled", connectors.get("enabledByDefault") is False, "disabled"),
        ("connector plan optional disabled", plan.get("optional") is True and plan.get("defaultEnabled") is False, "disabled"),
        ("no connector resources in template", plan.get("terraformResourcesIncluded") == [], "none"),
        ("separate approval required", plan.get("requiresSeparateApproval") is True, "required"),
        ("requirements recorded", len(plan.get("requirementsBeforeAnyConnector", [])) >= 6, str(len(plan.get("requirementsBeforeAnyConnector", [])))),
        ("teardown first step is connectors", EXPECTED_TEARDOWN_ORDER[0] == "connectors-optional", EXPECTED_TEARDOWN_ORDER[0]),
        ("connector status NOT EXECUTED", plan.get("status") == "NOT EXECUTED", str(plan.get("status"))),
    ])


def scenario_terraform_and_teardown(config: LabConfig) -> dict[str, Any]:
    static_errors = static_terraform_errors()
    swapped = list(EXPECTED_TEARDOWN_ORDER)
    swapped[1], swapped[2] = swapped[2], swapped[1]
    swapped_errors = teardown_order_errors(swapped)
    missing_errors = teardown_order_errors(EXPECTED_TEARDOWN_ORDER[:-1])
    plan_errors = validate_plan(config, build_plan(config))
    return _scenario("terraform_static_teardown", [
        ("7 Terraform files static audit clean", not static_errors, str(static_errors[:3])),
        ("provider pinned 2.97.0", 'version = "= 2.97.0"' in (PACKAGE_ROOT / "terraform/bootstrap/versions.tf").read_text(encoding="utf-8"), "2.97.0"),
        ("no connector/api-key resources in templates", "confluent_connector" not in str(static_errors), "none"),
        ("approved teardown order valid", not teardown_order_errors(EXPECTED_TEARDOWN_ORDER), "valid"),
        ("topic/schema inversion rejected", bool(swapped_errors), str(swapped_errors[:2])),
        ("missing residual-check rejected", bool(missing_errors), str(missing_errors[:2])),
        ("plan-only CLI/Console plan valid", not plan_errors, str(plan_errors[:3])),
        ("plan executed=false", build_plan(config).get("executed") is False, "false"),
    ])


def scenario_secret_boundary_and_scan(_config: LabConfig) -> dict[str, Any]:
    findings, scanned = scan_project([PACKAGE_ROOT])
    synthetic_finding = False
    temp_cleaned = False
    with tempfile.TemporaryDirectory(prefix="ref62-scan-") as temp_dir:
        temp_path = Path(temp_dir) / "synthetic.txt"
        fake_aws_key = "AKIA" + "ABCDEFGHIJKLMNOP"
        temp_path.write_text(f"aws_access_key_id = {fake_aws_key}\n", encoding="utf-8")
        temp_findings, _ = scan_project([Path(temp_dir)])
        synthetic_finding = any("AWS access key id" in item for item in temp_findings)
    temp_cleaned = not Path(temp_dir).exists()
    contract = _config.contract
    secret = contract.get("secretBoundary", {})
    return _scenario("secret_boundary", [
        ("package scan clean", not findings and scanned > 10, f"scanned={scanned} findings={findings[:2]}"),
        ("synthetic secret detected by scanner", synthetic_finding, "detected"),
        ("temporary scan file cleaned", temp_cleaned, "cleaned"),
        ("Vault 43 boundary intact", secret.get("vaultReference") == "43", str(secret.get("vaultReference"))),
        ("no secrets in outputs", secret.get("outputsContainSecrets") is False, "false"),
        ("no API key resource in Terraform", "confluent_api_key" not in (PACKAGE_ROOT / "terraform/controlplane/main.tf").read_text(encoding="utf-8"), "none"),
        ("provider credentials env-only comment", "CONFLUENT_CLOUD_API_KEY" in (PACKAGE_ROOT / "terraform/controlplane/versions.tf").read_text(encoding="utf-8"), "documented env"),
        ("forbidden files absent", all(not (PACKAGE_ROOT / name).exists() for name in ("terraform.tfvars", "terraform.tfstate", "terraform.tfplan", "backend.hcl")), "absent"),
    ])


def scenario_cli_console_plan(config: LabConfig) -> dict[str, Any]:
    plan = build_plan(config)
    cli_text = " ".join(item.get("commandTemplate", "") for item in plan.get("confluentCli", []))
    http_text = " ".join(item.get("commandTemplate", "") for item in plan.get("httpSchemaChecks", []))
    return _scenario("cli_console_plan", [
        ("plan mode PLAN_ONLY", plan.get("mode") == "PLAN_ONLY", str(plan.get("mode"))),
        ("plan executed false", plan.get("executed") is False, "false"),
        ("10-stage Console navigation", len(plan.get("consoleNavigationPath", [])) == 10, str(len(plan.get("consoleNavigationPath", [])))),
        ("Console path text includes Networking and Billing", "Networking" in plan.get("consolePathText", "") and "Billing" in plan.get("consolePathText", ""), plan.get("consolePathText", "")),
        ("CLI uses REPLACE_WITH ids", "REPLACE_WITH_APPROVED_ENVIRONMENT_ID" in cli_text and "REPLACE_WITH_APPROVED_CLUSTER_ID" in cli_text, "tokens"),
        ("HTTP checks use env vars only", "$SCHEMA_REGISTRY_API_KEY" in http_text and "$SCHEMA_REGISTRY_API_SECRET" in http_text, "env vars"),
        ("no secret values in plan", "AKIA" not in str(plan) and "-----BEGIN" not in str(plan), "none"),
        ("plan validation clean", not validate_plan(config, plan), "clean"),
    ])


def scenario_checklist_gap_honesty(config: LabConfig) -> dict[str, Any]:
    gaps = config.contract.get("recordedGaps", [])
    items = [item for area in config.checklist.get("areas", []) for item in area.get("items", [])]
    gap_statuses = [str(gap.get("status", "")) for gap in gaps]
    tier_rows = config.contract.get("tierVerification", [])
    return _scenario("honesty_register", [
        ("at least 9 recorded gaps", len(gaps) >= 9, str(len(gaps))),
        ("gap ids unique and prefixed", len({gap["id"] for gap in gaps}) == len(gaps) and all(gap["id"].startswith("GAP-") for gap in gaps), "GAP-*"),
        ("all gap statuses honest", all(("NOT" in status or "RECORDED" in status) for status in gap_statuses), "honest"),
        ("18 checklist items with cloud NOT EXECUTED", len(items) == 18 and all(str(item.get("cloudEvidence", "")).startswith("NOT EXECUTED") for item in items), str(len(items))),
        ("4 tier rows unverified", len(tier_rows) == 4 and all(row.get("status") == "NOT EXECUTED" for row in tier_rows), str(len(tier_rows))),
        ("no tier flags true", all(not row.get(field) for row in tier_rows for field in ("officialDocsVerified", "regionAvailabilityVerified", "pricingVerified")), "all false"),
        ("no price quotes stored", config.contract.get("officialDocsVerification", {}).get("priceQuotesStored") is False, "false"),
        ("no SLA/parity/zone claims", all(config.contract.get("officialDocsVerification", {}).get(claim) is False for claim in ("slaClaimed", "featureParityClaimed", "zoneAvailabilityClaimed")), "false"),
    ])


def scenario_provider_boundary(config: LabConfig) -> dict[str, Any]:
    provider = config.contract.get("provider", {})
    boundaries = config.contract.get("sequencing", {}).get("boundaries", {})
    return _scenario("platform_boundaries", [
        ("provider source pinned", provider.get("source") == "confluentinc/confluent" and provider.get("pinnedVersion") == "2.97.0", str(provider.get("pinnedVersion"))),
        ("init not executed", provider.get("initExecuted") is False, "false"),
        ("validate not executed", provider.get("validateExecuted") is False, "false"),
        ("plan not executed", provider.get("planExecuted") is False, "false"),
        ("apply not executed", provider.get("applyExecuted") is False, "false"),
        ("destroy not executed", provider.get("destroyExecuted") is False, "false"),
        ("ECS Fargate remains primary", boundaries.get("ecsFargatePrimary") is True, "true"),
        ("Vault only secret manager", boundaries.get("vaultRole") == "only secret manager", str(boundaries.get("vaultRole"))),
        ("Consul non-secret only", boundaries.get("consulRole") == "non-secret only", str(boundaries.get("consulRole"))),
        ("Boundary operator access only", boundaries.get("boundaryRole") == "operator access only", str(boundaries.get("boundaryRole"))),
        ("Nomad comparison-only", boundaries.get("nomadRole") == "comparison-only", str(boundaries.get("nomadRole"))),
        ("Packer EC2 AMIs only", boundaries.get("packerRole") == "EC2 AMIs only, never Fargate images", str(boundaries.get("packerRole"))),
    ])


def run_all_scenarios(config: LabConfig | None = None) -> dict[str, Any]:
    config = config or load_config()
    scenarios = [
        scenario_approval_gate(config),
        scenario_topic_catalog(config),
        scenario_schema_gate(config),
        scenario_identity(config),
        scenario_network(config),
        scenario_connectors(config),
        scenario_terraform_and_teardown(config),
        scenario_secret_boundary_and_scan(config),
        scenario_cli_console_plan(config),
        scenario_checklist_gap_honesty(config),
        scenario_provider_boundary(config),
    ]
    checks_total = sum(item["checksTotal"] for item in scenarios)
    checks_passed = sum(item["checksPassed"] for item in scenarios)
    return {
        "status": "PASSED" if all(item["passed"] for item in scenarios) else "FAILED",
        "scenarioCount": len(scenarios),
        "checksPassed": checks_passed,
        "checksTotal": checks_total,
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "localOnly": True,
        "scenarios": scenarios,
    }
