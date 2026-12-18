#!/usr/bin/env python3
"""Offline and real-loopback tests for the reference 55 performance-load lab.

No cloud SDK, cloud credential or external network is used. The integration
tests start the real local SQLite-WAL HTTP target on 127.0.0.1 with an
ephemeral port and temporary database.
"""

from __future__ import annotations

import json
import shutil
import sqlite3
import sys
import tempfile
import threading
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from performance_load.capacity import (
    CapacityInputError,
    calculate_dynamodb_capacity,
    calculate_hikari_pool,
)
from performance_load.harness import (
    HttpClient,
    StatsCollector,
    percentile,
    run_crud,
    run_mixed_duration,
    run_smoke,
)
from performance_load.schema import apply_schema, configure_connection, query_plan_report
from performance_load.target import create_server


class CapacityReviewTests(unittest.TestCase):
    def test_hikari_pool_budget_is_explicit_and_feasible(self) -> None:
        plan = calculate_hikari_pool(
            max_connections=100,
            reserved_admin_connections=5,
            safety_margin_ratio=0.2,
            service_count=8,
            per_service_min_idle=2,
        )
        self.assertEqual(plan.safety_margin_connections, 20)
        self.assertEqual(plan.usable_connections, 75)
        self.assertEqual(plan.per_service_max_pool, 9)
        self.assertEqual(plan.minimum_required_connections, 21)
        self.assertTrue(plan.feasible)
        self.assertIn("9 pooled connections", plan.recommendation)

    def test_hikari_pool_infeasible_and_invalid_inputs(self) -> None:
        plan = calculate_hikari_pool(
            max_connections=20,
            reserved_admin_connections=5,
            safety_margin_ratio=0.2,
            service_count=8,
            per_service_min_idle=2,
        )
        self.assertEqual(plan.usable_connections, 11)
        self.assertEqual(plan.per_service_max_pool, 1)
        self.assertFalse(plan.feasible)
        self.assertIn("Infeasible", plan.recommendation)
        for kwargs in (
            {"max_connections": 0},
            {"max_connections": 100, "reserved_admin_connections": -1},
            {"max_connections": 100, "safety_margin_ratio": 0.0},
            {"max_connections": 100, "safety_margin_ratio": 1.0},
            {"max_connections": 100, "service_count": 0},
            {"max_connections": 100, "per_service_min_idle": -1},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(CapacityInputError):
                calculate_hikari_pool(**kwargs)

    def test_dynamodb_capacity_formula_and_hot_partition_flag(self) -> None:
        plan = calculate_dynamodb_capacity(
            item_size_bytes=2048,
            reads_per_second=500,
            writes_per_second=200,
            strongly_consistent_reads=True,
            gsi_count=2,
            gsi_projection_multiplier=1.0,
            target_utilization=0.7,
            partition_key_cardinality=50,
        )
        self.assertEqual(plan.estimated_rcu, 500.0)
        self.assertEqual(plan.estimated_wcu, 1200.0)
        self.assertEqual(plan.provisioned_rcu, 715)
        self.assertEqual(plan.provisioned_wcu, 1715)
        self.assertTrue(plan.hot_partition_risk)
        eventual = calculate_dynamodb_capacity(
            item_size_bytes=4096,
            reads_per_second=100,
            writes_per_second=0,
            strongly_consistent_reads=False,
            gsi_count=0,
            partition_key_cardinality=1000,
        )
        self.assertEqual(eventual.estimated_rcu, 50.0)
        self.assertEqual(eventual.estimated_wcu, 0.0)
        self.assertFalse(eventual.hot_partition_risk)

    def test_dynamodb_capacity_invalid_inputs(self) -> None:
        for kwargs in (
            {"item_size_bytes": 0, "reads_per_second": 1, "writes_per_second": 1},
            {"item_size_bytes": 100, "reads_per_second": -1, "writes_per_second": 1},
            {"item_size_bytes": 100, "reads_per_second": 1, "writes_per_second": -1},
            {"item_size_bytes": 100, "reads_per_second": 1, "writes_per_second": 1, "gsi_count": -1},
            {"item_size_bytes": 100, "reads_per_second": 1, "writes_per_second": 1, "gsi_projection_multiplier": -1},
            {"item_size_bytes": 100, "reads_per_second": 1, "writes_per_second": 1, "target_utilization": 0},
            {"item_size_bytes": 100, "reads_per_second": 1, "writes_per_second": 1, "partition_key_cardinality": 0},
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(CapacityInputError):
                calculate_dynamodb_capacity(**kwargs)


class SchemaAndQueryPlanTests(unittest.TestCase):
    def test_real_sqlite_query_plans_use_indexes_for_hot_queries(self) -> None:
        temp_dir = Path(tempfile.mkdtemp(prefix="perf55-schema-"))
        try:
            connection = sqlite3.connect(str(temp_dir / "plan.sqlite3"), isolation_level=None)
            try:
                configure_connection(connection)
                apply_schema(connection)
                apply_schema(connection)
                report = query_plan_report(connection)
            finally:
                connection.close()
            self.assertEqual(len(report), 7)
            for item in report:
                with self.subTest(query=item["query"]):
                    self.assertTrue(item["passed"], item)
                    self.assertTrue(item["uses_index_or_primary_key"], item)
                    self.assertFalse(item["unexpected_full_scan"], item)
        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)

    def test_schema_constraints_enforce_positive_prices_and_unique_sku(self) -> None:
        connection = sqlite3.connect(":memory:")
        try:
            configure_connection(connection)
            apply_schema(connection)
            connection.execute(
                "INSERT INTO products (sku, name, price_cents, status, version, created_at, updated_at) "
                "VALUES (?, ?, ?, 'ACTIVE', 1, 'now', 'now')",
                ("SKU-001", "Product", 100),
            )
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute(
                    "INSERT INTO products (sku, name, price_cents, status, version, created_at, updated_at) "
                    "VALUES (?, ?, ?, 'ACTIVE', 1, 'now', 'now')",
                    ("SKU-001", "Duplicate", 100),
                )
            with self.assertRaises(sqlite3.IntegrityError):
                connection.execute(
                    "INSERT INTO products (sku, name, price_cents, status, version, created_at, updated_at) "
                    "VALUES (?, ?, ?, 'ACTIVE', 1, 'now', 'now')",
                    ("SKU-002", "Negative", -1),
                )
            connection.commit()
        finally:
            connection.close()


class HarnessMathAndStatsTests(unittest.TestCase):
    def test_nearest_rank_percentile(self) -> None:
        values = [1.0, 2.0, 3.0, 4.0, 5.0, 6.0, 7.0, 8.0, 9.0, 10.0]
        self.assertEqual(percentile([], 95), 0.0)
        self.assertEqual(percentile(values, 0), 1.0)
        self.assertEqual(percentile(values, 50), 5.0)
        self.assertEqual(percentile(values, 95), 10.0)
        self.assertEqual(percentile(values, 100), 10.0)

    def test_stats_collector_records_errors_and_statuses(self) -> None:
        collector = StatsCollector()
        collector.record("get_product", 200, 1.5)
        collector.record("get_product", 404, 2.5, "unexpected status 404")
        collector.record_error("transport", "TimeoutError: synthetic")
        snapshot = collector.snapshot()
        self.assertEqual(snapshot["total_requests"], 3)
        self.assertEqual(snapshot["total_errors"], 2)
        self.assertEqual(snapshot["status_counts"]["404"], 1)
        self.assertEqual(snapshot["status_counts"]["network_error"], 1)
        self.assertEqual(len(snapshot["errors"]), 2)

    def test_profile_config_and_capacity_fixture_are_honest(self) -> None:
        profiles = json.loads((PROJECT_ROOT / "config" / "lab_profiles.json").read_text(encoding="utf-8"))
        self.assertEqual(profiles["reference"], "55")
        self.assertEqual(profiles["loopback_bind"], "127.0.0.1")
        self.assertEqual(set(profiles["profiles"]), {"smoke", "crud", "stress", "soak"})
        self.assertEqual(
            profiles["validation"]["profiles"], ["smoke", "crud", "stress", "soak"]
        )
        for name, profile in profiles["profiles"].items():
            with self.subTest(profile=name):
                self.assertIn(profile["type"], {"smoke", "crud", "mixed_duration"})
                self.assertGreater(profile["max_p95_ms"], 0)
                self.assertEqual(profile["max_error_rate"], 0.0)
        fixture = json.loads(
            (PROJECT_ROOT / "fixtures" / "capacity_review.json").read_text(encoding="utf-8")
        )
        self.assertEqual(fixture["reference"], "55")
        self.assertEqual(fixture["cloud_actions"], "NOT EXECUTED")
        self.assertIn("NOT A CLOUD BENCHMARK", fixture["status"])
        self.assertEqual(fixture["hikari_review"]["service_count"], 8)
        self.assertEqual(fixture["dynamodb_review"]["gsi_count"], 2)


class LoopbackTargetIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = Path(tempfile.mkdtemp(prefix="perf55-test-"))
        self.server = create_server(self.temp_dir / "target.sqlite3", port=0, pool_size=4)
        self.port = int(self.server.server_address[1])
        self.thread = threading.Thread(
            target=self.server.serve_forever,
            kwargs={"poll_interval": 0.02},
            daemon=True,
        )
        self.thread.start()

    def tearDown(self) -> None:
        self.server.shutdown()
        self.thread.join(timeout=5)
        self.server.server_close()
        self.server.pool.close()
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_smoke_against_real_loopback_http_and_sqlite_wal(self) -> None:
        collector, elapsed, invariants = run_smoke(
            "127.0.0.1", self.port, {"type": "smoke"}
        )
        snapshot = collector.snapshot()
        self.assertEqual(snapshot["total_errors"], 0)
        self.assertEqual(snapshot["total_requests"], 12)
        self.assertEqual(snapshot["status_counts"].get("200", 0) + snapshot["status_counts"].get("201", 0), 12)
        self.assertGreater(elapsed, 0)
        self.assertEqual(invariants["order_total_cents"], 3198)
        self.assertGreaterEqual(invariants["drained_events"], 1)
        self.assertGreaterEqual(invariants["outbox_stats"]["consumer_projected"], 1)

    def test_invalid_and_duplicate_requests_return_problem_statuses(self) -> None:
        client = HttpClient("127.0.0.1", self.port)
        try:
            status, payload = client.request(
                "POST", "/v1/products", {"sku": "bad sku", "name": "x", "price_cents": 10}
            )
            self.assertEqual(status, 400)
            self.assertEqual(payload["status"], 400)
            created_status, _ = client.request(
                "POST", "/v1/products", {"sku": "UNIQUE-001", "name": "Valid", "price_cents": 10}
            )
            self.assertEqual(created_status, 201)
            duplicate_status, duplicate_payload = client.request(
                "POST", "/v1/products", {"sku": "UNIQUE-001", "name": "Duplicate", "price_cents": 10}
            )
            self.assertEqual(duplicate_status, 409)
            self.assertEqual(duplicate_payload["title"], "Product conflict")
            missing_status, _ = client.request("GET", "/v1/products/999999")
            self.assertEqual(missing_status, 404)
            bad_order_status, _ = client.request(
                "POST", "/v1/orders", {"customer_id": "c", "items": []}
            )
            self.assertEqual(bad_order_status, 400)
        finally:
            client.close()

    def test_crud_and_mixed_duration_profiles_measure_real_requests(self) -> None:
        crud_collector, crud_elapsed, crud_extra = run_crud(
            "127.0.0.1",
            self.port,
            {"type": "crud", "cycles_per_worker": 1, "concurrency": 2},
        )
        crud_snapshot = crud_collector.snapshot()
        self.assertEqual(crud_snapshot["total_errors"], 0)
        self.assertEqual(crud_snapshot["total_requests"], 18)
        self.assertEqual(crud_extra["concurrency"], 2)
        self.assertGreater(crud_elapsed, 0)
        mixed_collector, mixed_elapsed, mixed_extra = run_mixed_duration(
            "127.0.0.1",
            self.port,
            {"type": "mixed_duration", "duration_seconds": 0.4, "concurrency": 2},
        )
        mixed_snapshot = mixed_collector.snapshot()
        self.assertEqual(mixed_snapshot["total_errors"], 0)
        self.assertGreater(mixed_snapshot["total_requests"], 0)
        self.assertEqual(mixed_extra["concurrency"], 2)
        self.assertGreater(mixed_elapsed, 0)


if __name__ == "__main__":
    unittest.main()
