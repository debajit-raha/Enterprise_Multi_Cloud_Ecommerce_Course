"""Deterministic approval gate for any approved-cloud certification drill.

Approved cloud drills require both a written reference 62 approval and real
reference 62 cloud evidence. A complete record only means the offline gate
would allow a human to begin a separately approved run; this module never
executes a cloud command and always reports executed=False and
cloudActions=NOT EXECUTED.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass
from typing import Any

REQUIRED_FIELDS = [
    "drillApprovalReference",
    "reference62ApprovalReference",
    "reference62WrittenApproval",
    "reference62AppliedAndVerified",
    "reference62CloudEvidenceReference",
    "approvedBy",
    "accountOrOrganization",
    "cloudProvider",
    "region",
    "clusterTier",
    "budgetCap",
    "budgetCurrency",
    "budgetOwner",
    "timeBoxHours",
    "stopConditions",
    "teardownOwner",
    "billingLagAcknowledged",
    "officialGuideReference",
    "officialGuideVerifiedOn",
    "privateNetworkDecision",
    "operatorReplayDecision",
]
ALLOWED_CLOUDS = {"AWS", "AZURE", "GCP"}
ALLOWED_TIERS = {"basic", "standard", "dedicated", "enterprise"}
ALLOWED_NETWORK_DECISIONS = {"disabled", "privatelink", "peering"}


@dataclass(frozen=True)
class DrillApprovalDecision:
    allowed: bool
    missing: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()
    executed: bool = False
    cloud_actions: str = "NOT EXECUTED"
    reasons: tuple[str, ...] = ()

    def as_dict(self) -> dict[str, Any]:
        return {
            "gateVersion": 1,
            "allowedToBeginApprovedRun": self.allowed,
            "executed": False,
            "cloudActions": "NOT EXECUTED",
            "missingFields": list(self.missing),
            "errors": list(self.errors),
            "reasons": list(self.reasons),
            "requiredFields": list(REQUIRED_FIELDS),
        }


def _empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple, dict, set)):
        return len(value) == 0
    return False


def _positive_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0


def evaluate_drill_approval(
    record: dict[str, Any] | None,
    today: dt.date | None = None,
) -> DrillApprovalDecision:
    """Validate an approval record locally without performing cloud actions."""

    if not isinstance(record, dict):
        return DrillApprovalDecision(
            allowed=False,
            missing=tuple(REQUIRED_FIELDS),
            errors=("approval record must be a mapping",),
        )
    current_date = today or dt.date.today()
    missing = tuple(name for name in REQUIRED_FIELDS if _empty(record.get(name)))
    errors: list[str] = []
    reasons: list[str] = []
    if missing:
        errors.append(f"missing required approval fields: {', '.join(missing)}")

    if record.get("reference62WrittenApproval") is not True:
        errors.append("reference 62 written approval must be the boolean true")
    if record.get("reference62AppliedAndVerified") is not True:
        errors.append("reference 62 applied/verified status must be the boolean true")
    if not str(record.get("reference62CloudEvidenceReference", "")).strip():
        errors.append("a real reference 62 cloud evidence record reference is required")
    if "sample" in str(record.get("reference62CloudEvidenceReference", "")).lower():
        errors.append("reference 62 cloud evidence reference must not be a sample marker")

    cloud = str(record.get("cloudProvider", "")).upper()
    if cloud and cloud not in ALLOWED_CLOUDS:
        errors.append("cloudProvider must be AWS, AZURE or GCP")
    tier = str(record.get("clusterTier", "")).lower()
    if tier and tier not in ALLOWED_TIERS:
        errors.append("clusterTier must be basic, standard, dedicated or enterprise")
    if not _empty(record.get("budgetCap")) and not _positive_number(record.get("budgetCap")):
        errors.append("budgetCap must be a positive number")
    if not _empty(record.get("timeBoxHours")) and not _positive_number(record.get("timeBoxHours")):
        errors.append("timeBoxHours must be a positive number")
    if record.get("billingLagAcknowledged") is not True and not _empty(
        record.get("billingLagAcknowledged")
    ):
        errors.append("billingLagAcknowledged must be the boolean true")

    verified_on = record.get("officialGuideVerifiedOn")
    if not _empty(verified_on):
        if not isinstance(verified_on, str):
            errors.append("officialGuideVerifiedOn must be an ISO date string")
        else:
            try:
                verified_date = dt.date.fromisoformat(verified_on)
            except ValueError:
                errors.append("officialGuideVerifiedOn must be YYYY-MM-DD")
            else:
                if verified_date > current_date:
                    errors.append("officialGuideVerifiedOn cannot be in the future")
    network_decision = record.get("privateNetworkDecision")
    if not isinstance(network_decision, str):
        if not _empty(network_decision):
            errors.append("privateNetworkDecision must be a string mode")
    elif network_decision not in ALLOWED_NETWORK_DECISIONS:
        errors.append("privateNetworkDecision must be disabled, privatelink or peering")
    replay = record.get("operatorReplayDecision")
    if isinstance(replay, str) and "*" in replay:
        errors.append("operatorReplayDecision must not grant wildcard permissions")
    stop_conditions = record.get("stopConditions")
    if not _empty(stop_conditions) and not isinstance(stop_conditions, (list, tuple)):
        errors.append("stopConditions must be a non-empty list")

    allowed = not missing and not errors
    if allowed:
        reasons.append(
            "offline gate satisfied; a human may start only the separately approved drill run with injected credentials"
        )
    reasons.append("no cloud command was executed by this gate")
    return DrillApprovalDecision(
        allowed=allowed,
        missing=missing,
        errors=tuple(errors),
        reasons=tuple(reasons),
    )


def sample_local_approval() -> dict[str, Any]:
    """Clearly fake local test record; never a real cloud approval or evidence."""

    return {
        "drillApprovalReference": "LOCAL-TEST-APPROVAL-63-ONLY-NOT-A-CLOUD-RECORD",
        "reference62ApprovalReference": "LOCAL-TEST-APPROVAL-62-ONLY-NOT-A-CLOUD-RECORD",
        "reference62WrittenApproval": True,
        "reference62AppliedAndVerified": True,
        "reference62CloudEvidenceReference": "LOCAL-TEST-EVIDENCE-REFERENCE-62-ONLY-NOT-REAL-CLOUD-EVIDENCE",
        "approvedBy": "sample-operator-initials",
        "accountOrOrganization": "sample-approved-org",
        "cloudProvider": "AWS",
        "region": "sample-approved-region",
        "clusterTier": "dedicated",
        "budgetCap": 100,
        "budgetCurrency": "USD",
        "budgetOwner": "sample-budget-owner",
        "timeBoxHours": 4,
        "stopConditions": [
            "stop when time-box expires",
            "stop on unexpected billing or quota warning",
            "teardown when drill evidence is captured",
        ],
        "teardownOwner": "sample-teardown-owner",
        "billingLagAcknowledged": True,
        "officialGuideReference": "SAMPLE-OFFICIAL-GUIDE-VERIFIED-LOCAL-ONLY",
        "officialGuideVerifiedOn": "2026-12-21",
        "privateNetworkDecision": "disabled",
        "operatorReplayDecision": "no standing replay; separate written time-boxed approval required",
    }
