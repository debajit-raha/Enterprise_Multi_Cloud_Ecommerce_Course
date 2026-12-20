"""Load and statically validate reference 63 JSON contracts.

The contracts are local study definitions. Validation compares them with the
read-only reference 61 topic catalog, reference 62 identity plan and repository
subject contracts; it never calls a cloud or broker API.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .paths import CLOUD_LAB_ROOT, CONTRACTS_ROOT, PACKAGE_ROOT, STREAMING_LAB_ROOT

EXPECTED_DRILL_IDS = [f"DRILL-{number:02d}" for number in range(1, 15)]
EXPECTED_DRILL_CHECKS = 8
EXPECTED_TOTAL_DRILL_CHECKS = len(EXPECTED_DRILL_IDS) * EXPECTED_DRILL_CHECKS
EXPECTED_TROUBLESHOOTING_CASES = 12
EXPECTED_CHECKLIST_ITEMS = 20
EXPECTED_CHECKLIST_AREAS = 12
EXPECTED_BOUNDARIES = 8
EXPECTED_EVIDENCE_ENTRIES = 14
EXPECTED_TEARDOWN_STEPS = 11
EXPECTED_TEARDOWN_ORDER = [
    "local-temp-evidence",
    "connectors-optional",
    "drill-consumer-groups",
    "kafka-topics",
    "schema-subjects",
    "kafka-acls",
    "service-accounts",
    "network-dns-attachments",
    "kafka-cluster",
    "environment",
    "residual-check",
]
EXPECTED_REF62_SEQUENCE = [
    "connectors-optional",
    "kafka-topics",
    "schema-subjects",
    "kafka-acls",
    "service-accounts",
    "network-dns-attachments",
    "kafka-cluster",
    "environment",
    "residual-check",
]
EXPECTED_GAP_IDS = {
    "GAP-OFFICIAL-GUIDE-VERIFY",
    "GAP-EXAM-VERSION-BLUEPRINT",
    "GAP-REF62-CLOUD-EXECUTION",
    "GAP-REAL-BROKER-DRILLS",
    "GAP-SCHEMA-SUBSET-SIMULATION",
    "GAP-SCHEMA-RBAC-ACL",
    "GAP-CONNECT-KSQLDB-FLINK",
    "GAP-PRIVATENET-DNS",
    "GAP-TRANSACTION-EDGE-CASES",
    "GAP-CAPACITY-COST-METRICS",
    "GAP-CONSOLE-UI-LABELS",
    "GAP-OPERATOR-REPLAY-APPROVAL",
    "GAP-BILLING-LAG",
}
EXPECTED_BOUNDARY_IDS = {
    "apache-kafka-core",
    "confluent-cloud",
    "schema-registry",
    "kafka-connect",
    "ksqldb",
    "apache-flink",
    "acl-sasl-tls-security",
    "certification-governance",
}
HONEST_GAP_MARKERS = {"NOT EXECUTED", "RECORDED - NOT FIXED"}


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


@dataclass(frozen=True)
class CertConfig:
    catalog: dict[str, Any]
    troubleshooting: dict[str, Any]
    evidence: dict[str, Any]
    teardown: dict[str, Any]
    checklist: dict[str, Any]
    boundaries: dict[str, Any]
    reference_catalog: dict[str, Any]
    reference_identity: dict[str, Any]
    subjects_contract: dict[str, Any]


def load_config() -> CertConfig:
    config_dir = PACKAGE_ROOT / "config"
    return CertConfig(
        catalog=load_json(config_dir / "certification-drill-catalog.json"),
        troubleshooting=load_json(config_dir / "troubleshooting-cases.json"),
        evidence=load_json(config_dir / "evidence-template.json"),
        teardown=load_json(config_dir / "teardown-residual-plan.json"),
        checklist=load_json(config_dir / "checklist.json"),
        boundaries=load_json(config_dir / "ecosystem-boundaries.json"),
        reference_catalog=load_json(STREAMING_LAB_ROOT / "config" / "topic-catalog.json"),
        reference_identity=load_json(CLOUD_LAB_ROOT / "config" / "identity-acl-plan.json"),
        subjects_contract=load_json(CONTRACTS_ROOT / "subjects.json"),
    )


def _empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple, dict, set)):
        return len(value) == 0
    return False


def validate_catalog(config: CertConfig) -> list[str]:
    errors: list[str] = []
    catalog = config.catalog
    if catalog.get("reference") != "63":
        errors.append("catalog reference must be 63")
    if catalog.get("studyDate") != "2026-12-21":
        errors.append("catalog studyDate must be 2026-12-21")
    if catalog.get("cloudActions") != "NOT EXECUTED":
        errors.append("catalog cloudActions must be NOT EXECUTED")
    if catalog.get("localSimulatorOnly") is not True:
        errors.append("catalog localSimulatorOnly must be true")
    if "CLOUD_NOT_EXECUTED" not in str(catalog.get("status", "")):
        errors.append("catalog status must disclose CLOUD_NOT_EXECUTED")

    honesty = catalog.get("honesty", {})
    if honesty.get("officialGuideVerification") != "NOT EXECUTED":
        errors.append("official guide verification must be NOT EXECUTED")
    for field in ("officialGuideVerifiedOn", "officialGuideVerifiedBy"):
        if honesty.get(field) is not None:
            errors.append(f"honesty {field} must be null until verified")
    if honesty.get("examVersionsClaimed") != []:
        errors.append("no exam versions may be claimed")
    for field in (
        "questionBankIncluded", "blueprintWeightsClaimed", "passGuarantee",
        "priceQuotesStored", "slaClaimed", "vendorBenchmarksClaimed",
        "featureParityClaimed", "zeroCostClaimed",
    ):
        if honesty.get(field) is not False:
            errors.append(f"honesty flag {field} must be false")

    tracks = catalog.get("tracksToVerify", [])
    if len(tracks) != 2:
        errors.append("catalog must list exactly two certification tracks to verify")
    for track in tracks:
        if track.get("verified") is not False:
            errors.append(f"track {track.get('id')} must not be marked verified")
        if track.get("examVersionClaimed") is not None:
            errors.append(f"track {track.get('id')} must not claim an exam version")
        if track.get("passingScoreClaimed") is not None or track.get("priceClaimed") is not None:
            errors.append(f"track {track.get('id')} must not claim passing score or price")
        for field in ("blueprintWeightsClaimed", "questionBankIncluded", "passGuarantee", "slaClaimed"):
            if track.get(field) is not False:
                errors.append(f"track {track.get('id')} flag {field} must be false")

    drills = catalog.get("drills", [])
    ids = [drill.get("id") for drill in drills]
    if ids != EXPECTED_DRILL_IDS:
        errors.append(f"drill ids/order mismatch: {ids}")
    titles = [drill.get("title") for drill in drills]
    if len(set(titles)) != len(titles):
        errors.append("drill titles must be unique")
    percent_total = 0
    for drill in drills:
        drill_id = drill.get("id")
        if drill.get("mode") != "LOCAL_SIMULATOR":
            errors.append(f"{drill_id} mode must be LOCAL_SIMULATOR")
        if drill.get("expectedChecks") != EXPECTED_DRILL_CHECKS:
            errors.append(f"{drill_id} expectedChecks must be {EXPECTED_DRILL_CHECKS}")
        if drill.get("status") != "RUNS_LOCALLY_OFFLINE":
            errors.append(f"{drill_id} status must be RUNS_LOCALLY_OFFLINE")
        if drill.get("cloudStatus") != "NOT EXECUTED":
            errors.append(f"{drill_id} cloudStatus must be NOT EXECUTED")
        if drill.get("cloudLabRequiresReference62Approval") is not True:
            errors.append(f"{drill_id} must require reference 62 approval for cloud drills")
        if len(drill.get("handsOnSteps", [])) < 3:
            errors.append(f"{drill_id} needs at least three hands-on steps")
        if len(drill.get("evidenceFields", [])) < 2:
            errors.append(f"{drill_id} needs at least two evidence fields")
        if drill_id not in str(drill.get("localCommand", "")):
            errors.append(f"{drill_id} localCommand must name the drill")
        percent = drill.get("localStudyPercent")
        if not isinstance(percent, int) or isinstance(percent, bool) or percent <= 0:
            errors.append(f"{drill_id} localStudyPercent must be a positive integer")
        else:
            percent_total += percent
    if percent_total != 100:
        errors.append(f"local study allocation must sum to 100, got {percent_total}")
    if percent_total == 100 and sum(1 for _ in drills) != EXPECTED_EVIDENCE_ENTRIES:
        errors.append("drill count must match evidence entries")

    gaps = catalog.get("recordedGaps", [])
    gap_ids = [gap.get("id") for gap in gaps]
    if set(gap_ids) != EXPECTED_GAP_IDS or len(gap_ids) != len(EXPECTED_GAP_IDS):
        errors.append(f"recorded gap ids mismatch: {sorted(str(item) for item in gap_ids)}")
    for gap in gaps:
        if not str(gap.get("id", "")).startswith("GAP-"):
            errors.append(f"gap id must start with GAP-: {gap.get('id')}")
        if gap.get("status") not in HONEST_GAP_MARKERS:
            errors.append(f"gap {gap.get('id')} status must be honest")
        if _empty(gap.get("finding")) or _empty(gap.get("impact")):
            errors.append(f"gap {gap.get('id')} needs finding and impact")
    return errors


def validate_troubleshooting(config: CertConfig) -> list[str]:
    errors: list[str] = []
    plan = config.troubleshooting
    if plan.get("cloudActions") != "NOT EXECUTED":
        errors.append("troubleshooting cloudActions must be NOT EXECUTED")
    cases = plan.get("cases", [])
    expected_case_ids = [f"CASE-{number:02d}" for number in range(1, 13)]
    if [case.get("id") for case in cases] != expected_case_ids:
        errors.append("troubleshooting case ids/order mismatch")
    if len({case.get("symptomCode") for case in cases}) != len(cases):
        errors.append("troubleshooting symptom codes must be unique")
    for case in cases:
        if case.get("linkedDrillId") not in EXPECTED_DRILL_IDS:
            errors.append(f"case {case.get('id')} linked drill unknown")
        if len(case.get("likelyCauses", [])) < 3:
            errors.append(f"case {case.get('id')} needs at least three likely causes")
        if len(case.get("firstChecks", [])) < 3:
            errors.append(f"case {case.get('id')} needs at least three first checks")
        if len(case.get("safeRemediation", [])) < 2:
            errors.append(f"case {case.get('id')} needs at least two safe remediations")
        if len(case.get("doNotDo", [])) < 1 or len(case.get("escalateWhen", [])) < 1:
            errors.append(f"case {case.get('id')} needs do-not-do and escalation rules")
        if len(case.get("evidenceToCapture", [])) < 2:
            errors.append(f"case {case.get('id')} needs at least two evidence items")
        if case.get("destructiveActionDefault") is not False:
            errors.append(f"case {case.get('id')} must not default to destructive action")
        if case.get("cloudActions") != "NOT EXECUTED":
            errors.append(f"case {case.get('id')} cloudActions must be NOT EXECUTED")
        if case.get("status") != "LOCAL_TRIAGE_READY_CLOUD_NOT_EXECUTED":
            errors.append(f"case {case.get('id')} status mismatch")
    return errors


def _forbidden_keys_in(value: Any, forbidden: set[str], path: str = "entry") -> list[str]:
    hits: list[str] = []
    if isinstance(value, dict):
        for key, item in value.items():
            if str(key) in forbidden:
                hits.append(f"{path}.{key}")
            hits.extend(_forbidden_keys_in(item, forbidden, f"{path}.{key}"))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            hits.extend(_forbidden_keys_in(item, forbidden, f"{path}[{index}]"))
    return hits


def validate_evidence(config: CertConfig) -> list[str]:
    errors: list[str] = []
    template = config.evidence
    if template.get("cloudActions") != "NOT EXECUTED":
        errors.append("evidence template cloudActions must be NOT EXECUTED")
    required = template.get("requiredFields", [])
    forbidden = set(template.get("forbiddenFields", []))
    if len(required) < 12:
        errors.append("evidence template needs complete required fields")
    if len(forbidden) < 10:
        errors.append("evidence template needs forbidden field list")
    if len(template.get("redactionRules", [])) < 4:
        errors.append("evidence template needs redaction rules")
    entries = template.get("entries", [])
    expected_entry_ids = [f"E63-D{number:02d}" for number in range(1, 15)]
    if [entry.get("evidenceId") for entry in entries] != expected_entry_ids:
        errors.append("evidence entry ids/order mismatch")
    if [entry.get("drillId") for entry in entries] != EXPECTED_DRILL_IDS:
        errors.append("evidence entries must cover all 14 drills in order")
    for entry in entries:
        entry_id = entry.get("evidenceId")
        for field in required:
            if field not in entry:
                errors.append(f"{entry_id} missing evidence field {field}")
        if entry.get("status") != "NOT EXECUTED":
            errors.append(f"{entry_id} status must be NOT EXECUTED")
        if entry.get("capturedOn") is not None or entry.get("observedRedacted") is not None:
            errors.append(f"{entry_id} must remain unfilled")
        hits = _forbidden_keys_in(entry, forbidden)
        if hits:
            errors.append(f"{entry_id} contains forbidden fields: {hits[:3]}")
    return errors


def _is_subsequence(short: list[str], long: list[str]) -> bool:
    iterator = iter(long)
    return all(item in iterator for item in short)


def validate_teardown(config: CertConfig) -> list[str]:
    errors: list[str] = []
    plan = config.teardown
    if plan.get("cloudActions") != "NOT EXECUTED":
        errors.append("teardown cloudActions must be NOT EXECUTED")
    if plan.get("billingLagPossible") is not True or plan.get("zeroCostClaimed") is not False:
        errors.append("teardown must acknowledge billing lag and not claim zero cost")
    order = [step.get("id") for step in plan.get("order", [])]
    if order != EXPECTED_TEARDOWN_ORDER or len(order) != EXPECTED_TEARDOWN_STEPS:
        errors.append(f"teardown order mismatch: {order}")
    steps = plan.get("order", [])
    if [step.get("step") for step in steps] != list(range(1, len(steps) + 1)):
        errors.append("teardown step numbering must be contiguous from 1")
    for step in steps:
        if step.get("status") != "NOT EXECUTED":
            errors.append(f"teardown step {step.get('id')} status must be NOT EXECUTED")
        for field in ("label", "resource", "teardownAction", "operatorCheck", "scope"):
            if _empty(step.get(field)):
                errors.append(f"teardown step {step.get('id')} missing {field}")
        if step.get("scope") not in {"LOCAL_ONLY", "APPROVED_CLOUD_ONLY", "ALWAYS"}:
            errors.append(f"teardown step {step.get('id')} invalid scope")
    if order and order[-1] != "residual-check":
        errors.append("residual-check must be the last teardown step")
    if order and order[0] != "local-temp-evidence":
        errors.append("local-temp-evidence cleanup must be the first teardown step")
    projected = [step for step in order if step in EXPECTED_REF62_SEQUENCE]
    if projected != EXPECTED_REF62_SEQUENCE:
        errors.append("teardown must preserve the reference 62 sequence as a subsequence")
    if plan.get("reference62Subsequence") != EXPECTED_REF62_SEQUENCE:
        errors.append("reference 62 subsequence record mismatch")
    if len(plan.get("residualChecklist", [])) < 8:
        errors.append("residual checklist too short")
    return errors


def validate_checklist(config: CertConfig) -> list[str]:
    errors: list[str] = []
    checklist = config.checklist
    if checklist.get("cloudActions") != "NOT EXECUTED":
        errors.append("checklist cloudActions must be NOT EXECUTED")
    areas = checklist.get("areas", [])
    items = [item for area in areas for item in area.get("items", [])]
    if len(areas) != EXPECTED_CHECKLIST_AREAS:
        errors.append(f"checklist must have {EXPECTED_CHECKLIST_AREAS} areas")
    if len({area.get("area") for area in areas}) != len(areas):
        errors.append("checklist area names must be unique")
    if len(items) != EXPECTED_CHECKLIST_ITEMS:
        errors.append(f"checklist must have {EXPECTED_CHECKLIST_ITEMS} items")
    ids = [item.get("id") for item in items]
    if len(set(ids)) != len(items):
        errors.append("checklist item ids must be unique")
    for item in items:
        if _empty(item.get("localStatus")) or _empty(item.get("localEvidence")):
            errors.append(f"checklist item {item.get('id')} lacks local evidence")
        if not str(item.get("cloudEvidence", "")).startswith("NOT EXECUTED"):
            errors.append(f"checklist item {item.get('id')} cloud evidence must start with NOT EXECUTED")
    return errors


def validate_boundaries(config: CertConfig) -> list[str]:
    errors: list[str] = []
    boundaries = config.boundaries
    if boundaries.get("cloudActions") != "NOT EXECUTED":
        errors.append("ecosystem boundaries cloudActions must be NOT EXECUTED")
    if boundaries.get("connectorsDefaultEnabled") is not False:
        errors.append("connectors must default to disabled")
    if len(boundaries.get("nonEquivalenceWarnings", [])) < 4:
        errors.append("ecosystem boundaries need non-equivalence warnings")
    for field, value in boundaries.get("noClaims", {}).items():
        if value is not False:
            errors.append(f"ecosystem noClaims flag {field} must be false")
    rows = boundaries.get("boundaries", [])
    if len(rows) != EXPECTED_BOUNDARIES:
        errors.append(f"ecosystem boundaries must have {EXPECTED_BOUNDARIES} rows")
    if {row.get("id") for row in rows} != EXPECTED_BOUNDARY_IDS:
        errors.append("ecosystem boundary ids mismatch")
    for row in rows:
        for field in (
            "component", "whatItIs", "localDrillBoundary", "notExecutedBoundary",
            "examTrap", "nonEquivalenceWarning",
        ):
            if _empty(row.get(field)):
                errors.append(f"boundary {row.get('id')} missing {field}")
        if row.get("parityClaimed") is not False:
            errors.append(f"boundary {row.get('id')} must not claim parity")
        if row.get("cloudStatus") != "NOT EXECUTED":
            errors.append(f"boundary {row.get('id')} cloud status must be NOT EXECUTED")
    return errors


def validate_reference_inputs(config: CertConfig) -> list[str]:
    errors: list[str] = []
    topics = config.reference_catalog.get("topics", [])
    if len(topics) != 11:
        errors.append("reference 61 topic catalog must contain 11 topics")
    if len([topic for topic in topics if topic.get("kind") == "event"]) != 8:
        errors.append("reference 61 topic catalog must contain 8 event topics")
    if len([topic for topic in topics if topic.get("kind") == "dlq"]) != 3:
        errors.append("reference 61 topic catalog must contain 3 DLQ topics")
    identity = config.reference_identity
    if len(identity.get("serviceAccounts", [])) != 9 or len(identity.get("acls", [])) != 63:
        errors.append("reference 62 identity plan must contain 9 accounts and 63 ACL rows")
    subjects = config.subjects_contract.get("subjects", [])
    if len(subjects) != 21:
        errors.append("repository subject contract must contain 21 subjects")
    if any(subject.get("compatibility") != "BACKWARD_TRANSITIVE" for subject in subjects):
        errors.append("all repository subjects must remain BACKWARD_TRANSITIVE")
    return errors


def validate_configs(config: CertConfig | None = None) -> list[str]:
    config = config or load_config()
    errors: list[str] = []
    errors.extend(validate_catalog(config))
    errors.extend(validate_troubleshooting(config))
    errors.extend(validate_evidence(config))
    errors.extend(validate_teardown(config))
    errors.extend(validate_checklist(config))
    errors.extend(validate_boundaries(config))
    errors.extend(validate_reference_inputs(config))
    return errors
