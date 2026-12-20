"""Deterministic approval gate for any Confluent Cloud action.

A complete record only means the offline gate would allow a separately approved
run to start; this module never executes a cloud command and always reports
executed=False and cloudActions=NOT EXECUTED.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from typing import Any

REQUIRED_FIELDS = [
    "approvalReference",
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
    "officialDocsVerifiedOn",
    "privateNetworkDecision",
    "operatorReplayDecision",
]
ALLOWED_CLOUDS = {"AWS", "AZURE", "GCP"}
ALLOWED_TIERS = {"basic", "standard", "dedicated", "enterprise"}
ALLOWED_NETWORK_DECISIONS = {"disabled", "privatelink", "peering"}


@dataclass(frozen=True)
class ApprovalDecision:
    allowed: bool
    missing: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()
    executed: bool = False
    cloud_actions: str = "NOT EXECUTED"
    reasons: tuple[str, ...] = field(default_factory=tuple)

    def as_dict(self) -> dict[str, Any]:
        return {
            "gateVersion": 1,
            "allowedToBeginApprovedRun": self.allowed,
            "executed": False,
            "cloudActions": "NOT EXECUTED",
            "missingFields": list(self.missing),
            "errors": list(self.errors),
            "reasons": list(self.reasons),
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


def evaluate_approval(record: dict[str, Any] | None) -> ApprovalDecision:
    """Validate an approval record without performing any cloud action."""

    if not isinstance(record, dict):
        return ApprovalDecision(
            allowed=False,
            missing=tuple(REQUIRED_FIELDS),
            errors=("approval record must be a mapping",),
        )
    missing = tuple(name for name in REQUIRED_FIELDS if _empty(record.get(name)))
    errors: list[str] = []
    reasons: list[str] = []
    if missing:
        errors.append(f"missing required approval fields: {', '.join(missing)}")

    cloud = str(record.get("cloudProvider", "")).upper()
    if cloud and cloud not in ALLOWED_CLOUDS:
        errors.append("cloudProvider must be AWS, AZURE or GCP")
    tier = str(record.get("clusterTier", "")).lower()
    if tier and tier not in ALLOWED_TIERS:
        errors.append("clusterTier must be basic, standard, dedicated or enterprise")

    budget = record.get("budgetCap")
    if not _empty(budget) and not _positive_number(budget):
        errors.append("budgetCap must be a positive number")
    hours = record.get("timeBoxHours")
    if not _empty(hours) and not _positive_number(hours):
        errors.append("timeBoxHours must be a positive number")

    if record.get("billingLagAcknowledged") is not True and not _empty(
        record.get("billingLagAcknowledged")
    ):
        errors.append("billingLagAcknowledged must be the boolean true")

    verified_on = record.get("officialDocsVerifiedOn")
    if not _empty(verified_on):
        if not isinstance(verified_on, str):
            errors.append("officialDocsVerifiedOn must be an ISO date string")
        else:
            try:
                verified_date = dt.date.fromisoformat(verified_on)
            except ValueError:
                errors.append("officialDocsVerifiedOn must be YYYY-MM-DD")
            else:
                if verified_date > dt.date.today():
                    errors.append("officialDocsVerifiedOn cannot be in the future")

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
            "offline approval gate satisfied; a human may start only the separately approved run with injected credentials"
        )
    reasons.append("no cloud command was executed by this gate")
    return ApprovalDecision(
        allowed=allowed,
        missing=missing,
        errors=tuple(errors),
        reasons=tuple(reasons),
    )


def sample_complete_approval() -> dict[str, Any]:
    """Clearly fake local test record; never a real cloud approval."""

    return {
        "approvalReference": "APPROVAL-REFERENCE-62-LOCAL-SAMPLE-ONLY",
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
            "teardown when lab evidence is captured",
        ],
        "teardownOwner": "sample-teardown-owner",
        "billingLagAcknowledged": True,
        "officialDocsVerifiedOn": "2026-12-20",
        "privateNetworkDecision": "disabled",
        "operatorReplayDecision": "no standing replay; separate written operator approval required",
    }
