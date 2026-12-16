# 32 — Payment Service Provider Sandbox Adapter and Webhook Reconciliation Full Reference

> **Reference order:** 32 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/32-PAYMENT-SERVICE_PROVIDER_SANDBOX_ADAPTER_AND_WEBHOOK_RECONCILIATION_FULL_REFERENCE.md`
> **Service/scope:** `payment-service` provider ACL sandbox adapter + provider-specific webhook verification + business reconciliation
> **Slice:** Adds deterministic local sandbox provider adapter behind existing `PaymentProvider` ACL (no card data), primary provider router (`synthetic`/`sandbox`), sandbox timestamp/replay/signature rules (`X-Provider-Timestamp` + `t=...,v1=...` HMAC), transactional payment business reconciliation beyond dedup (`AUTHORIZED -> CAPTURED/FAILED`, outbox events, mismatch 409), reconciliation outcome persistence, env/secret-store-ready config, OpenAPI update and real PostgreSQL/Keycloak integration tests.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `31-INVENTORY-SERVICE_RESERVATION_EXPIRY_WORKER_SLICE_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `33-INVOICE-SERVICE_STORAGE_EVENT_CONSUMER_AND_MALWARE_SCAN_SLICE_FULL_REFERENCE.md`

## Start here — real-life analogy, why it matters, and numbered visual map (reference 32)

**Analogy in plain words:** The cashier can switch between a toy card reader (synthetic) and a sandbox card terminal (sandbox API-key adapter) behind one counter plug (PaymentProvider port). Provider receipts have different wax-seal rules. If receipt says one amount/order but ledger says another, cashier raises a mismatch ticket (409).

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| One counter plug, two card readers | **PaymentProviderRouter + SandboxPaymentProvider adapter** | Keeps provider-specific API details behind ACL/port and selectable mode. | Provider SDK leaks into domain code. |
| Provider-specific receipt seal | **WebhookVerifier provider rules (timestamp tolerance, HMAC, header format)** | Verifies authentic provider callbacks and rejects stale/replayed ones. | Forged/replayed webhook changes payment. |
| Receipt vs ledger check | **WebhookReconciliationService transactional reconcile + outbox** | Matches provider event to payment state/amount/order before update. | Mismatch silently corrupts payment state. |
| Mismatch ticket | **409 response + reconciliation_outcome persistence** | Stops bad update and records why for investigation. | Money discrepancies lost. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply provider config/router/Sandbox adapter/webhook verifier/reconciliation/migration/tests. | Adds sandbox provider ACL and safer reconciliation. | Build passes; V2 migration applies. |
| 2 | Run payment sandbox webhook/reconciliation test with real PostgreSQL/Keycloak. | Proves provider-specific signature rules, dedup, mismatch 409, transactional outbox/state. | Payment tests PASSED including new sandbox test. |
| 3 | Run root build/test. | Confirms no regression in synthetic behavior. | All services succeed. |
| 4 | Do not claim real Stripe/network provider integration yet; see 32A. | Keeps scope honest. | Read 32A for approved real-sandbox recipe. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/payment-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Payment service selects provider by mode (synthetic/sandbox)"]:::step
    S2["2. Authorize/capture/refund through provider port"]:::data
    S3["3. Webhook signature/timestamp verified per provider"]:::security
    S4["4. Reconcile amount/order/state transactionally; mismatch 409"]:::warn
    S5["5. Tests with real Postgres/Keycloak/sandbox adapter prove outcomes"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** local deterministic `SandboxPaymentProvider` adapter behind `PaymentProvider` ACL, `PaymentProviderRouter @Primary` for `synthetic`/`sandbox`, timestamp/signature/replay verification, `WebhookReconciliationService` business reconciliation + outbox events + `webhook_events.reconciliation_outcome`, 409 mismatch handling, config env secrets/tolerance, contract update, real integration tests.
- **OPTIONAL COMPARISON LAB:** real third-party provider sandbox HTTP network call and real provider credentials/accounts are **not** executed/claimed here; external sandbox requires human account/credentials/budget approval and should be added as an approved provider adapter implementation in a later numbered slice (or replace local adapter implementation without changing ACL contract). Real Stripe/Adyen/etc. SDKs not added.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** putting raw card numbers/CVV/PCI data in requests/events/logs, skipping webhook signature/timestamp validation, logging sandbox API secrets, auto-refunding captured payments on webhook mismatch, trusting webhook payload without provider/event/amount binding.
- **Removed files:** None.

## Behavior

- `provider=synthetic`: existing behavior preserved exactly (raw payload HMAC-SHA256 in `X-Provider-Signature`, `X-Provider-Timestamp` optional/ignored); existing tests/contracts unchanged.
- `provider=sandbox`:
  - `tok_sandbox_declined` → deterministic declined decision `SANDBOX_DECLINED`; `tok_sandbox_unavailable` → `SANDBOX_UNAVAILABLE`; normal token → approved with `sbx_<random>` reference; capture/refund validate `sbx_` reference; API key must be nonblank (env/secret-store ready).
  - Webhook requires `X-Provider-Timestamp` unix seconds within configured tolerance (default 300s) and `X-Provider-Signature: t=<ts>,v1=<hmac_sha256(secret, ts + "." + payload)>`; timestamp must match signature `t=`, signature constant-time compare; stale/future/tampered/missing → 401 `INVALID_WEBHOOK_SIGNATURE`.
  - Dedup insert by `(provider,event_id)`; duplicate returns `DUPLICATE_IGNORED` without re-reconcile.
  - New event calls transactional reconciliation:
    - validates payload JSON object, payload `eventId` matches header if present, required `type`, `providerReference`, `orderId`, `amountMinor`, `currency`.
    - loads payment `FOR UPDATE` by `(provider, providerReference)`; mismatch of order/amount/currency or missing reference → 409 `RECONCILIATION_CONFLICT` and transaction rolls back webhook insert.
    - `payment.captured`: `AUTHORIZED -> CAPTURED` (version+1, updatedAt now, outbox `payments.payment.captured.v1`), `CAPTURED` → idempotent `ALREADY_CAPTURED`, other states → 409 conflict; outcome `CAPTURE_APPLIED` stored on webhook row.
    - `payment.failed`: `AUTHORIZED -> FAILED` with reasonCode from payload/default `SANDBOX_FAILED`, outbox `payments.payment.failed.v1`; `FAILED` idempotent `ALREADY_FAILED`; other states 409; outcome `FAILED_APPLIED`.
    - unknown event type accepted and stored outcome `IGNORED_EVENT_TYPE` without payment mutation.
- No raw card data accepted/stored; only synthetic tokens/provider references cross provider ACL.

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
├── contracts/openapi/payment-service.openapi.yaml              # UPDATED: timestamp header/reconciliation docs
└── services/payment-service/
    ├── gradle.lockfile                                        # REFERENCE CHECK
    └── src/
        ├── main/resources/application.yml                     # UPDATED: provider sandbox config
        ├── main/resources/db/migration/V2__add_webhook_reconciliation_outcome.sql # NEW
        └── main/java/com/example/ecommerce/payment/
            ├── api/PaymentController.java                     # UPDATED: X-Provider-Timestamp
            ├── api/ProblemDetailsExceptionHandler.java         # UPDATED: 409 reconciliation
            ├── config/PaymentProviderConfig.java              # NEW
            ├── config/PaymentProviderProperties.java          # NEW
            ├── domain/PaymentReconciliationException.java     # NEW
            ├── provider/SandboxPaymentProvider.java           # NEW
            ├── provider/PaymentProviderRouter.java            # NEW
            ├── repository/PaymentRepository.java              # UPDATED
            ├── repository/JdbcPaymentRepository.java          # UPDATED
            ├── repository/WebhookRepository.java              # UPDATED
            ├── service/WebhookReconciliationService.java      # NEW
            ├── service/WebhookService.java                    # UPDATED
            └── web/WebhookVerifier.java                       # UPDATED
        └── test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java # UPDATED
```

## File-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/contracts/openapi/payment-service.openapi.yaml` | UPDATED | Documents provider webhook timestamp header and sandbox timestamp/signature/replay rules while preserving synthetic signature compatibility. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/db/migration/V2__add_webhook_reconciliation_outcome.sql` | NEW | Adds reconciliation_outcome column to webhook_events to persist business reconciliation result beyond dedup. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/PaymentProviderProperties.java` | NEW | Typed `ecommerce.payments.provider` config: sandbox API key/secret from env/secret source, webhook tolerance seconds. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/PaymentProviderConfig.java` | NEW | Enables PaymentProviderProperties binding. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/SandboxPaymentProvider.java` | NEW | Deterministic local sandbox adapter behind PaymentProvider ACL with sbx_ references, sandbox decline/unavailable tokens, API key presence check, no card data. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/PaymentProviderRouter.java` | NEW | Primary ACL router dispatching synthetic/sandbox provider codes to adapters; rejects unsupported provider. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentReconciliationException.java` | NEW | Conflict exception for webhook reconciliation mismatch/state conflict mapped to 409 RECONCILIATION_CONFLICT. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/WebhookVerifier.java` | UPDATED | Provider-specific verification: synthetic raw payload HMAC preserved; sandbox requires timestamp within tolerance and signature t=<ts>,v1=HMAC(secret, ts+"."+payload) constant-time compare. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookReconciliationService.java` | NEW | Transactional business reconciliation for sandbox events: validates eventId binding, providerReference/order/amount/currency; AUTHORIZED->CAPTURED/FAILED with outbox event; idempotent already states; mismatch -> PaymentReconciliationException. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookService.java` | UPDATED | Supports synthetic/sandbox providers, verifies timestamp/signature, dedups insert, invokes reconciliation, records outcome; duplicate returns DUPLICATE_IGNORED without re-reconciling. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/PaymentRepository.java` | UPDATED | Adds findByProviderReferenceForUpdate for locked reconciliation lookup. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/JdbcPaymentRepository.java` | UPDATED | Implements providerReference FOR UPDATE query. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/WebhookRepository.java` | UPDATED | Adds markReconciliationOutcome update. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/PaymentController.java` | UPDATED | Accepts optional X-Provider-Timestamp on webhook route and passes to service. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/ProblemDetailsExceptionHandler.java` | UPDATED | Maps PaymentReconciliationException to HTTP 409 RECONCILIATION_CONFLICT. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application.yml` | UPDATED | Adds provider sandbox env secrets/tolerance config under ecommerce.payments.provider. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java` | UPDATED | Adds sandbox provider/webhook test with real Postgres+Keycloak: timestamp/replay/tamper 401, captured/failed reconciliation, duplicate ignored, mismatch 409 rollback, sandbox decline; existing synthetic tests unchanged. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradle.lockfile` | REFERENCE CHECK | No new dependencies; validated with --write-locks clean build. |

## Complete file contents (copy-paste full files)

### File 32.1: `04_APPLICATION/ecommerce-platform/contracts/openapi/payment-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/payment-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/payment-service.openapi.yaml`

Status: `UPDATED` — Documents provider webhook timestamp header and sandbox timestamp/signature/replay rules while preserving synthetic signature compatibility.

```yaml
openapi: 3.1.0
info:
  title: Payment Service API
  version: 1.0.0
  description: API contract for Payment Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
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
  /v1/payments/authorize:
    post:
      operationId: authorizePayment
      summary: authorizePayment
      responses:
        '201':
          description: Payment
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/PaymentResponse'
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
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - payments.write
      parameters:
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/AuthorizePaymentRequest'
  /v1/payments/{paymentId}/capture:
    post:
      operationId: capturePayment
      summary: capturePayment
      responses:
        '200':
          description: Payment
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/PaymentResponse'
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
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - payments.write
      parameters:
      - name: paymentId
        in: path
        required: true
        schema:
          type: string
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
  /v1/payments/{paymentId}/refund:
    post:
      operationId: refundPayment
      summary: refundPayment
      responses:
        '200':
          description: Payment
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/PaymentResponse'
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
        '404':
          description: RFC 9457 error 404
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
        '409':
          description: RFC 9457 error 409
          content:
            application/problem+json:
              schema:
                $ref: '#/components/schemas/ProblemDetail'
      security:
      - oauth2:
        - payments.write
      parameters:
      - name: paymentId
        in: path
        required: true
        schema:
          type: string
      - name: Idempotency-Key
        in: header
        required: true
        description: Required idempotency key
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/RefundPaymentRequest'
  /v1/payments/{paymentId}:
    get:
      operationId: getPayment
      summary: getPayment
      responses:
        '200':
          description: Payment
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/PaymentResponse'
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
        - payments.read
      parameters:
      - name: paymentId
        in: path
        required: true
        schema:
          type: string
  /v1/payments/webhooks/{provider}:
    post:
      operationId: paymentWebhook
      summary: paymentWebhook
      responses:
        '200':
          description: Webhook result
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/WebhookResponse'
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
        description: Provider event id
        schema:
          type: string
      - name: X-Provider-Signature
        in: header
        required: true
        description: HMAC-SHA256 hex signature
        schema:
          type: string
      - name: X-Provider-Timestamp
        in: header
        required: false
        description: Unix seconds timestamp required for sandbox provider signature and replay window check
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              type: string
              description: Raw signed provider payload
      description: Public provider webhook boundary. Synthetic provider uses raw payload HMAC-SHA256 in X-Provider-Signature. Sandbox provider requires X-Provider-Timestamp within tolerance and X-Provider-Signature format t=<timestamp>,v1=<HMAC-SHA256(secret, timestamp+"."+payload)>; stale/future timestamps rejected 401; event_id dedup and payment reconciliation apply.
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            payments.write: payments.write
            payments.read: payments.read
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            payments.write: payments.write
            payments.read: payments.read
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
    AuthorizePaymentRequest:
      type: object
      required:
      - orderId
      - amountMinor
      - currency
      - provider
      - paymentMethodToken
      properties:
        orderId:
          type: string
        amountMinor:
          type: integer
          minimum: 1
        currency:
          type: string
          pattern: ^[A-Z]{3}$
        provider:
          type: string
        paymentMethodToken:
          type: string
        capture:
          type: boolean
    RefundPaymentRequest:
      type: object
      required:
      - amountMinor
      - reason
      properties:
        amountMinor:
          type: integer
          minimum: 1
        reason:
          type: string
    PaymentResponse:
      type: object
      required:
      - paymentId
      - orderId
      - status
      - provider
      - amountMinor
      - refundedAmountMinor
      - currency
      - createdAt
      - updatedAt
      - version
      properties:
        paymentId:
          type: string
        orderId:
          type: string
        status:
          type: string
        provider:
          type: string
        providerReference:
          type:
          - string
          - 'null'
        amountMinor:
          type: integer
        refundedAmountMinor:
          type: integer
        currency:
          type: string
        failureReason:
          type:
          - string
          - 'null'
        correlationId:
          type: string
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
        version:
          type: integer
    WebhookResponse:
      type: object
      required:
      - status
      - provider
      - eventId
      properties:
        status:
          type: string
          enum:
          - ACCEPTED
          - DUPLICATE_IGNORED
        provider:
          type: string
        eventId:
          type: string
```

### File 32.2: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/db/migration/V2__add_webhook_reconciliation_outcome.sql`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/db/migration/V2__add_webhook_reconciliation_outcome.sql`

Full application-repository-relative path: `services/payment-service/src/main/resources/db/migration/V2__add_webhook_reconciliation_outcome.sql`

Status: `NEW` — Adds reconciliation_outcome column to webhook_events to persist business reconciliation result beyond dedup.

```sql
-- Records the business reconciliation outcome for each accepted webhook event,
-- beyond simple provider+event_id deduplication.
ALTER TABLE webhook_events ADD COLUMN reconciliation_outcome VARCHAR(64);
```

### File 32.3: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/PaymentProviderProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/PaymentProviderProperties.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/config/PaymentProviderProperties.java`

Status: `NEW` — Typed `ecommerce.payments.provider` config: sandbox API key/secret from env/secret source, webhook tolerance seconds.

```java
package com.example.ecommerce.payment.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.payments.provider")
public class PaymentProviderProperties {
    // Local synthetic sandbox credentials; production injects from secret manager/Vault (slice 43).
    private String sandboxApiKey = "local-sandbox-api-key";
    private String sandboxWebhookSecret = "local-sandbox-webhook-secret";
    // Reject webhook timestamps outside this window to prevent replay of old signed payloads.
    private long webhookToleranceSeconds = 300L;

    public String getSandboxApiKey() { return sandboxApiKey; }
    public void setSandboxApiKey(String sandboxApiKey) { this.sandboxApiKey = sandboxApiKey; }
    public String getSandboxWebhookSecret() { return sandboxWebhookSecret; }
    public void setSandboxWebhookSecret(String sandboxWebhookSecret) { this.sandboxWebhookSecret = sandboxWebhookSecret; }
    public long getWebhookToleranceSeconds() { return webhookToleranceSeconds; }
    public void setWebhookToleranceSeconds(long webhookToleranceSeconds) { this.webhookToleranceSeconds = webhookToleranceSeconds; }
}
```

### File 32.4: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/PaymentProviderConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/PaymentProviderConfig.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/config/PaymentProviderConfig.java`

Status: `NEW` — Enables PaymentProviderProperties binding.

```java
package com.example.ecommerce.payment.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(PaymentProviderProperties.class)
public class PaymentProviderConfig {
}
```

### File 32.5: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/SandboxPaymentProvider.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/SandboxPaymentProvider.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/provider/SandboxPaymentProvider.java`

Status: `NEW` — Deterministic local sandbox adapter behind PaymentProvider ACL with sbx_ references, sandbox decline/unavailable tokens, API key presence check, no card data.

```java
package com.example.ecommerce.payment.provider;

import com.example.ecommerce.payment.config.PaymentProviderProperties;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import java.util.UUID;

/**
 * Local deterministic sandbox adapter behind PaymentProvider ACL. No card data is accepted or
 * stored; only a synthetic token and provider reference cross the boundary. A real sandbox HTTP
 * adapter can replace this implementation when a provider sandbox account is approved.
 */
@Component
public class SandboxPaymentProvider implements PaymentProvider {
    public static final String PROVIDER = "sandbox";

    private final PaymentProviderProperties properties;

    public SandboxPaymentProvider(PaymentProviderProperties properties) {
        if (!StringUtils.hasText(properties.getSandboxApiKey())) {
            throw new IllegalStateException("ecommerce.payments.provider.sandbox-api-key must not be blank");
        }
        this.properties = properties;
    }

    @Override
    public ProviderDecision authorize(String provider, String paymentMethodToken, long amountMinor, String currency) {
        requireSandbox(provider);
        requireSandboxKey();
        if (paymentMethodToken.startsWith("tok_sandbox_declined")) {
            return new ProviderDecision(false, null, "SANDBOX_DECLINED");
        }
        if (paymentMethodToken.startsWith("tok_sandbox_unavailable")) {
            return new ProviderDecision(false, null, "SANDBOX_UNAVAILABLE");
        }
        return new ProviderDecision(true, "sbx_" + UUID.randomUUID().toString().replace("-", ""), null);
    }

    @Override
    public ProviderDecision capture(String provider, String providerReference) {
        requireSandbox(provider);
        requireSandboxKey();
        if (providerReference == null || !providerReference.startsWith("sbx_")) {
            return new ProviderDecision(false, providerReference, "INVALID_SANDBOX_REFERENCE");
        }
        return new ProviderDecision(true, providerReference, null);
    }

    @Override
    public ProviderDecision refund(String provider, String providerReference, long amountMinor) {
        requireSandbox(provider);
        requireSandboxKey();
        if (providerReference == null || !providerReference.startsWith("sbx_")) {
            return new ProviderDecision(false, providerReference, "INVALID_SANDBOX_REFERENCE");
        }
        return new ProviderDecision(true, "sbxref_" + UUID.randomUUID().toString().replace("-", ""), null);
    }

    private void requireSandbox(String provider) {
        if (!PROVIDER.equals(provider)) {
            throw new IllegalArgumentException("Unsupported sandbox provider: " + provider);
        }
    }

    private void requireSandboxKey() {
        if (!StringUtils.hasText(properties.getSandboxApiKey())) {
            throw new IllegalStateException("Sandbox provider API key is not configured");
        }
    }
}
```

### File 32.6: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/PaymentProviderRouter.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/provider/PaymentProviderRouter.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/provider/PaymentProviderRouter.java`

Status: `NEW` — Primary ACL router dispatching synthetic/sandbox provider codes to adapters; rejects unsupported provider.

```java
package com.example.ecommerce.payment.provider;

import org.springframework.context.annotation.Primary;
import org.springframework.stereotype.Component;

/**
 * ACL router selecting the provider adapter by normalized provider code. Business services never
 * receive card data; only tokenized references and provider decisions cross this boundary.
 */
@Primary
@Component
public class PaymentProviderRouter implements PaymentProvider {
    private final SyntheticPaymentProvider synthetic;
    private final SandboxPaymentProvider sandbox;

    public PaymentProviderRouter(
            SyntheticPaymentProvider synthetic,
            SandboxPaymentProvider sandbox) {
        this.synthetic = synthetic;
        this.sandbox = sandbox;
    }

    @Override
    public ProviderDecision authorize(String provider, String paymentMethodToken, long amountMinor, String currency) {
        if ("synthetic".equals(provider)) {
            return synthetic.authorize(provider, paymentMethodToken, amountMinor, currency);
        }
        if (SandboxPaymentProvider.PROVIDER.equals(provider)) {
            return sandbox.authorize(provider, paymentMethodToken, amountMinor, currency);
        }
        throw new IllegalArgumentException("Unsupported payment provider: " + provider);
    }

    @Override
    public ProviderDecision capture(String provider, String providerReference) {
        if ("synthetic".equals(provider)) {
            return synthetic.capture(provider, providerReference);
        }
        if (SandboxPaymentProvider.PROVIDER.equals(provider)) {
            return sandbox.capture(provider, providerReference);
        }
        throw new IllegalArgumentException("Unsupported payment provider: " + provider);
    }

    @Override
    public ProviderDecision refund(String provider, String providerReference, long amountMinor) {
        if ("synthetic".equals(provider)) {
            return synthetic.refund(provider, providerReference, amountMinor);
        }
        if (SandboxPaymentProvider.PROVIDER.equals(provider)) {
            return sandbox.refund(provider, providerReference, amountMinor);
        }
        throw new IllegalArgumentException("Unsupported payment provider: " + provider);
    }
}
```

### File 32.7: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentReconciliationException.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentReconciliationException.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/domain/PaymentReconciliationException.java`

Status: `NEW` — Conflict exception for webhook reconciliation mismatch/state conflict mapped to 409 RECONCILIATION_CONFLICT.

```java
package com.example.ecommerce.payment.domain;

public class PaymentReconciliationException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public PaymentReconciliationException(String message) {
        super(message);
    }
}
```

### File 32.8: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/WebhookVerifier.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/WebhookVerifier.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/web/WebhookVerifier.java`

Status: `UPDATED` — Provider-specific verification: synthetic raw payload HMAC preserved; sandbox requires timestamp within tolerance and signature t=<ts>,v1=HMAC(secret, ts+"."+payload) constant-time compare.

```java
package com.example.ecommerce.payment.web;

import com.example.ecommerce.payment.config.PaymentProviderProperties;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.MessageDigest;
import java.time.Instant;

@Component
public class WebhookVerifier {
    private final String syntheticSecret;
    private final PaymentProviderProperties providerProperties;

    public WebhookVerifier(
            @Value("${ecommerce.payments.webhook-secret}") String syntheticSecret,
            PaymentProviderProperties providerProperties) {
        if (!StringUtils.hasText(syntheticSecret)) {
            throw new IllegalStateException("ecommerce.payments.webhook-secret must not be blank");
        }
        this.syntheticSecret = syntheticSecret;
        this.providerProperties = providerProperties;
    }

    public boolean verify(String provider, String payload, String providedSignature, String timestamp) {
        if (!StringUtils.hasText(providedSignature)) {
            return false;
        }
        if ("synthetic".equals(provider)) {
            // Backward-compatible synthetic signature: raw payload HMAC-SHA256 hex.
            return constantTimeEquals(hmacSha256Hex(syntheticSecret, payload), providedSignature);
        }
        if ("sandbox".equals(provider)) {
            return verifySandbox(payload, providedSignature, timestamp);
        }
        return false;
    }

    private boolean verifySandbox(String payload, String providedSignature, String timestamp) {
        if (!StringUtils.hasText(timestamp) || !StringUtils.hasText(providerProperties.getSandboxWebhookSecret())) {
            return false;
        }
        long timestampSeconds;
        try {
            timestampSeconds = Long.parseLong(timestamp.trim());
        } catch (NumberFormatException ex) {
            return false;
        }
        long now = Instant.now().getEpochSecond();
        long tolerance = providerProperties.getWebhookToleranceSeconds();
        if (Math.abs(now - timestampSeconds) > tolerance) {
            return false;
        }
        // Sandbox signature header format: t=<unix-seconds>,v1=<hex hmac(secret, timestamp + "." + payload)>
        String[] parts = providedSignature.trim().split(",");
        String signedTimestamp = null;
        String v1 = null;
        for (String part : parts) {
            String[] pair = part.trim().split("=", 2);
            if (pair.length == 2 && "t".equals(pair[0])) {
                signedTimestamp = pair[1];
            } else if (pair.length == 2 && "v1".equals(pair[0])) {
                v1 = pair[1];
            }
        }
        if (signedTimestamp == null || v1 == null || !signedTimestamp.equals(timestamp.trim())) {
            return false;
        }
        String expected = hmacSha256Hex(providerProperties.getSandboxWebhookSecret(),
                signedTimestamp + "." + payload);
        return constantTimeEquals(expected, v1);
    }

    private static boolean constantTimeEquals(String expected, String provided) {
        return MessageDigest.isEqual(
                expected.getBytes(StandardCharsets.UTF_8),
                provided.trim().toLowerCase().getBytes(StandardCharsets.UTF_8));
    }

    private static String hmacSha256Hex(String secret, String value) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
            byte[] raw = mac.doFinal(value.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(raw.length * 2);
            for (byte valueByte : raw) {
                hex.append(String.format("%02x", valueByte));
            }
            return hex.toString();
        } catch (GeneralSecurityException ex) {
            throw new IllegalStateException("HMAC-SHA256 is not available", ex);
        }
    }
}
```

### File 32.9: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookReconciliationService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookReconciliationService.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookReconciliationService.java`

Status: `NEW` — Transactional business reconciliation for sandbox events: validates eventId binding, providerReference/order/amount/currency; AUTHORIZED->CAPTURED/FAILED with outbox event; idempotent already states; mismatch -> PaymentReconciliationException.

```java
package com.example.ecommerce.payment.service;

import com.example.ecommerce.payment.domain.PaymentReconciliationException;
import com.example.ecommerce.payment.domain.PaymentStatus;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.outbox.PaymentEventFactory;
import com.example.ecommerce.payment.repository.PaymentRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.List;

@Service
public class WebhookReconciliationService {
    private final PaymentRepository paymentRepository;
    private final PaymentEventFactory eventFactory;
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public WebhookReconciliationService(
            PaymentRepository paymentRepository,
            PaymentEventFactory eventFactory,
            ObjectMapper objectMapper,
            Clock clock) {
        this.paymentRepository = paymentRepository;
        this.eventFactory = eventFactory;
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    /**
     * Applies provider webhook business meaning beyond simple dedup: validates payment/order/amount/
     * currency/providerReference binding and reconciles AUTHORIZED payments to CAPTURED/FAILED.
     * Synthetic provider events are intentionally not reconciled here (existing synthetic contract).
     */
    @Transactional
    public String reconcile(String provider, String eventId, String payload) {
        if (!"sandbox".equals(provider)) {
            return "NOT_APPLICABLE";
        }
        JsonNode node;
        try {
            node = objectMapper.readTree(payload);
        } catch (RuntimeException ex) {
            throw new IllegalArgumentException("Sandbox webhook payload is not valid JSON", ex);
        }
        if (node == null || !node.isObject()) {
            throw new IllegalArgumentException("Sandbox webhook payload must be a JSON object");
        }
        String payloadEventId = node.path("eventId").asString("");
        if (!payloadEventId.isBlank() && !payloadEventId.equals(eventId)) {
            throw new IllegalArgumentException("Webhook eventId header does not match payload eventId");
        }
        String type = node.path("type").asString("");
        if (type.isBlank()) {
            throw new IllegalArgumentException("Webhook payload type is required");
        }
        if (!"payment.captured".equals(type) && !"payment.failed".equals(type)) {
            return "IGNORED_EVENT_TYPE";
        }
        String providerReference = node.path("providerReference").asString("");
        String orderId = node.path("orderId").asString("");
        String currency = node.path("currency").asString("");
        JsonNode amountNode = node.path("amountMinor");
        if (providerReference.isBlank() || orderId.isBlank() || currency.isBlank()
                || !amountNode.isNumber()) {
            throw new IllegalArgumentException(
                    "Webhook payload requires providerReference, orderId, amountMinor and currency");
        }
        long amountMinor = amountNode.asLong();
        PaymentTransaction payment = paymentRepository
                .findByProviderReferenceForUpdate(provider, providerReference)
                .orElseThrow(() -> new PaymentReconciliationException(
                        "No payment matches providerReference " + providerReference));
        if (!payment.orderId().equals(orderId)
                || payment.amountMinor() != amountMinor
                || !payment.currency().equals(currency)) {
            throw new PaymentReconciliationException(
                    "Webhook payment reference/order/amount/currency does not match stored payment "
                            + payment.id());
        }
        Instant now = clock.instant();
        if ("payment.captured".equals(type)) {
            if (payment.status() == PaymentStatus.CAPTURED) {
                return "ALREADY_CAPTURED";
            }
            if (payment.status() != PaymentStatus.AUTHORIZED) {
                throw new PaymentReconciliationException(
                        "Cannot reconcile captured event for payment " + payment.id()
                                + " in state " + payment.status());
            }
            PaymentTransaction captured = new PaymentTransaction(
                    payment.id(), payment.orderId(), payment.idempotencyKey(), payment.requestHash(),
                    payment.provider(), payment.providerReference(), payment.amountMinor(),
                    payment.refundedAmountMinor(), payment.currency(), PaymentStatus.CAPTURED, null,
                    payment.correlationId(), payment.createdAt(), now, payment.version() + 1);
            paymentRepository.update(captured, List.of(eventFactory.captured(captured)));
            return "CAPTURE_APPLIED";
        }
        if (payment.status() == PaymentStatus.FAILED) {
            return "ALREADY_FAILED";
        }
        if (payment.status() != PaymentStatus.AUTHORIZED) {
            throw new PaymentReconciliationException(
                    "Cannot reconcile failed event for payment " + payment.id()
                            + " in state " + payment.status());
        }
        String reasonCode = node.path("reasonCode").asString("");
        if (reasonCode.isBlank()) {
            reasonCode = "SANDBOX_FAILED";
        }
        PaymentTransaction failed = new PaymentTransaction(
                payment.id(), payment.orderId(), payment.idempotencyKey(), payment.requestHash(),
                payment.provider(), payment.providerReference(), payment.amountMinor(),
                payment.refundedAmountMinor(), payment.currency(), PaymentStatus.FAILED, reasonCode,
                payment.correlationId(), payment.createdAt(), now, payment.version() + 1);
        paymentRepository.update(failed, List.of(eventFactory.failed(failed)));
        return "FAILED_APPLIED";
    }
}
```

### File 32.10: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookService.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/service/WebhookService.java`

Status: `UPDATED` — Supports synthetic/sandbox providers, verifies timestamp/signature, dedups insert, invokes reconciliation, records outcome; duplicate returns DUPLICATE_IGNORED without re-reconciling.

```java
package com.example.ecommerce.payment.service;

import com.example.ecommerce.payment.api.WebhookResponse;
import com.example.ecommerce.payment.domain.InvalidWebhookSignatureException;
import com.example.ecommerce.payment.repository.WebhookRepository;
import com.example.ecommerce.payment.web.WebhookVerifier;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;

@Service
public class WebhookService {
    private final WebhookVerifier verifier;
    private final WebhookRepository repository;
    private final WebhookReconciliationService reconciliationService;
    private final Clock clock;

    public WebhookService(
            WebhookVerifier verifier,
            WebhookRepository repository,
            WebhookReconciliationService reconciliationService,
            Clock clock) {
        this.verifier = verifier;
        this.repository = repository;
        this.reconciliationService = reconciliationService;
        this.clock = clock;
    }

    @Transactional
    public WebhookResponse handle(
            String provider, String eventId, String signature, String timestamp, String payload) {
        if (!"synthetic".equals(provider) && !"sandbox".equals(provider)) {
            throw new IllegalArgumentException("Unsupported webhook provider: " + provider);
        }
        if (!StringUtils.hasText(eventId)) {
            throw new IllegalArgumentException("X-Provider-Event-Id must not be blank");
        }
        if (!verifier.verify(provider, payload, signature, timestamp)) {
            throw new InvalidWebhookSignatureException();
        }
        Instant now = clock.instant();
        boolean inserted = repository.insertIfAbsent(
                provider, eventId.trim(), sha256(payload), now);
        if (!inserted) {
            return new WebhookResponse("DUPLICATE_IGNORED", provider, eventId.trim());
        }
        String outcome = reconciliationService.reconcile(provider, eventId.trim(), payload);
        repository.markReconciliationOutcome(provider, eventId.trim(), outcome);
        return new WebhookResponse("ACCEPTED", provider, eventId.trim());
    }

    private static String sha256(String value) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(value.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte b : digest) {
                hex.append(String.format("%02x", b));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
```

### File 32.11: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/PaymentRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/PaymentRepository.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/repository/PaymentRepository.java`

Status: `UPDATED` — Adds findByProviderReferenceForUpdate for locked reconciliation lookup.

```java
package com.example.ecommerce.payment.repository;

import com.example.ecommerce.payment.domain.PaymentRefund;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.outbox.OutboxEvent;

import java.util.List;
import java.util.Optional;

public interface PaymentRepository {
    Optional<PaymentTransaction> findById(String paymentId);

    Optional<PaymentTransaction> findByIdForUpdate(String paymentId);

    Optional<PaymentTransaction> findByProviderReferenceForUpdate(String provider, String providerReference);

    Optional<PaymentTransaction> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey);

    Optional<PaymentRefund> findRefundByIdempotencyKey(String idempotencyKey);

    void insert(PaymentTransaction payment, List<OutboxEvent> events);

    void update(PaymentTransaction payment, List<OutboxEvent> events);

    void insertRefund(PaymentRefund refund, PaymentTransaction payment, OutboxEvent event);
}
```

### File 32.12: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/JdbcPaymentRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/JdbcPaymentRepository.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/repository/JdbcPaymentRepository.java`

Status: `UPDATED` — Implements providerReference FOR UPDATE query.

```java
package com.example.ecommerce.payment.repository;

import com.example.ecommerce.payment.domain.PaymentRefund;
import com.example.ecommerce.payment.domain.PaymentStatus;
import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;

@Repository
public class JdbcPaymentRepository implements PaymentRepository {
    private static final String PAYMENT_COLUMNS = """
            id, order_id, idempotency_key, request_hash, provider, provider_reference,
            amount_minor, refunded_amount_minor, currency, status, failure_reason,
            correlation_id, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcPaymentRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<PaymentTransaction> findById(String paymentId) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS + " FROM payment_transactions WHERE id = ?", paymentId);
    }

    @Override
    public Optional<PaymentTransaction> findByIdForUpdate(String paymentId) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS
                + " FROM payment_transactions WHERE id = ? FOR UPDATE", paymentId);
    }

    @Override
    public Optional<PaymentTransaction> findByProviderReferenceForUpdate(
            String provider, String providerReference) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS
                + " FROM payment_transactions WHERE provider = ? AND provider_reference = ? FOR UPDATE",
                provider, providerReference);
    }

    @Override
    public Optional<PaymentTransaction> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey) {
        return queryPayment("SELECT " + PAYMENT_COLUMNS
                + " FROM payment_transactions WHERE order_id = ? AND idempotency_key = ?",
                orderId, idempotencyKey);
    }

    @Override
    public Optional<PaymentRefund> findRefundByIdempotencyKey(String idempotencyKey) {
        List<PaymentRefund> refunds = jdbcTemplate.query("""
                        SELECT id, payment_id, amount_minor, reason, idempotency_key, request_hash,
                               provider_refund_reference, correlation_id, created_at
                        FROM payment_refunds WHERE idempotency_key = ?
                        """,
                (rs, rowNum) -> new PaymentRefund(
                        rs.getString("id"),
                        rs.getString("payment_id"),
                        rs.getLong("amount_minor"),
                        rs.getString("reason"),
                        rs.getString("idempotency_key"),
                        rs.getString("request_hash"),
                        rs.getString("provider_refund_reference"),
                        rs.getString("correlation_id"),
                        toInstant(rs.getObject("created_at", OffsetDateTime.class))),
                idempotencyKey);
        return refunds.stream().findFirst();
    }

    @Override
    public void insert(PaymentTransaction payment, List<OutboxEvent> events) {
        OffsetDateTime now = toOffsetDateTime(payment.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO payment_transactions (
                            id, order_id, idempotency_key, request_hash, provider, provider_reference,
                            amount_minor, refunded_amount_minor, currency, status, failure_reason,
                            correlation_id, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                payment.id(), payment.orderId(), payment.idempotencyKey(), payment.requestHash(),
                payment.provider(), payment.providerReference(), payment.amountMinor(),
                payment.refundedAmountMinor(), payment.currency(), payment.status().name(),
                payment.failureReason(), payment.correlationId(), now,
                toOffsetDateTime(payment.updatedAt()), payment.version());
        insertOutboxEvents(events);
    }

    @Override
    public void update(PaymentTransaction payment, List<OutboxEvent> events) {
        int rows = jdbcTemplate.update("""
                        UPDATE payment_transactions
                        SET provider_reference = ?, refunded_amount_minor = ?, status = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                payment.providerReference(), payment.refundedAmountMinor(), payment.status().name(),
                payment.failureReason(), toOffsetDateTime(payment.updatedAt()), payment.version(),
                payment.id(), payment.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for payment " + payment.id());
        }
        insertOutboxEvents(events);
    }

    @Override
    public void insertRefund(PaymentRefund refund, PaymentTransaction payment, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO payment_refunds (
                            id, payment_id, amount_minor, reason, idempotency_key, request_hash,
                            provider_refund_reference, correlation_id, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                refund.id(), refund.paymentId(), refund.amountMinor(), refund.reason(),
                refund.idempotencyKey(), refund.requestHash(), refund.providerRefundReference(),
                refund.correlationId(), toOffsetDateTime(refund.createdAt()));
        update(payment, List.of(event));
    }

    private Optional<PaymentTransaction> queryPayment(String sql, Object... args) {
        List<PaymentTransaction> payments = jdbcTemplate.query(sql,
                (rs, rowNum) -> mapPayment(rs), args);
        return payments.stream().findFirst();
    }

    private static PaymentTransaction mapPayment(ResultSet rs) throws SQLException {
        return new PaymentTransaction(
                rs.getString("id"),
                rs.getString("order_id"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("provider"),
                rs.getString("provider_reference"),
                rs.getLong("amount_minor"),
                rs.getLong("refunded_amount_minor"),
                rs.getString("currency"),
                PaymentStatus.valueOf(rs.getString("status")),
                rs.getString("failure_reason"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private void insertOutboxEvents(List<OutboxEvent> events) {
        for (OutboxEvent event : events) {
            jdbcTemplate.update("""
                            INSERT INTO outbox (
                                id, event_id, event_type, aggregate_id, payload, headers, created_at
                            ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                            """,
                    event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                    event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
        }
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

### File 32.13: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/WebhookRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/repository/WebhookRepository.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/repository/WebhookRepository.java`

Status: `UPDATED` — Adds markReconciliationOutcome update.

```java
package com.example.ecommerce.payment.repository;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;

@Repository
public class WebhookRepository {
    private final JdbcTemplate jdbcTemplate;

    public WebhookRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public boolean insertIfAbsent(String provider, String eventId, String payloadHash, Instant receivedAt) {
        int rows = jdbcTemplate.update("""
                        INSERT INTO webhook_events (provider, event_id, payload_hash, received_at)
                        VALUES (?, ?, ?, ?)
                        ON CONFLICT (provider, event_id) DO NOTHING
                        """,
                provider, eventId, payloadHash,
                OffsetDateTime.ofInstant(receivedAt, ZoneOffset.UTC));
        return rows == 1;
    }

    public void markReconciliationOutcome(String provider, String eventId, String outcome) {
        jdbcTemplate.update("""
                        UPDATE webhook_events
                        SET reconciliation_outcome = ?
                        WHERE provider = ? AND event_id = ?
                        """,
                outcome, provider, eventId);
    }
}
```

### File 32.14: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/PaymentController.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/PaymentController.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/api/PaymentController.java`

Status: `UPDATED` — Accepts optional X-Provider-Timestamp on webhook route and passes to service.

```java
package com.example.ecommerce.payment.api;

import com.example.ecommerce.payment.domain.PaymentTransaction;
import com.example.ecommerce.payment.service.PaymentService;
import com.example.ecommerce.payment.service.WebhookService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/payments")
public class PaymentController {
    private final PaymentService paymentService;
    private final WebhookService webhookService;

    public PaymentController(PaymentService paymentService, WebhookService webhookService) {
        this.paymentService = paymentService;
        this.webhookService = webhookService;
    }

    @PostMapping("/authorize")
    @ResponseStatus(HttpStatus.CREATED)
    public PaymentResponse authorize(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody AuthorizePaymentRequest request) {
        PaymentTransaction payment = paymentService.authorize(idempotencyKey, request);
        return PaymentResponse.from(payment);
    }

    @PostMapping("/{paymentId}/capture")
    public PaymentResponse capture(
            @PathVariable("paymentId") String paymentId,
            @RequestHeader("Idempotency-Key") String idempotencyKey) {
        return PaymentResponse.from(paymentService.capture(paymentId, idempotencyKey));
    }

    @PostMapping("/{paymentId}/refund")
    public PaymentResponse refund(
            @PathVariable("paymentId") String paymentId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody RefundPaymentRequest request) {
        return PaymentResponse.from(paymentService.refund(paymentId, idempotencyKey, request));
    }

    @GetMapping("/{paymentId}")
    public PaymentResponse getPayment(@PathVariable("paymentId") String paymentId) {
        return PaymentResponse.from(paymentService.getPayment(paymentId));
    }

    @PostMapping("/webhooks/{provider}")
    public WebhookResponse webhook(
            @PathVariable("provider") String provider,
            @RequestHeader("X-Provider-Event-Id") String eventId,
            @RequestHeader("X-Provider-Signature") String signature,
            @RequestHeader(value = "X-Provider-Timestamp", required = false) String timestamp,
            @RequestBody String payload) {
        return webhookService.handle(provider, eventId, signature, timestamp, payload);
    }
}
```

### File 32.15: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/ProblemDetailsExceptionHandler.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/api/ProblemDetailsExceptionHandler.java`

Full application-repository-relative path: `services/payment-service/src/main/java/com/example/ecommerce/payment/api/ProblemDetailsExceptionHandler.java`

Status: `UPDATED` — Maps PaymentReconciliationException to HTTP 409 RECONCILIATION_CONFLICT.

```java
package com.example.ecommerce.payment.api;

import com.example.ecommerce.payment.domain.IdempotencyConflictException;
import com.example.ecommerce.payment.domain.InvalidWebhookSignatureException;
import com.example.ecommerce.payment.domain.PaymentNotFoundException;
import com.example.ecommerce.payment.domain.PaymentReconciliationException;
import com.example.ecommerce.payment.domain.PaymentStateConflictException;
import com.example.ecommerce.payment.web.CorrelationIdFilter;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingRequestHeaderException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.net.URI;
import java.util.List;
import java.util.Map;

@RestControllerAdvice
public class ProblemDetailsExceptionHandler {
    @ExceptionHandler(PaymentNotFoundException.class)
    ProblemDetail handleNotFound(PaymentNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Payment not found", "PAYMENT_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(PaymentStateConflictException.class)
    ProblemDetail handleStateConflict(PaymentStateConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Payment state conflict", "PAYMENT_STATE_CONFLICT",
                ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
                ex.getMessage(), request);
    }

    @ExceptionHandler(PaymentReconciliationException.class)
    ProblemDetail handleReconciliationConflict(PaymentReconciliationException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Payment reconciliation conflict", "RECONCILIATION_CONFLICT",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvalidWebhookSignatureException.class)
    ProblemDetail handleInvalidSignature(InvalidWebhookSignatureException ex, HttpServletRequest request) {
        return problem(HttpStatus.UNAUTHORIZED, "Invalid webhook signature", "INVALID_WEBHOOK_SIGNATURE",
                ex.getMessage(), request);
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

### File 32.16: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application.yml`

Full application-repository-relative path: `services/payment-service/src/main/resources/application.yml`

Status: `UPDATED` — Adds provider sandbox env secrets/tolerance config under ecommerce.payments.provider.

```yaml
spring:
  application:
    name: payment-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/payments}
    username: ${DB_USERNAME:payments}
    password: ${DB_PASSWORD:payments}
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
    name: payment-service
    description: Payments bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/payments-proof}
    audience: ${OAUTH_AUDIENCE:payment-service}
  payments:
    webhook-secret: ${PAYMENT_WEBHOOK_SECRET:local-synthetic-webhook-secret}
    provider:
      sandbox-api-key: ${PAYMENT_PROVIDER_SANDBOX_API_KEY:local-sandbox-api-key}
      sandbox-webhook-secret: ${PAYMENT_SANDBOX_WEBHOOK_SECRET:local-sandbox-webhook-secret}
      webhook-tolerance-seconds: ${PAYMENT_WEBHOOK_TOLERANCE_SECONDS:300}
  outbox:
    kafka:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_OUTBOX_CLIENT_ID:payment-service-outbox-relay}
      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}
      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}
      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}
      batch-size: ${OUTBOX_BATCH_SIZE:50}
      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}
```

### File 32.17: `04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

Full application-repository-relative path: `services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

Status: `UPDATED` — Adds sandbox provider/webhook test with real Postgres+Keycloak: timestamp/replay/tamper 401, captured/failed reconciliation, duplicate ignored, mismatch 409 rollback, sandbox decline; existing synthetic tests unchanged.

```java
package com.example.ecommerce.payment;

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
import org.springframework.test.context.TestPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.time.Instant;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
@TestPropertySource(properties = {
        "ecommerce.payments.webhook-secret=test-webhook-secret",
        "ecommerce.payments.provider.sandbox-api-key=test-sandbox-api-key",
        "ecommerce.payments.provider.sandbox-webhook-secret=test-sandbox-webhook-secret",
        "ecommerce.payments.provider.webhook-tolerance-seconds=300"})
class PaymentServiceIntegrationTests {
    private static final String WEBHOOK_SECRET = "test-webhook-secret";
    private static final String SANDBOX_WEBHOOK_SECRET = "test-sandbox-webhook-secret";
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "payments-proof";
    private static final String AUDIENCE = "payment-service";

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
    static String adminToken;
    static String readerToken;
    static String writerToken;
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
        createClientScope(adminAccessToken, "payments.read");
        createClientScope(adminAccessToken, "payments.write");
        createClient(adminAccessToken, AUDIENCE, true, List.of("payments.read", "payments.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "payment_admin", "admin-pass");
        createUser(adminAccessToken, "payment_reader", "reader-pass");
        createUser(adminAccessToken, "payment_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, "payment_admin", "admin-pass",
                "openid payments.read payments.write");
        readerToken = passwordToken(AUDIENCE, "payment_reader", "reader-pass", "openid payments.read");
        writerToken = passwordToken(AUDIENCE, "payment_writer", "writer-pass", "openid payments.write");
        wrongAudienceToken = passwordToken("other-client", "payment_admin", "admin-pass", "openid");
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
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void authorizeSaleCaptureRefundLifecycleAndIdempotencyWork() throws Exception {
        HttpResponse<String> sale = authorize("pay-idem-1", "corr-pay-1", """
                {"orderId":"ord_pay_1","amountMinor":2500,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(201, sale.statusCode(), sale.body());
        String paymentId = JsonPath.read(sale.body(), "$.paymentId");
        assertTrue(paymentId.startsWith("pay_"));
        assertEquals("CAPTURED", JsonPath.read(sale.body(), "$.status"));
        assertEquals(2500, ((Number) JsonPath.read(sale.body(), "$.amountMinor")).intValue());
        assertEquals(0, ((Number) JsonPath.read(sale.body(), "$.refundedAmountMinor")).intValue());
        assertEquals("USD", JsonPath.read(sale.body(), "$.currency"));
        assertTrue(JsonPath.read(sale.body(), "$.providerReference").toString().startsWith("prov_"));
        assertEquals("corr-pay-1", sale.headers().firstValue("X-Correlation-Id").orElse(null));

        assertEquals(2, outboxCount(paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.authorized.v1'
                """, Integer.class, paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));
        String authorizedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'payments.payment.authorized.v1'
                """, String.class, paymentId);
        assertTrue(authorizedPayload.contains("ord_pay_1"));
        assertTrue(authorizedPayload.contains("prov_"));

        HttpResponse<String> replay = authorize("pay-idem-1", "corr-pay-2", """
                {"orderId":"ord_pay_1","amountMinor":2500,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(paymentId, JsonPath.read(replay.body(), "$.paymentId"));
        assertEquals(2, outboxCount(paymentId));

        HttpResponse<String> conflict = authorize("pay-idem-1", "corr-pay-3", """
                {"orderId":"ord_pay_1","amountMinor":9999,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));

        HttpResponse<String> partialRefund = refund(paymentId, "ref-idem-1", "corr-ref-1",
                "{\"amountMinor\":1000,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(200, partialRefund.statusCode(), partialRefund.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(partialRefund.body(), "$.status"));
        assertEquals(1000, ((Number) JsonPath.read(partialRefund.body(), "$.refundedAmountMinor")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.refunded.v1'
                """, Integer.class, paymentId));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM payment_refunds WHERE payment_id = ?", Integer.class, paymentId));

        HttpResponse<String> refundReplay = refund(paymentId, "ref-idem-1", "corr-ref-2",
                "{\"amountMinor\":1000,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(200, refundReplay.statusCode(), refundReplay.body());
        assertEquals(1000, ((Number) JsonPath.read(refundReplay.body(), "$.refundedAmountMinor")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM payment_refunds WHERE payment_id = ?", Integer.class, paymentId));

        HttpResponse<String> refundConflict = refund(paymentId, "ref-idem-1", "corr-ref-3",
                "{\"amountMinor\":500,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(409, refundConflict.statusCode(), refundConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(refundConflict.body(), "$.code"));

        HttpResponse<String> fullRemainder = refund(paymentId, "ref-idem-2", "corr-ref-4",
                "{\"amountMinor\":1500,\"reason\":\"RETURN\"}");
        assertEquals(200, fullRemainder.statusCode(), fullRemainder.body());
        assertEquals("REFUNDED", JsonPath.read(fullRemainder.body(), "$.status"));
        assertEquals(2500, ((Number) JsonPath.read(fullRemainder.body(), "$.refundedAmountMinor")).intValue());

        HttpResponse<String> overRefund = refund(paymentId, "ref-idem-3", "corr-ref-5",
                "{\"amountMinor\":1,\"reason\":\"RETURN\"}");
        assertEquals(409, overRefund.statusCode(), overRefund.body());
        assertEquals("PAYMENT_STATE_CONFLICT", JsonPath.read(overRefund.body(), "$.code"));

        HttpResponse<String> fetched = get("/v1/payments/" + paymentId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("REFUNDED", JsonPath.read(fetched.body(), "$.status"));
    }

    @Test
    void declinedAuthorizationWritesFailedEventAndBlocksCapture() throws Exception {
        HttpResponse<String> declined = authorize("pay-idem-2", "corr-pay-declined", """
                {"orderId":"ord_pay_2","amountMinor":500,"currency":"EUR",
                 "provider":"synthetic","paymentMethodToken":"tok_declined_card"}
                """);
        assertEquals(201, declined.statusCode(), declined.body());
        String paymentId = JsonPath.read(declined.body(), "$.paymentId");
        assertEquals("FAILED", JsonPath.read(declined.body(), "$.status"));
        assertEquals("PROVIDER_DECLINED", JsonPath.read(declined.body(), "$.failureReason"));
        assertEquals(1, outboxCount(paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.failed.v1'
                """, Integer.class, paymentId));
        assertEquals(0, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));

        HttpResponse<String> capture = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-declined-1", "corr-cap-declined");
        assertEquals(409, capture.statusCode(), capture.body());
        assertEquals("PAYMENT_STATE_CONFLICT", JsonPath.read(capture.body(), "$.code"));
    }

    @Test
    void delayedCaptureTransitionsAuthorizedToCaptured() throws Exception {
        HttpResponse<String> authorized = authorize("pay-idem-3", "corr-pay-auth", """
                {"orderId":"ord_pay_3","amountMinor":1200,"currency":"GBP",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok","capture":false}
                """);
        assertEquals(201, authorized.statusCode(), authorized.body());
        String paymentId = JsonPath.read(authorized.body(), "$.paymentId");
        assertEquals("AUTHORIZED", JsonPath.read(authorized.body(), "$.status"));
        assertEquals(1, outboxCount(paymentId));

        HttpResponse<String> capture = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-delayed-1", "corr-cap-delayed-1");
        assertEquals(200, capture.statusCode(), capture.body());
        assertEquals("CAPTURED", JsonPath.read(capture.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(capture.body(), "$.version")).longValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));

        HttpResponse<String> captureReplay = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-delayed-2", "corr-cap-delayed-2");
        assertEquals(200, captureReplay.statusCode(), captureReplay.body());
        assertEquals("CAPTURED", JsonPath.read(captureReplay.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));
    }

    @Test
    void webhookSignatureVerificationAndDeduplicationWork() throws Exception {
        String payload = "{\"eventId\":\"evt_wh_1\",\"type\":\"payment.synthetic\"}";
        String signature = hmacSha256Hex(WEBHOOK_SECRET, payload);

        HttpResponse<String> accepted = webhook("synthetic", "evt_wh_1", signature, payload);
        assertEquals(200, accepted.statusCode(), accepted.body());
        assertEquals("ACCEPTED", JsonPath.read(accepted.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM webhook_events WHERE provider = 'synthetic' AND event_id = 'evt_wh_1'",
                Integer.class));

        HttpResponse<String> duplicate = webhook("synthetic", "evt_wh_1", signature, payload);
        assertEquals(200, duplicate.statusCode(), duplicate.body());
        assertEquals("DUPLICATE_IGNORED", JsonPath.read(duplicate.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM webhook_events WHERE provider = 'synthetic' AND event_id = 'evt_wh_1'",
                Integer.class));

        HttpResponse<String> badSignature = webhook("synthetic", "evt_wh_2", "deadbeef", payload);
        assertEquals(401, badSignature.statusCode(), badSignature.body());
        assertEquals("INVALID_WEBHOOK_SIGNATURE", JsonPath.read(badSignature.body(), "$.code"));

        HttpResponse<String> missingSignature = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/webhooks/synthetic"))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", "evt_wh_3")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build());
        assertEquals(400, missingSignature.statusCode(), missingSignature.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingSignature.body(), "$.code"));
    }

    @Test
    void sandboxProviderWebhookTimestampReplayAndBusinessReconciliationWork() throws Exception {
        HttpResponse<String> authorized = authorize("sandbox-pay-1", "corr-sbx-1", """
                {"orderId":"ord_sbx_1","amountMinor":2500,"currency":"USD",
                 "provider":"sandbox","paymentMethodToken":"tok_sandbox_ok","capture":false}
                """);
        assertEquals(201, authorized.statusCode(), authorized.body());
        assertEquals("AUTHORIZED", JsonPath.read(authorized.body(), "$.status"));
        String paymentId = JsonPath.read(authorized.body(), "$.paymentId");
        String providerReference = JsonPath.read(authorized.body(), "$.providerReference");
        assertTrue(providerReference.startsWith("sbx_"));

        long timestamp = Instant.now().getEpochSecond();
        String capturedPayload = """
                {"eventId":"evt_sbx_cap_1","type":"payment.captured","paymentId":"%s",
                 "orderId":"ord_sbx_1","amountMinor":2500,"currency":"USD",
                 "providerReference":"%s"}
                """.formatted(paymentId, providerReference).trim();
        String capturedSignature = "t=" + timestamp + ",v1="
                + hmacSha256Hex(SANDBOX_WEBHOOK_SECRET, timestamp + "." + capturedPayload);
        HttpResponse<String> captured = webhookWithTimestamp(
                "sandbox", "evt_sbx_cap_1", capturedSignature, Long.toString(timestamp), capturedPayload);
        assertEquals(200, captured.statusCode(), captured.body());
        assertEquals("ACCEPTED", JsonPath.read(captured.body(), "$.status"));
        assertEquals("CAPTURED", jdbcTemplate.queryForObject(
                "SELECT status FROM payment_transactions WHERE id = ?", String.class, paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));
        assertEquals("CAPTURE_APPLIED", jdbcTemplate.queryForObject("""
                SELECT reconciliation_outcome FROM webhook_events
                WHERE provider = 'sandbox' AND event_id = 'evt_sbx_cap_1'
                """, String.class));

        HttpResponse<String> duplicate = webhookWithTimestamp(
                "sandbox", "evt_sbx_cap_1", capturedSignature, Long.toString(timestamp), capturedPayload);
        assertEquals(200, duplicate.statusCode(), duplicate.body());
        assertEquals("DUPLICATE_IGNORED", JsonPath.read(duplicate.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));

        long staleTimestamp = timestamp - 1000;
        String stalePayload = capturedPayload.replace("evt_sbx_cap_1", "evt_sbx_stale");
        String staleSignature = "t=" + staleTimestamp + ",v1="
                + hmacSha256Hex(SANDBOX_WEBHOOK_SECRET, staleTimestamp + "." + stalePayload);
        HttpResponse<String> stale = webhookWithTimestamp(
                "sandbox", "evt_sbx_stale", staleSignature, Long.toString(staleTimestamp), stalePayload);
        assertEquals(401, stale.statusCode(), stale.body());
        assertEquals("INVALID_WEBHOOK_SIGNATURE", JsonPath.read(stale.body(), "$.code"));

        long futureTimestamp = timestamp + 1000;
        String futureSignature = "t=" + futureTimestamp + ",v1="
                + hmacSha256Hex(SANDBOX_WEBHOOK_SECRET, futureTimestamp + "." + stalePayload);
        HttpResponse<String> future = webhookWithTimestamp(
                "sandbox", "evt_sbx_future", futureSignature, Long.toString(futureTimestamp), stalePayload);
        assertEquals(401, future.statusCode(), future.body());

        String tamperedSignature = "t=" + (timestamp + 1) + ",v1="
                + hmacSha256Hex(SANDBOX_WEBHOOK_SECRET, timestamp + "." + capturedPayload);
        HttpResponse<String> tampered = webhookWithTimestamp(
                "sandbox", "evt_sbx_tampered", tamperedSignature, Long.toString(timestamp), capturedPayload);
        assertEquals(401, tampered.statusCode(), tampered.body());

        HttpResponse<String> failedAuthorized = authorize("sandbox-pay-2", "corr-sbx-2", """
                {"orderId":"ord_sbx_2","amountMinor":1800,"currency":"USD",
                 "provider":"sandbox","paymentMethodToken":"tok_sandbox_ok","capture":false}
                """);
        assertEquals(201, failedAuthorized.statusCode(), failedAuthorized.body());
        String payment2 = JsonPath.read(failedAuthorized.body(), "$.paymentId");
        String reference2 = JsonPath.read(failedAuthorized.body(), "$.providerReference");
        long ts2 = Instant.now().getEpochSecond();
        String failedPayload = """
                {"eventId":"evt_sbx_fail_1","type":"payment.failed","paymentId":"%s",
                 "orderId":"ord_sbx_2","amountMinor":1800,"currency":"USD",
                 "providerReference":"%s","reasonCode":"SANDBOX_DECLINED"}
                """.formatted(payment2, reference2).trim();
        String failedSignature = "t=" + ts2 + ",v1="
                + hmacSha256Hex(SANDBOX_WEBHOOK_SECRET, ts2 + "." + failedPayload);
        HttpResponse<String> failed = webhookWithTimestamp(
                "sandbox", "evt_sbx_fail_1", failedSignature, Long.toString(ts2), failedPayload);
        assertEquals(200, failed.statusCode(), failed.body());
        assertEquals("FAILED", jdbcTemplate.queryForObject(
                "SELECT status FROM payment_transactions WHERE id = ?", String.class, payment2));
        assertEquals("SANDBOX_DECLINED", jdbcTemplate.queryForObject(
                "SELECT failure_reason FROM payment_transactions WHERE id = ?", String.class, payment2));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.failed.v1'
                """, Integer.class, payment2));

        HttpResponse<String> mismatchAuthorized = authorize("sandbox-pay-3", "corr-sbx-3", """
                {"orderId":"ord_sbx_3","amountMinor":900,"currency":"USD",
                 "provider":"sandbox","paymentMethodToken":"tok_sandbox_ok","capture":false}
                """);
        assertEquals(201, mismatchAuthorized.statusCode(), mismatchAuthorized.body());
        String payment3 = JsonPath.read(mismatchAuthorized.body(), "$.paymentId");
        String reference3 = JsonPath.read(mismatchAuthorized.body(), "$.providerReference");
        long ts3 = Instant.now().getEpochSecond();
        String mismatchPayload = """
                {"eventId":"evt_sbx_mismatch","type":"payment.captured","paymentId":"%s",
                 "orderId":"ord_sbx_3","amountMinor":999,"currency":"USD",
                 "providerReference":"%s"}
                """.formatted(payment3, reference3).trim();
        String mismatchSignature = "t=" + ts3 + ",v1="
                + hmacSha256Hex(SANDBOX_WEBHOOK_SECRET, ts3 + "." + mismatchPayload);
        HttpResponse<String> mismatch = webhookWithTimestamp(
                "sandbox", "evt_sbx_mismatch", mismatchSignature, Long.toString(ts3), mismatchPayload);
        assertEquals(409, mismatch.statusCode(), mismatch.body());
        assertEquals("RECONCILIATION_CONFLICT", JsonPath.read(mismatch.body(), "$.code"));
        assertEquals("AUTHORIZED", jdbcTemplate.queryForObject(
                "SELECT status FROM payment_transactions WHERE id = ?", String.class, payment3));
        assertEquals(0, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM webhook_events WHERE provider = 'sandbox' AND event_id = 'evt_sbx_mismatch'
                """, Integer.class));

        HttpResponse<String> declined = authorize("sandbox-pay-4", "corr-sbx-4", """
                {"orderId":"ord_sbx_4","amountMinor":500,"currency":"USD",
                 "provider":"sandbox","paymentMethodToken":"tok_sandbox_declined"}
                """);
        assertEquals(201, declined.statusCode(), declined.body());
        assertEquals("FAILED", JsonPath.read(declined.body(), "$.status"));
        assertEquals("SANDBOX_DECLINED", JsonPath.read(declined.body(), "$.failureReason"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/authorize"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"orderId":"ord_x","amountMinor":100,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = authorize("pay-invalid-1", "corr-invalid", """
                {"orderId":"","amountMinor":0,"currency":"usd",
                 "provider":"synthetic","paymentMethodToken":"x"}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unsupportedProvider = authorize("pay-invalid-2", "corr-invalid-2", """
                {"orderId":"ord_pay_x","amountMinor":100,"currency":"USD",
                 "provider":"real-bank","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(400, unsupportedProvider.statusCode(), unsupportedProvider.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(unsupportedProvider.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/payments/pay_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("PAYMENT_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("payment-service"));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/pay_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/payments/pay_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/payments/pay_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> writerAuthorized = authorizeWithToken("pay-sec-w-1", "corr-sec-w-1",
                writerToken, """
                        {"orderId":"ord_sec_pay_1","amountMinor":1200,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok","capture":false}
                        """);
        assertEquals(201, writerAuthorized.statusCode(), writerAuthorized.body());
        String paymentId = JsonPath.read(writerAuthorized.body(), "$.paymentId");
        assertEquals("AUTHORIZED", JsonPath.read(writerAuthorized.body(), "$.status"));

        HttpResponse<String> writerCapture = postNoBodyWithToken(
                "/v1/payments/" + paymentId + "/capture", "cap-sec-w-1", writerToken, "corr-sec-cap-1");
        assertEquals(200, writerCapture.statusCode(), writerCapture.body());
        assertEquals("CAPTURED", JsonPath.read(writerCapture.body(), "$.status"));

        HttpResponse<String> writerRefund = refundWithToken(paymentId, "ref-sec-w-1", writerToken,
                "corr-sec-ref-1", "{\"amountMinor\":200,\"reason\":\"SECURITY_TEST\"}");
        assertEquals(200, writerRefund.statusCode(), writerRefund.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(writerRefund.body(), "$.status"));

        HttpResponse<String> writerGet = getWithToken("/v1/payments/" + paymentId, writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> readerGet = getWithToken("/v1/payments/" + paymentId, readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(readerGet.body(), "$.status"));

        HttpResponse<String> readerAuthorize = authorizeWithToken("pay-sec-r-1", "corr-sec-r-1",
                readerToken, """
                        {"orderId":"ord_sec_pay_2","amountMinor":100,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                        """);
        assertEquals(403, readerAuthorize.statusCode(), readerAuthorize.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerAuthorize.body(), "$.code"));

        HttpResponse<String> readerCapture = postNoBodyWithToken(
                "/v1/payments/" + paymentId + "/capture", "cap-sec-r-1", readerToken, "corr-sec-cap-r");
        assertEquals(403, readerCapture.statusCode(), readerCapture.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerCapture.body(), "$.code"));

        HttpResponse<String> readerRefund = refundWithToken(paymentId, "ref-sec-r-1", readerToken,
                "corr-sec-ref-r", "{\"amountMinor\":100,\"reason\":\"SECURITY_TEST\"}");
        assertEquals(403, readerRefund.statusCode(), readerRefund.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerRefund.body(), "$.code"));

        String webhookPayload = "{\"eventId\":\"evt_sec_wh_1\",\"type\":\"payment.synthetic\"}";
        String webhookSignature = hmacSha256Hex(WEBHOOK_SECRET, webhookPayload);
        HttpResponse<String> webhookOk = webhook(
                "synthetic", "evt_sec_wh_1", webhookSignature, webhookPayload);
        assertEquals(200, webhookOk.statusCode(), webhookOk.body());
        assertEquals("ACCEPTED", JsonPath.read(webhookOk.body(), "$.status"));
        HttpResponse<String> webhookBadSignature = webhook(
                "synthetic", "evt_sec_wh_2", "deadbeef", webhookPayload);
        assertEquals(401, webhookBadSignature.statusCode(), webhookBadSignature.body());
        assertEquals("INVALID_WEBHOOK_SIGNATURE", JsonPath.read(webhookBadSignature.body(), "$.code"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private HttpResponse<String> authorize(String idempotencyKey, String correlationId, String body)
            throws Exception {
        return authorizeWithToken(idempotencyKey, correlationId, adminToken, body);
    }

    private HttpResponse<String> authorizeWithToken(
            String idempotencyKey, String correlationId, String token, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/authorize"))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> refund(String paymentId, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return refundWithToken(paymentId, idempotencyKey, adminToken, correlationId, body);
    }

    private HttpResponse<String> refundWithToken(
            String paymentId, String idempotencyKey, String token, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/" + paymentId + "/refund"))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return postNoBodyWithToken(path, idempotencyKey, adminToken, correlationId);
    }

    private HttpResponse<String> postNoBodyWithToken(
            String path, String idempotencyKey, String token, String correlationId)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.noBody());
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> webhook(String provider, String eventId, String signature, String payload)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/webhooks/" + provider))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", eventId)
                .header("X-Provider-Signature", signature)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build());
    }

    private HttpResponse<String> webhookWithTimestamp(
            String provider, String eventId, String signature, String timestamp, String payload)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/webhooks/" + provider))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", eventId)
                .header("X-Provider-Signature", signature)
                .header("X-Provider-Timestamp", timestamp)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, adminToken);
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

    private int outboxCount(String paymentId) {
        Integer count = jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ?", Integer.class, paymentId);
        return count == null ? 0 : count;
    }

    private static String hmacSha256Hex(String secret, String payload) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
        byte[] raw = mac.doFinal(payload.getBytes(StandardCharsets.UTF_8));
        StringBuilder hex = new StringBuilder(raw.length * 2);
        for (byte value : raw) {
            hex.append(String.format("%02x", value));
        }
        return hex.toString();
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
                {"name":"%s","description":"Payment API scope %s","protocol":"openid-connect",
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
                   {"name":"payment-audience","protocol":"openid-connect",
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

### File 32.18: `04_APPLICATION/ecommerce-platform/services/payment-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/payment-service/gradle.lockfile`

Full application-repository-relative path: `services/payment-service/gradle.lockfile`

Status: `REFERENCE CHECK` — No new dependencies; validated with --write-locks clean build.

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

## Production impact, situation-based choices, pros/cons and warnings

| Choice | Situation | Pros | Cons / production impact |
|---|---|---|---|
| Provider ACL (`PaymentProvider` + router) | Multiple provider integrations without leaking provider types into business service | Business code still only sees `ProviderDecision`; unsupported provider rejected; synthetic old behavior preserved; sandbox adapter swappable for real sandbox HTTP adapter | Router currently in-process; real provider network adapter must add timeouts/circuit breaker/idempotency/retry and no card data; provider-specific capabilities differ |
| Local deterministic sandbox adapter | Course/local validation without provider account/credentials | Tests real service HTTP/DB/outbox end-to-end; no external dependency; provider references `sbx_` clearly non-production | Not proof of external provider contract/network/error mapping; must run approved real sandbox with secrets before production provider claim; sandbox API key local default is synthetic only |
| Provider-specific webhook verification | Different providers have different signature schemes/replay rules | Synthetic backward compatibility preserved; sandbox enforces timestamp tolerance + signed timestamp payload + constant-time compare; rejects stale/tampered | Tolerance clock skew must be monitored; replay within tolerance relies on event_id dedup; high-volume webhook dedup table needs retention/archival; key rotation/dual-secret migration not yet implemented |
| Transactional reconciliation + `FOR UPDATE` | Webhook could arrive twice/concurrently or for wrong payment | Dedup row and payment transition/outbox atomic; mismatch rolls back webhook insert; no silent state corruption | Provider webhooks are at-least-once; handler holds DB lock briefly; if outbox relay and webhook update conflict, outbox events async via relay `23`; unknown event types accepted without business state |
| Reconciliation outcome column | Operators need see whether webhook changed state vs ignored | Audit-friendly; supports metrics/alerts later; simple migration | No dedicated reconciliation retry/query API yet; future observability slice `48` should dashboard outcomes; failed mismatch returns 409 but provider retry strategy depends on provider semantics |
| Secrets via env/property names | Local config vs production Vault/secret manager | No secrets in Git; sandbox API key/secret override via env; service validates nonblank key | Vault/dynamic secret rotation is slice `43`; local default secrets must never be used in deployed environments; logs never print key but config hygiene still required |
| Timestamp header optional for synthetic | Existing synthetic tests/clients send no timestamp | Backward compatibility; no breaking contract change | Synthetic is local deterministic adapter only; production providers must require timestamp/anti-replay; do not route synthetic provider in production |

### Warnings — what NOT to implement wrongly

1. **Do not accept raw card numbers/CVV/PAN/track data in authorize requests or webhook payloads.** Only synthetic tokens/provider references allowed; payment service must remain out of PCI cardholder-data scope.
2. **Do not skip `X-Provider-Timestamp`/tolerance verification for sandbox/real providers.** Stale/future/tampered timestamp must return 401; `t=` in signature must equal header timestamp; use constant-time comparison.
3. **Do not treat duplicate eventId as an error or re-run reconciliation.** Return `DUPLICATE_IGNORED` and do not emit second captured/failed outbox event.
4. **Do not reconcile by paymentId/orderId alone without matching providerReference + orderId + amountMinor + currency.** That can apply a webhook to wrong payment/amount; current code checks all and returns 409, rolling back webhook insert.
5. **Do not apply captured/failed webhook from invalid state** (e.g., CAPTURED -> FAILED or FAILED -> CAPTURED); return conflict 409 and keep stored state; do not silently overwrite.
6. **Do not perform real provider HTTP call or store real provider keys until approved.** Local sandbox adapter is deterministic only; real sandbox account/secret/budget requires human approval; never claim real provider sandbox proof from local test.
7. **Do not log or persist sandbox/webhook secrets or full provider payload if it may contain PII/PCI.** Current app logs no secrets; raw webhook payload stored only hash + outcome, not raw body; keep it that way.
8. **Do not change synthetic signature contract unexpectedly**; existing service/client tests use raw payload HMAC; if later deprecating synthetic in production, add new numbered contract/decision reference.
9. **Do not rely on tolerance alone for replay protection**; event_id dedup + transactional reconciliation are both required; dedup table retention/archival should be planned.
10. **Do not use webhook mismatch as automatic refund.** Mismatch returns 409; business reconciliation/operator review must resolve; refund remains explicit API/flow.

## Validation commands and actual evidence

```bash
cd "$APP_ROOT"
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
cd services/payment-service
./gradlew --no-daemon --console=plain --write-locks clean build
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/verify-contracts.sh
./scripts/build-all.sh
```

Actual results:
```text
payment-service ./gradlew --write-locks clean build   BUILD SUCCESSFUL
  PaymentOutboxRelayIntegrationTests > relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() PASSED
  PaymentServiceIntegrationTests > sandboxProviderWebhookTimestampReplayAndBusinessReconciliationWork() PASSED
  PaymentServiceIntegrationTests > securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary() PASSED
  PaymentServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
  PaymentServiceIntegrationTests > delayedCaptureTransitionsAuthorizedToCaptured() PASSED
  PaymentServiceIntegrationTests > authorizeSaleCaptureRefundLifecycleAndIdempotencyWork() PASSED
  PaymentServiceIntegrationTests > webhookSignatureVerificationAndDeduplicationWork() PASSED
  PaymentServiceIntegrationTests > declinedAuthorizationWritesFailedEventAndBlocksCapture() PASSED
  PaymentStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED
./scripts/build-all.sh                              ROOT_RC=0 — all 8 services BUILD SUCCESSFUL
./scripts/verify-contracts.sh                        OK: 8 OpenAPI 3.1 contracts, 20 JSON schemas, 7 AsyncAPI channels/subjects validated
```

ECJ audit (actually run for order/inventory/payment after 30–32):
```text
ECJ_order_RC=0 warnings=0 errors=0
ECJ_inventory_RC=0 warnings=0 errors=0
ECJ_payment_RC=0 warnings=0 errors=0
```
No `@SuppressWarnings` added; Gradle `-Xlint:all -Werror` + Checkstyle maxWarnings=0 passed.

What new integration test proves with real PostgreSQL 18.7 + real Keycloak 26.8.2:
- Authorize `provider=sandbox`, token `tok_sandbox_ok`, `capture=false` → 201 `AUTHORIZED`, providerReference starts `sbx_`.
- Valid sandbox `payment.captured` webhook with current timestamp + correct `t=...,v1=...` signature → 200 `ACCEPTED`; DB payment `CAPTURED`; outbox `payments.payment.captured.v1` exactly one; webhook row `reconciliation_outcome=CAPTURE_APPLIED`.
- Duplicate same eventId/signature → 200 `DUPLICATE_IGNORED`; outbox count remains 1.
- Stale timestamp (1000s old), future timestamp (1000s future), tampered timestamp/signature → 401 `INVALID_WEBHOOK_SIGNATURE`; no state change.
- Valid sandbox `payment.failed` webhook → 200; payment `FAILED` reason `SANDBOX_DECLINED`; outbox failed exactly one.
- Mismatched amount captured webhook → 409 `RECONCILIATION_CONFLICT`; payment remains `AUTHORIZED`; webhook_events row rolled back (0 rows).
- Declined token `tok_sandbox_declined` authorize → 201 `FAILED` reason `SANDBOX_DECLINED`.

### Honest validation notes/corrections

- The "sandbox adapter" is a deterministic local in-process adapter behind the provider ACL, not a real external provider network sandbox. Real third-party sandbox use requires explicit provider account/credentials/budget approval; the adapter boundary is ready to replace/implement later.
- No mock HTTP server was used; tests exercise real payment-service HTTP, real Keycloak JWT scopes, real PostgreSQL and outbox rows.
- Existing synthetic webhook tests continue to pass unchanged; new test property constants are local-only.
- No files removed, no cloud resources/credentials, no new dependency; lockfile verified.

## Next flow

Reference `32` complete. Next reference-creation/apply flow is **`33-INVOICE-SERVICE_STORAGE_EVENT_CONSUMER_AND_MALWARE_SCAN_SLICE_FULL_REFERENCE.md`**, then `34`–`65` in strict canonical order. Deployment remains blocked until all mandatory gates pass; no cloud deployment approved here.
