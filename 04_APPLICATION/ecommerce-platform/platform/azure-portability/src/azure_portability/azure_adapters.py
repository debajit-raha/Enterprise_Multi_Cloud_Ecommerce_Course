"""Provider-native Azure adapter implementations with injected transports.

These adapters encode candidate Azure Blob Storage, Service Bus, Entra managed
identity and Azure Monitor/OTel mapping contracts. They never perform live
Azure calls: all network operations go through an injected transport and the
default HTTP transport fails closed. Local tests use fake transports only.
"""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
from typing import Any, Callable, Mapping, Protocol
from urllib.parse import quote, urlencode

from .contracts import (
    AccessToken,
    AdapterValidationError,
    IdentityDescriptor,
    IntegrityError,
    NotFoundError,
    ProviderResponseError,
    ReceivedMessage,
    StoredObject,
    TelemetryEvent,
)
from .guardrails import (
    EVENT_NAME_PATTERN,
    FailClosedHttpTransport,
    HttpTransport,
    IMDS_ENDPOINT,
    SERVICEBUS_RESOURCE,
    STORAGE_RESOURCE,
    ensure_aware_utc,
    sanitize_telemetry_attributes,
    utc_now,
    validate_telemetry_event_parts,
)

BLOB_API_VERSION = "2021-12-02"
ACCOUNT_PATTERN = re.compile(r"^[a-z0-9]{3,24}$")
CONTAINER_PATTERN = re.compile(r"^[a-z0-9](?:[a-z0-9-]{1,61}[a-z0-9])$")
RESOURCE_PATTERN = re.compile(r"^https://[A-Za-z0-9.-]+(?:/[A-Za-z0-9._/-]*)?$")
GUID_PATTERN = re.compile(r"^[0-9a-fA-F]{8}-(?:[0-9a-fA-F]{4}-){3}[0-9a-fA-F]{12}$")
NAMESPACE_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9-]{4,48}[A-Za-z0-9]$")
SERVICE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{2,63}$")


class ServiceBusTransport(Protocol):
    """Provider-specific broker transport injected into the Service Bus adapter.

    A production transport (AMQP/REST SDK) is intentionally not included; the
    local contract suite injects a deterministic fake transport.
    """

    def send(
        self,
        namespace: str,
        queue: str,
        *,
        message_id: str,
        body: bytes,
        content_type: str,
        correlation_id: str | None,
        properties: Mapping[str, str],
    ) -> None:
        """Submit a message to the queue."""

    def peek_lock(
        self,
        namespace: str,
        queue: str,
        timeout_seconds: int,
    ) -> "TransportReceivedMessage | None":
        """Lock and return one message or None when the queue is empty."""

    def settle(
        self,
        namespace: str,
        queue: str,
        received: "TransportReceivedMessage",
        action: str,
        *,
        reason: str = "",
        description: str = "",
    ) -> None:
        """Complete, abandon or dead-letter a locked message."""


@dataclass(frozen=True)
class TransportReceivedMessage:
    """Broker-side locked message returned by a Service Bus transport."""

    message_id: str
    body: bytes
    content_type: str
    lock_token: str
    locked_until: datetime
    correlation_id: str | None = None
    properties: Mapping[str, str] = field(default_factory=dict)
    delivery_count: int = 1
    settlement_url: str | None = None


class FailClosedServiceBusTransport:
    """Default broker transport that prevents accidental outbound calls."""

    def send(self, namespace: str, queue: str, **kwargs: Any) -> None:
        raise _blocked("Service Bus send")

    def peek_lock(self, namespace: str, queue: str, timeout_seconds: int) -> TransportReceivedMessage | None:
        raise _blocked("Service Bus peek-lock")

    def settle(self, namespace: str, queue: str, received: TransportReceivedMessage, action: str, **kwargs: Any) -> None:
        raise _blocked(f"Service Bus {action}")


def _blocked(operation: str) -> Exception:
    from .contracts import CloudExecutionBlocked

    return CloudExecutionBlocked(
        f"No local/approved Service Bus transport injected; refusing {operation}"
    )


class AzureManagedIdentityTokenProvider:
    """Entra managed-identity token provider over the Azure IMDS endpoint contract.

    No live HTTP transport is bundled. With the default fail-closed transport,
    any token request raises ``CloudExecutionBlocked``. Tests inject a fake
    transport implementing the IMDS JSON response contract.
    """

    def __init__(
        self,
        *,
        client_id: str | None = None,
        transport: HttpTransport | None = None,
        clock: Callable[[], datetime] | None = None,
        endpoint: str = IMDS_ENDPOINT,
        api_version: str = "2018-02-01",
        refresh_skew_seconds: int = 300,
        timeout_seconds: float = 2.0,
    ) -> None:
        if client_id is not None and (not isinstance(client_id, str) or not GUID_PATTERN.match(client_id)):
            raise AdapterValidationError("client_id must be a GUID for user-assigned managed identity")
        if endpoint != IMDS_ENDPOINT:
            raise AdapterValidationError(
                "endpoint must be the Azure IMDS managed identity endpoint; no arbitrary host is allowed"
            )
        if api_version != "2018-02-01":
            raise AdapterValidationError("only the documented IMDS api-version 2018-02-01 is accepted")
        if refresh_skew_seconds < 0 or refresh_skew_seconds > 3600:
            raise AdapterValidationError("refresh_skew_seconds must be between 0 and 3600")
        if timeout_seconds <= 0 or timeout_seconds > 10:
            raise AdapterValidationError("timeout_seconds must be > 0 and <= 10")
        self._client_id = client_id
        self._transport: HttpTransport = transport or FailClosedHttpTransport()
        self._clock = clock
        self._endpoint = endpoint
        self._api_version = api_version
        self._refresh_skew = timedelta(seconds=refresh_skew_seconds)
        self._timeout_seconds = timeout_seconds
        self._cache: dict[str, AccessToken] = {}

    def identity(self) -> IdentityDescriptor:
        return IdentityDescriptor(
            provider="azure-entra-id",
            credential_kind=(
                "user_assigned_managed_identity"
                if self._client_id
                else "system_assigned_managed_identity"
            ),
            client_id=self._client_id,
        )

    def invalidate(self) -> None:
        """Drop cached tokens, for example after a 401 from a workload."""

        self._cache.clear()

    def _token_url(self, resource: str) -> str:
        if not isinstance(resource, str) or not RESOURCE_PATTERN.match(resource):
            raise AdapterValidationError("resource must be an https audience URI without query or fragment")
        params: dict[str, str] = {
            "api-version": self._api_version,
            "resource": resource,
        }
        if self._client_id is not None:
            params["client_id"] = self._client_id
        return f"{self._endpoint}?{urlencode(params)}"

    def get_token(self, resource: str) -> AccessToken:
        now = utc_now(self._clock)
        cached = self._cache.get(resource)
        if cached is not None and cached.expires_on - self._refresh_skew > now:
            return cached
        url = self._token_url(resource)
        response = self._transport.request(
            "GET",
            url,
            headers={"Metadata": "true", "Accept": "application/json"},
            body=None,
            timeout_seconds=self._timeout_seconds,
        )
        if response.status != 200:
            raise ProviderResponseError(response.status, "managed identity token")
        try:
            payload = json.loads(response.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ProviderResponseError(500, "managed identity token", "invalid JSON payload") from error
        if not isinstance(payload, dict):
            raise ProviderResponseError(500, "managed identity token", "payload is not an object")
        token_text = payload.get("access_token")
        expires_raw = payload.get("expires_on")
        token_type = payload.get("token_type", "Bearer")
        returned_resource = payload.get("resource")
        if not isinstance(token_text, str) or len(token_text) < 16:
            raise ProviderResponseError(500, "managed identity token", "missing or malformed access_token")
        if not isinstance(token_type, str) or token_type.lower() != "bearer":
            raise ProviderResponseError(500, "managed identity token", "unexpected token_type")
        try:
            expires_epoch = int(str(expires_raw))
        except (TypeError, ValueError) as error:
            raise ProviderResponseError(500, "managed identity token", "invalid expires_on") from error
        expires_on = datetime.fromtimestamp(expires_epoch, tz=timezone.utc)
        if expires_on <= now:
            raise ProviderResponseError(401, "managed identity token", "IMDS returned an expired token")
        if returned_resource is not None:
            if not isinstance(returned_resource, str) or returned_resource.rstrip("/") != resource.rstrip("/"):
                raise ProviderResponseError(500, "managed identity token", "returned resource does not match request")
        token = AccessToken(
            token=token_text,
            resource=resource,
            expires_on=expires_on,
            token_type="Bearer",
        )
        self._cache[resource] = token
        return token


class AzureBlobStorageAdapter:
    """Azure Blob Storage adapter using Entra OAuth bearer tokens only.

    Shared-key/SAS authorization is deliberately unsupported. The adapter
    builds Blob REST requests and validates/sanitizes responses through an
    injected HTTP transport; tests use a fake transport with no Azure calls.
    """

    def __init__(
        self,
        *,
        account_name: str,
        container_name: str,
        token_provider: AzureManagedIdentityTokenProvider,
        transport: HttpTransport | None = None,
        clock: Callable[[], datetime] | None = None,
        api_version: str = BLOB_API_VERSION,
        endpoint_suffix: str = "core.windows.net",
    ) -> None:
        if not isinstance(account_name, str) or not ACCOUNT_PATTERN.match(account_name):
            raise AdapterValidationError("account_name must be 3-24 lowercase alphanumeric characters")
        if not isinstance(container_name, str) or not CONTAINER_PATTERN.match(container_name):
            raise AdapterValidationError("container_name must be a valid private Blob container name")
        if not isinstance(api_version, str) or not re.match(r"^[0-9]{4}-[0-9]{2}-[0-9]{2}$", api_version):
            raise AdapterValidationError("api_version must be YYYY-MM-DD")
        if not isinstance(endpoint_suffix, str) or not re.match(r"^[a-z0-9.-]+$", endpoint_suffix):
            raise AdapterValidationError("endpoint_suffix is invalid")
        if token_provider is None:
            raise AdapterValidationError("token_provider is required")
        self._account_name = account_name
        self._container_name = container_name
        self._tokens = token_provider
        self._transport: HttpTransport = transport or FailClosedHttpTransport()
        self._clock = clock
        self._api_version = api_version
        self._base_url = f"https://{account_name}.blob.{endpoint_suffix}/{container_name}"

    def _url_for(self, key: str) -> str:
        if not isinstance(key, str) or not key or len(key) > 1024:
            raise AdapterValidationError("object key must be a non-empty string up to 1024 characters")
        if key.startswith("/") or "\\" in key or "\x00" in key:
            raise AdapterValidationError("object key must be a relative POSIX-style path")
        parts = key.split("/")
        if any(part in {"", ".", ".."} for part in parts):
            raise AdapterValidationError("object key must not contain empty, dot or parent segments")
        encoded = "/".join(quote(part, safe="-_.~") for part in parts)
        return f"{self._base_url}/{encoded}"

    def _headers(self, extra: Mapping[str, str] | None = None) -> dict[str, str]:
        token = self._tokens.get_token(STORAGE_RESOURCE)
        if token.token_type.lower() != "bearer":
            raise ProviderResponseError(401, "blob authorize", "bearer token required")
        if token.expires_on <= utc_now(self._clock):
            raise ProviderResponseError(401, "blob authorize", "token is expired")
        now = utc_now(self._clock)
        headers = {
            "Authorization": f"Bearer {token.token}",
            "x-ms-version": self._api_version,
            "x-ms-date": format_datetime(now, usegmt=True),
        }
        if extra:
            headers.update(extra)
        return headers

    def put_object(
        self,
        key: str,
        data: bytes,
        content_type: str = "application/octet-stream",
        metadata: Mapping[str, str] | None = None,
    ) -> StoredObject:
        if not isinstance(data, (bytes, bytearray)):
            raise AdapterValidationError("object data must be bytes")
        if not isinstance(content_type, str) or not content_type or "\r" in content_type or "\n" in content_type:
            raise AdapterValidationError("content_type must be a single-line non-empty string")
        headers = {
            "x-ms-blob-type": "BlockBlob",
            "Content-Type": content_type,
            "Content-Length": str(len(data)),
        }
        if metadata:
            if len(metadata) > 16:
                raise AdapterValidationError("metadata supports at most 16 entries")
            for raw_name, raw_value in metadata.items():
                if not isinstance(raw_name, str) or not re.match(r"^[A-Za-z_][A-Za-z0-9_]{0,63}$", raw_name):
                    raise AdapterValidationError("metadata names must be identifier-like")
                if raw_name.lower() == "sha256":
                    raise AdapterValidationError("metadata key sha256 is reserved for integrity")
                if not isinstance(raw_value, str) or len(raw_value) > 256 or "\r" in raw_value or "\n" in raw_value:
                    raise AdapterValidationError("metadata values must be single-line strings up to 256 characters")
                headers[f"x-ms-meta-{raw_name.lower()}"] = raw_value
        digest = hashlib.sha256(bytes(data)).hexdigest()
        headers["x-ms-meta-sha256"] = digest
        url = self._url_for(key)
        response = self._transport.request(
            "PUT",
            url,
            headers=self._headers(headers),
            body=bytes(data),
            timeout_seconds=30.0,
        )
        if response.status != 201:
            raise ProviderResponseError(response.status, "blob put_object")
        return StoredObject(
            key=key,
            size_bytes=len(data),
            sha256=digest,
            content_type=content_type,
            version_id=response.header("x-ms-version-id"),
            etag=response.header("etag"),
        )

    def get_object(self, key: str) -> tuple[bytes, StoredObject]:
        url = self._url_for(key)
        response = self._transport.request(
            "GET",
            url,
            headers=self._headers(),
            body=None,
            timeout_seconds=30.0,
        )
        if response.status == 404:
            raise NotFoundError(key)
        if response.status != 200:
            raise ProviderResponseError(response.status, "blob get_object")
        body = bytes(response.body)
        actual_digest = hashlib.sha256(body).hexdigest()
        recorded_digest = response.header("x-ms-meta-sha256")
        if recorded_digest is not None and recorded_digest.lower() != actual_digest:
            raise IntegrityError(f"blob integrity check failed for {key}")
        content_type = response.header("content-type") or "application/octet-stream"
        return body, StoredObject(
            key=key,
            size_bytes=len(body),
            sha256=actual_digest,
            content_type=content_type,
            version_id=response.header("x-ms-version-id"),
            etag=response.header("etag"),
        )

    def delete_object(self, key: str) -> bool:
        url = self._url_for(key)
        response = self._transport.request(
            "DELETE",
            url,
            headers=self._headers({"x-ms-delete-snapshots": "include"}),
            body=None,
            timeout_seconds=30.0,
        )
        if response.status == 404:
            return False
        if response.status not in {200, 202}:
            raise ProviderResponseError(response.status, "blob delete_object")
        return True


@dataclass(frozen=True)
class ServiceBusConfig:
    """Bounded Service Bus adapter configuration sourced from approved tfvars."""

    namespace: str
    allowed_queues: frozenset[str]
    lock_duration_seconds: int = 30
    max_delivery_count: int = 5
    max_message_bytes: int = 262_144

    def __post_init__(self) -> None:
        if not isinstance(self.namespace, str) or not NAMESPACE_PATTERN.match(self.namespace):
            raise AdapterValidationError("namespace must be a valid Service Bus namespace name")
        if not self.allowed_queues:
            raise AdapterValidationError("allowed_queues must not be empty")
        if len(self.allowed_queues) > 32:
            raise AdapterValidationError("allowed_queues is limited to 32 queues")
        for queue in self.allowed_queues:
            if not isinstance(queue, str) or not re.match(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,259}$", queue):
                raise AdapterValidationError("queue names must be bounded Service Bus path names")
        if self.lock_duration_seconds < 5 or self.lock_duration_seconds > 300:
            raise AdapterValidationError("lock_duration_seconds must be between 5 and 300")
        if self.max_delivery_count < 1 or self.max_delivery_count > 10:
            raise AdapterValidationError("max_delivery_count must be between 1 and 10")
        if self.max_message_bytes < 1024 or self.max_message_bytes > 100 * 1024 * 1024:
            raise AdapterValidationError("max_message_bytes must be between 1024 and 100 MiB")


class AzureServiceBusAdapter:
    """Service Bus adapter implementing peek-lock settlement semantics.

    Messages are authorized with an Entra token for the Service Bus audience
    before every broker operation. Locks must be settled before expiry, and
    duplicate settlement or delivery-count overflow fails closed.
    """

    def __init__(
        self,
        config: ServiceBusConfig,
        *,
        token_provider: AzureManagedIdentityTokenProvider,
        transport: ServiceBusTransport | None = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        if token_provider is None:
            raise AdapterValidationError("token_provider is required")
        self._config = config
        self._tokens = token_provider
        self._transport: ServiceBusTransport = transport or FailClosedServiceBusTransport()
        self._clock = clock
        self._locks: dict[tuple[str, str], ReceivedMessage] = {}

    def _authorize(self) -> None:
        token = self._tokens.get_token(SERVICEBUS_RESOURCE)
        if token.expires_on <= utc_now(self._clock):
            raise ProviderResponseError(401, "servicebus authorize", "token is expired")
        if token.token_type.lower() != "bearer":
            raise ProviderResponseError(401, "servicebus authorize", "bearer token required")

    def _validate_queue(self, queue: str) -> None:
        if queue not in self._config.allowed_queues:
            raise AdapterValidationError(f"queue is not in the approved allowlist: {queue!r}")

    def send(
        self,
        queue: str,
        body: bytes,
        content_type: str = "application/json",
        message_id: str | None = None,
        correlation_id: str | None = None,
        properties: Mapping[str, str] | None = None,
    ) -> str:
        self._validate_queue(queue)
        if not isinstance(body, (bytes, bytearray)):
            raise AdapterValidationError("message body must be bytes")
        if len(body) == 0 or len(body) > self._config.max_message_bytes:
            raise AdapterValidationError(
                f"message body size must be between 1 and {self._config.max_message_bytes} bytes"
            )
        if not isinstance(content_type, str) or not content_type or len(content_type) > 128 or "\r" in content_type or "\n" in content_type:
            raise AdapterValidationError("content_type must be a single-line string up to 128 characters")
        resolved_id = message_id if message_id is not None else uuid.uuid4().hex
        if not isinstance(resolved_id, str) or not resolved_id or len(resolved_id) > 128 or any(ord(ch) < 32 for ch in resolved_id):
            raise AdapterValidationError("message_id must be 1-128 printable characters")
        if correlation_id is not None:
            if not isinstance(correlation_id, str) or not correlation_id or len(correlation_id) > 128 or any(ord(ch) < 32 for ch in correlation_id):
                raise AdapterValidationError("correlation_id must be 1-128 printable characters")
        clean_properties: dict[str, str] = {}
        if properties:
            if len(properties) > 64:
                raise AdapterValidationError("application properties are limited to 64 entries")
            for key, value in properties.items():
                if not isinstance(key, str) or not re.match(r"^[A-Za-z_][A-Za-z0-9_.-]{0,63}$", key):
                    raise AdapterValidationError("application property keys must be identifier-like")
                if not isinstance(value, str) or len(value) > 256 or "\r" in value or "\n" in value:
                    raise AdapterValidationError("application property values must be single-line strings up to 256 characters")
                clean_properties[key] = value
        self._authorize()
        self._transport.send(
            self._config.namespace,
            queue,
            message_id=resolved_id,
            body=bytes(body),
            content_type=content_type,
            correlation_id=correlation_id,
            properties=clean_properties,
        )
        return resolved_id

    def receive(
        self,
        queue: str,
        max_messages: int = 1,
        timeout_seconds: int = 0,
    ) -> list[ReceivedMessage]:
        self._validate_queue(queue)
        if max_messages < 1 or max_messages > 32:
            raise AdapterValidationError("max_messages must be between 1 and 32")
        if timeout_seconds < 0 or timeout_seconds > 60:
            raise AdapterValidationError("timeout_seconds must be between 0 and 60")
        self._authorize()
        received_messages: list[ReceivedMessage] = []
        for _ in range(max_messages):
            raw = self._transport.peek_lock(
                self._config.namespace,
                queue,
                timeout_seconds,
            )
            if raw is None:
                break
            if raw.delivery_count < 1 or raw.delivery_count > self._config.max_delivery_count:
                raise ProviderResponseError(
                    410,
                    "servicebus receive",
                    "delivery count is outside the bounded queue maximum",
                )
            if not raw.lock_token or not raw.message_id:
                raise ProviderResponseError(500, "servicebus receive", "missing lock token or message id")
            locked_until = ensure_aware_utc(raw.locked_until, "locked_until")
            message = ReceivedMessage(
                message_id=raw.message_id,
                body=bytes(raw.body),
                content_type=raw.content_type,
                lock_token=raw.lock_token,
                locked_until=locked_until,
                correlation_id=raw.correlation_id,
                properties=dict(raw.properties),
                delivery_count=raw.delivery_count,
                settlement_url=raw.settlement_url,
            )
            lock_key = (queue, message.lock_token)
            if lock_key in self._locks:
                raise ProviderResponseError(409, "servicebus receive", "lock token already tracked")
            self._locks[lock_key] = message
            received_messages.append(message)
        return received_messages

    def _settle(self, queue: str, received: ReceivedMessage, action: str, reason: str = "", description: str = "") -> None:
        self._validate_queue(queue)
        lock_key = (queue, received.lock_token)
        tracked = self._locks.get(lock_key)
        if tracked is None or tracked != received:
            raise AdapterValidationError("message is not currently locked by this adapter")
        now = utc_now(self._clock)
        if now > tracked.locked_until:
            self._locks.pop(lock_key, None)
            raise ProviderResponseError(410, f"servicebus {action}", "message lock expired")
        self._authorize()
        raw = TransportReceivedMessage(
            message_id=tracked.message_id,
            body=tracked.body,
            content_type=tracked.content_type,
            lock_token=tracked.lock_token,
            locked_until=tracked.locked_until,
            correlation_id=tracked.correlation_id,
            properties=tracked.properties,
            delivery_count=tracked.delivery_count,
            settlement_url=tracked.settlement_url,
        )
        self._transport.settle(
            self._config.namespace,
            queue,
            raw,
            action,
            reason=reason,
            description=description,
        )
        self._locks.pop(lock_key, None)

    def complete(self, queue: str, received: ReceivedMessage) -> None:
        self._settle(queue, received, "complete")

    def abandon(self, queue: str, received: ReceivedMessage) -> None:
        self._settle(queue, received, "abandon")

    def dead_letter(
        self,
        queue: str,
        received: ReceivedMessage,
        reason: str,
        description: str,
    ) -> None:
        if not isinstance(reason, str) or not reason or len(reason) > 128 or "\r" in reason or "\n" in reason:
            raise AdapterValidationError("dead-letter reason must be single-line text up to 128 characters")
        if not isinstance(description, str) or not description or len(description) > 512 or "\r" in description or "\n" in description:
            raise AdapterValidationError("dead-letter description must be single-line text up to 512 characters")
        self._settle(queue, received, "dead_letter", reason=reason, description=description)


class TelemetrySink(Protocol):
    """Injected sink for sanitized Azure Monitor/OTel envelopes."""

    def emit(self, envelope: Mapping[str, Any]) -> None:
        """Accept a sanitized telemetry envelope."""


class AzureMonitorObservabilityAdapter:
    """Maps portable telemetry to an Azure Monitor/Application Insights contract.

    The adapter emits sanitized envelopes to an injected sink and never ingests
    directly into Azure. A real OTel Collector/Application Insights exporter is
    documented as cloud-only and is not executed in local validation.
    """

    def __init__(
        self,
        *,
        service_name: str,
        workspace_name: str,
        app_insights_name: str,
        sink: TelemetrySink,
        environment: str = "azure-dev",
        clock: Callable[[], datetime] | None = None,
        max_attributes: int = 32,
        max_attribute_length: int = 512,
    ) -> None:
        for label, value in (
            ("service_name", service_name),
            ("workspace_name", workspace_name),
            ("app_insights_name", app_insights_name),
        ):
            if not isinstance(value, str) or not SERVICE_NAME_PATTERN.match(value):
                raise AdapterValidationError(f"{label} must match [A-Za-z0-9][A-Za-z0-9_.-]{{2,63}}")
        if environment != "azure-dev":
            raise AdapterValidationError("observability adapter only allows the azure-dev environment")
        if sink is None:
            raise AdapterValidationError("sink is required")
        if max_attributes < 1 or max_attributes > 64:
            raise AdapterValidationError("max_attributes must be between 1 and 64")
        if max_attribute_length < 32 or max_attribute_length > 4096:
            raise AdapterValidationError("max_attribute_length must be between 32 and 4096")
        self._service_name = service_name
        self._workspace_name = workspace_name
        self._app_insights_name = app_insights_name
        self._environment = environment
        self._sink = sink
        self._clock = clock
        self._max_attributes = max_attributes
        self._max_attribute_length = max_attribute_length

    def emit(self, event: TelemetryEvent) -> Mapping[str, Any]:
        if not isinstance(event, TelemetryEvent):
            raise AdapterValidationError("event must be a TelemetryEvent")
        validate_telemetry_event_parts(event.kind, event.name, event.trace_id, event.span_id)
        timestamp = ensure_aware_utc(event.timestamp, "telemetry timestamp")
        attributes = sanitize_telemetry_attributes(
            event.attributes,
            max_attributes=self._max_attributes,
            max_value_length=self._max_attribute_length,
        )
        envelope: dict[str, Any] = {
            "schema_version": 1,
            "provider": "azure-monitor",
            "transport_contract": "otel-collector-app-insights-candidate",
            "cloud.provider": "azure",
            "cloud.platform": "azure_monitor",
            "service.name": self._service_name,
            "deployment.environment": self._environment,
            "azure.monitor.log_analytics_workspace": self._workspace_name,
            "azure.monitor.application_insights": self._app_insights_name,
            "telemetry.kind": event.kind,
            "telemetry.name": event.name,
            "time_unix_nano": int(timestamp.timestamp() * 1_000_000_000),
            "timestamp_utc": timestamp.isoformat().replace("+00:00", "Z"),
            "attributes": attributes,
        }
        if event.trace_id is not None:
            envelope["trace_id"] = event.trace_id
        if event.span_id is not None:
            envelope["span_id"] = event.span_id
        self._sink.emit(envelope)
        return envelope
