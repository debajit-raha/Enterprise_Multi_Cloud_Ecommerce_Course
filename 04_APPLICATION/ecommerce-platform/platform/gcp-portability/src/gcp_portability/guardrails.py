"""Shared fail-closed transport and telemetry sanitization guardrails.

No live HTTP client is implemented in this module. Adapters accept an injected
transport implementing the small protocol below; the default transport raises
``CloudExecutionBlocked`` so accidental GCP calls fail closed.
"""

from __future__ import annotations

import math
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Mapping, Protocol

from .contracts import AdapterValidationError, CloudExecutionBlocked

STORAGE_RESOURCE = "https://www.googleapis.com/auth/devstorage.read_write"
PUBSUB_RESOURCE = "https://www.googleapis.com/auth/pubsub"
MONITORING_RESOURCE = "https://www.googleapis.com/auth/monitoring.write"
METADATA_TOKEN_ENDPOINT = "http://metadata.google.internal/computeMetadata/v1/instance/service-accounts"
ALLOWED_TOKEN_RESOURCES = frozenset({STORAGE_RESOURCE, PUBSUB_RESOURCE, MONITORING_RESOURCE})

SENSITIVE_KEY_FRAGMENTS = (
    "password",
    "passwd",
    "secret",
    "token",
    "authorization",
    "cookie",
    "card",
    "cvv",
    "pan",
    "email",
    "phone",
    "ssn",
    "session",
    "connectionstring",
    "privatekey",
)
EMAIL_PATTERN = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
BEARER_PATTERN = re.compile(r"(?i)\bBearer\s+[A-Za-z0-9._~+/-]+=*")
JWT_PATTERN = re.compile(r"\beyJ[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\b")
KEY_VALUE_SECRET_PATTERN = re.compile(r"(?i)\b(password|passwd|secret|token)\s*[=:]\s*\S+")
KEY_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{0,63}$")
EVENT_NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{0,127}$")
TRACE_ID_PATTERN = re.compile(r"^[0-9a-f]{32}$")
SPAN_ID_PATTERN = re.compile(r"^[0-9a-f]{16}$")


@dataclass(frozen=True)
class HttpResponse:
    """Minimal transport response used by contract tests."""

    status: int
    headers: Mapping[str, str] = field(default_factory=dict)
    body: bytes = b""

    def header(self, name: str, default: str | None = None) -> str | None:
        target = name.lower()
        for key, value in self.headers.items():
            if key.lower() == target:
                return value
        return default


class HttpTransport(Protocol):
    """Injected HTTP transport protocol; no live implementation ships here."""

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout_seconds: float = 10.0,
    ) -> HttpResponse:
        """Execute a transport request."""


class FailClosedHttpTransport:
    """Default transport that prevents accidental outbound GCP calls."""

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout_seconds: float = 10.0,
    ) -> HttpResponse:
        raise CloudExecutionBlocked(
            "No local/approved GCP transport injected; refusing outbound call "
            f"({method} {url})"
        )


def utc_now(clock: Any | None = None) -> datetime:
    """Return an aware UTC timestamp from a clock or the system UTC clock."""

    value = clock() if clock is not None else datetime.now(timezone.utc)
    if value.tzinfo is None:
        raise AdapterValidationError("clock must return timezone-aware datetimes")
    return value.astimezone(timezone.utc)


def ensure_aware_utc(value: datetime, label: str) -> datetime:
    """Validate and normalize a timezone-aware datetime to UTC."""

    if not isinstance(value, datetime) or value.tzinfo is None:
        raise AdapterValidationError(f"{label} must be timezone-aware")
    return value.astimezone(timezone.utc)


def sanitize_telemetry_attributes(
    attributes: Mapping[str, Any],
    *,
    max_attributes: int = 32,
    max_value_length: int = 512,
) -> dict[str, str | int | float | bool]:
    """Limit cardinality and redact secret/PII-like telemetry attribute values."""

    if not isinstance(attributes, Mapping):
        raise AdapterValidationError("telemetry attributes must be a mapping")
    if len(attributes) > max_attributes:
        raise AdapterValidationError(
            f"telemetry attributes exceed max_attributes={max_attributes}"
        )
    cleaned: dict[str, str | int | float | bool] = {}
    for raw_key, raw_value in attributes.items():
        if not isinstance(raw_key, str) or not KEY_PATTERN.match(raw_key):
            raise AdapterValidationError(
                "telemetry attribute keys must match [A-Za-z][A-Za-z0-9_.-]{0,63}"
            )
        key = raw_key
        lower_key = key.lower().replace("_", "").replace(".", "").replace("-", "")
        if any(fragment in lower_key for fragment in SENSITIVE_KEY_FRAGMENTS):
            cleaned[key] = "[REDACTED]"
            continue
        if isinstance(raw_value, bool):
            cleaned[key] = raw_value
        elif isinstance(raw_value, int):
            cleaned[key] = raw_value
        elif isinstance(raw_value, float):
            if not math.isfinite(raw_value):
                raise AdapterValidationError("telemetry float attributes must be finite")
            cleaned[key] = raw_value
        elif isinstance(raw_value, str):
            value = raw_value
            value = JWT_PATTERN.sub("[REDACTED_TOKEN]", value)
            value = BEARER_PATTERN.sub("Bearer [REDACTED]", value)
            value = KEY_VALUE_SECRET_PATTERN.sub(lambda match: f"{match.group(1)}=[REDACTED]", value)
            value = EMAIL_PATTERN.sub("[REDACTED_EMAIL]", value)
            if len(value) > max_value_length:
                suffix = "...[TRUNCATED]"
                value = value[: max_value_length - len(suffix)] + suffix
            cleaned[key] = value
        else:
            raise AdapterValidationError(
                "telemetry attribute values must be str, int, float or bool"
            )
    return cleaned


def validate_telemetry_event_parts(
    kind: str,
    name: str,
    trace_id: str | None,
    span_id: str | None,
) -> None:
    """Validate portable telemetry identifiers before provider mapping."""

    if kind not in {"log", "metric", "trace"}:
        raise AdapterValidationError("telemetry kind must be log, metric or trace")
    if not isinstance(name, str) or not EVENT_NAME_PATTERN.match(name):
        raise AdapterValidationError(
            "telemetry name must match [A-Za-z][A-Za-z0-9_.-]{0,127}"
        )
    if trace_id is not None and (not isinstance(trace_id, str) or not TRACE_ID_PATTERN.match(trace_id)):
        raise AdapterValidationError("trace_id must be 32 lowercase hex characters")
    if span_id is not None and (not isinstance(span_id, str) or not SPAN_ID_PATTERN.match(span_id)):
        raise AdapterValidationError("span_id must be 16 lowercase hex characters")
