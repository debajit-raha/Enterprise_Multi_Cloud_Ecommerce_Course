"""Offline private networking and DNS approval gate."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .contracts import LabConfig
from .paths import PACKAGE_ROOT


@dataclass(frozen=True)
class NetworkDecision:
    mode: str
    allowed: bool
    missing: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()
    resources: tuple[str, ...] = ()
    executed: bool = False
    cloud_actions: str = "NOT EXECUTED"
    notes: tuple[str, ...] = field(default_factory=tuple)

    def as_dict(self) -> dict[str, Any]:
        return {
            "mode": self.mode,
            "allowedToBeginApprovedNetworkChange": self.allowed,
            "missingFields": list(self.missing),
            "errors": list(self.errors),
            "terraformResources": list(self.resources),
            "executed": False,
            "cloudActions": "NOT EXECUTED",
            "notes": list(self.notes),
        }


def _empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple, dict, set)):
        return len(value) == 0
    return False


def evaluate_network(
    decision: dict[str, Any] | None, config: LabConfig | None = None
) -> NetworkDecision:
    """Gate PrivateLink/peering templates; default is disabled and never implicit."""

    mode = "disabled" if not decision else str(decision.get("privateNetworkMode", "disabled"))
    if mode == "disabled":
        return NetworkDecision(
            mode="disabled",
            allowed=True,
            resources=(),
            notes=("private networking disabled by default; no network resource is planned",),
        )
    if mode not in {"privatelink", "peering"}:
        return NetworkDecision(mode=mode, allowed=False, errors=("unsupported private network mode",))
    if not isinstance(decision, dict):
        return NetworkDecision(mode=mode, allowed=False, errors=("decision must be a mapping",))

    if mode == "privatelink":
        required = [
            "cloudProvider",
            "region",
            "tierVerified",
            "regionAvailabilityVerified",
            "dnsDecision",
            "approvedBy",
            "approvalReference",
        ]
        resources = ("confluent_network", "confluent_private_link_attachment")
    else:
        required = [
            "cloudProvider",
            "region",
            "tierVerified",
            "regionAvailabilityVerified",
            "dnsDecision",
            "cidrOrCustomerNetworkReference",
            "approvedBy",
            "approvalReference",
        ]
        resources = ("confluent_network", "confluent_peering")

    missing = tuple(field for field in required if _empty(decision.get(field)))
    errors: list[str] = []
    if missing:
        errors.append(f"private network decision missing required fields: {', '.join(missing)}")
    cloud = str(decision.get("cloudProvider", "")).upper()
    if mode == "peering" and cloud and cloud != "AWS":
        errors.append(
            "current reference 62 Terraform peering block implements AWS VPC peering only; "
            "Azure VNet peering or GCP peering requires a separately reviewed template and approval"
        )
    for flag in ("tierVerified", "regionAvailabilityVerified"):
        if flag in decision and decision.get(flag) is not True and not _empty(decision.get(flag)):
            errors.append(f"{flag} must be boolean true after verification")
    dns = str(decision.get("dnsDecision", "")).lower()
    if dns and ("none" in dns or "skip" in dns or "later" in dns):
        errors.append("dnsDecision must name the approved DNS resolution/attachment design before enabling")
    cidr = str(decision.get("cidrOrCustomerNetworkReference", ""))
    if mode == "peering" and cidr and " " in cidr:
        errors.append("CIDR/network reference must be one approved token without credentials")
    allowed = not errors
    notes = [
        "no cloud network, attachment, peering, DNS record or connectivity test was executed",
        "verify official tier/region/zone support and customer routes under separate cloud approval",
    ]
    return NetworkDecision(
        mode=mode,
        allowed=allowed,
        missing=missing,
        errors=tuple(errors),
        resources=resources if allowed else (),
        notes=tuple(notes),
    )


def network_static_errors(config: LabConfig | None = None) -> list[str]:
    contract = config.contract if config else None
    network = config.network_plan if config else None
    errors: list[str] = []
    bootstrap = (PACKAGE_ROOT / "terraform" / "bootstrap" / "main.tf").read_text(encoding="utf-8")
    variables = (PACKAGE_ROOT / "terraform" / "bootstrap" / "variables.tf").read_text(encoding="utf-8")
    if 'default     = false' not in variables or 'default     = "disabled"' not in variables:
        errors.append("private networking must default to disabled")
    for snippet in (
        'count = local.private_network_any ? 1 : 0',
        'count = local.private_link_enabled ? 1 : 0',
        'count = local.peering_enabled ? 1 : 0',
        'var.cloud == "AWS"',
        'length(var.private_network_zones) > 0',
        'length(var.private_network_cidr) > 0',
    ):
        if snippet not in bootstrap:
            errors.append(f"bootstrap network guardrail missing: {snippet}")
    if "confluent_dns_record" in bootstrap or "confluent_dns_record" in (
        PACKAGE_ROOT / "terraform" / "controlplane" / "main.tf"
    ).read_text(encoding="utf-8"):
        errors.append("DNS record must not be included before approved attachment identifiers exist")
    if contract is not None and contract.get("privateNetwork", {}).get("status") != "NOT EXECUTED":
        errors.append("contract private network status must be NOT EXECUTED")
    if network is not None:
        if network.get("dnsVerification", {}).get("dnsRecordResourceIncluded") is not False:
            errors.append("network plan must state dnsRecordResourceIncluded=false")
        for mode in ("privatelink", "peering"):
            if network.get("modes", {}).get(mode, {}).get("status") != "NOT EXECUTED":
                errors.append(f"network mode {mode} status must be NOT EXECUTED")
    return errors
