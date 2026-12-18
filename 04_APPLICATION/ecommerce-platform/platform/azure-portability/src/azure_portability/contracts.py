"""Provider-neutral ports for storage, messaging, identity and observability.

These contracts intentionally contain no Azure SDK types. Provider adapters
implement them using native services, and contract tests exercise the same
behaviour with injected fake transports only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Mapping, Protocol, Sequence, runtime_checkable


class AdapterValidationError(ValueError):
    """Raised when an adapter input violates a bounded contract."""


class CloudExecutionBlocked(RuntimeError):
    """Raised by the fail-closed transport when no local fake transport is injected."""


class NotFoundError(LookupError):
    """Raised when a storage object or provider resource does not exist."""


class IntegrityError(RuntimeError):
    """Raised when downloaded bytes do not match recorded integrity metadata."""


class ProviderResponseError(RuntimeError):
    """Raised for an unexpected provider transport response without leaking credentials."""

    def __init__(self, status: int, operation: str, detail: str = "") -> None:
        self.status = status
        self.operation = operation
        self.detail = detail[:200]
        message = f"{operation} failed with provider status {status}"
        if self.detail:
            message = f"{message}: {self.detail}"
        super().__init__(message)


@dataclass(frozen=True)
class StoredObject:
    """Metadata for an object stored through an object-storage port."""

    key: str
    size_bytes: int
    sha256: str
    content_type: str = "application/octet-stream"
    version_id: str | None = None
    etag: str | None = None


@dataclass(frozen=True)
class AccessToken:
    """Short-lived bearer token; token text is excluded from repr output."""

    token: str = field(repr=False)
    resource: str
    expires_on: datetime
    token_type: str = "Bearer"

    def __post_init__(self) -> None:
        if not self.token or not self.token_type:
            raise AdapterValidationError("access token and token type must be non-empty")
        if self.expires_on.tzinfo is None:
            raise AdapterValidationError("access token expiry must be timezone-aware")


@dataclass(frozen=True)
class IdentityDescriptor:
    """Non-secret description of the active workload identity."""

    provider: str
    credential_kind: str
    client_id: str | None = None


@runtime_checkable
class TokenProvider(Protocol):
    """Supplies short-lived tokens for a provider resource audience."""

    def get_token(self, resource: str) -> AccessToken:
        """Return a cached or freshly acquired access token."""

    def identity(self) -> IdentityDescriptor:
        """Describe the identity without exposing secret material."""


@runtime_checkable
class ObjectStoragePort(Protocol):
    """Portable object-storage behaviour used by the portability slice."""

    def put_object(
        self,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
        metadata: Mapping[str, str] | None = None,
    ) -> StoredObject:
        """Store bytes and return deterministic metadata."""

    def get_object(self, key: str) -> tuple[bytes, StoredObject]:
        """Read stored bytes and verify integrity metadata."""

    def delete_object(self, key: str) -> bool:
        """Delete an object idempotently; return True when an object was removed."""


@dataclass(frozen=True)
class ReceivedMessage:
    """A message locked for processing by a consumer."""

    message_id: str
    body: bytes
    content_type: str
    lock_token: str
    locked_until: datetime
    correlation_id: str | None = None
    properties: Mapping[str, str] = field(default_factory=dict)
    delivery_count: int = 1
    settlement_url: str | None = None


@runtime_checkable
class MessageBusPort(Protocol):
    """Portable brokered-messaging behaviour with explicit settlement."""

    def send(
        self,
        queue: str,
        body: bytes,
        content_type: str = "application/json",
        message_id: str | None = None,
        correlation_id: str | None = None,
        properties: Mapping[str, str] | None = None,
    ) -> str:
        """Send a message and return the provider message identifier."""

    def receive(self, queue: str, max_messages: int = 1, timeout_seconds: int = 0) -> Sequence[ReceivedMessage]:
        """Peek-lock up to max_messages from a queue."""

    def complete(self, queue: str, received: ReceivedMessage) -> None:
        """Settle a processed message."""

    def abandon(self, queue: str, received: ReceivedMessage) -> None:
        """Release a message lock so it can be retried."""

    def dead_letter(self, queue: str, received: ReceivedMessage, reason: str, description: str) -> None:
        """Move a message to the dead-letter queue with an auditable reason."""


@dataclass(frozen=True)
class TelemetryEvent:
    """Portable telemetry event passed to provider observability adapters."""

    kind: str
    name: str
    timestamp: datetime
    attributes: Mapping[str, Any] = field(default_factory=dict)
    trace_id: str | None = None
    span_id: str | None = None

    def __post_init__(self) -> None:
        if self.timestamp.tzinfo is None:
            raise AdapterValidationError("telemetry timestamp must be timezone-aware")


@runtime_checkable
class TelemetryPort(Protocol):
    """Portable telemetry emission contract."""

    def emit(self, event: TelemetryEvent) -> Mapping[str, Any]:
        """Validate, sanitize and forward a telemetry event."""
