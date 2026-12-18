#!/usr/bin/env python3
"""Local contract tests for the Azure portability adapters (reference 53).

All provider transports are deterministic fakes. No Azure SDK, credential,
network request, Terraform backend or cloud API is used by this suite.
"""

from __future__ import annotations

import hashlib
import json
import sys
import unittest
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Mapping
from urllib.parse import parse_qs, unquote, urlsplit

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from azure_portability.contracts import (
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
from azure_portability.azure_adapters import (
    AzureBlobStorageAdapter,
    AzureManagedIdentityTokenProvider,
    AzureMonitorObservabilityAdapter,
    AzureServiceBusAdapter,
    ServiceBusConfig,
    TransportReceivedMessage,
)
from azure_portability.guardrails import (
    FailClosedHttpTransport,
    HttpResponse,
    SERVICEBUS_RESOURCE,
    STORAGE_RESOURCE,
)

BASE_TIME = datetime(2026, 12, 18, 12, 0, 0, tzinfo=timezone.utc)
FAKE_TOKEN_TEXT = "fake-local-contract-token-not-a-real-secret"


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
            provider="azure-entra-id",
            credential_kind="user_assigned_managed_identity",
            client_id="00000000-0000-0000-0000-000000000010",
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


class FakeBlobTransport:
    """In-memory HTTP-shaped Blob transport for contract tests only."""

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
            raise AssertionError(f"unexpected Blob URL: {url}")
        key = unquote(url[len(self.base_url):])
        authorization = headers.get("Authorization", "")
        if not authorization.startswith("Bearer "):
            return HttpResponse(401)
        if "x-ms-version" not in headers or "x-ms-date" not in headers:
            return HttpResponse(400)
        if method == "PUT":
            self.objects[key] = {
                "body": body or b"",
                "content_type": headers.get("Content-Type", "application/octet-stream"),
                "sha256": headers.get("x-ms-meta-sha256", ""),
                "version_id": f"v{len(self.objects) + 1}",
                "etag": f'"etag-{len(self.objects) + 1}"',
            }
            return HttpResponse(
                201,
                {
                    "ETag": self.objects[key]["etag"],
                    "x-ms-version-id": self.objects[key]["version_id"],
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
                    "x-ms-version-id": item["version_id"],
                    "x-ms-meta-sha256": sha_header,
                },
                item["body"],
            )
        if method == "DELETE":
            existed = self.objects.pop(key, None) is not None
            return HttpResponse(202 if existed else 404)
        return HttpResponse(405)


class FakeServiceBusTransport:
    """In-memory broker transport preserving lock/settlement semantics."""

    def __init__(self, clock: FixedClock) -> None:
        self.clock = clock
        self.queues: dict[str, list[dict[str, Any]]] = {}
        self.dead_letters: list[dict[str, Any]] = []
        self.settlements: list[tuple[str, str, str]] = []
        self.calls: list[str] = []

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
        self.calls.append(f"send:{namespace}:{queue}")
        self.queues.setdefault(queue, []).append(
            {
                "message_id": message_id,
                "body": body,
                "content_type": content_type,
                "correlation_id": correlation_id,
                "properties": dict(properties),
                "delivery_count": 0,
                "lock_token": None,
                "locked_until": None,
                "settlement_url": None,
            }
        )

    def peek_lock(
        self,
        namespace: str,
        queue: str,
        timeout_seconds: int,
    ) -> TransportReceivedMessage | None:
        self.calls.append(f"peek:{namespace}:{queue}:{timeout_seconds}")
        for item in self.queues.get(queue, []):
            if item["lock_token"] is not None:
                if item["locked_until"] > self.clock():
                    continue
                item["lock_token"] = None
                item["locked_until"] = None
            item["delivery_count"] += 1
            item["lock_token"] = f"lock-{item['message_id']}-{item['delivery_count']}"
            item["locked_until"] = self.clock() + timedelta(seconds=30)
            item["settlement_url"] = f"https://{namespace}.servicebus.windows.net/{queue}/messages/{item['message_id']}/{item['lock_token']}"
            return TransportReceivedMessage(
                message_id=item["message_id"],
                body=item["body"],
                content_type=item["content_type"],
                lock_token=item["lock_token"],
                locked_until=item["locked_until"],
                correlation_id=item["correlation_id"],
                properties=dict(item["properties"]),
                delivery_count=item["delivery_count"],
                settlement_url=item["settlement_url"],
            )
        return None

    def settle(
        self,
        namespace: str,
        queue: str,
        received: TransportReceivedMessage,
        action: str,
        *,
        reason: str = "",
        description: str = "",
    ) -> None:
        self.calls.append(f"settle:{action}:{namespace}:{queue}")
        self.settlements.append((queue, received.message_id, action))
        items = self.queues.get(queue, [])
        for index, item in enumerate(items):
            if item["message_id"] != received.message_id or item["lock_token"] != received.lock_token:
                continue
            if action == "complete":
                items.pop(index)
            elif action == "abandon":
                item["lock_token"] = None
                item["locked_until"] = None
            elif action == "dead_letter":
                items.pop(index)
                self.dead_letters.append(
                    {
                        "queue": queue,
                        "message_id": receive_id(received),
                        "reason": reason,
                        "description": description,
                    }
                )
            else:
                raise AssertionError(f"unexpected settlement action {action}")
            return
        raise AssertionError("settlement target not found in fake broker")


def receive_id(received: TransportReceivedMessage) -> str:
    return received.message_id


def imds_response(
    *,
    token_text: str = FAKE_TOKEN_TEXT,
    expires_on: int | None = None,
    resource: str = STORAGE_RESOURCE,
    token_type: str = "Bearer",
) -> HttpResponse:
    expiry = expires_on if expires_on is not None else int((BASE_TIME + timedelta(hours=1)).timestamp())
    payload = {
        "access_token": token_text,
        "expires_on": str(expiry),
        "resource": resource,
        "token_type": token_type,
    }
    return HttpResponse(200, {"Content-Type": "application/json"}, json.dumps(payload).encode("utf-8"))


class ManagedIdentityContractTests(unittest.TestCase):
    def test_imds_token_request_cache_and_refresh(self) -> None:
        clock = FixedClock()
        transport = FakeHttpTransport(
            [
                imds_response(),
                imds_response(token_text="fake-refreshed-token-not-real-secret-value"),
            ]
        )
        provider = AzureManagedIdentityTokenProvider(
            client_id="00000000-0000-0000-0000-000000000010",
            transport=transport,
            clock=clock,
        )
        self.assertIsInstance(provider, TokenProvider)
        descriptor = provider.identity()
        self.assertEqual(descriptor.provider, "azure-entra-id")
        self.assertEqual(descriptor.credential_kind, "user_assigned_managed_identity")
        self.assertEqual(descriptor.client_id, "00000000-0000-0000-0000-000000000010")
        token1 = provider.get_token(STORAGE_RESOURCE)
        self.assertEqual(len(transport.calls), 1)
        call = transport.calls[0]
        self.assertEqual(call["method"], "GET")
        self.assertEqual(call["headers"]["Metadata"], "true")
        parsed = urlsplit(call["url"])
        self.assertEqual(parsed.scheme, "http")
        self.assertEqual(parsed.netloc, "169.254.169.254")
        self.assertEqual(parsed.path, "/metadata/identity/oauth2/token")
        query = parse_qs(parsed.query)
        self.assertEqual(query["api-version"], ["2018-02-01"])
        self.assertEqual(query["resource"], [STORAGE_RESOURCE])
        self.assertEqual(query["client_id"], ["00000000-0000-0000-0000-000000000010"])
        self.assertNotIn(FAKE_TOKEN_TEXT, repr(token1))
        self.assertEqual(token1.token_type, "Bearer")
        self.assertEqual(token1.expires_on, datetime.fromtimestamp(int((BASE_TIME + timedelta(hours=1)).timestamp()), tz=timezone.utc))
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

    def test_system_assigned_identity_omits_client_id(self) -> None:
        transport = FakeHttpTransport([imds_response()])
        provider = AzureManagedIdentityTokenProvider(transport=transport, clock=FixedClock())
        self.assertEqual(provider.identity().credential_kind, "system_assigned_managed_identity")
        provider.get_token(STORAGE_RESOURCE)
        query = parse_qs(urlsplit(transport.calls[0]["url"]).query)
        self.assertNotIn("client_id", query)

    def test_managed_identity_fails_closed_without_injected_transport(self) -> None:
        provider = AzureManagedIdentityTokenProvider()
        self.assertIsInstance(provider._transport, FailClosedHttpTransport)
        with self.assertRaises(CloudExecutionBlocked):
            provider.get_token(STORAGE_RESOURCE)

    def test_managed_identity_rejects_bad_payloads_and_configuration(self) -> None:
        bad_payloads = [
            HttpResponse(500),
            HttpResponse(200, {}, b"not-json"),
            HttpResponse(200, {}, b"[]"),
            HttpResponse(200, {}, json.dumps({"token_type": "Bearer"}).encode()),
            HttpResponse(200, {}, json.dumps({"access_token": FAKE_TOKEN_TEXT, "expires_on": "bad"}).encode()),
            HttpResponse(200, {}, json.dumps({"access_token": FAKE_TOKEN_TEXT, "expires_on": "1"}).encode()),
            imds_response(token_type="SharedAccessSignature"),
            imds_response(resource="https://management.azure.com/"),
        ]
        for response in bad_payloads:
            with self.subTest(status=response.status, body=response.body[:40]):
                provider = AzureManagedIdentityTokenProvider(
                    transport=FakeHttpTransport([response]),
                    clock=FixedClock(),
                )
                with self.assertRaises(ProviderResponseError) as caught:
                    provider.get_token(STORAGE_RESOURCE)
                self.assertNotIn(FAKE_TOKEN_TEXT, str(caught.exception))
        with self.assertRaises(AdapterValidationError):
            AzureManagedIdentityTokenProvider(client_id="not-a-guid")
        with self.assertRaises(AdapterValidationError):
            AzureManagedIdentityTokenProvider(endpoint="http://169.254.169.254.evil.example/token")
        with self.assertRaises(AdapterValidationError):
            AzureManagedIdentityTokenProvider(api_version="1999-01-01")
        with self.assertRaises(AdapterValidationError):
            AzureManagedIdentityTokenProvider(transport=FakeHttpTransport([]), refresh_skew_seconds=-1)
        provider = AzureManagedIdentityTokenProvider(transport=FakeHttpTransport([]), clock=FixedClock())
        for resource in ("http://storage.azure.com/", "https://storage.azure.com/?x=1", "not-a-uri", ""):
            with self.subTest(resource=resource), self.assertRaises(AdapterValidationError):
                provider.get_token(resource)


class BlobStorageContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FixedClock()
        self.tokens = FakeTokenProvider()
        self.transport = FakeBlobTransport("https://azptdevt6k2m9st.blob.core.windows.net/invoice-documents")
        self.adapter = AzureBlobStorageAdapter(
            account_name="azptdevt6k2m9st",
            container_name="invoice-documents",
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )

    def test_blob_roundtrip_uses_entra_bearer_and_sha256(self) -> None:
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
        self.assertEqual(stored.version_id, "v1")
        self.assertEqual(stored.etag, '"etag-1"')
        self.assertEqual(self.tokens.requested[0], STORAGE_RESOURCE)
        put_call = self.transport.calls[0]
        self.assertEqual(put_call["method"], "PUT")
        self.assertIn("invoices/2026/order%2042.pdf", put_call["url"])
        self.assertEqual(put_call["headers"]["Authorization"], f"Bearer {FAKE_TOKEN_TEXT}")
        self.assertEqual(put_call["headers"]["x-ms-blob-type"], "BlockBlob")
        self.assertEqual(put_call["headers"]["x-ms-meta-sha256"], expected_sha)
        self.assertEqual(put_call["headers"]["x-ms-meta-order_id"], "order-42")
        self.assertNotIn("sig=", put_call["url"])
        self.assertNotIn("x-ms-account-key", {key.lower() for key in put_call["headers"]})
        body, metadata = self.adapter.get_object("invoices/2026/order 42.pdf")
        self.assertEqual(body, data)
        self.assertEqual(metadata.sha256, expected_sha)
        self.assertEqual(metadata.content_type, "application/pdf")
        self.assertEqual(metadata.version_id, "v1")
        self.assertTrue(self.adapter.delete_object("invoices/2026/order 42.pdf"))
        self.assertFalse(self.adapter.delete_object("invoices/2026/order 42.pdf"))
        with self.assertRaises(NotFoundError):
            self.adapter.get_object("invoices/2026/order 42.pdf")

    def test_blob_rejects_unsafe_keys_and_invalid_inputs(self) -> None:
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
            AzureBlobStorageAdapter(
                account_name="Bad_Account",
                container_name="invoice-documents",
                token_provider=self.tokens,
                transport=self.transport,
            )
        with self.assertRaises(AdapterValidationError):
            AzureBlobStorageAdapter(
                account_name="azptdevt6k2m9st",
                container_name="-bad-",
                token_provider=self.tokens,
                transport=self.transport,
            )

    def test_blob_integrity_mismatch_and_provider_errors(self) -> None:
        self.adapter.put_object("invoices/a.txt", b"synthetic")
        self.transport.tamper_sha256_for.add("invoices/a.txt")
        with self.assertRaises(IntegrityError):
            self.adapter.get_object("invoices/a.txt")
        self.transport.fail_next_status = 403
        with self.assertRaises(ProviderResponseError) as caught:
            self.adapter.put_object("invoices/b.txt", b"synthetic")
        self.assertEqual(caught.exception.status, 403)
        self.assertNotIn(FAKE_TOKEN_TEXT, str(caught.exception))

    def test_blob_requires_bearer_token_and_fails_closed(self) -> None:
        sas_provider = FakeTokenProvider(token_type="SharedAccessSignature")
        adapter = AzureBlobStorageAdapter(
            account_name="azptdevt6k2m9st",
            container_name="invoice-documents",
            token_provider=sas_provider,
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            adapter.put_object("invoices/a.txt", b"data")
        self.assertEqual(caught.exception.status, 401)
        expired_provider = FakeTokenProvider(expires_delta_seconds=-1)
        adapter = AzureBlobStorageAdapter(
            account_name="azptdevt6k2m9st",
            container_name="invoice-documents",
            token_provider=expired_provider,
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            adapter.put_object("invoices/a.txt", b"data")
        self.assertEqual(caught.exception.status, 401)
        blocked_adapter = AzureBlobStorageAdapter(
            account_name="azptdevt6k2m9st",
            container_name="invoice-documents",
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.put_object("invoices/a.txt", b"data")


class ServiceBusContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.clock = FixedClock()
        self.tokens = FakeTokenProvider()
        self.transport = FakeServiceBusTransport(self.clock)
        self.config = ServiceBusConfig(
            namespace="sb-azpt-azure-dev-t6k2m9",
            allowed_queues=frozenset({"orders-outbox", "notifications-dispatch"}),
        )
        self.adapter = AzureServiceBusAdapter(
            self.config,
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )

    def test_send_receive_complete_and_allowlist(self) -> None:
        self.assertIsInstance(self.adapter, MessageBusPort)
        message_id = self.adapter.send(
            "orders-outbox",
            b'{"eventId":"evt-1"}',
            content_type="application/json",
            correlation_id="order-42",
            properties={"schema": "ecom.orders.v1"},
        )
        self.assertTrue(message_id)
        self.assertEqual(self.tokens.requested[0], SERVICEBUS_RESOURCE)
        self.assertEqual(self.transport.calls[0], f"send:{self.config.namespace}:orders-outbox")
        received = self.adapter.receive("orders-outbox", max_messages=1, timeout_seconds=5)
        self.assertEqual(len(received), 1)
        message = received[0]
        self.assertEqual(message.message_id, message_id)
        self.assertEqual(message.body, b'{"eventId":"evt-1"}')
        self.assertEqual(message.correlation_id, "order-42")
        self.assertEqual(message.properties, {"schema": "ecom.orders.v1"})
        self.assertEqual(message.delivery_count, 1)
        self.assertTrue(message.lock_token.startswith("lock-"))
        self.assertEqual(self.adapter.receive("orders-outbox"), [])
        self.adapter.complete("orders-outbox", message)
        self.assertEqual(self.transport.settlements, [("orders-outbox", message_id, "complete")])
        self.assertEqual(self.transport.queues["orders-outbox"], [])
        self.assertEqual(self.adapter.receive("orders-outbox"), [])
        self.assertEqual(
            self.adapter.send("orders-outbox", b"body", message_id="explicit-id"),
            "explicit-id",
        )

    def test_send_validation_rejects_bad_inputs(self) -> None:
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
            self.adapter.receive("orders-outbox", max_messages=0)
        with self.assertRaises(AdapterValidationError):
            self.adapter.receive("orders-outbox", timeout_seconds=61)
        with self.assertRaises(AdapterValidationError):
            ServiceBusConfig(namespace="bad", allowed_queues=frozenset({"q"}))
        with self.assertRaises(AdapterValidationError):
            ServiceBusConfig(namespace="sb-valid-name", allowed_queues=frozenset())

    def test_abandon_redelivery_lock_expiry_and_dead_letter(self) -> None:
        message_id = self.adapter.send("notifications-dispatch", b"notify")
        first = self.adapter.receive("notifications-dispatch")[0]
        self.clock.advance(10)
        self.adapter.abandon("notifications-dispatch", first)
        self.assertEqual(first.delivery_count, 1)
        second = self.adapter.receive("notifications-dispatch")[0]
        self.assertEqual(second.delivery_count, 2)
        self.clock.advance(31)
        with self.assertRaises(ProviderResponseError) as caught:
            self.adapter.complete("notifications-dispatch", second)
        self.assertEqual(caught.exception.status, 410)
        self.assertIn("lock expired", str(caught.exception))
        third = self.adapter.receive("notifications-dispatch")[0]
        self.assertEqual(third.delivery_count, 3)
        self.adapter.dead_letter(
            "notifications-dispatch",
            third,
            "ContractRejected",
            "synthetic contract failure",
        )
        self.assertEqual(len(self.transport.dead_letters), 1)
        dlq = self.transport.dead_letters[0]
        self.assertEqual(dlq["message_id"], message_id)
        self.assertEqual(dlq["reason"], "ContractRejected")
        self.assertEqual(dlq["description"], "synthetic contract failure")
        self.assertEqual(self.adapter.receive("notifications-dispatch"), [])

    def test_settlement_guards_and_delivery_count_overflow(self) -> None:
        self.adapter.send("orders-outbox", b"body")
        message = self.adapter.receive("orders-outbox")[0]
        self.adapter.complete("orders-outbox", message)
        with self.assertRaises(AdapterValidationError):
            self.adapter.complete("orders-outbox", message)
        other_queue_message = ReceivedMessage(
            message_id="x",
            body=b"body",
            content_type="application/json",
            lock_token="lock-x",
            locked_until=self.clock() + timedelta(seconds=30),
        )
        with self.assertRaises(AdapterValidationError):
            self.adapter.abandon("orders-outbox", other_queue_message)
        with self.assertRaises(AdapterValidationError):
            self.adapter.dead_letter("orders-outbox", message, "", "description")
        with self.assertRaises(AdapterValidationError):
            self.adapter.dead_letter("orders-outbox", message, "reason", "")
        strict_config = ServiceBusConfig(
            namespace="sb-azpt-azure-dev-t6k2m9",
            allowed_queues=frozenset({"orders-outbox"}),
            max_delivery_count=1,
        )
        strict_adapter = AzureServiceBusAdapter(
            strict_config,
            token_provider=self.tokens,
            transport=self.transport,
            clock=self.clock,
        )
        strict_adapter.send("orders-outbox", b"body")
        first_delivery = strict_adapter.receive("orders-outbox")
        self.assertEqual(len(first_delivery), 1)
        self.assertEqual(first_delivery[0].delivery_count, 1)
        self.clock.advance(60)
        with self.assertRaises(ProviderResponseError) as caught:
            strict_adapter.receive("orders-outbox")
        self.assertEqual(caught.exception.status, 410)

    def test_servicebus_requires_bearer_token_and_fails_closed(self) -> None:
        sas_adapter = AzureServiceBusAdapter(
            self.config,
            token_provider=FakeTokenProvider(token_type="SharedAccessSignature"),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            sas_adapter.receive("orders-outbox")
        self.assertEqual(caught.exception.status, 401)
        expired_adapter = AzureServiceBusAdapter(
            self.config,
            token_provider=FakeTokenProvider(expires_delta_seconds=-1),
            transport=self.transport,
            clock=self.clock,
        )
        with self.assertRaises(ProviderResponseError) as caught:
            expired_adapter.send("orders-outbox", b"body")
        self.assertEqual(caught.exception.status, 401)
        blocked_adapter = AzureServiceBusAdapter(
            self.config,
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.send("orders-outbox", b"body")
        blocked_adapter = AzureServiceBusAdapter(
            self.config,
            token_provider=self.tokens,
            clock=self.clock,
        )
        with self.assertRaises(CloudExecutionBlocked):
            blocked_adapter.receive("orders-outbox")


class ObservabilityContractTests(unittest.TestCase):
    def setUp(self) -> None:
        self.envelopes: list[Mapping[str, Any]] = []
        sink = self

        class RecordingSink:
            def emit(self, envelope: Mapping[str, Any]) -> None:
                sink.envelopes.append(envelope)

        self.recording_sink = RecordingSink()
        self.adapter = AzureMonitorObservabilityAdapter(
            service_name="order-service",
            workspace_name="law-azpt-azure-dev-t6k2m9",
            app_insights_name="appi-azpt-azure-dev-t6k2m9",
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
        self.assertEqual(envelope["provider"], "azure-monitor")
        self.assertEqual(envelope["cloud.provider"], "azure")
        self.assertEqual(envelope["cloud.platform"], "azure_monitor")
        self.assertEqual(envelope["service.name"], "order-service")
        self.assertEqual(envelope["deployment.environment"], "azure-dev")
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
        self.assertNotIn("InstrumentationKey=", serialized)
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
            AzureMonitorObservabilityAdapter(
                service_name="order-service",
                workspace_name="law-azpt-azure-dev-t6k2m9",
                app_insights_name="appi-azpt-azure-dev-t6k2m9",
                sink=self.recording_sink,
                environment="production",
            )
        with self.assertRaises(AdapterValidationError):
            AzureMonitorObservabilityAdapter(
                service_name="bad service",
                workspace_name="law-azpt-azure-dev-t6k2m9",
                app_insights_name="appi-azpt-azure-dev-t6k2m9",
                sink=self.recording_sink,
            )
        with self.assertRaises(AdapterValidationError):
            AzureMonitorObservabilityAdapter(
                service_name="order-service",
                workspace_name="law-azpt-azure-dev-t6k2m9",
                app_insights_name="appi-azpt-azure-dev-t6k2m9",
                sink=None,
            )


class ContractFixtureAndTerraformStaticTests(unittest.TestCase):
    def test_contract_fixture_is_honest_and_complete(self) -> None:
        fixture_path = PROJECT_ROOT / "fixtures" / "azure_portability_contract.json"
        fixture = json.loads(fixture_path.read_text(encoding="utf-8"))
        self.assertEqual(fixture["schema_version"], 1)
        self.assertEqual(fixture["reference"], "53")
        self.assertEqual(fixture["provider"], "azure")
        self.assertEqual(fixture["environment"], "azure-dev")
        status = fixture["status"]
        self.assertEqual(status["local_offline_validation"], "IMPLEMENTED_AND_EXECUTED")
        self.assertEqual(status["cloud_actions"], "NOT EXECUTED")
        self.assertFalse(status["cloud_verified"])
        self.assertFalse(status["feature_parity_claimed"])
        self.assertFalse(status["cross_cloud_equivalence_claimed"])
        self.assertFalse(status["zero_cost_claimed"])
        self.assertEqual(fixture["terraform"]["state_key"], "env/azure-dev/terraform.tfstate")
        self.assertEqual(fixture["terraform"]["provider_version"], "5.16.0")
        self.assertNotIn("env/azure-dev/terraform.tfstate", fixture["terraform"]["isolated_from_state_keys"])
        self.assertEqual(
            set(fixture["capabilities"]),
            {"storage", "messaging", "identity", "observability", "relational"},
        )
        for capability_name, capability in fixture["capabilities"].items():
            with self.subTest(capability=capability_name):
                self.assertTrue(capability["aws_reference"])
                self.assertTrue(capability["azure_candidate"])
                self.assertTrue(capability["terraform_resources"])
                self.assertGreaterEqual(len(capability["non_equivalences"]), 3)
        self.assertIn("storage", fixture["capabilities"])
        self.assertIn("messaging", fixture["capabilities"])
        self.assertIn("identity", fixture["capabilities"])
        self.assertIn("observability", fixture["capabilities"])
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
        root = WORKSPACE_ROOT / "05_INFRASTRUCTURE" / "terraform" / "environments" / "azure-dev"
        required_files = {
            ".terraform.lock.hcl",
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
            "README.md",
            "terraform.tfvars.example",
            "tests/azure_plan.tftest.hcl",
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
        self.assertIn('source  = "hashicorp/azurerm"', versions)
        self.assertIn('version = "= 5.16.0"', versions)
        lock = text(".terraform.lock.hcl")
        self.assertIn('version     = "5.16.0"', lock)
        self.assertIn("registry.terraform.io/hashicorp/azurerm", lock)
        self.assertGreaterEqual(lock.count("zh:"), 8)
        self.assertIn("h1:", lock)

        providers = text("providers.tf")
        self.assertIn("storage_use_azuread = true", providers)
        self.assertIn("prevent_deletion_if_contains_resources = true", providers)
        self.assertNotIn("access_key", providers)
        self.assertNotIn("client_secret", providers)
        backend = text("backend.tf")
        self.assertIn('backend "azurerm"', backend)
        self.assertIn('key              = "env/azure-dev/terraform.tfstate"', backend)
        self.assertIn("use_azuread_auth = true", backend)
        self.assertIn("use_oidc         = true", backend)
        self.assertNotIn("env/aws-dev/terraform.tfstate", backend)
        self.assertNotIn("env/gcp-dev/terraform.tfstate", backend)
        backend_example = text("backend.hcl.example")
        self.assertIn("resource_group_name", backend_example)
        self.assertNotIn("terraform.tfstate", backend_example.splitlines()[0])
        self.assertTrue(all(line.startswith("#") or "=" in line for line in backend_example.splitlines() if line.strip()))

        variables = text("variables.tf")
        for required_pattern in (
            'var.environment == "azure-dev"',
            'var.data_class == "synthetic"',
            'contains(["eastus", "westus2", "westus3", "westeurope", "northeurope"], var.location)',
            "var.monthly_budget_usd > 0 && var.monthly_budget_usd <= 100",
            'source  = "hashicorp/azurerm"',
        ):
            if required_pattern.startswith("source"):
                continue
            self.assertIn(required_pattern, variables)
        self.assertIn("var.postgres_storage_mb >= 32768 && var.postgres_storage_mb <= 131072", variables)
        self.assertIn("length(distinct(var.database_names)) == length(var.database_names)", variables)
        self.assertIn('verbatim = "Unused"'.replace('verbatim = "Unused"', "can(regex("), variables)

        locals_text = text("locals.tf")
        for tag_key in (
            "env",
            "owner",
            "purpose",
            "expiry",
            "iac-owner",
            "data-class",
            "cost-center",
        ):
            self.assertIn(tag_key, locals_text)
        self.assertIn('iac-owner   = "terraform-azure"', locals_text)
        self.assertIn('storage_public_network_access          = "Disabled"', locals_text)
        self.assertIn("storage_shared_access_key_enabled      = false", locals_text)
        self.assertIn('servicebus_sku                         = "Premium"', locals_text)
        self.assertIn("servicebus_public_network_access       = false", locals_text)
        self.assertIn("servicebus_local_auth_enabled          = false", locals_text)
        self.assertIn("postgres_public_network_access_enabled = false", locals_text)
        self.assertIn("postgres_entra_auth_enabled            = true", locals_text)
        self.assertIn("postgres_password_auth_enabled         = false", locals_text)

        network = text("network.tf")
        for pattern in (
            "privatelink.postgres.database.azure.com",
            "privatelink.blob.core.windows.net",
            "privatelink.servicebus.windows.net",
            'name    = "Microsoft.DBforPostgreSQL/flexibleServers"',
            'resource "azurerm_private_endpoint" "blob"',
            'resource "azurerm_private_endpoint" "servicebus"',
            'subresource_names              = ["blob"]',
            'subresource_names              = ["namespace"]',
            'default_outbound_access_enabled   = false',
            'private_endpoint_network_policies = "NetworkSecurityGroupEnabled"',
            'source_address_prefix       = "Internet"',
            'access                      = "Deny"',
        ):
            self.assertIn(pattern, network)
        self.assertNotIn("0.0.0.0/0", network)

        data = text("data.tf")
        for pattern in (
            "min_tls_version                   = local.guardrails.storage_min_tls_version",
            "https_traffic_only_enabled        = local.guardrails.storage_https_only",
            "public_network_access             = local.guardrails.storage_public_network_access",
            "shared_access_key_enabled         = local.guardrails.storage_shared_access_key_enabled",
            "default_to_oauth_authentication   = true",
            "local_user_enabled                = false",
            "default_action = \"Deny\"",
            "public_network_access_enabled = local.guardrails.postgres_public_network_access_enabled",
            "delegated_subnet_id           = azurerm_subnet.postgres.id",
            "private_dns_zone_id           = azurerm_private_dns_zone.postgres.id",
            "active_directory_auth_enabled = local.guardrails.postgres_entra_auth_enabled",
            "password_auth_enabled         = local.guardrails.postgres_password_auth_enabled",
            'resource "azurerm_postgresql_flexible_server_active_directory_administrator" "this"',
            'for_each  = toset(var.database_names)',
            "delete_after_days_since_modification_greater_than = var.blob_retention_days",
        ):
            self.assertIn(pattern, data)
        self.assertNotIn("administrator_password", data)
        self.assertNotIn("var.postgres_admin_password", data)

        messaging = text("messaging.tf")
        for pattern in (
            "sku                           = local.guardrails.servicebus_sku",
            "local_auth_enabled            = local.guardrails.servicebus_local_auth_enabled",
            "public_network_access_enabled = local.guardrails.servicebus_public_network_access",
            'name                                    = "orders-outbox"',
            'name                                    = "notifications-dispatch"',
            'name                                    = "ecommerce-events"',
            'name                                      = "catalog-projection"',
            'name                                      = "order-audit"',
            "dead_lettering_on_message_expiration    = true",
            "requires_duplicate_detection            = true",
        ):
            self.assertIn(pattern, messaging)

        identity = text("identity.tf")
        self.assertGreaterEqual(identity.count('resource "azurerm_user_assigned_identity"'), 2)
        self.assertIn('resource "azurerm_federated_identity_credential" "deployment"', identity)
        self.assertIn("https://token.actions.githubusercontent.com", identity)
        self.assertIn('audience                  = ["api://AzureADTokenExchange"]', identity)
        self.assertEqual(identity.count('resource "azurerm_role_assignment"'), 9)
        for role in (
            "Monitoring Metrics Publisher",
            "Azure Service Bus Data Sender",
            "Azure Service Bus Data Receiver",
            "Storage Blob Data Contributor",
        ):
            self.assertIn(role, identity)
        self.assertNotIn("Owner", identity)
        self.assertNotIn("Contributor\"", identity.replace("Data Contributor", ""))

        observability = text("observability.tf")
        self.assertIn('resource "azurerm_log_analytics_workspace" "this"', observability)
        self.assertIn('resource "azurerm_application_insights" "this"', observability)
        self.assertIn('resource "azurerm_monitor_action_group" "this"', observability)
        self.assertEqual(observability.count('resource "azurerm_monitor_metric_alert"'), 3)
        self.assertIn('resource "azurerm_monitor_diagnostic_setting" "postgres_logs"', observability)
        self.assertIn('resource "azurerm_consumption_budget_resource_group" "this"', observability)
        self.assertIn("daily_quota_gb               = var.log_daily_quota_gb", observability)
        self.assertIn("daily_data_cap_in_gb                 = var.app_insights_daily_data_cap_gb", observability)
        self.assertIn("threshold      = 100", observability)

        outputs = text("outputs.tf")
        self.assertIn('output "private_networking_only"', outputs)
        self.assertIn("sensitive   = true", outputs)
        test_hcl = text("tests/azure_plan.tftest.hcl")
        self.assertIn('mock_provider "azurerm" {}', test_hcl)
        self.assertGreaterEqual(test_hcl.count("\nrun \""), 8)
        self.assertIn("expect_failures = [var.environment]", test_hcl)
        self.assertIn("expect_failures = [var.monthly_budget_usd]", test_hcl)


if __name__ == "__main__":
    unittest.main()
