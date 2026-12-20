#!/usr/bin/env python3
"""Offline/unit and real 127.0.0.1 loopback tests for reference 60.

No AWS API, WAF, API Gateway, ECS, RDS, DynamoDB, Kafka broker or external
network is used. Integration tests start disposable loopback servers on
ephemeral 127.0.0.1 ports and check real HTTP statuses, headers, timings and
thread-bounded behavior.
"""

from __future__ import annotations

import json
import random
import sys
import threading
import time
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from system_design_lab.autoscaling import simulate_autoscaling
from system_design_lab.capacity import (
    calculate_dynamodb_capacity,
    calculate_kafka_lag_plan,
    calculate_rds_pool_budget,
)
from system_design_lab.lab_server import BackendServer, GatewayConfig, GatewayServer
from system_design_lab.primitives import (
    Bulkhead,
    CircuitBreaker,
    TokenBucket,
    full_jitter_delay,
    percentile,
)
from system_design_lab.scenarios import run_all_scenarios
from system_design_lab.topology import run_topology_review


def load_json(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


class FakeClock:
    def __init__(self, start: float = 100.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class TokenBucketTests(unittest.TestCase):
    def test_capacity_exhaustion_and_refill_with_retry_after(self) -> None:
        clock = FakeClock()
        bucket = TokenBucket(
            capacity=3,
            refill_per_second=0.5,
            retry_after_seconds=2,
            clock=clock,
        )
        self.assertEqual([bucket.try_acquire() for _ in range(3)], [(True, 0)] * 3)
        self.assertEqual(bucket.try_acquire(), (False, 2))
        clock.advance(1.0)
        self.assertAlmostEqual(bucket.available_tokens(), 0.5)
        self.assertEqual(bucket.try_acquire(), (False, 2))
        clock.advance(1.0)
        self.assertEqual(bucket.try_acquire(), (True, 0))
        self.assertEqual(bucket.try_acquire(), (False, 2))

    def test_invalid_capacity(self) -> None:
        with self.assertRaises(ValueError):
            TokenBucket(capacity=0, refill_per_second=0.0)


class JitterTests(unittest.TestCase):
    def test_full_jitter_is_bounded_exponential_cap(self) -> None:
        rng = random.Random(6002)
        for attempt in (1, 2, 3, 4, 10):
            cap = min(120.0, 15.0 * (2 ** (attempt - 1)))
            samples = [
                full_jitter_delay(15.0, 120.0, attempt, rng) for _ in range(50)
            ]
            self.assertTrue(all(0.0 <= value <= cap for value in samples))
        self.assertNotEqual(
            {round(full_jitter_delay(15.0, 120.0, 3, rng), 6) for _ in range(20)},
            {15.0 * 4},
        )
        self.assertEqual(full_jitter_delay(0.0, 120.0, 1, rng), 0.0)
        with self.assertRaises(ValueError):
            full_jitter_delay(-1.0, 10.0, 1, rng)


class CircuitBreakerTests(unittest.TestCase):
    def test_open_half_open_probe_and_recovery(self) -> None:
        clock = FakeClock()
        breaker = CircuitBreaker(
            failure_threshold=3,
            open_ms=120,
            half_open_max_calls=1,
            clock=clock,
        )
        self.assertTrue(breaker.allow())
        breaker.on_failure()
        breaker.on_failure()
        self.assertEqual(breaker.snapshot()["state"], "CLOSED")
        breaker.on_failure()
        self.assertEqual(breaker.snapshot()["state"], "OPEN")
        self.assertFalse(breaker.allow())
        clock.advance(0.12)
        self.assertEqual(breaker.snapshot()["state"], "HALF_OPEN")
        self.assertTrue(breaker.allow())
        self.assertFalse(breaker.allow())
        breaker.on_success()
        self.assertEqual(breaker.snapshot()["state"], "CLOSED")
        self.assertEqual(breaker.snapshot()["failures"], 0)

    def test_half_open_failure_reopens_for_full_window(self) -> None:
        clock = FakeClock()
        breaker = CircuitBreaker(2, 100, 1, clock=clock)
        breaker.on_failure()
        breaker.on_failure()
        clock.advance(0.2)
        self.assertTrue(breaker.allow())
        breaker.on_failure()
        snapshot = breaker.snapshot()
        self.assertEqual(snapshot["state"], "OPEN")
        self.assertFalse(breaker.allow())
        clock.advance(0.05)
        self.assertFalse(breaker.allow())
        clock.advance(0.05)
        self.assertTrue(breaker.allow())


class BulkheadTests(unittest.TestCase):
    def test_bulkhead_bounds_concurrency_and_queue_backlog(self) -> None:
        bulkhead = Bulkhead(max_concurrent=2, max_queue=2, queue_timeout_ms=250)
        admitted, _ = bulkhead.try_acquire()
        admitted_2, _ = bulkhead.try_acquire()
        self.assertTrue(admitted and admitted_2)
        release = threading.Event()

        def release_soon() -> None:
            time.sleep(0.03)
            release.set()
            bulkhead.release()
            bulkhead.release()

        releaser = threading.Thread(target=release_soon)
        releaser.start()
        results: list[tuple[bool, float]] = []

        def worker() -> None:
            results.append(bulkhead.try_acquire())

        workers = [threading.Thread(target=worker) for _ in range(4)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(timeout=2.0)
        releaser.join(timeout=2.0)

        rejected = [item for item in results if not item[0]]
        accepted = [item for item in results if item[0]]
        self.assertEqual(len(rejected), 2)
        self.assertEqual(len(accepted), 2)
        self.assertTrue(all(item[1] < 250.0 for item in rejected))

    def test_bulkhead_rejects_fast_without_queue(self) -> None:
        bulkhead = Bulkhead(max_concurrent=1, max_queue=0, queue_timeout_ms=0)
        self.assertTrue(bulkhead.try_acquire()[0])
        allowed, waited_ms = bulkhead.try_acquire()
        self.assertFalse(allowed)
        self.assertLess(waited_ms, 50.0)
        metrics = bulkhead.metrics()
        self.assertEqual(metrics["rejected"], 1)
        self.assertEqual(metrics["admitted"], 1)


class PercentileTests(unittest.TestCase):
    def test_nearest_rank_percentile(self) -> None:
        values = [1.0, 2.0, 3.0, 4.0, 100.0]
        self.assertEqual(percentile(values, 50), 3.0)
        self.assertEqual(percentile(values, 99), 100.0)
        self.assertEqual(percentile(values, 0), 1.0)
        with self.assertRaises(ValueError):
            percentile([], 50)
        with self.assertRaises(ValueError):
            percentile(values, 101)


class AutoscalingSimulationTests(unittest.TestCase):
    def test_fixture_simulation_scales_out_and_safely_back_in(self) -> None:
        policy = load_json("config/resilience-policy.json")
        load_config = load_json("config/load_scenarios.json")
        result = simulate_autoscaling(
            policy["local_lab"]["autoscaling_sim"],
            load_config["scenarios"]["autoscaling_policy_simulation"]["samples"],
        )
        self.assertTrue(result["simulation_only"])
        self.assertEqual(result["aws_autoscaling_executed"], "NOT EXECUTED")
        self.assertTrue(result["within_bounds"])
        self.assertEqual(result["final_desired"], 1)
        self.assertEqual(result["scale_out_events"], 3)
        self.assertEqual(result["scale_in_events"], 3)
        self.assertGreaterEqual(result["blocked_scale_in_in_flight"], 1)
        self.assertGreaterEqual(result["scale_in_cooldown_blocks"], 1)
        start = result["events"][0]
        self.assertEqual((start["t_ms"], start["action"]), (0, "none"))
        self.assertEqual(start["reason"], "at_min_capacity")
        self.assertIn("scale_in_blocked_in_flight", {item["reason"] for item in result["events"]})
        for event in result["events"]:
            self.assertLessEqual(event["desired_after"], 4)
            self.assertGreaterEqual(event["desired_after"], 1)

    def test_step_policy_adds_two_when_alb_threshold_exceeded(self) -> None:
        policy = {
            "min_capacity": 1,
            "max_capacity": 6,
            "cpu_target": 60,
            "cpu_scale_in_floor": 25,
            "alb_request_step_threshold": 50,
            "step_out_adjustment": 2,
            "step_in_adjustment": -1,
            "scale_out_cooldown_ms": 50,
            "scale_in_cooldown_ms": 150,
        }
        samples = [
            {"t": 0.0, "cpu": 10, "req_per_target": 5, "in_flight": 0},
            {"t": 1.0, "cpu": 80, "req_per_target": 80, "in_flight": 1},
            {"t": 1.02, "cpu": 80, "req_per_target": 80, "in_flight": 1},
            {"t": 1.1, "cpu": 80, "req_per_target": 80, "in_flight": 1},
        ]
        result = simulate_autoscaling(policy, samples)
        self.assertEqual(result["final_desired"], 5)
        self.assertEqual(result["events"][1]["action"], "scale_out_step")
        self.assertEqual(result["events"][1]["desired_after"], 3)
        self.assertEqual(result["events"][2]["reason"], "scale_out_cooldown")
        self.assertEqual(result["events"][3]["desired_after"], 5)

    def test_invalid_bounds_and_step_rejected(self) -> None:
        base = {
            "min_capacity": 2,
            "max_capacity": 1,
            "cpu_target": 60,
            "cpu_scale_in_floor": 25,
            "alb_request_step_threshold": 50,
            "step_out_adjustment": 2,
            "step_in_adjustment": -1,
            "scale_out_cooldown_ms": 50,
            "scale_in_cooldown_ms": 150,
        }
        with self.assertRaises(ValueError):
            simulate_autoscaling(base, [])
        with self.assertRaises(ValueError):
            simulate_autoscaling({**base, "max_capacity": 4, "step_in_adjustment": 0}, [])


class CapacityCalculatorTests(unittest.TestCase):
    def test_rds_assumption_budget_flags_configured_pool_above_budget(self) -> None:
        plan = calculate_rds_pool_budget(
            max_connections=100,
            reserved_admin_connections=5,
            safety_margin_ratio=0.2,
            service_count=8,
            per_service_min_idle=2,
            configured_hikari_max_pool=10,
        )
        self.assertEqual(plan.usable_connections, 95)
        self.assertEqual(plan.per_service_max_pool, 9)
        self.assertTrue(plan.feasible)
        self.assertFalse(plan.configured_within_budget)
        self.assertTrue(any("exceeds" in warning for warning in plan.warnings))
        self.assertIn("not an RDS", plan.note)

    def test_rds_invalid_and_infeasible_inputs(self) -> None:
        with self.assertRaises(ValueError):
            calculate_rds_pool_budget(
                max_connections=100,
                reserved_admin_connections=100,
                safety_margin_ratio=0.2,
                service_count=8,
                per_service_min_idle=1,
                configured_hikari_max_pool=1,
            )
        infeasible = calculate_rds_pool_budget(
            max_connections=20,
            reserved_admin_connections=5,
            safety_margin_ratio=0.2,
            service_count=8,
            per_service_min_idle=2,
            configured_hikari_max_pool=1,
        )
        self.assertFalse(infeasible.feasible)
        self.assertFalse(infeasible.configured_within_budget)

    def test_dynamodb_gsi_amplification_and_hot_partition_planning(self) -> None:
        plan = calculate_dynamodb_capacity(
            item_size_bytes=4096,
            reads_per_second=500,
            writes_per_second=200,
            gsi_count=1,
            partition_key_cardinality=100,
            provisioned_target_utilization=0.7,
        )
        self.assertEqual(plan.read_units_per_item, 1)
        self.assertEqual(plan.write_units_per_item, 4)
        self.assertEqual(plan.raw_read_capacity_units, 250.0)
        self.assertEqual(plan.raw_write_capacity_units, 1600.0)
        self.assertEqual(plan.provisioned_rcu, 358)
        self.assertEqual(plan.provisioned_wcu, 2286)
        self.assertEqual(plan.gsi_write_amplification_factor, 2.0)
        self.assertAlmostEqual(plan.average_writes_per_key_per_second, 2.0)
        self.assertTrue(plan.hot_partition_risk)
        for key in ("item_size_bytes", "reads_per_second", "writes_per_second"):
            bad = {
                "item_size_bytes": 4096,
                "reads_per_second": 500,
                "writes_per_second": 200,
                "gsi_count": 1,
                "partition_key_cardinality": 100,
                "provisioned_target_utilization": 0.7,
            }
            bad[key] = 0 if key == "item_size_bytes" else -1
            with self.assertRaises(ValueError):
                calculate_dynamodb_capacity(**bad)

    def test_kafka_partition_plan_records_idle_slots_and_optimistic_drain(self) -> None:
        plan = calculate_kafka_lag_plan(
            partitions=12,
            consumer_instances=3,
            consumer_concurrency_per_instance=2,
            outbox_poll_interval_ms=2000,
            outbox_batch_size=50,
            outbox_max_attempts=10,
            outbox_send_timeout_ms=10000,
            max_outbox_lag_events_target=1000,
        )
        self.assertEqual(plan.requested_consumer_slots, 6)
        self.assertEqual(plan.effective_consumers, 6)
        self.assertEqual(plan.partitions_per_effective_consumer, 2.0)
        self.assertEqual(plan.relay_max_batches_per_second, 0.5)
        self.assertEqual(plan.relay_optimistic_events_per_second, 25.0)
        self.assertEqual(plan.batches_to_drain_target_lag, 20)
        self.assertEqual(plan.optimistic_drain_seconds, 40.0)
        self.assertEqual(plan.outbox_retry_window_ms, 100000)
        oversized = calculate_kafka_lag_plan(
            partitions=4,
            consumer_instances=3,
            consumer_concurrency_per_instance=2,
            outbox_poll_interval_ms=2000,
            outbox_batch_size=50,
            outbox_max_attempts=1,
            outbox_send_timeout_ms=1000,
            max_outbox_lag_events_target=100,
        )
        self.assertEqual(oversized.effective_consumers, 4)
        self.assertEqual(oversized.idle_consumer_slots, 2)
        self.assertIn("idle", " ".join(oversized.notes))


class RealLoopbackLabTests(unittest.TestCase):
    def test_servers_bind_only_to_127_0_0_1_ephemeral_ports(self) -> None:
        backend = BackendServer().start()
        gateway: GatewayServer | None = None
        try:
            policy = load_json("config/resilience-policy.json")
            gateway = GatewayServer(
                backend,
                GatewayConfig.from_policy(policy),
                rng=random.Random(6003),
            ).start()
            self.assertEqual((backend.host, gateway.host), ("127.0.0.1", "127.0.0.1"))
            self.assertGreater(backend.port, 0)
            self.assertGreater(gateway.port, 0)
            self.assertNotEqual(backend.port, gateway.port)
        finally:
            if gateway is not None:
                gateway.close()
            backend.close()

    def test_all_configured_scenarios_pass_against_real_loopback_servers(self) -> None:
        policy = load_json("config/resilience-policy.json")
        load_config = load_json("config/load_scenarios.json")
        evidence = run_all_scenarios(load_config, policy)
        self.assertEqual(evidence["reference"], "60")
        self.assertTrue(evidence["local_only"])
        self.assertEqual(evidence["bind_host"], "127.0.0.1")
        self.assertEqual(evidence["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(evidence["aws_autoscaling_executed"], "NOT EXECUTED")
        self.assertEqual(evidence["kafka_broker_executed"], "NOT EXECUTED")
        self.assertEqual(evidence["scenario_count"], 8)
        self.assertEqual(evidence["scenarios_passed"], 8)
        self.assertTrue(evidence["overall_passed"])
        failed = {
            item["scenario"]: [check["name"] for check in item["checks"] if not check["passed"]]
            for item in evidence["scenarios"]
            if not item["passed"]
        }
        self.assertEqual(failed, {})
        by_name = {item["scenario"]: item for item in evidence["scenarios"]}
        burst = by_name["rate_limit_burst"]["details"]
        self.assertEqual(burst["allowed_status_200"], 10)
        self.assertEqual(burst["rejected_status_429"], 30)
        self.assertEqual(
            burst["sample_429_body"],
            {"error": "rate_limited", "message": "Too many requests"},
        )
        self.assertEqual(burst["retry_after_values"], ["1"])
        self.assertEqual(by_name["downstream_timeout_bounded"]["details"]["attempts"], 3)
        self.assertEqual(by_name["downstream_timeout_bounded"]["details"]["status"], 503)
        self.assertEqual(by_name["bulkhead_saturation"]["details"]["success_status_200"], 4)
        self.assertEqual(by_name["bulkhead_saturation"]["details"]["rejected_bulkhead_503"], 4)
        self.assertEqual(by_name["graceful_drain"]["details"]["readiness_during_drain_status"], 503)
        self.assertEqual(by_name["graceful_drain"]["details"]["liveness_during_drain_status"], 200)
        self.assertEqual(by_name["graceful_drain"]["details"]["new_work_during_drain_status"], 503)
        self.assertEqual(by_name["autoscaling_policy_simulation"]["details"]["final_desired"], 1)


class TopologyReviewTests(unittest.TestCase):
    def test_contract_and_static_terraform_source_review(self) -> None:
        contract = load_json("config/topology-contract.json")
        result = run_topology_review(WORKSPACE_ROOT, contract)
        self.assertEqual(result["reference"], "60")
        self.assertEqual(result["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(result["terraform_plan_apply_destroy_executed"], "NOT EXECUTED")
        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["checks_passed"], result["checks_total"])
        gap_ids = {gap["id"] for gap in result["recorded_gaps"]}
        self.assertTrue(
            {
                "GAP-RETRY-JITTER",
                "GAP-BULKHEAD",
                "GAP-RDS-POOL",
                "GAP-RDS-HA",
                "GAP-CIDR",
            }.issubset(gap_ids)
        )
        flags = result["source_review"]["source_flags"]
        self.assertTrue(flags["idempotency_key_present"])
        self.assertTrue(flags["circuit_breaker_present"])
        self.assertTrue(flags["readiness_checks_database"])
        self.assertFalse(flags["jitter_present"])
        self.assertFalse(flags["bulkhead_present"])
        self.assertFalse(flags["circuit_half_open_state_present"])
        self.assertTrue(flags["application_rate_limit_present"] is False)


class ConfigHonestyTests(unittest.TestCase):
    def test_policy_and_scenario_configs_declare_local_not_executed_boundaries(self) -> None:
        policy = load_json("config/resilience-policy.json")
        load_config = load_json("config/load_scenarios.json")
        checklist = load_json("config/checklist.json")
        fixture = load_json("fixtures/capacity_review.json")
        self.assertEqual(policy["reference"], "60")
        self.assertEqual(policy["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(policy["local_lab"]["bind_host"], "127.0.0.1")
        self.assertTrue(all(value == "NOT EXECUTED" for value in policy["production_actions"].values()))
        self.assertEqual(load_config["bind_host"], "127.0.0.1")
        self.assertEqual(load_config["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(len(checklist["items"]), 16)
        self.assertEqual(len(checklist["areas"]), 11)
        self.assertTrue(all(item["cloud_status"] == "NOT EXECUTED" for item in checklist["items"]))
        self.assertEqual(fixture["cloud_actions"], "NOT EXECUTED")
        self.assertIn("ASSUMPTION-BASED", fixture["status"])
        self.assertIn("NOT A CLOUD BENCHMARK", fixture["status"])


if __name__ == "__main__":
    unittest.main()
