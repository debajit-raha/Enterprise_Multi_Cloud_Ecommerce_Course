#!/usr/bin/env python3
"""Offline unit and scenario tests for the reference 61 streaming lab."""

from __future__ import annotations

import copy
import json
import sys
import unittest
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PACKAGE_ROOT / "src"))

from streaming_lab.catalog import (
    PACKAGE_ROOT as CATALOG_PACKAGE_ROOT,
    asyncapi_channel_names,
    catalog_checks,
    dlq_topics,
    event_topics,
    load_catalog,
    load_checklist,
    load_comparison,
    load_evolution_cases,
    load_scenarios,
    load_subjects,
    subject_entries,
    topic_map,
    validate_sample_events,
)
from streaming_lab.cli_plan import build_cli_plan, validate_cli_plan
from streaming_lab.comparison import evaluate_comparison
from streaming_lab.partitions import (
    assign_range,
    assignment_summary,
    murmur2,
    partition_for,
    verify_assignment,
)
from streaming_lab.pipeline import (
    EventLog,
    OutboxRow,
    compact_snapshot,
    simulate_outbox_relay,
    total_lag,
)
from streaming_lab.repo_audit import RECORDED_GAPS, run_audit
from streaming_lab.scenarios import (
    SCENARIOS,
    _evolution_base,
    _evolution_candidate,
    run_all_scenarios,
    scenario_dlq_replay,
    scenario_offset_lag_replay,
    scenario_outbox_relay_retry,
)
from streaming_lab.schema_tools import (
    InMemorySchemaRegistry,
    IncompatibleSchemaError,
    check_backward_compatibility,
    validate_instance,
)


class SchemaValidationTests(unittest.TestCase):
    def test_valid_instance_passes(self) -> None:
        schema = {
            "type": "object",
            "additionalProperties": False,
            "required": ["id", "amount", "status", "createdAt"],
            "properties": {
                "id": {"type": "string", "format": "uuid"},
                "amount": {"type": "number", "minimum": 0},
                "status": {"type": "string", "enum": ["NEW", "PAID"]},
                "createdAt": {"type": "string", "format": "date-time"},
                "note": {"type": ["string", "null"]},
            },
        }
        instance = {
            "id": "11111111-1111-4111-8111-111111111111",
            "amount": 10.5,
            "status": "NEW",
            "createdAt": "2026-12-20T10:00:00Z",
            "note": None,
        }
        self.assertEqual(validate_instance(instance, schema), [])

    def test_missing_required_and_bad_formats_fail(self) -> None:
        schema = {
            "type": "object",
            "required": ["id", "createdAt"],
            "properties": {
                "id": {"type": "string", "format": "uuid"},
                "createdAt": {"type": "string", "format": "date-time"},
            },
        }
        errors = validate_instance({"id": "not-a-uuid", "createdAt": "2026-12-20"}, schema)
        self.assertTrue(any("uuid" in error for error in errors))
        self.assertTrue(any("date-time" in error for error in errors))
        errors = validate_instance({}, schema)
        self.assertEqual(len([error for error in errors if "missing" in error]), 2)

    def test_additional_properties_false_rejects_extra(self) -> None:
        schema = {
            "type": "object",
            "additionalProperties": False,
            "properties": {"id": {"type": "string"}},
        }
        errors = validate_instance({"id": "x", "extra": 1}, schema)
        self.assertTrue(any("unexpected additional property extra" in error for error in errors))

    def test_nested_array_and_const_validation(self) -> None:
        schema = {
            "type": "object",
            "required": ["kind", "lines"],
            "properties": {
                "kind": {"const": "Order"},
                "lines": {
                    "type": "array",
                    "minItems": 1,
                    "items": {
                        "type": "object",
                        "required": ["quantity"],
                        "properties": {"quantity": {"type": "integer", "minimum": 1}},
                    },
                },
            },
        }
        self.assertEqual(
            validate_instance({"kind": "Order", "lines": [{"quantity": 2}]}, schema), []
        )
        errors = validate_instance({"kind": "Other", "lines": []}, schema)
        self.assertTrue(any("const" in error for error in errors))
        self.assertTrue(any("expected at least 1 items" in error for error in errors))


class SchemaCompatibilityTests(unittest.TestCase):
    def setUp(self) -> None:
        self.base = _evolution_base()
        self.cases = load_evolution_cases()

    def test_declared_compatible_cases_are_compatible(self) -> None:
        for case in self.cases["cases"]:
            if case["expected"] != "COMPATIBLE":
                continue
            candidate = _evolution_candidate(case["name"], self.base)
            result = check_backward_compatibility(self.base, candidate)
            self.assertTrue(result.compatible, (case["name"], result.reasons))

    def test_declared_breaking_cases_are_rejected(self) -> None:
        for case in self.cases["cases"]:
            if case["expected"] != "BREAKING":
                continue
            candidate = _evolution_candidate(case["name"], self.base)
            result = check_backward_compatibility(self.base, candidate)
            self.assertFalse(result.compatible, case["name"])
            self.assertTrue(result.reasons, case["name"])

    def test_registry_enforces_backward_transitive(self) -> None:
        registry = InMemorySchemaRegistry("BACKWARD_TRANSITIVE")
        additive = _evolution_candidate("additive_optional_field", self.base)
        self.assertEqual(registry.register("s-value", self.base), 1)
        self.assertEqual(registry.register("s-value", additive), 2)
        breaking = _evolution_candidate("add_required_field", additive)
        with self.assertRaises(IncompatibleSchemaError) as context:
            registry.register("s-value", breaking)
        self.assertEqual(registry.versions("s-value"), 2)
        self.assertTrue(any("adds required" in reason for reason in context.exception.reasons))

    def test_unsupported_compatibility_policy_rejected(self) -> None:
        with self.assertRaises(ValueError):
            InMemorySchemaRegistry("FORWARD")


class PartitionAndLogTests(unittest.TestCase):
    def test_murmur2_is_deterministic_signed_int(self) -> None:
        first = murmur2(b"ord-1001")
        second = murmur2(b"ord-1001")
        self.assertEqual(first, second)
        self.assertGreaterEqual(first, -(2**31))
        self.assertLess(first, 2**31)
        self.assertNotEqual(murmur2(b""), murmur2(b"a"))

    def test_partition_for_is_stable_and_bounded(self) -> None:
        keys = [f"ord-{index}" for index in range(120)] + ["SKU-KEYBOARD-01", "resv_2001"]
        for key in keys:
            for partitions in (1, 3, 6, 12, 24):
                partition = partition_for(key, partitions)
                self.assertGreaterEqual(partition, 0)
                self.assertLess(partition, partitions)
                self.assertEqual(partition, partition_for(key, partitions))

    def test_range_assignor_balances_and_covers(self) -> None:
        for members in (2, 3, 4, 6):
            names = [f"consumer-{index}" for index in range(members)]
            assignment = assign_range(range(12), names)
            self.assertEqual(verify_assignment(assignment, 12), [])
            self.assertEqual(set(assignment_summary(assignment).values()), {12 // members})
            flat = sorted(part for parts in assignment.values() for part in parts)
            self.assertEqual(flat, list(range(12)))

    def test_verify_assignment_detects_gap_and_imbalance(self) -> None:
        errors = verify_assignment({"a": [0, 1, 2], "b": [3]}, 5)
        self.assertTrue(any("does not cover" in error for error in errors))
        self.assertTrue(any("imbalanced" in error for error in errors))

    def test_event_log_offsets_fetch_and_lag(self) -> None:
        log = EventLog()
        log.ensure_topic("ecom.orders.v1", 4)
        records = [
            log.append("ecom.orders.v1", "ord-1", json.dumps({"n": index}))
            for index in range(3)
        ]
        self.assertEqual([record.offset for record in records], [0, 1, 2])
        self.assertEqual(len({record.partition for record in records}), 1)
        fetched = log.fetch("ecom.orders.v1", records[0].partition, 0, 2)
        self.assertEqual([record.offset for record in fetched], [0, 1])
        self.assertEqual(log.total_records("ecom.orders.v1"), 3)
        end_offsets = log.end_offsets("ecom.orders.v1")
        self.assertEqual(total_lag(end_offsets, {}), 3)
        self.assertEqual(total_lag(end_offsets, end_offsets), 0)


class OutboxAndCompactionTests(unittest.TestCase):
    def test_outbox_relay_retries_and_dedupes(self) -> None:
        log = EventLog()
        rows = [
            OutboxRow(
                row_id=index,
                event_id=f"evt-{index}",
                topic="ecom.orders.v1",
                key=f"ord-{index}",
                value=json.dumps({"row": index}),
            )
            for index in range(1, 5)
        ]
        metrics = simulate_outbox_relay(
            log,
            rows,
            transient_failures={1: 2},
            crash_after_ack_rows={2},
            permanent_fail_rows={4},
            batch_size=50,
            max_attempts=10,
            topic_partitions={"ecom.orders.v1": 12},
        )
        self.assertEqual(metrics["published_rows"], 3)
        self.assertEqual(metrics["dead_letter_rows"], 1)
        self.assertEqual(metrics["dead_letter_row_ids"], [4])
        self.assertEqual(metrics["duplicate_events"], 1)
        self.assertEqual(metrics["row_attempts"][1], 3)
        self.assertEqual(metrics["row_attempts"][2], 2)
        self.assertEqual(metrics["row_attempts"][4], 10)
        self.assertEqual(metrics["broker_records"], 4)
        self.assertEqual(metrics["unique_published_events"], 3)
        self.assertIsNone(metrics["row_last_error"].get(1))
        self.assertNotIn(3, metrics["row_last_error"])
        self.assertEqual(rows[0].published, True)
        self.assertEqual(rows[3].published, False)

    def test_compaction_keeps_latest_and_removes_tombstone(self) -> None:
        log = EventLog()
        log.ensure_topic("lab.compacted.v1", 2)
        log.append("lab.compacted.v1", "k1", "v1")
        log.append("lab.compacted.v1", "k1", "v2")
        log.append("lab.compacted.v1", "k2", "a1")
        log.append("lab.compacted.v1", "k2", "", tombstone=True)
        log.append("lab.compacted.v1", "k3", "z1")
        snapshot = compact_snapshot(log.records("lab.compacted.v1"))
        self.assertEqual(snapshot["tombstones"], ["k2"])
        self.assertEqual(snapshot["latest_by_key"]["k1"].value, "v2")
        self.assertEqual(
            sorted(record.key for record in snapshot["compacted"]), ["k1", "k3"]
        )
        self.assertEqual(log.total_records("lab.compacted.v1"), 5)


class CatalogAndScenarioTests(unittest.TestCase):
    def test_catalog_integrity_checks_all_pass(self) -> None:
        checks = catalog_checks()
        self.assertEqual(len(checks), 20)
        failures = [item for item in checks if not item.passed]
        self.assertEqual(failures, [])

    def test_catalog_shape_matches_repository_contracts(self) -> None:
        catalog = load_catalog()
        topics = topic_map(catalog)
        self.assertEqual(len(topics), 11)
        self.assertEqual(len(event_topics(catalog)), 8)
        self.assertEqual(len(dlq_topics(catalog)), 3)
        subjects = subject_entries(load_subjects())
        self.assertEqual(len(subjects), 21)
        self.assertEqual(set(asyncapi_channel_names()), set(event_topics(catalog)))
        for name, topic in topics.items():
            self.assertEqual(topic["local"]["replicationFactor"], 1)
            self.assertEqual(topic["productionProposal"]["replicationFactor"], 3)
            self.assertEqual(topic["productionProposal"]["minInsyncReplicas"], 2)
            self.assertEqual(topic["cleanupPolicy"], "delete")
            if topic["kind"] == "event":
                self.assertTrue(topic["partitions"] > 0)
                self.assertTrue(topic["retentionMs"] > 0)
            self.assertNotIn(name, subjects)

    def test_sample_events_validate_against_actual_schemas(self) -> None:
        report = validate_sample_events()
        self.assertEqual(report["events"], 21)
        self.assertEqual(report["validated"], 21)
        self.assertEqual(report["subjects"], 21)
        self.assertEqual(report["errors"], [])
        self.assertEqual(report["pii_hits"], [])

    def test_all_scenarios_pass(self) -> None:
        evidence = run_all_scenarios()
        self.assertTrue(evidence["overall_passed"])
        self.assertEqual(evidence["scenario_count"], 10)
        self.assertEqual(evidence["scenarios_passed"], 10)
        self.assertTrue(all(item["passed"] for item in evidence["scenarios"]))
        self.assertEqual(evidence["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(evidence["kafka_broker_executed"], "NOT EXECUTED")
        self.assertEqual(evidence["schema_registry_executed"], "NOT EXECUTED")

    def test_scenario_registry_matches_config(self) -> None:
        config = load_scenarios()
        self.assertEqual(
            [name for name, _ in SCENARIOS], list(config["scenarios"].keys())
        )

    def test_offset_lag_replay_details(self) -> None:
        result = scenario_offset_lag_replay()
        details = result["details"]
        self.assertTrue(result["passed"])
        self.assertEqual(details["produced"], 600)
        self.assertEqual(details["attempts"], 200)
        self.assertEqual(details["unique_delivered"], 197)
        self.assertEqual(details["committed_after_eight_cycles"], 197)
        self.assertEqual(details["lag_after_eight_cycles"], 403)
        self.assertEqual(details["ingested"], 195)
        self.assertEqual(details["duplicates_ignored"], 3)
        self.assertEqual(details["poison_dead_lettered"], 2)
        self.assertEqual(details["replay_lag"], 0)
        self.assertEqual(details["replay_total_unique"], 600)

    def test_outbox_relay_details(self) -> None:
        result = scenario_outbox_relay_retry()
        details = result["details"]
        self.assertTrue(result["passed"])
        self.assertEqual(details["rows_total"], 12)
        self.assertEqual(details["published_rows"], 11)
        self.assertEqual(details["dead_letter_rows"], 1)
        self.assertEqual(details["duplicate_events"], 2)
        self.assertEqual(details["duplicate_event_ids"], ["evt-row-04", "evt-row-05"])
        self.assertEqual(details["broker_records"], 13)
        self.assertEqual(details["unique_published_events"], 11)
        self.assertEqual(details["cycles"], 10)
        self.assertEqual(details["total_attempts"], 29)

    def test_dlq_replay_details(self) -> None:
        result = scenario_dlq_replay()
        details = result["details"]
        self.assertTrue(result["passed"])
        self.assertEqual(details["cycle1_committed"], 6)
        self.assertEqual(details["cycle1_lag"], 2)
        self.assertEqual(details["cycle1_dlq"], 2)
        self.assertEqual(details["seek_offset"], 6)
        self.assertEqual(details["cycle2_lag"], 0)
        self.assertEqual(details["replay_appended"], 1)
        self.assertEqual(details["remaining_dlq"], 1)
        self.assertIn("dlq-error", details["dlq_headers_sample"])
        self.assertIn("dlq-source-offset", details["dlq_headers_sample"])

    def test_checklist_cloud_items_never_executed(self) -> None:
        checklist = load_checklist()
        items = [item for area in checklist["areas"] for item in area["items"]]
        self.assertEqual(len(items), 16)
        self.assertEqual(len(checklist["areas"]), 10)
        self.assertEqual([item["id"] for item in items][0], "S61-01")
        self.assertEqual([item["id"] for item in items][-1], "S61-16")
        self.assertTrue(all("NOT EXECUTED" in item["cloudEvidence"] for item in items))
        self.assertEqual(checklist["cloudActions"], "NOT EXECUTED")


class CliPlanAuditAndComparisonTests(unittest.TestCase):
    def test_cli_plan_is_loopback_only_and_not_executed(self) -> None:
        plan = build_cli_plan()
        self.assertEqual(validate_cli_plan(plan), [])
        self.assertFalse(plan["executed"])
        self.assertFalse(plan["localBrokerExecuted"])
        self.assertEqual(plan["cloudActions"], "NOT EXECUTED")
        self.assertEqual(plan["counts"]["topicsCreated"], 11)
        self.assertEqual(plan["counts"]["subjectsRegistered"], 21)
        self.assertEqual(plan["counts"]["consumerGroupsDescribed"], 3)
        self.assertEqual(plan["counts"]["aclTemplates"], 2)
        self.assertEqual(
            plan["consoleNavigationPath"],
            "Environments → Cluster → Topics → Messages → Schema → Consumers → ACLs → Connectors",
        )
        self.assertTrue(
            all("--dry-run" in group["resetDryRun"] for group in plan["consumerGroupPlan"])
        )
        self.assertTrue(
            all("kafka:29092" in item["localCommand"] for item in plan["topicCreatePlan"])
        )
        self.assertTrue(
            all("localhost:9092" not in item["localCommand"] for item in plan["topicCreatePlan"])
        )

    def test_cli_plan_detects_tampering(self) -> None:
        plan = build_cli_plan()
        tampered = copy.deepcopy(plan)
        tampered["cloudActions"] = "EXECUTED"
        tampered["topicCreatePlan"][0]["localCommand"] += " --partitions 99"
        tampered["consumerGroupPlan"][0]["resetDryRun"] = "kafka-consumer-groups --execute"
        errors = validate_cli_plan(tampered)
        self.assertTrue(any("cloudActions" in error for error in errors))
        self.assertTrue(any("dry-run" in error or "execute" in error for error in errors))

        bad_local = copy.deepcopy(plan)
        bad_local["subjectRegisterPlan"][0]["localCommand"] = "curl http://example.com"
        self.assertTrue(
            any("loopback" in error for error in validate_cli_plan(bad_local))
        )

    def test_comparison_scoring_and_warnings(self) -> None:
        result = evaluate_comparison()
        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["platform_count"], 9)
        self.assertEqual(result["cloud_actions"], "NOT EXECUTED")
        self.assertFalse(result["benchmark_claim"])
        self.assertFalse(result["price_claim"])
        self.assertAlmostEqual(sum(result["weights"].values()), 1.0)
        self.assertGreaterEqual(len(result["non_equivalence_warnings"]), 5)
        self.assertIn("apache-kafka", result["kafka_api_compatible_platforms"])
        self.assertIn("confluent-cloud", result["kafka_api_compatible_platforms"])
        self.assertNotIn("aws-sqs-sns", result["kafka_api_compatible_platforms"])
        for item in result["ranked"]:
            self.assertGreaterEqual(item["weighted_score"], 1.0)
            self.assertLessEqual(item["weighted_score"], 5.0)
        self.assertEqual(result["ranked"][0]["id"], "confluent-cloud")
        self.assertEqual(result["ranked"][-1]["id"], "aws-sqs-sns")

    def test_repo_audit_passes_with_recorded_gaps(self) -> None:
        report = run_audit()
        self.assertTrue(report["passed"])
        self.assertEqual(report["checks_total"], 52)
        self.assertEqual(report["checks_passed"], 52)
        self.assertEqual(report["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(report["kafka_broker_executed"], "NOT EXECUTED")
        self.assertEqual(report["schema_registry_executed"], "NOT EXECUTED")
        self.assertEqual(report["docker_executed"], "NOT EXECUTED")
        self.assertEqual(report["recorded_gaps"], RECORDED_GAPS)
        gap_ids = {gap["id"] for gap in report["recorded_gaps"]}
        self.assertEqual(len(gap_ids), 10)
        for expected in (
            "GAP-TOPIC-IAC",
            "GAP-ACL-IAC",
            "GAP-REPLICATION",
            "GAP-AUTO-CREATE",
            "GAP-RETENTION",
            "GAP-ANALYTICS-DLQ",
            "GAP-DLQ-SCHEMA",
            "GAP-DLQ-NAMING",
            "GAP-EXACTLY-ONCE",
            "GAP-COMPOSE-HEALTHCHECK",
        ):
            self.assertIn(expected, gap_ids)
        self.assertTrue(
            all(
                gap["status"] in {"RECORDED - NOT FIXED", "NOT EXECUTED"}
                for gap in report["recorded_gaps"]
            )
        )

    def test_comparison_config_weights_are_qualitative_only(self) -> None:
        config = load_comparison()
        self.assertIn("not", config["scope"].lower())
        self.assertGreaterEqual(len(config["decisionGuide"]), 4)
        for platform in config["platforms"]:
            self.assertTrue(platform["pros"])
            self.assertTrue(platform["cons"])
            self.assertTrue(platform["impact"])


if __name__ == "__main__":
    unittest.main()
