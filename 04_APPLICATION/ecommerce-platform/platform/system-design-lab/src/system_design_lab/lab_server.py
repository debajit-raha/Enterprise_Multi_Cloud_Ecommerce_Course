"""Real 127.0.0.1 loopback HTTP backend and resilience gateway for reference 60.

Both servers bind only to 127.0.0.1 on ephemeral ports. The gateway makes real
HTTP calls to the loopback backend through bounded timeout, full-jitter retry,
circuit breaker and bulkhead primitives. Nothing in this module calls AWS,
WAF, API Gateway, Kafka, RDS, DynamoDB or any external host.
"""

from __future__ import annotations

import http.client
import json
import random
import socket
import threading
import time
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Mapping
from urllib.parse import parse_qs, urlencode, urlparse

from .primitives import Bulkhead, CircuitBreaker, TokenBucket, full_jitter_delay


class _LoopbackHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 128


class _JsonHandler(BaseHTTPRequestHandler):
    server_version = "SystemDesignLab/60"
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(
        self,
        status: int,
        payload: Mapping[str, Any],
        headers: Mapping[str, str] | None = None,
    ) -> None:
        body = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            for name, value in (headers or {}).items():
                self.send_header(name, str(value))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            return


def _parse_request(raw_path: str) -> tuple[str, dict[str, list[str]]]:
    parsed = urlparse(raw_path)
    return parsed.path, parse_qs(parsed.query)


def _first(query: Mapping[str, list[str]], key: str, default: str) -> str:
    values = query.get(key)
    return values[0] if values else default


class BackendState:
    """Synthetic downstream with controllable delay and repeated failures."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._attempts: dict[str, int] = {}

    def work(
        self,
        *,
        mode: str,
        key: str,
        fail_first: int,
        delay_ms: int,
    ) -> tuple[int, dict[str, Any]]:
        bounded_delay_ms = max(0, min(int(delay_ms), 2000))
        if bounded_delay_ms > 0:
            time.sleep(bounded_delay_ms / 1000.0)
        if mode == "fail":
            return 503, {"ok": False, "mode": "fail"}
        if mode == "slow":
            return 200, {"ok": True, "mode": "slow"}
        if mode == "flaky":
            with self._lock:
                attempt = self._attempts.get(key, 0) + 1
                self._attempts[key] = attempt
            if attempt <= max(0, int(fail_first)):
                return 503, {"ok": False, "mode": "flaky", "attempt": attempt}
            return 200, {"ok": True, "mode": "flaky", "attempt": attempt}
        return 200, {"ok": True, "mode": mode or "ok"}


def _backend_handler_factory(state: BackendState) -> type[BaseHTTPRequestHandler]:
    class BackendHandler(_JsonHandler):
        def do_GET(self) -> None:
            path, query = _parse_request(self.path)
            if path == "/health":
                self._send_json(200, {"status": "UP"})
                return
            if path == "/work":
                try:
                    fail_first = int(_first(query, "fail_first", "0"))
                    delay_ms = int(_first(query, "delay_ms", "0"))
                except ValueError:
                    self._send_json(400, {"error": "invalid_query"})
                    return
                status, payload = state.work(
                    mode=_first(query, "mode", "ok"),
                    key=_first(query, "key", "default"),
                    fail_first=fail_first,
                    delay_ms=delay_ms,
                )
                self._send_json(status, payload)
                return
            self._send_json(404, {"error": "not_found"})

        def do_POST(self) -> None:
            self._send_json(405, {"error": "method_not_allowed"})

    return BackendHandler


class BackendServer:
    """Disposable loopback backend lifecycle wrapper."""

    def __init__(self) -> None:
        self.state = BackendState()
        self._httpd = _LoopbackHTTPServer(
            ("127.0.0.1", 0),
            _backend_handler_factory(self.state),
        )
        self.host = str(self._httpd.server_address[0])
        self.port = int(self._httpd.server_address[1])
        if self.host != "127.0.0.1":
            raise RuntimeError("backend lab must bind to 127.0.0.1 only")
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            kwargs={"poll_interval": 0.01},
            name="sd60-backend",
            daemon=True,
        )

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> "BackendServer":
        self._thread.start()
        return self

    def close(self) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=2.0)


@dataclass(frozen=True)
class GatewayConfig:
    rate_limit_capacity: int = 10
    rate_limit_refill_per_second: float = 0.1
    rate_limit_retry_after_seconds: int = 1
    rate_limit_body: dict[str, str] = field(
        default_factory=lambda: {"error": "rate_limited", "message": "Too many requests"}
    )
    timeout_ms: int = 80
    max_attempts: int = 3
    base_delay_ms: float = 15.0
    max_delay_ms: float = 120.0
    total_budget_ms: int = 600
    circuit_failure_threshold: int = 3
    circuit_open_ms: int = 120
    half_open_max_calls: int = 1
    bulkhead_max_concurrent: int = 2
    bulkhead_max_queue: int = 2
    bulkhead_queue_timeout_ms: int = 250
    backpressure_retry_after_seconds: int = 1

    def __post_init__(self) -> None:
        if self.rate_limit_capacity < 1:
            raise ValueError("rate_limit_capacity must be >= 1")
        if self.timeout_ms < 1 or self.max_attempts < 1 or self.total_budget_ms < 1:
            raise ValueError("timeout, attempts and budget must be positive")
        if self.max_delay_ms < self.base_delay_ms:
            raise ValueError("max_delay_ms must be >= base_delay_ms")
        if self.circuit_failure_threshold < 1 or self.circuit_open_ms < 1:
            raise ValueError("circuit breaker settings must be positive")
        if self.bulkhead_max_concurrent < 1:
            raise ValueError("bulkhead_max_concurrent must be >= 1")

    @classmethod
    def from_policy(
        cls,
        policy: Mapping[str, Any],
        *,
        rate_limit_capacity_override: int | None = None,
        rate_limit_refill_override: float | None = None,
    ) -> "GatewayConfig":
        lab = policy["local_lab"]
        rate_limit = lab["rate_limit"]
        retry = lab["retry"]
        breaker = lab["circuit_breaker"]
        bulkhead = lab["bulkhead"]
        return cls(
            rate_limit_capacity=(
                int(rate_limit_capacity_override)
                if rate_limit_capacity_override is not None
                else int(rate_limit["capacity"])
            ),
            rate_limit_refill_per_second=(
                float(rate_limit_refill_override)
                if rate_limit_refill_override is not None
                else float(rate_limit["refill_per_second"])
            ),
            rate_limit_retry_after_seconds=int(rate_limit["retry_after_seconds"]),
            rate_limit_body=dict(rate_limit["body"]),
            timeout_ms=int(lab["upstream"]["timeout_ms"]),
            max_attempts=int(retry["max_attempts"]),
            base_delay_ms=float(retry["base_delay_ms"]),
            max_delay_ms=float(retry["max_delay_ms"]),
            total_budget_ms=int(retry["total_budget_ms"]),
            circuit_failure_threshold=int(breaker["failure_threshold"]),
            circuit_open_ms=int(breaker["open_ms"]),
            half_open_max_calls=int(breaker["half_open_max_calls"]),
            bulkhead_max_concurrent=int(bulkhead["max_concurrent"]),
            bulkhead_max_queue=int(bulkhead["max_queue"]),
            bulkhead_queue_timeout_ms=int(bulkhead["queue_timeout_ms"]),
            backpressure_retry_after_seconds=1,
        )


def _call_backend(
    host: str,
    port: int,
    query: Mapping[str, list[str]],
    timeout_s: float,
) -> tuple[int, dict[str, Any]]:
    passthrough = {
        "mode": _first(query, "mode", "ok"),
        "key": _first(query, "key", "default"),
        "fail_first": _first(query, "fail_first", "0"),
        "delay_ms": _first(query, "delay_ms", "0"),
    }
    path = "/work?" + urlencode(passthrough)
    connection = http.client.HTTPConnection(host, port, timeout=timeout_s)
    try:
        connection.request("GET", path, headers={"Connection": "close"})
        response = connection.getresponse()
        raw = response.read()
        status = int(response.status)
    finally:
        connection.close()
    if not raw:
        return status, {}
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        payload = {}
    return status, payload if isinstance(payload, dict) else {}


class GatewayState:
    """Shared rate-limit, retry, circuit, bulkhead and drain state."""

    def __init__(
        self,
        config: GatewayConfig,
        backend_host: str,
        backend_port: int,
        rng: random.Random | None = None,
    ) -> None:
        self.config = config
        self.backend_host = backend_host
        self.backend_port = int(backend_port)
        self.rng = rng
        self.token_bucket = TokenBucket(
            capacity=config.rate_limit_capacity,
            refill_per_second=config.rate_limit_refill_per_second,
            retry_after_seconds=config.rate_limit_retry_after_seconds,
        )
        self.circuit_breaker = CircuitBreaker(
            failure_threshold=config.circuit_failure_threshold,
            open_ms=config.circuit_open_ms,
            half_open_max_calls=config.half_open_max_calls,
        )
        self.bulkhead = Bulkhead(
            max_concurrent=config.bulkhead_max_concurrent,
            max_queue=config.bulkhead_max_queue,
            queue_timeout_ms=config.bulkhead_queue_timeout_ms,
        )
        self._rng_lock = threading.Lock()
        self._metrics_lock = threading.Lock()
        self._counters: dict[str, int] = {
            "rate_allowed": 0,
            "rate_rejected": 0,
            "resilient_success": 0,
            "resilient_failure": 0,
            "circuit_open_rejections": 0,
            "bulkhead_rejections": 0,
            "work_completed": 0,
            "work_rejected_drain": 0,
            "drain_triggered": 0,
        }
        self._in_flight_work = 0
        self._draining = False

    def delay_ms(self, attempt: int) -> float:
        with self._rng_lock:
            return full_jitter_delay(
                self.config.base_delay_ms,
                self.config.max_delay_ms,
                attempt,
                self.rng,
            )

    def increment(self, name: str, delta: int = 1) -> None:
        with self._metrics_lock:
            self._counters[name] = self._counters.get(name, 0) + delta

    def begin_work(self) -> None:
        with self._metrics_lock:
            self._in_flight_work += 1

    def end_work(self) -> None:
        with self._metrics_lock:
            self._in_flight_work = max(0, self._in_flight_work - 1)

    @property
    def draining(self) -> bool:
        with self._metrics_lock:
            return self._draining

    def start_drain(self) -> None:
        with self._metrics_lock:
            self._draining = True
            self._counters["drain_triggered"] = self._counters.get("drain_triggered", 0) + 1

    def metrics_snapshot(self) -> dict[str, Any]:
        with self._metrics_lock:
            snapshot: dict[str, Any] = dict(self._counters)
            snapshot["in_flight_work"] = self._in_flight_work
            snapshot["draining"] = self._draining
        snapshot["bulkhead"] = self.bulkhead.metrics()
        snapshot["circuit"] = self.circuit_breaker.snapshot()
        snapshot["rate_available_tokens"] = round(self.token_bucket.available_tokens(), 3)
        return snapshot


def _gateway_handler_factory(state: GatewayState) -> type[BaseHTTPRequestHandler]:
    class GatewayHandler(_JsonHandler):
        def _handle_resilient(self, query: Mapping[str, list[str]]) -> None:
            config = state.config
            admitted, waited_ms = state.bulkhead.try_acquire()
            if not admitted:
                state.increment("bulkhead_rejections")
                self._send_json(
                    503,
                    {
                        "error": "bulkhead_rejected",
                        "waited_ms": round(waited_ms, 3),
                    },
                    {"Retry-After": str(config.backpressure_retry_after_seconds)},
                )
                return
            try:
                deadline = time.perf_counter() + (config.total_budget_ms / 1000.0)
                attempts_made = 0
                last_error = "upstream_failed"
                for attempt in range(1, config.max_attempts + 1):
                    remaining = deadline - time.perf_counter()
                    if remaining <= 0:
                        last_error = "total_budget_exhausted"
                        break
                    if not state.circuit_breaker.allow():
                        if attempts_made == 0:
                            state.increment("circuit_open_rejections")
                            self._send_json(
                                503,
                                {"error": "circuit_open", "attempts": 0},
                                {"Retry-After": str(config.backpressure_retry_after_seconds)},
                            )
                            return
                        last_error = "circuit_open_after_failure"
                        break
                    attempts_made += 1
                    call_timeout_s = max(
                        0.001,
                        min(config.timeout_ms / 1000.0, remaining),
                    )
                    try:
                        status, payload = _call_backend(
                            state.backend_host,
                            state.backend_port,
                            query,
                            call_timeout_s,
                        )
                    except (TimeoutError, socket.timeout):
                        state.circuit_breaker.on_failure()
                        last_error = "upstream_timeout"
                    except (OSError, http.client.HTTPException):
                        state.circuit_breaker.on_failure()
                        last_error = "upstream_failed"
                    else:
                        if 200 <= status < 300:
                            state.circuit_breaker.on_success()
                            state.increment("resilient_success")
                            response = dict(payload)
                            response["attempts"] = attempts_made
                            self._send_json(200, response)
                            return
                        state.circuit_breaker.on_failure()
                        last_error = "upstream_failed"
                    if attempt == config.max_attempts:
                        break
                    backoff_ms = state.delay_ms(attempt)
                    now = time.perf_counter()
                    if now + (backoff_ms / 1000.0) >= deadline:
                        last_error = "retry_budget_exhausted"
                        break
                    if backoff_ms > 0:
                        time.sleep(backoff_ms / 1000.0)
                state.increment("resilient_failure")
                self._send_json(
                    503,
                    {"error": last_error, "attempts": attempts_made},
                    {"Retry-After": str(config.backpressure_retry_after_seconds)},
                )
            finally:
                state.bulkhead.release()

        def do_GET(self) -> None:
            path, query = _parse_request(self.path)
            config = state.config
            if path == "/health/live":
                self._send_json(200, {"status": "UP"})
                return
            if path == "/health/ready":
                if state.draining:
                    self._send_json(503, {"status": "DRAINING"})
                else:
                    self._send_json(200, {"status": "UP"})
                return
            if path == "/metrics":
                self._send_json(200, state.metrics_snapshot())
                return
            if path == "/v1/limited":
                allowed, retry_after = state.token_bucket.try_acquire()
                if allowed:
                    state.increment("rate_allowed")
                    self._send_json(200, {"status": "allowed"})
                    return
                state.increment("rate_rejected")
                self._send_json(
                    429,
                    dict(config.rate_limit_body),
                    {"Retry-After": str(retry_after)},
                )
                return
            if path == "/v1/work":
                if state.draining:
                    state.increment("work_rejected_drain")
                    self._send_json(
                        503,
                        {"error": "draining"},
                        {"Retry-After": str(config.backpressure_retry_after_seconds)},
                    )
                    return
                try:
                    delay_ms = max(0, min(int(_first(query, "delay_ms", "0")), 2000))
                except ValueError:
                    self._send_json(400, {"error": "invalid_query"})
                    return
                state.begin_work()
                try:
                    if delay_ms > 0:
                        time.sleep(delay_ms / 1000.0)
                    state.increment("work_completed")
                    self._send_json(200, {"status": "completed", "work_ms": delay_ms})
                finally:
                    state.end_work()
                return
            if path == "/v1/resilient":
                if state.draining:
                    state.increment("work_rejected_drain")
                    self._send_json(
                        503,
                        {"error": "draining"},
                        {"Retry-After": str(config.backpressure_retry_after_seconds)},
                    )
                    return
                self._handle_resilient(query)
                return
            self._send_json(404, {"error": "not_found"})

        def do_POST(self) -> None:
            path, _query = _parse_request(self.path)
            if path == "/drain":
                content_length = int(self.headers.get("Content-Length", "0") or "0")
                if content_length > 0:
                    self.rfile.read(min(content_length, 1024))
                state.start_drain()
                self._send_json(200, {"status": "draining"})
                return
            self._send_json(404, {"error": "not_found"})

    return GatewayHandler


class GatewayServer:
    """Disposable loopback resilience gateway lifecycle wrapper."""

    def __init__(
        self,
        backend: BackendServer,
        config: GatewayConfig,
        *,
        rng: random.Random | None = None,
    ) -> None:
        self.config = config
        self.state = GatewayState(config, backend.host, backend.port, rng=rng)
        self._httpd = _LoopbackHTTPServer(
            ("127.0.0.1", 0),
            _gateway_handler_factory(self.state),
        )
        self.host = str(self._httpd.server_address[0])
        self.port = int(self._httpd.server_address[1])
        if self.host != "127.0.0.1":
            raise RuntimeError("gateway lab must bind to 127.0.0.1 only")
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            kwargs={"poll_interval": 0.01},
            name="sd60-gateway",
            daemon=True,
        )

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> "GatewayServer":
        self._thread.start()
        return self

    def close(self) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=2.0)
