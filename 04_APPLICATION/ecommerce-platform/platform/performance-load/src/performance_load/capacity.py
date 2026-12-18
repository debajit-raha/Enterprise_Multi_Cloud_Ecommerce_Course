"""Explicit capacity-review calculators (no invented benchmark numbers).

These helpers make assumptions visible and testable for Hikari connection-pool
sizing and DynamoDB RCU/WCU/GSI/hot-partition review. They are calculations from
explicit inputs, not measurements of AWS/DynamoDB or production services.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


class CapacityInputError(ValueError):
    """Raised when capacity-review inputs are outside bounded positive ranges."""


@dataclass(frozen=True)
class HikariPoolPlan:
    max_connections: int
    reserved_admin_connections: int
    safety_margin_connections: int
    service_count: int
    usable_connections: int
    per_service_max_pool: int
    minimum_required_connections: int
    feasible: bool
    recommendation: str


def calculate_hikari_pool(
    *,
    max_connections: int,
    reserved_admin_connections: int = 5,
    safety_margin_ratio: float = 0.2,
    service_count: int = 8,
    per_service_min_idle: int = 2,
) -> HikariPoolPlan:
    """Budget database connections across services without oversubscription.

    This is a planning calculator only. The actual Hikari maximumPoolSize must
    be reviewed against the selected database tier's real max_connections and
    measured connection usage in an approved lab.
    """

    if max_connections <= 0:
        raise CapacityInputError("max_connections must be positive")
    if reserved_admin_connections < 0:
        raise CapacityInputError("reserved_admin_connections cannot be negative")
    if not 0 < safety_margin_ratio < 1:
        raise CapacityInputError("safety_margin_ratio must be between 0 and 1")
    if service_count <= 0:
        raise CapacityInputError("service_count must be positive")
    if per_service_min_idle < 0:
        raise CapacityInputError("per_service_min_idle cannot be negative")
    margin = math.ceil(max_connections * safety_margin_ratio)
    usable = max_connections - reserved_admin_connections - margin
    if usable < 0:
        usable = 0
    per_service = usable // service_count
    minimum_required = service_count * per_service_min_idle + reserved_admin_connections
    feasible = per_service >= per_service_min_idle and usable > 0
    if feasible:
        recommendation = (
            f"Each of {service_count} services may use at most {per_service} pooled connections; "
            f"reserve {reserved_admin_connections} admin and {margin} safety-margin connections."
        )
    else:
        recommendation = (
            "Infeasible with the declared database maximum/headroom; raise the database tier, "
            "reduce services, or lower per-service pool/minimumIdle after review."
        )
    return HikariPoolPlan(
        max_connections=max_connections,
        reserved_admin_connections=reserved_admin_connections,
        safety_margin_connections=margin,
        service_count=service_count,
        usable_connections=usable,
        per_service_max_pool=per_service,
        minimum_required_connections=minimum_required,
        feasible=feasible,
        recommendation=recommendation,
    )


@dataclass(frozen=True)
class DynamoCapacityPlan:
    item_size_bytes: int
    reads_per_second: int
    writes_per_second: int
    strongly_consistent_reads: bool
    gsi_count: int
    gsi_projection_multiplier: float
    target_utilization: float
    estimated_rcu: float
    estimated_wcu: float
    provisioned_rcu: int
    provisioned_wcu: int
    partition_key_cardinality: int
    hot_partition_risk: bool
    notes: tuple[str, ...]


def calculate_dynamodb_capacity(
    *,
    item_size_bytes: int,
    reads_per_second: int,
    writes_per_second: int,
    strongly_consistent_reads: bool = True,
    gsi_count: int = 1,
    gsi_projection_multiplier: float = 1.0,
    target_utilization: float = 0.7,
    partition_key_cardinality: int = 1000,
) -> DynamoCapacityPlan:
    """Estimate baseline RCU/WCU, GSI write amplification and hot-partition risk.

    Formula assumptions are explicit: DynamoDB capacity units use 4 KiB read
    blocks and 1 KiB write blocks; eventually consistent reads cost half of a
    strongly consistent read; each GSI adds write amplification based on its
    declared projection multiplier. These are planning estimates, not measured
    AWS capacity or cost promises.
    """

    if item_size_bytes <= 0:
        raise CapacityInputError("item_size_bytes must be positive")
    if reads_per_second < 0 or writes_per_second < 0:
        raise CapacityInputError("read/write rates cannot be negative")
    if gsi_count < 0:
        raise CapacityInputError("gsi_count cannot be negative")
    if gsi_projection_multiplier < 0:
        raise CapacityInputError("gsi_projection_multiplier cannot be negative")
    if not 0 < target_utilization <= 1:
        raise CapacityInputError("target_utilization must be in (0, 1]")
    if partition_key_cardinality <= 0:
        raise CapacityInputError("partition_key_cardinality must be positive")
    read_blocks = math.ceil(item_size_bytes / 4096)
    write_blocks = math.ceil(item_size_bytes / 1024)
    consistency_multiplier = 1.0 if strongly_consistent_reads else 0.5
    estimated_rcu = read_blocks * consistency_multiplier * reads_per_second
    write_amplification = 1.0 + gsi_count * gsi_projection_multiplier
    estimated_wcu = write_blocks * writes_per_second * write_amplification
    provisioned_rcu = math.ceil(estimated_rcu / target_utilization) if estimated_rcu > 0 else 0
    provisioned_wcu = math.ceil(estimated_wcu / target_utilization) if estimated_wcu > 0 else 0
    hot_partition_risk = partition_key_cardinality < 100
    notes = [
        "Planning estimate from explicit inputs; not a DynamoDB measurement or cost quote.",
        "Use on-demand or reviewed provisioned capacity plus GSI backpressure tests in an approved AWS lab.",
        (
            "Low partition-key cardinality can concentrate a hot partition regardless of total table capacity."
            if hot_partition_risk
            else "Partition-key cardinality is above the simple local review threshold; still verify access skew with real traffic."
        ),
    ]
    return DynamoCapacityPlan(
        item_size_bytes=item_size_bytes,
        reads_per_second=reads_per_second,
        writes_per_second=writes_per_second,
        strongly_consistent_reads=strongly_consistent_reads,
        gsi_count=gsi_count,
        gsi_projection_multiplier=gsi_projection_multiplier,
        target_utilization=target_utilization,
        estimated_rcu=estimated_rcu,
        estimated_wcu=estimated_wcu,
        provisioned_rcu=provisioned_rcu,
        provisioned_wcu=provisioned_wcu,
        partition_key_cardinality=partition_key_cardinality,
        hot_partition_risk=hot_partition_risk,
        notes=tuple(notes),
    )
