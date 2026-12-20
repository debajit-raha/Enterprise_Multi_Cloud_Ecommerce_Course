"""Deterministic local streaming lab scenarios for reference 61.

Every scenario runs in process over an in-memory log, catalog fixtures and
rules. No Docker container, Kafka broker, Schema Registry, Confluent Cloud or
AWS API is started or contacted.
"""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

from .catalog import (
    PACKAGE_ROOT,
    catalog_checks,
    event_topics,
    load_catalog,
    load_evolution_cases,
    load_scenarios,
    topic_map,
    validate_sample_events,
)
from .cli_plan import build_cli_plan, validate_cli_plan
from .partitions import (
    assign_range,
    assignment_summary,
    partition_for,
    verify_assignment,
)
from .pipeline import (
    EventLog,
    OutboxRow,
    compact_snapshot,
    simulate_outbox_relay,
    total_lag,
)
from .schema_tools import (
    IncompatibleSchemaError,
    check_backward_compatibility,
    validate_instance,
)


def _check(name: str, passed: bool, detail: str) -> dict[str, Any]:
    return {"name": name, "passed": bool(passed), "detail": detail}


def _result(name: str, checks: list[dict[str, Any]], details: dict[str, Any]) -> dict[str, Any]:
    return {
        "scenario": name,
        "passed": all(item["passed"] for item in checks),
        "checks": checks,
        "details": details,
    }


def _evolution_base() -> dict[str, Any]:
    return {
        "type": "object",
        "additionalProperties": True,
        "required": ["eventId", "amount", "status", "producer"],
        "properties": {
            "eventId": {"type": "string", "format": "uuid"},
            "amount": {"type": "number"},
            "status": {"type": "string", "enum": ["NEW", "PAID"]},
            "producer": {"type": "string", "const": "order-service"},
            "note": {"type": "string"},
        },
    }


def _evolution_candidate(name: str, base: dict[str, Any]) -> dict[str, Any]:
    candidate = copy.deepcopy(base)
    if name == "additive_optional_field":
        candidate["properties"]["optionalNote"] = {"type": "string"}
    elif name == "widen_string_to_string_or_null":
        candidate["properties"]["note"]["type"] = ["string", "null"]
    elif name == "add_required_field":
        candidate["properties"]["newRequired"] = {"type": "string"}
        candidate["required"].append("newRequired")
    elif name == "remove_required_field":
        candidate["required"] = [item for item in candidate["required"] if item != "status"]
    elif name == "narrow_type_to_integer":
        candidate["properties"]["amount"]["type"] = "integer"
    elif name == "change_const":
        candidate["properties"]["producer"]["const"] = "payment-service"
    elif name == "remove_enum_value":
        candidate["properties"]["status"]["enum"] = ["NEW"]
    elif name == "forbid_additional_properties":
        candidate["additionalProperties"] = False
    else:
        raise ValueError(f"unknown evolution case: {name}")
    return candidate


def scenario_catalog_integrity(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    catalog = load_catalog(package_root)
    checks = [
        _check(item.check_id, item.passed, item.detail)
        for item in catalog_checks(package_root)
    ]
    event_count = len(event_topics(catalog))
    dlq_count = len(catalog["topics"]) - event_count
    sample_count = len(
        json.loads(
            (package_root / "fixtures" / "sample_events.json").read_text(encoding="utf-8")
        )["events"]
    )
    subject_count = len(load_subjects_count(package_root))
    checks.append(_check("event_topics", event_count == 8, f"event topics={event_count}"))
    checks.append(_check("dlq_topics", dlq_count == 3, f"dlq topics={dlq_count}"))
    checks.append(
        _check("subjects", subject_count == 21, f"subjects={subject_count}")
    )
    checks.append(
        _check("sample_events", sample_count == 21, f"sample events={sample_count}")
    )
    return _result(
        "catalog_integrity",
        checks,
        {
            "event_topics": event_count,
            "dlq_topics": dlq_count,
            "subjects": subject_count,
            "sample_events": sample_count,
            "catalog_checks": 20,
        },
    )


def load_subjects_count(package_root: Path = PACKAGE_ROOT) -> list[str]:
    from .catalog import load_subjects

    return sorted(
        item["subject"] for item in load_subjects()["subjects"]
    )


def scenario_sample_event_validation(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    report = validate_sample_events(package_root)
    checks = [
        _check("events", report["events"] == 21, f"events={report['events']}"),
        _check(
            "validated",
            report["validated"] == 21,
            f"validated={report['validated']}",
        ),
        _check(
            "schema_failures",
            len(report["errors"]) == 0,
            f"schema failures={len(report['errors'])}: {report['errors'][:3]}",
        ),
        _check(
            "pii_document_keys",
            len(report["pii_hits"]) == 0,
            f"forbidden keys={report['pii_hits'][:5]}",
        ),
    ]
    return _result(
        "sample_event_validation",
        checks,
        {
            "events": report["events"],
            "validated": report["validated"],
            "schema_failures": len(report["errors"]),
            "pii_document_keys": len(report["pii_hits"]),
            "subjects": report["subjects"],
        },
    )


def scenario_schema_evolution(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_evolution_cases(package_root)
    base = _evolution_base()
    old_instance = {
        "eventId": "88888888-8888-4888-8888-888888888801",
        "amount": 12.5,
        "status": "PAID",
        "producer": "order-service",
        "note": "kept",
        "extra": "kept",
    }
    base_errors = validate_instance(old_instance, base)
    checks: list[dict[str, Any]] = []
    case_details: list[dict[str, Any]] = []
    compatible_count = 0
    breaking_count = 0
    for case in config["cases"]:
        name = case["name"]
        expected = case["expected"]
        candidate = _evolution_candidate(name, base)
        compatibility = check_backward_compatibility(base, candidate)
        actual = "COMPATIBLE" if compatibility.compatible else "BREAKING"
        old_valid = not validate_instance(old_instance, candidate)
        registry = InMemoryRegistryProbe()
        registry.register("lab.evolution-probe-value", base)
        registry_accepted = True
        registry_reasons: tuple[str, ...] = ()
        try:
            registry.register("lab.evolution-probe-value", candidate)
        except IncompatibleSchemaError as exc:
            registry_accepted = False
            registry_reasons = exc.reasons
        registry_versions = registry.versions("lab.evolution-probe-value")
        expected_old_valid = expected == "COMPATIBLE"
        expected_versions = 2 if expected == "COMPATIBLE" else 1
        passed = (
            actual == expected
            and old_valid == expected_old_valid
            and registry_accepted == (expected == "COMPATIBLE")
            and registry_versions == expected_versions
        )
        if actual == "COMPATIBLE":
            compatible_count += 1
        else:
            breaking_count += 1
        detail = (
            f"actual={actual} old_instance_valid={old_valid} "
            f"registry_versions={registry_versions}"
        )
        checks.append(_check(name, passed, detail))
        case_details.append(
            {
                "name": name,
                "expected": expected,
                "actual": actual,
                "old_instance_valid_under_candidate": old_valid,
                "reasons": list(compatibility.reasons),
                "registry_accepted": registry_accepted,
                "registry_reasons": list(registry_reasons),
                "registry_versions_after": registry_versions,
            }
        )
    checks.append(
        _check(
            "counts",
            compatible_count == 3 and breaking_count == 5,
            f"compatible={compatible_count} breaking={breaking_count}",
        )
    )
    return _result(
        "schema_evolution",
        checks,
        {
            "base_instance_valid": not base_errors,
            "cases": case_details,
            "compatible": compatible_count,
            "breaking": breaking_count,
            "registry_versions_after_compatible": 2,
            "registry_versions_after_breaking": 1,
        },
    )


class InMemoryRegistryProbe:
    """Small local alias to keep scenario code readable."""

    def __init__(self) -> None:
        from .schema_tools import InMemorySchemaRegistry

        self._registry = InMemorySchemaRegistry("BACKWARD_TRANSITIVE")

    def register(self, subject: str, schema: dict[str, Any]) -> int:
        return self._registry.register(subject, schema)

    def versions(self, subject: str) -> int:
        return self._registry.versions(subject)


def scenario_partition_ordering(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["partition_ordering"]
    topic = config["topic"]
    partitions = config["partitions"]
    keys = config["keys"]
    events_per_key = config["eventsPerKey"]
    log = EventLog()
    log.ensure_topic(topic, partitions)
    for key in keys:
        for sequence in range(events_per_key):
            log.append(
                topic,
                key,
                json.dumps({"key": key, "sequence": sequence}),
                partitions=partitions,
            )
    records = log.records(topic)
    partitions_by_key: dict[str, int] = {}
    sequences_by_key: dict[str, list[int]] = {}
    offsets_by_partition: dict[int, list[int]] = {}
    partition_function_matches = True
    for record in records:
        partitions_by_key.setdefault(record.key, record.partition)
        sequences_by_key.setdefault(record.key, []).append(
            json.loads(record.value)["sequence"]
        )
        offsets_by_partition.setdefault(record.partition, []).append(record.offset)
        expected_partition = partition_for(record.key, partitions)
        partition_function_matches = (
            partition_function_matches and expected_partition == record.partition
        )
    same_key_same_partition = all(
        len({record.partition for record in records if record.key == key}) == 1
        for key in keys
    )
    per_key_order = all(
        sequences_by_key.get(key) == list(range(events_per_key)) for key in keys
    )
    offsets_contiguous = all(
        offsets == list(range(len(offsets)))
        for offsets in offsets_by_partition.values()
    )
    checks = [
        _check("total_records", len(records) == 15, f"records={len(records)}"),
        _check(
            "same_key_same_partition",
            same_key_same_partition,
            f"partitions_by_key={partitions_by_key}",
        ),
        _check("per_key_order", per_key_order, f"sequences={sequences_by_key}"),
        _check(
            "offsets_contiguous",
            offsets_contiguous,
            f"offset_ranges={ {p: [min(v), max(v)] for p, v in offsets_by_partition.items()} }",
        ),
        _check(
            "key_count",
            len(keys) == 3 and len(set(keys)) == 3,
            f"keys={keys}",
        ),
        _check(
            "partition_function_matches",
            partition_function_matches,
            "murmur2 partition matches stored partition for every record",
        ),
    ]
    return _result(
        "partition_ordering",
        checks,
        {
            "topic": topic,
            "partitions": partitions,
            "records": len(records),
            "key_count": len(keys),
            "partitions_by_key": partitions_by_key,
            "offsets_contiguous": offsets_contiguous,
            "same_key_same_partition": same_key_same_partition,
            "per_key_order_preserved": per_key_order,
        },
    )


def scenario_consumer_rebalance(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["consumer_rebalance"]
    topic = config["topic"]
    partitions = config["partitions"]
    counts = config["consumerCounts"]
    per_partition = config["recordsPerPartition"]
    log = EventLog()
    log.ensure_topic(topic, partitions)
    for index in range(partitions * per_partition):
        log.append(
            topic,
            f"key-{index}",
            json.dumps({"index": index}),
            partition=index % partitions,
            partitions=partitions,
        )
    checks: list[dict[str, Any]] = []
    plan_details: dict[str, Any] = {}
    for count in counts:
        members = [f"consumer-{index}" for index in range(count)]
        assignment = assign_range(range(partitions), members)
        errors = verify_assignment(assignment, partitions)
        sizes = assignment_summary(assignment)
        expected_size = partitions // count
        consumed = sum(
            len(log.partition_records(topic, partition))
            for parts in assignment.values()
            for partition in parts
        )
        balanced = max(sizes.values()) - min(sizes.values()) <= 1
        checks.append(
            _check(
                f"coverage_{count}",
                not errors,
                f"consumers={count} assignment_errors={errors}",
            )
        )
        checks.append(
            _check(
                f"balance_{count}",
                balanced and all(size == expected_size for size in sizes.values()),
                f"consumers={count} sizes={sizes} expected_each={expected_size}",
            )
        )
        checks.append(
            _check(
                f"consumed_{count}",
                consumed == partitions * per_partition,
                f"consumers={count} consumed={consumed}",
            )
        )
        plan_details[f"consumers_{count}"] = {
            "assignment": assignment,
            "sizes": sizes,
            "consumed": consumed,
            "errors": errors,
        }
    rebalance_assignment = assign_range(range(partitions), [f"consumer-{i}" for i in range(3)])
    rebalance_errors = verify_assignment(rebalance_assignment, partitions)
    committed = {partition: per_partition for partition in range(partitions)}
    end_offsets = log.end_offsets(topic)
    lag_after_rebalance = total_lag(end_offsets, committed)
    checks.append(
        _check(
            "rebalance_partition_offsets_preserved",
            not rebalance_errors and lag_after_rebalance == 0,
            f"assignment_errors={rebalance_errors} lag={lag_after_rebalance}",
        )
    )
    checks.append(
        _check(
            "partition_records",
            all(
                log.end_offset(topic, partition) == per_partition
                for partition in range(partitions)
            ),
            f"per_partition_records={per_partition}",
        )
    )
    return _result(
        "consumer_rebalance",
        checks,
        {
            "topic": topic,
            "partitions": partitions,
            "records": partitions * per_partition,
            "configurations": plan_details,
            "rebalance_assignment_3": rebalance_assignment,
            "lag_after_rebalance": lag_after_rebalance,
            "expected_sizes": {"2": 6, "3": 4, "4": 3},
        },
    )


def _round_robin_records(log: EventLog, topic: str, limit: int) -> list[Any]:
    cursors = {partition: 0 for partition in range(log.partitions(topic))}
    delivered: list[Any] = []
    while len(delivered) < limit:
        progressed = False
        for partition in range(log.partitions(topic)):
            if len(delivered) >= limit:
                break
            if cursors[partition] < log.end_offset(topic, partition):
                record = log.fetch(topic, partition, cursors[partition], 1)[0]
                cursors[partition] += 1
                delivered.append(record)
                progressed = True
        if not progressed:
            break
    return delivered


def scenario_offset_lag_replay(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["offset_lag_replay"]
    topic = "ecom.orders.v1"
    partitions = config["partitions"]
    produced = config["eventsProduced"]
    attempts_target = config["consumeBatch"] * config["consumeCycles"]
    poison_indexes = {40, 120}
    log = EventLog()
    log.ensure_topic(topic, partitions)
    for index in range(produced):
        event_id = f"evt-{index:04d}"
        log.append(
            topic,
            f"ord-{index % 120:03d}",
            json.dumps({"eventId": event_id, "sequence": index}),
            headers={"eventId": event_id, "eventType": "orders.order.placed.v1"},
            partitions=partitions,
        )
    end_offsets = log.end_offsets(topic)
    unique_needed = attempts_target - config["duplicateDeliveries"]
    unique_records = _round_robin_records(log, topic, unique_needed)
    attempts: list[tuple[str, Any]] = []
    for index, record in enumerate(unique_records):
        if index in {50, 100, 150}:
            attempts.append(("duplicate", unique_records[index - 15]))
        attempts.append(("unique", record))
    committed = {partition: 0 for partition in range(partitions)}
    seen_event_ids: set[str] = set()
    ingested = 0
    duplicates_ignored = 0
    poison_dead_lettered = 0
    for kind, record in attempts:
        if kind == "duplicate":
            event_id = record.headers["eventId"]
            if event_id in seen_event_ids:
                duplicates_ignored += 1
            continue
        unique_index = json.loads(record.value)["sequence"]
        if unique_index in poison_indexes:
            poison_dead_lettered += 1
            committed[record.partition] = max(
                committed[record.partition], record.offset + 1
            )
            continue
        event_id = record.headers["eventId"]
        if event_id not in seen_event_ids:
            seen_event_ids.add(event_id)
            ingested += 1
        committed[record.partition] = max(
            committed[record.partition], record.offset + 1
        )
    lag = total_lag(end_offsets, committed)
    committed_after_cycles = sum(committed.values())
    # Replay from offset zero with the existing idempotent sink.
    replay_committed = {partition: 0 for partition in range(partitions)}
    replay_ingested_new = 0
    replay_duplicates_ignored = 0
    for partition in range(partitions):
        for record in log.partition_records(topic, partition):
            event_id = record.headers["eventId"]
            if event_id in seen_event_ids:
                replay_duplicates_ignored += 1
            else:
                seen_event_ids.add(event_id)
                replay_ingested_new += 1
            replay_committed[partition] = record.offset + 1
    replay_lag = total_lag(end_offsets, replay_committed)
    checks = [
        _check("produced", log.total_records(topic) == produced, f"records={log.total_records(topic)}"),
        _check(
            "unique_delivered",
            len(unique_records) == unique_needed,
            f"unique={len(unique_records)} needed={unique_needed}",
        ),
        _check(
            "attempts_with_duplicates",
            len(attempts) == attempts_target,
            f"attempts={len(attempts)} target={attempts_target}",
        ),
        _check(
            "committed_after_cycles",
            committed_after_cycles == unique_needed,
            f"committed={committed_after_cycles}",
        ),
        _check(
            "lag_after_cycles",
            lag == produced - unique_needed,
            f"lag={lag} expected={produced - unique_needed}",
        ),
        _check("ingested", ingested == 195, f"ingested={ingested}"),
        _check(
            "duplicates_ignored",
            duplicates_ignored == 3,
            f"duplicates_ignored={duplicates_ignored}",
        ),
        _check(
            "poison_dead_lettered",
            poison_dead_lettered == 2,
            f"poison_dead_lettered={poison_dead_lettered}",
        ),
        _check(
            "poison_offsets_committed",
            poison_dead_lettered == 2 and committed_after_cycles == unique_needed,
            "poison records were counted in committed offsets",
        ),
        _check("replay_lag", replay_lag == 0, f"replay_lag={replay_lag}"),
        _check(
            "replay_ingested_new",
            replay_ingested_new == produced - ingested,
            f"replay_ingested_new={replay_ingested_new}",
        ),
        _check(
            "replay_duplicates_ignored",
            replay_duplicates_ignored == ingested,
            f"replay_duplicates_ignored={replay_duplicates_ignored}",
        ),
        _check(
            "replay_total_unique",
            len(seen_event_ids) == produced,
            f"unique_ingested_total={len(seen_event_ids)}",
        ),
    ]
    return _result(
        "offset_lag_replay",
        checks,
        {
            "produced": produced,
            "attempts": len(attempts),
            "unique_delivered": len(unique_records),
            "committed_after_eight_cycles": committed_after_cycles,
            "lag_after_eight_cycles": lag,
            "ingested": ingested,
            "duplicates_ignored": duplicates_ignored,
            "poison_dead_lettered": poison_dead_lettered,
            "replay_lag": replay_lag,
            "replay_ingested_new": replay_ingested_new,
            "replay_duplicates_ignored": replay_duplicates_ignored,
            "replay_total_unique": len(seen_event_ids),
        },
    )


def scenario_outbox_relay_retry(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["outbox_relay_retry"]
    row_count = config["rows"]
    batch_size = config["batchSize"]
    max_attempts = config["maxAttempts"]
    transient_rows = config["transientFailureRows"]
    crash_rows = config["crashAfterAckRows"]
    permanent_rows = config["permanentFailureRows"]
    log = EventLog()
    rows: list[OutboxRow] = []
    topics = ["ecom.orders.v1", "ecom.payments.v1"]
    for row_id in range(1, row_count + 1):
        topic = topics[(row_id - 1) % 2]
        rows.append(
            OutboxRow(
                row_id=row_id,
                event_id=f"evt-row-{row_id:02d}",
                topic=topic,
                key=f"order-{row_id % 4}",
                value=json.dumps({"rowId": row_id, "eventId": f"evt-row-{row_id:02d}"}),
            )
        )
    metrics = simulate_outbox_relay(
        log,
        rows,
        transient_failures={row_id: 2 for row_id in range(1, transient_rows + 1)},
        crash_after_ack_rows=set(range(4, 4 + crash_rows)),
        permanent_fail_rows=set(range(6, 6 + permanent_rows)),
        batch_size=batch_size,
        max_attempts=max_attempts,
        topic_partitions={"ecom.orders.v1": 12, "ecom.payments.v1": 12},
    )
    duplicate_events = [
        record.headers["eventId"]
        for topic in log.topics()
        for record in log.records(topic)
    ]
    counts: dict[str, int] = {}
    for event_id in duplicate_events:
        counts[event_id] = counts.get(event_id, 0) + 1
    duplicated_ids = sorted(key for key, count in counts.items() if count > 1)
    checks = [
        _check("rows_total", metrics["rows_total"] == 12, f"rows={metrics['rows_total']}"),
        _check(
            "published_rows",
            metrics["published_rows"] == 11,
            f"published={metrics['published_rows']}",
        ),
        _check(
            "dead_letter_rows",
            metrics["dead_letter_rows"] == 1
            and metrics["dead_letter_row_ids"] == [6],
            f"dead_letter_rows={metrics['dead_letter_row_ids']}",
        ),
        _check(
            "duplicate_events",
            metrics["duplicate_events"] == 2 and duplicated_ids == ["evt-row-04", "evt-row-05"],
            f"duplicate_event_ids={duplicated_ids}",
        ),
        _check(
            "broker_records",
            metrics["broker_records"] == 13,
            f"broker_records={metrics['broker_records']}",
        ),
        _check("cycles", metrics["cycles"] == 10, f"cycles={metrics['cycles']}"),
        _check(
            "total_attempts",
            metrics["total_attempts"] == 29,
            f"total_attempts={metrics['total_attempts']}",
        ),
        _check(
            "transient_row_attempts",
            all(metrics["row_attempts"][row] == 3 for row in (1, 2, 3)),
            f"row_attempts={metrics['row_attempts']}",
        ),
        _check(
            "crash_row_attempts",
            all(metrics["row_attempts"][row] == 2 for row in (4, 5)),
            f"row_attempts={metrics['row_attempts']}",
        ),
        _check(
            "permanent_row_state",
            metrics["row_attempts"][6] == 10
            and metrics["row_published"][6] is False
            and "broker rejection" in metrics["row_last_error"][6],
            f"row6_attempts={metrics['row_attempts'][6]} last_error={metrics['row_last_error'][6]}",
        ),
        _check(
            "published_rows_clean",
            all(
                metrics["row_published"][row] is True
                and row not in metrics["row_last_error"]
                for row in range(1, 13)
                if row != 6
            ),
            "published rows have no lingering last_error",
        ),
        _check(
            "duplicates_same_event_id",
            metrics["unique_published_events"] == 11
            and metrics["broker_records"] - metrics["unique_published_events"] == 2,
            f"unique_events={metrics['unique_published_events']} records={metrics['broker_records']}",
        ),
    ]
    return _result(
        "outbox_relay_retry",
        checks,
        {
            "rows_total": metrics["rows_total"],
            "published_rows": metrics["published_rows"],
            "dead_letter_rows": metrics["dead_letter_rows"],
            "dead_letter_row_ids": metrics["dead_letter_row_ids"],
            "duplicate_events": metrics["duplicate_events"],
            "duplicate_event_ids": duplicated_ids,
            "broker_records": metrics["broker_records"],
            "unique_published_events": metrics["unique_published_events"],
            "cycles": metrics["cycles"],
            "total_attempts": metrics["total_attempts"],
            "max_observed_attempts": metrics["max_observed_attempts"],
        },
    )


def scenario_compaction_tombstone(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["compaction_tombstone"]
    key_count = config["keys"]
    updates = config["updatesPerKey"]
    tombstones_requested = config["tombstoneKeys"]
    topic = "lab.compacted.v1"
    partitions = 3
    log = EventLog()
    log.ensure_topic(topic, partitions)
    for key_index in range(key_count):
        key = f"key-{key_index}"
        for sequence in range(updates):
            log.append(
                topic,
                key,
                f"value-{sequence}",
                partition=partition_for(key, partitions),
                partitions=partitions,
            )
    for index in range(tombstones_requested):
        key = f"key-{index}"
        log.append(
            topic,
            key,
            "",
            partition=partition_for(key, partitions),
            partitions=partitions,
            tombstone=True,
        )
    raw_records = log.records(topic)
    snapshot = compact_snapshot(raw_records)
    compacted_keys = sorted(record.key for record in snapshot["compacted"])
    latest_values = {
        key: record.value for key, record in snapshot["latest_by_key"].items()
    }
    catalog = load_catalog(package_root)
    catalog_topics = topic_map(catalog)
    all_delete = all(
        topic_entry["cleanupPolicy"] == "delete"
        for topic_entry in catalog["topics"]
    )
    checks = [
        _check(
            "raw_records",
            len(raw_records) == 19,
            f"raw_records={len(raw_records)}",
        ),
        _check(
            "compacted_records",
            len(snapshot["compacted"]) == 5,
            f"compacted_records={len(snapshot['compacted'])}",
        ),
        _check(
            "tombstone_removed",
            snapshot["tombstones"] == ["key-0"]
            and "key-0" not in compacted_keys,
            f"tombstones={snapshot['tombstones']} keys={compacted_keys}",
        ),
        _check(
            "latest_values",
            all(value == f"value-{updates - 1}" for value in latest_values.values())
            and len(latest_values) == 5,
            f"latest_values={latest_values}",
        ),
        _check(
            "log_not_mutated",
            log.total_records(topic) == 19,
            f"log_records_after_view={log.total_records(topic)}",
        ),
        _check(
            "catalog_uses_delete",
            all_delete,
            "all catalog topics use delete cleanup policy",
        ),
        _check(
            "synthetic_topic_not_cataloged",
            topic not in catalog_topics,
            f"{topic} is simulator-only and not an ecom catalog topic",
        ),
    ]
    return _result(
        "compaction_tombstone",
        checks,
        {
            "raw_records": len(raw_records),
            "compacted_records": len(snapshot["compacted"]),
            "compacted_keys": compacted_keys,
            "tombstone_keys": snapshot["tombstones"],
            "latest_values": latest_values,
            "catalog_event_topics_use_delete": all_delete,
            "synthetic_topic_cataloged": topic in catalog_topics,
        },
    )


def scenario_dlq_replay(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["dlq_replay"]
    record_count = config["records"]
    poison_indexes = set(config["poisonIndexes"])
    transient_indexes = set(config["transientIndexes"])
    topic = "ecom.orders.v1"
    dlq_topic = "ecom.notification.dlq.v1"
    records: list[dict[str, Any]] = []
    for index in range(record_count):
        headers = {
            "eventId": f"evt-dlq-{index:02d}",
            "eventType": "orders.order.placed.v1",
            "correlationId": f"corr-dlq-{index:02d}",
        }
        if index == 2:
            value = "{not-json"
        elif index == 5:
            value = json.dumps({"eventId": f"evt-dlq-{index:02d}", "eventType": "orders.order.placed.v1"})
        else:
            value = json.dumps(
                {
                    "eventId": f"evt-dlq-{index:02d}",
                    "eventType": "orders.order.placed.v1",
                    "payload": {"index": index},
                }
            )
        records.append(
            {
                "index": index,
                "key": f"order-{index % 3}",
                "value": value,
                "headers": headers,
            }
        )
    dlq_messages: list[dict[str, Any]] = []
    seen_event_ids: set[str] = set()
    committed = 0
    ingested = 0
    dead_lettered = 0
    seek_offset: int | None = None
    transient_failed_once = False
    while committed < len(records):
        record = records[committed]
        index = record["index"]
        if index in transient_indexes and not transient_failed_once:
            transient_failed_once = True
            seek_offset = committed
            break
        if index in poison_indexes:
            error = (
                "IllegalArgumentException: malformed JSON"
                if index == 2
                else "IllegalArgumentException: missing payload"
            )
            dlq_headers = dict(record["headers"])
            dlq_headers["dlq-error"] = error
            dlq_headers["dlq-source-topic"] = topic
            dlq_headers["dlq-source-offset"] = str(committed)
            dlq_messages.append(
                {
                    "key": record["key"],
                    "value": record["value"],
                    "headers": dlq_headers,
                    "replayable": index == 5,
                }
            )
            dead_lettered += 1
            committed += 1
            continue
        event_id = record["headers"]["eventId"]
        if event_id not in seen_event_ids:
            seen_event_ids.add(event_id)
            ingested += 1
        committed += 1
    cycle1_committed = committed
    cycle1_ingested = ingested
    cycle1_dlq = dead_lettered
    cycle1_lag = record_count - committed
    # Second poll cycle resumes after the transient seek.
    while committed < len(records):
        record = records[committed]
        event_id = record["headers"]["eventId"]
        if event_id not in seen_event_ids:
            seen_event_ids.add(event_id)
            ingested += 1
        committed += 1
    cycle2_committed = committed
    cycle2_ingested = ingested
    cycle2_lag = record_count - committed
    # Replay one fixed DLQ record into the source topic.
    replay_appended = 0
    remaining_dlq = len(dlq_messages)
    for message in dlq_messages:
        if not message["replayable"]:
            continue
        replayed = {
            "index": len(records),
            "key": message["key"],
            "value": json.dumps(
                {
                    "eventId": message["headers"]["eventId"],
                    "eventType": "orders.order.placed.v1",
                    "payload": {"index": 5, "replayed": True},
                }
            ),
            "headers": {
                "eventId": message["headers"]["eventId"],
                "eventType": message["headers"]["eventType"],
                "correlationId": message["headers"]["correlationId"],
            },
        }
        records.append(replayed)
        replay_appended += 1
        remaining_dlq -= 1
    while committed < len(records):
        record = records[committed]
        event_id = record["headers"]["eventId"]
        if event_id not in seen_event_ids:
            seen_event_ids.add(event_id)
            ingested += 1
        committed += 1
    final_lag = len(records) - committed
    header_ok = all(
        "dlq-error" in message["headers"]
        and message["headers"]["dlq-source-topic"] == topic
        and "dlq-source-offset" in message["headers"]
        and "eventId" in message["headers"]
        and "eventType" in message["headers"]
        and "correlationId" in message["headers"]
        for message in dlq_messages
    )
    checks = [
        _check(
            "cycle1_committed",
            cycle1_committed == 6,
            f"committed={cycle1_committed}",
        ),
        _check("cycle1_lag", cycle1_lag == 2, f"lag={cycle1_lag}"),
        _check("cycle1_dlq", cycle1_dlq == 2, f"dlq={cycle1_dlq}"),
        _check(
            "cycle1_ingested",
            cycle1_ingested == 4,
            f"ingested={cycle1_ingested}",
        ),
        _check(
            "transient_seek",
            seek_offset == 6 and transient_failed_once,
            f"seek_offset={seek_offset}",
        ),
        _check(
            "dlq_headers_complete",
            header_ok,
            f"dlq_headers={[sorted(message['headers']) for message in dlq_messages]}",
        ),
        _check(
            "dlq_original_headers_copied",
            all(
                message["headers"].get("correlationId")
                == f"corr-dlq-{int(message['headers']['dlq-source-offset']):02d}"
                for message in dlq_messages
            ),
            "correlationId copied from source record",
        ),
        _check(
            "cycle2_committed_lag",
            cycle2_committed == 8 and cycle2_lag == 0,
            f"committed={cycle2_committed} lag={cycle2_lag}",
        ),
        _check(
            "cycle2_ingested",
            cycle2_ingested == 6,
            f"ingested={cycle2_ingested}",
        ),
        _check(
            "replay_appended",
            replay_appended == 1,
            f"replay_appended={replay_appended}",
        ),
        _check(
            "replay_ingested",
            ingested == 7 and final_lag == 0,
            f"ingested={ingested} final_lag={final_lag}",
        ),
        _check(
            "dlq_remaining",
            remaining_dlq == 1,
            f"remaining_dlq={remaining_dlq} (malformed JSON quarantined)",
        ),
    ]
    return _result(
        "dlq_replay",
        checks,
        {
            "records": record_count,
            "cycle1_committed": cycle1_committed,
            "cycle1_lag": cycle1_lag,
            "cycle1_ingested": cycle1_ingested,
            "cycle1_dlq": cycle1_dlq,
            "seek_offset": seek_offset,
            "cycle2_committed": cycle2_committed,
            "cycle2_lag": cycle2_lag,
            "cycle2_ingested": cycle2_ingested,
            "replay_appended": replay_appended,
            "final_committed": committed,
            "final_lag": final_lag,
            "final_ingested": ingested,
            "remaining_dlq": remaining_dlq,
            "dlq_topic_plan": dlq_topic,
            "dlq_headers_sample": sorted(dlq_messages[0]["headers"]) if dlq_messages else [],
        },
    )


def scenario_cli_plan(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    config = load_scenarios(package_root)["scenarios"]["cli_plan"]
    plan = build_cli_plan(package_root)
    errors = validate_cli_plan(plan, package_root)
    counts = plan["counts"]
    checks = [
        _check(
            "topic_commands",
            counts["topicsCreated"] == config["expectedTopicCommands"] == 11,
            f"topics={counts['topicsCreated']}",
        ),
        _check(
            "subject_commands",
            counts["subjectsRegistered"] == config["expectedSubjectCommands"] == 21,
            f"subjects={counts['subjectsRegistered']}",
        ),
        _check(
            "consumer_groups",
            counts["consumerGroupsDescribed"] == 3,
            f"groups={counts['consumerGroupsDescribed']}",
        ),
        _check(
            "acl_templates",
            counts["aclTemplates"] == 2,
            f"acl_templates={counts['aclTemplates']}",
        ),
        _check("not_executed", plan["executed"] is False and plan["localBrokerExecuted"] is False, "plan only"),
        _check(
            "cloud_not_executed",
            plan["cloudActions"] == "NOT EXECUTED",
            f"cloudActions={plan['cloudActions']}",
        ),
        _check(
            "console_navigation",
            plan["consoleNavigationPath"]
            == "Environments → Cluster → Topics → Messages → Schema → Consumers → ACLs → Connectors",
            plan["consoleNavigationPath"],
        ),
        _check(
            "local_loopback_only",
            all(
                ("kafka:29092" in item["localCommand"])
                or ("localhost" in item["localCommand"])
                or ("127.0.0.1" in item["localCommand"])
                for item in plan["topicCreatePlan"]
            )
            and all(
                "127.0.0.1:18085" in item["localCommand"]
                for item in plan["subjectRegisterPlan"]
            ),
            "local plan targets in-container compose broker (kafka:29092) or loopback broker/registry only",
        ),
        _check(
            "cloud_commands_plan_only",
            all(
                "REPLACE_WITH_" in item
                for item in plan["cloudPrerequisitesPlanOnly"]
                if " use " in item
            )
            and all(
                "REPLACE_WITH_" in item for item in plan["cloudAclCommandsPlanOnly"]
            )
            and len(plan["cloudTopicCommandsPlanOnly"]) == 11
            and len(plan["cloudSubjectCommandsPlanOnly"]) == 21,
            "approval-gated cloud commands are plan-only templates with placeholders",
        ),
        _check(
            "plan_validation",
            not errors,
            f"validation_errors={errors}",
        ),
    ]
    return _result(
        "cli_plan",
        checks,
        {
            "counts": counts,
            "executed": plan["executed"],
            "localBrokerExecuted": plan["localBrokerExecuted"],
            "cloud_actions": plan["cloudActions"],
            "console_navigation": plan["consoleNavigationPath"],
            "validation_errors": errors,
            "cloud_topic_commands": len(plan["cloudTopicCommandsPlanOnly"]),
            "cloud_subject_commands": len(plan["cloudSubjectCommandsPlanOnly"]),
        },
    )


SCENARIOS = [
    ("catalog_integrity", scenario_catalog_integrity),
    ("sample_event_validation", scenario_sample_event_validation),
    ("schema_evolution", scenario_schema_evolution),
    ("partition_ordering", scenario_partition_ordering),
    ("consumer_rebalance", scenario_consumer_rebalance),
    ("offset_lag_replay", scenario_offset_lag_replay),
    ("outbox_relay_retry", scenario_outbox_relay_retry),
    ("compaction_tombstone", scenario_compaction_tombstone),
    ("dlq_replay", scenario_dlq_replay),
    ("cli_plan", scenario_cli_plan),
]


def run_all_scenarios(package_root: Path = PACKAGE_ROOT) -> dict[str, Any]:
    results = []
    for name, function in SCENARIOS:
        results.append(function(package_root))
    passed = sum(1 for item in results if item["passed"])
    return {
        "reference": "61",
        "local_only": True,
        "cloud_actions": "NOT EXECUTED",
        "kafka_broker_executed": "NOT EXECUTED",
        "schema_registry_executed": "NOT EXECUTED",
        "confluent_cloud_executed": "NOT EXECUTED",
        "docker_executed": "NOT EXECUTED",
        "scenario_count": len(results),
        "scenarios_passed": passed,
        "checks_total": sum(len(item["checks"]) for item in results),
        "checks_passed": sum(
            1 for item in results for check in item["checks"] if check["passed"]
        ),
        "overall_passed": passed == len(results),
        "scenarios": results,
    }
