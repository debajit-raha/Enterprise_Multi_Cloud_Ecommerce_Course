# 30 — Order Service History and List API Full Reference

> **Reference order:** 30 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/30-ORDER-SERVICE_HISTORY_AND_LIST_API_FULL_REFERENCE.md`
> **Service/scope:** `order-service` read APIs for order list/filter/cursor and transition history
> **Slice:** Implements blueprint `GET /v1/orders` cursor/status/customer/date filtering with `orders.read.own` ownership vs `orders.read.all`, `GET /v1/orders/{orderId}/history` transition history with actor/reason, append-only history persistence on create/cancel/confirm/fail, OpenAPI contract, real Keycloak + PostgreSQL integration tests.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `29-ORDER-SERVICE_INTERNAL_REFERENCE_AND_COMPENSATION_ENDPOINTS_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `31-INVENTORY-SERVICE_RESERVATION_EXPIRY_WORKER_SLICE_FULL_REFERENCE.md`

## Start here — real-life analogy, why it matters, and numbered visual map (reference 30)

**Analogy in plain words:** The order book gets a diary (order_status_history) that appends a line at every status change, and an index-card box for browsing orders. Index cards use a last-seen bookmark (keyset cursor) rather than counting from the front.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Order diary | **order_status_history table append-only transitions** | Every status change recorded with reason/actor/time. | History gaps; impossible to audit journey. |
| Index-card browsing | **GET /v1/orders filters + keyset cursor pagination** | Stable, efficient listing by status/customer/date range. | Slow offset pagination/duplicates. |
| Own vs all cards | **orders.read.own vs orders.read.all ownership** | Customers see own orders; admin sees all; filters validated. | IDOR/data leak or broken admin listing. |
| History endpoint | **GET /v1/orders/{id}/history with ownership check** | Shows full transition timeline for authorized viewer. | Lost/unauthorized visibility. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply V4 migration/backfill, domain/controller/repository/service changes, OpenAPI, tests. | Adds history and listing APIs with ownership/filter validation. | Build passes; migration V4 applied in test. |
| 2 | Run order list/history integration test with real Keycloak + PostgreSQL. | Proves own/all visibility, filters, cursor and history transitions. | orderListSupportsOwnershipFiltersCursorAndHistoryTransitions PASSED. |
| 3 | Check invalid filter/cursor returns 400 Problem Details. | Confirms validation behavior. | 400 INVALID_REQUEST/MISSING_PARAMETER. |
| 4 | Check cross-customer access blocked. | Confirms IDOR control. | 403 FORBIDDEN. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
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
    S1["1. Create/cancel/saga changes append status history row"]:::step
    S2["2. GET /v1/orders filters + keyset cursor"]:::data
    S3["3. Ownership enforced; read.all optional"]:::security
    S4["4. GET history returns ordered transitions"]:::verify
    S5["5. Real Keycloak/Postgres test proves filters/cursor/IDOR"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** order list with keyset cursor/filter/ownership, history endpoint with ownership, append-only `order_status_history` migration + history writes from create/cancel/confirm/fail, OpenAPI changes, real integration tests.
- **OPTIONAL COMPARISON LAB:** none. Offset pagination/Denormalized search/Elasticsearch not added; keyset pagination remains SQL/JdbcTemplate explicit query.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** exposing raw history without ownership, bypassing append-only history semantics, modifying historical rows in place, granting `orders.internal.*` scopes to customer clients.
- **Removed files:** None.

## Endpoint behavior

- `GET /v1/orders?status=&customerRef=&from=&to=&limit=&cursor=`:
  - Requires `orders.read.own` or `orders.read.all`.
  - `read.own`: customerRef filter is forced to authenticated customer; requesting another customerRef returns 403; only own orders returned.
  - `read.all`: may filter optional customerRef, status/date and see all matching orders.
  - `status` validated enum; `from`/`to` ISO-8601 instants with from<=to; `limit` 1..100 default 20; cursor base64url `createdAt|orderId`; keyset `(created_at, id) < (cursor)` ordered `created_at DESC, id DESC`; returns `nextCursor` when more rows exist.
- `GET /v1/orders/{orderId}/history`: returns ordered transition list `orderId,status,occurredAt,reason,actorRef`; requires own/read.all ownership; 404 unknown order; 403 cross-customer.
- History writes: order create → `PENDING_PAYMENT/CREATED/customerRef`; cancel → `CANCELLED/<request.reason>/customerRef`; checkout confirm/fail → `CONFIRMED/CHECKOUT_CONFIRMED/checkout-saga` or `FAILED/<reasonCode>/checkout-saga`. Existing orders backfilled `BACKFILL/SYSTEM`.

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
├── contracts/openapi/order-service.openapi.yaml                 # UPDATED: list + history paths/schemas
└── services/order-service/
    ├── gradle.lockfile                                        # REFERENCE CHECK
    └── src/
        ├── main/resources/db/migration/V4__add_order_status_history.sql # NEW
        ├── main/java/com/example/ecommerce/order/
        │   ├── api/OrderPageResponse.java                     # NEW
        │   ├── api/OrderHistoryResponse.java                  # NEW
        │   ├── api/OrderController.java                       # UPDATED
        │   ├── config/SecurityConfig.java                     # UPDATED
        │   ├── domain/OrderPage.java                          # NEW
        │   ├── domain/OrderStatusHistory.java                 # NEW
        │   ├── repository/OrderRepository.java                # UPDATED
        │   ├── repository/JdbcOrderRepository.java            # UPDATED
        │   ├── service/OrderService.java                      # UPDATED
        │   └── saga/CheckoutSagaStateService.java             # UPDATED: actor/reason history calls
        └── test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java # UPDATED
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/contracts/openapi/order-service.openapi.yaml` | UPDATED | Adds GET /v1/orders list path (status/customerRef/from/to/limit/cursor with own/read.all security) and GET /v1/orders/{orderId}/history, plus OrderPageResponse/OrderHistoryResponse schemas; preserves internal endpoints from 29. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V4__add_order_status_history.sql` | NEW | Adds append-only order_status_history table with FK/status check/index and backfills existing orders as BACKFILL/SYSTEM. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStatusHistory.java` | NEW | History projection record (orderId,status,occurredAt,reason,actorRef). |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderPage.java` | NEW | Paged order projection record (orders,nextCursor). |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderPageResponse.java` | NEW | API response wrapper for order page + nextCursor. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderHistoryResponse.java` | NEW | API response record for history transition item. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java` | UPDATED | Adds GET /v1/orders and GET /v1/orders/{orderId}/history mappings; existing create/get/cancel unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java` | UPDATED | Adds keyset search/findHistory and reason/actor arguments on transition writes for history audit evidence. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java` | UPDATED | Implements dynamic keyset list query by customer/status/date/cursor, history insert on create/cancel/confirm/fail, history read. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java` | UPDATED | Adds listOrders ownership/filter/cursor validation and getOrderHistory ownership check; cancel passes reason/actor to repository history. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java` | UPDATED | Updates confirmation/failure repository calls with history actor `checkout-saga` and reason code. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java` | UPDATED | Adds GET /v1/orders and GET /v1/orders/*/history scope matchers (own/read.all) while preserving internal exact scopes and denyAll. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java` | UPDATED | Adds cust_history_a/b users/tokens and orderListSupportsOwnershipFiltersCursorAndHistoryTransitions real Keycloak+PostgreSQL test for ownership, customerRef read.all filter, cursor pagination, status/date validation, cancel history and cross-customer 403. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile` | REFERENCE CHECK | No new dependency; validated with --write-locks clean build. |

## Complete file contents (copy-paste full files)

### File 30.1: `04_APPLICATION/ecommerce-platform/contracts/openapi/order-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/order-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/order-service.openapi.yaml`

Status: `UPDATED` — Adds GET /v1/orders list path (status/customerRef/from/to/limit/cursor with own/read.all security) and GET /v1/orders/{orderId}/history, plus OrderPageResponse/OrderHistoryResponse schemas; preserves internal endpoints from 29.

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
    get:
      operationId: listOrders
      summary: List orders with ownership, filters and cursor pagination
      security:
      - oauth2:
        - orders.read.own
      - oauth2:
        - orders.read.all
      parameters:
      - name: status
        in: query
        required: false
        schema:
          type: string
          enum:
          - PENDING_PAYMENT
          - CONFIRMED
          - FULFILLING
          - COMPLETED
          - FAILED
          - CANCELLED
      - name: customerRef
        in: query
        required: false
        schema:
          type: string
      - name: from
        in: query
        required: false
        schema:
          type: string
          format: date-time
      - name: to
        in: query
        required: false
        schema:
          type: string
          format: date-time
      - name: limit
        in: query
        required: false
        schema:
          type: integer
          minimum: 1
          maximum: 100
          default: 20
      - name: cursor
        in: query
        required: false
        schema:
          type: string
      responses:
        '200':
          description: Order page
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/OrderPageResponse'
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
  /v1/orders/{orderId}/history:
    get:
      operationId: getOrderHistory
      summary: Order state transition history (own or read.all)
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
          description: Order history
          content:
            application/json:
              schema:
                type: array
                items:
                  $ref: '#/components/schemas/OrderHistoryResponse'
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
    OrderHistoryResponse:
      type: object
      required:
      - orderId
      - status
      - occurredAt
      - reason
      - actorRef
      properties:
        orderId:
          type: string
        status:
          type: string
        occurredAt:
          type: string
          format: date-time
        reason:
          type: string
        actorRef:
          type: string
      additionalProperties: false
    OrderPageResponse:
      type: object
      required:
      - orders
      - nextCursor
      properties:
        orders:
          type: array
          items:
            $ref: '#/components/schemas/OrderResponse'
        nextCursor:
          type:
          - string
          - 'null'
      additionalProperties: false
```

### File 30.2: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V4__add_order_status_history.sql`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V4__add_order_status_history.sql`

Full application-repository-relative path: `services/order-service/src/main/resources/db/migration/V4__add_order_status_history.sql`

Status: `NEW` — Adds append-only order_status_history table with FK/status check/index and backfills existing orders as BACKFILL/SYSTEM.

```sql
-- Append-only transition history for order read API (GET /v1/orders/{orderId}/history).
CREATE TABLE order_status_history (
    id BIGSERIAL PRIMARY KEY,
    order_id VARCHAR(64) NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    status VARCHAR(32) NOT NULL,
    reason VARCHAR(128) NOT NULL,
    actor_ref VARCHAR(128) NOT NULL,
    occurred_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT ck_order_history_status CHECK (
        status IN ('PENDING_PAYMENT', 'CONFIRMED', 'FULFILLING', 'COMPLETED', 'FAILED', 'CANCELLED')
    )
);

CREATE INDEX idx_order_history_order ON order_status_history (order_id, occurred_at, id);

INSERT INTO order_status_history (order_id, status, reason, actor_ref, occurred_at)
SELECT id, status, 'BACKFILL', 'SYSTEM', created_at FROM orders;
```

### File 30.3: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStatusHistory.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStatusHistory.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStatusHistory.java`

Status: `NEW` — History projection record (orderId,status,occurredAt,reason,actorRef).

```java
package com.example.ecommerce.order.domain;

import java.time.Instant;

public record OrderStatusHistory(
        String orderId,
        String status,
        Instant occurredAt,
        String reason,
        String actorRef) {
}
```

### File 30.4: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderPage.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderPage.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderPage.java`

Status: `NEW` — Paged order projection record (orders,nextCursor).

```java
package com.example.ecommerce.order.domain;

import java.util.List;

public record OrderPage(List<Order> orders, String nextCursor) {
}
```

### File 30.5: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderPageResponse.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderPageResponse.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderPageResponse.java`

Status: `NEW` — API response wrapper for order page + nextCursor.

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.OrderPage;

import java.util.List;

public record OrderPageResponse(List<OrderResponse> orders, String nextCursor) {
    public static OrderPageResponse from(OrderPage page) {
        return new OrderPageResponse(
                page.orders().stream().map(OrderResponse::from).toList(),
                page.nextCursor());
    }
}
```

### File 30.6: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderHistoryResponse.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderHistoryResponse.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderHistoryResponse.java`

Status: `NEW` — API response record for history transition item.

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.OrderStatusHistory;

import java.time.Instant;

public record OrderHistoryResponse(
        String orderId,
        String status,
        Instant occurredAt,
        String reason,
        String actorRef) {
    public static OrderHistoryResponse from(OrderStatusHistory history) {
        return new OrderHistoryResponse(
                history.orderId(), history.status(), history.occurredAt(),
                history.reason(), history.actorRef());
    }
}
```

### File 30.7: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

Status: `UPDATED` — Adds GET /v1/orders and GET /v1/orders/{orderId}/history mappings; existing create/get/cancel unchanged.

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.saga.CheckoutSagaOrchestrator;
import com.example.ecommerce.order.security.OrderActor;
import com.example.ecommerce.order.service.OrderService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

import java.util.List;

@RestController
@RequestMapping("/v1/orders")
public class OrderController {
    private final OrderService orderService;
    private final CheckoutSagaOrchestrator checkoutSagaOrchestrator;

    public OrderController(OrderService orderService, CheckoutSagaOrchestrator checkoutSagaOrchestrator) {
        this.orderService = orderService;
        this.checkoutSagaOrchestrator = checkoutSagaOrchestrator;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public OrderResponse createOrder(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateOrderRequest request,
            JwtAuthenticationToken authentication) {
        Order order = orderService.createOrder(request, idempotencyKey, OrderActor.from(authentication));
        Order result = checkoutSagaOrchestrator.orchestrateIfEnabled(order);
        return OrderResponse.from(result);
    }

    @GetMapping
    public OrderPageResponse listOrders(
            @RequestParam(value = "status", required = false) String status,
            @RequestParam(value = "customerRef", required = false) String customerRef,
            @RequestParam(value = "from", required = false) String from,
            @RequestParam(value = "to", required = false) String to,
            @RequestParam(value = "limit", defaultValue = "20") int limit,
            @RequestParam(value = "cursor", required = false) String cursor,
            JwtAuthenticationToken authentication) {
        return OrderPageResponse.from(orderService.listOrders(
                customerRef, status, from, to, limit, cursor, OrderActor.from(authentication)));
    }

    @GetMapping("/{orderId}")
    public OrderResponse getOrder(
            @PathVariable("orderId") String orderId,
            JwtAuthenticationToken authentication) {
        return OrderResponse.from(orderService.getOrder(orderId, OrderActor.from(authentication)));
    }

    @GetMapping("/{orderId}/history")
    public List<OrderHistoryResponse> getOrderHistory(
            @PathVariable("orderId") String orderId,
            JwtAuthenticationToken authentication) {
        return orderService.getOrderHistory(orderId, OrderActor.from(authentication)).stream()
                .map(OrderHistoryResponse::from)
                .toList();
    }

    @PostMapping("/{orderId}/cancel")
    public OrderResponse cancelOrder(
            @PathVariable("orderId") String orderId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CancelOrderRequest request,
            JwtAuthenticationToken authentication) {
        Order order = orderService.cancelOrder(orderId, idempotencyKey, request, OrderActor.from(authentication));
        return OrderResponse.from(order);
    }
}
```

### File 30.8: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java`

Status: `UPDATED` — Adds keyset search/findHistory and reason/actor arguments on transition writes for history audit evidence.

```java
package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.domain.OrderStatusHistory;
import com.example.ecommerce.order.outbox.OutboxEvent;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface OrderRepository {
    Optional<Order> findById(String orderId);

    Optional<Order> findByIdForUpdate(String orderId);

    Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey);

    List<Order> search(
            String customerRef,
            OrderStatus status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorOrderId,
            int limit);

    List<OrderStatusHistory> findHistory(String orderId);

    void insert(Order order, OutboxEvent event);

    void updateCancellation(Order order, OutboxEvent event, String reason, String actorRef);

    void updateConfirmation(Order order, OutboxEvent event, String actorRef);

    void updateFailure(Order order, OutboxEvent event, String reason, String actorRef);
}
```

### File 30.9: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java`

Status: `UPDATED` — Implements dynamic keyset list query by customer/status/date/cursor, history insert on create/cancel/confirm/fail, history read.

```java
package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.domain.OrderStatusHistory;
import com.example.ecommerce.order.outbox.OutboxEvent;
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
public class JdbcOrderRepository implements OrderRepository {
    private static final String ORDER_COLUMNS = """
            id, customer_ref, status, total_amount_minor, currency, idempotency_key, request_hash,
            correlation_id, cancel_idempotency_key, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcOrderRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<Order> findById(String orderId) {
        return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ?", orderId);
    }

    @Override
    public Optional<Order> findByIdForUpdate(String orderId) {
        return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ? FOR UPDATE", orderId);
    }

    @Override
    public Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey) {
        return findOne("SELECT " + ORDER_COLUMNS
                + " FROM orders WHERE customer_ref = ? AND idempotency_key = ?", customerRef, idempotencyKey);
    }

    @Override
    public void insert(Order order, OutboxEvent event) {
        OffsetDateTime now = toOffsetDateTime(order.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO orders (
                            id, customer_ref, status, total_amount_minor, currency, idempotency_key,
                            request_hash, correlation_id, cancel_idempotency_key, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                order.id(), order.customerRef(), order.status().name(), order.totalAmountMinor(),
                order.currency(), order.idempotencyKey(), order.requestHash(), order.correlationId(),
                order.cancelIdempotencyKey(), now, toOffsetDateTime(order.updatedAt()), order.version());
        for (OrderLine line : order.lines()) {
            jdbcTemplate.update("""
                            INSERT INTO order_lines (
                                order_id, sku, quantity, unit_price_minor, currency, line_total_minor, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?)
                            """,
                    order.id(), line.sku(), line.quantity(), line.unitPriceMinor(), order.currency(),
                    line.lineTotalMinor(), now);
        }
        insertHistory(order.id(), order.status().name(), "CREATED", order.customerRef(), order.createdAt());
        insertOutbox(event);
    }

    @Override
    public void updateCancellation(Order order, OutboxEvent event, String reason, String actorRef) {
        int updated = jdbcTemplate.update("""
                        UPDATE orders
                        SET status = ?, cancel_idempotency_key = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                order.status().name(), order.cancelIdempotencyKey(), toOffsetDateTime(order.updatedAt()),
                order.version(), order.id(), order.version() - 1);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for order " + order.id());
        }
        insertHistory(order.id(), order.status().name(), reason, actorRef, order.updatedAt());
        insertOutbox(event);
    }

    @Override
    public void updateConfirmation(Order order, OutboxEvent event, String actorRef) {
        updateStatus(order, event, "CHECKOUT_CONFIRMED", actorRef);
    }

    @Override
    public void updateFailure(Order order, OutboxEvent event, String reason, String actorRef) {
        updateStatus(order, event, reason, actorRef);
    }

    private void updateStatus(Order order, OutboxEvent event, String reason, String actorRef) {
        int updated = jdbcTemplate.update("""
                        UPDATE orders
                        SET status = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                order.status().name(), toOffsetDateTime(order.updatedAt()),
                order.version(), order.id(), order.version() - 1);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for order " + order.id());
        }
        insertHistory(order.id(), order.status().name(), reason, actorRef, order.updatedAt());
        insertOutbox(event);
    }

    @Override
    public List<Order> search(
            String customerRef,
            OrderStatus status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorOrderId,
            int limit) {
        StringBuilder sql = new StringBuilder("SELECT " + ORDER_COLUMNS + " FROM orders WHERE 1 = 1");
        List<Object> args = new ArrayList<>();
        if (customerRef != null) {
            sql.append(" AND customer_ref = ?");
            args.add(customerRef);
        }
        if (status != null) {
            sql.append(" AND status = ?");
            args.add(status.name());
        }
        if (from != null) {
            sql.append(" AND created_at >= ?");
            args.add(toOffsetDateTime(from));
        }
        if (to != null) {
            sql.append(" AND created_at <= ?");
            args.add(toOffsetDateTime(to));
        }
        if (cursorCreatedAt != null && cursorOrderId != null) {
            sql.append(" AND (created_at, id) < (?, ?)");
            args.add(toOffsetDateTime(cursorCreatedAt));
            args.add(cursorOrderId);
        }
        sql.append(" ORDER BY created_at DESC, id DESC LIMIT ?");
        args.add(limit);
        List<OrderHeader> headers = jdbcTemplate.query(sql.toString(),
                (rs, rowNum) -> mapHeader(rs), args.toArray());
        List<Order> orders = new ArrayList<>();
        for (OrderHeader header : headers) {
            List<OrderLine> lines = jdbcTemplate.query("""
                            SELECT sku, quantity, unit_price_minor, line_total_minor
                            FROM order_lines WHERE order_id = ? ORDER BY id
                            """,
                    (rs, rowNum) -> new OrderLine(
                            rs.getString("sku"), rs.getInt("quantity"),
                            rs.getLong("unit_price_minor"), rs.getLong("line_total_minor")),
                    header.id());
            orders.add(header.toOrder(lines));
        }
        return orders;
    }

    @Override
    public List<OrderStatusHistory> findHistory(String orderId) {
        return jdbcTemplate.query("""
                        SELECT order_id, status, occurred_at, reason, actor_ref
                        FROM order_status_history
                        WHERE order_id = ?
                        ORDER BY occurred_at ASC, id ASC
                        """,
                (rs, rowNum) -> new OrderStatusHistory(
                        rs.getString("order_id"),
                        rs.getString("status"),
                        toInstant(rs.getObject("occurred_at", OffsetDateTime.class)),
                        rs.getString("reason"),
                        rs.getString("actor_ref")),
                orderId);
    }

    private void insertHistory(
            String orderId, String status, String reason, String actorRef, Instant occurredAt) {
        jdbcTemplate.update("""
                        INSERT INTO order_status_history (order_id, status, reason, actor_ref, occurred_at)
                        VALUES (?, ?, ?, ?, ?)
                        """,
                orderId, status, truncate(reason, 128), truncate(actorRef, 128),
                toOffsetDateTime(occurredAt));
    }

    private static String truncate(String value, int max) {
        if (value == null || value.isBlank()) {
            return "UNKNOWN";
        }
        return value.length() <= max ? value : value.substring(0, max);
    }

    private Optional<Order> findOne(String sql, Object... args) {
        List<OrderHeader> headers = jdbcTemplate.query(sql, (rs, rowNum) -> mapHeader(rs), args);
        if (headers.isEmpty()) {
            return Optional.empty();
        }
        OrderHeader header = headers.getFirst();
        List<OrderLine> lines = jdbcTemplate.query("""
                        SELECT sku, quantity, unit_price_minor, line_total_minor
                        FROM order_lines
                        WHERE order_id = ?
                        ORDER BY id
                        """,
                (rs, rowNum) -> new OrderLine(
                        rs.getString("sku"),
                        rs.getInt("quantity"),
                        rs.getLong("unit_price_minor"),
                        rs.getLong("line_total_minor")),
                header.id());
        return Optional.of(header.toOrder(lines));
    }

    private static OrderHeader mapHeader(ResultSet rs) throws SQLException {
        return new OrderHeader(
                rs.getString("id"),
                rs.getString("customer_ref"),
                OrderStatus.valueOf(rs.getString("status")),
                rs.getLong("total_amount_minor"),
                rs.getString("currency"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                rs.getString("cancel_idempotency_key"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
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

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }

    private record OrderHeader(
            String id,
            String customerRef,
            OrderStatus status,
            long totalAmountMinor,
            String currency,
            String idempotencyKey,
            String requestHash,
            String correlationId,
            String cancelIdempotencyKey,
            Instant createdAt,
            Instant updatedAt,
            long version) {

        Order toOrder(List<OrderLine> lines) {
            return new Order(id, customerRef, status, totalAmountMinor, currency, idempotencyKey,
                    requestHash, correlationId, cancelIdempotencyKey, createdAt, updatedAt, version, lines);
        }
    }
}
```

### File 30.10: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java`

Status: `UPDATED` — Adds listOrders ownership/filter/cursor validation and getOrderHistory ownership check; cancel passes reason/actor to repository history.

```java
package com.example.ecommerce.order.service;

import com.example.ecommerce.order.api.CancelOrderRequest;
import com.example.ecommerce.order.api.CreateOrderRequest;
import com.example.ecommerce.order.domain.IdempotencyConflictException;
import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.domain.OrderPage;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.domain.OrderStatusHistory;
import com.example.ecommerce.order.outbox.OrderEventFactory;
import com.example.ecommerce.order.outbox.OutboxEvent;
import com.example.ecommerce.order.repository.OrderRepository;
import com.example.ecommerce.order.security.OrderActor;
import com.example.ecommerce.order.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.time.format.DateTimeParseException;
import java.util.Base64;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

@Service
public class OrderService {
    private final OrderRepository repository;
    private final OrderEventFactory eventFactory;
    private final Clock clock;

    public OrderService(OrderRepository repository, OrderEventFactory eventFactory, Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.clock = clock;
    }

    @Transactional
    public Order createOrder(CreateOrderRequest request, String idempotencyKey, OrderActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String customerRef = request.customerRef().trim();
        actor.requireOwnership(customerRef);
        String currency = request.currency().trim();
        List<OrderLine> lines = buildLines(request.lines());
        long totalAmountMinor = total(lines);
        String requestHash = requestHash(customerRef, currency, lines);

        Optional<Order> existing = repository.findByCustomerRefAndIdempotencyKey(customerRef, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different request payload");
            }
            return existing.get();
        }

        Instant now = clock.instant();
        Order order = new Order(
                "ord_" + UUID.randomUUID().toString().replace("-", ""),
                customerRef,
                OrderStatus.PENDING_PAYMENT,
                totalAmountMinor,
                currency,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                null,
                now,
                now,
                0,
                lines);
        OutboxEvent event = eventFactory.orderPlaced(order);
        repository.insert(order, event);
        return order;
    }

    @Transactional(readOnly = true)
    public Order getOrder(String orderId, OrderActor actor) {
        Order order = repository.findById(orderId).orElseThrow(() -> new OrderNotFoundException(orderId));
        actor.requireReadAccess(order.customerRef());
        return order;
    }

    @Transactional(readOnly = true)
    public OrderPage listOrders(
            String customerRefFilter,
            String statusFilter,
            String fromText,
            String toText,
            int limit,
            String cursorText,
            OrderActor actor) {
        if (limit < 1 || limit > 100) {
            throw new IllegalArgumentException("limit must be between 1 and 100");
        }
        String effectiveCustomerRef;
        if (actor.canReadAll()) {
            effectiveCustomerRef = trimToNull(customerRefFilter);
        } else {
            if (StringUtils.hasText(customerRefFilter)
                    && !customerRefFilter.trim().equals(actor.customerRef())) {
                throw new com.example.ecommerce.order.domain.OrderAccessDeniedException(
                        "Authenticated customer can only list own orders");
            }
            effectiveCustomerRef = actor.customerRef();
        }
        OrderStatus status = null;
        if (StringUtils.hasText(statusFilter)) {
            try {
                status = OrderStatus.valueOf(statusFilter.trim().toUpperCase());
            } catch (IllegalArgumentException ex) {
                throw new IllegalArgumentException("status must be a valid order status", ex);
            }
        }
        Instant from = parseOptionalInstant(fromText, "from");
        Instant to = parseOptionalInstant(toText, "to");
        if (from != null && to != null && from.isAfter(to)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        Cursor cursor = decodeCursor(cursorText);
        int fetchLimit = limit + 1;
        List<Order> rows = repository.search(
                effectiveCustomerRef, status, from, to,
                cursor.createdAt(), cursor.orderId(), fetchLimit);
        boolean hasMore = rows.size() > limit;
        List<Order> page = hasMore ? rows.subList(0, limit) : rows;
        String nextCursor = hasMore ? encodeCursor(page.getLast()) : null;
        return new OrderPage(List.copyOf(page), nextCursor);
    }

    @Transactional(readOnly = true)
    public List<OrderStatusHistory> getOrderHistory(String orderId, OrderActor actor) {
        Order order = repository.findById(orderId).orElseThrow(() -> new OrderNotFoundException(orderId));
        actor.requireReadAccess(order.customerRef());
        return repository.findHistory(orderId);
    }

    @Transactional
    public Order cancelOrder(
            String orderId, String idempotencyKey, CancelOrderRequest request, OrderActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        Order current = repository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        actor.requireOwnership(current.customerRef());
        if (current.status() == OrderStatus.CANCELLED && key.equals(current.cancelIdempotencyKey())) {
            return current;
        }
        if (!current.status().canTransitionTo(OrderStatus.CANCELLED)) {
            throw new OrderStateConflictException(
                    "Order " + orderId + " cannot be cancelled from state " + current.status());
        }
        Instant now = clock.instant();
        Order cancelled = new Order(
                current.id(),
                current.customerRef(),
                OrderStatus.CANCELLED,
                current.totalAmountMinor(),
                current.currency(),
                current.idempotencyKey(),
                current.requestHash(),
                current.correlationId(),
                key,
                current.createdAt(),
                now,
                current.version() + 1,
                current.lines());
        OutboxEvent event = eventFactory.orderCancelled(cancelled, request.reason().trim());
        repository.updateCancellation(cancelled, event, request.reason().trim(), actor.customerRef());
        return cancelled;
    }

    private static Instant parseOptionalInstant(String value, String name) {
        if (!StringUtils.hasText(value)) {
            return null;
        }
        try {
            return Instant.parse(value.trim());
        } catch (DateTimeParseException ex) {
            throw new IllegalArgumentException(name + " must be an ISO-8601 instant", ex);
        }
    }

    private static String encodeCursor(Order order) {
        String raw = order.createdAt().toString() + "|" + order.id();
        return Base64.getUrlEncoder().withoutPadding().encodeToString(raw.getBytes(StandardCharsets.UTF_8));
    }

    private static Cursor decodeCursor(String cursor) {
        if (!StringUtils.hasText(cursor)) {
            return new Cursor(null, null);
        }
        try {
            String raw = new String(Base64.getUrlDecoder().decode(cursor.trim()), StandardCharsets.UTF_8);
            int separator = raw.indexOf('|');
            if (separator <= 0 || separator == raw.length() - 1) {
                throw new IllegalArgumentException("cursor is malformed");
            }
            Instant createdAt = Instant.parse(raw.substring(0, separator));
            return new Cursor(createdAt, raw.substring(separator + 1));
        } catch (IllegalArgumentException | DateTimeParseException ex) {
            throw new IllegalArgumentException("cursor is invalid", ex);
        }
    }

    private static String trimToNull(String value) {
        return StringUtils.hasText(value) ? value.trim() : null;
    }

    private record Cursor(Instant createdAt, String orderId) {
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static List<OrderLine> buildLines(List<CreateOrderRequest.OrderLineRequest> requestLines) {
        List<OrderLine> lines = new ArrayList<>();
        Set<String> skus = new HashSet<>();
        for (CreateOrderRequest.OrderLineRequest requestLine : requestLines) {
            String sku = requestLine.sku().trim();
            if (!skus.add(sku)) {
                throw new IllegalArgumentException("Duplicate SKU in order: " + sku);
            }
            long lineTotal;
            try {
                lineTotal = Math.multiplyExact((long) requestLine.quantity(), requestLine.unitPriceMinor());
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Line total overflow for SKU " + sku, ex);
            }
            lines.add(new OrderLine(sku, requestLine.quantity(), requestLine.unitPriceMinor(), lineTotal));
        }
        return lines;
    }

    private static long total(List<OrderLine> lines) {
        long total = 0;
        for (OrderLine line : lines) {
            try {
                total = Math.addExact(total, line.lineTotalMinor());
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Order total overflow", ex);
            }
        }
        return total;
    }

    private static String requestHash(String customerRef, String currency, List<OrderLine> lines) {
        StringBuilder canonical = new StringBuilder(customerRef).append('|').append(currency);
        for (OrderLine line : lines) {
            canonical.append('|')
                    .append(line.sku())
                    .append(':')
                    .append(line.quantity())
                    .append(':')
                    .append(line.unitPriceMinor());
        }
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(canonical.toString().getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
```

### File 30.11: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java`

Status: `UPDATED` — Updates confirmation/failure repository calls with history actor `checkout-saga` and reason code.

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
            orderRepository.updateConfirmation(confirmed, event, "checkout-saga");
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
            orderRepository.updateFailure(failed, event, reasonCode, "checkout-saga");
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

### File 30.12: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java`

Full application-repository-relative path: `services/order-service/src/main/java/com/example/ecommerce/order/config/SecurityConfig.java`

Status: `UPDATED` — Adds GET /v1/orders and GET /v1/orders/*/history scope matchers (own/read.all) while preserving internal exact scopes and denyAll.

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
                        .requestMatchers(HttpMethod.GET, "/v1/orders")
                        .hasAnyAuthority("SCOPE_orders.read.own", "SCOPE_orders.read.all")
                        .requestMatchers(HttpMethod.GET, "/v1/orders/*/history")
                        .hasAnyAuthority("SCOPE_orders.read.own", "SCOPE_orders.read.all")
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

### File 30.13: `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Full application-repository-relative path: `services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Status: `UPDATED` — Adds cust_history_a/b users/tokens and orderListSupportsOwnershipFiltersCursorAndHistoryTransitions real Keycloak+PostgreSQL test for ownership, customerRef read.all filter, cursor pagination, status/date validation, cancel history and cross-customer 403.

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
    static String historyAToken;
    static String historyBToken;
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
        createUser(adminAccessToken, "cust_history_a", "history-a-pass");
        createUser(adminAccessToken, "cust_history_b", "history-b-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_CUSTOMER_REF, "admin-pass",
                "openid orders.write orders.read.own orders.read.all");
        customerAToken = passwordToken(AUDIENCE, "cust_security_a", "customer-a-pass",
                "openid orders.write orders.read.own");
        customerBToken = passwordToken(AUDIENCE, "cust_security_b", "customer-b-pass",
                "openid orders.write orders.read.own");
        auditorToken = passwordToken(AUDIENCE, "cust_auditor", "auditor-pass", "openid orders.read.all");
        writerOnlyToken = passwordToken(AUDIENCE, "cust_writer", "writer-pass", "openid orders.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_CUSTOMER_REF, "admin-pass", "openid");
        historyAToken = passwordToken(AUDIENCE, "cust_history_a", "history-a-pass",
                "openid orders.write orders.read.own");
        historyBToken = passwordToken(AUDIENCE, "cust_history_b", "history-b-pass",
                "openid orders.write orders.read.own");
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
    void orderListSupportsOwnershipFiltersCursorAndHistoryTransitions() throws Exception {
        HttpResponse<String> first = postWithToken("/v1/orders", "history-idem-a1", historyAToken,
                "corr-history-a1", """
                        {"customerRef":"cust_history_a","currency":"USD",
                         "lines":[{"sku":"SKU-HIST-A1","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, first.statusCode(), first.body());
        String orderA1 = JsonPath.read(first.body(), "$.orderId");
        HttpResponse<String> second = postWithToken("/v1/orders", "history-idem-a2", historyAToken,
                "corr-history-a2", """
                        {"customerRef":"cust_history_a","currency":"USD",
                         "lines":[{"sku":"SKU-HIST-A2","quantity":1,"unitPriceMinor":200}]}
                        """);
        assertEquals(201, second.statusCode(), second.body());
        String orderA2 = JsonPath.read(second.body(), "$.orderId");
        HttpResponse<String> other = postWithToken("/v1/orders", "history-idem-b1", historyBToken,
                "corr-history-b1", """
                        {"customerRef":"cust_history_b","currency":"EUR",
                         "lines":[{"sku":"SKU-HIST-B1","quantity":1,"unitPriceMinor":300}]}
                        """);
        assertEquals(201, other.statusCode(), other.body());
        String orderB1 = JsonPath.read(other.body(), "$.orderId");

        HttpResponse<String> pageOne = getWithToken("/v1/orders?limit=1", historyAToken);
        assertEquals(200, pageOne.statusCode(), pageOne.body());
        assertEquals(1, ((List<?>) JsonPath.read(pageOne.body(), "$.orders")).size());
        String cursor = JsonPath.read(pageOne.body(), "$.nextCursor");
        assertNotNull(cursor);
        HttpResponse<String> pageTwo = getWithToken(
                "/v1/orders?limit=1&cursor=" + URLEncoder.encode(cursor, StandardCharsets.UTF_8),
                historyAToken);
        assertEquals(200, pageTwo.statusCode(), pageTwo.body());
        List<String> allOwnIds = List.of(
                JsonPath.read(pageOne.body(), "$.orders[0].orderId"),
                JsonPath.read(pageTwo.body(), "$.orders[0].orderId"));
        assertTrue(allOwnIds.contains(orderA1) && allOwnIds.contains(orderA2));
        assertTrue(!allOwnIds.contains(orderB1));

        HttpResponse<String> foreignFilter = getWithToken(
                "/v1/orders?customerRef=cust_history_b", historyAToken);
        assertEquals(403, foreignFilter.statusCode(), foreignFilter.body());

        HttpResponse<String> readAll = getWithToken(
                "/v1/orders?customerRef=cust_history_b", auditorToken);
        assertEquals(200, readAll.statusCode(), readAll.body());
        assertEquals(orderB1, JsonPath.read(readAll.body(), "$.orders[0].orderId"));

        HttpResponse<String> statusFilter = getWithToken(
                "/v1/orders?status=CANCELLED", historyAToken);
        assertEquals(200, statusFilter.statusCode(), statusFilter.body());
        assertEquals(0, ((List<?>) JsonPath.read(statusFilter.body(), "$.orders")).size());

        HttpResponse<String> cancelled = postWithToken("/v1/orders/" + orderA1 + "/cancel",
                "history-cancel-a1", historyAToken, "corr-history-cancel",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, cancelled.statusCode(), cancelled.body());
        HttpResponse<String> cancelledList = getWithToken(
                "/v1/orders?status=CANCELLED", historyAToken);
        assertEquals(200, cancelledList.statusCode(), cancelledList.body());
        assertEquals(orderA1, JsonPath.read(cancelledList.body(), "$.orders[0].orderId"));

        HttpResponse<String> history = getWithToken(
                "/v1/orders/" + orderA1 + "/history", historyAToken);
        assertEquals(200, history.statusCode(), history.body());
        assertEquals(2, ((List<?>) JsonPath.read(history.body(), "$")).size());
        assertEquals("PENDING_PAYMENT", JsonPath.read(history.body(), "$[0].status"));
        assertEquals("CREATED", JsonPath.read(history.body(), "$[0].reason"));
        assertEquals("CANCELLED", JsonPath.read(history.body(), "$[1].status"));
        assertEquals("CUSTOMER_REQUEST", JsonPath.read(history.body(), "$[1].reason"));
        assertEquals("cust_history_a", JsonPath.read(history.body(), "$[0].actorRef"));

        assertEquals(403, getWithToken("/v1/orders/" + orderA1 + "/history", historyBToken).statusCode());
        assertEquals(200, getWithToken("/v1/orders/" + orderA1 + "/history", auditorToken).statusCode());
        assertEquals(400, getWithToken("/v1/orders?limit=0", historyAToken).statusCode());
        assertEquals(400, getWithToken("/v1/orders?status=NOPE", historyAToken).statusCode());
        assertEquals(400, getWithToken("/v1/orders?from=not-a-date", historyAToken).statusCode());
        assertEquals(400, getWithToken("/v1/orders?cursor=bad", historyAToken).statusCode());
        assertEquals(400, getWithToken("/v1/orders?from=2026-12-17T00:00:00Z&to=2026-12-16T00:00:00Z",
                historyAToken).statusCode());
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

### File 30.14: `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile`

Full application-repository-relative path: `services/order-service/gradle.lockfile`

Status: `REFERENCE CHECK` — No new dependency; validated with --write-locks clean build.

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
| Keyset cursor `(created_at,id)` pagination | High-volume order list / stable pages under inserts | Avoids OFFSET scan cost and page drift | Cursor is opaque base64; clients must treat as opaque; new sort orders require new API version/index |
| Dynamic SQL filters with bound parameters | status/date/customer filters | No SQL injection; simple explicit JdbcTemplate query | Large filter combinations may need composite indexes in production; existing `idx_orders_customer_created` helps own lists; add migration/index after load tests if needed |
| Append-only history table with FK cascade | Auditability of order state transitions | Immutable snapshot reason/actor/timestamp; supports compliance UI | Extra insert per transition; history unbounded growth; retention/archive policy needed later (similar audit slice 35); no DB trigger preventing update yet—handle via code/append-only policy/future hardening if needed |
| Own vs read.all enforced in service/security | Multi-tenant order privacy | IDs cannot bypass ownership; read.all customer filter works; cross-customer list 403 | `read.all` is powerful scope; only admin/auditor clients; audit log read access not added here (future observability/audit) |
| History actor from authenticated customer vs checkout-saga system | Trace who caused transition | Pseudonymous actor refs; no tokens/PII | Admin cancellation actor currently customerRef of admin; reason code bounded/truncated; future explicit actor subject storage may be needed |
| Backfill migration `BACKFILL/SYSTEM` | Existing deployed orders before V4 | No missing history for old orders; avoids null history | Loses original transition granularity for old rows; acceptable for first slice |

### Warnings — what NOT to implement wrongly

1. **Do not allow `read.own` callers to set another `customerRef` filter and see foreign orders.** Current service returns 403; keep the check and test.
2. **Do not use OFFSET pagination for large order lists** without measuring; keyset cursor is intentional.
3. **Do not change cursor format/ordering in place.** Existing clients treat it opaque; new format requires new contract/version and tests.
4. **Do not update/delete `order_status_history` rows in application code.** Append-only history is evidence; add retention/partition/archive policy in future numbered slice.
5. **Do not include raw payment token/PII in reason or actorRef.** Keep reason codes/bounded strings; existing truncation protects DB size but not bad content policy.
6. **Do not skip history insert on confirmation/failure paths.** `CheckoutSagaStateService` passes `checkout-saga` actor/reason; omitting would make history lie about state.
7. **Do not bypass `@Transactional` rollback consistency:** history insert shares transaction with order status update/outbox insert in repository methods.
8. **Do not expose internal `/internal/**` endpoints through this read API work or weaken scopes;** keep `SecurityConfig` denyAll last and exact internal matchers.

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

Actual results:
```text
./scripts/verify-wrappers.sh                         OK
./scripts/verify-contracts.sh                        OK: 8 OpenAPI 3.1 contracts, 20 JSON schemas, 7 AsyncAPI channels/subjects validated
order-service ./gradlew --write-locks clean build    BUILD SUCCESSFUL
  OrderOutboxRelayIntegrationTests > relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() PASSED
  OrderServiceIntegrationTests > securityEnforcesJwtAudienceScopesAndOrderOwnership() PASSED
  OrderServiceIntegrationTests > getOrderAndCancelOrderWriteOutboxEventAndRespectState() PASSED
  OrderServiceIntegrationTests > internalReferenceAndCompensateEndpointsAreServiceOnlyRecordActorAndRecoverSaga() PASSED
  OrderServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
  OrderServiceIntegrationTests > createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() PASSED
  OrderServiceIntegrationTests > orderListSupportsOwnershipFiltersCursorAndHistoryTransitions() PASSED
  OrderStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED
./scripts/build-all.sh                              ROOT_RC=0 — all 8 services BUILD SUCCESSFUL
```
(ECJ resource/unused audit for order-service: 0 warnings/0 errors; no suppressions. Root build verified after final changes.)

What new integration test proves with real PostgreSQL 18.7 + real Keycloak 26.8.2:
- Creates two orders for `cust_history_a` and one for `cust_history_b` over HTTP.
- `GET /v1/orders?limit=1` for A returns only A orders across cursor pages; B order absent.
- A filtering `customerRef=cust_history_b` gets 403; auditor `orders.read.all` gets B order 200.
- Status filter before/after cancel, invalid limit/status/date/cursor/from>to return 400.
- History for new order is CREATED/PENDING_PAYMENT; after cancel has second entry CANCELLED/CUSTOMER_REQUEST/actorRef cust_history_a; cross-customer history 403; auditor history 200.

### Honest validation history/corrections

- Initial OpenAPI validation failed for unresolved `OrderPageResponse`; added schema and reran contract gate successfully.
- First test run failed because `cust_history_a/b` users were not created due a literal-string patch mismatch; added `createUser` calls and reran successfully.
- SecurityConfig initially lacked matchers for exact `GET /v1/orders` and `/v1/orders/*/history`, causing auditor 403; added both matchers with own/read.all and reran all tests successfully. These were real issues caught by tests, not suppressed.
- No files removed, no cloud resources/credentials, no new dependencies; lockfile unchanged validated.

## Next flow

Reference `30` is complete. Next reference-creation/apply flow is **`31-INVENTORY-SERVICE_RESERVATION_EXPIRY_WORKER_SLICE_FULL_REFERENCE.md`** then `32`–`65` in strict canonical order.
