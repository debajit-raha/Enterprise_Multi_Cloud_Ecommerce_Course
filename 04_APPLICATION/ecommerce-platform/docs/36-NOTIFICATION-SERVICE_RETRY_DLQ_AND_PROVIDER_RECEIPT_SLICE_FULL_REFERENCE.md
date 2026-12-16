# 36 — Notification Service Retry, DLQ, Provider Adapter and Receipt Webhook Slice Full Reference

> **Reference order:** 36 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/36-NOTIFICATION-SERVICE_RETRY_DLQ_AND_PROVIDER_RECEIPT_SLICE_FULL_REFERENCE.md`
> **Service/scope:** `notification-service` retry scheduler/backoff, DLQ, provider adapter behind delivery port, signed delivery-receipt webhook reconciliation
> **Slice:** Adds deterministic local sandbox email provider adapter behind NotificationDelivery port with provider-mode router, retry worker for due FAILED attempts with attempts/backoff/maxAttempts DLQ (notification_dlq), signed provider receipt webhook (DELIVERED/BOUNCED) with timestamp tolerance/dedup/outbox state reconciliation, PII-safe responses, OpenAPI/contract validator update, real PostgreSQL test.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `35-AUDIT-SERVICE_PARTITION_MAINTENANCE_AND_ARCHIVE_SLICE_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `37-ANALYTICS-SERVICE_FLINK_PROJECTION_JOBS_SLICE_FULL_REFERENCE.md`

## Start here — real-life analogy, why it matters, and numbered visual map (reference 36)

**Analogy in plain words:** The post office has a retry desk: failed notices wait until backoff time, retry up to max attempts, then go to Dead Letter tray. A sandbox postman gives deterministic delivery/bounce. Provider sends a sealed delivery receipt (signed webhook); clerk checks seal/timestamp, dedups event ID, and marks DELIVERED/BOUNCED with matching outbox events.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Retry desk with waiting times | **NotificationRetryWorker due retries with attempts/next_attempt_at/backoff** | Retries transient failures without tight loops. | Lost failed notices or endless rapid retry. |
| Dead Letter tray | **DEAD_LETTERED status + notification_dlq table** | Stops retrying permanently failing notices and preserves evidence. | Infinite retries/queue clog. |
| Sandbox postman | **NotificationDeliveryRouter + SandboxEmailDelivery deterministic adapter** | Bounce-* fails, others delivered; no real email provider. | External email dependency/flaky tests. |
| Sealed delivery receipt | **POST /v1/notifications/receipts/{provider} HMAC/timestamp/tolerance + dedup + state/outbox reconcile** | Provider callback updates delivery status safely, PII-safe response. | Forged/replayed receipts or state/outbox mismatch. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply V3 retry/DLQ/receipt migration, provider/retry config, delivery router/sandbox, worker, receipt service/controller, OpenAPI/validator, tests. | Adds retry/backoff/DLQ and signed receipt reconciliation. | Build passes; contracts validator passes. |
| 2 | Run NotificationRetryReceiptIntegrationTests with real PostgreSQL 18.7. | Proves retry success outbox, bounce DEAD_LETTERED+DLQ, duplicate receipt ignored, BOUNCED failed outbox, bad signature 401, unknown 404, no raw email. | Notification tests PASSED (8 total). |
| 3 | Check receipt endpoint uses signature/timestamp verification and no JWT. | Matches provider webhook boundary. | Bad/stale signature 401; valid signed receipt 200. |
| 4 | Run E2E full-stack if available. | Confirms notification SENT ORDER_CONFIRMED event. | E2E notification check PASSED. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/notification-service && ./gradlew --no-daemon --console=plain --write-locks clean build
04_APPLICATION/ecommerce-platform/scripts/verify-e2e.sh
```

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing “Validation commands and actual evidence” section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.
### Mermaid visual map (numbered steps, high-contrast theme, short labels)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. FAILED notice becomes due for retry"]:::step
    S2["2. Worker locks due row SKIP LOCKED, redelivers via sandbox router"]:::data
    S3["3. Success to SENT + outbox sent; failure to next attempt or DEAD_LETTERED + DLQ"]:::warn
    S4["4. Signed receipt verified, deduped, state/outbox reconciled"]:::security
    S5["5. Real PostgreSQL test proves retry/DLQ/receipt paths and no raw email"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** provider mode/router + SandboxEmailDelivery adapter, retry scheduler worker with row lock SKIP LOCKED, attempts/backoff/DLQ table/status DEAD_LETTERED, signed receipt webhook endpoint with HMAC/timestamp/dedup and reconciled sent/failed outbox events, OpenAPI/validator update, real PostgreSQL test.
- **OPTIONAL COMPARISON LAB:** real external email provider (SES/SendGrid/etc.) HTTP/SMTP network adapter and delivery webhook provider signature specifics are not implemented; SandboxEmailDelivery is deterministic local adapter behind same NotificationDelivery port (honest limitation; future provider adapter needed with credentials/approval). No external network claim.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** exposing receipt endpoint without signature/timestamp verification, logging raw email/phone/PII, retrying permanently failing bounce forever (maxAttempts/DLQ handles), sending raw email in events/API, using synthetic receipt secret in production, sending customer raw email to provider logs.
- **Removed files:** None.

## Behavior

- Delivery provider mode ecommerce.notifications.provider.mode: synthetic default preserves existing behavior/tests; sandbox uses deterministic SandboxEmailDelivery: bounce-* email -> PROVIDER_REJECTED, otherwise delivered; stores no raw email in responses/events.
- Retry worker (NotificationRetryWorker): scheduled/manual retryDue() per-row transaction; selects FAILED attempts attempts < maxAttempts and next_attempt_at null or <= now FOR UPDATE SKIP LOCKED ordered oldest first; re-checks contact/disabled or calls NotificationDelivery; success sets SENT attempts+1 sent_at now + outbox sent event + next_attempt_at null; failure below max sets FAILED attempts+1 failure reason + next_attempt_at now+backoffSeconds; failure reaching max sets DEAD_LETTERED attempts+1 + notification_dlq row + next_attempt_at null; result counts; scheduling isolated via ecommerce.notifications.retry.scheduling-enabled.
- Receipt webhook POST /v1/notifications/receipts/{provider}: public signed boundary for provider sandbox; headers X-Provider-Event-Id, X-Notification-Signature t=<ts>,v1=<HMAC-SHA256(secret, ts+"."+payload)>, X-Notification-Timestamp unix seconds; verify constant-time + tolerance (default 300s) -> invalid 401 INVALID_NOTIFICATION_SIGNATURE; parse eventId/notificationId/status DELIVERED|BOUNCED/providerReceiptId; dedup insert notification_receipt_events(provider,event_id) unique; duplicate returns 200 DUPLICATE_IGNORED without new outbox; lock attempt FOR UPDATE; DELIVERED->SENT (sent_at set if absent), BOUNCED->FAILED PROVIDER_BOUNCED; outbox sent/failed event when status changes; response only ids/status no raw email/PII; missing notification 404; invalid provider/payload 400.
- PII safety: no raw email/phone in events/API/logs; test asserts response body has no @example.invalid.

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
├── contracts/
│   ├── openapi/notification-service.openapi.yaml              # UPDATED: receipt webhook
│   └── scripts/validate_contracts.py                         # UPDATED: receipts public route
└── services/notification-service/
    ├── gradle.lockfile                                       # REFERENCE CHECK
    └── src/
        ├── main/resources/application.yml                    # UPDATED: provider/retry config
        ├── main/resources/db/migration/V3__add_retry_and_receipt_tables.sql # NEW
        ├── main/java/com/example/ecommerce/notification/
        │   ├── api/NotificationReceiptController.java        # NEW
        │   ├── api/NotificationReceiptResponse.java          # NEW
        │   ├── api/ProblemDetailsExceptionHandler.java       # UPDATED
        │   ├── config/NotificationProviderProperties.java    # NEW
        │   ├── config/NotificationRetryConfig.java           # NEW
        │   ├── config/NotificationRetryProperties.java       # NEW
        │   ├── config/NotificationRetrySchedulingConfig.java # NEW
        │   ├── config/SecurityConfig.java                    # UPDATED
        │   ├── delivery/SandboxEmailDelivery.java            # NEW
        │   ├── delivery/NotificationDeliveryRouter.java      # NEW
        │   ├── domain/InvalidNotificationSignatureException.java # NEW
        │   ├── domain/NotificationStatus.java                # UPDATED
        │   ├── repository/NotificationRepository.java        # UPDATED
        │   ├── repository/JdbcNotificationRepository.java    # UPDATED
        │   └── service/NotificationRetryWorker.java          # NEW
        │   └── service/NotificationReceiptService.java       # NEW
        └── test/java/com/example/ecommerce/notification/
            ├── NotificationRetryReceiptIntegrationTests.java # NEW
            ├── NotificationServiceIntegrationTests.java      # UPDATED
            ├── NotificationOutboxRelayIntegrationTests.java  # UPDATED
            └── NotificationConsumerIntegrationTests.java     # UPDATED
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/contracts/openapi/notification-service.openapi.yaml` | UPDATED | Adds provider receipt webhook path `/v1/notifications/receipts/{provider}` (security: [] public signed webhook boundary), request/response schemas, signature/timestamp headers. |
| `04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py` | UPDATED | Treats `/receipts/` as public webhook route in contract validator security check. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/db/migration/V3__add_retry_and_receipt_tables.sql` | NEW | Adds notification_attempts.next_attempt_at, status DEAD_LETTERED constraint, retry index, notification_dlq table and notification_receipt_events dedup table. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationStatus.java` | UPDATED | Adds DEAD_LETTERED status (isSuccessful false). |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/InvalidNotificationSignatureException.java` | NEW | Invalid/expired receipt signature exception mapped to 401 INVALID_NOTIFICATION_SIGNATURE. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationProviderProperties.java` | NEW | Typed provider config: mode synthetic|sandbox, receipt secret, timestamp tolerance. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetryProperties.java` | NEW | Typed retry config: enabled, scheduling, poll/initial delay, batch size, max attempts, backoff seconds. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetryConfig.java` | NEW | Enables provider/retry properties binding. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetrySchedulingConfig.java` | NEW | Conditionally enables retry scheduling. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/SandboxEmailDelivery.java` | NEW | Deterministic local provider adapter behind NotificationDelivery port (bounce- -> PROVIDER_REJECTED; otherwise delivered). |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/NotificationDeliveryRouter.java` | NEW | @Primary router selecting synthetic vs sandbox provider mode. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/NotificationRepository.java` | UPDATED | Adds locked findByIdForUpdate/findNextRetryDueForUpdate, retry success/failed/dead-lettered updates, receipt update and receipt dedup insert contract. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/JdbcNotificationRepository.java` | UPDATED | Implements retry SKIP LOCKED query/next_attempt_at/backoff/DLQ insert, receipt dedup and receipt status update with optional outbox event. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationRetryWorker.java` | NEW | Per-row TransactionTemplate retry worker: due FAILED attempts, deliver via port, success outbox sent, failure updates next_attempt_at, maxAttempts -> DEAD_LETTERED + notification_dlq; scheduled/manual result counts. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationReceiptService.java` | NEW | Signed receipt webhook handler: HMAC-SHA256 timestamp tolerance, event dedup, notification lock, DELIVERED->SENT / BOUNCED->FAILED(PROVIDER_BOUNCED) transitions with outbox event when state changes, PII-safe response. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationReceiptResponse.java` | NEW | Receipt webhook response record. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationReceiptController.java` | NEW | POST `/v1/notifications/receipts/{provider}` headers event id/signature/timestamp/body. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/ProblemDetailsExceptionHandler.java` | UPDATED | Maps InvalidNotificationSignatureException to 401 INVALID_NOTIFICATION_SIGNATURE. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/SecurityConfig.java` | UPDATED | Permits public signed receipt webhook route POST /v1/notifications/receipts/*; read API scopes unchanged. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application.yml` | UPDATED | Adds ecommerce.notifications.provider/retry env settings. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationRetryReceiptIntegrationTests.java` | NEW | Real PostgreSQL 18.7 test: retry success outbox sent, bounce retry reaches DEAD_LETTERED + notification_dlq, duplicate ignored, signed receipt BOUNCED updates failed outbox, stale/bad signature 401, unknown notification 404, no raw email response. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java` | UPDATED | Disables retry scheduling property in test context only; existing tests unchanged. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationOutboxRelayIntegrationTests.java` | UPDATED | Disables retry scheduling property in test context only; existing relay test unchanged. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationConsumerIntegrationTests.java` | UPDATED | Disables retry scheduling property with other scheduling flags to prevent shared scheduler/consumer conflict; existing consumer test unchanged. |
| `04_APPLICATION/ecommerce-platform/services/notification-service/gradle.lockfile` | REFERENCE CHECK | No new dependency; validated by --write-locks clean build. |

## Complete file contents (copy-paste full files)

### File 36.1: `04_APPLICATION/ecommerce-platform/contracts/openapi/notification-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/notification-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/notification-service.openapi.yaml`

Status: `UPDATED` — Adds provider receipt webhook path `/v1/notifications/receipts/{provider}` (security: [] public signed webhook boundary), request/response schemas, signature/timestamp headers.

```yaml
openapi: 3.1.0
info:
  title: Notification Service API
  version: 1.0.0
  description: API contract for Notification Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
servers:
- url: http://localhost:8080
  description: Local service URL
security:
- oauth2: []
paths:
  /health/live:
    get:
      operationId: healthLive
      security: []
      responses:
        '200':
          description: Liveness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /health/ready:
    get:
      operationId: healthReady
      security: []
      responses:
        '200':
          description: Readiness UP
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
        '503':
          description: DOWN
  /actuator/info:
    get:
      operationId: actuatorInfo
      security: []
      responses:
        '200':
          description: Info
          content:
            application/json:
              schema:
                type: object
                additionalProperties: true
  /v1/notifications:
    get:
      operationId: listNotifications
      summary: listNotifications
      responses:
        '200':
          description: Notification page
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/NotificationPageResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - notifications.read
      parameters:
      - name: status
        in: query
        schema:
          type: string
          enum:
          - SENT
          - FAILED
      - name: from
        in: query
        schema:
          type: string
          format: date-time
      - name: to
        in: query
        schema:
          type: string
          format: date-time
      - name: limit
        in: query
        schema:
          type: integer
          minimum: 1
          maximum: 200
      - name: cursor
        in: query
        schema:
          type: string
  /v1/notifications/{notificationId}:
    get:
      operationId: getNotification
      summary: getNotification
      responses:
        '200':
          description: Notification
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/NotificationResponse'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '403':
          description: RFC 9457 error 403
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - notifications.read
      parameters:
      - name: notificationId
        in: path
        required: true
        schema:
          type: string
  /v1/notifications/receipts/{provider}:
    post:
      operationId: notificationReceipt
      summary: Provider delivery receipt webhook (sandbox provider)
      security: []
      parameters:
      - name: provider
        in: path
        required: true
        schema:
          type: string
      - name: X-Provider-Event-Id
        in: header
        required: true
        schema:
          type: string
      - name: X-Notification-Signature
        in: header
        required: true
        description: t=<unix-seconds>,v1=<HMAC-SHA256(secret, ts+"."+rawPayload)>
        schema:
          type: string
      - name: X-Notification-Timestamp
        in: header
        required: true
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/NotificationReceiptRequest'
      responses:
        '200':
          description: Receipt accepted or duplicate ignored
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/NotificationReceiptResponse'
        '400':
          description: RFC 9457 error 400
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '401':
          description: RFC 9457 error 401
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            notifications.read: notifications.read
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            notifications.read: notifications.read
  schemas:
    ProblemDetail:
      type: object
      required:
      - type
      - title
      - status
      - detail
      - instance
      - code
      - correlationId
      properties:
        type:
          type: string
        title:
          type: string
        status:
          type: integer
        detail:
          type: string
        instance:
          type: string
        code:
          type: string
        correlationId:
          type: string
        errors:
          type: array
          items:
            type: object
            additionalProperties:
              type: string
      additionalProperties: true
    NotificationResponse:
      type: object
      required:
      - notificationId
      - eventId
      - eventType
      - aggregateType
      - aggregateId
      - customerRef
      - channel
      - templateRef
      - targetRef
      - status
      - attempts
      - occurredAt
      - createdAt
      - updatedAt
      - version
      properties:
        notificationId:
          type: string
        eventId:
          type: string
        eventType:
          type: string
        aggregateType:
          type: string
        aggregateId:
          type: string
        customerRef:
          type: string
        channel:
          type: string
        templateRef:
          type: string
        targetRef:
          type: string
        status:
          type: string
        failureReason:
          type: string
        attempts:
          type: integer
        occurredAt:
          type: string
          format: date-time
        sentAt:
          type:
          - string
          - 'null'
          format: date-time
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
        version:
          type: integer
      additionalProperties: true
    NotificationPageResponse:
      type: object
      required:
      - notifications
      - nextCursor
      properties:
        notifications:
          type: array
          items:
            $ref: '#/components/schemas/NotificationResponse'
        nextCursor:
          type:
          - string
          - 'null'
    NotificationReceiptResponse:
      type: object
      required:
      - status
      - provider
      - eventId
      - notificationId
      properties:
        status:
          type: string
        provider:
          type: string
        eventId:
          type: string
        notificationId:
          type: string
      additionalProperties: false
    NotificationReceiptRequest:
      type: object
      required:
      - eventId
      - notificationId
      - status
      - providerReceiptId
      properties:
        eventId:
          type: string
        notificationId:
          type: string
        status:
          type: string
          enum:
          - DELIVERED
          - BOUNCED
        providerReceiptId:
          type: string
      additionalProperties: true
```

### File 36.2: `04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py`

Full application-repository-relative path: `contracts/scripts/validate_contracts.py`

Status: `UPDATED` — Treats `/receipts/` as public webhook route in contract validator security check.

```python
#!/usr/bin/env python3
"""Offline structural validation of OpenAPI, AsyncAPI and JSON Schema contracts."""
from pathlib import Path
import json
import re
import sys
import yaml

ROOT = Path(__file__).resolve().parents[1]
SERVICES = {
    "catalog-service": {"catalog.read", "catalog.write"},
    "order-service": {"orders.write", "orders.read.own", "orders.read.all",
                      "orders.internal.reference", "orders.internal.compensate"},
    "inventory-service": {"inventory.read", "inventory.write"},
    "payment-service": {"payments.write", "payments.read"},
    "invoice-service": {"invoices.write", "invoices.read.own", "invoices.read.all"},
    "audit-service": {"audit.read"},
    "notification-service": {"notifications.read"},
    "analytics-service": {"analytics.read"},
}
TOPICS = {
    "ecom.catalog.v1", "ecom.inventory.v1", "ecom.orders.v1", "ecom.payments.v1",
    "ecom.invoices.v1", "ecom.invoices.storage.v1", "ecom.notifications.v1", "ecom.analytics.v1",
}
PROBLEM_FIELDS = {"type", "title", "status", "detail", "instance", "code", "correlationId"}
FORBIDDEN_REQUIRED_PAYLOAD = {"email", "phone", "cardNumber", "pan", "cvv", "trackData"}

errors = []


def fail(msg):
    errors.append(msg)


def resolve_local_ref(doc, ref, source):
    if not ref.startswith("#/"):
        fail(f"{source}: non-local ref not expected here: {ref}")
        return False
    node = doc
    for part in ref[2:].split("/"):
        part = part.replace("~1", "/").replace("~0", "~")
        if not isinstance(node, dict) or part not in node:
            fail(f"{source}: unresolved ref {ref}")
            return False
        node = node[part]
    return True


def validate_openapi(path, expected_scopes):
    doc = yaml.safe_load(path.read_text())
    if not isinstance(doc, dict) or not str(doc.get("openapi", "")).startswith("3.1"):
        fail(f"{path.name}: openapi must be 3.1.x")
        return
    if not doc.get("info", {}).get("title") or not doc.get("info", {}).get("version"):
        fail(f"{path.name}: info.title/version required")
    scheme = doc.get("components", {}).get("securitySchemes", {}).get("oauth2", {})
    if scheme.get("type") != "oauth2":
        fail(f"{path.name}: oauth2 security scheme required")
    scheme_scopes = set()
    for flow in scheme.get("flows", {}).values():
        if not flow.get("tokenUrl"):
            fail(f"{path.name}: oauth2 flow missing tokenUrl")
        scheme_scopes.update(flow.get("scopes", {}).keys())
    if not expected_scopes.issubset(scheme_scopes):
        fail(f"{path.name}: missing oauth2 scopes {expected_scopes - scheme_scopes}")
    schemas = doc.get("components", {}).get("schemas", {})
    pd = schemas.get("ProblemDetail", {})
    if not PROBLEM_FIELDS.issubset(set(pd.get("properties", {}).keys())):
        fail(f"{path.name}: ProblemDetail missing required RFC9457 fields")
    paths = doc.get("paths", {})
    if not paths:
        fail(f"{path.name}: no paths")
    for p, methods in paths.items():
        for method, operation in methods.items():
            if method not in {"get", "post", "put", "patch", "delete"}:
                fail(f"{path.name}: invalid method {method} on {p}")
                continue
            if not operation.get("operationId"):
                fail(f"{path.name}: missing operationId {method} {p}")
            if not operation.get("responses"):
                fail(f"{path.name}: missing responses {method} {p}")
            sec = operation.get("security")
            if sec is None:
                sec = doc.get("security", [])
            scopes_used = set()
            for req in sec:
                for _, scopes in req.items():
                    scopes_used.update(scopes)
            if p.startswith("/health") or p == "/actuator/info" or "/webhooks/" in p or "/receipts/" in p:
                if sec != []:
                    fail(f"{path.name}: public route must set security: [] for {method} {p}")
            else:
                if not scopes_used or not scopes_used.issubset(expected_scopes):
                    fail(f"{path.name}: invalid/empty scopes {scopes_used} for {method} {p}")
            for code, response in operation.get("responses", {}).items():
                if not str(code).isdigit() and not re.match(r"^[1-5]XX$", str(code)):
                    fail(f"{path.name}: invalid response code {code} {method} {p}")
                if "content" in response:
                    content = response["content"]
                    for media in content.values():
                        sch = media.get("schema", {})
                        if "$ref" in sch:
                            resolve_local_ref(doc, sch["$ref"], path.name)
            rb = operation.get("requestBody", {})
            for media in rb.get("content", {}).values():
                sch = media.get("schema", {})
                if "$ref" in sch:
                    resolve_local_ref(doc, sch["$ref"], path.name)
    # resolve all schema refs recursively
    for name, schema in schemas.items():
        def walk(node):
            if isinstance(node, dict):
                if "$ref" in node:
                    resolve_local_ref(doc, node["$ref"], f"{path.name}#{name}")
                for v in node.values():
                    walk(v)
            elif isinstance(node, list):
                for v in node:
                    walk(v)
        walk(schema)


subjects = json.loads((ROOT / "subjects.json").read_text())
entries = subjects.get("subjects", [])
if subjects.get("compatibility") != "BACKWARD_TRANSITIVE":
    fail("subjects.json compatibility must be BACKWARD_TRANSITIVE")
if not entries:
    fail("subjects.json has no subjects")
subjects_by_event = {}
topics_seen = set()
for entry in entries:
    et = entry["eventType"]
    topic = entry["topic"]
    subject = entry["subject"]
    sf = ROOT / entry["schemaFile"]
    if subject != f"{topic}-{et}-value":
        fail(f"subject naming mismatch {subject} for {et}")
    if not sf.is_file():
        fail(f"missing schema file {entry['schemaFile']}")
        continue
    try:
        schema = json.loads(sf.read_text())
    except Exception as exc:
        fail(f"invalid JSON {sf.name}: {exc}")
        continue
    if schema.get("type") != "object":
        fail(f"{sf.name}: root type must be object")
    required = set(schema.get("required", []))
    want_req = {"eventId", "eventType", "eventVersion", "occurredAt", "producer",
                "aggregateType", "aggregateId", "correlationId", "schemaSubject", "payload"}
    if not want_req.issubset(required):
        fail(f"{sf.name}: envelope required fields missing {want_req - required}")
    props = schema.get("properties", {})
    if props.get("eventType", {}).get("const") != et:
        fail(f"{sf.name}: eventType const mismatch")
    if props.get("schemaSubject", {}).get("const") != subject:
        fail(f"{sf.name}: schemaSubject const mismatch")
    payload = props.get("payload", {})
    payload_props = set(payload.get("properties", {}).keys())
    payload_req = set(payload.get("required", []))
    if not payload_req.issubset(payload_props):
        fail(f"{sf.name}: payload required field not declared")
    if payload_req & FORBIDDEN_REQUIRED_PAYLOAD:
        fail(f"{sf.name}: forbidden PII/PCI required payload fields {payload_req & FORBIDDEN_REQUIRED_PAYLOAD}")
    subjects_by_event[et] = entry
    topics_seen.add(topic)
if topics_seen != TOPICS:
    fail(f"topic set mismatch: {topics_seen ^ TOPICS}")

asyncapi = yaml.safe_load((ROOT / "asyncapi/ecom-events.asyncapi.yaml").read_text())
if not str(asyncapi.get("asyncapi", "")).startswith("2."):
    fail("asyncapi must be 2.x")
channels = asyncapi.get("channels", {})
if set(channels.keys()) != TOPICS:
    fail(f"asyncapi channels mismatch: {set(channels.keys()) ^ TOPICS}")
messages = asyncapi.get("components", {}).get("messages", {})
for et, entry in subjects_by_event.items():
    if et not in messages:
        fail(f"asyncapi missing message {et}")
        continue
    payload_ref = messages[et].get("payload", {}).get("$ref")
    if not payload_ref:
        fail(f"asyncapi message {et} missing payload ref")
        continue
    target = (ROOT / "asyncapi" / payload_ref).resolve()
    if target != (ROOT / entry["schemaFile"]).resolve():
        fail(f"asyncapi message {et} payload ref mismatch {payload_ref}")
    if not target.is_file():
        fail(f"asyncapi message {et} target missing {payload_ref}")
for channel in channels.values():
    for msg_ref in channel.get("subscribe", {}).get("message", {}).get("oneOf", []):
        ref = msg_ref.get("$ref", "")
        name = ref.split("/")[-1]
        if name not in messages:
            fail(f"asyncapi unresolved message ref {ref}")

for service, scopes in SERVICES.items():
    validate_openapi(ROOT / "openapi" / f"{service}.openapi.yaml", scopes)

if errors:
    for e in errors:
        print("FAIL:", e, file=sys.stderr)
    sys.exit(1)
print(f"OK: {len(SERVICES)} OpenAPI 3.1 contracts, {len(entries)} JSON schemas, {len(TOPICS)} AsyncAPI channels/subjects validated")
```

### File 36.3: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/db/migration/V3__add_retry_and_receipt_tables.sql`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/db/migration/V3__add_retry_and_receipt_tables.sql`

Full application-repository-relative path: `services/notification-service/src/main/resources/db/migration/V3__add_retry_and_receipt_tables.sql`

Status: `NEW` — Adds notification_attempts.next_attempt_at, status DEAD_LETTERED constraint, retry index, notification_dlq table and notification_receipt_events dedup table.

```sql
-- Retry scheduling/DLQ and provider delivery-receipt reconciliation support.
ALTER TABLE notification_attempts ADD COLUMN next_attempt_at TIMESTAMPTZ NULL;
ALTER TABLE notification_attempts DROP CONSTRAINT ck_notification_status;
ALTER TABLE notification_attempts ADD CONSTRAINT ck_notification_status CHECK (status IN ('SENT', 'FAILED', 'DEAD_LETTERED'));
CREATE INDEX idx_notification_attempts_retry ON notification_attempts (next_attempt_at, created_at)
    WHERE status = 'FAILED';

CREATE TABLE notification_dlq (
    notification_id VARCHAR(64) PRIMARY KEY REFERENCES notification_attempts (id) ON DELETE CASCADE,
    event_id VARCHAR(128) NOT NULL,
    reason VARCHAR(64) NOT NULL,
    attempts INTEGER NOT NULL,
    last_error VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL
);

CREATE TABLE notification_receipt_events (
    provider VARCHAR(64) NOT NULL,
    event_id VARCHAR(128) NOT NULL,
    notification_id VARCHAR(64) NOT NULL,
    outcome VARCHAR(64) NOT NULL,
    received_at TIMESTAMPTZ NOT NULL,
    PRIMARY KEY (provider, event_id)
);
```

### File 36.4: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationStatus.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationStatus.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/domain/NotificationStatus.java`

Status: `UPDATED` — Adds DEAD_LETTERED status (isSuccessful false).

```java
package com.example.ecommerce.notification.domain;

public enum NotificationStatus {
    SENT,
    FAILED,
    DEAD_LETTERED;

    public boolean isSuccessful() {
        return this == SENT;
    }
}
```

### File 36.5: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/InvalidNotificationSignatureException.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/domain/InvalidNotificationSignatureException.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/domain/InvalidNotificationSignatureException.java`

Status: `NEW` — Invalid/expired receipt signature exception mapped to 401 INVALID_NOTIFICATION_SIGNATURE.

```java
package com.example.ecommerce.notification.domain;

public class InvalidNotificationSignatureException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvalidNotificationSignatureException() {
        super("Notification receipt signature is invalid or expired");
    }
}
```

### File 36.6: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationProviderProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationProviderProperties.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationProviderProperties.java`

Status: `NEW` — Typed provider config: mode synthetic|sandbox, receipt secret, timestamp tolerance.

```java
package com.example.ecommerce.notification.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.notifications.provider")
public class NotificationProviderProperties {
    // synthetic preserves existing local behavior; sandbox is the deterministic provider receipt adapter.
    private String mode = "synthetic";
    private String receiptSecret = "local-notification-receipt-secret";
    private long receiptToleranceSeconds = 300L;

    public String getMode() { return mode; }
    public void setMode(String mode) { this.mode = mode; }
    public String getReceiptSecret() { return receiptSecret; }
    public void setReceiptSecret(String receiptSecret) { this.receiptSecret = receiptSecret; }
    public long getReceiptToleranceSeconds() { return receiptToleranceSeconds; }
    public void setReceiptToleranceSeconds(long receiptToleranceSeconds) { this.receiptToleranceSeconds = receiptToleranceSeconds; }
}
```

### File 36.7: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetryProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetryProperties.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetryProperties.java`

Status: `NEW` — Typed retry config: enabled, scheduling, poll/initial delay, batch size, max attempts, backoff seconds.

```java
package com.example.ecommerce.notification.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.notifications.retry")
public class NotificationRetryProperties {
    private boolean enabled = true;
    private boolean schedulingEnabled = true;
    private long pollIntervalMs = 5000L;
    private long initialDelayMs = 5000L;
    private int batchSize = 20;
    private int maxAttempts = 3;
    private long backoffSeconds = 60L;

    public boolean isEnabled() { return enabled; }
    public void setEnabled(boolean enabled) { this.enabled = enabled; }
    public boolean isSchedulingEnabled() { return schedulingEnabled; }
    public void setSchedulingEnabled(boolean schedulingEnabled) { this.schedulingEnabled = schedulingEnabled; }
    public long getPollIntervalMs() { return pollIntervalMs; }
    public void setPollIntervalMs(long pollIntervalMs) { this.pollIntervalMs = pollIntervalMs; }
    public long getInitialDelayMs() { return initialDelayMs; }
    public void setInitialDelayMs(long initialDelayMs) { this.initialDelayMs = initialDelayMs; }
    public int getBatchSize() { return batchSize; }
    public void setBatchSize(int batchSize) { this.batchSize = batchSize; }
    public int getMaxAttempts() { return maxAttempts; }
    public void setMaxAttempts(int maxAttempts) { this.maxAttempts = maxAttempts; }
    public long getBackoffSeconds() { return backoffSeconds; }
    public void setBackoffSeconds(long backoffSeconds) { this.backoffSeconds = backoffSeconds; }
}
```

### File 36.8: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetryConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetryConfig.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetryConfig.java`

Status: `NEW` — Enables provider/retry properties binding.

```java
package com.example.ecommerce.notification.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties({NotificationRetryProperties.class, NotificationProviderProperties.class})
public class NotificationRetryConfig {
}
```

### File 36.9: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetrySchedulingConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetrySchedulingConfig.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/config/NotificationRetrySchedulingConfig.java`

Status: `NEW` — Conditionally enables retry scheduling.

```java
package com.example.ecommerce.notification.config;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.notifications.retry.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class NotificationRetrySchedulingConfig {
}
```

### File 36.10: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/SandboxEmailDelivery.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/SandboxEmailDelivery.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/SandboxEmailDelivery.java`

Status: `NEW` — Deterministic local provider adapter behind NotificationDelivery port (bounce- -> PROVIDER_REJECTED; otherwise delivered).

```java
package com.example.ecommerce.notification.delivery;

import com.example.ecommerce.notification.domain.NotificationContact;
import org.springframework.stereotype.Component;

/**
 * Deterministic local provider adapter behind NotificationDelivery port. It returns a provider
 * receipt reference (notification id) without exposing raw email; receipt webhook confirms or
 * bounces delivery. Real provider HTTP/SMTP adapter remains future replacement behind same port.
 */
@Component
public class SandboxEmailDelivery implements NotificationDelivery {
    @Override
    public DeliveryResult deliver(NotificationContact contact, String templateRef, String notificationId) {
        if (contact.email().startsWith("bounce-")) {
            return new DeliveryResult(false, "PROVIDER_REJECTED");
        }
        return new DeliveryResult(true, null);
    }
}
```

### File 36.11: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/NotificationDeliveryRouter.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/NotificationDeliveryRouter.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/delivery/NotificationDeliveryRouter.java`

Status: `NEW` — @Primary router selecting synthetic vs sandbox provider mode.

```java
package com.example.ecommerce.notification.delivery;

import com.example.ecommerce.notification.config.NotificationProviderProperties;
import com.example.ecommerce.notification.domain.NotificationContact;
import org.springframework.context.annotation.Primary;
import org.springframework.stereotype.Component;

@Primary
@Component
public class NotificationDeliveryRouter implements NotificationDelivery {
    private final SyntheticEmailDelivery synthetic;
    private final SandboxEmailDelivery sandbox;
    private final NotificationProviderProperties properties;

    public NotificationDeliveryRouter(
            SyntheticEmailDelivery synthetic,
            SandboxEmailDelivery sandbox,
            NotificationProviderProperties properties) {
        this.synthetic = synthetic;
        this.sandbox = sandbox;
        this.properties = properties;
    }

    @Override
    public DeliveryResult deliver(NotificationContact contact, String templateRef, String notificationId) {
        if ("sandbox".equals(properties.getMode())) {
            return sandbox.deliver(contact, templateRef, notificationId);
        }
        return synthetic.deliver(contact, templateRef, notificationId);
    }
}
```

### File 36.12: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/NotificationRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/NotificationRepository.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/repository/NotificationRepository.java`

Status: `UPDATED` — Adds locked findByIdForUpdate/findNextRetryDueForUpdate, retry success/failed/dead-lettered updates, receipt update and receipt dedup insert contract.

```java
package com.example.ecommerce.notification.repository;

import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.outbox.OutboxEvent;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface NotificationRepository {
    Optional<NotificationAttempt> findById(String notificationId);

    Optional<NotificationAttempt> findByIdForUpdate(String notificationId);

    Optional<NotificationAttempt> findNextRetryDueForUpdate(Instant now, int maxAttempts);

    Optional<NotificationAttempt> findByEventId(String eventId);

    Optional<NotificationContact> findContact(String customerRef);

    void insert(NotificationAttempt attempt, OutboxEvent event);

    void markRetrySuccess(NotificationAttempt attempt, OutboxEvent event);

    void markRetryFailed(NotificationAttempt attempt, Instant nextAttemptAt);

    void markDeadLettered(NotificationAttempt attempt, String reason, String lastError, Instant now);

    void updateReceipt(NotificationAttempt attempt, OutboxEvent event);

    boolean insertReceiptEvent(
            String provider, String eventId, String notificationId, String outcome, Instant receivedAt);

    List<NotificationAttempt> search(
            String status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorId,
            int limit);
}
```

### File 36.13: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/JdbcNotificationRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/repository/JdbcNotificationRepository.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/repository/JdbcNotificationRepository.java`

Status: `UPDATED` — Implements retry SKIP LOCKED query/next_attempt_at/backoff/DLQ insert, receipt dedup and receipt status update with optional outbox event.

```java
package com.example.ecommerce.notification.repository;

import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.domain.NotificationStatus;
import com.example.ecommerce.notification.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.ArrayList;
import java.util.List;
import java.util.Optional;

@Repository
public class JdbcNotificationRepository implements NotificationRepository {
    private static final String ATTEMPT_COLUMNS = """
            id, event_id, event_type, aggregate_type, aggregate_id, customer_ref, channel,
            template_ref, target_ref, status, failure_reason, attempts, correlation_id,
            occurred_at, sent_at, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcNotificationRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<NotificationAttempt> findById(String notificationId) {
        List<NotificationAttempt> rows = jdbcTemplate.query(
                "SELECT " + ATTEMPT_COLUMNS + " FROM notification_attempts WHERE id = ?",
                (rs, rowNum) -> mapAttempt(rs), notificationId);
        return rows.stream().findFirst();
    }

    @Override
    public Optional<NotificationAttempt> findByIdForUpdate(String notificationId) {
        List<NotificationAttempt> rows = jdbcTemplate.query(
                "SELECT " + ATTEMPT_COLUMNS + " FROM notification_attempts WHERE id = ? FOR UPDATE",
                (rs, rowNum) -> mapAttempt(rs), notificationId);
        return rows.stream().findFirst();
    }

    @Override
    public Optional<NotificationAttempt> findNextRetryDueForUpdate(Instant now, int maxAttempts) {
        List<NotificationAttempt> rows = jdbcTemplate.query("SELECT " + ATTEMPT_COLUMNS
                        + " FROM notification_attempts WHERE status = 'FAILED' AND attempts < ?"
                        + " AND (next_attempt_at IS NULL OR next_attempt_at <= ?)"
                        + " ORDER BY created_at ASC LIMIT 1 FOR UPDATE SKIP LOCKED",
                (rs, rowNum) -> mapAttempt(rs), maxAttempts, toOffsetDateTime(now));
        return rows.stream().findFirst();
    }

    @Override
    public Optional<NotificationAttempt> findByEventId(String eventId) {
        List<NotificationAttempt> rows = jdbcTemplate.query(
                "SELECT " + ATTEMPT_COLUMNS + " FROM notification_attempts WHERE event_id = ?",
                (rs, rowNum) -> mapAttempt(rs), eventId);
        return rows.stream().findFirst();
    }

    @Override
    public Optional<NotificationContact> findContact(String customerRef) {
        List<NotificationContact> rows = jdbcTemplate.query("""
                        SELECT customer_ref, email, display_name, enabled, updated_at
                        FROM notification_contacts WHERE customer_ref = ?
                        """,
                (rs, rowNum) -> new NotificationContact(
                        rs.getString("customer_ref"),
                        rs.getString("email"),
                        rs.getString("display_name"),
                        rs.getBoolean("enabled"),
                        toInstant(rs.getObject("updated_at", OffsetDateTime.class))),
                customerRef);
        return rows.stream().findFirst();
    }

    @Override
    public void insert(NotificationAttempt attempt, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO notification_attempts (
                            id, event_id, event_type, aggregate_type, aggregate_id, customer_ref,
                            channel, template_ref, target_ref, status, failure_reason, attempts,
                            correlation_id, occurred_at, sent_at, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                attempt.id(), attempt.eventId(), attempt.eventType(), attempt.aggregateType(),
                attempt.aggregateId(), attempt.customerRef(), attempt.channel(), attempt.templateRef(),
                attempt.targetRef(), attempt.status().name(), attempt.failureReason(), attempt.attempts(),
                attempt.correlationId(), toOffsetDateTime(attempt.occurredAt()),
                toOffsetDateTime(attempt.sentAt()), toOffsetDateTime(attempt.createdAt()),
                toOffsetDateTime(attempt.updatedAt()), attempt.version());
        jdbcTemplate.update("""
                        INSERT INTO outbox (
                            id, event_id, event_type, aggregate_id, payload, headers, created_at
                        ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
    }

    @Override
    public void markRetrySuccess(NotificationAttempt attempt, OutboxEvent event) {
        jdbcTemplate.update("""
                        UPDATE notification_attempts
                        SET status = ?, failure_reason = NULL, attempts = ?, sent_at = ?,
                            updated_at = ?, version = ?, next_attempt_at = NULL
                        WHERE id = ? AND version = ?
                        """,
                attempt.status().name(), attempt.attempts(), toOffsetDateTime(attempt.sentAt()),
                toOffsetDateTime(attempt.updatedAt()), attempt.version(),
                attempt.id(), attempt.version() - 1);
        insertOutbox(event);
    }

    @Override
    public void markRetryFailed(NotificationAttempt attempt, Instant nextAttemptAt) {
        jdbcTemplate.update("""
                        UPDATE notification_attempts
                        SET status = ?, failure_reason = ?, attempts = ?, updated_at = ?,
                            version = ?, next_attempt_at = ?
                        WHERE id = ? AND version = ?
                        """,
                attempt.status().name(), attempt.failureReason(), attempt.attempts(),
                toOffsetDateTime(attempt.updatedAt()), attempt.version(),
                toOffsetDateTime(nextAttemptAt), attempt.id(), attempt.version() - 1);
    }

    @Override
    public void markDeadLettered(
            NotificationAttempt attempt, String reason, String lastError, Instant now) {
        jdbcTemplate.update("""
                        UPDATE notification_attempts
                        SET status = ?, failure_reason = ?, attempts = ?, updated_at = ?,
                            version = ?, next_attempt_at = NULL
                        WHERE id = ? AND version = ?
                        """,
                attempt.status().name(), attempt.failureReason(), attempt.attempts(),
                toOffsetDateTime(attempt.updatedAt()), attempt.version(),
                attempt.id(), attempt.version() - 1);
        jdbcTemplate.update("""
                        INSERT INTO notification_dlq (
                            notification_id, event_id, reason, attempts, last_error, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?)
                        ON CONFLICT (notification_id) DO NOTHING
                        """,
                attempt.id(), attempt.eventId(), reason, attempt.attempts(),
                truncate(lastError), toOffsetDateTime(now));
    }

    @Override
    public void updateReceipt(NotificationAttempt attempt, OutboxEvent event) {
        jdbcTemplate.update("""
                        UPDATE notification_attempts
                        SET status = ?, failure_reason = ?, sent_at = ?, updated_at = ?,
                            version = ?, next_attempt_at = NULL
                        WHERE id = ? AND version = ?
                        """,
                attempt.status().name(), attempt.failureReason(), toOffsetDateTime(attempt.sentAt()),
                toOffsetDateTime(attempt.updatedAt()), attempt.version(),
                attempt.id(), attempt.version() - 1);
        if (event != null) {
            insertOutbox(event);
        }
    }

    @Override
    public boolean insertReceiptEvent(
            String provider, String eventId, String notificationId, String outcome, Instant receivedAt) {
        int rows = jdbcTemplate.update("""
                        INSERT INTO notification_receipt_events (
                            provider, event_id, notification_id, outcome, received_at
                        ) VALUES (?, ?, ?, ?, ?)
                        ON CONFLICT (provider, event_id) DO NOTHING
                        """,
                provider, eventId, notificationId, outcome, toOffsetDateTime(receivedAt));
        return rows == 1;
    }

    private void insertOutbox(OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO outbox (
                            id, event_id, event_type, aggregate_id, payload, headers, created_at
                        ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
    }

    private static String truncate(String value) {
        if (value == null) {
            return null;
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }

    @Override
    public List<NotificationAttempt> search(
            String status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorId,
            int limit) {
        StringBuilder sql = new StringBuilder("SELECT ").append(ATTEMPT_COLUMNS)
                .append(" FROM notification_attempts WHERE 1 = 1");
        List<Object> args = new ArrayList<>();
        if (status != null) {
            sql.append(" AND status = ?");
            args.add(status);
        }
        if (from != null) {
            sql.append(" AND created_at >= ?");
            args.add(toOffsetDateTime(from));
        }
        if (to != null) {
            sql.append(" AND created_at <= ?");
            args.add(toOffsetDateTime(to));
        }
        if (cursorCreatedAt != null && cursorId != null) {
            sql.append(" AND (created_at, id) < (?, ?)");
            args.add(toOffsetDateTime(cursorCreatedAt));
            args.add(cursorId);
        }
        sql.append(" ORDER BY created_at DESC, id DESC LIMIT ?");
        args.add(limit);
        return jdbcTemplate.query(sql.toString(), (rs, rowNum) -> mapAttempt(rs), args.toArray());
    }

    private static NotificationAttempt mapAttempt(ResultSet rs) throws SQLException {
        return new NotificationAttempt(
                rs.getString("id"),
                rs.getString("event_id"),
                rs.getString("event_type"),
                rs.getString("aggregate_type"),
                rs.getString("aggregate_id"),
                rs.getString("customer_ref"),
                rs.getString("channel"),
                rs.getString("template_ref"),
                rs.getString("target_ref"),
                NotificationStatus.valueOf(rs.getString("status")),
                rs.getString("failure_reason"),
                rs.getInt("attempts"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("occurred_at", OffsetDateTime.class)),
                toInstant(rs.getObject("sent_at", OffsetDateTime.class)),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return instant == null ? null : OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

### File 36.14: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationRetryWorker.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationRetryWorker.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationRetryWorker.java`

Status: `NEW` — Per-row TransactionTemplate retry worker: due FAILED attempts, deliver via port, success outbox sent, failure updates next_attempt_at, maxAttempts -> DEAD_LETTERED + notification_dlq; scheduled/manual result counts.

```java
package com.example.ecommerce.notification.service;

import com.example.ecommerce.notification.config.NotificationRetryProperties;
import com.example.ecommerce.notification.delivery.DeliveryResult;
import com.example.ecommerce.notification.delivery.NotificationDelivery;
import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationContact;
import com.example.ecommerce.notification.domain.NotificationStatus;
import com.example.ecommerce.notification.outbox.NotificationEventFactory;
import com.example.ecommerce.notification.repository.NotificationRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;
import org.springframework.transaction.PlatformTransactionManager;
import org.springframework.transaction.support.TransactionTemplate;

import java.time.Clock;
import java.time.Instant;
import java.util.Optional;

@Component
public class NotificationRetryWorker {
    private static final Logger log = LoggerFactory.getLogger(NotificationRetryWorker.class);

    private final NotificationRepository repository;
    private final NotificationDelivery delivery;
    private final NotificationEventFactory eventFactory;
    private final NotificationRetryProperties properties;
    private final TransactionTemplate transactionTemplate;
    private final Clock clock;

    public NotificationRetryWorker(
            NotificationRepository repository,
            NotificationDelivery delivery,
            NotificationEventFactory eventFactory,
            NotificationRetryProperties properties,
            PlatformTransactionManager transactionManager,
            Clock clock) {
        this.repository = repository;
        this.delivery = delivery;
        this.eventFactory = eventFactory;
        this.properties = properties;
        this.transactionTemplate = new TransactionTemplate(transactionManager);
        this.clock = clock;
    }

    @Scheduled(
            fixedDelayString = "${ecommerce.notifications.retry.poll-interval-ms:5000}",
            initialDelayString = "${ecommerce.notifications.retry.initial-delay-ms:5000}")
    public void scheduledRetry() {
        try {
            RetryResult result = retryDue();
            if (result.processed() > 0) {
                log.info("Notification retry cycle processed={} sent={} failed={} deadLettered={}",
                        result.processed(), result.sent(), result.failed(), result.deadLettered());
            }
        } catch (RuntimeException ex) {
            log.error("Notification retry cycle failed", ex);
        }
    }

    public RetryResult retryDue() {
        if (!properties.isEnabled()) {
            return new RetryResult(0, 0, 0, 0);
        }
        int processed = 0;
        int sent = 0;
        int failed = 0;
        int deadLettered = 0;
        for (int i = 0; i < properties.getBatchSize(); i++) {
            RetryOutcome outcome = transactionTemplate.execute(status -> retryNext());
            if (outcome == null || outcome == RetryOutcome.NONE) {
                break;
            }
            processed++;
            if (outcome == RetryOutcome.SENT) {
                sent++;
            } else if (outcome == RetryOutcome.DEAD_LETTERED) {
                deadLettered++;
            } else {
                failed++;
                // Backoff scheduling: if next retry is in future, stop current batch.
                if (properties.getBackoffSeconds() > 0) {
                    break;
                }
            }
        }
        return new RetryResult(processed, sent, failed, deadLettered);
    }

    private RetryOutcome retryNext() {
        Instant now = clock.instant();
        Optional<NotificationAttempt> maybe = repository.findNextRetryDueForUpdate(
                now, properties.getMaxAttempts());
        if (maybe.isEmpty()) {
            return RetryOutcome.NONE;
        }
        NotificationAttempt attempt = maybe.get();
        Optional<NotificationContact> contact = attempt.customerRef() == null
                ? Optional.empty() : repository.findContact(attempt.customerRef());
        DeliveryResult result;
        if (contact.isEmpty()) {
            result = new DeliveryResult(false, "CONTACT_NOT_FOUND");
        } else if (!contact.get().enabled()) {
            result = new DeliveryResult(false, "CONTACT_DISABLED");
        } else {
            result = delivery.deliver(contact.get(), attempt.templateRef(), attempt.id());
        }
        int nextAttempts = attempt.attempts() + 1;
        if (result.delivered()) {
            NotificationAttempt sent = new NotificationAttempt(
                    attempt.id(), attempt.eventId(), attempt.eventType(), attempt.aggregateType(),
                    attempt.aggregateId(), attempt.customerRef(), attempt.channel(), attempt.templateRef(),
                    attempt.targetRef(), NotificationStatus.SENT, null, nextAttempts,
                    attempt.correlationId(), attempt.occurredAt(), now, attempt.createdAt(), now,
                    attempt.version() + 1);
            repository.markRetrySuccess(sent, eventFactory.sent(sent));
            return RetryOutcome.SENT;
        }
        String failureReason = result.failureCode() == null ? "DELIVERY_FAILED" : result.failureCode();
        if (nextAttempts >= properties.getMaxAttempts()) {
            NotificationAttempt dead = new NotificationAttempt(
                    attempt.id(), attempt.eventId(), attempt.eventType(), attempt.aggregateType(),
                    attempt.aggregateId(), attempt.customerRef(), attempt.channel(), attempt.templateRef(),
                    attempt.targetRef(), NotificationStatus.DEAD_LETTERED, failureReason, nextAttempts,
                    attempt.correlationId(), attempt.occurredAt(), null, attempt.createdAt(), now,
                    attempt.version() + 1);
            repository.markDeadLettered(dead, failureReason, "retry attempts exhausted", now);
            return RetryOutcome.DEAD_LETTERED;
        }
        NotificationAttempt retryFailed = new NotificationAttempt(
                attempt.id(), attempt.eventId(), attempt.eventType(), attempt.aggregateType(),
                attempt.aggregateId(), attempt.customerRef(), attempt.channel(), attempt.templateRef(),
                attempt.targetRef(), NotificationStatus.FAILED, failureReason, nextAttempts,
                attempt.correlationId(), attempt.occurredAt(), null, attempt.createdAt(), now,
                attempt.version() + 1);
        repository.markRetryFailed(retryFailed, now.plusSeconds(properties.getBackoffSeconds()));
        return RetryOutcome.FAILED;
    }

    private enum RetryOutcome {
        NONE,
        SENT,
        FAILED,
        DEAD_LETTERED
    }

    public record RetryResult(int processed, int sent, int failed, int deadLettered) {
    }
}
```

### File 36.15: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationReceiptService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationReceiptService.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/service/NotificationReceiptService.java`

Status: `NEW` — Signed receipt webhook handler: HMAC-SHA256 timestamp tolerance, event dedup, notification lock, DELIVERED->SENT / BOUNCED->FAILED(PROVIDER_BOUNCED) transitions with outbox event when state changes, PII-safe response.

```java
package com.example.ecommerce.notification.service;

import com.example.ecommerce.notification.api.NotificationReceiptResponse;
import com.example.ecommerce.notification.config.NotificationProviderProperties;
import com.example.ecommerce.notification.domain.InvalidNotificationSignatureException;
import com.example.ecommerce.notification.domain.NotificationAttempt;
import com.example.ecommerce.notification.domain.NotificationNotFoundException;
import com.example.ecommerce.notification.domain.NotificationStatus;
import com.example.ecommerce.notification.outbox.NotificationEventFactory;
import com.example.ecommerce.notification.outbox.OutboxEvent;
import com.example.ecommerce.notification.repository.NotificationRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Clock;
import java.time.Instant;

@Service
public class NotificationReceiptService {
    private final NotificationRepository repository;
    private final NotificationEventFactory eventFactory;
    private final NotificationProviderProperties properties;
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public NotificationReceiptService(
            NotificationRepository repository,
            NotificationEventFactory eventFactory,
            NotificationProviderProperties properties,
            ObjectMapper objectMapper,
            Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    @Transactional
    public NotificationReceiptResponse handle(
            String provider, String eventId, String signature, String timestamp, String payload) {
        if (!"sandbox".equals(provider)) {
            throw new IllegalArgumentException("Unsupported notification receipt provider: " + provider);
        }
        if (!StringUtils.hasText(eventId)) {
            throw new IllegalArgumentException("X-Provider-Event-Id must not be blank");
        }
        if (!verifySignature(signature, timestamp, payload)) {
            throw new InvalidNotificationSignatureException();
        }
        JsonNode node;
        try {
            node = objectMapper.readTree(payload);
        } catch (RuntimeException ex) {
            throw new IllegalArgumentException("Notification receipt payload is not valid JSON", ex);
        }
        String payloadEventId = node.path("eventId").asString("");
        String notificationId = node.path("notificationId").asString("");
        String status = node.path("status").asString("").toUpperCase();
        if (!StringUtils.hasText(notificationId) || (!"DELIVERED".equals(status) && !"BOUNCED".equals(status))) {
            throw new IllegalArgumentException("Receipt payload requires notificationId and status DELIVERED|BOUNCED");
        }
        if (!payloadEventId.isBlank() && !payloadEventId.equals(eventId)) {
            throw new IllegalArgumentException("Receipt eventId header does not match payload eventId");
        }
        Instant now = clock.instant();
        boolean inserted = repository.insertReceiptEvent(provider, eventId.trim(), notificationId, status, now);
        if (!inserted) {
            return new NotificationReceiptResponse("DUPLICATE_IGNORED", provider, eventId.trim(), notificationId);
        }
        NotificationAttempt current = repository.findByIdForUpdate(notificationId)
                .orElseThrow(() -> new NotificationNotFoundException(notificationId));
        NotificationStatus target = "DELIVERED".equals(status) ? NotificationStatus.SENT : NotificationStatus.FAILED;
        String failureReason = target == NotificationStatus.FAILED ? "PROVIDER_BOUNCED" : null;
        Instant sentAt = target == NotificationStatus.SENT
                ? (current.sentAt() == null ? now : current.sentAt()) : current.sentAt();
        NotificationAttempt updated = new NotificationAttempt(
                current.id(), current.eventId(), current.eventType(), current.aggregateType(),
                current.aggregateId(), current.customerRef(), current.channel(), current.templateRef(),
                current.targetRef(), target, failureReason, current.attempts(),
                current.correlationId(), current.occurredAt(), sentAt,
                current.createdAt(), now, current.version() + 1);
        OutboxEvent event = null;
        if (target != current.status()) {
            event = target == NotificationStatus.SENT
                    ? eventFactory.sent(updated) : eventFactory.failed(updated);
        }
        repository.updateReceipt(updated, event);
        return new NotificationReceiptResponse("ACCEPTED", provider, eventId.trim(), notificationId);
    }

    private boolean verifySignature(String signature, String timestamp, String payload) {
        if (!StringUtils.hasText(signature) || !StringUtils.hasText(timestamp)) {
            return false;
        }
        long ts;
        try {
            ts = Long.parseLong(timestamp.trim());
        } catch (NumberFormatException ex) {
            return false;
        }
        if (Math.abs(clock.instant().getEpochSecond() - ts) > properties.getReceiptToleranceSeconds()) {
            return false;
        }
        String[] parts = signature.trim().split(",");
        String t = null;
        String v1 = null;
        for (String part : parts) {
            String[] pair = part.trim().split("=", 2);
            if (pair.length == 2 && "t".equals(pair[0])) {
                t = pair[1];
            } else if (pair.length == 2 && "v1".equals(pair[0])) {
                v1 = pair[1];
            }
        }
        if (t == null || v1 == null || !t.equals(timestamp.trim())) {
            return false;
        }
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(properties.getReceiptSecret().getBytes(StandardCharsets.UTF_8),
                    "HmacSHA256"));
            byte[] raw = mac.doFinal((t + "." + payload).getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(raw.length * 2);
            for (byte value : raw) {
                hex.append(String.format("%02x", value));
            }
            return MessageDigest.isEqual(hex.toString().getBytes(StandardCharsets.UTF_8),
                    v1.trim().toLowerCase().getBytes(StandardCharsets.UTF_8));
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException("HMAC-SHA256 is not available", ex);
        }
    }
}
```

### File 36.16: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationReceiptResponse.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationReceiptResponse.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationReceiptResponse.java`

Status: `NEW` — Receipt webhook response record.

```java
package com.example.ecommerce.notification.api;

public record NotificationReceiptResponse(
        String status,
        String provider,
        String eventId,
        String notificationId) {
}
```

### File 36.17: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationReceiptController.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationReceiptController.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/api/NotificationReceiptController.java`

Status: `NEW` — POST `/v1/notifications/receipts/{provider}` headers event id/signature/timestamp/body.

```java
package com.example.ecommerce.notification.api;

import com.example.ecommerce.notification.service.NotificationReceiptService;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/notifications/receipts")
public class NotificationReceiptController {
    private final NotificationReceiptService receiptService;

    public NotificationReceiptController(NotificationReceiptService receiptService) {
        this.receiptService = receiptService;
    }

    @PostMapping("/{provider}")
    public NotificationReceiptResponse receive(
            @PathVariable("provider") String provider,
            @RequestHeader("X-Provider-Event-Id") String eventId,
            @RequestHeader("X-Notification-Signature") String signature,
            @RequestHeader("X-Notification-Timestamp") String timestamp,
            @RequestBody String payload) {
        return receiptService.handle(provider, eventId, signature, timestamp, payload);
    }
}
```

### File 36.18: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/ProblemDetailsExceptionHandler.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/api/ProblemDetailsExceptionHandler.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/api/ProblemDetailsExceptionHandler.java`

Status: `UPDATED` — Maps InvalidNotificationSignatureException to 401 INVALID_NOTIFICATION_SIGNATURE.

```java
package com.example.ecommerce.notification.api;

import com.example.ecommerce.notification.domain.InvalidNotificationSignatureException;
import com.example.ecommerce.notification.domain.NotificationNotFoundException;
import com.example.ecommerce.notification.web.CorrelationIdFilter;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingRequestHeaderException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.method.annotation.MethodArgumentTypeMismatchException;

import java.net.URI;
import java.util.List;
import java.util.Map;

@RestControllerAdvice
public class ProblemDetailsExceptionHandler {
    @ExceptionHandler(NotificationNotFoundException.class)
    ProblemDetail handleNotFound(NotificationNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Notification not found", "NOTIFICATION_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvalidNotificationSignatureException.class)
    ProblemDetail handleInvalidSignature(InvalidNotificationSignatureException ex, HttpServletRequest request) {
        return problem(HttpStatus.UNAUTHORIZED, "Invalid notification signature",
                "INVALID_NOTIFICATION_SIGNATURE", ex.getMessage(), request);
    }

    @ExceptionHandler(MethodArgumentTypeMismatchException.class)
    ProblemDetail handleTypeMismatch(MethodArgumentTypeMismatchException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid query parameter", "INVALID_REQUEST",
                "Invalid value for parameter " + ex.getName(), request);
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    ProblemDetail handleValidation(MethodArgumentNotValidException ex, HttpServletRequest request) {
        ProblemDetail detail = problem(HttpStatus.BAD_REQUEST, "Request validation failed",
                "VALIDATION_ERROR", "One or more fields are invalid.", request);
        List<Map<String, String>> errors = ex.getBindingResult().getFieldErrors().stream()
                .map(error -> Map.of(
                        "field", error.getField(),
                        "reason", error.getDefaultMessage() == null ? "INVALID" : error.getDefaultMessage()))
                .toList();
        detail.setProperty("errors", errors);
        return detail;
    }

    @ExceptionHandler(MissingRequestHeaderException.class)
    ProblemDetail handleMissingHeader(MissingRequestHeaderException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Missing required header", "MISSING_HEADER",
                ex.getMessage(), request);
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    ProblemDetail handleUnreadableBody(HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid request body", "INVALID_REQUEST_BODY",
                "Request body could not be parsed.", request);
    }

    @ExceptionHandler(IllegalArgumentException.class)
    ProblemDetail handleIllegalArgument(IllegalArgumentException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid request", "INVALID_REQUEST",
                ex.getMessage(), request);
    }

    private static ProblemDetail problem(
            HttpStatus status, String title, String code, String detail, HttpServletRequest request) {
        ProblemDetail problemDetail = ProblemDetail.forStatusAndDetail(status, detail);
        problemDetail.setTitle(title);
        problemDetail.setInstance(URI.create(request.getRequestURI()));
        problemDetail.setProperty("code", code);
        problemDetail.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());
        return problemDetail;
    }
}
```

### File 36.19: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/SecurityConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/java/com/example/ecommerce/notification/config/SecurityConfig.java`

Full application-repository-relative path: `services/notification-service/src/main/java/com/example/ecommerce/notification/config/SecurityConfig.java`

Status: `UPDATED` — Permits public signed receipt webhook route POST /v1/notifications/receipts/*; read API scopes unchanged.

```java
package com.example.ecommerce.notification.config;

import com.example.ecommerce.notification.web.RestAccessDeniedHandler;
import com.example.ecommerce.notification.web.RestAuthenticationEntryPoint;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.oauth2.core.DelegatingOAuth2TokenValidator;
import org.springframework.security.oauth2.core.OAuth2Error;
import org.springframework.security.oauth2.core.OAuth2TokenValidator;
import org.springframework.security.oauth2.core.OAuth2TokenValidatorResult;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtValidators;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
@EnableWebSecurity
public class SecurityConfig {
    @Bean
    SecurityFilterChain securityFilterChain(
            HttpSecurity http,
            RestAuthenticationEntryPoint authenticationEntryPoint,
            RestAccessDeniedHandler accessDeniedHandler) throws Exception {
        http
                .csrf(AbstractHttpConfigurer::disable)
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(authorize -> authorize
                        .requestMatchers("/health/live", "/health/ready", "/actuator/info").permitAll()
                        .requestMatchers(HttpMethod.POST, "/v1/notifications/receipts/*").permitAll()
                        .requestMatchers(HttpMethod.GET, "/v1/notifications")
                        .hasAuthority("SCOPE_notifications.read")
                        .requestMatchers(HttpMethod.GET, "/v1/notifications/*")
                        .hasAuthority("SCOPE_notifications.read")
                        .anyRequest().denyAll())
                .exceptionHandling(exceptions -> exceptions
                        .authenticationEntryPoint(authenticationEntryPoint)
                        .accessDeniedHandler(accessDeniedHandler))
                .oauth2ResourceServer(oauth2 -> oauth2
                        .jwt(Customizer.withDefaults())
                        .authenticationEntryPoint(authenticationEntryPoint)
                        .accessDeniedHandler(accessDeniedHandler));
        return http.build();
    }

    @Bean
    JwtDecoder jwtDecoder(
            @Value("${ecommerce.security.issuer-uri}") String issuerUri,
            @Value("${ecommerce.security.audience}") String audience) {
        String normalizedIssuer = issuerUri.endsWith("/")
                ? issuerUri.substring(0, issuerUri.length() - 1) : issuerUri;
        String jwkSetUri = normalizedIssuer + "/protocol/openid-connect/certs";
        NimbusJwtDecoder decoder = NimbusJwtDecoder.withJwkSetUri(jwkSetUri).build();
        OAuth2TokenValidator<Jwt> issuerValidator = JwtValidators.createDefaultWithIssuer(normalizedIssuer);
        OAuth2TokenValidator<Jwt> audienceValidator = jwt -> {
            if (jwt.getAudience() != null && jwt.getAudience().contains(audience)) {
                return OAuth2TokenValidatorResult.success();
            }
            return OAuth2TokenValidatorResult.failure(
                    new OAuth2Error("invalid_token", "The required audience is missing", null));
        };
        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(issuerValidator, audienceValidator));
        return decoder;
    }
}
```

### File 36.20: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/main/resources/application.yml`

Full application-repository-relative path: `services/notification-service/src/main/resources/application.yml`

Status: `UPDATED` — Adds ecommerce.notifications.provider/retry env settings.

```yaml
spring:
  application:
    name: notification-service
  main:
    banner-mode: "off"
  profiles:
    default: local
  lifecycle:
    timeout-per-shutdown-phase: 20s
  web:
    error:
      include-message: never
      include-stacktrace: never
      include-binding-errors: never
      include-exception: false
  datasource:
    url: ${DB_URL:jdbc:postgresql://localhost:5432/notifications}
    username: ${DB_USERNAME:notifications}
    password: ${DB_PASSWORD:notifications}
    hikari:
      maximum-pool-size: 10
      connection-timeout: 3000
  flyway:
    enabled: true
    locations: classpath:db/migration
    baseline-on-migrate: false

server:
  port: 8080
  shutdown: graceful

management:
  endpoints:
    web:
      exposure:
        include: health,info
  endpoint:
    health:
      probes:
        enabled: true
      show-details: never
  info:
    env:
      enabled: true

info:
  app:
    name: notification-service
    description: Notification bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/notifications-proof}
    audience: ${OAUTH_AUDIENCE:notification-service}
  notifications:
    provider:
      mode: ${NOTIFICATION_PROVIDER_MODE:synthetic}
      receipt-secret: ${NOTIFICATION_RECEIPT_SECRET:local-notification-receipt-secret}
      receipt-tolerance-seconds: ${NOTIFICATION_RECEIPT_TOLERANCE_SECONDS:300}
    retry:
      enabled: ${NOTIFICATION_RETRY_ENABLED:true}
      scheduling-enabled: ${NOTIFICATION_RETRY_SCHEDULING_ENABLED:true}
      poll-interval-ms: ${NOTIFICATION_RETRY_POLL_INTERVAL_MS:5000}
      initial-delay-ms: ${NOTIFICATION_RETRY_INITIAL_DELAY_MS:5000}
      batch-size: ${NOTIFICATION_RETRY_BATCH_SIZE:20}
      max-attempts: ${NOTIFICATION_RETRY_MAX_ATTEMPTS:3}
      backoff-seconds: ${NOTIFICATION_RETRY_BACKOFF_SECONDS:60}
  outbox:
    kafka:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_OUTBOX_CLIENT_ID:notification-service-outbox-relay}
      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}
      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}
      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}
      batch-size: ${OUTBOX_BATCH_SIZE:50}
      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}
  notification:
    consumer:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_CONSUMER_CLIENT_ID:notification-service-consumer}
      group-id: ${KAFKA_CONSUMER_GROUP_ID:notification-service-ingest}
      topics: ${CONSUMER_TOPICS:ecom.orders.v1,ecom.payments.v1,ecom.invoices.v1}
      poll-interval-ms: ${CONSUMER_POLL_INTERVAL_MS:1000}
      initial-delay-ms: ${CONSUMER_INITIAL_DELAY_MS:1000}
      max-poll-records: ${CONSUMER_MAX_POLL_RECORDS:50}
      dlq-topic: ${CONSUMER_DLQ_TOPIC:ecom.notification.dlq.v1}
      send-timeout-ms: ${CONSUMER_SEND_TIMEOUT_MS:10000}
```

### File 36.21: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationRetryReceiptIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationRetryReceiptIntegrationTests.java`

Full application-repository-relative path: `services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationRetryReceiptIntegrationTests.java`

Status: `NEW` — Real PostgreSQL 18.7 test: retry success outbox sent, bounce retry reaches DEAD_LETTERED + notification_dlq, duplicate ignored, signed receipt BOUNCED updates failed outbox, stale/bad signature 401, unknown notification 404, no raw email response.

```java
package com.example.ecommerce.notification;

import com.example.ecommerce.notification.service.NotificationRetryWorker;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false",
                "ecommerce.notification.consumer.scheduling-enabled=false",
                "ecommerce.notifications.retry.scheduling-enabled=false",
                "ecommerce.notifications.provider.mode=sandbox",
                "ecommerce.notifications.provider.receipt-secret=test-receipt-secret",
                "ecommerce.notifications.provider.receipt-tolerance-seconds=300",
                "ecommerce.notifications.retry.max-attempts=3",
                "ecommerce.notifications.retry.backoff-seconds=0"})
class NotificationRetryReceiptIntegrationTests {
    private static final String RECEIPT_SECRET = "test-receipt-secret";
    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    static {
        POSTGRES.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @AfterAll
    static void stopContainers() {
        POSTGRES.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    NotificationRetryWorker retryWorker;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void retrySchedulerBackoffDeadLetterAndSignedReceiptReconciliationWork() throws Exception {
        Instant now = Instant.now();
        Timestamp past = Timestamp.from(now.minus(Duration.ofMinutes(5)));
        seedAttempt("ntf_retry_ok", "cust_synthetic_001", "FAILED", 1, past);
        seedAttempt("ntf_retry_dlq", "cust_synthetic_bounce", "FAILED", 2, past);
        seedAttempt("ntf_receipt_1", "cust_synthetic_001", "SENT", 1, null);

        NotificationRetryWorker.RetryResult retried = retryWorker.retryDue();
        assertEquals(2, retried.processed(), retried.toString());
        assertEquals(1, retried.sent(), retried.toString());
        assertEquals(1, retried.deadLettered(), retried.toString());
        assertEquals("SENT", jdbcTemplate.queryForObject(
                "SELECT status FROM notification_attempts WHERE id = 'ntf_retry_ok'", String.class));
        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT attempts FROM notification_attempts WHERE id = 'ntf_retry_ok'", Integer.class));
        assertNotNull(jdbcTemplate.queryForObject(
                "SELECT sent_at FROM notification_attempts WHERE id = 'ntf_retry_ok'", Timestamp.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'ntf_retry_ok' AND event_type = 'notifications.notification.sent.v1'
                """, Integer.class));
        assertEquals("DEAD_LETTERED", jdbcTemplate.queryForObject(
                "SELECT status FROM notification_attempts WHERE id = 'ntf_retry_dlq'", String.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM notification_dlq WHERE notification_id = 'ntf_retry_dlq'
                """, Integer.class));
        NotificationRetryWorker.RetryResult second = retryWorker.retryDue();
        assertEquals(0, second.processed(), second.toString());

        Instant receiptTime = Instant.now();
        String payload = """
                {"eventId":"evt_rcpt_bounce_1","notificationId":"ntf_receipt_1",
                 "status":"BOUNCED","providerReceiptId":"ntf_receipt_1"}
                """.trim();
        String signature = signature(receiptTime.getEpochSecond(), payload);
        HttpResponse<String> accepted = receipt("sandbox", "evt_rcpt_bounce_1", signature,
                Long.toString(receiptTime.getEpochSecond()), payload);
        assertEquals(200, accepted.statusCode(), accepted.body());
        assertEquals("ACCEPTED", JsonPath.read(accepted.body(), "$.status"));
        assertEquals("FAILED", jdbcTemplate.queryForObject(
                "SELECT status FROM notification_attempts WHERE id = 'ntf_receipt_1'", String.class));
        assertEquals("PROVIDER_BOUNCED", jdbcTemplate.queryForObject(
                "SELECT failure_reason FROM notification_attempts WHERE id = 'ntf_receipt_1'", String.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'ntf_receipt_1' AND event_type = 'notifications.notification.failed.v1'
                """, Integer.class));
        assertTrue(!accepted.body().contains("@example.invalid"));

        HttpResponse<String> duplicate = receipt("sandbox", "evt_rcpt_bounce_1", signature,
                Long.toString(receiptTime.getEpochSecond()), payload);
        assertEquals(200, duplicate.statusCode(), duplicate.body());
        assertEquals("DUPLICATE_IGNORED", JsonPath.read(duplicate.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'ntf_receipt_1' AND event_type = 'notifications.notification.failed.v1'
                """, Integer.class));

        long stale = receiptTime.getEpochSecond() - 1000;
        String stalePayload = payload.replace("evt_rcpt_bounce_1", "evt_rcpt_stale");
        HttpResponse<String> staleResponse = receipt("sandbox", "evt_rcpt_stale",
                signature(stale, stalePayload), Long.toString(stale), stalePayload);
        assertEquals(401, staleResponse.statusCode(), staleResponse.body());
        assertEquals("INVALID_NOTIFICATION_SIGNATURE", JsonPath.read(staleResponse.body(), "$.code"));
        HttpResponse<String> badSignature = receipt("sandbox", "evt_rcpt_bad", "t=1,v1=deadbeef",
                "1", payload);
        assertEquals(401, badSignature.statusCode(), badSignature.body());

        String unknownPayload = payload.replace("evt_rcpt_bounce_1", "evt_rcpt_unknown")
                .replace("ntf_receipt_1", "ntf_missing");
        long nowSeconds = Instant.now().getEpochSecond();
        HttpResponse<String> unknown = receipt("sandbox", "evt_rcpt_unknown",
                signature(nowSeconds, unknownPayload), Long.toString(nowSeconds), unknownPayload);
        assertEquals(404, unknown.statusCode(), unknown.body());
    }

    private void seedAttempt(
            String id, String customerRef, String status, int attempts, Timestamp nextAttemptAt) {
        Timestamp now = Timestamp.from(Instant.now());
        jdbcTemplate.update("""
                        INSERT INTO notification_attempts (
                            id, event_id, event_type, aggregate_type, aggregate_id, customer_ref,
                            channel, template_ref, target_ref, status, failure_reason, attempts,
                            correlation_id, occurred_at, sent_at, created_at, updated_at, version,
                            next_attempt_at
                        ) VALUES (?, ?, 'orders.order.confirmed.v1', 'Order', 'ord_retry_1', ?,
                                  'EMAIL', 'ORDER_CONFIRMED', ?, ?, ?, ?, 'corr-retry-1',
                                  ?, ?, ?, ?, 0, ?)
                        """,
                id, "evt-" + id, customerRef, customerRef, status,
                "SENT".equals(status) ? null : "PROVIDER_REJECTED", attempts,
                now, "SENT".equals(status) ? now : null, now, now, nextAttemptAt);
    }

    private HttpResponse<String> receipt(
            String provider, String eventId, String signature, String timestamp, String payload)
            throws Exception {
        return client.send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications/receipts/" + provider))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", eventId)
                .header("X-Notification-Signature", signature)
                .header("X-Notification-Timestamp", timestamp)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build(), HttpResponse.BodyHandlers.ofString());
    }

    private static String signature(long timestamp, String payload) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(RECEIPT_SECRET.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
        byte[] raw = mac.doFinal((timestamp + "." + payload).getBytes(StandardCharsets.UTF_8));
        StringBuilder hex = new StringBuilder(raw.length * 2);
        for (byte value : raw) {
            hex.append(String.format("%02x", value));
        }
        return "t=" + timestamp + ",v1=" + hex;
    }
}
```

### File 36.22: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java`

Full application-repository-relative path: `services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationServiceIntegrationTests.java`

Status: `UPDATED` — Disables retry scheduling property in test context only; existing tests unchanged.

```java
package com.example.ecommerce.notification;

import com.example.ecommerce.notification.domain.NotificationIngestionResult;
import com.example.ecommerce.notification.domain.NotificationPage;
import com.example.ecommerce.notification.service.NotificationService;
import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.notification.consumer.scheduling-enabled=false", "ecommerce.notifications.retry.scheduling-enabled=false"})
class NotificationServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "notifications-proof";
    private static final String AUDIENCE = "notification-service";

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    private static final class KeycloakContainer extends GenericContainer<KeycloakContainer> {
        KeycloakContainer() {
            super(DockerImageName.parse(KEYCLOAK_IMAGE));
            addEnv("KC_BOOTSTRAP_ADMIN_USERNAME", "admin");
            addEnv("KC_BOOTSTRAP_ADMIN_PASSWORD", "admin");
            setCommand("start-dev");
            addExposedPort(8080);
            setWaitStrategy(Wait.forLogMessage(".*Listening on: http://0.0.0.0:8080.*", 1)
                    .withStartupTimeout(Duration.ofSeconds(120)));
        }
    }

    static KeycloakContainer KEYCLOAK = new KeycloakContainer();
    static String readerToken;
    static String limitedToken;
    static String wrongAudienceToken;

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        POSTGRES.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "notifications.read");
        createClient(adminAccessToken, AUDIENCE, true, List.of("notifications.read"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "notification_reader", "reader-pass");
        createUser(adminAccessToken, "notification_limited", "limited-pass");
        readerToken = passwordToken(AUDIENCE, "notification_reader", "reader-pass",
                "openid notifications.read");
        limitedToken = passwordToken(AUDIENCE, "notification_limited", "limited-pass", "openid");
        wrongAudienceToken = passwordToken("other-client", "notification_reader", "reader-pass", "openid");
    }

    @DynamicPropertySource
    static void datasourceAndSecurityProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        POSTGRES.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private NotificationService notificationService;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void confirmedOrderSendsNotificationIsIdempotentAndQueryWorks() throws Exception {
        assertEquals(4, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_contacts", Integer.class));

        String eventJson = eventJson("evt_ntf_1", "orders.order.confirmed.v1",
                "2026-12-15T10:00:00Z", "Order", "ord_ntf_1", "corr_ntf_1", "cust_synthetic_001");
        NotificationIngestionResult first = notificationService.ingest(eventJson);
        assertEquals("SENT", first.status());
        assertNotNull(first.notificationId());
        assertTrue(first.notificationId().startsWith("ntf_"));

        NotificationIngestionResult duplicate = notificationService.ingest(eventJson);
        assertEquals("DUPLICATE_IGNORED", duplicate.status());
        assertEquals(first.notificationId(), duplicate.notificationId());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_ntf_1'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.sent.v1'
                """, Integer.class, first.notificationId()));

        NotificationIngestionResult second = notificationService.ingest(eventJson("evt_ntf_2",
                "payments.payment.failed.v1", "2026-12-15T11:00:00Z", "Payment", "pay_ntf_1",
                "corr_ntf_2", "cust_synthetic_002"));
        assertEquals("SENT", second.status());

        HttpResponse<String> one = get("/v1/notifications/" + first.notificationId());
        assertEquals(200, one.statusCode(), one.body());
        assertEquals("SENT", JsonPath.read(one.body(), "$.status"));
        assertEquals("EMAIL", JsonPath.read(one.body(), "$.channel"));
        assertEquals("ORDER_CONFIRMED", JsonPath.read(one.body(), "$.templateRef"));
        assertEquals("cust_synthetic_001", JsonPath.read(one.body(), "$.targetRef"));
        assertFalse(one.body().contains("example.invalid"));
        assertFalse(one.body().contains("customer-001"));

        HttpResponse<String> sentPage = get("/v1/notifications?status=SENT&limit=1");
        assertEquals(200, sentPage.statusCode(), sentPage.body());
        assertEquals(1, ((List<?>) JsonPath.read(sentPage.body(), "$.notifications")).size());
        String cursor = JsonPath.read(sentPage.body(), "$.nextCursor");
        assertNotNull(cursor);

        HttpResponse<String> sentPageTwo = get("/v1/notifications?status=SENT&limit=1&cursor=" + cursor);
        assertEquals(200, sentPageTwo.statusCode(), sentPageTwo.body());
        assertEquals(1, ((List<?>) JsonPath.read(sentPageTwo.body(), "$.notifications")).size());
        assertNull(JsonPath.read(sentPageTwo.body(), "$.nextCursor"));

        HttpResponse<String> filtered = get(
                "/v1/notifications?from=2026-12-15T00:00:00Z&to=2027-01-01T00:00:00Z&limit=20");
        assertEquals(200, filtered.statusCode(), filtered.body());
        List<String> filteredEventIds = JsonPath.read(filtered.body(), "$.notifications[*].eventId");
        assertTrue(filteredEventIds.contains("evt_ntf_1"));
        assertTrue(filteredEventIds.contains("evt_ntf_2"));

        NotificationPage page = notificationService.search("SENT", null, null, 1, null);
        assertEquals(1, page.attempts().size());
        assertNotNull(page.nextCursor());
    }

    @Test
    void failuresAndUnsupportedEventsAreHandledWithoutLeakingEmail() throws Exception {
        assertEquals("IGNORED_UNSUPPORTED_EVENT", notificationService.ingest(eventJson("evt_ntf_unsupported",
                "catalog.product.created.v1", "2026-12-15T12:00:00Z", "Product", "prd_1",
                "corr_unsupported", "cust_synthetic_001")).status());
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_ntf_unsupported'",
                Integer.class));

        NotificationIngestionResult missing = notificationService.ingest(eventJson("evt_ntf_missing",
                "orders.order.cancelled.v1", "2026-12-15T12:10:00Z", "Order", "ord_missing",
                "corr_missing", "cust_unknown"));
        assertEquals("FAILED", missing.status());
        assertEquals("CONTACT_NOT_FOUND", JsonPath.read(
                get("/v1/notifications/" + missing.notificationId()).body(), "$.failureReason"));

        NotificationIngestionResult disabled = notificationService.ingest(eventJson("evt_ntf_disabled",
                "invoices.invoice.processed.v1", "2026-12-15T12:20:00Z", "Invoice", "inv_disabled",
                "corr_disabled", "cust_synthetic_disabled"));
        assertEquals("FAILED", disabled.status());
        assertEquals("CONTACT_DISABLED", JsonPath.read(
                get("/v1/notifications/" + disabled.notificationId()).body(), "$.failureReason"));

        NotificationIngestionResult bounced = notificationService.ingest(eventJson("evt_ntf_bounce",
                "payments.payment.failed.v1", "2026-12-15T12:30:00Z", "Payment", "pay_bounce",
                "corr_bounce", "cust_synthetic_bounce"));
        assertEquals("FAILED", bounced.status());
        assertEquals("PROVIDER_REJECTED", JsonPath.read(
                get("/v1/notifications/" + bounced.notificationId()).body(), "$.failureReason"));

        for (String notificationId : List.of(missing.notificationId(),
                disabled.notificationId(), bounced.notificationId())) {
            assertEquals(1, jdbcTemplate.queryForObject("""
                    SELECT count(*) FROM outbox
                    WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                    """, Integer.class, notificationId));
            String payload = jdbcTemplate.queryForObject("""
                    SELECT payload::text FROM outbox
                    WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                    """, String.class, notificationId);
            assertFalse(payload.contains("example.invalid"));
            assertFalse(payload.contains("customer-001"));
        }
        String bouncedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                """, String.class, bounced.notificationId());
        assertTrue(bouncedPayload.contains("PROVIDER_REJECTED"));

        NotificationIngestionResult replay = notificationService.ingest(eventJson("evt_ntf_bounce",
                "payments.payment.failed.v1", "2026-12-15T12:30:00Z", "Payment", "pay_bounce",
                "corr_bounce", "cust_synthetic_bounce"));
        assertEquals("DUPLICATE_IGNORED", replay.status());
        assertEquals(bounced.notificationId(), replay.notificationId());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'notifications.notification.failed.v1'
                """, Integer.class, bounced.notificationId()));

        HttpResponse<String> failedOnly = get("/v1/notifications?status=FAILED&limit=20");
        assertEquals(200, failedOnly.statusCode(), failedOnly.body());
        assertEquals(3, ((List<?>) JsonPath.read(failedOnly.body(), "$.notifications")).size());
    }

    @Test
    void validationCursorErrorsNoWriteEndpointAndHealthContractsWork() throws Exception {
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("not-json"));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"","eventType":"orders.order.confirmed.v1","occurredAt":"2026-12-15T10:00:00Z",
                 "aggregateType":"Order","aggregateId":"ord_1","correlationId":"c","payload":{}}
                """));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"evt_no_ref","eventType":"orders.order.confirmed.v1",
                 "occurredAt":"2026-12-15T10:00:00Z","aggregateType":"Order","aggregateId":"ord_1",
                 "correlationId":"c","payload":{}}
                """));
        assertThrows(IllegalArgumentException.class, () -> notificationService.ingest("""
                {"eventId":"evt_bad_time","eventType":"orders.order.confirmed.v1",
                 "occurredAt":"not-a-time","aggregateType":"Order","aggregateId":"ord_1",
                 "correlationId":"c","payload":{"customerRef":"cust_synthetic_001"}}
                """));

        HttpResponse<String> badStatus = get("/v1/notifications?status=UNKNOWN");
        assertEquals(400, badStatus.statusCode(), badStatus.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badStatus.body(), "$.code"));
        HttpResponse<String> badCursor = get("/v1/notifications?cursor=bm90LWEtY3Vyc29y");
        assertEquals(400, badCursor.statusCode(), badCursor.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badCursor.body(), "$.code"));
        HttpResponse<String> badLimit = get("/v1/notifications?limit=0");
        assertEquals(400, badLimit.statusCode(), badLimit.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(badLimit.body(), "$.code"));

        HttpResponse<String> missing = get("/v1/notifications/ntf_missing");
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("NOTIFICATION_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postAttempt = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write\"}"))
                .build());
        assertEquals(403, postAttempt.statusCode(), postAttempt.body());
        assertEquals("FORBIDDEN", JsonPath.read(postAttempt.body(), "$.code"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM notification_attempts WHERE event_id = 'evt_http_write'",
                Integer.class));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("notification-service"));
    }


    @Test
    void securityEnforcesJwtAudienceScopeAndKeepsNotificationReadOnlyBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));
        assertFalse(noToken.body().contains("example.invalid"));
        assertFalse(noToken.body().contains("customer-001"));

        HttpResponse<String> invalidToken = getWithToken("/v1/notifications", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/notifications", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> limited = getWithToken("/v1/notifications", limitedToken);
        assertEquals(403, limited.statusCode(), limited.body());
        assertEquals("FORBIDDEN", JsonPath.read(limited.body(), "$.code"));
        assertFalse(limited.body().contains("example.invalid"));
        assertFalse(limited.body().contains("customer-001"));

        HttpResponse<String> reader = getWithToken("/v1/notifications?limit=5", readerToken);
        assertEquals(200, reader.statusCode(), reader.body());
        assertNotNull(JsonPath.read(reader.body(), "$.notifications"));
        assertFalse(reader.body().contains("example.invalid"));
        assertFalse(reader.body().contains("customer-001"));

        HttpResponse<String> missing = getWithToken("/v1/notifications/ntf_missing", readerToken);
        assertEquals(404, missing.statusCode(), missing.body());
        assertEquals("NOTIFICATION_NOT_FOUND", JsonPath.read(missing.body(), "$.code"));

        HttpResponse<String> postWithoutToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write_anon\"}"))
                .build());
        assertEquals(401, postWithoutToken.statusCode(), postWithoutToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(postWithoutToken.body(), "$.code"));

        HttpResponse<String> postWithReader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/notifications"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + readerToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("{\"eventId\":\"evt_http_write_reader\"}"))
                .build());
        assertEquals(403, postWithReader.statusCode(), postWithReader.body());
        assertEquals("FORBIDDEN", JsonPath.read(postWithReader.body(), "$.code"));
        assertEquals(0, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM notification_attempts
                WHERE event_id IN ('evt_http_write_anon','evt_http_write_reader')
                """, Integer.class));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private static String eventJson(
            String eventId, String eventType, String occurredAt, String aggregateType,
            String aggregateId, String correlationId, String customerRef) {
        return """
                {
                  "eventId": "%s",
                  "eventType": "%s",
                  "eventVersion": 1,
                  "occurredAt": "%s",
                  "producer": "order-service",
                  "aggregateType": "%s",
                  "aggregateId": "%s",
                  "correlationId": "%s",
                  "causationId": null,
                  "traceparent": null,
                  "schemaSubject": "ecom.orders.v1-%s-value",
                  "payload": {"customerRef": "%s", "proof": "value-1"}
                }
                """.formatted(eventId, eventType, occurredAt, aggregateType, aggregateId,
                correlationId, eventType, customerRef);
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, readerToken);
    }

    private HttpResponse<String> getWithToken(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(10))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }
    private static String keycloakBase() {
        return "http://127.0.0.1:" + KEYCLOAK.getMappedPort(8080);
    }

    private static HttpResponse<String> sendStatic(HttpRequest request) throws Exception {
        try (HttpClient staticClient = HttpClient.newHttpClient()) {
            return staticClient.send(request, HttpResponse.BodyHandlers.ofString());
        }
    }

    private static String masterAdminToken() throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/master/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "grant_type=password&client_id=admin-cli&username=admin&password=admin"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static void createRealm(String token) throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "{\"realm\":\"" + REALM + "\",\"enabled\":true}"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClientScope(String token, String scopeName) throws Exception {
        String body = """
                {"name":"%s","description":"Notification API scope %s","protocol":"openid-connect",
                 "attributes":{"include.in.token.scope":"true","display.on.consent.screen":"false"}}
                """.formatted(scopeName, scopeName);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/client-scopes"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClient(
            String token, String clientId, boolean withAudience, List<String> optionalScopes)
            throws Exception {
        String scopesJson = optionalScopes.stream()
                .map(scope -> "\"" + scope + "\"")
                .collect(java.util.stream.Collectors.joining(","));
        String mappers = withAudience
                ? """
                  "protocolMappers":[
                   {"name":"notification-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}}
                  ],
                  """.formatted(AUDIENCE)
                : "";
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":true,
                 "directAccessGrantsEnabled":true,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 %s
                 "fullScopeAllowed":true}
                """.formatted(clientId, scopesJson, mappers);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/clients"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createUser(String token, String username, String password) throws Exception {
        String body = """
                {"username":"%s","enabled":true,"email":"%s@example.invalid",
                 "firstName":"Synthetic","lastName":"User","emailVerified":true,
                 "credentials":[{"type":"password","value":"%s","temporary":false}]}
                """.formatted(username, username, password);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/users"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static String passwordToken(
            String clientId, String username, String password, String scope) throws Exception {
        String form = "grant_type=password&client_id=" + encode(clientId)
                + "&username=" + encode(username)
                + "&password=" + encode(password)
                + "&scope=" + encode(scope);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static String encode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

}
```

### File 36.23: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationOutboxRelayIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationOutboxRelayIntegrationTests.java`

Full application-repository-relative path: `services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationOutboxRelayIntegrationTests.java`

Status: `UPDATED` — Disables retry scheduling property in test context only; existing relay test unchanged.

```java
package com.example.ecommerce.notification;

import com.example.ecommerce.notification.outbox.NotificationOutboxRelay;
import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.notification.consumer.scheduling-enabled=false", "ecommerce.notifications.retry.scheduling-enabled=false"})
class NotificationOutboxRelayIntegrationTests {
    private static final String KAFKA_IMAGE =
            "apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f";
    private static final int KAFKA_PORT = 19092;

    private static final class KafkaContainer extends GenericContainer<KafkaContainer> {
        KafkaContainer() {
            super(DockerImageName.parse(KAFKA_IMAGE));
            addExposedPort(9092);
            withEnv(Map.ofEntries(
                    Map.entry("KAFKA_NODE_ID", "1"),
                    Map.entry("KAFKA_PROCESS_ROLES", "broker,controller"),
                    Map.entry("KAFKA_CONTROLLER_QUORUM_VOTERS", "1@localhost:9093"),
                    Map.entry("KAFKA_LISTENERS", "PLAINTEXT://:9092,CONTROLLER://:9093"),
                    Map.entry("KAFKA_ADVERTISED_LISTENERS", "PLAINTEXT://localhost:" + KAFKA_PORT),
                    Map.entry("KAFKA_CONTROLLER_LISTENER_NAMES", "CONTROLLER"),
                    Map.entry("KAFKA_INTER_BROKER_LISTENER_NAME", "PLAINTEXT"),
                    Map.entry("KAFKA_LISTENER_SECURITY_PROTOCOL_MAP", "CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT"),
                    Map.entry("KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR", "1"),
                    Map.entry("KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR", "1"),
                    Map.entry("KAFKA_TRANSACTION_STATE_LOG_MIN_ISR", "1"),
                    Map.entry("KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS", "0"),
                    Map.entry("KAFKA_AUTO_CREATE_TOPICS_ENABLE", "true")));
            withCreateContainerCmdModifier(cmd -> cmd.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIpAndPort("127.0.0.1", KAFKA_PORT),
                            ExposedPort.tcp(9092))));
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(90)));
        }
    }

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final KafkaContainer KAFKA = new KafkaContainer();

    static {
        POSTGRES.start();
        KAFKA.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.outbox.kafka.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.outbox.kafka.max-attempts", () -> "2");
        registry.add("ecommerce.outbox.kafka.batch-size", () -> "20");
        registry.add("ecommerce.outbox.kafka.send-timeout-ms", () -> "10000");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        POSTGRES.close();
    }

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    NotificationOutboxRelay relay;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() throws Exception {
        Instant now = Instant.parse("2026-12-16T10:00:00Z");
        UUID validId = UUID.randomUUID();
        UUID validEventId = UUID.randomUUID();
        Object payload = objectMapper.readTree("""
                {"notificationId": "ntf_relay_1", "channel": "EMAIL", "templateRef": "ORDER_CONFIRMED", "targetRef": "cust_relay_1", "attempts": 1, "status": "SENT"}
                """);
        String envelope = envelope(validEventId, "notifications.notification.sent.v1", "notification-service", "Notification",
                "ntf_relay_1", "ecom.notifications.v1-notifications.notification.sent.v1-value", "corr-relay-1", now, payload);
        Map<String, String> headers = Map.of("eventType", "notifications.notification.sent.v1",
                "correlationId", "corr-relay-1", "schemaSubject", "ecom.notifications.v1-notifications.notification.sent.v1-value");
        insertOutbox(validId, validEventId, "notifications.notification.sent.v1", "ntf_relay_1", envelope,
                objectMapper.writeValueAsString(headers), now);

        UUID failingId = UUID.randomUUID();
        UUID failingEventId = UUID.randomUUID();
        String failingEnvelope = envelope(failingEventId, "bogus.event.v1", "notification-service", "Notification",
                "ntf_relay_1", "bogus-value", "corr-relay-2", now, Map.of("value", "x"));
        insertOutbox(failingId, failingEventId, "bogus.event.v1", "ntf_relay_1", failingEnvelope,
                "{}", now);

        NotificationOutboxRelay.RelayResult first = relay.relayDueEvents();
        assertEquals(2, first.processed(), first.toString());
        assertEquals(1, first.published(), first.toString());
        assertEquals(1, first.failed(), first.toString());

        ConsumerRecord<String, String> record = awaitRecord("ecom.notifications.v1", "ntf_relay_1");
        assertEquals("ntf_relay_1", record.key());
        assertNotNull(record.headers().lastHeader("eventId"));
        assertNotNull(record.headers().lastHeader("eventType"));
        assertNotNull(record.headers().lastHeader("schemaSubject"));
        assertNotNull(record.headers().lastHeader("correlationId"));
        assertEquals(validEventId.toString(),
                new String(record.headers().lastHeader("eventId").value(), StandardCharsets.UTF_8));
        assertContractEnvelope(objectMapper, record.value(), "notifications.notification.sent.v1", "ecom.notifications.v1-notifications.notification.sent.v1-value");

        Map<String, Object> published = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", validId);
        assertNotNull(published.get("published_at"));
        assertEquals(0, ((Number) published.get("attempts")).intValue());
        assertNull(published.get("last_error"));

        Map<String, Object> failed = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", failingId);
        assertNull(failed.get("published_at"));
        assertEquals(1, ((Number) failed.get("attempts")).intValue());
        assertTrue(failed.get("last_error").toString().contains("No Kafka topic mapping"));

        NotificationOutboxRelay.RelayResult second = relay.relayDueEvents();
        assertEquals(1, second.processed(), second.toString());
        assertEquals(0, second.published(), second.toString());
        assertEquals(1, second.failed(), second.toString());
        Map<String, Object> deadLettered = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", failingId);
        assertNull(deadLettered.get("published_at"));
        assertEquals(2, ((Number) deadLettered.get("attempts")).intValue());
        assertTrue(deadLettered.get("last_error").toString().contains("No Kafka topic mapping"));

        NotificationOutboxRelay.RelayResult third = relay.relayDueEvents();
        assertEquals(0, third.processed(), third.toString());
        assertEquals(0, third.published(), third.toString());
        assertEquals(0, third.failed(), third.toString());
    }

    private void insertOutbox(UUID id, UUID eventId, String eventType, String aggregateId,
                              String payloadJson, String headersJson, Instant createdAt) {
        jdbcTemplate.update("""
                INSERT INTO outbox (id, event_id, event_type, aggregate_id, payload, headers, created_at)
                VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                """, id, eventId, eventType, aggregateId, payloadJson, headersJson,
                Timestamp.from(createdAt));
    }

    private String envelope(UUID eventId, String eventType, String producer, String aggregateType,
                            String aggregateId, String schemaSubject, String correlationId,
                            Instant occurredAt, Object payload) {
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", occurredAt.toString());
        envelope.put("producer", producer);
        envelope.put("aggregateType", aggregateType);
        envelope.put("aggregateId", aggregateId);
        envelope.put("correlationId", correlationId);
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        return objectMapper.writeValueAsString(envelope);
    }

    private static ConsumerRecord<String, String> awaitRecord(String topic, String key) {
        Properties config = new Properties();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ConsumerConfig.GROUP_ID_CONFIG, "outbox-relay-test-" + UUID.randomUUID());
        config.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest");
        config.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, "false");
        config.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        config.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        try (KafkaConsumer<String, String> consumer = new KafkaConsumer<>(config)) {
            consumer.subscribe(List.of(topic));
            long deadline = System.nanoTime() + Duration.ofSeconds(30).toNanos();
            while (System.nanoTime() < deadline) {
                ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(500));
                for (ConsumerRecord<String, String> record : records) {
                    if (key.equals(record.key())) {
                        return record;
                    }
                }
            }
        }
        throw new AssertionError("No Kafka record found for key " + key + " on topic " + topic);
    }

    private static void assertContractEnvelope(
            ObjectMapper mapper, String json, String eventType, String subject) throws Exception {
        JsonNode envelope = mapper.readTree(json);
        Path schemaPath = Path.of("../../contracts/schemas/events/" + eventType + ".schema.json");
        assertTrue(Files.isRegularFile(schemaPath), "Missing contract schema " + schemaPath.toAbsolutePath());
        JsonNode schema = mapper.readTree(Files.readString(schemaPath));
        for (JsonNode required : schema.get("required")) {
            assertTrue(envelope.has(required.asString()), "Missing envelope field " + required.asString());
        }
        assertEquals(eventType, envelope.get("eventType").asString());
        assertEquals(subject, envelope.get("schemaSubject").asString());
        assertEquals(1, envelope.get("eventVersion").asInt());
        assertEquals("notification-service", envelope.get("producer").asString());
        JsonNode payload = envelope.get("payload");
        for (JsonNode required : schema.get("properties").get("payload").get("required")) {
            assertTrue(payload.has(required.asString()), "Missing payload field " + required.asString());
        }
    }
}
```

### File 36.24: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationConsumerIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationConsumerIntegrationTests.java`

Full application-repository-relative path: `services/notification-service/src/test/java/com/example/ecommerce/notification/NotificationConsumerIntegrationTests.java`

Status: `UPDATED` — Disables retry scheduling property with other scheduling flags to prevent shared scheduler/consumer conflict; existing consumer test unchanged.

```java
package com.example.ecommerce.notification;

import com.example.ecommerce.notification.consumer.NotificationEventConsumer;
import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.apache.kafka.common.serialization.StringSerializer;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.UUID;
import java.util.concurrent.TimeUnit;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = {"ecommerce.notification.consumer.scheduling-enabled=false", "ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.notifications.retry.scheduling-enabled=false"})
class NotificationConsumerIntegrationTests {
    private static final String KAFKA_IMAGE =
            "apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f";
    private static final int KAFKA_PORT = 19092;

    private static final class KafkaContainer extends GenericContainer<KafkaContainer> {
        KafkaContainer() {
            super(DockerImageName.parse(KAFKA_IMAGE));
            addExposedPort(9092);
            withEnv(Map.ofEntries(
                    Map.entry("KAFKA_NODE_ID", "1"),
                    Map.entry("KAFKA_PROCESS_ROLES", "broker,controller"),
                    Map.entry("KAFKA_CONTROLLER_QUORUM_VOTERS", "1@localhost:9093"),
                    Map.entry("KAFKA_LISTENERS", "PLAINTEXT://:9092,CONTROLLER://:9093"),
                    Map.entry("KAFKA_ADVERTISED_LISTENERS", "PLAINTEXT://localhost:" + KAFKA_PORT),
                    Map.entry("KAFKA_CONTROLLER_LISTENER_NAMES", "CONTROLLER"),
                    Map.entry("KAFKA_INTER_BROKER_LISTENER_NAME", "PLAINTEXT"),
                    Map.entry("KAFKA_LISTENER_SECURITY_PROTOCOL_MAP", "CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT"),
                    Map.entry("KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR", "1"),
                    Map.entry("KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR", "1"),
                    Map.entry("KAFKA_TRANSACTION_STATE_LOG_MIN_ISR", "1"),
                    Map.entry("KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS", "0"),
                    Map.entry("KAFKA_AUTO_CREATE_TOPICS_ENABLE", "true")));
            withCreateContainerCmdModifier(cmd -> cmd.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIpAndPort("127.0.0.1", KAFKA_PORT),
                            ExposedPort.tcp(9092))));
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(90)));
        }
    }

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final KafkaContainer KAFKA = new KafkaContainer();

    static {
        POSTGRES.start();
        KAFKA.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.notification.consumer.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.notification.consumer.group-id", () -> "notification-consumer-test");
        registry.add("ecommerce.notification.consumer.poll-interval-ms", () -> "1000");
        registry.add("ecommerce.notification.consumer.initial-delay-ms", () -> "1000");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        POSTGRES.close();
    }

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    NotificationEventConsumer consumer;

    @Autowired
    ObjectMapper objectMapper;

    private String envelope(UUID eventId, Instant occurredAt) {
        Object payload = objectMapper.readTree("""
                {"orderId":"ord_consumer_1","paymentId":"pay_consumer_1","customerRef":"cust_synthetic_001","status":"CONFIRMED","confirmedAt":"2026-12-16T10:00:00Z"}
                """);
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", "orders.order.confirmed.v1");
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", occurredAt.toString());
        envelope.put("producer", "order-service");
        envelope.put("aggregateType", "Order");
        envelope.put("aggregateId", "ord_consumer_1");
        envelope.put("correlationId", "corr-consumer-1");
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", "ecom.orders.v1-orders.order.confirmed.v1-value");
        envelope.put("payload", payload);
        return objectMapper.writeValueAsString(envelope);
    }

    @Test
    void consumesRealKafkaEventsIdempotentlyAndDeadLettersPoisonRecord() throws Exception {
        UUID eventId = UUID.randomUUID();
        Instant occurredAt = Instant.parse("2026-12-16T10:00:00Z");
        String valid = envelope(eventId, occurredAt);
        send("ecom.orders.v1", "ord_consumer_1", valid);
        send("ecom.orders.v1", "ord_consumer_1", valid);
        send("ecom.orders.v1", "bad-key", "{not-json");

        int consumed = 0;
        int ingested = 0;
        int duplicates = 0;
        int deadLettered = 0;
        long deadline = System.nanoTime() + Duration.ofSeconds(45).toNanos();
        while (consumed < 3 && System.nanoTime() < deadline) {
            NotificationEventConsumer.PollResult result = consumer.pollOnce(Duration.ofMillis(500));
            consumed += result.recordsConsumed();
            ingested += result.ingested();
            duplicates += result.duplicates();
            deadLettered += result.deadLettered();
        }
        assertEquals(3, consumed);
        assertEquals(1, ingested);
        assertEquals(1, duplicates);
        assertEquals(1, deadLettered);

        Map<String, Object> attempt = jdbcTemplate.queryForMap(
                "SELECT event_id, status, template_ref, target_ref, attempts FROM notification_attempts WHERE event_id = ?",
                eventId.toString());
        assertEquals("SENT", attempt.get("status"));
        assertEquals("ORDER_CONFIRMED", attempt.get("template_ref"));
        assertEquals("cust_synthetic_001", attempt.get("target_ref"));
        assertEquals(1, ((Number) attempt.get("attempts")).intValue());
        Integer attempts = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM notification_attempts WHERE event_id = ?", Integer.class, eventId.toString());
        assertEquals(1, attempts);
        Integer outbox = jdbcTemplate.queryForObject(
                "SELECT COUNT(*) FROM outbox WHERE event_type = 'notifications.notification.sent.v1'", Integer.class);
        assertEquals(1, outbox);

        ConsumerRecord<String, String> dlq = awaitRecord("ecom.notification.dlq.v1", "{not-json");
        assertNotNull(dlq.headers().lastHeader("dlq-error"));
        String error = new String(dlq.headers().lastHeader("dlq-error").value(), StandardCharsets.UTF_8);
        assertTrue(error.contains("IllegalArgumentException"), error);

        NotificationEventConsumer.PollResult after = consumer.pollOnce(Duration.ofMillis(500));
        assertEquals(0, after.recordsConsumed());
    }

    private static void send(String topic, String key, String value) throws Exception {
        Properties config = new Properties();
        config.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.ACKS_CONFIG, "all");
        try (KafkaProducer<String, String> producer = new KafkaProducer<>(config)) {
            producer.send(new ProducerRecord<>(topic, key, value)).get(20, TimeUnit.SECONDS);
        }
    }

    private static ConsumerRecord<String, String> awaitRecord(String topic, String expectedValue) {
        Properties config = new Properties();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ConsumerConfig.GROUP_ID_CONFIG, "dlq-check-" + UUID.randomUUID());
        config.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest");
        config.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, "false");
        config.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        config.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        try (KafkaConsumer<String, String> consumer = new KafkaConsumer<>(config)) {
            consumer.subscribe(List.of(topic));
            long deadline = System.nanoTime() + Duration.ofSeconds(30).toNanos();
            while (System.nanoTime() < deadline) {
                ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(500));
                for (ConsumerRecord<String, String> record : records) {
                    if (expectedValue.equals(record.value())) {
                        return record;
                    }
                }
            }
        }
        throw new AssertionError("No record with expected payload found on topic " + topic);
    }
}
```

### File 36.25: `04_APPLICATION/ecommerce-platform/services/notification-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/notification-service/gradle.lockfile`

Full application-repository-relative path: `services/notification-service/gradle.lockfile`

Status: `REFERENCE CHECK` — No new dependency; validated by --write-locks clean build.

```text
# This is a Gradle generated file for dependency locking.
# Manual edits can break the build and are not advised.
# This file is expected to be part of source control.
# To regenerate this file, run: ./gradlew :dependencies --write-locks
at.yawk.lz4:lz4-java:1.11.2=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
biz.aQute.bnd:biz.aQute.bnd.annotation:7.1.0=compileClasspath,testCompileClasspath
ch.qos.logback:logback-classic:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
ch.qos.logback:logback-core:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson.core:jackson-annotations:2.21=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml:classmate:1.8.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-api:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport-zerodep:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.luben:zstd-jni:1.5.7-17=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.google.code.findbugs:jsr305:3.0.2=checkstyle
com.google.errorprone:error_prone_annotations:2.38.0=compileClasspath,testCompileClasspath
com.google.errorprone:error_prone_annotations:2.52.0=checkstyle
com.google.guava:failureaccess:1.0.3=checkstyle
com.google.guava:guava:33.8.0-jre=checkstyle
com.google.guava:listenablefuture:9999.0-empty-to-avoid-conflict-with-guava=checkstyle
com.google.j2objc:j2objc-annotations:3.1=checkstyle
com.jayway.jsonpath:json-path:3.0.0=testCompileClasspath,testRuntimeClasspath
com.nimbusds:nimbus-jose-jwt:10.9.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.puppycrawl.tools:checkstyle:14.5.0=checkstyle
com.vaadin.external.google:android-json:0.0.20131108.vaadin1=testCompileClasspath,testRuntimeClasspath
com.zaxxer:HikariCP:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
commons-beanutils:commons-beanutils:1.11.0=checkstyle
commons-codec:commons-codec:1.22.1=testCompileClasspath,testRuntimeClasspath
commons-collections:commons-collections:3.2.2=checkstyle
commons-io:commons-io:2.20.0=testCompileClasspath,testRuntimeClasspath
commons-logging:commons-logging:1.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
info.picocli:picocli:4.7.7=checkstyle
io.micrometer:micrometer-commons:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-core:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-jakarta9:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-observation:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.activation:jakarta.activation-api:2.1.4=testCompileClasspath,testRuntimeClasspath
jakarta.annotation:jakarta.annotation-api:3.0.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.validation:jakarta.validation-api:3.1.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.xml.bind:jakarta.xml.bind-api:4.0.5=testCompileClasspath,testRuntimeClasspath
net.bytebuddy:byte-buddy-agent:1.18.17=testCompileClasspath,testRuntimeClasspath
net.bytebuddy:byte-buddy:1.18.17=testCompileClasspath,testRuntimeClasspath
net.java.dev.jna:jna:5.18.1=testCompileClasspath,testRuntimeClasspath
net.minidev:accessors-smart:2.6.1=testCompileClasspath,testRuntimeClasspath
net.minidev:json-smart:2.6.1=testCompileClasspath,testRuntimeClasspath
net.sf.saxon:Saxon-HE:13.1=checkstyle
org.antlr:antlr4-runtime:4.13.2=checkstyle
org.apache.commons:commons-compress:1.28.0=testCompileClasspath,testRuntimeClasspath
org.apache.commons:commons-lang3:3.21.0=testCompileClasspath,testRuntimeClasspath
org.apache.kafka:kafka-clients:4.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-api:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-to-slf4j:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-core:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-el:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-websocket:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apiguardian:apiguardian-api:1.1.2=testCompileClasspath
org.assertj:assertj-core:3.27.7=testCompileClasspath,testRuntimeClasspath
org.awaitility:awaitility:4.3.0=testCompileClasspath,testRuntimeClasspath
org.checkerframework:checker-qual:3.55.1=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.flywaydb:flyway-core:13.14.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.flywaydb:flyway-database-cockroachdb:13.14.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.flywaydb:flyway-database-postgresql:13.14.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.hamcrest:hamcrest:3.0=testCompileClasspath,testRuntimeClasspath
org.hdrhistogram:HdrHistogram:2.2.2=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.hibernate.validator:hibernate-validator:9.1.6.Final=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.jacoco:org.jacoco.agent:0.8.16=jacocoAgent,jacocoAnt
org.jacoco:org.jacoco.ant:0.8.16=jacocoAnt
org.jacoco:org.jacoco.core:0.8.16=jacocoAnt
org.jacoco:org.jacoco.report:0.8.16=jacocoAnt
org.javassist:javassist:3.28.0-GA=checkstyle
org.jboss.logging:jboss-logging:3.6.3.Final=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.jetbrains:annotations:17.0.0=testCompileClasspath,testRuntimeClasspath
org.jspecify:jspecify:1.0.1=checkstyle,compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter-api:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter-engine:6.1.3=testRuntimeClasspath
org.junit.jupiter:junit-jupiter-params:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.platform:junit-platform-commons:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.platform:junit-platform-engine:6.1.3=testRuntimeClasspath
org.junit.platform:junit-platform-launcher:6.1.3=testRuntimeClasspath
org.junit:junit-bom:6.1.3=testCompileClasspath,testRuntimeClasspath
org.mockito:mockito-core:5.24.0=testCompileClasspath,testRuntimeClasspath
org.mockito:mockito-junit-jupiter:5.24.0=testCompileClasspath,testRuntimeClasspath
org.objenesis:objenesis:3.3=testRuntimeClasspath
org.opentest4j:opentest4j:1.3.0=testCompileClasspath,testRuntimeClasspath
org.osgi:org.osgi.annotation.bundle:2.0.0=compileClasspath,testCompileClasspath
org.osgi:org.osgi.annotation.versioning:1.1.2=compileClasspath,testCompileClasspath
org.osgi:org.osgi.resource:1.0.0=compileClasspath,testCompileClasspath
org.osgi:org.osgi.service.serviceloader:1.0.0=compileClasspath,testCompileClasspath
org.ow2.asm:asm-commons:9.11.1=jacocoAnt
org.ow2.asm:asm-tree:9.11.1=jacocoAnt
org.ow2.asm:asm:9.11.1=jacocoAnt,testCompileClasspath,testRuntimeClasspath
org.postgresql:postgresql:42.7.15=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.reflections:reflections:0.10.2=checkstyle
org.rnorth.duct-tape:duct-tape:1.0.8=testCompileClasspath,testRuntimeClasspath
org.skyscreamer:jsonassert:1.5.3=testCompileClasspath,testRuntimeClasspath
org.slf4j:jul-to-slf4j:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-api:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-simple:2.0.20=checkstyle
org.springframework.boot:spring-boot-actuator-autoconfigure:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-autoconfigure:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-dependencies:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-flyway:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-health:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-http-converter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-jdbc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-observation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-persistence:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-security-oauth2-resource-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-security:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-servlet:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-sql:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-flyway:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-jdbc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-logging:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-security-oauth2-resource-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-security:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-test:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-tomcat-runtime:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-tomcat:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-validation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-webmvc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-test-autoconfigure:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-test:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-tomcat:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-transaction:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-validation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-web-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-webmvc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-config:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-core:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-crypto:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-core:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-jose:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-resource-server:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-web:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-aop:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-beans:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-context:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-core:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-expression:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-jdbc:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-test:7.1.0=testCompileClasspath,testRuntimeClasspath
org.springframework:spring-tx:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-web:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-webmvc:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-bom:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-database-commons:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-jdbc:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-postgresql:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers:2.0.5=testCompileClasspath,testRuntimeClasspath
org.xerial.snappy:snappy-java:1.1.10.7=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.xmlresolver:xmlresolver:6.1.0=checkstyle
org.xmlunit:xmlunit-core:2.14.0=testCompileClasspath,testRuntimeClasspath
org.yaml:snakeyaml:2.7=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-core:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-databind:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson:jackson-bom:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
empty=annotationProcessor,developmentOnly,testAndDevelopmentOnly,testAnnotationProcessor
```

---

## Production impact, choices, pros/cons and warnings

| Choice | Situation | Pros | Cons / production impact |
|---|---|---|---|
| Delivery port + mode router (`NotificationDelivery`, router, SandboxEmailDelivery) | Need provider adapter without breaking existing synthetic behavior/tests | Provider swappable behind port; synthetic default preserves old tests; sandbox mode ready for local provider receipt flow; no raw email in events | Real external email/SES/HTTP adapter still not implemented (honest limitation); provider credentials/TLS/rate limits/retries/approval future; mode switch env must be reviewed |
| Retry worker `FOR UPDATE SKIP LOCKED` per-row transaction + attempts/next_attempt_at | Temporary delivery failures should retry safely across instances | Multi-instance safe; bounded attempts; backoff; no duplicate success outbox; DLQ metadata for alerts | Retrying `bounce-*` deterministic failures wastes attempts unless classified; permanent vs transient failure classification should be added when real provider adapter arrives; holding row lock during delivery call could block if slow external provider—future adapter should keep delivery fast/async; current local adapter immediate |
| DEAD_LETTERED status + `notification_dlq` table | Exhausted retries should not loop forever | Explicit terminal state + DLQ row reason/attempts; observable; no repeated retries | New enum status in API/domain; consumers/dashboards must handle DEAD_LETTERED; DLQ replay tool not built yet (future ops runbook); retention/archival needed |
| Signed receipt webhook (`X-Notification-Signature` t/v1 HMAC + timestamp tolerance) | Provider delivery receipts need authenticity/replay protection | Public route without JWT but HMAC+timestamp+constant-time compare; dedup by provider/event_id; idempotent status reconciliation; emits outbox on transition; PII-safe | Real provider signature header/algorithm differs; adapter mapping required per provider; receipt secret rotation/dual secret/Vault future slice 43; timestamp clock skew/alerts needed; endpoint needs HTTPS/WAF/rate limit in Terraform slices 46/65 |
| Receipt transaction dedup + lock | Duplicate/late/concurrent receipts possible | Dedup row + locked attempt update atomic; duplicate ignored; outbox event atomic on state change | If duplicate insert succeeded but later processing fails transaction rolls back (good retry). If webhook response lost provider retries; dedup handles; unknown notification returns 404 after rollback leaving no dedup row (future maybe store poison/quarantine) |
| Retry scheduling conditional test property | Existing tests share Spring scheduler; multiple @Scheduled methods conflict | Tests deterministic/no background retry/consumer clashes | Must remember to disable retry scheduling in tests with other scheduling configs; production default true; deployment must verify env true |
| Receipt endpoint public route | Provider cannot send JWT; needs signature boundary | Clear public boundary in OpenAPI/validator; permits only receipt path; read API JWT scopes unchanged | Public route must be protected with WAF/rate limiting/IP allowlist/HTTPS; never use local default receipt secret; monitor invalid-signature spikes |

### Warnings — what NOT to implement wrongly

1. **Do not skip signature/timestamp validation on receipt webhook.** Invalid/stale/future/tampered request must 401; use constant-time compare; never accept unsigned receipts.
2. **Do not use local synthetic `NOTIFICATION_RECEIPT_SECRET` default in deployed environments.** Use vault/secret manager and rotation in slice 43; log no secrets.
3. **Do not log/send raw email, phone or contact PII** in receipt responses/events/logs; response only provider/eventId/notificationId/status; test checks no `@example.invalid`.
4. **Do not retry permanent bounces forever.** Current `bounce-*` test fails until maxAttempts then DEAD_LETTERED; real provider adapter should classify transient vs permanent errors and maybe skip retries for permanent bounced; document/implement with provider adapter.
5. **Do not mark notification SENT before delivery or receipt actually confirms.** Receipt `DELIVERED` sets SENT; `BOUNCED` sets FAILED PROVIDER_BOUNCED; retry success sets SENT only after delivery returns delivered.
6. **Do not commit receipt dedup row without processing**; `@Transactional` rolls back dedup insert on processing failure so provider retry can work. Do not return 200 ACCEPTED if transaction fails.
7. **Do not auto-retry DEAD_LETTERED attempts** without operator/DLQ replay action; query filters only status FAILED/attempts<maxAttempts.
8. **Do not run multiple Kafka consumer/retry/outbox schedulers in same Spring test context without disabling non-tested scheduling properties**; scheduler thread can share KafkaConsumer and cause ConcurrentModificationException; test properties solve this.
9. **Do not emit duplicate outbox events on duplicate/late receipts or retry success repeats;** outbox inserted only on status transition success/receipt change; duplicate event returns DUPLICATE_IGNORED.
10. **Do not expose raw provider receipt payload/PII in logs;** current code parses eventId/notificationId/status only and stores dedup metadata.
11. **Do not claim real email provider adapter/webhooks are implemented here.** Sandbox adapter is deterministic local port proof; external provider/SES/SMTP integration requires approved future numbered slice with credentials/network tests.
12. **Do not skip receipt endpoint HTTPS/WAF/IP allowlist/rate-limit in production Terraform.** Code signature boundary is necessary but not sufficient network hardening.

## Validation commands and actual evidence

```bash
cd "$APP_ROOT"
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
cd services/notification-service
./gradlew --no-daemon --console=plain --write-locks clean build
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/verify-contracts.sh
./scripts/build-all.sh
```

Actual results (final combined root build after 34–36):
```text
./scripts/verify-contracts.sh  OK: 8 OpenAPI 3.1 contracts, 21 JSON schemas, 8 AsyncAPI channels/subjects validated
./scripts/build-all.sh         ROOT_RC=0
  notification-service BUILD SUCCESSFUL (8 tests):
    NotificationConsumerIntegrationTests > consumesRealKafkaEventsIdempotentlyAndDeadLettersPoisonRecord() PASSED
    NotificationOutboxRelayIntegrationTests > relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() PASSED
    NotificationRetryReceiptIntegrationTests > retrySchedulerBackoffDeadLetterAndSignedReceiptReconciliationWork() PASSED
    NotificationServiceIntegrationTests > failuresAndUnsupportedEventsAreHandledWithoutLeakingEmail() PASSED
    NotificationServiceIntegrationTests > confirmedOrderSendsNotificationIsIdempotentAndQueryWorks() PASSED
    NotificationServiceIntegrationTests > validationCursorErrorsNoWriteEndpointAndHealthContractsWork() PASSED
    NotificationServiceIntegrationTests > securityEnforcesJwtAudienceScopeAndKeepsNotificationReadOnlyBoundary() PASSED
    NotificationStatusTest > statusSuccessFlagIsExplicit() PASSED
  audit-service BUILD SUCCESSFUL (6 tests incl. archive)
  invoice-service BUILD SUCCESSFUL (8 tests incl. list/ownership)
  all other services regression PASSED
```
ECJ:
```text
ECJ_invoice_RC=0 warnings=0 errors=0
ECJ_audit_RC=0 warnings=0 errors=0
ECJ_notification_RC=0 warnings=0 errors=0
```
No `@SuppressWarnings`; Gradle `-Xlint:all -Werror` + Checkstyle maxWarnings=0 passed.

What new integration test proves with real PostgreSQL 18.7:
- Retry success: seeded FAILED attempt (customer `cust_synthetic_001`, attempts=1, due) -> worker sets SENT attempts=2 sent_at, writes one `notifications.notification.sent.v1` outbox; second cycle processes 0.
- Retry DLQ: seeded FAILED attempt (customer `cust_synthetic_bounce`, attempts=2, due) -> retry bounce fails → `DEAD_LETTERED` attempts=3, `notification_dlq` row.
- Receipt: seeded SENT attempt `ntf_receipt_1`; signed `BOUNCED` receipt with current timestamp -> 200 ACCEPTED, status FAILED `PROVIDER_BOUNCED`, one outbox failed event, response contains no raw email; duplicate same event -> 200 DUPLICATE_IGNORED and still one outbox; stale timestamp -> 401 `INVALID_NOTIFICATION_SIGNATURE`; bad signature -> 401; unknown notification -> 404.
- Scheduling disabled in consumer/service/outbox tests prevented shared scheduler/KafkaConsumer multi-thread conflict (honest fix, same as reference 27).

### Honest validation history/corrections

- First notification build failed Checkstyle unused imports in NotificationReceiptService/test and integration test failed due SQL placeholder/argument mismatch in seed helper; also existing NotificationConsumerIntegrationTests hit `ConcurrentModificationException` because retry scheduling config enabled scheduler in that context even with consumer/outbox scheduling disabled. Fixed imports, seed SQL, added retry scheduling disabled property; rebuilt all 8 tests passed.
- External real email/SES/SMTP provider adapter and real provider webhook specifics remain future approved slice; deterministic local sandbox adapter/receipts tested only locally; no fake provider/cloud claim.
- No files removed; no cloud credentials/resources; no new dependency beyond existing; lockfile verified unchanged.

## Next flow

Reference `36` complete. Next reference-creation/apply flow is **`37-ANALYTICS-SERVICE_FLINK_PROJECTION_JOBS_SLICE_FULL_REFERENCE.md`**, then `38`–`65` in strict canonical order.
