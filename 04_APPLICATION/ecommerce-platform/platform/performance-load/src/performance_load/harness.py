"""Real local concurrent HTTP load/stress/soak harness for the load target.

All numbers reported by this module come from actual local HTTP requests with
per-request monotonic timings. No production SLO or cloud benchmark number is
hardcoded; lab acceptance thresholds are read from the profile and clearly
reported alongside measured values.
"""

from __future__ import annotations

import http.client
import json
import math
import random
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from typing import Any, Callable, Mapping


class ScenarioError(RuntimeError):
    """Raised when a local load scenario receives an unexpected response/invariant."""


@dataclass
class HttpClient:
    host: str
    port: int
    timeout_seconds: float = 15.0
    _connection: http.client.HTTPConnection | None = field(default=None, init=False, repr=False)

    def _connect(self) -> http.client.HTTPConnection:
        if self._connection is None:
            self._connection = http.client.HTTPConnection(
                self.host, self.port, timeout=self.timeout_seconds
            )
        return self._connection

    def close(self) -> None:
        if self._connection is not None:
            try:
                self._connection.close()
            finally:
                self._connection = None

    def request(
        self,
        method: str,
        path: str,
        body: dict[str, Any] | None = None,
    ) -> tuple[int, dict[str, Any]]:
        headers: dict[str, str] = {"Accept": "application/json", "Connection": "keep-alive"}
        payload: bytes | None = None
        if body is not None:
            payload = json.dumps(body, separators=(",", ":")).encode("utf-8")
            headers["Content-Type"] = "application/json"
            headers["Content-Length"] = str(len(payload))
        connection = self._connect()
        try:
            connection.request(method, path, body=payload, headers=headers)
            response = connection.getresponse()
            raw = response.read()
            status = response.status
        except Exception:
            self.close()
            raise
        if not raw:
            return status, {}
        try:
            decoded = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            return status, {"_raw": raw[:200].decode("utf-8", errors="replace")}
        if not isinstance(decoded, dict):
            return status, {"_raw": str(decoded)[:200]}
        return status, decoded


class StatsCollector:
    """Thread-safe per-operation latency/status/error recorder."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._latencies: dict[str, list[float]] = {}
        self._status_counts: dict[str, int] = {}
        self._operation_counts: dict[str, int] = {}
        self._operation_errors: dict[str, int] = {}
        self._errors: list[str] = []
        self.total_requests = 0
        self.total_errors = 0

    def record(self, operation: str, status: int | None, latency_ms: float, error: str | None = None) -> None:
        with self._lock:
            self.total_requests += 1
            self._latencies.setdefault(operation, []).append(latency_ms)
            self._status_counts[str(status) if status is not None else "network_error"] = (
                self._status_counts.get(str(status) if status is not None else "network_error", 0) + 1
            )
            self._operation_counts[operation] = self._operation_counts.get(operation, 0) + 1
            if error is not None:
                self.total_errors += 1
                self._operation_errors[operation] = self._operation_errors.get(operation, 0) + 1
                if len(self._errors) < 20:
                    self._errors.append(f"{operation}: {error}")

    def record_error(self, operation: str, error: str) -> None:
        with self._lock:
            self.total_requests += 1
            self._latencies.setdefault(operation, [])
            self._status_counts["network_error"] = self._status_counts.get("network_error", 0) + 1
            self._operation_counts[operation] = self._operation_counts.get(operation, 0) + 1
            self.total_errors += 1
            self._operation_errors[operation] = self._operation_errors.get(operation, 0) + 1
            if len(self._errors) < 20:
                self._errors.append(f"{operation}: {error}")

    def snapshot(self) -> dict[str, Any]:
        with self._lock:
            return {
                "total_requests": self.total_requests,
                "total_errors": self.total_errors,
                "latencies": {key: list(value) for key, value in self._latencies.items()},
                "status_counts": dict(self._status_counts),
                "operation_counts": dict(self._operation_counts),
                "operation_errors": dict(self._operation_errors),
                "errors": list(self._errors),
            }


def percentile(sorted_values: list[float], percentile_value: float) -> float:
    """Nearest-rank percentile over already-sorted measured latencies."""

    if not sorted_values:
        return 0.0
    if percentile_value <= 0:
        return sorted_values[0]
    if percentile_value >= 100:
        return sorted_values[-1]
    rank = math.ceil((percentile_value / 100.0) * len(sorted_values)) - 1
    rank = max(0, min(len(sorted_values) - 1, rank))
    return sorted_values[rank]


def _call(
    client: HttpClient,
    collector: StatsCollector,
    operation: str,
    method: str,
    path: str,
    *,
    body: dict[str, Any] | None = None,
    expected: tuple[int, ...] = (200,),
    check: Callable[[dict[str, Any]], None] | None = None,
) -> dict[str, Any]:
    started = time.perf_counter()
    status: int | None = None
    try:
        status, payload = client.request(method, path, body)
    except Exception as error:
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        collector.record(operation, None, elapsed_ms, f"{type(error).__name__}: {error}")
        raise ScenarioError(f"{operation} transport error: {type(error).__name__}") from error
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    if status not in expected:
        collector.record(operation, status, elapsed_ms, f"unexpected status {status}")
        raise ScenarioError(f"{operation} returned {status}; expected {expected}")
    try:
        if check is not None:
            check(payload)
    except Exception as error:
        collector.record(operation, status, elapsed_ms, f"invariant failed: {error}")
        raise ScenarioError(f"{operation} invariant failed: {error}") from error
    collector.record(operation, status, elapsed_ms)
    return payload


def _check_product(payload: dict[str, Any]) -> None:
    product = payload.get("product")
    if not isinstance(product, dict) or not isinstance(product.get("id"), int):
        raise ValueError("response must contain product.id")


def _check_order(payload: dict[str, Any], expected_total: int | None = None) -> None:
    order = payload.get("order")
    if not isinstance(order, dict) or not isinstance(order.get("id"), int):
        raise ValueError("response must contain order.id")
    if expected_total is not None and order.get("total_cents") != expected_total:
        raise ValueError(f"order total_cents must be {expected_total}")


def _check_page(payload: dict[str, Any]) -> None:
    if not isinstance(payload.get("items"), list):
        raise ValueError("page must contain items list")


def _setup_shared_data(client: HttpClient, *, product_count: int = 4, order_count: int = 8) -> tuple[list[int], list[int]]:
    setup_id = uuid.uuid4().hex[:10]
    products: list[int] = []
    for index in range(product_count):
        status, payload = client.request(
            "POST",
            "/v1/products",
            {
                "sku": f"SETUP-{setup_id}-{index:02d}",
                "name": f"Setup Product {index}",
                "price_cents": 1000 + index * 100,
            },
        )
        if status != 201 or "product" not in payload:
            raise ScenarioError(f"setup product failed with status {status}")
        products.append(int(payload["product"]["id"]))
    orders: list[int] = []
    for index in range(order_count):
        status, payload = client.request(
            "POST",
            "/v1/orders",
            {
                "customer_id": f"setup-customer-{index}",
                "items": [{"product_id": products[index % len(products)], "quantity": 1 + (index % 2)}],
            },
        )
        if status != 201 or "order" not in payload:
            raise ScenarioError(f"setup order failed with status {status}")
        orders.append(int(payload["order"]["id"]))
    return products, orders


def run_smoke(host: str, port: int, profile: Mapping[str, Any]) -> tuple[StatsCollector, float, dict[str, Any]]:
    client = HttpClient(host, port)
    collector = StatsCollector()
    started = time.perf_counter()
    invariants: dict[str, Any] = {}
    try:
        _call(client, collector, "health_live", "GET", "/health/live", check=lambda p: _require(p.get("status") == "UP"))
        _call(client, collector, "health_ready", "GET", "/health/ready", check=lambda p: _require(p.get("status") == "UP"))
        created = _call(
            client,
            collector,
            "create_product",
            "POST",
            "/v1/products",
            body={"sku": "SMOKE-0001", "name": "Smoke Product", "price_cents": 1499},
            expected=(201,),
            check=_check_product,
        )
        product_id = int(created["product"]["id"])
        _call(client, collector, "get_product", "GET", f"/v1/products/{product_id}", check=_check_product)
        updated = _call(
            client,
            collector,
            "update_product",
            "PATCH",
            f"/v1/products/{product_id}",
            body={"price_cents": 1599, "expected_version": 1},
            check=_check_product,
        )
        _require(updated["product"]["version"] == 2)
        _call(client, collector, "list_products", "GET", "/v1/products?limit=5", check=_check_page)
        order = _call(
            client,
            collector,
            "create_order",
            "POST",
            "/v1/orders",
            body={"customer_id": "smoke-customer", "items": [{"product_id": product_id, "quantity": 2}]},
            expected=(201,),
            check=lambda p: _check_order(p, expected_total=3198),
        )
        order_id = int(order["order"]["id"])
        _call(
            client,
            collector,
            "get_order",
            "GET",
            f"/v1/orders/{order_id}",
            check=lambda p: _check_order(p, expected_total=3198),
        )
        _call(client, collector, "list_orders", "GET", "/v1/orders?status=CREATED&limit=5", check=_check_page)
        drained = _call(client, collector, "drain_outbox", "POST", "/v1/outbox/drain?limit=100")
        stats = _call(
            client,
            collector,
            "outbox_stats",
            "GET",
            "/v1/outbox/stats",
            check=lambda p: _require(isinstance(p.get("outbox_by_status"), dict)),
        )
        deleted = _call(client, collector, "delete_product", "DELETE", f"/v1/products/{product_id}", check=_check_product)
        _require(deleted["product"]["status"] == "DELETED")
        _require(drained.get("drained", 0) >= 1)
        _require(stats.get("consumer_projected", 0) >= stats.get("outbox_published", 0))
        invariants = {
            "product_id": product_id,
            "order_id": order_id,
            "order_total_cents": 3198,
            "drained_events": drained.get("drained"),
            "outbox_stats": stats,
        }
    finally:
        client.close()
    return collector, max(0.000001, time.perf_counter() - started), invariants


def _require(condition: bool, message: str = "invariant failed") -> None:
    if not condition:
        raise ValueError(message)


def _crud_worker(
    host: str,
    port: int,
    worker: int,
    cycles: int,
    collector: StatsCollector,
    run_id: str,
) -> None:
    client = HttpClient(host, port)
    rng = random.Random(55_000 + worker)
    try:
        for cycle in range(cycles):
            sku = f"CRUD-{run_id}-{worker}-{cycle}-{rng.randrange(1_000_000)}"
            try:
                created = _call(
                    client,
                    collector,
                    "create_product",
                    "POST",
                    "/v1/products",
                    body={"sku": sku, "name": f"Crud {worker}-{cycle}", "price_cents": 1000 + cycle},
                    expected=(201,),
                    check=_check_product,
                )
                product_id = int(created["product"]["id"])
                _call(client, collector, "get_product", "GET", f"/v1/products/{product_id}", check=_check_product)
                updated = _call(
                    client,
                    collector,
                    "update_product",
                    "PATCH",
                    f"/v1/products/{product_id}",
                    body={"price_cents": 1200 + cycle, "expected_version": 1},
                    check=_check_product,
                )
                _require(updated["product"]["version"] == 2)
                _call(client, collector, "list_products", "GET", "/v1/products?limit=5", check=_check_page)
                order = _call(
                    client,
                    collector,
                    "create_order",
                    "POST",
                    "/v1/orders",
                    body={
                        "customer_id": f"crud-{worker}-{cycle}",
                        "items": [{"product_id": product_id, "quantity": 1 + (cycle % 3)}],
                    },
                    expected=(201,),
                    check=lambda p: _check_order(p, expected_total=(1200 + cycle) * (1 + (cycle % 3))),
                )
                order_id = int(order["order"]["id"])
                _call(client, collector, "get_order", "GET", f"/v1/orders/{order_id}")
                _call(client, collector, "list_orders", "GET", "/v1/orders?status=CREATED&limit=5", check=_check_page)
                _call(client, collector, "drain_outbox", "POST", "/v1/outbox/drain?limit=50")
                _call(client, collector, "delete_product", "DELETE", f"/v1/products/{product_id}", check=_check_product)
            except ScenarioError:
                continue
    finally:
        client.close()


def run_crud(
    host: str,
    port: int,
    profile: Mapping[str, Any],
) -> tuple[StatsCollector, float, dict[str, Any]]:
    concurrency = int(profile.get("concurrency", 4))
    cycles = int(profile.get("cycles_per_worker", 2))
    run_id = f"{int(time.time() * 1000) % 1_000_000_000}"
    collector = StatsCollector()
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [
            pool.submit(_crud_worker, host, port, worker, cycles, collector, run_id)
            for worker in range(concurrency)
        ]
        for future in futures:
            future.result()
    elapsed = max(0.000001, time.perf_counter() - started)
    return collector, elapsed, {"cycles_per_worker": cycles, "concurrency": concurrency}


def _mixed_worker(
    host: str,
    port: int,
    worker: int,
    end_time: float,
    products: list[int],
    orders: list[int],
    order_lock: threading.Lock,
    collector: StatsCollector,
) -> None:
    client = HttpClient(host, port)
    rng = random.Random(55_100 + worker)
    sequence = 0
    try:
        while time.monotonic() < end_time:
            sequence += 1
            action = rng.random()
            try:
                if action < 0.32:
                    product_id = products[rng.randrange(len(products))]
                    _call(client, collector, "get_product", "GET", f"/v1/products/{product_id}", check=_check_product)
                elif action < 0.46:
                    _call(client, collector, "list_products", "GET", "/v1/products?limit=20", check=_check_page)
                elif action < 0.64:
                    product_id = products[rng.randrange(len(products))]
                    quantity = 1 + rng.randrange(3)
                    order = _call(
                        client,
                        collector,
                        "create_order",
                        "POST",
                        "/v1/orders",
                        body={
                            "customer_id": f"mixed-{worker}-{sequence}",
                            "items": [{"product_id": product_id, "quantity": quantity}],
                        },
                        expected=(201,),
                        check=_check_order,
                    )
                    with order_lock:
                        orders.append(int(order["order"]["id"]))
                elif action < 0.78:
                    with order_lock:
                        if not orders:
                            continue
                        order_id = orders[rng.randrange(len(orders))]
                    _call(client, collector, "get_order", "GET", f"/v1/orders/{order_id}", check=_check_order)
                elif action < 0.88:
                    product_id = products[rng.randrange(len(products))]
                    _call(
                        client,
                        collector,
                        "update_product",
                        "PATCH",
                        f"/v1/products/{product_id}",
                        body={"price_cents": 1000 + rng.randrange(0, 5000)},
                        check=_check_product,
                    )
                elif action < 0.94:
                    _call(client, collector, "list_orders", "GET", "/v1/orders?status=CREATED&limit=20", check=_check_page)
                else:
                    _call(client, collector, "drain_outbox", "POST", "/v1/outbox/drain?limit=100")
            except ScenarioError:
                continue
            except Exception as error:
                collector.record_error("mixed_unexpected", f"{type(error).__name__}: {error}")
                continue
    finally:
        client.close()


def run_mixed_duration(
    host: str,
    port: int,
    profile: Mapping[str, Any],
) -> tuple[StatsCollector, float, dict[str, Any]]:
    concurrency = int(profile.get("concurrency", 4))
    duration = float(profile.get("duration_seconds", 2.0))
    if concurrency < 1 or concurrency > 64:
        raise ValueError("concurrency must be 1-64")
    if duration <= 0 or duration > 300:
        raise ValueError("duration_seconds must be > 0 and <= 300")
    setup_client = HttpClient(host, port)
    try:
        products, orders = _setup_shared_data(setup_client)
    finally:
        setup_client.close()
    order_lock = threading.Lock()
    collector = StatsCollector()
    end_time = time.monotonic() + duration
    started = time.perf_counter()
    with ThreadPoolExecutor(max_workers=concurrency) as pool:
        futures = [
            pool.submit(
                _mixed_worker,
                host,
                port,
                worker,
                end_time,
                products,
                orders,
                order_lock,
                collector,
            )
            for worker in range(concurrency)
        ]
        for future in futures:
            future.result()
    elapsed = max(0.000001, time.perf_counter() - started)
    return collector, elapsed, {"duration_seconds": duration, "concurrency": concurrency, "setup_products": len(products), "setup_orders": len(orders)}


def summarize(
    profile_name: str,
    profile: Mapping[str, Any],
    collector: StatsCollector,
    elapsed_seconds: float,
    extra: Mapping[str, Any],
) -> dict[str, Any]:
    snapshot = collector.snapshot()
    all_latencies: list[float] = []
    operations: dict[str, Any] = {}
    for operation, latencies in sorted(snapshot["latencies"].items()):
        sorted_latencies = sorted(latencies)
        all_latencies.extend(latencies)
        operations[operation] = {
            "count": len(latencies),
            "errors": snapshot["operation_errors"].get(operation, 0),
            "p50_ms": round(percentile(sorted_latencies, 50), 3),
            "p95_ms": round(percentile(sorted_latencies, 95), 3),
            "p99_ms": round(percentile(sorted_latencies, 99), 3),
            "max_ms": round(max(sorted_latencies), 3) if sorted_latencies else 0.0,
        }
    all_latencies.sort()
    total = snapshot["total_requests"]
    errors = snapshot["total_errors"]
    error_rate = (errors / total) if total else 1.0
    p50 = round(percentile(all_latencies, 50), 3)
    p95 = round(percentile(all_latencies, 95), 3)
    p99 = round(percentile(all_latencies, 99), 3)
    max_latency = round(max(all_latencies), 3) if all_latencies else 0.0
    throughput = round(total / elapsed_seconds, 3) if elapsed_seconds > 0 else 0.0
    max_p95_ms = float(profile.get("max_p95_ms", 5000.0))
    max_error_rate = float(profile.get("max_error_rate", 0.0))
    slo_pass = (
        total > 0
        and errors == 0
        and error_rate <= max_error_rate
        and p95 <= max_p95_ms
    )
    return {
        "profile": profile_name,
        "type": profile.get("type", "unknown"),
        "elapsed_seconds": round(elapsed_seconds, 4),
        "total_requests": total,
        "errors": errors,
        "error_rate": round(error_rate, 6),
        "throughput_rps": throughput,
        "latency_ms": {"p50": p50, "p95": p95, "p99": p99, "max": max_latency},
        "status_counts": snapshot["status_counts"],
        "operations": operations,
        "error_samples": snapshot["errors"],
        "profile_parameters": dict(extra),
        "lab_slo": {
            "max_p95_ms": max_p95_ms,
            "max_error_rate": max_error_rate,
            "note": "Lab acceptance thresholds only; not production SLO claims.",
            "passed": slo_pass,
        },
    }


def run_profile(host: str, port: int, profile_name: str, profile: Mapping[str, Any]) -> dict[str, Any]:
    profile_type = profile.get("type")
    if profile_type == "smoke":
        collector, elapsed, extra = run_smoke(host, port, profile)
    elif profile_type == "crud":
        collector, elapsed, extra = run_crud(host, port, profile)
    elif profile_type == "mixed_duration":
        collector, elapsed, extra = run_mixed_duration(host, port, profile)
    else:
        raise ValueError(f"unsupported profile type: {profile_type!r}")
    return summarize(profile_name, profile, collector, elapsed, extra)


def run_selected_profiles(
    host: str,
    port: int,
    config: Mapping[str, Any],
    *,
    validation: bool = False,
    only_profiles: list[str] | None = None,
) -> dict[str, Any]:
    all_profiles = config.get("profiles", {})
    if not isinstance(all_profiles, dict) or not all_profiles:
        raise ValueError("config.profiles must be a non-empty object")
    selected = only_profiles or list(all_profiles)
    if validation:
        validation_config = config.get("validation", {})
        validation_profiles = validation_config.get("profiles", selected)
        selected = [name for name in validation_profiles if name in all_profiles]
        overrides = validation_config.get("overrides", {})
    else:
        overrides = {}
    results = []
    for name in selected:
        if name not in all_profiles:
            raise ValueError(f"unknown profile: {name}")
        merged = dict(all_profiles[name])
        if name in overrides:
            merged.update(overrides[name])
        results.append(run_profile(host, port, name, merged))
    return {
        "mode": "validation-scaled" if validation else "configured-profile",
        "results": results,
        "overall_passed": all(result["lab_slo"]["passed"] for result in results) and bool(results),
    }
