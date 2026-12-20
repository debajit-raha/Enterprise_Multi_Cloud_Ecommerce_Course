"""Real 127.0.0.1 loopback scenario harness for reference 60.

Each scenario starts disposable loopback backend/gateway HTTP servers on
ephemeral 127.0.0.1 ports, drives real concurrent HTTP requests, measures
statuses/timings and returns structured evidence. One scenario runs the
deterministic autoscaling policy simulation. No cloud API, AWS WAF/API
Gateway/ECS/RDS/DynamoDB/Kafka broker or external host is used.
"""

from __future__ import annotations

import http.client
import json
import random
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Iterator, Mapping
from urllib.parse import urlencode, urlsplit

from .autoscaling import simulate_autoscaling
from .lab_server import BackendServer, GatewayConfig, GatewayServer


@dataclass(frozen=True)
class HttpResult:
    status: int
    body: dict[str, Any]
    headers: dict[str, str]
    elapsed_ms: float


def _http_request(
    base_url: str,
    method: str,
    path: str,
    *,
    timeout_s: float = 3.0,
) -> HttpResult:
    parsed = urlsplit(base_url + path)
    if parsed.hostname != "127.0.0.1":
        raise ValueError("lab HTTP requests must target 127.0.0.1 only")
    port = int(parsed.port or 80)
    target = parsed.path + (f"?{parsed.query}" if parsed.query else "")
    started = time.perf_counter()
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout_s)
    try:
        headers = {"Connection": "close"}
        body_bytes: bytes | None = None
        if method == "POST":
            body_bytes = b""
            headers["Content-Length"] = "0"
        connection.request(method, target, body=body_bytes, headers=headers)
        response = connection.getresponse()
        raw = response.read()
        status = int(response.status)
        response_headers = {key.lower(): value for key, value in response.getheaders()}
    finally:
        connection.close()
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    try:
        payload = json.loads(raw.decode("utf-8")) if raw else {}
    except (UnicodeDecodeError, json.JSONDecodeError):
        payload = {"raw": raw.decode("utf-8", errors="replace")}
    if not isinstance(payload, dict):
        payload = {"value": payload}
    return HttpResult(status, payload, response_headers, elapsed_ms)


def _get(base_url: str, path: str, timeout_s: float = 3.0) -> HttpResult:
    return _http_request(base_url, "GET", path, timeout_s=timeout_s)


def _post(base_url: str, path: str, timeout_s: float = 3.0) -> HttpResult:
    return _http_request(base_url, "POST", path, timeout_s=timeout_s)


@contextmanager
def _lab(
    policy: Mapping[str, Any],
    *,
    rate_limit_capacity: int | None = None,
    rate_limit_refill: float | None = None,
    rng: random.Random | None = None,
) -> Iterator[tuple[BackendServer, GatewayServer]]:
    backend = BackendServer().start()
    gateway: GatewayServer | None = None
    try:
        config = GatewayConfig.from_policy(
            policy,
            rate_limit_capacity_override=rate_limit_capacity,
            rate_limit_refill_override=rate_limit_refill,
        )
        gateway = GatewayServer(backend, config, rng=rng).start()
        yield backend, gateway
    finally:
        if gateway is not None:
            gateway.close()
        backend.close()


def _check(checks: list[dict[str, Any]], name: str, passed: bool, detail: str = "") -> None:
    checks.append({"name": name, "passed": bool(passed), "detail": detail})


def _scenario_result(
    scenario: str,
    checks: list[dict[str, Any]],
    details: dict[str, Any],
) -> dict[str, Any]:
    return {
        "scenario": scenario,
        "passed": all(item["passed"] for item in checks) and bool(checks),
        "checks": checks,
        "details": details,
    }


def _run_baseline(policy: Mapping[str, Any], scenario: Mapping[str, Any]) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    requests_count = int(scenario["requests"])
    capacity = int(scenario["rate_limit_capacity"])
    refill = float(scenario["rate_limit_refill_per_second"])
    with _lab(policy, rate_limit_capacity=capacity, rate_limit_refill=refill) as (_b, gateway):
        def call(_index: int) -> HttpResult:
            return _get(gateway.base_url, "/v1/limited")

        started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=min(5, requests_count)) as pool:
            results = list(pool.map(call, range(requests_count)))
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        metrics = _get(gateway.base_url, "/metrics").body
    statuses = [item.status for item in results]
    _check(
        checks,
        "all_baseline_requests_allowed",
        statuses == [200] * requests_count,
        f"statuses={statuses}",
    )
    _check(
        checks,
        "metrics_allow_all",
        metrics.get("rate_allowed") == requests_count
        and metrics.get("rate_rejected") == 0,
        f"metrics={metrics}",
    )
    return _scenario_result(
        "baseline",
        checks,
        {
            "requests": requests_count,
            "statuses": statuses,
            "elapsed_ms": round(elapsed_ms, 3),
            "metrics": metrics,
        },
    )


def _run_rate_limit_burst(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    requests_count = int(scenario["requests"])
    concurrency = int(scenario["concurrency"])
    capacity = int(scenario["rate_limit_capacity"])
    refill = float(scenario["rate_limit_refill_per_second"])
    expected_allowed = int(scenario["expected_allowed"])
    expected_rejected = int(scenario["expected_rejected"])
    expected_body = dict(policy["local_lab"]["rate_limit"]["body"])
    expected_retry_after = str(policy["local_lab"]["rate_limit"]["retry_after_seconds"])
    with _lab(policy, rate_limit_capacity=capacity, rate_limit_refill=refill) as (_b, gateway):
        def call(_index: int) -> HttpResult:
            return _get(gateway.base_url, "/v1/limited")

        started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            results = list(pool.map(call, range(requests_count)))
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        metrics = _get(gateway.base_url, "/metrics").body

    allowed = [item for item in results if item.status == 200]
    rejected = [item for item in results if item.status == 429]
    other = [item.status for item in results if item.status not in {200, 429}]
    retry_afters = sorted({item.headers.get("retry-after", "") for item in rejected})
    bodies_ok = all(item.body == expected_body for item in rejected)
    retry_ok = bool(rejected) and all(
        item.headers.get("retry-after") == expected_retry_after for item in rejected
    )
    _check(
        checks,
        "allowed_matches_token_capacity",
        len(allowed) == expected_allowed,
        f"allowed={len(allowed)} expected={expected_allowed}",
    )
    _check(
        checks,
        "rejected_matches_burst_overflow",
        len(rejected) == expected_rejected and not other,
        f"rejected={len(rejected)} expected={expected_rejected} other={other}",
    )
    _check(
        checks,
        "429_json_body_matches_contract",
        bodies_ok,
        f"expected_body={expected_body}",
    )
    _check(
        checks,
        "429_retry_after_header_matches_contract",
        retry_ok,
        f"retry_after_values={retry_afters} expected={expected_retry_after}",
    )
    _check(
        checks,
        "server_metrics_match_status_counts",
        metrics.get("rate_allowed") == expected_allowed
        and metrics.get("rate_rejected") == expected_rejected,
        f"metrics={metrics}",
    )
    return _scenario_result(
        "rate_limit_burst",
        checks,
        {
            "requests": requests_count,
            "concurrency": concurrency,
            "capacity": capacity,
            "refill_per_second": refill,
            "allowed_status_200": len(allowed),
            "rejected_status_429": len(rejected),
            "other_statuses": other,
            "retry_after_values": retry_afters,
            "sample_429_body": rejected[0].body if rejected else {},
            "elapsed_ms": round(elapsed_ms, 3),
            "metrics": metrics,
        },
    )


def _run_timeout_retry_recovery(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    key = "flaky-" + uuid.uuid4().hex
    fail_first = int(scenario["fail_first"])
    delay_ms = int(scenario["backend_delay_ms"])
    query = urlencode(
        {
            "mode": "flaky",
            "key": key,
            "fail_first": fail_first,
            "delay_ms": delay_ms,
        }
    )
    with _lab(policy) as (_b, gateway):
        result = _get(gateway.base_url, "/v1/resilient?" + query)
        metrics = _get(gateway.base_url, "/metrics").body
    _check(checks, "recovered_with_200", result.status == 200, f"status={result.status}")
    _check(
        checks,
        "third_attempt_succeeded_after_two_failures",
        result.body.get("ok") is True
        and result.body.get("attempt") == 3
        and result.body.get("attempts") == 3,
        f"body={result.body}",
    )
    _check(
        checks,
        "circuit_stayed_closed_after_recovery",
        metrics.get("circuit", {}).get("state") == "CLOSED"
        and metrics.get("resilient_success") == 1
        and metrics.get("resilient_failure") == 0,
        f"metrics={metrics}",
    )
    return _scenario_result(
        "timeout_retry_recovery",
        checks,
        {
            "requested_fail_first": fail_first,
            "backend_attempt": result.body.get("attempt"),
            "gateway_attempts": result.body.get("attempts"),
            "status": result.status,
            "elapsed_ms": round(result.elapsed_ms, 3),
            "circuit": metrics.get("circuit"),
        },
    )


def _run_downstream_timeout_bounded(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    key = "slow-" + uuid.uuid4().hex
    delay_ms = int(scenario["backend_delay_ms"])
    max_elapsed_ms = float(scenario["max_elapsed_ms"])
    query = urlencode({"mode": "slow", "key": key, "delay_ms": delay_ms})
    with _lab(policy) as (_b, gateway):
        result = _get(gateway.base_url, "/v1/resilient?" + query, timeout_s=3.0)
        metrics = _get(gateway.base_url, "/metrics").body
    _check(
        checks,
        "slow_downstream_fails_with_503_within_budget",
        result.status == 503 and result.body.get("attempts") == 3,
        f"status={result.status} body={result.body}",
    )
    _check(
        checks,
        "last_error_is_upstream_timeout",
        result.body.get("error") == "upstream_timeout",
        f"body={result.body}",
    )
    _check(
        checks,
        "elapsed_bounded_below_configured_max",
        result.elapsed_ms < max_elapsed_ms,
        f"elapsed_ms={result.elapsed_ms:.3f} max={max_elapsed_ms}",
    )
    _check(
        checks,
        "circuit_opened_after_three_timeouts",
        metrics.get("circuit", {}).get("state") == "OPEN"
        and metrics.get("resilient_failure") == 1,
        f"circuit={metrics.get('circuit')} metrics={metrics}",
    )
    return _scenario_result(
        "downstream_timeout_bounded",
        checks,
        {
            "backend_delay_ms": delay_ms,
            "configured_timeout_ms": policy["local_lab"]["upstream"]["timeout_ms"],
            "status": result.status,
            "error": result.body.get("error"),
            "attempts": result.body.get("attempts"),
            "elapsed_ms": round(result.elapsed_ms, 3),
            "max_elapsed_ms": max_elapsed_ms,
            "circuit": metrics.get("circuit"),
        },
    )


def _run_circuit_open_and_recovery(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    key = "circuit-" + uuid.uuid4().hex
    delay_ms = int(scenario["backend_delay_ms"])
    recovery_wait_ms = int(scenario["recovery_wait_ms"])
    open_requests = int(scenario["open_requests"])

    fail_query = urlencode({"mode": "fail", "key": key, "delay_ms": delay_ms})
    ok_query = urlencode({"mode": "ok", "key": key, "delay_ms": delay_ms})
    with _lab(policy) as (_b, gateway):
        first = _get(gateway.base_url, "/v1/resilient?" + fail_query)
        open_results = [
            _get(gateway.base_url, "/v1/resilient?" + ok_query)
            for _ in range(open_requests)
        ]
        metrics_while_open = _get(gateway.base_url, "/metrics").body
        time.sleep(recovery_wait_ms / 1000.0)
        recovered = _get(gateway.base_url, "/v1/resilient?" + ok_query)
        metrics_after = _get(gateway.base_url, "/metrics").body

    _check(
        checks,
        "three_failures_open_circuit_and_return_503",
        first.status == 503
        and first.body.get("error") == "upstream_failed"
        and first.body.get("attempts") == 3,
        f"status={first.status} body={first.body}",
    )
    _check(
        checks,
        "open_circuit_rejects_fast_without_upstream_attempt",
        all(
            item.status == 503
            and item.body.get("error") == "circuit_open"
            and item.body.get("attempts") == 0
            for item in open_results
        )
        and metrics_while_open.get("circuit", {}).get("state") == "OPEN",
        f"open_results={[(item.status, item.body) for item in open_results]} metrics={metrics_while_open}",
    )
    _check(
        checks,
        "after_open_window_single_probe_recovers_and_closes",
        recovered.status == 200
        and recovered.body.get("ok") is True
        and recovered.body.get("attempts") == 1
        and metrics_after.get("circuit", {}).get("state") == "CLOSED",
        f"recovered={recovered.status}/{recovered.body} metrics={metrics_after}",
    )
    return _scenario_result(
        "circuit_open_and_recovery",
        checks,
        {
            "first_status": first.status,
            "first_error": first.body.get("error"),
            "first_attempts": first.body.get("attempts"),
            "open_rejection_statuses": [item.status for item in open_results],
            "open_rejection_errors": [item.body.get("error") for item in open_results],
            "open_rejection_attempts": [item.body.get("attempts") for item in open_results],
            "recovery_wait_ms": recovery_wait_ms,
            "recovery_status": recovered.status,
            "recovery_attempts": recovered.body.get("attempts"),
            "circuit_while_open": metrics_while_open.get("circuit"),
            "circuit_after_recovery": metrics_after.get("circuit"),
            "circuit_open_rejections": metrics_after.get("circuit_open_rejections"),
        },
    )


def _run_bulkhead_saturation(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    requests_count = int(scenario["requests"])
    backend_delay_ms = int(scenario["backend_delay_ms"])
    expected_successes = int(scenario["expected_successes"])
    expected_rejections = int(scenario["expected_rejections"])
    barrier = threading.Barrier(requests_count)

    def call(index: int) -> HttpResult:
        barrier.wait(timeout=3.0)
        query = urlencode(
            {
                "mode": "ok",
                "key": f"bulk-{index}",
                "delay_ms": backend_delay_ms,
            }
        )
        return _get(gateway.base_url, "/v1/resilient?" + query, timeout_s=3.0)

    with _lab(policy, rng=random.Random(6001)) as (_b, gateway):
        started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=requests_count) as pool:
            results = list(pool.map(call, range(requests_count)))
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        metrics = _get(gateway.base_url, "/metrics").body

    successes = [item for item in results if item.status == 200]
    rejected = [
        item
        for item in results
        if item.status == 503 and item.body.get("error") == "bulkhead_rejected"
    ]
    other = [
        (item.status, item.body)
        for item in results
        if item.status != 200
        and not (item.status == 503 and item.body.get("error") == "bulkhead_rejected")
    ]
    _check(
        checks,
        "bounded_concurrency_and_queue_admit_expected_calls",
        len(successes) == expected_successes and not other,
        f"successes={len(successes)} expected={expected_successes} other={other}",
    )
    _check(
        checks,
        "excess_load_rejected_fast_with_503_retry_after",
        len(rejected) == expected_rejections
        and all(item.headers.get("retry-after") == "1" for item in rejected),
        f"rejected={len(rejected)} expected={expected_rejections}",
    )
    _check(
        checks,
        "bulkhead_metrics_show_bounded_admission_and_rejections",
        metrics.get("bulkhead_rejections") == expected_rejections
        and metrics.get("bulkhead", {}).get("admitted") == expected_successes,
        f"metrics={metrics}",
    )
    return _scenario_result(
        "bulkhead_saturation",
        checks,
        {
            "requests": requests_count,
            "backend_delay_ms": backend_delay_ms,
            "success_status_200": len(successes),
            "rejected_bulkhead_503": len(rejected),
            "other_statuses_bodies": other,
            "elapsed_ms": round(elapsed_ms, 3),
            "metrics": metrics,
        },
    )


def _run_graceful_drain(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    work_ms = int(scenario["work_ms"])
    poll_interval_ms = int(scenario["poll_interval_ms"])
    max_wait_ms = float(scenario["max_wait_ms"])
    with _lab(policy) as (_b, gateway):
        with ThreadPoolExecutor(max_workers=2) as pool:
            inflight = pool.submit(
                _get,
                gateway.base_url,
                f"/v1/work?delay_ms={work_ms}",
                3.0,
            )
            started_seen = False
            poll_started = time.perf_counter()
            while (time.perf_counter() - poll_started) * 1000.0 < 1000.0:
                metrics_poll = _get(gateway.base_url, "/metrics").body
                if int(metrics_poll.get("in_flight_work", 0)) >= 1:
                    started_seen = True
                    break
                time.sleep(poll_interval_ms / 1000.0)
            drain_call_started = time.perf_counter()
            drain_response = _post(gateway.base_url, "/drain")
            ready_during = _get(gateway.base_url, "/health/ready")
            live_during = _get(gateway.base_url, "/health/live")
            new_work = _get(gateway.base_url, "/v1/work?delay_ms=10")
            inflight_result = inflight.result(timeout=2.0)
            drain_elapsed_ms = (time.perf_counter() - drain_call_started) * 1000.0
            ready_after = _get(gateway.base_url, "/health/ready")
            live_after = _get(gateway.base_url, "/health/live")
            metrics_after = _get(gateway.base_url, "/metrics").body

    _check(
        checks,
        "in_flight_work_started_before_drain",
        started_seen,
        f"started_seen={started_seen}",
    )
    _check(
        checks,
        "drain_trigger_accepted",
        drain_response.status == 200 and drain_response.body.get("status") == "draining",
        f"drain={drain_response.status}/{drain_response.body}",
    )
    _check(
        checks,
        "readiness_503_during_and_after_drain_while_liveness_stays_200",
        ready_during.status == 503
        and live_during.status == 200
        and ready_after.status == 503
        and live_after.status == 200,
        f"ready_during={ready_during.status} live_during={live_during.status} "
        f"ready_after={ready_after.status} live_after={live_after.status}",
    )
    _check(
        checks,
        "new_work_rejected_503_draining_during_drain",
        new_work.status == 503
        and new_work.body.get("error") == "draining"
        and new_work.headers.get("retry-after") == "1",
        f"new_work={new_work.status}/{new_work.body}",
    )
    _check(
        checks,
        "in_flight_work_completed_200_before_deadline",
        inflight_result.status == 200
        and inflight_result.body.get("status") == "completed"
        and drain_elapsed_ms < max_wait_ms,
        f"inflight={inflight_result.status}/{inflight_result.body} "
        f"drain_elapsed_ms={drain_elapsed_ms:.3f} max={max_wait_ms}",
    )
    _check(
        checks,
        "drain_metrics_record_rejection_and_zero_inflight_after_completion",
        metrics_after.get("drain_triggered") == 1
        and metrics_after.get("work_rejected_drain", 0) >= 1
        and metrics_after.get("work_completed", 0) >= 1
        and metrics_after.get("in_flight_work") == 0,
        f"metrics={metrics_after}",
    )
    return _scenario_result(
        "graceful_drain",
        checks,
        {
            "work_ms": work_ms,
            "drain_status": drain_response.status,
            "readiness_during_drain_status": ready_during.status,
            "liveness_during_drain_status": live_during.status,
            "new_work_during_drain_status": new_work.status,
            "new_work_error": new_work.body.get("error"),
            "inflight_status": inflight_result.status,
            "inflight_elapsed_ms": round(inflight_result.elapsed_ms, 3),
            "drain_elapsed_ms": round(drain_elapsed_ms, 3),
            "max_wait_ms": max_wait_ms,
            "readiness_after_drain_status": ready_after.status,
            "liveness_after_drain_status": live_after.status,
            "metrics_after": metrics_after,
        },
    )


def _run_autoscaling_policy_simulation(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    autoscaling_policy = policy["local_lab"]["autoscaling_sim"]
    result = simulate_autoscaling(autoscaling_policy, scenario["samples"])
    min_capacity = int(autoscaling_policy["min_capacity"])
    _check(
        checks,
        "simulation_only_not_aws_execution",
        result.get("simulation_only") is True
        and result.get("aws_autoscaling_executed") == "NOT EXECUTED",
        f"simulation_only={result.get('simulation_only')} aws={result.get('aws_autoscaling_executed')}",
    )
    _check(
        checks,
        "desired_count_always_within_min_max",
        result["within_bounds"] is True,
        f"within_bounds={result['within_bounds']}",
    )
    _check(
        checks,
        "cpu_load_scales_out_to_max_and_low_load_scales_in_to_min",
        result["scale_out_events"] >= 1
        and result["scale_in_events"] >= 1
        and result["final_desired"] == min_capacity,
        f"out={result['scale_out_events']} in={result['scale_in_events']} final={result['final_desired']}",
    )
    _check(
        checks,
        "scale_in_blocked_while_requests_in_flight",
        result["blocked_scale_in_in_flight"] >= 1,
        f"blocked_in_flight={result['blocked_scale_in_in_flight']}",
    )
    _check(
        checks,
        "scale_in_cooldown_blocks_next_step_until_window_passes",
        result["scale_in_cooldown_blocks"] >= 1,
        f"scale_in_cooldown_blocks={result['scale_in_cooldown_blocks']}",
    )
    return _scenario_result(
        "autoscaling_policy_simulation",
        checks,
        {
            "simulation_only": result["simulation_only"],
            "aws_autoscaling_executed": result["aws_autoscaling_executed"],
            "min_capacity": min_capacity,
            "max_capacity": int(autoscaling_policy["max_capacity"]),
            "initial_desired": result["initial_desired"],
            "final_desired": result["final_desired"],
            "scale_out_events": result["scale_out_events"],
            "scale_in_events": result["scale_in_events"],
            "blocked_scale_in_in_flight": result["blocked_scale_in_in_flight"],
            "scale_in_cooldown_blocks": result["scale_in_cooldown_blocks"],
            "within_bounds": result["within_bounds"],
            "desired_series": result["desired_series"],
            "events": result["events"],
        },
    )


SCENARIO_RUNNERS: dict[str, Callable[[Mapping[str, Any], Mapping[str, Any]], dict[str, Any]]] = {
    "baseline": _run_baseline,
    "rate_limit_burst": _run_rate_limit_burst,
    "timeout_retry_recovery": _run_timeout_retry_recovery,
    "downstream_timeout_bounded": _run_downstream_timeout_bounded,
    "circuit_open_and_recovery": _run_circuit_open_and_recovery,
    "bulkhead_saturation": _run_bulkhead_saturation,
    "graceful_drain": _run_graceful_drain,
    "autoscaling_policy_simulation": _run_autoscaling_policy_simulation,
}


def run_all_scenarios(
    load_config: Mapping[str, Any],
    policy: Mapping[str, Any],
) -> dict[str, Any]:
    scenarios = load_config.get("scenarios", {})
    results: list[dict[str, Any]] = []
    for name, scenario in scenarios.items():
        runner = SCENARIO_RUNNERS.get(name)
        if runner is None:
            results.append(
                {
                    "scenario": name,
                    "passed": False,
                    "checks": [],
                    "details": {"error": "no runner registered for scenario"},
                }
            )
            continue
        try:
            result = runner(policy, scenario)
        except Exception as error:
            result = {
                "scenario": name,
                "passed": False,
                "checks": [],
                "details": {"error": f"{type(error).__name__}: {error}"},
            }
        results.append(result)
    return {
        "reference": "60",
        "schema_version": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "local_only": True,
        "bind_host": "127.0.0.1",
        "status": "REAL LOCAL LOOPBACK SCENARIO EVIDENCE ONLY",
        "cloud_actions": "NOT EXECUTED",
        "aws_autoscaling_executed": "NOT EXECUTED",
        "kafka_broker_executed": "NOT EXECUTED",
        "scenario_count": len(results),
        "scenarios_passed": sum(1 for item in results if item["passed"]),
        "overall_passed": bool(results) and all(item["passed"] for item in results),
        "scenarios": results,
        "claim_limits": (
            "Local 127.0.0.1 loopback HTTP/thread measurements and a deterministic policy simulation only; "
            "not AWS WAF/API Gateway throughput, ECS autoscaling, RDS/DynamoDB/Kafka behavior, "
            "cloud SLO, production capacity or cost evidence."
        ),
    }
