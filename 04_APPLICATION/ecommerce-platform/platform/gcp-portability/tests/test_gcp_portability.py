#!/usr/bin/env python3
"""Local contract tests for the GCP portability adapters (reference 54).

All provider transports are deterministic fakes. No Google Cloud SDK, ADC file,
credential, network request, Terraform backend or cloud API is used by this suite.
"""

from __future__ import annotations

import hashlib
import json
import sys
import unittest
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import unquote, urlsplit

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from gcp_portability.contracts import (
    AccessToken,
    AdapterValidationError,
    CloudExecutionBlocked,
    IdentityDescriptor,
    IntegrityError,
    MessageBusPort,
    NotFoundError,
    ObjectStoragePort,
    ProviderResponseError,
    ReceivedMessage,
    StoredObject,
    TelemetryEvent,
    TelemetryPort,
    TokenProvider,
)
from gcp_portability.gcp_adapters import (
    CloudMonitoringObservabilityAdapter,
    GcpMetadataTokenProvider,
    GcpPubSubAdapter,
    GcsObjectStorageAdapter,
    PubSubConfig,
    TransportReceivedMessage,
)
from gcp_portability.guardrails import (
    FailClosedHttpTransport,
    HttpResponse,
    METADATA_TOKEN_ENDPOINT,
    PUBSUB_RESOURCE,
    STORAGE_RESOURCE,
)

BASE_TIME = datetime(2026, 12, 18, 12, 0, 0, tzinfo=timezone.utc)
FAKE_TOKEN_TEXT = "fake-local-contract-token-not-a-real-secret"
SERVICE_ACCOUNT = "gcp-portability@example-project.iam.gserviceaccount.com"


class FixedClock:
    def __init__(self, value: datetime = BASE_TIME) -> None:
        self.value = value

    def __call__(self) -> datetime:
        return self.value

    def advance(self, seconds: int) -> None:
        self.value = self.value + timedelta(seconds=seconds)


class FakeTokenProvider:
    def __init__(self, *, token_type: str = "Bearer", expires_delta_seconds: int = 3600) -> None:
        self.token_type = token_type
        self.expires_delta_seconds = expires_delta_seconds
        self.requested: list[str] = []

    def get_token(self, resource: str) -> AccessToken:
        self.requested.append(resource)
        return AccessToken(
            token=FAKE_TOKEN_TEXT,
            resource=resource,
            expires_on=BASE_TIME + timedelta(seconds=self.expires_delta_seconds),
            token_type=self.token_type,
        )

    def identity(self) -> IdentityDescriptor:
        return IdentityDescriptor(
            provider="gcp-iam",
            credential_kind="metadata_server_service_account",
            service_account=SERVICE_ACCOUNT,
        )


class FakeHttpTransport:
    def __init__(self, responses: list[HttpResponse]) -> None:
        self.responses = list(responses)
        self.calls: list[dict[str, Any]] = []

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout_seconds: float = 10.0,
    ) -> HttpResponse:
        self.calls.append(
            {
                "method": method,
                "url": url,
                "headers": dict(headers),
                "body": body,
                "timeout_seconds": timeout_seconds,
            }
        )
        if not self.responses:
            raise AssertionError(f"unexpected transport request: {method} {url}")
        return self.responses.pop(0)


class FakeGcsTransport:
    """In-memory GCS XML-style HTTP transport for contract tests only."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url.rstrip("/") + "/"
        self.objects: dict[str, dict[str, Any]] = {}
        self.calls: list[dict[str, Any]] = []
        self.tamper_sha256_for: set[str] = set()
        self.fail_next_status: int | None = None

    def request(
        self,
        method: str,
        url: str,
        headers: Mapping[str, str],
        body: bytes | None = None,
        timeout_seconds: float = 10.0,
    ) -> HttpResponse:
        self.calls.append(
            {
                "method": method,
                "url": url,
                "headers": dict(headers),
                "body": body,
                "timeout_seconds": timeout_seconds,
            }
        )
        if self.fail_next_status is not None:
            status = self.fail_next_status
            self.fail_next_status = None
            return HttpResponse(status)
        if not url.startswith(self.base_url):
            raise AssertionError(f"unexpected GCS URL: {url}")
        key = unquote(url[len(self.base_url):])
        authorization = headers.get("Authorization", "")
        if not authorization.startswith("Bearer "):
            return HttpResponse(401)
        if headers.get("x-goog-api-version") != "2":
            return HttpResponse(400)
        if method == "PUT":
            self.objects[key] = {
                "body": body or b"",
                "content_type": headers.get("Content-Type", "application/octet-stream"),
                "sha256": headers.get("x-goog-meta-sha256", ""),
                "generation": str(len(self.objects) + 1),
                "etag": f'"etag-{len(self.objects) + 1}"',
            }
            return HttpResponse(
                200,
                {
                    "ETag": self.objects[key]["etag"],
                    "x-goog-generation": self.objects[key]["generation"],
                },
            )
        if method == "GET":
            item = self.objects.get(key)
            if item is None:
                return HttpResponse(404)
            sha_header = item["sha256"]
            if key in self.tamper_sha256_for:
                sha_header = "0" * 64
            return HttpResponse(
                200,
                {
                    "Content-Type": item["content_type"],
                    "ETag": item["etag"],
                    "x-goog-generation": item["generation"],
                    "x-goog-meta-sha256": sha_header,
                },
                item["body"],
            )
        if method == "DELETE":
            existed = self.objects.pop(key, None) is not None
            return HttpResponse(204 if existed else 404)
        return HttpResponse(405)


class FakePubSubTransport:
    """In-memory Pub/Sub transport preserving ack-deadline/leasing semantics."""

    def __init__(self, clock: FixedClock) -> None:
        self.clock = clock
        self.queues: dict[str, list[dict[str, Any]]] = {}
        self.dead_letters: list[dict[str, Any]] = []
        self.settlements: list[tuple[str, str, str]] = []
        self.calls: list[str] = []
        self.topic_subscriptions: dict[str, list[str]] = {
            "orders-outbox": ["orders-outbox-worker"],
            "notifications-dispatch": ["notifications-dispatch-worker"],
        }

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
        self.calls.append(f"publish:{project_id}:{topic}")
        for subscription in self.topic_subscriptions.get(topic, []):
            self.queues.setdefault(subscription, []).append(
                {
                    "message_id": message_id,
                    "body": body,
                    "content_type": content_type,
                    "correlation_id": correlation_id,
                    "properties": dict(properties),
                    "delivery_count": 0,
                    "ack_id": None,
                    "locked_until": None,
                }
            )

    def pull(
        self,
        project_id: str,
        subscription: str,
        max_messages: int,
        timeout_seconds: int,
    ) -> list[TransportReceivedMessage]:
        self.calls.append(f"pull:{project_id}:{subscription}:{timeout_seconds}")
        leased: list[TransportReceivedMessage] = []
        for item in self.queues.get(subscription, []):
            if len(leased) >= max_messages:
                break
            if item["ack_id"] is not None:
                if item["locked_until"] > self.clock():
                    continue
                item["ack_id"] = None
                item["locked_until"] = None
            item["delivery_count"] += 1
            item["ack_id"] = f"ack-{item['message_id']}-{item['delivery_count']}"
            item["locked_until"] = self.clock() + timedelta(seconds=30)
            leased.append(
                TransportReceivedMessage(
                    message_id=item["message_id"],
                    body=item["body"],
                    content_type=item["content_type"],
                    ack_id=item["ack_id"],
                    locked_until=item["locked_until"],
                    correlation_id=item["correlation_id"],
                    properties=dict(item["properties"]),
                    delivery_count=item["delivery_count"],
                )
            )
        return leased

    def settle(
        self,
        project_id: str,
        subscription: str,
        received: TransportReceivedMessage,
        action: str,
        *,
        reason: str = "",
        description: str = "",
    ) -> None:
        self.calls.append(f"settle:{action}:{project_id}:{subscription}")
        self.settlements.append((subscription, received.message_id, action))
        items = self.queues.get(subscription, [])
        for index, item in enumerate(items):
            if item["message_id"] != received.message_id or item["ack_id"] != received.ack_id:
                continue
            if action == "ack":
                items.pop(index)
            elif action == "modack":
                item["ack_id"] = None
                item["locked_until"] = None
            elif action == "dead_letter":
                items.pop(index)
                self.dead_letters.append(
                    {
                        "subscription": subscription,
                        "message_id": received.message_id,
                        "reason": reason,
                        "description": description,
                    }
                )
            else:
                raise AssertionError(f"unexpected settlement action {action}")
            return
        raise AssertionError("settlement target not found in fake broker")


def metadata_response(
    *,
    token_text: str = FAKE_TOKEN_TEXT,
    expires_in: int = 3600,
    token_type: str = "Bearer",
) -> HttpResponse:
    payload = {
        "access_token": token_text,
        "expires_in": expires_in,
        "token_type": token_type,
    }
    return HttpResponse(200, {"Content-Type": "application/json"}, json.dumps(payload).encode("utf-8"))


class WorkloadIdentityContractTests(unittest.TestCase):
    def test_metadata_token_request_cache_and_refresh(self) -> None:
        clock = FixedClock()
        transport = FakeHttpTransport(
            [
                metadata_response(),
                metadata_response(token_text="fake-refreshed-token-not-real-secret-value"),
            ]
        )
        provider = GcpMetadataTokenProvider(
            service_account=SERVICE_ACCOUNT,
            transport=transport,
            clock=clock,
        )
        self.assertIsInstance(provider, TokenProvider)
        descriptor = provider.identity()
        self.assertEqual(descriptor.provider, "gcp-iam")
        self.assertEqual(descriptor.credential_kind, "metadata_server_service_account")
        self.assertEqual(descriptor.service_account, SERVICE_ACCOUNT)
        token1 = provider.get_token(STORAGE_RESOURCE)
        self.assertEqual(len(transport.calls), 1)
        call = transport.calls[0]
        self.assertEqual(call["method"], "GET")
        self.assertEqual(call["headers"]["Metadata-Flavor"], "Google")
        self.assertEqual(call["headers"]["Accept"], "application/json")
        parsed = urlsplit(call["url"])
        self.assertEqual(parsed.scheme, "http")
        self.assertEqual(parsed.netloc, "metadata.google.internal")
        self.assertEqual(
            parsed.path,
            "/computeMetadata/v1/instance/service-accounts/"
            + SERVICE_ACCOUNT
            + "/token",
        )
        self.assertEqual(parsed.query, "")
        self.assertNotIn(FAKE_TOKEN_TEXT, repr(token1))
        self.assertEqual(token1.token_type, "Bearer")
        self.assertEqual(token1.expires_on, BASE_TIME + timedelta(seconds=3600))
        self.assertIs(provider.get_token(STORAGE_RESOURCE), token1)
        self.assertEqual(len(transport.calls), 1)
        clock.advance(55 * 60 + 1)
        token2 = provider.get_token(STORAGE_RESOURCE)
        self.assertEqual(len(transport.calls), 2)
        self.assertNotEqual(token1.token, token2.token)
        provider.invalidate()
        self.assertEqual(len(transport.calls), 2)
        with self.assertRaises(AssertionError):
            provider.get_token(STORAGE_RESOURCE)

    def test_default_service_account_and_allowed_scope(self) -> None:
        transport = FakeHttpTransport([metadata_response()])
        provider = GcpMetadataTokenProvider(transport=transport, clock=FixedClock())
        self.assertEqual(provider.identity().service_account, "default")
        token = provider.get_token(PUBSUB_RESOURCE)
        self.assertEqual(token.resource, PUBSUB_RESOURCE)
        parsed = urlsplit(transport.calls[0]["url"])
        self.assertEqual(
            parsed.path,
            "/computeMetadata/v1/instance/service-accounts/default/token",
        )

    def test_metadata_fails_closed_without_injected_transport(self) -> None:
        provider = GcpMetadataTokenProvider()
        self.assertIsInstance(provider._transport, FailClosedHttpTransport)
        with self.assertRaises(CloudExecutionBlocked):
            provider.get_token(STORAGE_RESOURCE)

    def test_metadata_rejects_bad_payloads_and_configuration(self) -> None:
        bad_payloads = [
            HttpResponse(500),
            HttpResponse(200, {}, b"not-json"),
            HttpResponse(200, {}, b"[]"),
            HttpResponse(200, {}, json.dumps({"token_type": "Bearer"}).encode()),
            HttpResponse(200, {}, json.dumps({"access_token": FAKE_TOKEN_TEXT, "expires_in": "bad"}).encode()),
            HttpResponse(200, {}, json.dumps({"access_token": FAKE_TOKEN_TEXT, "expires_in": 0}).encode()),
            metadata_response(token_type="MAC"),
        ]
        for response in bad_payloads:
            with self.subTest(status=response.status, body=response.body[:40]):
                provider = GcpMetadataTokenProvider(
                    transport=FakeHttpTransport([response]),
                    clock=FixedClock(),
                )
                with self.assertRaises(ProviderResponseError) as caught:
                    provider.get_token(STORAGE_RESOURCE)
                self.assertNotIn(FAKE_TOKEN_TEXT, str(caught.exception))
        with self.assertRaises(AdapterValidationError):
            GcpMetadataTokenProvider(service_account="bad service account")
        with self.assertRaises(AdapterValidationError):
            GcpMetadataTokenProvider(endpoint="http://metadata.google.internal.evil.example/token")
        with self.assertRaises(AdapterValidationError):
            GcpMetadataTokenProvider(transport=FakeHttpTransport([]), refresh_skew_seconds=-1)
        with self.assertRaises(AdapterValidationError):
            GcpMetadataTokenProvider(transport=FakeHttpTransport([]), timeout_seconds=11)
        provider = GcpMetadataTokenProvider(transport=FakeHttpTransport([]), clock=FixedClock())
        for resource in ("http://storage.googleapis.com", "https://example.com/auth", "not-a-uri", ""):
            with self.subTest(resource=resource), self.assertRaises(AdapterValidationError):
                provider.get_token(resource)


class GcsStorageContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FixedClock()
        self.tokens = FakeTokenProvider()
        self.transport = FakeGcsTransport(
            "https://gcp-gcp-dev-t6k2m9-invoice-documents.storage.googleapis.com"
        )
        self.adapter = GcsObjectStorageAdapter(
            bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )

    def test_gcs_roundtrip_uses_bearer_and_sha256(self) -> None:
        self.assertIsInstance(self.adapter, ObjectStoragePort)
        data = b"%PDF-1.4 synthetic invoice bytes"
        expected_sha = hashlib.sha256(data).hexdigest()
        stored = self.adapter.put_object(
            "invoices/2026/order 42.pdf",
            data,
            content_type="application/pdf",
            metadata={"owner": "invoices", "order_id": "order-42"},
        )
        self.assertIsInstance(stored, StoredObject)
        self.assertEqual(stored.size_bytes, len(data))
        self.assertEqual(stored.sha256, expected_sha)
        self.assertEqual(stored.generation, "1")
        self.assertEqual(stored.etag, '"etag-1"')
        self.assertEqual(self.tokens.requested[0], STORAGE_RESOURCE)
        put_call = self.transport.calls[0]
        self.assertEqual(put_call["method"], "PUT")
        self.assertIn("invoices/2026/order%2042.pdf", put_call["url"])
        self.assertEqual(put_call["headers"]["Authorization"], f"Bearer {FAKE_TOKEN_TEXT}")
        self.assertEqual(put_call["headers"]["x-goog-api-version"], "2")
        self.assertEqual(put_call["headers"]["x-goog-meta-sha256"], expected_sha)
        self.assertEqual(put_call["headers"]["x-goog-meta-order_id"], "order-42")
        self.assertNotIn("X-Goog-Signature", {key.lower() for key in put_call["headers"]})
        body, metadata = self.adapter.get_object("invoices/2026/order 42.pdf")
        self.assertEqual(body, data)
        self.assertEqual(metadata.sha256, expected_sha)
        self.assertEqual(metadata.content_type, "application/pdf")
        self.assertEqual(metadata.generation, "1")
        self.assertTrue(self.adapter.delete_object("invoices/2026/order 42.pdf"))
        self.assertFalse(self.adapter.delete_object("invoices/2026/order 42.pdf"))
        with self.assertRaises(NotFoundError):
            self.adapter.get_object("invoices/2026/order 42.pdf")

    def test_gcs_rejects_unsafe_keys_and_invalid_inputs(self) -> None:
        invalid_keys = ["", "/absolute", "../escape", "a//b", "a/./b", "a\\b", "a\x00b", "x" * 1025]
        for key in invalid_keys:
            with self.subTest(key=key[:30]), self.assertRaises(AdapterValidationError):
                self.adapter.put_object(key, b"data")
        with self.assertRaises(AdapterValidationError):
            bad_data: object = "not-bytes"
            self.adapter.put_object("ok", bad_data)  # runtime validation contract
        with self.assertRaises(AdapterValidationError):
            self.adapter.put_object("ok", b"data", content_type="bad\r\nheader")
        with self.assertRaises(AdapterValidationError):
            self.adapter.put_object("ok", b"data", metadata={"sha256": "reserved"})
        with self.assertRaises(AdapterValidationError):
            self.adapter.put_object("ok", b"data", metadata={"bad key": "value"})
        with self.assertRaises(AdapterValidationError):
            self.adapter.put_object("ok", b"data", metadata={"owner": "bad\nvalue"})
        with self.assertRaises(AdapterValidationError):
            GcsObjectStorageAdapter(
                bucket_name="Bad_Bucket",
                token_provider=self.tokens,
                transport=self.transport,
            )
        with self.assertRaises(AdapterValidationError):
            GcsObjectStorageAdapter(
                bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
                token_provider=self.tokens,
                transport=self.transport,
                endpoint_suffix="bad suffix",
            )

    def test_gcs_integrity_mismatch_and_provider_errors(self) -> None:
        self.adapter.put_object("invoices/a.txt", b"synthetic")
        self.transport.tamper_sha256_for.add("invoices/a.txt")
        with self.assertRaises(IntegrityError):
            self.adapter.get_object("invoices/a.txt")
        self.transport.fail_next_status = 403
        with self.assertRaises(ProviderResponseError) as caught:
            self.adapter.put_object("invoices/b.txt", b"synthetic")
        self.assertEqual(caught.exception.status, 403)
        self.assertNotIn(FAKE_TOKEN_TEXT, str(caught.exception))

    def test_gcs_requires_bearer_token_and_fails_closed(self) -> None:
        token_adapter = GcsObjectStorageAdapter(
            bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
            token_provider=FakeTokenProvider(token_type="MAC"),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            token_adapter.put_object("invoices/a.txt", b"data")
        self.assertEqual(caught.exception.status, 401)
        expired_adapter = GcsObjectStorageAdapter(
            bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
            token_provider=FakeTokenProvider(expires_delta_seconds=-1),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            expired_adapter.put_object("invoices/a.txt", b"data")
        self.assertEqual(caught.exception.status, 401)
        blocked_adapter = GcsObjectStorageAdapter(
            bucket_name="gcp-gcp-dev-t6k2m9-invoice-documents",
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.put_object("invoices/a.txt", b"data")


class PubSubContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FixedClock()
        self.tokens = FakeTokenProvider()
        self.transport = FakePubSubTransport(self.clock)
        self.config = PubSubConfig(
            project_id="example-gcp-portability-lab",
            allowed_topics=frozenset({"orders-outbox", "notifications-dispatch"}),
            allowed_subscriptions=frozenset({"orders-outbox-worker", "notifications-dispatch-worker"}),
        )
        self.adapter = GcpPubSubAdapter(
            self.config,
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )

    def test_publish_pull_ack_and_allowlist(self) -> None:
        self.assertIsInstance(self.adapter, MessageBusPort)
        message_id = self.adapter.send(
            "orders-outbox",
            b'{"eventId":"evt-1"}',
            content_type="application/json",
            correlation_id="order-42",
            properties={"schema": "ecom.orders.v1"},
        )
        self.assertTrue(message_id)
        self.assertEqual(self.tokens.requested[0], PUBSUB_RESOURCE)
        self.assertEqual(self.transport.calls[0], "publish:example-gcp-portability-lab:orders-outbox")
        received = self.adapter.receive("orders-outbox-worker", max_messages=1, timeout_seconds=5)
        self.assertEqual(len(received), 1)
        message = received[0]
        self.assertEqual(message.message_id, message_id)
        self.assertEqual(message.body, b'{"eventId":"evt-1"}')
        self.assertEqual(message.correlation_id, "order-42")
        self.assertEqual(message.properties, {"schema": "ecom.orders.v1"})
        self.assertEqual(message.delivery_count, 1)
        self.assertTrue(message.ack_id.startswith("ack-"))
        self.assertEqual(message.subscription, "orders-outbox-worker")
        self.assertEqual(self.adapter.receive("orders-outbox-worker"), [])
        self.adapter.complete("orders-outbox-worker", message)
        self.assertEqual(self.transport.settlements, [("orders-outbox-worker", message_id, "ack")])
        self.assertEqual(self.transport.queues["orders-outbox-worker"], [])
        self.assertEqual(self.adapter.receive("orders-outbox-worker"), [])
        self.assertEqual(
            self.adapter.send("orders-outbox", b"body", message_id="explicit-id"),
            "explicit-id",
        )

    def test_publish_validation_rejects_bad_inputs(self) -> None:
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("not-allowlisted", b"body")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"x" * (self.config.max_message_bytes + 1))
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", content_type="bad\r\n")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", message_id="")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", message_id="bad\nid")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", correlation_id="bad\x00id")
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", properties={"bad key": "v"})
        with self.assertRaises(AdapterValidationError):
            self.adapter.send("orders-outbox", b"body", properties={"key": "bad\r\nvalue"})
        with self.assertRaises(AdapterValidationError):
            self.adapter.receive("not-allowlisted")
        with self.assertRaises(AdapterValidationError):
            self.adapter.receive("orders-outbox-worker", max_messages=0)
        with self.assertRaises(AdapterValidationError):
            self.adapter.receive("orders-outbox-worker", timeout_seconds=61)
        with self.assertRaises(AdapterValidationError):
            PubSubConfig(
                project_id="Bad Project",
                allowed_topics=frozenset({"orders-outbox"}),
                allowed_subscriptions=frozenset({"orders-outbox-worker"}),
            )
        with self.assertRaises(AdapterValidationError):
            PubSubConfig(
                project_id="example-gcp-portability-lab",
                allowed_topics=frozenset(),
                allowed_subscriptions=frozenset({"orders-outbox-worker"}),
            )
        with self.assertRaises(AdapterValidationError):
            PubSubConfig(
                project_id="example-gcp-portability-lab",
                allowed_topics=frozenset({"orders-outbox"}),
                allowed_subscriptions=frozenset({"orders-outbox-worker"}),
                ack_deadline_seconds=5,
            )

    def test_abandon_redelivery_deadline_expiry_and_dead_letter(self) -> None:
        message_id = self.adapter.send("notifications-dispatch", b"notify")
        first = self.adapter.receive("notifications-dispatch-worker")[0]
        self.clock.advance(10)
        self.adapter.abandon("notifications-dispatch-worker", first)
        self.assertEqual(first.delivery_count, 1)
        second = self.adapter.receive("notifications-dispatch-worker")[0]
        self.assertEqual(second.delivery_count, 2)
        self.clock.advance(31)
        with self.assertRaises(ProviderResponseError) as caught:
            self.adapter.complete("notifications-dispatch-worker", second)
        self.assertEqual(caught.exception.status, 410)
        self.assertIn("ack deadline expired", str(caught.exception))
        third = self.adapter.receive("notifications-dispatch-worker")[0]
        self.assertEqual(third.delivery_count, 3)
        self.adapter.dead_letter(
            "notifications-dispatch-worker",
            third,
            "ContractRejected",
            "synthetic contract failure",
        )
        self.assertEqual(len(self.transport.dead_letters), 1)
        dlq = self.transport.dead_letters[0]
        self.assertEqual(dlq["message_id"], message_id)
        self.assertEqual(dlq["reason"], "ContractRejected")
        self.assertEqual(dlq["description"], "synthetic contract failure")
        self.assertEqual(self.adapter.receive("notifications-dispatch-worker"), [])

    def test_settlement_guards_and_delivery_count_overflow(self) -> None:
        self.adapter.send("orders-outbox", b"body")
        message = self.adapter.receive("orders-outbox-worker")[0]
        self.adapter.complete("orders-outbox-worker", message)
        with self.assertRaises(AdapterValidationError):
            self.adapter.complete("orders-outbox-worker", message)
        other_subscription_message = ReceivedMessage(
            message_id="x",
            body=b"body",
            content_type="application/json",
            ack_id="ack-x",
            locked_until=self.clock() + timedelta(seconds=30),
        )
        with self.assertRaises(AdapterValidationError):
            self.adapter.abandon("orders-outbox-worker", other_subscription_message)
        with self.assertRaises(AdapterValidationError):
            self.adapter.dead_letter("orders-outbox-worker", message, "", "description")
        with self.assertRaises(AdapterValidationError):
            self.adapter.dead_letter("orders-outbox-worker", message, "reason", "")
        strict_config = PubSubConfig(
            project_id="example-gcp-portability-lab",
            allowed_topics=frozenset({"orders-outbox"}),
            allowed_subscriptions=frozenset({"orders-outbox-worker"}),
            max_delivery_attempts=5,
        )
        strict_adapter = GcpPubSubAdapter(
            strict_config,
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )
        strict_adapter.send("orders-outbox", b"body")
        for expected_delivery in range(1, 6):
            delivered = strict_adapter.receive("orders-outbox-worker")
            self.assertEqual(len(delivered), 1)
            self.assertEqual(delivered[0].delivery_count, expected_delivery)
            strict_adapter.abandon("orders-outbox-worker", delivered[0])
        with self.assertRaises(ProviderResponseError) as caught:
            strict_adapter.receive("orders-outbox-worker")
        self.assertEqual(caught.exception.status, 410)

    def test_pubsub_requires_bearer_token_and_fails_closed(self) -> None:
        token_adapter = GcpPubSubAdapter(
            self.config,
            token_provider=FakeTokenProvider(token_type="MAC"),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            token_adapter.receive("orders-outbox-worker")
        self.assertEqual(caught.exception.status, 401)
        expired_adapter = GcpPubSubAdapter(
            self.config,
            token_provider=FakeTokenProvider(expires_delta_seconds=-1),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            expired_adapter.send("orders-outbox", b"body")
        self.assertEqual(caught.exception.status, 401)
        blocked_adapter = GcpPubSubAdapter(
            self.config,
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.send("orders-outbox", b"body")
        blocked_adapter = GcpPubSubAdapter(
            self.config,
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.receive("orders-outbox-worker")


class ObservabilityContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.envelopes: list[Mapping[str, Any]] = []
        sink = self

        class RecordingSink:
            def emit(self, envelope: Mapping[str, Any]) -> None:
                sink.envelopes.append(envelope)

        self.recording_sink = RecordingSink()
        self.adapter = CloudMonitoringObservabilityAdapter(
            project_id="example-gcp-portability-lab",
            service_name="order-service",
            notification_channel="projects/example-gcp-portability-lab/notificationChannels/1234567890",
            sink=self.recording_sink,
            clock=FixedClock(),
        )

    def test_observability_maps_and_redacts_sensitive_values(self) -> None:
        self.assertIsInstance(self.adapter, TelemetryPort)
        sensitive_key = "pass" + "word"
        sensitive_value = "synthetic" + "-value-not-real"
        jwt_like = "eyJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJzeW50aGV0aWMifQ.c2lnbmF0dXJl"
        event = TelemetryEvent(
            kind="metric",
            name="orders.checkout.duration_ms",
            timestamp=BASE_TIME,
            trace_id="0123456789abcdef0123456789abcdef",
            span_id="0123456789abcdef",
            attributes={
                "http.response.status_code": 200,
                "duration_ms": 12.5,
                "success": True,
                "note": (
                    "contact user@example.com Bearer abc.def.ghi "
                    + jwt_like
                    + " password=synthetic-value"
                ),
                "long_value": "x" * 700,
                sensitive_key: sensitive_value,
                "user_email": "user@example.com",
            },
        )
        envelope = self.adapter.emit(event)
        self.assertEqual(len(self.envelopes), 1)
        self.assertIs(envelope, self.envelopes[0])
        self.assertEqual(envelope["schema_version"], 1)
        self.assertEqual(envelope["provider"], "gcp-cloud-monitoring")
        self.assertEqual(envelope["cloud.provider"], "gcp")
        self.assertEqual(envelope["cloud.platform"], "gcp_cloud_monitoring")
        self.assertEqual(envelope["gcp.project_id"], "example-gcp-portability-lab")
        self.assertEqual(envelope["service.name"], "order-service")
        self.assertEqual(envelope["deployment.environment"], "gcp-dev")
        self.assertEqual(envelope["telemetry.kind"], "metric")
        self.assertEqual(envelope["telemetry.name"], "orders.checkout.duration_ms")
        self.assertEqual(envelope["trace_id"], "0123456789abcdef0123456789abcdef")
        self.assertEqual(envelope["span_id"], "0123456789abcdef")
        self.assertEqual(envelope["time_unix_nano"], int(BASE_TIME.timestamp() * 1_000_000_000))
        self.assertEqual(envelope["timestamp_utc"], "2026-12-18T12:00:00Z")
        attrs = envelope["attributes"]
        self.assertEqual(attrs["http.response.status_code"], 200)
        self.assertEqual(attrs["duration_ms"], 12.5)
        self.assertIs(attrs["success"], True)
        self.assertEqual(attrs[sensitive_key], "[REDACTED]")
        self.assertEqual(attrs["user_email"], "[REDACTED]")
        self.assertNotIn("user@example.com", attrs["note"])
        self.assertNotIn(jwt_like, attrs["note"])
        self.assertNotIn("abc.def.ghi", attrs["note"])
        self.assertNotIn("synthetic-value", attrs["note"])
        self.assertIn("[REDACTED_EMAIL]", attrs["note"])
        self.assertIn("Bearer [REDACTED]", attrs["note"])
        self.assertIn("[REDACTED_TOKEN]", attrs["note"])
        self.assertIn("password=[REDACTED]", attrs["note"])
        self.assertTrue(attrs["long_value"].endswith("...[TRUNCATED]"))
        self.assertLessEqual(len(attrs["long_value"]), 512)
        serialized = json.dumps(envelope)
        self.assertNotIn(sensitive_value, serialized)
        self.assertNotIn("user@example.com", serialized)

    def test_observability_validates_event_and_configuration(self) -> None:
        invalid_events = [
            TelemetryEvent(kind="span", name="valid", timestamp=BASE_TIME),
            TelemetryEvent(kind="log", name="1bad", timestamp=BASE_TIME),
            TelemetryEvent(kind="log", name="valid", timestamp=BASE_TIME, trace_id="ABC"),
            TelemetryEvent(kind="log", name="valid", timestamp=BASE_TIME, span_id="short"),
            TelemetryEvent(
                kind="metric",
                name="valid",
                timestamp=BASE_TIME,
                attributes={"bad key": 1},
            ),
            TelemetryEvent(
                kind="metric",
                name="valid",
                timestamp=BASE_TIME,
                attributes={f"attribute_{index}": index for index in range(33)},
            ),
            TelemetryEvent(
                kind="metric",
                name="valid",
                timestamp=BASE_TIME,
                attributes={"nan": float("nan")},
            ),
            TelemetryEvent(
                kind="metric",
                name="valid",
                timestamp=BASE_TIME,
                attributes={"nested": {"not": "allowed"}},
            ),
        ]
        for event in invalid_events:
            with self.subTest(event=event.name), self.assertRaises(AdapterValidationError):
                self.adapter.emit(event)
        with self.assertRaises(AdapterValidationError):
            TelemetryEvent(kind="log", name="valid", timestamp=datetime(2026, 12, 18, 12, 0, 0))
        with self.assertRaises(AdapterValidationError):
            CloudMonitoringObservabilityAdapter(
                project_id="example-gcp-portability-lab",
                service_name="order-service",
                notification_channel="projects/example-gcp-portability-lab/notificationChannels/1234567890",
                sink=self.recording_sink,
                environment="production",
            )
        with self.assertRaises(AdapterValidationError):
            CloudMonitoringObservabilityAdapter(
                project_id="Bad Project",
                service_name="order-service",
                notification_channel="projects/example-gcp-portability-lab/notificationChannels/1234567890",
                sink=self.recording_sink,
            )
        with self.assertRaises(AdapterValidationError):
            CloudMonitoringObservabilityAdapter(
                project_id="example-gcp-portability-lab",
                service_name="order-service",
                notification_channel="projects/example-gcp-portability-lab/notificationChannels/1234567890",
                sink=None,
            )


class ContractFixtureAndTerraformStaticTests(unittest.TestCase):
    def test_contract_fixture_is_honest_and_complete(self) -> None:
        fixture_path = PROJECT_ROOT / "fixtures" / "gcp_portability_contract.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        self.assertEqual(fixture["schema_version"], 1)
        self.assertEqual(fixture["reference"], "54")
        self.assertEqual(fixture["provider"], "gcp")
        self.assertEqual(fixture["environment"], "gcp-dev")
        status = fixture["status"]
        self.assertEqual(status["local_offline_validation"], "IMPLEMENTED_AND_EXECUTED")
        self.assertEqual(status["cloud_actions"], "NOT EXECUTED")
        self.assertFalse(status["cloud_verified"])
        self.assertFalse(status["feature_parity_claimed"])
        self.assertFalse(status["cross_cloud_equivalence_claimed"])
        self.assertFalse(status["zero_cost_claimed"])
        self.assertEqual(fixture["terraform"]["state_key"], "env/gcp-dev/terraform.tfstate")
        self.assertEqual(fixture["terraform"]["provider_version"], "8.2.0")
        self.assertEqual(fixture["terraform"]["vpc_cidr"], "10.54.0.0/16")
        self.assertNotIn("env/gcp-dev/terraform.tfstate", fixture["terraform"]["isolated_from_state_keys"])
        self.assertTrue(
            {"env/aws-dev/terraform.tfstate", "env/azure-dev/terraform.tfstate", "bootstrap/terraform.tfstate"}
            <= set(fixture["terraform"]["isolated_from_state_keys"])
        )
        self.assertTrue({"10.20.0.0/16", "10.52.0.0/16", "10.53.0.0/16"} <= set(fixture["terraform"]["isolated_from_cidrs"]))
        self.assertEqual(
            set(fixture["capabilities"]),
            {"storage", "messaging", "identity", "observability", "relational"},
        )
        for capability_name, capability in fixture["capabilities"].items():
            with self.subTest(capability=capability_name):
                self.assertTrue(capability["aws_reference"])
                self.assertTrue(capability["gcp_candidate"])
                self.assertTrue(capability["terraform_resources"])
                self.assertGreaterEqual(len(capability["non_equivalences"]), 3)
        procedures = fixture["cloud_only_procedures"]
        self.assertGreaterEqual(len(procedures), 6)
        for procedure in procedures:
            self.assertEqual(procedure["status"], "NOT EXECUTED")
            self.assertTrue(procedure["description"])
        procedure_ids = {procedure["id"] for procedure in procedures}
        self.assertEqual(
            procedure_ids,
            {
                "approval-gate",
                "terraform-backend-bootstrap",
                "terraform-init-plan",
                "terraform-apply",
                "runtime-contract-smoke",
                "teardown-residual",
            },
        )

    def test_terraform_root_static_guardrails(self) -> None:
        root = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform" / "environments" / "gcp-dev"
        required_files = {
            ".terraform.lock.hcl",
            "README.md",
            "backend.hcl.example",
            "backend.tf",
            "data.tf",
            "identity.tf",
            "locals.tf",
            "messaging.tf",
            "network.tf",
            "observability.tf",
            "outputs.tf",
            "providers.tf",
            "terraform.tfvars.example",
            "tests/gcp_plan.tftest.hcl",
            "variables.tf",
            "versions.tf",
        }
        actual_files = {
            str(path.relative_to(root))
            for path in root.rglob("*")
            if path.is_file() and ".terraform" not in path.parts and "__pycache__" not in path.parts
        }
        self.assertEqual(actual_files, required_files)
        self.assertFalse((root / ".terraform").exists())
        for forbidden_name in (".tfstate", ".tfplan"):
            self.assertEqual(list(root.rglob(f"*{forbidden_name}")), [])
        self.assertEqual(list(root.rglob("terraform.tfvars")), [])
        self.assertEqual(list(root.rglob("backend.hcl")), [])

        def text(name: str) -> str:
            return (root / name).read_text(encoding="utf-8")

        versions = text("versions.tf")
        self.assertIn('required_version = ">= 1.10.0"', versions)
        self.assertIn('source  = "hashicorp/google"', versions)
        self.assertIn('version = "= 8.2.0"', versions)
        lock = text(".terraform.lock.hcl")
        self.assertIn('version     = "8.2.0"', lock)
        self.assertIn("registry.terraform.io/hashicorp/google", lock)
        self.assertGreaterEqual(lock.count("zh:"), 8)
        self.assertIn("h1:", lock)

        providers = text("providers.tf")
        self.assertIn("project = var.project_id", providers)
        self.assertIn("region  = var.region", providers)
        self.assertNotIn("credentials", providers)
        self.assertNotIn("private_key", providers)
        backend = text("backend.tf")
        self.assertIn('backend "gcs"', backend)
        self.assertIn('prefix = "env/gcp-dev/terraform.tfstate"', backend)
        self.assertNotIn("env/aws-dev/terraform.tfstate", backend)
        self.assertNotIn("env/azure-dev/terraform.tfstate", backend)
        backend_example = text("backend.hcl.example")
        self.assertIn("bucket", backend_example)
        self.assertIn("prefix", backend_example)
        self.assertIn("env/gcp-dev/terraform.tfstate", backend_example)
        self.assertTrue(all(line.startswith("#") or "=" in line for line in backend_example.splitlines() if line.strip()))

        variables = text("variables.tf")
        for required_pattern in (
            'var.environment == "gcp-dev"',
            'var.data_class == "synthetic"',
            'contains(["us-central1", "us-east1", "us-west1", "europe-west1", "europe-west4"], var.region)',
            "var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 100",
            "var.sql_disk_size_gb >= 10 && var.sql_disk_size_gb <= 128",
            "length(distinct(var.database_names)) == length(var.database_names)",
            'contains(["db-f1-micro", "db-g1-small"], var.sql_tier)',
            '!contains(["10.20.0.0/16", "10.52.0.0/16", "10.53.0.0/16"], var.vpc_cidr)',
        ):
            self.assertIn(required_pattern, variables)

        locals_text = text("locals.tf")
        for label_key in ("env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center", "track"):
            self.assertIn(label_key, locals_text)
        self.assertIn('iac-owner   = "terraform-gcp"', locals_text)
        self.assertIn('storage_public_access_prevention', locals_text)
        self.assertIn('"enforced"', locals_text)
        self.assertIn("storage_uniform_bucket_level_access = true", locals_text)
        self.assertIn("cloud_sql_public_ip_enabled         = false", locals_text)
        self.assertIn("cloud_sql_private_network_enabled   = true", locals_text)
        self.assertIn("cloudsql_iam_auth_enabled           = true", locals_text)

        network = text("network.tf")
        for pattern in (
            'resource "google_project_service" "required"',
            'resource "google_compute_network" "this"',
            "auto_create_subnetworks         = false",
            "delete_default_routes_on_create = true",
            "private_ip_google_access = true",
            'purpose       = "VPC_PEERING"',
            "servicenetworking.googleapis.com",
            'resource "google_compute_firewall" "allow_private_services"',
            'resource "google_compute_firewall" "deny_internet_ingress"',
            'source_ranges = ["0.0.0.0/0"]',
            'protocol = "all"',
        ):
            self.assertIn(pattern, network)

        data = text("data.tf")
        for pattern in (
            'public_access_prevention    = local.guardrails.storage_public_access_prevention',
            'uniform_bucket_level_access = local.guardrails.storage_uniform_bucket_level_access',
            'versioning {',
            'lifecycle_rule {',
            'resource "google_sql_database_instance" "this"',
            'edition                     = "ENTERPRISE"',
            'ipv4_enabled                                  = local.guardrails.cloud_sql_public_ip_enabled',
            'private_network                               = google_compute_network.this.id',
            'ssl_mode                                      = "ENCRYPTED_ONLY"',
            'name  = "cloudsql_iam_authentication"',
            'value = "on"',
            'resource "google_sql_user" "sql_admin"',
            'type     = "CLOUD_IAM_USER"',
            'resource "google_sql_database" "service"',
            'for_each = toset(var.database_names)',
        ):
            self.assertIn(pattern, data)
        self.assertNotIn("password =", data)
        self.assertNotIn("administrator_password", data)

        messaging = text("messaging.tf")
        for pattern in (
            'name                       = "orders-outbox"',
            'name                       = "notifications-dispatch"',
            'name                       = "ecommerce-events"',
            'name                       = "orders-outbox-worker"',
            'name                       = "notifications-dispatch-worker"',
            'name                       = "catalog-projection"',
            'name                       = "order-audit"',
            "dead_letter_policy {",
            "max_delivery_attempts = local.guardrails.pubsub_max_delivery_attempts",
            'enforce_in_transit          = true',
        ):
            self.assertIn(pattern, messaging)

        identity = text("identity.tf")
        self.assertIn('resource "google_service_account" "service"', identity)
        self.assertIn('resource "google_service_account" "deployment"', identity)
        self.assertIn('resource "google_iam_workload_identity_pool" "github"', identity)
        self.assertIn('resource "google_iam_workload_identity_pool_provider" "github"', identity)
        self.assertIn('issuer_uri        = "https://token.actions.githubusercontent.com"', identity)
        self.assertIn("attribute_condition", identity)
        self.assertIn('role               = "roles/iam.workloadIdentityUser"', identity)
        self.assertIn('role    = "roles/monitoring.metricWriter"', identity)
        self.assertIn('role    = "roles/logging.logWriter"', identity)
        self.assertIn('role    = "roles/cloudsql.client"', identity)
        self.assertIn('role    = "roles/viewer"', identity)
        self.assertIn('role    = "roles/pubsub.publisher"', identity)
        self.assertIn('role         = "roles/pubsub.subscriber"', identity)
        self.assertIn('role   = "roles/storage.objectAdmin"', identity)
        self.assertNotIn("google_service_account_key", identity)
        self.assertNotIn("Owner", identity)
        self.assertNotIn("Editor", identity)

        observability = text("observability.tf")
        self.assertIn('resource "google_monitoring_notification_channel" "email"', observability)
        self.assertEqual(observability.count('resource "google_monitoring_alert_policy"'), 3)
        self.assertIn('resource "google_billing_budget" "monthly"', observability)
        self.assertIn('threshold_percent = 0.5', observability)
        self.assertIn('threshold_percent = 1.0', observability)
        self.assertIn('calendar_period = "MONTH"', observability)

        outputs = text("outputs.tf")
        self.assertIn('output "private_networking_only"', outputs)
        self.assertIn('output "role_assignment_count"', outputs)
        self.assertIn('output "wif_binding_count"', outputs)
        self.assertIn('output "metric_alert_count"', outputs)
        test_hcl = text("tests/gcp_plan.tftest.hcl")
        self.assertIn('mock_provider "google" {}', test_hcl)
        self.assertEqual(test_hcl.count("\nrun \""), 13)
        self.assertIn("expect_failures = [var.environment]", test_hcl)
        self.assertIn("expect_failures = [var.monthly_budget_usd]", test_hcl)
        self.assertIn("expect_failures = [var.billing_account_id]", test_hcl)


if __name__ == "__main__":
    unittest.main()
