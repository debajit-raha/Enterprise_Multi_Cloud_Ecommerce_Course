"""Bounded resilience primitives used by the local loopback target.

These classes model rate limiting, exponential retry with full jitter, a
three-state circuit breaker and a bounded-concurrency/queue bulkhead. They are
real thread-safe local implementations used by the 127.0.0.1 lab server; they
are not production middleware, not AWS WAF/API Gateway behavior and not
evidence of deployed system behavior.
"""

from __future__ import annotations

import math
import random
import threading
import time
from typing import Callable


class TokenBucket:
    """Thread-safe token bucket with an explicit Retry-After value."""

    def __init__(
        self,
        capacity: int,
        refill_per_second: float,
        retry_after_seconds: int = 1,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if refill_per_second < 0:
            raise ValueError("refill_per_second must be >= 0")
        self.capacity = int(capacity)
        self.refill_per_second = float(refill_per_second)
        self.retry_after_seconds = max(1, int(retry_after_seconds))
        self._clock = clock
        self._tokens = float(self.capacity)
        self._updated_at = float(self._clock())
        self._lock = threading.Lock()

    def _refill(self) -> None:
        now = float(self._clock())
        elapsed = max(0.0, now - self._updated_at)
        if elapsed > 0 and self.refill_per_second > 0:
            self._tokens = min(
                float(self.capacity),
                self._tokens + elapsed * self.refill_per_second,
            )
        self._updated_at = now

    def try_acquire(self) -> tuple[bool, int]:
        with self._lock:
            self._refill()
            if self._tokens >= 1.0:
                self._tokens -= 1.0
                return True, 0
            return False, self.retry_after_seconds

    def available_tokens(self) -> float:
        with self._lock:
            self._refill()
            return self._tokens


def full_jitter_delay(
    base_delay_ms: float,
    max_delay_ms: float,
    attempt: int,
    rng: random.Random | None = None,
) -> float:
    """Return a bounded exponential-backoff delay with full jitter.

    Cap for 1-based attempt N is min(max_delay_ms, base * 2**(N-1)); the
    actual sleep is uniform in [0, cap]. Bounded full jitter avoids retry
    storms that linear or synchronized exponential backoff can create.
    """

    if base_delay_ms < 0 or max_delay_ms < 0:
        raise ValueError("retry delays must be non-negative")
    normalised_attempt = max(1, int(attempt))
    cap = min(float(max_delay_ms), float(base_delay_ms) * (2 ** (normalised_attempt - 1)))
    if cap <= 0:
        return 0.0
    generator = rng if rng is not None else random
    return float(generator.uniform(0.0, cap))


class CircuitBreaker:
    """Closed -> Open -> Half-open circuit breaker with a bounded probe."""

    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

    def __init__(
        self,
        failure_threshold: int,
        open_ms: int,
        half_open_max_calls: int = 1,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if failure_threshold < 1:
            raise ValueError("failure_threshold must be >= 1")
        if open_ms < 1:
            raise ValueError("open_ms must be >= 1")
        if half_open_max_calls < 1:
            raise ValueError("half_open_max_calls must be >= 1")
        self.failure_threshold = int(failure_threshold)
        self.open_ms = int(open_ms)
        self.half_open_max_calls = int(half_open_max_calls)
        self._clock = clock
        self._state = self.CLOSED
        self._failures = 0
        self._opened_at = 0.0
        self._half_open_calls = 0
        self._lock = threading.Lock()

    def _refresh_locked(self) -> None:
        if (
            self._state == self.OPEN
            and (float(self._clock()) - self._opened_at) * 1000.0
            >= float(self.open_ms) - 1e-6
        ):
            self._state = self.HALF_OPEN
            self._half_open_calls = 0

    def allow(self) -> bool:
        with self._lock:
            self._refresh_locked()
            if self._state == self.OPEN:
                return False
            if self._state == self.HALF_OPEN:
                if self._half_open_calls >= self.half_open_max_calls:
                    return False
                self._half_open_calls += 1
            return True

    def on_success(self) -> None:
        with self._lock:
            self._state = self.CLOSED
            self._failures = 0
            self._half_open_calls = 0

    def on_failure(self) -> None:
        with self._lock:
            if self._state == self.HALF_OPEN:
                self._failures = max(self.failure_threshold, self._failures + 1)
                self._state = self.OPEN
                self._opened_at = float(self._clock())
                self._half_open_calls = 0
                return
            self._failures += 1
            if self._failures >= self.failure_threshold:
                self._state = self.OPEN
                self._opened_at = float(self._clock())
                self._half_open_calls = 0

    def snapshot(self) -> dict[str, object]:
        with self._lock:
            self._refresh_locked()
            return {
                "state": self._state,
                "failures": self._failures,
                "half_open_calls": self._half_open_calls,
            }


class Bulkhead:
    """Bounded concurrency plus a bounded wait queue.

    A call either takes an active slot immediately, waits in the short bounded
    queue for an active slot, or is rejected quickly when the queue is full or
    the queue timeout expires. This provides backpressure instead of an
    unbounded queue of pending downstream calls.
    """

    def __init__(self, max_concurrent: int, max_queue: int, queue_timeout_ms: int) -> None:
        if max_concurrent < 1:
            raise ValueError("max_concurrent must be >= 1")
        if max_queue < 0:
            raise ValueError("max_queue must be >= 0")
        if queue_timeout_ms < 0:
            raise ValueError("queue_timeout_ms must be >= 0")
        self.max_concurrent = int(max_concurrent)
        self.max_queue = int(max_queue)
        self.queue_timeout_ms = int(queue_timeout_ms)
        self._active_sem = threading.Semaphore(self.max_concurrent)
        self._queue_sem = threading.Semaphore(max(1, self.max_queue))
        self._queue_enabled = self.max_queue > 0
        self._metrics_lock = threading.Lock()
        self._active = 0
        self._queued = 0
        self._rejected = 0
        self._admitted = 0

    def _update(
        self,
        *,
        active: int = 0,
        queued: int = 0,
        rejected: int = 0,
        admitted: int = 0,
    ) -> None:
        with self._metrics_lock:
            self._active += active
            self._queued += queued
            self._rejected += rejected
            self._admitted += admitted

    def try_acquire(self) -> tuple[bool, float]:
        started = time.monotonic()
        if self._active_sem.acquire(blocking=False):
            self._update(active=1, admitted=1)
            return True, 0.0
        if not self._queue_enabled:
            self._update(rejected=1)
            return False, (time.monotonic() - started) * 1000.0
        if not self._queue_sem.acquire(blocking=False):
            self._update(rejected=1)
            return False, (time.monotonic() - started) * 1000.0
        self._update(queued=1)
        acquired = False
        try:
            acquired = self._active_sem.acquire(timeout=self.queue_timeout_ms / 1000.0)
            if acquired:
                self._update(active=1, admitted=1)
                return True, (time.monotonic() - started) * 1000.0
            self._update(rejected=1)
            return False, (time.monotonic() - started) * 1000.0
        finally:
            self._queue_sem.release()
            self._update(queued=-1)

    def release(self) -> None:
        self._active_sem.release()
        self._update(active=-1)

    def metrics(self) -> dict[str, int]:
        with self._metrics_lock:
            return {
                "active": self._active,
                "queued": self._queued,
                "rejected": self._rejected,
                "admitted": self._admitted,
            }


def percentile(sorted_values: list[float], percentile_value: float) -> float:
    """Nearest-rank percentile; helper for local measured latency summaries."""

    if not sorted_values:
        raise ValueError("cannot compute percentile of empty values")
    if not 0.0 <= percentile_value <= 100.0:
        raise ValueError("percentile must be between 0 and 100")
    rank = max(1, math.ceil((percentile_value / 100.0) * len(sorted_values)))
    return float(sorted_values[min(rank, len(sorted_values)) - 1])
