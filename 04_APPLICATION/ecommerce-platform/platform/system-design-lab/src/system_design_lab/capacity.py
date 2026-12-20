"""Assumption-based capacity review calculators for reference 60.

These functions perform explicit arithmetic from documented assumptions for
RDS PostgreSQL/Hikari pool budgeting, DynamoDB capacity/GSI/hot-partition
review and Kafka partition/consumer/outbox lag review. They are planning aids
only: they are NOT RDS, DynamoDB or Kafka measurements, cloud benchmarks, SLOs
or cost quotes, and no cloud API or broker is contacted.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class RdsPoolReview:
    max_connections: int
    reserved_admin_connections: int
    usable_connections: int
    safety_margin_ratio: float
    service_count: int
    per_service_min_idle: int
    per_service_max_pool: int
    configured_hikari_max_pool: int
    minimum_total_idle_connections: int
    configured_within_budget: bool
    feasible: bool
    warnings: tuple[str, ...]
    note: str


@dataclass(frozen=True)
class DynamoCapacityReview:
    item_size_bytes: int
    reads_per_second: int
    writes_per_second: int
    gsi_count: int
    partition_key_cardinality: int
    provisioned_target_utilization: float
    read_units_per_item: int
    write_units_per_item: int
    raw_read_capacity_units: float
    raw_write_capacity_units: float
    provisioned_rcu: int
    provisioned_wcu: int
    average_writes_per_key_per_second: float
    hot_partition_write_threshold_per_key_per_second: float
    hot_partition_risk: bool
    gsi_write_amplification_factor: float
    notes: tuple[str, ...]


@dataclass(frozen=True)
class KafkaLagReview:
    partitions: int
    consumer_instances: int
    consumer_concurrency_per_instance: int
    outbox_poll_interval_ms: int
    outbox_batch_size: int
    outbox_max_attempts: int
    outbox_send_timeout_ms: int
    max_outbox_lag_events_target: int
    requested_consumer_slots: int
    effective_consumers: int
    idle_consumer_slots: int
    partitions_per_effective_consumer: float
    relay_max_batches_per_second: float
    relay_optimistic_events_per_second: float
    batches_to_drain_target_lag: int
    optimistic_drain_seconds: float
    outbox_retry_window_ms: int
    notes: tuple[str, ...]


def calculate_rds_pool_budget(
    *,
    max_connections: int,
    reserved_admin_connections: int,
    safety_margin_ratio: float,
    service_count: int,
    per_service_min_idle: int,
    configured_hikari_max_pool: int,
) -> RdsPoolReview:
    if max_connections < 1:
        raise ValueError("max_connections must be >= 1")
    if reserved_admin_connections < 0 or reserved_admin_connections >= max_connections:
        raise ValueError("reserved_admin_connections must be >= 0 and < max_connections")
    if not 0.0 <= safety_margin_ratio < 1.0:
        raise ValueError("safety_margin_ratio must be in [0, 1)")
    if service_count < 1:
        raise ValueError("service_count must be >= 1")
    if per_service_min_idle < 0:
        raise ValueError("per_service_min_idle must be >= 0")
    if configured_hikari_max_pool < 1:
        raise ValueError("configured_hikari_max_pool must be >= 1")

    usable = max_connections - reserved_admin_connections
    budgeted = math.floor(usable * (1.0 - safety_margin_ratio))
    per_service_max_pool = budgeted // service_count
    minimum_total_idle = service_count * per_service_min_idle
    feasible = (
        per_service_max_pool >= max(1, per_service_min_idle)
        and minimum_total_idle <= budgeted
    )
    configured_within_budget = (
        feasible and configured_hikari_max_pool <= per_service_max_pool
    )
    warnings: list[str] = []
    if not feasible:
        warnings.append(
            "Pool budget cannot satisfy per-service minimum idle connections within "
            "the safety-margined connection budget."
        )
    if not configured_within_budget:
        warnings.append(
            f"Configured Hikari maximum-pool-size {configured_hikari_max_pool} exceeds "
            f"the calculated per-service budget {per_service_max_pool} for "
            f"{service_count} services after reserving {reserved_admin_connections} "
            f"admin connections and a {safety_margin_ratio:.0%} safety margin."
        )
    return RdsPoolReview(
        max_connections=max_connections,
        reserved_admin_connections=reserved_admin_connections,
        usable_connections=usable,
        safety_margin_ratio=safety_margin_ratio,
        service_count=service_count,
        per_service_min_idle=per_service_min_idle,
        per_service_max_pool=per_service_max_pool,
        configured_hikari_max_pool=configured_hikari_max_pool,
        minimum_total_idle_connections=minimum_total_idle,
        configured_within_budget=configured_within_budget,
        feasible=feasible,
        warnings=tuple(warnings),
        note=(
            "Assumption-based planning only; not an RDS max_connections measurement, "
            "connection storm test or managed-service cost quote."
        ),
    )


def calculate_dynamodb_capacity(
    *,
    item_size_bytes: int,
    reads_per_second: int,
    writes_per_second: int,
    gsi_count: int,
    partition_key_cardinality: int,
    provisioned_target_utilization: float,
    hot_partition_write_threshold_per_key_per_second: float = 1.0,
) -> DynamoCapacityReview:
    if item_size_bytes < 1:
        raise ValueError("item_size_bytes must be >= 1")
    if reads_per_second < 0 or writes_per_second < 0:
        raise ValueError("read/write rates must be non-negative")
    if gsi_count < 0:
        raise ValueError("gsi_count must be >= 0")
    if partition_key_cardinality < 1:
        raise ValueError("partition_key_cardinality must be >= 1")
    if not 0.0 < provisioned_target_utilization <= 1.0:
        raise ValueError("provisioned_target_utilization must be in (0, 1]")
    if hot_partition_write_threshold_per_key_per_second <= 0:
        raise ValueError("hot partition threshold must be positive")

    read_units_per_item = max(1, math.ceil(item_size_bytes / 4096))
    write_units_per_item = max(1, math.ceil(item_size_bytes / 1024))
    # Eventually consistent base-table reads: 0.5 RCU per 4 KiB read unit.
    raw_rcu = reads_per_second * read_units_per_item * 0.5
    # Every GSI projected ALL receives an additional write copy of each item.
    amplification = 1.0 + gsi_count
    raw_wcu = writes_per_second * write_units_per_item * amplification
    provisioned_rcu = math.ceil(raw_rcu / provisioned_target_utilization)
    provisioned_wcu = math.ceil(raw_wcu / provisioned_target_utilization)
    average_writes_per_key = writes_per_second / partition_key_cardinality
    hot_partition_risk = (
        average_writes_per_key > hot_partition_write_threshold_per_key_per_second
    )
    notes: list[str] = [
        "Assumption-based capacity estimate using eventually consistent base-table "
        "reads, 4 KiB read units, 1 KiB write units and one full write copy per GSI.",
        "Not a DynamoDB measurement, load test or cost quote; verify real item sizes, "
        "access patterns, GSI projections, adaptive capacity and throttling in an "
        "approved AWS lab.",
    ]
    if gsi_count > 0:
        notes.append(
            f"GSI write amplification factor is {amplification:g}x; confirm projection "
            "choice (ALL vs KEYS_ONLY/INCLUDE) before provisioned capacity planning."
        )
    if hot_partition_risk:
        notes.append(
            f"Average {average_writes_per_key:.2f} writes/key/s exceeds the configured "
            f"{hot_partition_write_threshold_per_key_per_second:g} threshold; review key "
            "cardinality and hot-partition behavior before relying on provisioned capacity."
        )
    return DynamoCapacityReview(
        item_size_bytes=item_size_bytes,
        reads_per_second=reads_per_second,
        writes_per_second=writes_per_second,
        gsi_count=gsi_count,
        partition_key_cardinality=partition_key_cardinality,
        provisioned_target_utilization=provisioned_target_utilization,
        read_units_per_item=read_units_per_item,
        write_units_per_item=write_units_per_item,
        raw_read_capacity_units=raw_rcu,
        raw_write_capacity_units=raw_wcu,
        provisioned_rcu=provisioned_rcu,
        provisioned_wcu=provisioned_wcu,
        average_writes_per_key_per_second=average_writes_per_key,
        hot_partition_write_threshold_per_key_per_second=(
            hot_partition_write_threshold_per_key_per_second
        ),
        hot_partition_risk=hot_partition_risk,
        gsi_write_amplification_factor=amplification,
        notes=tuple(notes),
    )


def calculate_kafka_lag_plan(
    *,
    partitions: int,
    consumer_instances: int,
    consumer_concurrency_per_instance: int,
    outbox_poll_interval_ms: int,
    outbox_batch_size: int,
    outbox_max_attempts: int,
    outbox_send_timeout_ms: int,
    max_outbox_lag_events_target: int,
) -> KafkaLagReview:
    if partitions < 1:
        raise ValueError("partitions must be >= 1")
    if consumer_instances < 1 or consumer_concurrency_per_instance < 1:
        raise ValueError("consumer counts must be >= 1")
    if outbox_poll_interval_ms < 1 or outbox_batch_size < 1:
        raise ValueError("outbox poll interval and batch size must be >= 1")
    if outbox_max_attempts < 1 or outbox_send_timeout_ms < 1:
        raise ValueError("outbox retry settings must be >= 1")
    if max_outbox_lag_events_target < 1:
        raise ValueError("max_outbox_lag_events_target must be >= 1")

    requested_slots = consumer_instances * consumer_concurrency_per_instance
    effective_consumers = min(partitions, requested_slots)
    idle_slots = max(0, requested_slots - effective_consumers)
    partitions_per_effective = partitions / effective_consumers
    max_batches_per_second = 1000.0 / outbox_poll_interval_ms
    optimistic_events_per_second = outbox_batch_size * max_batches_per_second
    batches_to_drain = math.ceil(
        max_outbox_lag_events_target / outbox_batch_size
    )
    optimistic_drain_seconds = batches_to_drain * (outbox_poll_interval_ms / 1000.0)
    retry_window_ms = outbox_max_attempts * outbox_send_timeout_ms
    notes: list[str] = [
        "No Kafka/Confluent broker is started or contacted by this lab; these are "
        "planning assumptions for partitions, consumer slots and outbox drain time.",
        "Optimistic drain time ignores broker latency, send timeouts, retries, "
        "rebalances and outbox contention; real lag requires approved streaming-lab metrics.",
    ]
    if idle_slots > 0:
        notes.append(
            f"{idle_slots} requested consumer slot(s) exceed partition count and would "
            "stay idle; align consumer concurrency/instances with partitions."
        )
    if outbox_max_attempts > 1:
        notes.append(
            f"Worst-case relay attempt window is {retry_window_ms} ms "
            f"({outbox_max_attempts} attempts x {outbox_send_timeout_ms} ms send timeout) "
            "before a lagging outbox event is abandoned/retried on a later poll."
        )
    return KafkaLagReview(
        partitions=partitions,
        consumer_instances=consumer_instances,
        consumer_concurrency_per_instance=consumer_concurrency_per_instance,
        outbox_poll_interval_ms=outbox_poll_interval_ms,
        outbox_batch_size=outbox_batch_size,
        outbox_max_attempts=outbox_max_attempts,
        outbox_send_timeout_ms=outbox_send_timeout_ms,
        max_outbox_lag_events_target=max_outbox_lag_events_target,
        requested_consumer_slots=requested_slots,
        effective_consumers=effective_consumers,
        idle_consumer_slots=idle_slots,
        partitions_per_effective_consumer=partitions_per_effective,
        relay_max_batches_per_second=max_batches_per_second,
        relay_optimistic_events_per_second=optimistic_events_per_second,
        batches_to_drain_target_lag=batches_to_drain,
        optimistic_drain_seconds=optimistic_drain_seconds,
        outbox_retry_window_ms=retry_window_ms,
        notes=tuple(notes),
    )
