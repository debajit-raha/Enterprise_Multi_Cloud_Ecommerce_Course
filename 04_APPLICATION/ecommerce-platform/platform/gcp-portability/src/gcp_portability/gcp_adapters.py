"""Candidate Google Cloud adapters with injected transports and fail-closed defaults.

These adapters encode candidate Cloud Storage XML-style object operations,
Pub/Sub publish/pull/ack wire-contract behaviour, GCP metadata-server token
acquisition and Cloud Monitoring/OTel envelope mapping. They never perform live
GCP calls: all network operations go through an injected transport and the
default transports fail closed. Local tests use fake transports only.
"""

from __future__ import annotations

import hashlib
import json
import re
import uuid
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from typing import Any, Callable, Mapping, Protocol
from urllib.parse import quote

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
    ALLOWED_TOKEN_RESOURCES,
    FailClosedHttpTransport,
    HttpTransport,
    METADATA_TOKEN_ENDPOINT,
    PUBSUB_RESOURCE,
    STORAGE_RESOURCE,
    ensure_aware_utc,
    sanitize_telemetry_attributes,
    utc_now,
    validate_telemetry_event_parts,
)

BUCKET_PATTERN = re.compile(r"^[a-z0-9][a-z0-9._-]{1,61}[a-z0-9]$")
PROJECT_PATTERN = re.compile(r"^[a-z][a-z0-9-]{4,28}[a-z0-9]$")
SERVICE_ACCOUNT_PATTERN = re.compile(r"^(?:default|[a-z0-9-]{6,30}@[a-z0-9-]+\.iam\.gserviceaccount\.com)$")
RESOURCE_PATTERN = re.compile(r"^https://[A-Za-z0-9.-]+(?:/[A-Za-z0-9._/-]*)?$")
SERVICE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{2,63}$")
NOTIFICATION_CHANNEL_PATTERN = re.compile(
    r"^projects/[a-z][a-z0-9-]{4,28}[a-z0-9]/notificationChannels/[A-Za-z0-9_-]{4,64}$"
)
GCP_NAME_PATTERN = re.compile(r"^[A-Za-z][A-Za-z0-9_.-]{2,254}$")
GCS_ENDPOINT_PATTERN = re.compile(r"^[a-z0-9.-]+$")


class GcpMetadataTokenProvider:
    """Candidate GCP metadata-server token provider with fail-closed default.

    The metadata server contract uses ``Metadata-Flavor: Google`` and the fixed
    ``metadata.google.internal`` host. No live HTTP transport is bundled; tests
    inject a deterministic fake transport.
    """

    def __init__(
        self,
        *,
        service_account: str = "default",
        transport: HttpTransport | None = None,
        clock: Callable[[], datetime] | None = None,
        endpoint: str = METADATA_TOKEN_ENDPOINT,
        refresh_skew_seconds: int = 300,
        timeout_seconds: float = 2.0,
    ) -> None:
        if not isinstance(service_account, str) or not SERVICE_ACCOUNT_PATTERN.match(service_account):
            raise AdapterValidationError(
                "service_account must be 'default' or a valid GCP service-account email"
            )
        if endpoint != METADATA_TOKEN_ENDPOINT:
            raise AdapterValidationError(
                "endpoint must be the GCP metadata server token endpoint; no arbitrary host is allowed"
            )
        if refresh_skew_seconds < 0 or refresh_skew_seconds > 3600:
            raise AdapterValidationError("refresh_skew_seconds must be between 0 and 3600")
        if timeout_seconds <= 0 or timeout_seconds > 10:
            raise AdapterValidationError("timeout_seconds must be > 0 and <= 10")
        self._service_account = service_account
        self._transport: HttpTransport = transport or FailClosedHttpTransport()
        self._clock = clock
        self._endpoint = endpoint
        self._refresh_skew = timedelta(seconds=refresh_skew_seconds)
        self._timeout_seconds = timeout_seconds
        self._cache: dict[str, AccessToken] = {}
        self._escaped_service_account = quote(service_account, safe="@.-_")

    def identity(self) -> IdentityDescriptor:
        return IdentityDescriptor(
            provider="gcp-iam",
            credential_kind="metadata_server_service_account",
            service_account=self._service_account,
        )

    def invalidate(self) -> None:
        """Drop cached tokens, for example after a 401 from a workload."""

        self._cache.clear()

    def _token_url(self) -> str:
        return f"{self._endpoint}/{self._escaped_service_account}/token"

    def _validate_resource(self, resource: str) -> None:
        if not isinstance(resource, str) or not RESOURCE_PATTERN.match(resource):
            raise AdapterValidationError("resource must be an https audience/scope URI without query or fragment")
        if resource not in ALLOWED_TOKEN_RESOURCES:
            raise AdapterValidationError("resource must be one of the allowlisted GCP OAuth scopes")

    def get_token(self, resource: str) -> AccessToken:
        self._validate_resource(resource)
        now = utc_now(self._clock)
        cached = self._cache.get(resource)
        if cached is not None and cached.expires_on - self._refresh_skew > now:
            return cached
        response = self._transport.request(
            "GET",
            self._token_url(),
            headers={"Metadata-Flavor": "Google", "Accept": "application/json"},
            body=None,
            timeout_seconds=self._timeout_seconds,
        )
        if response.status != 200:
            raise ProviderResponseError(response.status, "metadata token")
        try:
            payload = json.loads(response.body.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError) as error:
            raise ProviderResponseError(500, "metadata token", "invalid JSON payload") from error
        if not isinstance(payload, dict):
            raise ProviderResponseError(500, "metadata token", "payload is not an object")
        token_text = payload.get("access_token")
        expires_in = payload.get("expires_in")
        token_type = payload.get("token_type", "Bearer")
        if not isinstance(token_text, str) or len(token_text) < 16:
            raise ProviderResponseError(500, "metadata token", "missing or malformed access_token")
        if not isinstance(token_type, str) or token_type.lower() != "bearer":
            raise ProviderResponseError(500, "metadata token", "unexpected token_type")
        try:
            expires_seconds = int(expires_in)
        except (TypeError, ValueError) as error:
            raise ProviderResponseError(500, "metadata token", "invalid expires_in") from error
        if expires_seconds <= 0 or expires_seconds > 86400:
            raise ProviderResponseError(500, "metadata token", "expires_in is outside the bounded range")
        expires_on = now + timedelta(seconds=expires_seconds)
        token = AccessToken(
            token=token_text,
            resource=resource,
            expires_on=expires_on,
            token_type="Bearer",
        )
        self._cache[resource] = token
        return token


class GcsObjectStorageAdapter:
    """Candidate Cloud Storage XML-style adapter using Entra-like OAuth bearer tokens.

    No service-account key JSON or signed URL path is supported. Endpoint and
    header details are candidate wire-contract behaviour tested against a local
    fake transport only; they must be verified in an approved GCP project.
    """

    def __init__(
        self,
        *,
        bucket_name: str,
        token_provider: GcpMetadataTokenProvider,
        transport: HttpTransport | None = None,
        clock: Callable[[], datetime] | None = None,
        endpoint_suffix: str = "storage.googleapis.com",
    ) -> None:
        if not isinstance(bucket_name, str) or not BUCKET_PATTERN.match(bucket_name):
            raise AdapterValidationError("bucket_name must be a valid 3-63 character GCS bucket name")
        if not isinstance(endpoint_suffix, str) or not GCS_ENDPOINT_PATTERN.match(endpoint_suffix):
            raise AdapterValidationError("endpoint_suffix is invalid")
        if token_provider is None:
            raise AdapterValidationError("token_provider is required")
        self._bucket_name = bucket_name
        self._tokens = token_provider
        self._transport: HttpTransport = transport or FailClosedHttpTransport()
        self._clock = clock
        self._base_url = f"https://{bucket_name}.{endpoint_suffix}"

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
            raise ProviderResponseError(401, "gcs authorize", "bearer token required")
        if token.expires_on <= utc_now(self._clock):
            raise ProviderResponseError(401, "gcs authorize", "token is expired")
        headers = {
            "Authorization": f"Bearer {token.token}",
            "x-goog-api-version": "2",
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
                headers[f"x-goog-meta-{raw_name.lower()}"] = raw_value
        digest = hashlib.sha256(bytes(data)).hexdigest()
        headers["x-goog-meta-sha256"] = digest
        url = self._url_for(key)
        response = self._transport.request(
            "PUT",
            url,
            headers=self._headers(headers),
            body=bytes(data),
            timeout_seconds=30.0,
        )
        if response.status != 200:
            raise ProviderResponseError(response.status, "gcs put_object")
        return StoredObject(
            key=key,
            size_bytes=len(data),
            sha256=digest,
            content_type=content_type,
            generation=response.header("x-goog-generation"),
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
            raise ProviderResponseError(response.status, "gcs get_object")
        body = bytes(response.body)
        actual_digest = hashlib.sha256(body).hexdigest()
        recorded_digest = response.header("x-goog-meta-sha256")
        if recorded_digest is not None and recorded_digest.lower() != actual_digest:
            raise IntegrityError(f"gcs integrity check failed for {key}")
        content_type = response.header("content-type") or "application/octet-stream"
        return body, StoredObject(
            key=key,
            size_bytes=len(body),
            sha256=actual_digest,
            content_type=content_type,
            generation=response.header("x-goog-generation"),
            etag=response.header("etag"),
        )

    def delete_object(self, key: str) -> bool:
        url = self._url_for(key)
        response = self._transport.request(
            "DELETE",
            url,
            headers=self._headers(),
            body=None,
            timeout_seconds=30.0,
        )
        if response.status == 404:
            return False
        if response.status not in {200, 204}:
            raise ProviderResponseError(response.status, "gcs delete_object")
        return True


@dataclass(frozen=True)
class PubSubConfig:
    """Bounded Pub/Sub adapter configuration sourced from approved tfvars."""

    project_id: str
    allowed_topics: frozenset[str]
    allowed_subscriptions: frozenset[str]
    ack_deadline_seconds: int = 30
    max_delivery_attempts: int = 5
    max_message_bytes: int = 262_144

    def __post_init__(self) -> None:
        if not isinstance(self.project_id, str) or not PROJECT_PATTERN.match(self.project_id):
            raise AdapterValidationError("project_id must be a valid GCP project ID")
        if not self.allowed_topics or len(self.allowed_topics) > 32:
            raise AdapterValidationError("allowed_topics must contain 1-32 topic names")
        if not self.allowed_subscriptions or len(self.allowed_subscriptions) > 32:
            raise AdapterValidationError("allowed_subscriptions must contain 1-32 subscription names")
        for name in (*self.allowed_topics, *self.allowed_subscriptions):
            if not isinstance(name, str) or not GCP_NAME_PATTERN.match(name):
                raise AdapterValidationError("Pub/Sub topic/subscription names must be bounded GCP names")
        if self.ack_deadline_seconds < 10 or self.ack_deadline_seconds > 600:
            raise AdapterValidationError("ack_deadline_seconds must be between 10 and 600")
        if self.max_delivery_attempts < 5 or self.max_delivery_attempts > 10:
            raise AdapterValidationError("max_delivery_attempts must be between 5 and 10")
        if self.max_message_bytes < 1024 or self.max_message_bytes > 10 * 1024 * 1024:
            raise AdapterValidationError("max_message_bytes must be between 1024 and 10 MiB")


class PubSubTransport(Protocol):
    """Provider-specific Pub/Sub transport injected into the GCP adapter."""

    def publish(
        self,
        project_id: str,
        topic: str,
        *,
        message_id: str,
        body: bytes,
        content_type: str,
        correlation_id: str | None,
        properties: Mapping[str, str],
    ) -> None:
        """Publish a message to a topic."""

    def pull(
        self,
        project_id: str,
        subscription: str,
        max_messages: int,
        timeout_seconds: int,
    ) -> list["TransportReceivedMessage"]:
        """Pull and lease up to max_messages from a subscription."""

    def settle(
        self,
        project_id: str,
        subscription: str,
        received: "TransportReceivedMessage",
        action: str,
        *,
        reason: str = "",
        description: str = "",
    ) -> None:
        """Acknowledge, modify-ack-deadline or dead-letter a leased message."""


@dataclass(frozen=True)
class TransportReceivedMessage:
    """Broker-side leased message returned by a Pub/Sub transport."""

    message_id: str
    body: bytes
    content_type: str
    ack_id: str
    locked_until: datetime
    correlation_id: str | None = None
    properties: Mapping[str, str] = field(default_factory=dict)
    delivery_count: int = 1


class FailClosedPubSubTransport:
    """Default broker transport that prevents accidental outbound GCP calls."""

    def publish(self, project_id: str, topic: str, **kwargs: Any) -> None:
        raise _blocked("Pub/Sub publish")

    def pull(self, project_id: str, subscription: str, max_messages: int, timeout_seconds: int) -> list[TransportReceivedMessage]:
        raise _blocked("Pub/Sub pull")

    def settle(
        self,
        project_id: str,
        subscription: str,
        received: TransportReceivedMessage,
        action: str,
        **kwargs: Any,
    ) -> None:
        raise _blocked(f"Pub/Sub {action}")


def _blocked(operation: str) -> Exception:
    from .contracts import CloudExecutionBlocked

    return CloudExecutionBlocked(
        f"No local/approved Pub/Sub transport injected; refusing {operation}"
    )


class GcpPubSubAdapter:
    """Pub/Sub adapter implementing topic/subscription allowlists and ack-deadline leasing.

    Messages are authorized with a short-lived bearer token for the Pub/Sub
    scope before every broker operation. Ack deadlines are explicit; duplicate
    leases and settlement after expiry fail closed.
    """

    def __init__(
        self,
        config: PubSubConfig,
        *,
        token_provider: GcpMetadataTokenProvider,
        transport: PubSubTransport | None = None,
        clock: Callable[[], datetime] | None = None,
    ) -> None:
        if token_provider is None:
            raise AdapterValidationError("token_provider is required")
        self._config = config
        self._tokens = token_provider
        self._transport: PubSubTransport = transport or FailClosedPubSubTransport()
        self._clock = clock
        self._locks: dict[tuple[str, str], ReceivedMessage] = {}

    def _authorize(self) -> None:
        token = self._tokens.get_token(PUBSUB_RESOURCE)
        if token.expires_on <= utc_now(self._clock):
            raise ProviderResponseError(401, "pubsub authorize", "token is expired")
        if token.token_type.lower() != "bearer":
            raise ProviderResponseError(401, "pubsub authorize", "bearer token required")

    def _validate_topic(self, topic: str) -> None:
        if topic not in self._config.allowed_topics:
            raise AdapterValidationError(f"topic is not in the approved allowlist: {topic!r}")

    def _validate_subscription(self, subscription: str) -> None:
        if subscription not in self._config.allowed_subscriptions:
            raise AdapterValidationError(f"subscription is not in the approved allowlist: {subscription!r}")

    def send(
        self,
        topic: str,
        body: bytes,
        content_type: str = "application/json",
        message_id: str | None = None,
        correlation_id: str | None = None,
        properties: Mapping[str, str] | None = None,
    ) -> str:
        self._validate_topic(topic)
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
        self._transport.publish(
            self._config.project_id,
            topic,
            message_id=resolved_id,
            body=bytes(body),
            content_type=content_type,
            correlation_id=correlation_id,
            properties=clean_properties,
        )
        return resolved_id

    def receive(self, subscription: str, max_messages: int = 1, timeout_seconds: int = 0) -> list[ReceivedMessage]:
        self._validate_subscription(subscription)
        if max_messages < 1 or max_messages > 32:
            raise AdapterValidationError("max_messages must be between 1 and 32")
        if timeout_seconds < 0 or timeout_seconds > 60:
            raise AdapterValidationError("timeout_seconds must be between 0 and 60")
        self._authorize()
        raw_messages = self._transport.pull(
            self._config.project_id,
            subscription,
            max_messages,
            timeout_seconds,
        )
        if len(raw_messages) > max_messages:
            raise ProviderResponseError(500, "pubsub pull", "transport returned more messages than requested")
        received_messages: list[ReceivedMessage] = []
        for raw in raw_messages:
            if raw.delivery_count < 1 or raw.delivery_count > self._config.max_delivery_attempts:
                raise ProviderResponseError(
                    410,
                    "pubsub pull",
                    "delivery count is outside the bounded subscription maximum",
                )
            if not raw.ack_id or not raw.message_id:
                raise ProviderResponseError(500, "pubsub pull", "missing ack id or message id")
            locked_until = ensure_aware_utc(raw.locked_until, "locked_until")
            message = ReceivedMessage(
                message_id=raw.message_id,
                body=bytes(raw.body),
                content_type=raw.content_type,
                ack_id=raw.ack_id,
                locked_until=locked_until,
                correlation_id=raw.correlation_id,
                properties=dict(raw.properties),
                delivery_count=raw.delivery_count,
                subscription=subscription,
            )
            lock_key = (subscription, message.ack_id)
            if lock_key in self._locks:
                raise ProviderResponseError(409, "pubsub pull", "ack id already tracked")
            self._locks[lock_key] = message
            received_messages.append(message)
        return received_messages

    def _settle(self, subscription: str, received: ReceivedMessage, action: str, reason: str = "", description: str = "") -> None:
        self._validate_subscription(subscription)
        lock_key = (subscription, received.ack_id)
        tracked = self._locks.get(lock_key)
        if tracked is None or tracked != received:
            raise AdapterValidationError("message is not currently leased by this adapter")
        now = utc_now(self._clock)
        if now > tracked.locked_until:
            self._locks.pop(lock_key, None)
            raise ProviderResponseError(410, f"pubsub {action}", "ack deadline expired")
        self._authorize()
        raw = TransportReceivedMessage(
            message_id=tracked.message_id,
            body=tracked.body,
            content_type=tracked.content_type,
            ack_id=tracked.ack_id,
            locked_until=tracked.locked_until,
            correlation_id=tracked.correlation_id,
            properties=tracked.properties,
            delivery_count=tracked.delivery_count,
        )
        self._transport.settle(
            self._config.project_id,
            subscription,
            raw,
            action,
            reason=reason,
            description=description,
        )
        self._locks.pop(lock_key, None)

    def complete(self, subscription: str, received: ReceivedMessage) -> None:
        self._settle(subscription, received, "ack")

    def abandon(self, subscription: str, received: ReceivedMessage) -> None:
        self._settle(subscription, received, "modack")

    def dead_letter(self, subscription: str, received: ReceivedMessage, reason: str, description: str) -> None:
        if not isinstance(reason, str) or not reason or len(reason) > 128 or "\r" in reason or "\n" in reason:
            raise AdapterValidationError("dead-letter reason must be single-line text up to 128 characters")
        if not isinstance(description, str) or not description or len(description) > 512 or "\r" in description or "\n" in description:
            raise AdapterValidationError("dead-letter description must be single-line text up to 512 characters")
        self._settle(subscription, received, "dead_letter", reason=reason, description=description)


class TelemetrySink(Protocol):
    """Injected sink for sanitized GCP Cloud Monitoring/OTel envelopes."""

    def emit(self, envelope: Mapping[str, Any]) -> None:
        """Accept a sanitized telemetry envelope."""


class CloudMonitoringObservabilityAdapter:
    """Maps portable telemetry to a candidate Cloud Monitoring/OTel contract.

    The adapter emits sanitized envelopes to an injected sink and never ingests
    directly into GCP. A real OTel Collector/Cloud Monitoring exporter is
    documented as cloud-only and is not executed in local validation.
    """

    def __init__(
        self,
        *,
        project_id: str,
        service_name: str,
        notification_channel: str,
        sink: TelemetrySink,
        environment: str = "gcp-dev",
        clock: Callable[[], datetime] | None = None,
        max_attributes: int = 32,
        max_attribute_length: int = 512,
    ) -> None:
        if not isinstance(project_id, str) or not PROJECT_PATTERN.match(project_id):
            raise AdapterValidationError("project_id must be a valid GCP project ID")
        if not isinstance(service_name, str) or not SERVICE_NAME_PATTERN.match(service_name):
            raise AdapterValidationError("service_name must match [A-Za-z0-9][A-Za-z0-9_.-]{2,63}")
        if not isinstance(notification_channel, str) or not NOTIFICATION_CHANNEL_PATTERN.match(notification_channel):
            raise AdapterValidationError(
                "notification_channel must match projects/<project-id>/notificationChannels/<channel-id>"
            )
        if environment != "gcp-dev":
            raise AdapterValidationError("observability adapter only allows the gcp-dev environment")
        if sink is None:
            raise AdapterValidationError("sink is required")
        if max_attributes < 1 or max_attributes > 64:
            raise AdapterValidationError("max_attributes must be between 1 and 64")
        if max_attribute_length < 32 or max_attribute_length > 4096:
            raise AdapterValidationError("max_attribute_length must be between 32 and 4096")
        self._project_id = project_id
        self._service_name = service_name
        self._notification_channel = notification_channel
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
            "provider": "gcp-cloud-monitoring",
            "transport_contract": "otel-collector-cloud-monitoring-candidate",
            "cloud.provider": "gcp",
            "cloud.platform": "gcp_cloud_monitoring",
            "gcp.project_id": self._project_id,
            "gcp.monitoring.notification_channel": self._notification_channel,
            "service.name": self._service_name,
            "deployment.environment": self._environment,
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
