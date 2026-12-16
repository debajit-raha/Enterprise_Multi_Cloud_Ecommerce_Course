# 29 — Order Service Internal Reference and Compensation Endpoints Full Reference

> **Reference order:** 29 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/29-ORDER-SERVICE_INTERNAL_REFERENCE_AND_COMPENSATION_ENDPOINTS_FULL_REFERENCE.md`
> **Service/scope:** `order-service` internal service-to-service endpoints + OpenAPI contract update
> **Slice:** Controlled internal `GET /internal/v1/orders/{orderId}/reference` for invoice validation and `POST /internal/v1/orders/{orderId}/compensate` for saga/recovery job, with service-only OAuth2 client-credential scopes, public-edge exclusion requirement, actor/reason audit recording in `order_internal_actions`, idempotent terminal behavior and recovery of stuck/COMPENSATING sagas.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `28-ORDER-SERVICE_CHECKOUT_SAGA_SYNC_INTEGRATION_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `30-ORDER-SERVICE_HISTORY_AND_LIST_API_FULL_REFERENCE.md`
> **Immutability rule:** new behavior later needs a new numbered reference; existing applied `01`–`28` implementation remains intact.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 29)

**Analogy in plain words:** A backstage staff door (internal endpoint) is only opened by service employees with a special backstage pass (service-only OAuth2 scopes), not customers. Entry is logged; a completed happy order cannot be repaired through this door, only controlled compensation for unfinished sagas.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Backstage door | **/internal/v1/orders/{id}/reference and /compensate** | Invoice service/recovery worker checks order reference or compensates safely. | Services use public APIs/DB hacks. |
| Backstage pass | **orders.internal.reference / orders.internal.compensate scopes + service identity** | Only service clients with exact scope can call; user tokens denied. | Customers/other services access internal operations. |
| Entry log book | **order_internal_actions audit table** | Records who accessed/changed what and why. | No accountability for internal actions. |
| No repair of completed orders | **COMPLETED compensate rejected; idempotent ALREADY_COMPENSATED/FAILED response** | Protects confirmed flows; compensation bounded/idempotent. | Accidental refunds/releases on happy orders. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply migration V3, internal controller/service/repository, security matchers, OpenAPI update and tests. | Creates protected internal contract for invoice/recovery callers. | Build passes; contract validator passes. |
| 2 | Run order tests with real Keycloak client-credentials callers + PostgreSQL. | Proves reference/recovery/idempotency/scope/409/404/401/403 and actor audit. | Order tests PASSED. |
| 3 | Validate OpenAPI paths/scopes with contracts script. | Keeps contract and code aligned. | Contracts validator OK. |
| 4 | Never call internal endpoints with customer tokens. | Preserves service boundary. | User token 403; wrong audience 401. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
04_APPLICATION/ecommerce-platform/scripts/verify-contracts.sh
cd services/order-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Service client requests token with internal scope"]:::security
    S2["2. Internal controller enforces service scope/identity"]:::security
    S3["3. Reference returns order reference + writes audit row"]:::data
    S4["4. Compensate rejects COMPLETED; handles COMPENSATING idempotently"]:::warn
    S5["5. Real Keycloak/Postgres tests assert deny/recovery/audit"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** internal reference endpoint, controlled compensation/recovery endpoint, service-only OAuth2 scopes/client credentials, service actor extraction, actor/reason audit table, OpenAPI contract update + validator scope update, integration tests with real Keycloak service clients and PostgreSQL.
- **OPTIONAL COMPARISON LAB:** none added. Cloud API Gateway/ALB route exclusion is enforced in Terraform edges later (`45`/`46` docs; planned `47` console verification); local tests prove scope boundary only.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** exposing `/internal/**` through public edge, bypassing IAM/OAuth scopes, using this endpoint to refund completed orders as a normal business flow, or granting internal scopes to customer/browser clients.
- **Removed files:** None.
- **Public edge warning:** this endpoint requires service-only scopes in code, but deployment must also configure API Gateway/ALB/CDN route rules to reject `/internal/**` from public listeners. That edge enforcement is future Terraform/edge slice `46`/`47`/`65`; do not claim edge-level blocking until tested there.

## Implemented endpoint behavior

### `GET /internal/v1/orders/{orderId}/reference`
- Caller: `invoice-service` service client.
- Scope: `orders.internal.reference` only.
- Returns minimal reference: `orderId`, `customerRef`, `status`, `totalAmountMinor`, `currency`, `createdAt`, `updatedAt` (no order lines/PII beyond pseudonymous customerRef).
- Records `ORDER_REFERENCE_READ` actor row (`client_id/azp`, `sub`, correlationId, outcome SUCCESS).
- Missing order returns 404 RFC 9457 `ORDER_NOT_FOUND`; missing/invalid token 401; wrong scope/customer token 403.

### `POST /internal/v1/orders/{orderId}/compensate`
- Caller: saga/recovery job service client.
- Scope: `orders.internal.compensate` only.
- Body: `{"reason":"RECOVERY_RETRY"}` matching `^[A-Z0-9_]{3,64}$`.
- Rejects `COMPLETED` saga/confirmed order with 409 `ORDER_STATE_CONFLICT` and audit outcome `REJECTED_COMPLETED`; completed orders must use business refund/cancel flow.
- Terminal `COMPENSATED`/`FAILED` saga returns 200 with `compensatedNow=false`, `sagaStatus` unchanged and audit outcome `ALREADY_*` (idempotent replay).
- For `STARTED`/`INVENTORY_RESERVED`/`PAYMENT_AUTHORIZED`/`COMPENSATING`: performs stable-idempotency-key refund (if paymentId stored) and release (if reservationId stored), transitions order to `FAILED` with `orders.order.failed.v1` outbox when still `PENDING_PAYMENT`, marks saga `COMPENSATED`, records `COMPENSATED` actor row, returns 200.
- If downstream cleanup fails after bounded client retries: saga remains `COMPENSATING`, order failed/outbox ensured, audit outcome `COMPENSATION_INCOMPLETE`, HTTP 409 `CHECKOUT_FAILED` reasonCode `COMPENSATION_INCOMPLETE` failedStep `RECOVERY`; operator can retry safely later.
- 404 if order missing; 409 if saga missing; 400 validation error; 401/403 auth/scope errors.

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
├── contracts/
│   ├── openapi/order-service.openapi.yaml                      # UPDATED: internal endpoints + scopes
│   └── scripts/validate_contracts.py                           # UPDATED: allowed internal order scopes
└── services/order-service/
    ├── gradle.lockfile                                         # REFERENCE CHECK
    └── src/
        ├── main/resources/db/migration/
        │   └── V3__add_order_internal_actions.sql               # NEW
        ├── main/java/com/example/ecommerce/order/
        │   ├── config/SecurityConfig.java                       # UPDATED: internal scope matchers
        │   ├── saga/CheckoutSagaStateService.java               # UPDATED: find()
        │   ├── security/InternalOrderActor.java                 # NEW
        │   ├── service/InternalOrderActionRepository.java       # NEW
        │   ├── service/OrderInternalService.java                # NEW
        │   └── api/
        │       ├── CompensateOrderRequest.java                  # NEW
        │       ├── OrderReferenceResponse.java                  # NEW
        │       ├── CompensationResponse.java                    # NEW
        │       └── InternalOrderController.java                 # NEW
        └── test/java/com/example/ecommerce/order/
            └── OrderServiceIntegrationTests.java                # UPDATED: internal caller/security/recovery tests
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/contracts/openapi/order-service.openapi.yaml` | UPDATED | Adds internal `/internal/v1/orders/{orderId}/reference` GET (scope orders.internal.reference) and `/internal/v1/orders/{orderId}/compensate` POST (scope orders.internal.compensate), schemas OrderReferenceResponse/CompensateOrderRequest/CompensationResponse and OAuth2 scope declarations; explicitly documents public-edge exclusion and actor audit recording. |
| `04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py` | UPDATED | Adds internal scopes to order-service allowed-scope validation set so OpenAPI contract gate validates new operations. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V3__add_order_internal_actions.sql` | NEW | Adds order_internal_actions actor audit table (action type check, actor_ref, actor_subject, correlation_id, reason, outcome, detail, created_at, index). |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/CompensateOrderRequest.java` | NEW | Validated internal compensation request body: reason required, uppercase reason-code pattern, max 64 chars. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderReferenceResponse.java` | NEW | Minimal order reference response for invoice-service validation: orderId/customerRef/status/total/currency/timestamps; excludes order lines. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/CompensationResponse.java` | NEW | Controlled compensation response with order/saga status, reservation/payment ids, reason/step, compensatedNow, service actor and timestamp. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/InternalOrderController.java` | NEW | Internal controller for `/internal/v1/orders/{orderId}/reference` and `/internal/v1/orders/{orderId}/compensate`; extracts service actor from validated JWT. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/security/InternalOrderActor.java` | NEW | Service-only actor extraction from JWT client_id/azp + sub; rejects tokens without service client identity. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/InternalOrderActionRepository.java` | NEW | JdbcTemplate repository recording internal endpoint actor/action/reason/outcome/correlation into order_internal_actions with length bounds. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderInternalService.java` | NEW | Internal reference read with actor audit; controlled compensation/recovery: rejects COMPLETED, idempotent terminal return, stable-key refund/release, transactional saga transition, COMPENSATING fallback with audit evidence. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java` | UPDATED | Adds read-only `find(orderId)` returning Optional<CheckoutSaga> for internal recovery service; existing state transitions unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java` | UPDATED | Requires exact service-only scopes on internal routes before existing public order routes; all other requests still denyAll. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java` | UPDATED | Adds real Keycloak confidential client-credentials callers `invoice-service` (orders.internal.reference) and `saga-recovery-worker` (orders.internal.compensate), tests 401/403 scope separation, reference response, actor audit rows, COMPENSATING saga recovery + idempotent replay, COMPLETED rejection, validation/404; existing tests unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile` | REFERENCE CHECK | No new dependencies added for reference 29; validated by `--write-locks clean build`. |

## Complete file contents (copy-paste full files)

### File 29.1: `04_APPLICATION/ecommerce-platform/contracts/openapi/order-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/order-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/order-service.openapi.yaml`

Status: `UPDATED` — Adds internal `/internal/v1/orders/{orderId}/reference` GET (scope orders.internal.reference) and `/internal/v1/orders/{orderId}/compensate` POST (scope orders.internal.compensate), schemas OrderReferenceResponse/CompensateOrderRequest/CompensationResponse and OAuth2 scope declarations; explicitly documents public-edge exclusion and actor audit recording.

```yaml
openapi: 3.1.0
info:
  title: Order Service API
  version: 1.0.0
  description: API contract for Order Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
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
  /v1/orders:
    post:
      operationId: createOrder
      summary: createOrder
      responses:
        '201':
          description: Created order
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/OrderResponse'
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
        - orders.write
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
              $ref: '#/components/schemas/CreateOrderRequest'
  /v1/orders/{orderId}:
    get:
      operationId: getOrder
      summary: Get order by id (own or read.all)
      security:
      - oauth2:
        - orders.read.own
      - oauth2:
        - orders.read.all
      parameters:
      - name: orderId
        in: path
        required: true
        schema:
          type: string
      responses:
        '200':
          description: Order
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/OrderResponse'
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
  /v1/orders/{orderId}/cancel:
    post:
      operationId: cancelOrder
      summary: cancelOrder
      responses:
        '200':
          description: Cancelled order
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/OrderResponse'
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
        - orders.write
      parameters:
      - name: orderId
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
              $ref: '#/components/schemas/CancelOrderRequest'
  /internal/v1/orders/{orderId}/reference:
    get:
      operationId: internalOrderReference
      summary: Internal service-only minimal order reference (invoice validation)
      description: Not routed at the public edge. Requires service-only scope orders.internal.reference; caller identity (client_id/azp) is recorded in order_internal_actions.
      security:
      - oauth2:
        - orders.internal.reference
      parameters:
      - name: orderId
        in: path
        required: true
        schema:
          type: string
      responses:
        '200':
          description: Order reference
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/OrderReferenceResponse'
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
  /internal/v1/orders/{orderId}/compensate:
    post:
      operationId: internalCompensateOrder
      summary: Internal controlled checkout-saga compensation/recovery endpoint
      description: Not routed at the public edge. Requires service-only scope orders.internal.compensate. Recovers COMPENSATING or stuck saga by idempotent refund/release; completed orders are rejected. Actor/reason/outcome recorded in order_internal_actions.
      security:
      - oauth2:
        - orders.internal.compensate
      parameters:
      - name: orderId
        in: path
        required: true
        schema:
          type: string
      requestBody:
        required: true
        content:
          application/json:
            schema:
              $ref: '#/components/schemas/CompensateOrderRequest'
      responses:
        '200':
          description: Compensated or already terminal
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/CompensationResponse'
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
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            orders.write: orders.write
            orders.read.own: orders.read.own
            orders.read.all: orders.read.all
            orders.internal.reference: Service-only internal order reference read for invoice validation
            orders.internal.compensate: Service-only controlled checkout-saga compensation/recovery
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            orders.write: orders.write
            orders.read.own: orders.read.own
            orders.read.all: orders.read.all
            orders.internal.reference: Service-only internal order reference read for invoice validation
            orders.internal.compensate: Service-only controlled checkout-saga compensation/recovery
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
    OrderLineRequest:
      type: object
      required:
      - sku
      - quantity
      - unitPriceMinor
      properties:
        sku:
          type: string
        quantity:
          type: integer
          minimum: 1
        unitPriceMinor:
          type: integer
          minimum: 0
    CreateOrderRequest:
      type: object
      required:
      - customerRef
      - currency
      - lines
      properties:
        customerRef:
          type: string
        currency:
          type: string
          pattern: ^[A-Z]{3}$
        lines:
          type: array
          minItems: 1
          items:
            $ref: '#/components/schemas/OrderLineRequest'
    CancelOrderRequest:
      type: object
      required:
      - reason
      properties:
        reason:
          type: string
          maxLength: 64
    OrderResponse:
      type: object
      required:
      - orderId
      - customerRef
      - status
      - totalAmountMinor
      - currency
      - lines
      - createdAt
      - updatedAt
      - version
      properties:
        orderId:
          type: string
        customerRef:
          type: string
        status:
          type: string
        totalAmountMinor:
          type: integer
        currency:
          type: string
        lines:
          type: array
          items:
            type: object
            required:
            - sku
            - quantity
            - unitPriceMinor
            - lineTotalMinor
            properties:
              sku:
                type: string
              quantity:
                type: integer
              unitPriceMinor:
                type: integer
              lineTotalMinor:
                type: integer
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
    OrderReferenceResponse:
      type: object
      required:
      - orderId
      - customerRef
      - status
      - totalAmountMinor
      - currency
      - createdAt
      - updatedAt
      properties:
        orderId:
          type: string
        customerRef:
          type: string
        status:
          type: string
        totalAmountMinor:
          type: integer
          minimum: 0
        currency:
          type: string
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
      additionalProperties: false
    CompensateOrderRequest:
      type: object
      required:
      - reason
      properties:
        reason:
          type: string
          pattern: ^[A-Z0-9_]{3,64}$
          maxLength: 64
      additionalProperties: false
    CompensationResponse:
      type: object
      required:
      - orderId
      - orderStatus
      - sagaStatus
      - reservationId
      - paymentId
      - reasonCode
      - failedStep
      - compensatedNow
      - actorRef
      - recordedAt
      properties:
        orderId:
          type: string
        orderStatus:
          type: string
        sagaStatus:
          type: string
        reservationId:
          type:
          - string
          - 'null'
        paymentId:
          type:
          - string
          - 'null'
        reasonCode:
          type:
          - string
          - 'null'
        failedStep:
          type:
          - string
          - 'null'
        compensatedNow:
          type: boolean
        actorRef:
          type: string
        recordedAt:
          type: string
          format: date-time
      additionalProperties: false
```

### File 29.2: `04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/scripts/validate_contracts.py`

Full application-repository-relative path: `contracts/scripts/validate_contracts.py`

Status: `UPDATED` — Adds internal scopes to order-service allowed-scope validation set so OpenAPI contract gate validates new operations.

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
    "ecom.invoices.v1", "ecom.notifications.v1", "ecom.analytics.v1",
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
            if p.startswith("/health") or p == "/actuator/info" or "/webhooks/" in p:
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

### File 29.3: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V3__add_order_internal_actions.sql`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V3__add_order_internal_actions.sql`

Full application-repository-relative path: `services/order-service/src/main/resources/db/migration/V3__add_order_internal_actions.sql`

Status: `NEW` — Adds order_internal_actions actor audit table (action type check, actor_ref, actor_subject, correlation_id, reason, outcome, detail, created_at, index).

```sql
-- Local actor audit trail for service-to-service internal order endpoints.
-- Stores pseudonymous service actor and reason codes only (no tokens, secrets or PII payload).
CREATE TABLE order_internal_actions (
    id UUID PRIMARY KEY,
    order_id VARCHAR(64) NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    action VARCHAR(64) NOT NULL,
    actor_ref VARCHAR(128) NOT NULL,
    actor_subject VARCHAR(128) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    reason VARCHAR(128),
    outcome VARCHAR(64) NOT NULL,
    detail VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT ck_internal_action_type CHECK (action IN ('ORDER_REFERENCE_READ', 'ORDER_COMPENSATE'))
);

CREATE INDEX idx_order_internal_actions_order ON order_internal_actions (order_id, created_at DESC);
```

### File 29.4: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/CompensateOrderRequest.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/CompensateOrderRequest.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/api/CompensateOrderRequest.java`

Status: `NEW` — Validated internal compensation request body: reason required, uppercase reason-code pattern, max 64 chars.

```java
package com.example.ecommerce.order.api;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record CompensateOrderRequest(
        @NotBlank @Size(max = 64) @Pattern(regexp = "^[A-Z0-9_]{3,64}$") String reason) {
}
```

### File 29.5: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderReferenceResponse.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderReferenceResponse.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderReferenceResponse.java`

Status: `NEW` — Minimal order reference response for invoice-service validation: orderId/customerRef/status/total/currency/timestamps; excludes order lines.

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;

import java.time.Instant;

/**
 * Minimal order reference returned to trusted internal callers (for example invoice-service).
 * Deliberately excludes order lines and other data not needed for reference validation.
 */
public record OrderReferenceResponse(
        String orderId,
        String customerRef,
        String status,
        long totalAmountMinor,
        String currency,
        Instant createdAt,
        Instant updatedAt) {

    public static OrderReferenceResponse from(Order order) {
        return new OrderReferenceResponse(
                order.id(),
                order.customerRef(),
                order.status().name(),
                order.totalAmountMinor(),
                order.currency(),
                order.createdAt(),
                order.updatedAt());
    }
}
```

### File 29.6: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/CompensationResponse.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/CompensationResponse.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/api/CompensationResponse.java`

Status: `NEW` — Controlled compensation response with order/saga status, reservation/payment ids, reason/step, compensatedNow, service actor and timestamp.

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.saga.CheckoutSaga;
import com.example.ecommerce.order.saga.CheckoutSagaStatus;
import com.example.ecommerce.order.security.InternalOrderActor;

import java.time.Instant;

public record CompensationResponse(
        String orderId,
        String orderStatus,
        String sagaStatus,
        String reservationId,
        String paymentId,
        String reasonCode,
        String failedStep,
        boolean compensatedNow,
        String actorRef,
        Instant recordedAt) {

    public static CompensationResponse from(
            Order order,
            CheckoutSaga saga,
            boolean compensatedNow,
            InternalOrderActor actor,
            Instant recordedAt) {
        String sagaStatus = saga.status() == CheckoutSagaStatus.COMPENSATING && compensatedNow
                ? CheckoutSagaStatus.COMPENSATED.name() : saga.status().name();
        return new CompensationResponse(
                order.id(),
                order.status().name(),
                compensatedNow ? CheckoutSagaStatus.COMPENSATED.name() : sagaStatus,
                saga.reservationId(),
                saga.paymentId(),
                saga.failureReason(),
                saga.failedStep(),
                compensatedNow,
                actor.clientId(),
                recordedAt);
    }
}
```

### File 29.7: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/InternalOrderController.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/InternalOrderController.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/api/InternalOrderController.java`

Status: `NEW` — Internal controller for `/internal/v1/orders/{orderId}/reference` and `/internal/v1/orders/{orderId}/compensate`; extracts service actor from validated JWT.

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.security.InternalOrderActor;
import com.example.ecommerce.order.service.OrderInternalService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/internal/v1/orders")
public class InternalOrderController {
    private final OrderInternalService internalOrderService;

    public InternalOrderController(OrderInternalService internalOrderService) {
        this.internalOrderService = internalOrderService;
    }

    @GetMapping("/{orderId}/reference")
    public OrderReferenceResponse reference(
            @PathVariable("orderId") String orderId,
            JwtAuthenticationToken authentication) {
        return internalOrderService.reference(orderId, InternalOrderActor.from(authentication));
    }

    @PostMapping("/{orderId}/compensate")
    @ResponseStatus(HttpStatus.OK)
    public CompensationResponse compensate(
            @PathVariable("orderId") String orderId,
            @Valid @RequestBody CompensateOrderRequest request,
            JwtAuthenticationToken authentication) {
        return internalOrderService.compensate(
                orderId, request.reason().trim(), InternalOrderActor.from(authentication));
    }
}
```

### File 29.8: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/security/InternalOrderActor.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/security/InternalOrderActor.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/security/InternalOrderActor.java`

Status: `NEW` — Service-only actor extraction from JWT client_id/azp + sub; rejects tokens without service client identity.

```java
package com.example.ecommerce.order.security;

import com.example.ecommerce.order.domain.OrderAccessDeniedException;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.util.StringUtils;

import java.util.Objects;

/**
 * Service identity for internal order endpoints. It is derived only from validated JWT claims
 * (client_id/azp + sub); user tokens must never be accepted on internal routes even if a scope
 * misconfiguration exists, so a missing service client identity is denied.
 */
public record InternalOrderActor(String clientId, String subject) {
    public static InternalOrderActor from(JwtAuthenticationToken authentication) {
        Objects.requireNonNull(authentication, "authentication");
        String clientId = authentication.getToken().getClaimAsString("client_id");
        if (!StringUtils.hasText(clientId)) {
            clientId = authentication.getToken().getClaimAsString("azp");
        }
        String subject = authentication.getToken().getSubject();
        if (!StringUtils.hasText(clientId) || !StringUtils.hasText(subject)) {
            throw new OrderAccessDeniedException(
                    "Internal order endpoints require a service client identity");
        }
        return new InternalOrderActor(clientId.trim(), subject.trim());
    }
}
```

### File 29.9: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/InternalOrderActionRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/InternalOrderActionRepository.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/service/InternalOrderActionRepository.java`

Status: `NEW` — JdbcTemplate repository recording internal endpoint actor/action/reason/outcome/correlation into order_internal_actions with length bounds.

```java
package com.example.ecommerce.order.service;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.UUID;

@Repository
public class InternalOrderActionRepository {
    private final JdbcTemplate jdbcTemplate;

    public InternalOrderActionRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public void record(
            String orderId,
            String action,
            String actorRef,
            String actorSubject,
            String correlationId,
            String reason,
            String outcome,
            String detail,
            Instant createdAt) {
        jdbcTemplate.update("""
                        INSERT INTO order_internal_actions (
                            id, order_id, action, actor_ref, actor_subject, correlation_id,
                            reason, outcome, detail, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                UUID.randomUUID(), orderId, action, truncate(actorRef, 128), truncate(actorSubject, 128),
                truncate(correlationId, 128), reason == null ? null : truncate(reason, 128),
                truncate(outcome, 64), detail == null ? null : truncate(detail, 1000),
                OffsetDateTime.ofInstant(createdAt, ZoneOffset.UTC));
    }

    private static String truncate(String value, int max) {
        if (value == null) {
            return null;
        }
        return value.length() <= max ? value : value.substring(0, max);
    }
}
```

### File 29.10: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderInternalService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderInternalService.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/service/OrderInternalService.java`

Status: `NEW` — Internal reference read with actor audit; controlled compensation/recovery: rejects COMPLETED, idempotent terminal return, stable-key refund/release, transactional saga transition, COMPENSATING fallback with audit evidence.

```java
package com.example.ecommerce.order.service;

import com.example.ecommerce.order.api.CompensationResponse;
import com.example.ecommerce.order.api.OrderReferenceResponse;
import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.repository.OrderRepository;
import com.example.ecommerce.order.saga.CheckoutConflictException;
import com.example.ecommerce.order.saga.CheckoutSaga;
import com.example.ecommerce.order.saga.CheckoutSagaStateService;
import com.example.ecommerce.order.saga.CheckoutSagaStatus;
import com.example.ecommerce.order.saga.InventoryPaymentClient;
import com.example.ecommerce.order.security.InternalOrderActor;
import com.example.ecommerce.order.web.CorrelationIdFilter;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

import java.time.Clock;
import java.time.Instant;

@Service
public class OrderInternalService {
    private static final Logger log = LoggerFactory.getLogger(OrderInternalService.class);

    private final OrderRepository orderRepository;
    private final CheckoutSagaStateService sagaStateService;
    private final InventoryPaymentClient inventoryPaymentClient;
    private final InternalOrderActionRepository actionRepository;
    private final Clock clock;

    public OrderInternalService(
            OrderRepository orderRepository,
            CheckoutSagaStateService sagaStateService,
            InventoryPaymentClient inventoryPaymentClient,
            InternalOrderActionRepository actionRepository,
            Clock clock) {
        this.orderRepository = orderRepository;
        this.sagaStateService = sagaStateService;
        this.inventoryPaymentClient = inventoryPaymentClient;
        this.actionRepository = actionRepository;
        this.clock = clock;
    }

    public OrderReferenceResponse reference(String orderId, InternalOrderActor actor) {
        Order order = orderRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        recordAction(order.id(), "ORDER_REFERENCE_READ", actor, null, "SUCCESS", null);
        log.info("Internal order reference accessed order={} actor={} correlation={}",
                order.id(), actor.clientId(), CorrelationIdFilter.currentCorrelationId());
        return OrderReferenceResponse.from(order);
    }

    public CompensationResponse compensate(String orderId, String reason, InternalOrderActor actor) {
        Order order = orderRepository.findById(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        CheckoutSaga saga = sagaStateService.find(orderId)
                .orElseThrow(() -> new OrderStateConflictException(
                        "Order " + orderId + " has no checkout saga to compensate"));

        if (saga.status() == CheckoutSagaStatus.COMPLETED) {
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason, "REJECTED_COMPLETED",
                    "confirmed orders must use a business refund/cancellation flow");
            throw new OrderStateConflictException(
                    "Completed checkout saga for order " + orderId + " cannot be compensated internally");
        }
        if (saga.status() == CheckoutSagaStatus.COMPENSATED
                || saga.status() == CheckoutSagaStatus.FAILED) {
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason,
                    "ALREADY_" + saga.status().name(), null);
            return CompensationResponse.from(order, saga, false, actor, clock.instant());
        }

        try {
            // Idempotency keys are stable per order/operation, so retrying a failed compensation
            // never charges/refunds twice or releases another reservation.
            if (saga.paymentId() != null) {
                inventoryPaymentClient.refundPayment(saga.paymentId(), order, "INTERNAL_COMPENSATION");
            }
            if (saga.reservationId() != null) {
                inventoryPaymentClient.releaseReservation(
                        saga.reservationId(), order.id(), order.correlationId(), reason);
            }
            String reasonCode = saga.failureReason() == null ? "INTERNAL_COMPENSATION" : saga.failureReason();
            String failedStep = saga.failedStep() == null ? "RECOVERY" : saga.failedStep();
            Order failedOrder = sagaStateService.failCompensated(
                    order.id(), reasonCode, failedStep, "compensated by " + actor.clientId());
            CheckoutSaga compensated = sagaStateService.get(order.id());
            Instant now = clock.instant();
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason, "COMPENSATED", null);
            log.info("Internal order compensation completed order={} actor={} reservation={} payment={}",
                    order.id(), actor.clientId(), saga.reservationId(), saga.paymentId());
            return CompensationResponse.from(failedOrder, compensated, true, actor, now);
        } catch (RuntimeException ex) {
            sagaStateService.failCompensating(order.id(), reason, "RECOVERY", ex.getMessage());
            recordAction(order.id(), "ORDER_COMPENSATE", actor, reason, "COMPENSATION_INCOMPLETE",
                    ex.getMessage());
            log.warn("Internal order compensation incomplete order={} actor={}",
                    order.id(), actor.clientId(), ex);
            throw new CheckoutConflictException("COMPENSATION_INCOMPLETE", "RECOVERY",
                    "Controlled compensation could not be completed for order " + orderId, ex);
        }
    }

    private void recordAction(
            String orderId,
            String action,
            InternalOrderActor actor,
            String reason,
            String outcome,
            String detail) {
        actionRepository.record(
                orderId,
                action,
                actor.clientId(),
                actor.subject(),
                CorrelationIdFilter.currentCorrelationId(),
                reason,
                outcome,
                detail,
                clock.instant());
    }
}
```

### File 29.11: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Status: `UPDATED` — Adds read-only `find(orderId)` returning Optional<CheckoutSaga> for internal recovery service; existing state transitions unchanged.

```java
package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.outbox.OrderEventFactory;
import com.example.ecommerce.order.outbox.OutboxEvent;
import com.example.ecommerce.order.repository.OrderRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;
import java.time.Instant;
import java.util.Optional;

@Service
public class CheckoutSagaStateService {
    private final CheckoutSagaRepository sagaRepository;
    private final OrderRepository orderRepository;
    private final OrderEventFactory eventFactory;
    private final Clock clock;

    public CheckoutSagaStateService(
            CheckoutSagaRepository sagaRepository,
            OrderRepository orderRepository,
            OrderEventFactory eventFactory,
            Clock clock) {
        this.sagaRepository = sagaRepository;
        this.orderRepository = orderRepository;
        this.eventFactory = eventFactory;
        this.clock = clock;
    }

    @Transactional
    public CheckoutSaga begin(String orderId) {
        sagaRepository.insertIfAbsent(orderId, clock.instant());
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga was not created for " + orderId));
    }

    @Transactional(readOnly = true)
    public CheckoutSaga get(String orderId) {
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));
    }

    @Transactional(readOnly = true)
    public Optional<CheckoutSaga> find(String orderId) {
        return sagaRepository.find(orderId);
    }

    @Transactional
    public CheckoutSaga markInventoryReserved(String orderId, String reservationId) {
        CheckoutSaga saga = require(orderId);
        if (saga.reservationId() != null && saga.reservationId().equals(reservationId)
                && saga.status() != CheckoutSagaStatus.STARTED) {
            return saga;
        }
        return save(saga, CheckoutSagaStatus.INVENTORY_RESERVED, reservationId, saga.paymentId(),
                null, null, null);
    }

    @Transactional
    public CheckoutSaga markPaymentAuthorized(String orderId, String paymentId) {
        CheckoutSaga saga = require(orderId);
        if (paymentId.equals(saga.paymentId())
                && (saga.status() == CheckoutSagaStatus.PAYMENT_AUTHORIZED
                    || saga.status() == CheckoutSagaStatus.COMPLETED)) {
            return saga;
        }
        return save(saga, CheckoutSagaStatus.PAYMENT_AUTHORIZED, saga.reservationId(), paymentId,
                null, null, null);
    }

    @Transactional
    public Order completeConfirmed(String orderId, String paymentId) {
        CheckoutSaga saga = require(orderId);
        Instant now = clock.instant();
        Order current = orderRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new IllegalStateException("Order not found during saga completion " + orderId));
        Order result = current;
        if (current.status() == OrderStatus.PENDING_PAYMENT) {
            Order confirmed = new Order(
                    current.id(), current.customerRef(), OrderStatus.CONFIRMED,
                    current.totalAmountMinor(), current.currency(), current.idempotencyKey(),
                    current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),
                    current.createdAt(), now, current.version() + 1, current.lines());
            OutboxEvent event = eventFactory.orderConfirmed(confirmed, paymentId);
            orderRepository.updateConfirmation(confirmed, event);
            result = confirmed;
        } else if (current.status() != OrderStatus.CONFIRMED) {
            throw new CheckoutConflictException("ORDER_STATE_CONFLICT", "CONFIRM",
                    "Order " + orderId + " cannot be confirmed from state " + current.status());
        }
        if (saga.status() != CheckoutSagaStatus.COMPLETED) {
            save(saga, CheckoutSagaStatus.COMPLETED, saga.reservationId(), paymentId,
                    null, null, null);
        }
        return result;
    }

    @Transactional
    public Order failCompensated(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.COMPENSATED, reasonCode, failedStep, error);
    }

    @Transactional
    public Order failCompensating(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.COMPENSATING, reasonCode, failedStep, error);
    }

    @Transactional
    public Order failWithoutReservation(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.FAILED, reasonCode, failedStep, error);
    }

    private Order failInternal(
            String orderId, CheckoutSagaStatus targetSagaStatus,
            String reasonCode, String failedStep, String error) {
        CheckoutSaga saga = require(orderId);
        Instant now = clock.instant();
        Order current = orderRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new IllegalStateException("Order not found during saga failure " + orderId));
        Order result = current;
        if (current.status() == OrderStatus.PENDING_PAYMENT) {
            Order failed = new Order(
                    current.id(), current.customerRef(), OrderStatus.FAILED,
                    current.totalAmountMinor(), current.currency(), current.idempotencyKey(),
                    current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),
                    current.createdAt(), now, current.version() + 1, current.lines());
            OutboxEvent event = eventFactory.orderFailed(failed, reasonCode, failedStep);
            orderRepository.updateFailure(failed, event);
            result = failed;
        } else if (current.status() != OrderStatus.FAILED && current.status() != OrderStatus.CANCELLED) {
            throw new CheckoutConflictException("ORDER_STATE_CONFLICT", failedStep,
                    "Order " + orderId + " cannot be failed from state " + current.status());
        }
        save(saga, targetSagaStatus, saga.reservationId(), saga.paymentId(),
                reasonCode, failedStep, truncate(error));
        return result;
    }

    private CheckoutSaga require(String orderId) {
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));
    }

    private CheckoutSaga save(
            CheckoutSaga saga,
            CheckoutSagaStatus status,
            String reservationId,
            String paymentId,
            String failureReason,
            String failedStep,
            String lastError) {
        CheckoutSaga updated = new CheckoutSaga(
                saga.orderId(), status, reservationId, paymentId, failureReason, failedStep,
                lastError, saga.createdAt(), clock.instant(), saga.version() + 1);
        sagaRepository.update(updated, saga.version());
        return updated;
    }

    private static String truncate(String value) {
        if (value == null) {
            return null;
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }
}
```

### File 29.12: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java`

Status: `UPDATED` — Requires exact service-only scopes on internal routes before existing public order routes; all other requests still denyAll.

```java
package com.example.ecommerce.order.config;

import com.example.ecommerce.order.web.RestAccessDeniedHandler;
import com.example.ecommerce.order.web.RestAuthenticationEntryPoint;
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
                        .requestMatchers(HttpMethod.GET, "/internal/v1/orders/*/reference")
                        .hasAuthority("SCOPE_orders.internal.reference")
                        .requestMatchers(HttpMethod.POST, "/internal/v1/orders/*/compensate")
                        .hasAuthority("SCOPE_orders.internal.compensate")
                        .requestMatchers(HttpMethod.POST, "/v1/orders").hasAuthority("SCOPE_orders.write")
                        .requestMatchers(HttpMethod.POST, "/v1/orders/*/cancel")
                        .hasAuthority("SCOPE_orders.write")
                        .requestMatchers(HttpMethod.GET, "/v1/orders/*")
                        .hasAnyAuthority("SCOPE_orders.read.own", "SCOPE_orders.read.all")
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

### File 29.13: `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Full application-repository-relative path: `services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Status: `UPDATED` — Adds real Keycloak confidential client-credentials callers `invoice-service` (orders.internal.reference) and `saga-recovery-worker` (orders.internal.compensate), tests 401/403 scope separation, reference response, actor audit rows, COMPENSATING saga recovery + idempotent replay, COMPLETED rejection, validation/404; existing tests unchanged.

```java
package com.example.ecommerce.order;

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
import java.sql.Timestamp;
import java.time.Duration;
import java.time.Instant;
import java.util.Base64;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.checkout.saga.enabled=false"})
class OrderServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "orders-proof";
    private static final String AUDIENCE = "order-service";
    private static final String ADMIN_CUSTOMER_REF = "cust_admin_001";
    private static final String INTERNAL_REF_SCOPE = "orders.internal.reference";
    private static final String INTERNAL_COMPENSATE_SCOPE = "orders.internal.compensate";
    private static final String INVOICE_CLIENT_ID = "invoice-service";
    private static final String INVOICE_CLIENT_SECRET = "invoice-local-secret";
    private static final String RECOVERY_CLIENT_ID = "saga-recovery-worker";
    private static final String RECOVERY_CLIENT_SECRET = "recovery-local-secret";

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
    static String customerAToken;
    static String customerBToken;
    static String auditorToken;
    static String writerOnlyToken;
    static String wrongAudienceToken;
    static String invoiceServiceToken;
    static String sagaRecoveryToken;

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
        createClientScope(adminAccessToken, "orders.write");
        createClientScope(adminAccessToken, "orders.read.own");
        createClientScope(adminAccessToken, "orders.read.all");
        createClientScope(adminAccessToken, INTERNAL_REF_SCOPE);
        createClientScope(adminAccessToken, INTERNAL_COMPENSATE_SCOPE);
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("orders.write", "orders.read.own", "orders.read.all"));
        createServiceClient(adminAccessToken, INVOICE_CLIENT_ID, INVOICE_CLIENT_SECRET,
                List.of(INTERNAL_REF_SCOPE));
        createServiceClient(adminAccessToken, RECOVERY_CLIENT_ID, RECOVERY_CLIENT_SECRET,
                List.of(INTERNAL_COMPENSATE_SCOPE));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_CUSTOMER_REF, "admin-pass");
        createUser(adminAccessToken, "cust_security_a", "customer-a-pass");
        createUser(adminAccessToken, "cust_security_b", "customer-b-pass");
        createUser(adminAccessToken, "cust_auditor", "auditor-pass");
        createUser(adminAccessToken, "cust_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_CUSTOMER_REF, "admin-pass",
                "openid orders.write orders.read.own orders.read.all");
        customerAToken = passwordToken(AUDIENCE, "cust_security_a", "customer-a-pass",
                "openid orders.write orders.read.own");
        customerBToken = passwordToken(AUDIENCE, "cust_security_b", "customer-b-pass",
                "openid orders.write orders.read.own");
        auditorToken = passwordToken(AUDIENCE, "cust_auditor", "auditor-pass", "openid orders.read.all");
        writerOnlyToken = passwordToken(AUDIENCE, "cust_writer", "writer-pass", "openid orders.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_CUSTOMER_REF, "admin-pass", "openid");
        invoiceServiceToken = clientCredentialsToken(
                INVOICE_CLIENT_ID, INVOICE_CLIENT_SECRET, INTERNAL_REF_SCOPE);
        sagaRecoveryToken = clientCredentialsToken(
                RECOVERY_CLIENT_ID, RECOVERY_CLIENT_SECRET, INTERNAL_COMPENSATE_SCOPE);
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
    void createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() throws Exception {
        String payload = """
                {
                  "customerRef": "cust_admin_001",
                  "currency": "USD",
                  "lines": [
                    {"sku": "SKU-001", "quantity": 2, "unitPriceMinor": 1299},
                    {"sku": "SKU-002", "quantity": 1, "unitPriceMinor": 500}
                  ]
                }
                """;
        HttpResponse<String> first = post("/v1/orders", "idem-create-1", "corr-create-1", payload);
        assertEquals(201, first.statusCode(), first.body());
        assertEquals("corr-create-1", first.headers().firstValue("X-Correlation-Id").orElse(null));
        String orderId = JsonPath.read(first.body(), "$.orderId");
        assertTrue(orderId.startsWith("ord_"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(first.body(), "$.status"));
        assertEquals(3098, ((Number) JsonPath.read(first.body(), "$.totalAmountMinor")).intValue());
        assertEquals("USD", JsonPath.read(first.body(), "$.currency"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM orders WHERE id = ?", Integer.class, orderId));
        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM order_lines WHERE order_id = ?", Integer.class, orderId));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'orders.order.placed.v1'",
                Integer.class, orderId));
        String outboxPayload = jdbcTemplate.queryForObject(
                "SELECT payload::text FROM outbox WHERE aggregate_id = ?", String.class, orderId);
        assertTrue(outboxPayload.contains("orders.order.placed.v1"));
        assertTrue(outboxPayload.contains(orderId));
        assertNotNull(jdbcTemplate.queryForObject(
                "SELECT JSONB_TYPEOF(payload) FROM outbox WHERE aggregate_id = ?", String.class, orderId));

        HttpResponse<String> replay = post("/v1/orders", "idem-create-1", "corr-replay-1", payload);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(orderId, JsonPath.read(replay.body(), "$.orderId"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM orders WHERE customer_ref = 'cust_admin_001'", Integer.class));

        HttpResponse<String> conflict = post("/v1/orders", "idem-create-1", "corr-conflict-1", """
                {
                  "customerRef": "cust_admin_001",
                  "currency": "USD",
                  "lines": [{"sku": "SKU-999", "quantity": 1, "unitPriceMinor": 1}]
                }
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void getOrderAndCancelOrderWriteOutboxEventAndRespectState() throws Exception {
        HttpResponse<String> created = postWithToken("/v1/orders", "idem-cancel-1", customerAToken,
                "corr-cancel-1", """
                {
                  "customerRef": "cust_security_a",
                  "currency": "EUR",
                  "lines": [{"sku": "SKU-003", "quantity": 1, "unitPriceMinor": 1500}]
                }
                """);
        assertEquals(201, created.statusCode(), created.body());
        String orderId = JsonPath.read(created.body(), "$.orderId");

        HttpResponse<String> fetched = getWithToken("/v1/orders/" + orderId, customerAToken);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals(orderId, JsonPath.read(fetched.body(), "$.orderId"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(fetched.body(), "$.status"));

        HttpResponse<String> cancelled = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-1", customerAToken, "corr-cancel-action",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, cancelled.statusCode(), cancelled.body());
        assertEquals("CANCELLED", JsonPath.read(cancelled.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(cancelled.body(), "$.version")).longValue());

        HttpResponse<String> replay = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-1", customerAToken, "corr-cancel-action",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals("CANCELLED", JsonPath.read(replay.body(), "$.status"));

        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ?", Integer.class, orderId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'orders.order.cancelled.v1'
                """, Integer.class, orderId));
        String cancelPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'orders.order.cancelled.v1'
                """, String.class, orderId);
        assertTrue(cancelPayload.contains("CUSTOMER_REQUEST"));

        HttpResponse<String> conflict = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-2", customerAToken, "corr-cancel-action",
                "{\"reason\":\"OTHER\"}");
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("ORDER_STATE_CONFLICT", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"customerRef":"cust_admin_001","currency":"USD",
                         "lines":[{"sku":"S","quantity":1,"unitPriceMinor":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));
        assertNotNull(JsonPath.read(missingHeader.body(), "$.correlationId"));

        HttpResponse<String> invalid = post("/v1/orders", "idem-validation-1", "corr-validation-1", """
                {"customerRef":"cust_admin_001","currency":"usd","lines":[]}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/orders/ord_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("ORDER_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));

        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));

        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("order-service"));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndOrderOwnership() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders/ord_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/orders/ord_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/orders/ord_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> customerACreated = postWithToken("/v1/orders", "secure-cust-a-1",
                customerAToken, "corr-secure-a-1", """
                        {"customerRef":"cust_security_a","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-A","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, customerACreated.statusCode(), customerACreated.body());
        String orderId = JsonPath.read(customerACreated.body(), "$.orderId");

        HttpResponse<String> customerAGet = getWithToken("/v1/orders/" + orderId, customerAToken);
        assertEquals(200, customerAGet.statusCode(), customerAGet.body());
        assertEquals("cust_security_a", JsonPath.read(customerAGet.body(), "$.customerRef"));

        HttpResponse<String> customerBGet = getWithToken("/v1/orders/" + orderId, customerBToken);
        assertEquals(403, customerBGet.statusCode(), customerBGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBGet.body(), "$.code"));

        HttpResponse<String> customerBCancel = postWithToken("/v1/orders/" + orderId + "/cancel",
                "secure-cust-b-cancel", customerBToken, "corr-secure-b-cancel", """
                        {"reason":"IDOR_ATTEMPT"}
                        """);
        assertEquals(403, customerBCancel.statusCode(), customerBCancel.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBCancel.body(), "$.code"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(
                getWithToken("/v1/orders/" + orderId, adminToken).body(), "$.status"));

        HttpResponse<String> customerACreateOther = postWithToken("/v1/orders", "secure-cust-a-other",
                customerAToken, "corr-secure-a-other", """
                        {"customerRef":"cust_security_b","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-OTHER","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(403, customerACreateOther.statusCode(), customerACreateOther.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerACreateOther.body(), "$.code"));

        HttpResponse<String> auditorGet = getWithToken("/v1/orders/" + orderId, auditorToken);
        assertEquals(200, auditorGet.statusCode(), auditorGet.body());
        HttpResponse<String> auditorCreate = postWithToken("/v1/orders", "secure-auditor-create",
                auditorToken, "corr-secure-auditor", """
                        {"customerRef":"cust_auditor","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-AUD","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(403, auditorCreate.statusCode(), auditorCreate.body());
        assertEquals("FORBIDDEN", JsonPath.read(auditorCreate.body(), "$.code"));

        HttpResponse<String> writerCreate = postWithToken("/v1/orders", "secure-writer-create",
                writerOnlyToken, "corr-secure-writer", """
                        {"customerRef":"cust_writer","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-WRITER","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, writerCreate.statusCode(), writerCreate.body());
        String writerOrderId = JsonPath.read(writerCreate.body(), "$.orderId");
        HttpResponse<String> writerGet = getWithToken("/v1/orders/" + writerOrderId, writerOnlyToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    @Test
    void internalReferenceAndCompensateEndpointsAreServiceOnlyRecordActorAndRecoverSaga() throws Exception {
        Instant now = Instant.parse("2026-12-16T12:00:00Z");
        seedOrder("ord_internal_ref_1", "PENDING_PAYMENT", "cust_internal_ref_1",
                "internal-ref-idem-1", "hash-ref-1", "corr-ref-1", now);
        seedSaga("ord_internal_ref_1", "STARTED", null, null, null, null, null, now);

        HttpResponse<String> reference = getInternal("/internal/v1/orders/ord_internal_ref_1/reference",
                invoiceServiceToken);
        assertEquals(200, reference.statusCode(), reference.body());
        assertEquals("ord_internal_ref_1", JsonPath.read(reference.body(), "$.orderId"));
        assertEquals("cust_internal_ref_1", JsonPath.read(reference.body(), "$.customerRef"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(reference.body(), "$.status"));
        assertEquals(500, ((Number) JsonPath.read(reference.body(), "$.totalAmountMinor")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM order_internal_actions
                WHERE order_id = 'ord_internal_ref_1' AND action = 'ORDER_REFERENCE_READ'
                  AND actor_ref = 'invoice-service' AND outcome = 'SUCCESS'
                """, Integer.class));

        assertEquals(401, getInternal("/internal/v1/orders/ord_internal_ref_1/reference", null).statusCode());
        assertEquals(403, getInternal("/internal/v1/orders/ord_internal_ref_1/reference", adminToken).statusCode());
        assertEquals(403, getInternal("/internal/v1/orders/ord_internal_ref_1/reference",
                sagaRecoveryToken).statusCode());
        assertEquals(401, getInternal("/internal/v1/orders/ord_internal_ref_1/reference",
                "not-a-jwt").statusCode());
        assertEquals(404, getInternal("/internal/v1/orders/ord_missing/reference",
                invoiceServiceToken).statusCode());

        // A stuck/compensating saga with no stored downstream ids recovers by controlled transition.
        seedOrder("ord_internal_comp_1", "PENDING_PAYMENT", "cust_internal_comp_1",
                "internal-comp-idem-1", "hash-comp-1", "corr-comp-1", now);
        seedSaga("ord_internal_comp_1", "COMPENSATING", null, null,
                "PAYMENT_FAILED", "PAYMENT", "previous cleanup failed", now);
        HttpResponse<String> compensated = postInternalCompensate(
                "/internal/v1/orders/ord_internal_comp_1/compensate", sagaRecoveryToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-comp-recover-1");
        assertEquals(200, compensated.statusCode(), compensated.body());
        assertEquals("FAILED", JsonPath.read(compensated.body(), "$.orderStatus"));
        assertEquals("COMPENSATED", JsonPath.read(compensated.body(), "$.sagaStatus"));
        assertEquals(true, JsonPath.read(compensated.body(), "$.compensatedNow"));
        assertEquals("saga-recovery-worker", JsonPath.read(compensated.body(), "$.actorRef"));
        assertEquals("COMPENSATED", jdbcTemplate.queryForObject(
                "SELECT status FROM checkout_sagas WHERE order_id = 'ord_internal_comp_1'", String.class));
        assertEquals("FAILED", jdbcTemplate.queryForObject(
                "SELECT status FROM orders WHERE id = 'ord_internal_comp_1'", String.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'ord_internal_comp_1' AND event_type = 'orders.order.failed.v1'
                """, Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM order_internal_actions
                WHERE order_id = 'ord_internal_comp_1' AND action = 'ORDER_COMPENSATE'
                  AND actor_ref = 'saga-recovery-worker' AND reason = 'RECOVERY_RETRY'
                  AND outcome = 'COMPENSATED'
                """, Integer.class));

        HttpResponse<String> replay = postInternalCompensate(
                "/internal/v1/orders/ord_internal_comp_1/compensate", sagaRecoveryToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-comp-recover-2");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals(false, JsonPath.read(replay.body(), "$.compensatedNow"));
        assertEquals("COMPENSATED", JsonPath.read(replay.body(), "$.sagaStatus"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM order_internal_actions
                WHERE order_id = 'ord_internal_comp_1' AND outcome = 'ALREADY_COMPENSATED'
                """, Integer.class));

        // A confirmed order must not be silently compensated through this internal endpoint.
        seedOrder("ord_internal_done_1", "CONFIRMED", "cust_internal_done_1",
                "internal-done-idem-1", "hash-done-1", "corr-done-1", now);
        seedSaga("ord_internal_done_1", "COMPLETED", "rsv_done", "pay_done",
                null, null, null, now);
        HttpResponse<String> rejected = postInternalCompensate(
                "/internal/v1/orders/ord_internal_done_1/compensate", sagaRecoveryToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-done-comp-1");
        assertEquals(409, rejected.statusCode(), rejected.body());
        assertEquals("ORDER_STATE_CONFLICT", JsonPath.read(rejected.body(), "$.code"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM order_internal_actions
                WHERE order_id = 'ord_internal_done_1' AND outcome = 'REJECTED_COMPLETED'
                """, Integer.class));

        // Scope separation and actor checks: reference caller cannot compensate; customer token cannot.
        assertEquals(403, postInternalCompensate(
                "/internal/v1/orders/ord_internal_ref_1/compensate", invoiceServiceToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-scope-1").statusCode());
        assertEquals(403, postInternalCompensate(
                "/internal/v1/orders/ord_internal_ref_1/compensate", adminToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-scope-2").statusCode());
        assertEquals(400, postInternalCompensate(
                "/internal/v1/orders/ord_internal_ref_1/compensate", sagaRecoveryToken,
                "{\"reason\":\"bad reason\"}", "corr-validation-1").statusCode());
        assertEquals(404, postInternalCompensate(
                "/internal/v1/orders/ord_missing/compensate", sagaRecoveryToken,
                "{\"reason\":\"RECOVERY_RETRY\"}", "corr-missing-1").statusCode());
    }

    private void seedOrder(String orderId, String status, String customerRef, String idemKey,
                           String requestHash, String correlationId, Instant now) {
        Timestamp ts = Timestamp.from(now);
        jdbcTemplate.update("""
                        INSERT INTO orders (
                            id, customer_ref, status, total_amount_minor, currency, idempotency_key,
                            request_hash, correlation_id, cancel_idempotency_key, created_at, updated_at, version
                        ) VALUES (?, ?, ?, 500, 'USD', ?, ?, ?, NULL, ?, ?, 0)
                        """,
                orderId, customerRef, status, idemKey, requestHash, correlationId, ts, ts);
    }

    private void seedSaga(String orderId, String status, String reservationId, String paymentId,
                          String failureReason, String failedStep, String lastError, Instant now) {
        Timestamp ts = Timestamp.from(now);
        jdbcTemplate.update("""
                        INSERT INTO checkout_sagas (
                            order_id, status, reservation_id, payment_id, failure_reason, failed_step,
                            last_error, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                        """,
                orderId, status, reservationId, paymentId, failureReason, failedStep, lastError, ts, ts);
    }

    private HttpResponse<String> getInternal(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(10))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postInternalCompensate(
            String path, String token, String body, String correlationId) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + token)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private static void createServiceClient(
            String token, String clientId, String secret, List<String> optionalScopes)
            throws Exception {
        String scopesJson = optionalScopes.stream()
                .map(scope -> "\"" + scope + "\"")
                .collect(java.util.stream.Collectors.joining(","));
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":false,
                 "secret":"%s","serviceAccountsEnabled":true,
                 "directAccessGrantsEnabled":false,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 "protocolMappers":[
                   {"name":"order-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}}
                 ],
                 "fullScopeAllowed":true}
                """.formatted(clientId, secret, scopesJson, AUDIENCE);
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

    private static String clientCredentialsToken(
            String clientId, String clientSecret, String scope) throws Exception {
        String basic = Base64.getEncoder().encodeToString(
                (clientId + ":" + clientSecret).getBytes(StandardCharsets.UTF_8));
        String form = "grant_type=client_credentials&scope=" + encode(scope);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .header("Authorization", "Basic " + basic)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return postWithToken(path, idempotencyKey, adminToken, correlationId, body);
    }

    private HttpResponse<String> postWithToken(
            String path, String idempotencyKey, String token, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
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
                {"name":"%s","description":"Order API scope %s","protocol":"openid-connect",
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
                   {"name":"order-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}},
                   {"name":"customer-id","protocol":"openid-connect",
                    "protocolMapper":"oidc-usermodel-property-mapper",
                    "config":{"user.attribute":"username","claim.name":"customer_id",
                    "jsonType.label":"String","access.token.claim":"true","id.token.claim":"false"}}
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

### File 29.14: `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile`

Full application-repository-relative path: `services/order-service/gradle.lockfile`

Status: `REFERENCE CHECK` — No new dependencies added for reference 29; validated by `--write-locks clean build`.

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
| Service-only scopes `orders.internal.reference` / `orders.internal.compensate` | Invoice validation and controlled saga recovery need internal reads/actions | Least privilege; separate scopes prevent invoice client from triggering compensation and separate customer APIs | Keycloak/IdP client provisioning must grant only intended service client; scope rotation/audit required; public edge route exclusion is separate layer |
| Separate actor audit table `order_internal_actions` | Internal calls are privileged and need accountability | Records client_id/azp, subject, correlationId, reason, outcome without storing tokens; survives local DB audit query; supports compliance review | Not yet forwarded to central audit-service over Kafka; future audit/event integration should map to approved event contract; table growth needs retention/archival policy |
| Reject compensation of COMPLETED saga | Prevent accidental refund of successful customer order | Strong safety gate; requires business cancel/refund flow | Operators cannot use this endpoint as general refund shortcut; recovery job must use proper business flow |
| Stable idempotency keys reused from 28 | Recovery retry can repeat after timeout/crash | Refund/release are safe to retry; no double refund/release on same operation key; terminal endpoint idempotent | Service idempotency semantics still depend on inventory/payment implementations; keep keys unchanged |
| Local optional `reason` stored + validated | Recovery requires operator reason code in audit | Prevent garbage/free-text injection; bounded 64 chars uppercase code | Need reason-code registry/runbook in production; logs/audit never store free-form PII |
| No order lines in reference response | Invoice service only needs minimal validation fields | Minimizes PII/data exposure; smaller contract | If future invoice needs line-level tax, add approved fields via new numbered contract reference, not silently expand |
| Path-based internal routing guarded by scopes now | Local/course simplicity before full service-mesh/mTLS slice 41 | Works with existing Spring Security; testable; no new listener port complexity | Until Terraform edge blocks `/internal/**`, network-level isolation is not proven; production must enforce private listener/security groups/API Gateway deny and verify; mTLS/service-mesh hardening is slice 41 |
| Audit write per reference read | Trace who read order reference | Demonstrates accountability and helps forensics | Extra DB write per internal GET; if high volume, sample/batch or route to append-only audit stream in future slice |

### Warnings — what NOT to implement wrongly

1. **Do not expose `/internal/v1/orders/**` on the public listener/CDN/API Gateway route.** Code enforces scopes, but public edge must deny internal paths in Terraform/edge config (`/internal/*` deny) and tests must prove 403/404 at the edge. Never hand out `orders.internal.*` scopes to customer/browser clients.
2. **Do not let a user JWT with a mis-granted scope pass as service actor.** `InternalOrderActor` rejects tokens without `client_id`/`azp` + `sub`; keep this check.
3. **Do not remove `@Valid`/reason pattern validation.** Reason codes are audited; allowing free text can leak PII/secrets.
4. **Do not compensate `COMPLETED` orders through this endpoint.** Use an approved business cancellation/refund flow with customer/business authorization; internal recovery is for non-completed/stuck sagas only.
5. **Do not generate new random idempotency keys inside `OrderInternalService`.** It uses `InventoryPaymentClient` from `28`, which derives `saga:<orderId>:refund/release`; changing keys risks double refund/release.
6. **Do not mark saga `COMPENSATED` if refund/release throws.** Catch path leaves `COMPENSATING` and records `COMPENSATION_INCOMPLETE`; recovery operator retries. Never report success during downstream outage.
7. **Do not store tokens, card data, secrets or full downstream error bodies in `order_internal_actions` or logs.** Table stores actor ids, reason code, outcome, bounded detail only.
8. **Do not assume actual invoice-service caller is wired yet.** This slice tests real Keycloak client-credential callers named `invoice-service` and `saga-recovery-worker`; `invoice-service` code calling the reference endpoint is planned in slice `34`, and full HTTP E2E black-box automation in `38`.
9. **Do not weaken audience/issuer validation** or accept arbitrary `aud` to make internal calls work; configure Keycloak/service clients with correct `order-service` audience mapper.
10. **Do not skip edge test when Terraform ingress is implemented (`46`):** verify public ALB/API Gateway rejects or omits `/internal/**`; route-level block is mandatory production hardening.

## Validation commands, tests and actual evidence

### Commands run

```bash
cd "$APP_ROOT"
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
./scripts/verify-wrappers.sh
./scripts/verify-contracts.sh
cd services/order-service
./gradlew --no-daemon --console=plain --write-locks clean build
cd "$APP_ROOT"
./scripts/build-all.sh
```

### Actual results

```text
./scripts/verify-wrappers.sh                         OK (all 8 wrappers)
./scripts/verify-contracts.sh                        OK: 8 OpenAPI 3.1 contracts, 20 JSON schemas, 7 AsyncAPI channels/subjects validated
order-service ./gradlew --write-locks clean build    BUILD SUCCESSFUL
  OrderOutboxRelayIntegrationTests > relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() PASSED
  OrderServiceIntegrationTests > securityEnforcesJwtAudienceScopesAndOrderOwnership() PASSED
  OrderServiceIntegrationTests > getOrderAndCancelOrderWriteOutboxEventAndRespectState() PASSED
  OrderServiceIntegrationTests > internalReferenceAndCompensateEndpointsAreServiceOnlyRecordActorAndRecoverSaga() PASSED
  OrderServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
  OrderServiceIntegrationTests > createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() PASSED
  OrderStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED
./scripts/build-all.sh                              ROOT_RC=0 — all 8 services BUILD SUCCESSFUL
  order-service 7 tests passed; other services regression all passed
```

What the new integration test proves with real PostgreSQL 18.7 + real Keycloak 26.8.2 client-credentials tokens:
- `invoice-service` service client obtains `orders.internal.reference` and reads minimal reference 200; actor audit row `ORDER_REFERENCE_READ` records `actor_ref=invoice-service`, outcome SUCCESS.
- Customer user token with only `orders.write/read` gets 403 on internal reference and compensation; missing/invalid token gets 401; saga recovery client lacks reference scope → 403.
- `saga-recovery-worker` service client with `orders.internal.compensate` recovers seeded `COMPENSATING` saga (order `PENDING_PAYMENT` → `FAILED`, outbox `orders.order.failed.v1` inserted, saga → `COMPENSATED`) returning 200 `compensatedNow=true`, actorRef `saga-recovery-worker`; audit row reason `RECOVERY_RETRY`, outcome `COMPENSATED`.
- Second compensation call returns 200 `compensatedNow=false`, sagaStatus `COMPENSATED`, audit outcome `ALREADY_COMPENSATED` (idempotent terminal).
- Seeded `COMPLETED`/order `CONFIRMED` rejection returns 409 `ORDER_STATE_CONFLICT`, audit outcome `REJECTED_COMPLETED`; confirmed order remains unchanged.
- Validation error invalid reason returns 400; missing order returns 404; scope separation (invoice client on compensate) 403.

### ECJ warning audit (actually run)

```text
ECJ_ORDER_RC=0
ecj_warnings=0 ecj_errors=0
```

Command:
```bash
java -jar "$ECJ" -21 -proc:none -cp "$CP" -d /tmp/ecj-order   -warn:+resource,+unused $(find src/main/java src/test/java -name '*.java' | sort)
```
No `@SuppressWarnings` added; Gradle remains `-Xlint:all -Werror` and Checkstyle `maxWarnings=0`.

### Honest scope/validation notes

- The integration test uses real Keycloak **client-credentials service clients** named `invoice-service` and `saga-recovery-worker`; actual `invoice-service` HTTP caller code will be implemented in slice `34` and full black-box E2E in `38`. This is not claimed as invoice-service end-to-end yet.
- The test recovers seeded saga rows with no downstream reservation/payment IDs, so it validates state transition/audit/idempotency/security without needing inventory/payment running. The downstream refund/release code path is the same `InventoryPaymentClient` already validated against real inventory/payment in reference `28`; an induced live `COMPENSATING` failure over real HTTP should be added in chaos/E2E slice `38`/`60` rather than claiming it here.
- First test run failed because the test expected 403 for malformed JWT string `not-a-jwt`; actual Spring resource server returns 401 UNAUTHENTICATED. Corrected test assertion to 401 (security behavior is correct). No production code was weakened.
- No files removed; no cloud resource/credential used; no new external dependency added.

## Manual local operation

- For local callers:
  - Issue service token from Keycloak confidential client with scope `orders.internal.reference` or `orders.internal.compensate` and audience `order-service`.
  - `curl -H "Authorization: Bearer $TOKEN" http://127.0.0.1:8080/internal/v1/orders/ord_x/reference`
  - `curl -X POST -H "Authorization: Bearer $TOKEN" -H "Content-Type: application/json" -H "X-Correlation-Id: corr-recovery-1" -d '{"reason":"RECOVERY_RETRY"}' http://127.0.0.1:8080/internal/v1/orders/ord_x/compensate`
- Query audit rows: `SELECT order_id, action, actor_ref, reason, outcome, created_at FROM order_internal_actions ORDER BY created_at DESC;`
- Never route `/internal/**` through public ALB/API Gateway/CloudFront; production edge config and deny tests belong to Terraform runtime slice `46`/`47`.

## Next flow

This slice is `29`. Next reference-creation/apply flow is **`30-ORDER-SERVICE_HISTORY_AND_LIST_API_FULL_REFERENCE.md`** (order history/list cursor/filter API with own/read.all ownership and real PostgreSQL tests), then continue `31`–`65` in strict canonical order. Deployment remains blocked until all mandatory feature/deployment report gates pass; no cloud deployment approved here.
