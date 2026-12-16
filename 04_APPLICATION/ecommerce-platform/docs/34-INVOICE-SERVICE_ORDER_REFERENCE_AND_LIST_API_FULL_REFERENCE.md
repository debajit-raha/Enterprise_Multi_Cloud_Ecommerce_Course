# 34 — Invoice Service Order Reference Validation and List API Full Reference

> **Reference order:** 34 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/34-INVOICE-SERVICE_ORDER_REFERENCE_AND_LIST_API_FULL_REFERENCE.md`
> **Service/scope:** `invoice-service` order reference validation + invoice list/filter/cursor API
> **Slice:** Adds service-to-service order-reference validation via OAuth2 client-credentials to order-service internal `/internal/v1/orders/{orderId}/reference` (required status/owner check) before new invoice creation; adds `GET /v1/invoices` with owner/read.all filtering, orderId/status/from/to/limit/cursor keyset pagination, OpenAPI contract and real PostgreSQL/MinIO/Keycloak tests.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `33-INVOICE-SERVICE_STORAGE_EVENT_CONSUMER_AND_MALWARE_SCAN_SLICE_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `35-AUDIT-SERVICE_PARTITION_MAINTENANCE_AND_ARCHIVE_SLICE_FULL_REFERENCE.md`

## Start here — real-life analogy, why it matters, and numbered visual map (reference 34)

**Analogy in plain words:** Before accepting an invoice, the clerk phones the order desk through an employee-only line (OAuth2 client credentials to order internal reference endpoint) to confirm order exists/belongs to customer. Records room gets index-card list with filters/bookmark cursor; only owner or auditor can see folders.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Employee-only phone check | **OrderReferenceClient with OAuth2 client-credentials token to order internal endpoint** | Invoice creation only proceeds for valid order owned by caller. | Invoice tied to fake/other-customer order. |
| Order status/owner check | **required status CONFIRMED + validate owner** | Rejects cancelled/failed/foreign-owner orders as ORDER_REFERENCE_INVALID (409). | Invoices for incomplete/foreign orders. |
| Index-card list with bookmark | **GET /v1/invoices filters orderId/status/from/to + keyset cursor** | Stable efficient invoice discovery. | Slow/duplicate listing. |
| Owner/auditor glass | **invoices.read.own vs read.all + ownership checks** | Owner sees own; auditor sees all; IDOR blocked. | Cross-customer invoice leak. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply order-reference config/client/exception mapping, repository list query, controller/service, OpenAPI, tests. | Connects invoice validation to real order service and adds list API. | Build passes; contracts validator passes. |
| 2 | Run invoice tests with real Keycloak + PostgreSQL + MinIO. | Proves validation rejection/acceptance, list filters/cursor and IDOR controls. | Invoice tests PASSED. |
| 3 | In full E2E, live invoice to order internal call is exercised. | Confirms real cross-service client-credentials call works end-to-end. | E2E invoice live order-ref accept/reject/owner-mismatch check PASSED. |
| 4 | Do not disable reference validation in production. | Protects invoice integrity. | INVOICE_ORDER_REFERENCE_ENABLED default true. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
04_APPLICATION/ecommerce-platform/scripts/verify-contracts.sh
cd services/invoice-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Validate upload request + JWT owner"]:::security
    S2["2. Invoice validates order via live order-service internal reference"]:::data
    S3["3. On invalid order/owner/status return 409 ORDER_REFERENCE_INVALID"]:::warn
    S4["4. List invoices with filters/cursor and ownership"]:::verify
    S5["5. Real Keycloak/Postgres/MinIO tests prove list/ownership/order-ref"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** order-reference client with OAuth2 client-credentials/token cache/HTTP validation/409 mapping, feature switch/env config, invoice list keyset/filter/ownership API, OpenAPI update, real tests for list/ownership/cursor/filters, existing endpoint regression.
- **OPTIONAL COMPARISON LAB:** none added; no new database/search engine. Actual cross-service invoice→order real-service E2E test is deferred to full E2E slice `38`; `OrderReferenceClient` uses exact internal endpoint contract validated in reference `29`, but slice integration tests keep `order-reference.enabled=false` for isolated persistence/list tests and do not start real order-service process.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** disabling order-reference validation in production, exposing internal order endpoint publicly, bypassing invoice ownership, storing bytes in DB.
- **Removed files:** None.

## Endpoint / validation behavior

- `POST /v1/invoices/upload-requests`: before creating a new invoice calls `OrderReferenceClient.validateOrderReference(orderId, ownerRef)` when enabled: token from Keycloak service client scope `orders.internal.reference`; GET `ORDER_SERVICE_BASE_URL` internal reference with bearer + correlation; 404/non-2xx/token/network → `OrderReferenceRejectedException`; response status must be `CONFIRMED`; `customerRef` must equal ownerRef if validateOwner; rejection mapped HTTP 409 `ORDER_REFERENCE_INVALID`. Idempotent existing invoice replay returns existing invoice before external call.
- `GET /v1/invoices?orderId=&status=&from=&to=&limit=&cursor=`: own/read.all; own forces owner_ref; read.all sees all; optional orderId, status enum, ISO from/to with from<=to, limit 1..100 default20; cursor base64url `createdAt|invoiceId` keyset order created_at DESC,id DESC; returns nextCursor.
- Existing upload/complete/get/download-url behavior preserved.

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
├── contracts/openapi/invoice-service.openapi.yaml            # UPDATED: list path/schema
└── services/invoice-service/
    ├── gradle.lockfile                                     # REFERENCE CHECK
    └── src/
        ├── main/resources/application.yml                  # UPDATED: order-reference config
        ├── main/java/com/example/ecommerce/invoice/
        │   ├── api/InvoiceController.java                  # UPDATED
        │   ├── api/InvoicePageResponse.java                # NEW
        │   ├── api/ProblemDetailsExceptionHandler.java     # UPDATED
        │   ├── config/OrderReferenceConfig.java            # NEW
        │   ├── config/OrderReferenceProperties.java        # NEW
        │   ├── config/SecurityConfig.java                  # UPDATED
        │   ├── domain/InvoicePage.java                     # NEW
        │   ├── domain/OrderReferenceRejectedException.java # NEW
        │   ├── repository/InvoiceRepository.java           # UPDATED
        │   ├── repository/JdbcInvoiceRepository.java       # UPDATED
        │   ├── service/InvoiceService.java                 # UPDATED
        │   └── service/OrderReferenceClient.java           # NEW
        └── test/java/com/example/ecommerce/invoice/
            ├── InvoiceServiceIntegrationTests.java         # UPDATED: list/ownership tests
            ├── InvoiceOutboxRelayIntegrationTests.java     # UPDATED: property
            └── InvoiceStorageEventIntegrationTests.java    # UPDATED: property
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/contracts/openapi/invoice-service.openapi.yaml` | UPDATED | Adds GET /v1/invoices list path with orderId/status/from/to/limit/cursor, own/read.all security and InvoicePageResponse schema. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoicePage.java` | NEW | Paged invoice projection record. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/OrderReferenceRejectedException.java` | NEW | Order reference validation rejection exception mapped to 409 ORDER_REFERENCE_INVALID. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoicePageResponse.java` | NEW | List API response wrapper with invoices + nextCursor. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/OrderReferenceProperties.java` | NEW | Typed ecommerce.invoices.order-reference config (enabled, base URL, token URI/client credentials/scope, required status, owner validation, timeouts). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/OrderReferenceConfig.java` | NEW | Enables OrderReferenceProperties binding. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/OrderReferenceClient.java` | NEW | OAuth2 client-credentials token cache + HTTP GET internal order reference; validates required status/customerRef owner; maps errors to 409 ORDER_REFERENCE_INVALID. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java` | UPDATED | Calls orderReferenceClient.validateOrderReference before creating new invoice (not on idempotent replay); adds listInvoices cursor/filter/ownership logic with validation helpers. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java` | UPDATED | Adds keyset search contract by owner/order/status/date/cursor. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java` | UPDATED | Implements dynamic parameterized keyset invoice search ordered created_at DESC,id DESC. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java` | UPDATED | Adds GET /v1/invoices mapping; existing endpoints unchanged. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/SecurityConfig.java` | UPDATED | Adds GET /v1/invoices own/read.all matcher before /v1/invoices/* matchers. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java` | UPDATED | Maps OrderReferenceRejectedException to HTTP 409 ORDER_REFERENCE_INVALID. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application.yml` | UPDATED | Adds ecommerce.invoices.order-reference env-overridable settings. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java` | UPDATED | Adds listInvoicesSupportsOwnershipFiltersCursorAndValidation real Keycloak+Postgres/MinIO test; disables order-reference feature in isolated tests. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceOutboxRelayIntegrationTests.java` | UPDATED | Disables order-reference property in test context only. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceStorageEventIntegrationTests.java` | UPDATED | Disables order-reference property in test context only. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle.lockfile` | REFERENCE CHECK | No new dependency; validated by --write-locks clean build. |

## Complete file contents (copy-paste full files)

### File 34.1: `04_APPLICATION/ecommerce-platform/contracts/openapi/invoice-service.openapi.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/contracts/openapi/invoice-service.openapi.yaml`

Full application-repository-relative path: `contracts/openapi/invoice-service.openapi.yaml`

Status: `UPDATED` — Adds GET /v1/invoices list path with orderId/status/from/to/limit/cursor, own/read.all security and InvoicePageResponse schema.

```yaml
openapi: 3.1.0
info:
  title: Invoice Service API
  version: 1.0.0
  description: API contract for Invoice Service API. RFC 9457 errors use application/problem+json with code and correlationId. OAuth2 scopes are enforced by the service; gateway checks are not trusted as the only control.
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
  /v1/invoices/upload-requests:
    post:
      operationId: createUploadRequest
      summary: createUploadRequest
      responses:
        '201':
          description: Upload request
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/UploadRequestResponse'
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
        - invoices.write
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
              $ref: '#/components/schemas/UploadRequest'
  /v1/invoices/{invoiceId}/complete:
    post:
      operationId: completeInvoice
      summary: completeInvoice
      responses:
        '200':
          description: Invoice
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/InvoiceResponse'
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
        - invoices.write
      parameters:
      - name: invoiceId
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
  /v1/invoices/{invoiceId}:
    get:
      operationId: getInvoice
      summary: Get invoice metadata (own or read.all)
      security:
      - oauth2:
        - invoices.read.own
      - oauth2:
        - invoices.read.all
      parameters:
      - name: invoiceId
        in: path
        required: true
        schema:
          type: string
      responses:
        '200':
          description: Invoice
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/InvoiceResponse'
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
  /v1/invoices/{invoiceId}/download-url:
    get:
      operationId: getInvoiceDownloadUrl
      summary: Create short-lived download URL (own or read.all)
      security:
      - oauth2:
        - invoices.read.own
      - oauth2:
        - invoices.read.all
      parameters:
      - name: invoiceId
        in: path
        required: true
        schema:
          type: string
      responses:
        '200':
          description: Download URL
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/DownloadUrlResponse'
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
  /v1/invoices:
    get:
      operationId: listInvoices
      summary: List invoices with ownership, filters and cursor pagination
      security:
      - oauth2:
        - invoices.read.own
      - oauth2:
        - invoices.read.all
      parameters:
      - name: orderId
        in: query
        required: false
        schema:
          type: string
      - name: status
        in: query
        required: false
        schema:
          type: string
          enum:
          - UPLOAD_REQUESTED
          - PROCESSED
          - QUARANTINED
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
          description: Invoice page
          content:
            application/json:
              schema:
                $ref: '#/components/schemas/InvoicePageResponse'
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
components:
  securitySchemes:
    oauth2:
      type: oauth2
      flows:
        authorizationCode:
          authorizationUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/auth
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            invoices.write: invoices.write
            invoices.read.own: invoices.read.own
            invoices.read.all: invoices.read.all
        clientCredentials:
          tokenUrl: http://localhost:18080/realms/ecommerce/protocol/openid-connect/token
          scopes:
            invoices.write: invoices.write
            invoices.read.own: invoices.read.own
            invoices.read.all: invoices.read.all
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
    UploadRequest:
      type: object
      required:
      - orderId
      - fileName
      - contentType
      - sizeBytes
      - sha256
      properties:
        orderId:
          type: string
        fileName:
          type: string
        contentType:
          type: string
        sizeBytes:
          type: integer
          minimum: 1
        sha256:
          type: string
          pattern: ^[a-f0-9]{64}$
    UploadRequestResponse:
      type: object
      required:
      - invoiceId
      - orderId
      - status
      - objectKey
      - uploadUrl
      - contentType
      - sizeBytes
      - sha256
      - expiresAt
      - createdAt
      properties:
        invoiceId:
          type: string
        orderId:
          type: string
        status:
          type: string
        objectKey:
          type: string
        uploadUrl:
          type: string
        contentType:
          type: string
        sizeBytes:
          type: integer
        sha256:
          type: string
        expiresAt:
          type: string
          format: date-time
        createdAt:
          type: string
          format: date-time
    InvoiceResponse:
      type: object
      required:
      - invoiceId
      - orderId
      - status
      - fileName
      - contentType
      - sizeBytes
      - sha256
      - objectKey
      - createdAt
      - updatedAt
      - version
      properties:
        invoiceId:
          type: string
        orderId:
          type: string
        status:
          type: string
        fileName:
          type: string
        contentType:
          type: string
        sizeBytes:
          type: integer
        sha256:
          type: string
        objectKey:
          type: string
        failureReason:
          type:
          - string
          - 'null'
        createdAt:
          type: string
          format: date-time
        updatedAt:
          type: string
          format: date-time
        version:
          type: integer
    DownloadUrlResponse:
      type: object
      required:
      - invoiceId
      - downloadUrl
      - expiresAt
      properties:
        invoiceId:
          type: string
        downloadUrl:
          type: string
        expiresAt:
          type: string
          format: date-time
    InvoicePageResponse:
      type: object
      required:
      - invoices
      - nextCursor
      properties:
        invoices:
          type: array
          items:
            $ref: '#/components/schemas/InvoiceResponse'
        nextCursor:
          type:
          - string
          - 'null'
      additionalProperties: false
```

### File 34.2: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoicePage.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoicePage.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoicePage.java`

Status: `NEW` — Paged invoice projection record.

```java
package com.example.ecommerce.invoice.domain;

import java.util.List;

public record InvoicePage(List<Invoice> invoices, String nextCursor) {
}
```

### File 34.3: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/OrderReferenceRejectedException.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/OrderReferenceRejectedException.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/OrderReferenceRejectedException.java`

Status: `NEW` — Order reference validation rejection exception mapped to 409 ORDER_REFERENCE_INVALID.

```java
package com.example.ecommerce.invoice.domain;

public class OrderReferenceRejectedException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public OrderReferenceRejectedException(String message) {
        super(message);
    }

    public OrderReferenceRejectedException(String message, Throwable cause) {
        super(message, cause);
    }
}
```

### File 34.4: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoicePageResponse.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoicePageResponse.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoicePageResponse.java`

Status: `NEW` — List API response wrapper with invoices + nextCursor.

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.InvoicePage;

import java.util.List;

public record InvoicePageResponse(List<InvoiceResponse> invoices, String nextCursor) {
    public static InvoicePageResponse from(InvoicePage page) {
        return new InvoicePageResponse(
                page.invoices().stream().map(InvoiceResponse::from).toList(),
                page.nextCursor());
    }
}
```

### File 34.5: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/OrderReferenceProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/OrderReferenceProperties.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/OrderReferenceProperties.java`

Status: `NEW` — Typed ecommerce.invoices.order-reference config (enabled, base URL, token URI/client credentials/scope, required status, owner validation, timeouts).

```java
package com.example.ecommerce.invoice.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.invoices.order-reference")
public class OrderReferenceProperties {
    // Feature switch for isolated invoice tests; production default is true.
    private boolean enabled = true;
    private String baseUrl = "http://127.0.0.1:8083";
    private String tokenUri = "http://127.0.0.1:18080/realms/ecommerce/protocol/openid-connect/token";
    private String clientId = "invoice-service";
    private String clientSecret = "local-invoice-secret";
    private String scope = "orders.internal.reference";
    private String requiredStatus = "CONFIRMED";
    private boolean validateOwner = true;
    private long connectTimeoutMs = 2000L;
    private long requestTimeoutMs = 5000L;

    public boolean isEnabled() { return enabled; }
    public void setEnabled(boolean enabled) { this.enabled = enabled; }
    public String getBaseUrl() { return baseUrl; }
    public void setBaseUrl(String baseUrl) { this.baseUrl = baseUrl; }
    public String getTokenUri() { return tokenUri; }
    public void setTokenUri(String tokenUri) { this.tokenUri = tokenUri; }
    public String getClientId() { return clientId; }
    public void setClientId(String clientId) { this.clientId = clientId; }
    public String getClientSecret() { return clientSecret; }
    public void setClientSecret(String clientSecret) { this.clientSecret = clientSecret; }
    public String getScope() { return scope; }
    public void setScope(String scope) { this.scope = scope; }
    public String getRequiredStatus() { return requiredStatus; }
    public void setRequiredStatus(String requiredStatus) { this.requiredStatus = requiredStatus; }
    public boolean isValidateOwner() { return validateOwner; }
    public void setValidateOwner(boolean validateOwner) { this.validateOwner = validateOwner; }
    public long getConnectTimeoutMs() { return connectTimeoutMs; }
    public void setConnectTimeoutMs(long connectTimeoutMs) { this.connectTimeoutMs = connectTimeoutMs; }
    public long getRequestTimeoutMs() { return requestTimeoutMs; }
    public void setRequestTimeoutMs(long requestTimeoutMs) { this.requestTimeoutMs = requestTimeoutMs; }
}
```

### File 34.6: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/OrderReferenceConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/OrderReferenceConfig.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/OrderReferenceConfig.java`

Status: `NEW` — Enables OrderReferenceProperties binding.

```java
package com.example.ecommerce.invoice.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(OrderReferenceProperties.class)
public class OrderReferenceConfig {
}
```

### File 34.7: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/OrderReferenceClient.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/OrderReferenceClient.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/OrderReferenceClient.java`

Status: `NEW` — OAuth2 client-credentials token cache + HTTP GET internal order reference; validates required status/customerRef owner; maps errors to 409 ORDER_REFERENCE_INVALID.

```java
package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.config.OrderReferenceProperties;
import com.example.ecommerce.invoice.domain.OrderReferenceRejectedException;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
import org.springframework.stereotype.Component;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Base64;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class OrderReferenceClient {
    private final OrderReferenceProperties properties;
    private final ObjectMapper objectMapper;
    private final HttpClient httpClient;
    private final Map<String, CachedToken> tokenCache = new ConcurrentHashMap<>();

    public OrderReferenceClient(OrderReferenceProperties properties, ObjectMapper objectMapper) {
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))
                .build();
    }

    public void validateOrderReference(String orderId, String ownerRef) {
        if (!properties.isEnabled()) {
            return;
        }
        String token = serviceToken();
        HttpRequest request = HttpRequest.newBuilder(URI.create(
                        properties.getBaseUrl() + "/internal/v1/orders/" + encode(orderId) + "/reference"))
                .timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))
                .header("Authorization", "Bearer " + token)
                .header("Accept", "application/json")
                .header("X-Correlation-Id", CorrelationIdFilter.currentCorrelationId())
                .GET()
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() == 404) {
                throw new OrderReferenceRejectedException("Order not found: " + orderId);
            }
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new OrderReferenceRejectedException(
                        "Order reference validation failed with HTTP " + response.statusCode());
            }
            JsonNode body = objectMapper.readTree(response.body());
            String status = body.path("status").asString("");
            if (!properties.getRequiredStatus().equals(status)) {
                throw new OrderReferenceRejectedException(
                        "Order " + orderId + " status " + status + " is not valid for invoice creation");
            }
            String customerRef = body.path("customerRef").asString("");
            if (properties.isValidateOwner() && ownerRef != null && !ownerRef.equals(customerRef)) {
                throw new OrderReferenceRejectedException(
                        "Order " + orderId + " does not belong to invoice owner");
            }
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new OrderReferenceRejectedException("Interrupted validating order reference", ex);
        } catch (IOException ex) {
            throw new OrderReferenceRejectedException(
                    "Order reference service unavailable: " + ex.getClass().getSimpleName(), ex);
        } catch (RuntimeException ex) {
            if (ex instanceof OrderReferenceRejectedException) {
                throw ex;
            }
            throw new OrderReferenceRejectedException("Invalid order reference response", ex);
        }
    }

    private String serviceToken() {
        long now = System.currentTimeMillis();
        CachedToken cached = tokenCache.get(properties.getClientId());
        if (cached != null && cached.expiresAtMillis() > now + 10_000L) {
            return cached.value();
        }
        synchronized (tokenCache) {
            cached = tokenCache.get(properties.getClientId());
            if (cached != null && cached.expiresAtMillis() > System.currentTimeMillis() + 10_000L) {
                return cached.value();
            }
            CachedToken fetched = fetchToken();
            tokenCache.put(properties.getClientId(), fetched);
            return fetched.value();
        }
    }

    private CachedToken fetchToken() {
        String basic = Base64.getEncoder().encodeToString(
                (properties.getClientId() + ":" + properties.getClientSecret())
                        .getBytes(StandardCharsets.UTF_8));
        String form = "grant_type=client_credentials&scope="
                + URLEncoder.encode(properties.getScope(), StandardCharsets.UTF_8);
        HttpRequest request = HttpRequest.newBuilder(URI.create(properties.getTokenUri()))
                .timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))
                .header("Authorization", "Basic " + basic)
                .header("Content-Type", "application/x-www-form-urlencoded")
                .header("Accept", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new OrderReferenceRejectedException(
                        "Order reference token request failed with HTTP " + response.statusCode());
            }
            JsonNode body = objectMapper.readTree(response.body());
            String token = body.path("access_token").asString("");
            if (token.isBlank()) {
                throw new OrderReferenceRejectedException("Order reference token response missing access_token");
            }
            long expiresIn = body.path("expires_in").asLong(60L);
            return new CachedToken(token, System.currentTimeMillis() + expiresIn * 1000L);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new OrderReferenceRejectedException("Interrupted requesting order reference token", ex);
        } catch (IOException ex) {
            throw new OrderReferenceRejectedException(
                    "Order reference token endpoint unavailable: " + ex.getClass().getSimpleName(), ex);
        } catch (RuntimeException ex) {
            if (ex instanceof OrderReferenceRejectedException) {
                throw ex;
            }
            throw new OrderReferenceRejectedException("Invalid order reference token response", ex);
        }
    }

    private static String encode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

    private record CachedToken(String value, long expiresAtMillis) {
    }
}
```

### File 34.8: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java`

Status: `UPDATED` — Calls orderReferenceClient.validateOrderReference before creating new invoice (not on idempotent replay); adds listInvoices cursor/filter/ownership logic with validation helpers.

```java
package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.api.DownloadUrlResponse;
import com.example.ecommerce.invoice.api.UploadRequest;
import com.example.ecommerce.invoice.config.InvoiceStorageProperties;
import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.IdempotencyConflictException;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceNotFoundException;
import com.example.ecommerce.invoice.domain.InvoicePage;
import com.example.ecommerce.invoice.domain.InvoiceNotReadyException;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.domain.InvoiceUploadNotReadyException;
import com.example.ecommerce.invoice.outbox.InvoiceEventFactory;
import com.example.ecommerce.invoice.outbox.OutboxEvent;
import com.example.ecommerce.invoice.repository.InvoiceRepository;
import com.example.ecommerce.invoice.scan.MalwareScanResult;
import com.example.ecommerce.invoice.scan.MalwareScanner;
import com.example.ecommerce.invoice.security.InvoiceActor;
import com.example.ecommerce.invoice.storage.InvoiceStorage;
import com.example.ecommerce.invoice.storage.StoredObject;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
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
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Service
public class InvoiceService {
    private final InvoiceRepository repository;
    private final InvoiceEventFactory eventFactory;
    private final InvoiceStorage storage;
    private final InvoiceStorageProperties properties;
    private final MalwareScanner malwareScanner;
    private final OrderReferenceClient orderReferenceClient;
    private final Clock clock;

    public InvoiceService(
            InvoiceRepository repository,
            InvoiceEventFactory eventFactory,
            InvoiceStorage storage,
            InvoiceStorageProperties properties,
            MalwareScanner malwareScanner,
            OrderReferenceClient orderReferenceClient,
            Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.storage = storage;
        this.properties = properties;
        this.malwareScanner = malwareScanner;
        this.orderReferenceClient = orderReferenceClient;
        this.clock = clock;
    }

    @Transactional
    public UploadRequestResult createUploadRequest(
            String idempotencyKey, UploadRequest request, InvoiceActor actor) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String ownerRef = actor.requireOwnerRef();
        String orderId = requireNonBlank(request.orderId(), "orderId");
        String fileName = request.fileName().trim();
        String contentType = request.contentType().trim().toLowerCase();
        long sizeBytes = request.sizeBytes();
        String sha256 = request.sha256().trim().toLowerCase();
        if (!properties.getAllowedContentTypes().contains(contentType)) {
            throw new IllegalArgumentException("Unsupported content type: " + contentType);
        }
        if (sizeBytes > properties.getMaxSizeBytes()) {
            throw new IllegalArgumentException("File size exceeds maximum allowed bytes: "
                    + properties.getMaxSizeBytes());
        }
        String requestHash = requestHash(orderId, fileName, contentType, sizeBytes, sha256);

        Optional<Invoice> existing = repository.findByOrderIdAndIdempotencyKey(orderId, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different upload request");
            }
            Invoice invoice = existing.get();
            actor.requireWriteAccess(invoice.ownerRef());
            String uploadUrl = storage.createUploadUrl(
                    invoice.objectKey(), invoice.contentType(), properties.getPresignTtl());
            return new UploadRequestResult(invoice, uploadUrl);
        }

        orderReferenceClient.validateOrderReference(orderId, ownerRef);
        Instant now = clock.instant();
        String invoiceId = "inv_" + UUID.randomUUID().toString().replace("-", "");
        String objectKey = "uploads/" + invoiceId + "/" + fileName;
        Invoice invoice = new Invoice(
                invoiceId,
                orderId,
                ownerRef,
                InvoiceStatus.UPLOAD_REQUESTED,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                fileName,
                contentType,
                sizeBytes,
                sha256,
                objectKey,
                now.plus(properties.getPresignTtl()),
                null,
                null,
                null,
                now,
                now,
                0);
        OutboxEvent event = eventFactory.uploadRequested(invoice);
        repository.insert(invoice, event);
        String uploadUrl = storage.createUploadUrl(objectKey, contentType, properties.getPresignTtl());
        return new UploadRequestResult(invoice, uploadUrl);
    }

    @Transactional
    public Invoice complete(String invoiceId, String idempotencyKey, InvoiceActor actor) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        Invoice current = repository.findByIdForUpdate(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        actor.requireWriteAccess(current.ownerRef());
        if (current.status().isTerminal()) {
            return current;
        }
        Optional<StoredObject> head = storage.headObject(current.objectKey());
        if (head.isEmpty()) {
            throw new InvoiceUploadNotReadyException(invoiceId);
        }
        Instant now = clock.instant();
        String failureReason = validateUploadedObject(current, head.get());
        if (failureReason != null) {
            String quarantineKey = "quarantine/" + current.objectKey();
            String quarantinedKey = storage.quarantine(current.objectKey(), quarantineKey);
            Invoice quarantined = new Invoice(
                    current.id(), current.orderId(), current.ownerRef(), InvoiceStatus.QUARANTINED,
                    current.idempotencyKey(), current.requestHash(), current.correlationId(),
                    current.fileName(), current.contentType(), current.expectedSizeBytes(),
                    current.expectedSha256(), quarantinedKey, current.uploadExpiresAt(),
                    now, null, failureReason, current.createdAt(), now, current.version() + 1);
            repository.markQuarantined(quarantined, eventFactory.failed(quarantined));
            return quarantined;
        }
        byte[] bytes = storage.getObjectBytes(current.objectKey());
        String actualSha256 = FileValidation.sha256Hex(bytes);
        Document document = new Document(
                "doc_" + UUID.randomUUID().toString().replace("-", ""),
                current.id(),
                current.objectKey(),
                current.fileName(),
                current.contentType(),
                bytes.length,
                actualSha256,
                now);
        Invoice processed = new Invoice(
                current.id(), current.orderId(), current.ownerRef(), InvoiceStatus.PROCESSED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.fileName(), current.contentType(), current.expectedSizeBytes(),
                current.expectedSha256(), current.objectKey(), current.uploadExpiresAt(),
                now, now, null, current.createdAt(), now, current.version() + 1);
        repository.markProcessed(processed, document, eventFactory.processed(processed, document));
        return processed;
    }

    @Transactional(readOnly = true)
    public Invoice getInvoice(String invoiceId, InvoiceActor actor) {
        Invoice invoice = repository.findById(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        actor.requireReadAccess(invoice.ownerRef());
        return invoice;
    }

    @Transactional(readOnly = true)
    public InvoicePage listInvoices(
            String orderIdFilter,
            String statusFilter,
            String fromText,
            String toText,
            int limit,
            String cursorText,
            InvoiceActor actor) {
        if (limit < 1 || limit > 100) {
            throw new IllegalArgumentException("limit must be between 1 and 100");
        }
        String ownerRef = actor.canReadAll() ? null : actor.requireOwnerRef();
        InvoiceStatus status = null;
        if (StringUtils.hasText(statusFilter)) {
            try {
                status = InvoiceStatus.valueOf(statusFilter.trim().toUpperCase());
            } catch (IllegalArgumentException ex) {
                throw new IllegalArgumentException("status must be UPLOAD_REQUESTED, PROCESSED or QUARANTINED", ex);
            }
        }
        Instant from = parseOptionalInstant(fromText, "from");
        Instant to = parseOptionalInstant(toText, "to");
        if (from != null && to != null && from.isAfter(to)) {
            throw new IllegalArgumentException("from must not be after to");
        }
        Cursor cursor = decodeCursor(cursorText);
        List<Invoice> rows = repository.search(
                ownerRef, trimToNull(orderIdFilter), status, from, to,
                cursor.createdAt(), cursor.invoiceId(), limit + 1);
        boolean hasMore = rows.size() > limit;
        List<Invoice> page = hasMore ? rows.subList(0, limit) : rows;
        String nextCursor = hasMore ? encodeCursor(page.getLast()) : null;
        return new InvoicePage(List.copyOf(page), nextCursor);
    }

    @Transactional(readOnly = true)
    public DownloadUrlResponse createDownloadUrl(String invoiceId, InvoiceActor actor) {
        Invoice invoice = repository.findById(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        actor.requireReadAccess(invoice.ownerRef());
        if (invoice.status() != InvoiceStatus.PROCESSED) {
            throw new InvoiceNotReadyException(invoiceId, invoice.status().name());
        }
        Instant expiresAt = clock.instant().plus(properties.getPresignTtl());
        String downloadUrl = storage.createDownloadUrl(invoice.objectKey(), properties.getPresignTtl());
        return new DownloadUrlResponse(invoiceId, downloadUrl, expiresAt);
    }

    private String validateUploadedObject(Invoice invoice, StoredObject stored) {
        if (stored.sizeBytes() != invoice.expectedSizeBytes()) {
            return "SIZE_MISMATCH";
        }
        if (stored.contentType() == null
                || !stored.contentType().toLowerCase().startsWith(invoice.contentType())) {
            return "CONTENT_TYPE_MISMATCH";
        }
        byte[] bytes = storage.getObjectBytes(invoice.objectKey());
        if (bytes.length != invoice.expectedSizeBytes()) {
            return "SIZE_MISMATCH";
        }
        String actualSha256 = FileValidation.sha256Hex(bytes);
        if (!actualSha256.equals(invoice.expectedSha256())) {
            return "CHECKSUM_MISMATCH";
        }
        if (!FileValidation.magicBytesMatch(invoice.contentType(), bytes)) {
            return "MAGIC_BYTES_MISMATCH";
        }
        MalwareScanResult scan = malwareScanner.scan(bytes, invoice.contentType());
        if (!scan.clean()) {
            return "MALWARE_DETECTED";
        }
        return null;
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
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

    private static String encodeCursor(Invoice invoice) {
        String raw = invoice.createdAt().toString() + "|" + invoice.id();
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

    private record Cursor(Instant createdAt, String invoiceId) {
    }

    private static String requestHash(
            String orderId, String fileName, String contentType, long sizeBytes, String sha256) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest((orderId + "|" + fileName + "|" + contentType + "|" + sizeBytes + "|" + sha256)
                            .getBytes(StandardCharsets.UTF_8));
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

### File 34.9: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java`

Status: `UPDATED` — Adds keyset search contract by owner/order/status/date/cursor.

```java
package com.example.ecommerce.invoice.repository;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.outbox.OutboxEvent;

import java.time.Instant;
import java.util.List;
import java.util.Optional;

public interface InvoiceRepository {
    Optional<Invoice> findById(String invoiceId);

    Optional<Invoice> findByIdForUpdate(String invoiceId);

    Optional<Invoice> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey);

    List<Invoice> search(
            String ownerRef,
            String orderId,
            InvoiceStatus status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorInvoiceId,
            int limit);

    void insert(Invoice invoice, OutboxEvent event);

    void markProcessed(Invoice invoice, Document document, OutboxEvent event);

    void markQuarantined(Invoice invoice, OutboxEvent event);
}
```

### File 34.10: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java`

Status: `UPDATED` — Implements dynamic parameterized keyset invoice search ordered created_at DESC,id DESC.

```java
package com.example.ecommerce.invoice.repository;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.outbox.OutboxEvent;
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
public class JdbcInvoiceRepository implements InvoiceRepository {
    private static final String INVOICE_COLUMNS = """
            id, order_id, owner_ref, status, idempotency_key, request_hash, correlation_id, file_name,
            content_type, expected_size_bytes, expected_sha256, object_key, upload_expires_at,
            uploaded_at, processed_at, failure_reason, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcInvoiceRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<Invoice> findById(String invoiceId) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS + " FROM invoices WHERE id = ?", invoiceId);
    }

    @Override
    public Optional<Invoice> findByIdForUpdate(String invoiceId) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS
                + " FROM invoices WHERE id = ? FOR UPDATE", invoiceId);
    }

    @Override
    public Optional<Invoice> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS
                + " FROM invoices WHERE order_id = ? AND idempotency_key = ?", orderId, idempotencyKey);
    }

    @Override
    public void insert(Invoice invoice, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO invoices (
                            id, order_id, owner_ref, status, idempotency_key, request_hash, correlation_id,
                            file_name, content_type, expected_size_bytes, expected_sha256,
                            object_key, upload_expires_at, uploaded_at, processed_at,
                            failure_reason, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                invoice.id(), invoice.orderId(), invoice.ownerRef(), invoice.status().name(), invoice.idempotencyKey(),
                invoice.requestHash(), invoice.correlationId(), invoice.fileName(), invoice.contentType(),
                invoice.expectedSizeBytes(), invoice.expectedSha256(), invoice.objectKey(),
                toOffsetDateTime(invoice.uploadExpiresAt()), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.createdAt()), toOffsetDateTime(invoice.updatedAt()),
                invoice.version());
        insertOutbox(event);
    }

    @Override
    public void markProcessed(Invoice invoice, Document document, OutboxEvent event) {
        int rows = jdbcTemplate.update("""
                        UPDATE invoices
                        SET status = ?, object_key = ?, uploaded_at = ?, processed_at = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                invoice.status().name(), invoice.objectKey(), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.updatedAt()), invoice.version(),
                invoice.id(), invoice.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for invoice " + invoice.id());
        }
        jdbcTemplate.update("""
                        INSERT INTO documents (
                            id, invoice_id, object_key, file_name, content_type,
                            actual_size_bytes, actual_sha256, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                document.id(), document.invoiceId(), document.objectKey(), document.fileName(),
                document.contentType(), document.actualSizeBytes(), document.actualSha256(),
                toOffsetDateTime(document.createdAt()));
        insertOutbox(event);
    }

    @Override
    public void markQuarantined(Invoice invoice, OutboxEvent event) {
        int rows = jdbcTemplate.update("""
                        UPDATE invoices
                        SET status = ?, object_key = ?, uploaded_at = ?, processed_at = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                invoice.status().name(), invoice.objectKey(), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.updatedAt()), invoice.version(),
                invoice.id(), invoice.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for invoice " + invoice.id());
        }
        insertOutbox(event);
    }

    @Override
    public List<Invoice> search(
            String ownerRef,
            String orderId,
            InvoiceStatus status,
            Instant from,
            Instant to,
            Instant cursorCreatedAt,
            String cursorInvoiceId,
            int limit) {
        StringBuilder sql = new StringBuilder("SELECT " + INVOICE_COLUMNS + " FROM invoices WHERE 1 = 1");
        List<Object> args = new ArrayList<>();
        if (ownerRef != null) {
            sql.append(" AND owner_ref = ?");
            args.add(ownerRef);
        }
        if (orderId != null) {
            sql.append(" AND order_id = ?");
            args.add(orderId);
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
        if (cursorCreatedAt != null && cursorInvoiceId != null) {
            sql.append(" AND (created_at, id) < (?, ?)");
            args.add(toOffsetDateTime(cursorCreatedAt));
            args.add(cursorInvoiceId);
        }
        sql.append(" ORDER BY created_at DESC, id DESC LIMIT ?");
        args.add(limit);
        return jdbcTemplate.query(sql.toString(), (rs, rowNum) -> mapInvoice(rs), args.toArray());
    }

    private Optional<Invoice> queryInvoice(String sql, Object... args) {
        List<Invoice> invoices = jdbcTemplate.query(sql, (rs, rowNum) -> mapInvoice(rs), args);
        return invoices.stream().findFirst();
    }

    private static Invoice mapInvoice(ResultSet rs) throws SQLException {
        return new Invoice(
                rs.getString("id"),
                rs.getString("order_id"),
                rs.getString("owner_ref"),
                InvoiceStatus.valueOf(rs.getString("status")),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                rs.getString("file_name"),
                rs.getString("content_type"),
                rs.getLong("expected_size_bytes"),
                rs.getString("expected_sha256"),
                rs.getString("object_key"),
                toInstant(rs.getObject("upload_expires_at", OffsetDateTime.class)),
                toInstant(rs.getObject("uploaded_at", OffsetDateTime.class)),
                toInstant(rs.getObject("processed_at", OffsetDateTime.class)),
                rs.getString("failure_reason"),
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
        return instant == null ? null : OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

### File 34.11: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

Status: `UPDATED` — Adds GET /v1/invoices mapping; existing endpoints unchanged.

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.security.InvoiceActor;
import com.example.ecommerce.invoice.service.InvoiceService;
import com.example.ecommerce.invoice.service.UploadRequestResult;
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

@RestController
@RequestMapping("/v1/invoices")
public class InvoiceController {
    private final InvoiceService invoiceService;

    public InvoiceController(InvoiceService invoiceService) {
        this.invoiceService = invoiceService;
    }

    @PostMapping("/upload-requests")
    @ResponseStatus(HttpStatus.CREATED)
    public UploadRequestResponse createUploadRequest(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody UploadRequest request,
            JwtAuthenticationToken authentication) {
        UploadRequestResult result = invoiceService.createUploadRequest(
                idempotencyKey, request, InvoiceActor.from(authentication));
        return UploadRequestResponse.from(result.invoice(), result.uploadUrl());
    }

    @PostMapping("/{invoiceId}/complete")
    public InvoiceResponse complete(
            @PathVariable("invoiceId") String invoiceId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            JwtAuthenticationToken authentication) {
        Invoice invoice = invoiceService.complete(
                invoiceId, idempotencyKey, InvoiceActor.from(authentication));
        return InvoiceResponse.from(invoice);
    }

    @GetMapping
    public InvoicePageResponse listInvoices(
            @RequestParam(value = "orderId", required = false) String orderId,
            @RequestParam(value = "status", required = false) String status,
            @RequestParam(value = "from", required = false) String from,
            @RequestParam(value = "to", required = false) String to,
            @RequestParam(value = "limit", defaultValue = "20") int limit,
            @RequestParam(value = "cursor", required = false) String cursor,
            JwtAuthenticationToken authentication) {
        return InvoicePageResponse.from(invoiceService.listInvoices(
                orderId, status, from, to, limit, cursor, InvoiceActor.from(authentication)));
    }

    @GetMapping("/{invoiceId}")
    public InvoiceResponse getInvoice(
            @PathVariable("invoiceId") String invoiceId,
            JwtAuthenticationToken authentication) {
        return InvoiceResponse.from(invoiceService.getInvoice(invoiceId, InvoiceActor.from(authentication)));
    }

    @GetMapping("/{invoiceId}/download-url")
    public DownloadUrlResponse getDownloadUrl(
            @PathVariable("invoiceId") String invoiceId,
            JwtAuthenticationToken authentication) {
        return invoiceService.createDownloadUrl(invoiceId, InvoiceActor.from(authentication));
    }
}
```

### File 34.12: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/SecurityConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/SecurityConfig.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/SecurityConfig.java`

Status: `UPDATED` — Adds GET /v1/invoices own/read.all matcher before /v1/invoices/* matchers.

```java
package com.example.ecommerce.invoice.config;

import com.example.ecommerce.invoice.web.RestAccessDeniedHandler;
import com.example.ecommerce.invoice.web.RestAuthenticationEntryPoint;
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
                        .requestMatchers(HttpMethod.POST, "/v1/invoices/upload-requests")
                        .hasAuthority("SCOPE_invoices.write")
                        .requestMatchers(HttpMethod.POST, "/v1/invoices/*/complete")
                        .hasAuthority("SCOPE_invoices.write")
                        .requestMatchers(HttpMethod.GET, "/v1/invoices/*/download-url")
                        .hasAnyAuthority("SCOPE_invoices.read.own", "SCOPE_invoices.read.all")
                        .requestMatchers(HttpMethod.GET, "/v1/invoices")
                        .hasAnyAuthority("SCOPE_invoices.read.own", "SCOPE_invoices.read.all")
                        .requestMatchers(HttpMethod.GET, "/v1/invoices/*")
                        .hasAnyAuthority("SCOPE_invoices.read.own", "SCOPE_invoices.read.all")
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

### File 34.13: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java`

Full application-repository-relative path: `services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java`

Status: `UPDATED` — Maps OrderReferenceRejectedException to HTTP 409 ORDER_REFERENCE_INVALID.

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.IdempotencyConflictException;
import com.example.ecommerce.invoice.domain.InvoiceAccessDeniedException;
import com.example.ecommerce.invoice.domain.InvoiceNotFoundException;
import com.example.ecommerce.invoice.domain.InvoiceNotReadyException;
import com.example.ecommerce.invoice.domain.InvoiceUploadNotReadyException;
import com.example.ecommerce.invoice.domain.OrderReferenceRejectedException;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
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
    @ExceptionHandler(InvoiceNotFoundException.class)
    ProblemDetail handleNotFound(InvoiceNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Invoice not found", "INVOICE_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvoiceAccessDeniedException.class)
    ProblemDetail handleAccessDenied(InvoiceAccessDeniedException ex, HttpServletRequest request) {
        return problem(HttpStatus.FORBIDDEN, "Forbidden", "FORBIDDEN", ex.getMessage(), request);
    }

    @ExceptionHandler(InvoiceUploadNotReadyException.class)
    ProblemDetail handleUploadNotReady(InvoiceUploadNotReadyException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Upload not found", "INVOICE_UPLOAD_NOT_READY",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvoiceNotReadyException.class)
    ProblemDetail handleNotReady(InvoiceNotReadyException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Invoice not ready", "INVOICE_NOT_READY",
                ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
                ex.getMessage(), request);
    }

    @ExceptionHandler(OrderReferenceRejectedException.class)
    ProblemDetail handleOrderReference(OrderReferenceRejectedException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Order reference invalid", "ORDER_REFERENCE_INVALID",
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

### File 34.14: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application.yml`

Full application-repository-relative path: `services/invoice-service/src/main/resources/application.yml`

Status: `UPDATED` — Adds ecommerce.invoices.order-reference env-overridable settings.

```yaml
spring:
  application:
    name: invoice-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/invoices}
    username: ${DB_USERNAME:invoices}
    password: ${DB_PASSWORD:invoices}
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
    name: invoice-service
    description: Invoicing bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/invoices-proof}
    audience: ${OAUTH_AUDIENCE:invoice-service}
  invoices:
    storage:
      endpoint: ${INVOICE_STORAGE_ENDPOINT:http://127.0.0.1:19000}
      region: ${INVOICE_STORAGE_REGION:us-east-1}
      access-key: ${INVOICE_STORAGE_ACCESS_KEY:minioadmin}
      secret-key: ${INVOICE_STORAGE_SECRET_KEY:minioadmin}
      bucket: ${INVOICE_STORAGE_BUCKET:invoice-documents}
      presign-ttl: ${INVOICE_PRESIGN_TTL:PT10M}
      max-size-bytes: ${INVOICE_MAX_SIZE_BYTES:10485760}
      allowed-content-types:
        - application/pdf
        - image/png
        - image/jpeg
    order-reference:
      enabled: ${INVOICE_ORDER_REFERENCE_ENABLED:true}
      base-url: ${ORDER_SERVICE_BASE_URL:http://127.0.0.1:8083}
      token-uri: ${INVOICE_ORDER_TOKEN_URI:http://127.0.0.1:18080/realms/ecommerce/protocol/openid-connect/token}
      client-id: ${INVOICE_ORDER_CLIENT_ID:invoice-service}
      client-secret: ${INVOICE_ORDER_CLIENT_SECRET:local-invoice-secret}
      scope: ${INVOICE_ORDER_SCOPE:orders.internal.reference}
      required-status: ${INVOICE_ORDER_REQUIRED_STATUS:CONFIRMED}
      validate-owner: ${INVOICE_ORDER_VALIDATE_OWNER:true}
      connect-timeout-ms: ${INVOICE_ORDER_CONNECT_TIMEOUT_MS:2000}
      request-timeout-ms: ${INVOICE_ORDER_REQUEST_TIMEOUT_MS:5000}
    storage-events:
      scheduling-enabled: ${INVOICE_STORAGE_EVENTS_SCHEDULING_ENABLED:true}
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${INVOICE_STORAGE_EVENT_CLIENT_ID:invoice-service-storage-consumer}
      group-id: ${INVOICE_STORAGE_EVENT_GROUP_ID:invoice-service-storage-consumer}
      topic: ${INVOICE_STORAGE_EVENT_TOPIC:ecom.invoices.storage.v1}
      dlq-topic: ${INVOICE_STORAGE_EVENT_DLQ_TOPIC:ecom.invoices.storage.dlq.v1}
      poll-interval-ms: ${INVOICE_STORAGE_EVENT_POLL_INTERVAL_MS:1000}
      initial-delay-ms: ${INVOICE_STORAGE_EVENT_INITIAL_DELAY_MS:1000}
      max-poll-records: ${INVOICE_STORAGE_EVENT_MAX_POLL_RECORDS:50}
      max-attempts: ${INVOICE_STORAGE_EVENT_MAX_ATTEMPTS:3}
      send-timeout-ms: ${INVOICE_STORAGE_EVENT_SEND_TIMEOUT_MS:10000}
  outbox:
    kafka:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_OUTBOX_CLIENT_ID:invoice-service-outbox-relay}
      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}
      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}
      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}
      batch-size: ${OUTBOX_BATCH_SIZE:50}
      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}
```

### File 34.15: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

Full application-repository-relative path: `services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

Status: `UPDATED` — Adds listInvoicesSupportsOwnershipFiltersCursorAndValidation real Keycloak+Postgres/MinIO test; disables order-reference feature in isolated tests.

```java
package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.service.FileValidation;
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
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.invoices.storage-events.scheduling-enabled=false", "ecommerce.invoices.order-reference.enabled=false"})
class InvoiceServiceIntegrationTests {
    static final String MINIO_IMAGE =
            "cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a";
    static final String BUCKET = "invoice-documents";

    private static final class MinioContainer extends GenericContainer<MinioContainer> {
        MinioContainer(DockerImageName image) {
            super(image);
            addEnv("MINIO_ROOT_USER", "minioadmin");
            addEnv("MINIO_ROOT_PASSWORD", "minioadmin");
            setCommand("server", "/tmp/data", "--address", ":9000", "--console-address", ":9001");
            addExposedPort(9000);
            setWaitStrategy(Wait.forHttp("/minio/health/live").forPort(9000)
                    .withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "invoices-proof";
    private static final String AUDIENCE = "invoice-service";
    private static final String ADMIN_CUSTOMER_REF = "cust_invoice_admin";

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final MinioContainer MINIO = new MinioContainer(DockerImageName.parse(MINIO_IMAGE));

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

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        POSTGRES.start();
        MINIO.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "invoices.write");
        createClientScope(adminAccessToken, "invoices.read.own");
        createClientScope(adminAccessToken, "invoices.read.all");
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("invoices.write", "invoices.read.own", "invoices.read.all"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_CUSTOMER_REF, "admin-pass");
        createUser(adminAccessToken, "cust_invoice_a", "customer-a-pass");
        createUser(adminAccessToken, "cust_invoice_b", "customer-b-pass");
        createUser(adminAccessToken, "cust_invoice_auditor", "auditor-pass");
        createUser(adminAccessToken, "cust_invoice_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_CUSTOMER_REF, "admin-pass",
                "openid invoices.write invoices.read.own invoices.read.all");
        customerAToken = passwordToken(AUDIENCE, "cust_invoice_a", "customer-a-pass",
                "openid invoices.write invoices.read.own");
        customerBToken = passwordToken(AUDIENCE, "cust_invoice_b", "customer-b-pass",
                "openid invoices.write invoices.read.own");
        auditorToken = passwordToken(AUDIENCE, "cust_invoice_auditor", "auditor-pass",
                "openid invoices.read.all");
        writerOnlyToken = passwordToken(AUDIENCE, "cust_invoice_writer", "writer-pass",
                "openid invoices.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_CUSTOMER_REF, "admin-pass", "openid");
    }

    @DynamicPropertySource
    static void externalProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
        registry.add("ecommerce.invoices.storage.endpoint",
                () -> "http://127.0.0.1:" + MINIO.getMappedPort(9000));
        registry.add("ecommerce.invoices.storage.region", () -> "us-east-1");
        registry.add("ecommerce.invoices.storage.access-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.secret-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.bucket", () -> BUCKET);
        registry.add("ecommerce.invoices.storage.presign-ttl", () -> "PT10M");
        registry.add("ecommerce.invoices.storage.max-size-bytes", () -> "10485760");
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        MINIO.close();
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
    void uploadRequestCompleteDownloadLifecycleAndIdempotencyWork() throws Exception {
        byte[] bytes = "%PDF-1.4 synthetic invoice proof".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        String requestBody = uploadBody("ord_inv_1", "invoice.pdf", "application/pdf", bytes.length, sha256);

        HttpResponse<String> uploadRequest = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-1", requestBody);
        assertEquals(201, uploadRequest.statusCode(), uploadRequest.body());
        String invoiceId = JsonPath.read(uploadRequest.body(), "$.invoiceId");
        String objectKey = JsonPath.read(uploadRequest.body(), "$.objectKey");
        String uploadUrl = JsonPath.read(uploadRequest.body(), "$.uploadUrl");
        assertTrue(invoiceId.startsWith("inv_"));
        assertEquals("UPLOAD_REQUESTED", JsonPath.read(uploadRequest.body(), "$.status"));
        assertTrue(objectKey.startsWith("uploads/" + invoiceId + "/"));
        assertNotNull(uploadUrl);
        assertEquals("corr-inv-1", uploadRequest.headers().firstValue("X-Correlation-Id").orElse(null));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.upload_requested.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> replay = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-2", requestBody);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(invoiceId, JsonPath.read(replay.body(), "$.invoiceId"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM invoices WHERE order_id = 'ord_inv_1'", Integer.class));

        HttpResponse<String> conflict = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-3",
                uploadBody("ord_inv_1", "invoice.pdf", "application/pdf", bytes.length, "0".repeat(64)));
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));

        HttpResponse<String> putResponse = putPresigned(uploadUrl, bytes, "application/pdf");
        assertEquals(200, putResponse.statusCode(), putResponse.body());

        HttpResponse<String> complete = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-inv-1", "corr-inv-4");
        assertEquals(200, complete.statusCode(), complete.body());
        assertEquals("PROCESSED", JsonPath.read(complete.body(), "$.status"));
        assertNotNull(JsonPath.read(complete.body(), "$.processedAt"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, invoiceId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> completeReplay = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-inv-2", "corr-inv-5");
        assertEquals(200, completeReplay.statusCode(), completeReplay.body());
        assertEquals("PROCESSED", JsonPath.read(completeReplay.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, invoiceId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> fetched = get("/v1/invoices/" + invoiceId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("PROCESSED", JsonPath.read(fetched.body(), "$.status"));
        assertEquals("invoice.pdf", JsonPath.read(fetched.body(), "$.fileName"));

        HttpResponse<String> download = get("/v1/invoices/" + invoiceId + "/download-url");
        assertEquals(200, download.statusCode(), download.body());
        String downloadUrl = JsonPath.read(download.body(), "$.downloadUrl");
        HttpResponse<byte[]> downloaded = client.send(
                HttpRequest.newBuilder(URI.create(downloadUrl)).timeout(Duration.ofSeconds(10)).GET().build(),
                HttpResponse.BodyHandlers.ofByteArray());
        assertEquals(200, downloaded.statusCode());
        assertEquals(sha256, FileValidation.sha256Hex(downloaded.body()));
    }

    @Test
    void invalidMagicBytesAndChecksumMoveObjectToQuarantine() throws Exception {
        byte[] notPdf = "this is not a pdf".getBytes(StandardCharsets.US_ASCII);
        String badMagicSha = FileValidation.sha256Hex(notPdf);
        HttpResponse<String> badMagicRequest = post("/v1/invoices/upload-requests", "up-quar-1", "corr-quar-1",
                uploadBody("ord_inv_quar_1", "bad.pdf", "application/pdf", notPdf.length, badMagicSha));
        assertEquals(201, badMagicRequest.statusCode(), badMagicRequest.body());
        String badMagicId = JsonPath.read(badMagicRequest.body(), "$.invoiceId");
        String badMagicUrl = JsonPath.read(badMagicRequest.body(), "$.uploadUrl");
        assertEquals(200, putPresigned(badMagicUrl, notPdf, "application/pdf").statusCode());
        HttpResponse<String> badMagicComplete = postNoBody("/v1/invoices/" + badMagicId + "/complete",
                "complete-quar-1", "corr-quar-2");
        assertEquals(200, badMagicComplete.statusCode(), badMagicComplete.body());
        assertEquals("QUARANTINED", JsonPath.read(badMagicComplete.body(), "$.status"));
        assertEquals("MAGIC_BYTES_MISMATCH", JsonPath.read(badMagicComplete.body(), "$.failureReason"));
        String quarantinedKey = JsonPath.read(badMagicComplete.body(), "$.objectKey");
        assertTrue(quarantinedKey.startsWith("quarantine/"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, badMagicId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.failed.v1'
                """, Integer.class, badMagicId));
        String failedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'invoices.invoice.failed.v1'
                """, String.class, badMagicId);
        assertTrue(failedPayload.contains("MAGIC_BYTES_MISMATCH"));
        assertTrue(failedPayload.contains("quarantine/"));

        HttpResponse<String> downloadNotReady = get("/v1/invoices/" + badMagicId + "/download-url");
        assertEquals(409, downloadNotReady.statusCode(), downloadNotReady.body());
        assertEquals("INVOICE_NOT_READY", JsonPath.read(downloadNotReady.body(), "$.code"));

        byte[] goodPdf = "%PDF-1.7 valid bytes".getBytes(StandardCharsets.US_ASCII);
        HttpResponse<String> checksumRequest = post("/v1/invoices/upload-requests", "up-quar-2", "corr-quar-3",
                uploadBody("ord_inv_quar_2", "wrong-sha.pdf", "application/pdf", goodPdf.length, "a".repeat(64)));
        assertEquals(201, checksumRequest.statusCode(), checksumRequest.body());
        String checksumId = JsonPath.read(checksumRequest.body(), "$.invoiceId");
        String checksumUrl = JsonPath.read(checksumRequest.body(), "$.uploadUrl");
        assertEquals(200, putPresigned(checksumUrl, goodPdf, "application/pdf").statusCode());
        HttpResponse<String> checksumComplete = postNoBody("/v1/invoices/" + checksumId + "/complete",
                "complete-quar-2", "corr-quar-4");
        assertEquals(200, checksumComplete.statusCode(), checksumComplete.body());
        assertEquals("QUARANTINED", JsonPath.read(checksumComplete.body(), "$.status"));
        assertEquals("CHECKSUM_MISMATCH", JsonPath.read(checksumComplete.body(), "$.failureReason"));
    }

    @Test
    void listInvoicesSupportsOwnershipFiltersCursorAndValidation() throws Exception {
        byte[] bytes = "%PDF-1.4 list api proof".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        HttpResponse<String> a1 = postWithToken("/v1/invoices/upload-requests", "list-inv-a1",
                customerAToken, "corr-list-a1",
                uploadBody("ord_list_a1", "a1.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(201, a1.statusCode(), a1.body());
        String invA1 = JsonPath.read(a1.body(), "$.invoiceId");
        HttpResponse<String> a2 = postWithToken("/v1/invoices/upload-requests", "list-inv-a2",
                customerAToken, "corr-list-a2",
                uploadBody("ord_list_a2", "a2.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(201, a2.statusCode(), a2.body());
        String invA2 = JsonPath.read(a2.body(), "$.invoiceId");
        HttpResponse<String> b1 = postWithToken("/v1/invoices/upload-requests", "list-inv-b1",
                customerBToken, "corr-list-b1",
                uploadBody("ord_list_b1", "b1.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(201, b1.statusCode(), b1.body());
        String invB1 = JsonPath.read(b1.body(), "$.invoiceId");

        HttpResponse<String> own = getWithToken("/v1/invoices?orderId=ord_list_a1", customerAToken);
        assertEquals(200, own.statusCode(), own.body());
        assertEquals(invA1, JsonPath.read(own.body(), "$.invoices[0].invoiceId"));
        HttpResponse<String> ownOther = getWithToken("/v1/invoices?orderId=ord_list_b1", customerAToken);
        assertEquals(200, ownOther.statusCode(), ownOther.body());
        assertEquals(0, ((List<?>) JsonPath.read(ownOther.body(), "$.invoices")).size());

        HttpResponse<String> pageOne = getWithToken("/v1/invoices?limit=1", customerAToken);
        assertEquals(200, pageOne.statusCode(), pageOne.body());
        String cursor = JsonPath.read(pageOne.body(), "$.nextCursor");
        assertNotNull(cursor);
        HttpResponse<String> pageTwo = getWithToken(
                "/v1/invoices?limit=1&cursor=" + URLEncoder.encode(cursor, StandardCharsets.UTF_8),
                customerAToken);
        assertEquals(200, pageTwo.statusCode(), pageTwo.body());
        List<String> ids = List.of(
                JsonPath.read(pageOne.body(), "$.invoices[0].invoiceId"),
                JsonPath.read(pageTwo.body(), "$.invoices[0].invoiceId"));
        assertTrue(ids.contains(invA1) && ids.contains(invA2) && !ids.contains(invB1));

        HttpResponse<String> readAll = getWithToken(
                "/v1/invoices?orderId=ord_list_b1", auditorToken);
        assertEquals(200, readAll.statusCode(), readAll.body());
        assertEquals(invB1, JsonPath.read(readAll.body(), "$.invoices[0].invoiceId"));

        assertEquals(400, getWithToken("/v1/invoices?limit=0", customerAToken).statusCode());
        assertEquals(400, getWithToken("/v1/invoices?status=NOPE", customerAToken).statusCode());
        assertEquals(400, getWithToken("/v1/invoices?from=2026-12-17T00:00:00Z&to=2026-12-16T00:00:00Z",
                customerAToken).statusCode());
    }

    @Test
    void missingUploadValidationNotFoundAndHealthContractsWork() throws Exception {
        byte[] bytes = "%PDF-1.4 missing upload".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        HttpResponse<String> uploadRequest = post("/v1/invoices/upload-requests", "up-missing-1", "corr-missing-1",
                uploadBody("ord_inv_missing_1", "missing.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(201, uploadRequest.statusCode(), uploadRequest.body());
        String invoiceId = JsonPath.read(uploadRequest.body(), "$.invoiceId");
        HttpResponse<String> complete = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-missing-1", "corr-missing-2");
        assertEquals(409, complete.statusCode(), complete.body());
        assertEquals("INVOICE_UPLOAD_NOT_READY", JsonPath.read(complete.body(), "$.code"));

        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/invoices/upload-requests"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(uploadBody(
                        "ord_x", "x.pdf", "application/pdf", bytes.length, sha256)))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = post("/v1/invoices/upload-requests", "up-invalid-1", "corr-invalid-1", """
                {"orderId":"","fileName":"bad name","contentType":"text/plain","sizeBytes":0,"sha256":"short"}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unsupportedType = post("/v1/invoices/upload-requests", "up-invalid-2", "corr-invalid-2",
                uploadBody("ord_inv_x", "file.txt", "text/plain", 5, "b".repeat(64)));
        assertEquals(400, unsupportedType.statusCode(), unsupportedType.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(unsupportedType.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/invoices/inv_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("INVOICE_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("invoice-service"));
    }


    @Test
    void securityEnforcesJwtAudienceScopesAndInvoiceOwnership() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/invoices/inv_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/invoices/inv_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/invoices/inv_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        byte[] bytes = "%PDF-1.4 customer a invoice".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        String uploadBody = uploadBody("ord_inv_sec_1", "sec.pdf", "application/pdf", bytes.length, sha256);
        HttpResponse<String> created = postWithToken("/v1/invoices/upload-requests", "up-sec-a-1",
                customerAToken, "corr-sec-a-1", uploadBody);
        assertEquals(201, created.statusCode(), created.body());
        String invoiceId = JsonPath.read(created.body(), "$.invoiceId");
        String uploadUrl = JsonPath.read(created.body(), "$.uploadUrl");
        assertEquals("cust_invoice_a", jdbcTemplate.queryForObject(
                "SELECT owner_ref FROM invoices WHERE id = ?", String.class, invoiceId));

        HttpResponse<String> replayByA = postWithToken("/v1/invoices/upload-requests", "up-sec-a-1",
                customerAToken, "corr-sec-a-2", uploadBody);
        assertEquals(201, replayByA.statusCode(), replayByA.body());
        assertEquals(invoiceId, JsonPath.read(replayByA.body(), "$.invoiceId"));

        HttpResponse<String> replayByB = postWithToken("/v1/invoices/upload-requests", "up-sec-a-1",
                customerBToken, "corr-sec-b-replay", uploadBody);
        assertEquals(403, replayByB.statusCode(), replayByB.body());
        assertEquals("FORBIDDEN", JsonPath.read(replayByB.body(), "$.code"));

        HttpResponse<String> customerAGet = getWithToken("/v1/invoices/" + invoiceId, customerAToken);
        assertEquals(200, customerAGet.statusCode(), customerAGet.body());
        assertEquals("UPLOAD_REQUESTED", JsonPath.read(customerAGet.body(), "$.status"));

        HttpResponse<String> customerBGet = getWithToken("/v1/invoices/" + invoiceId, customerBToken);
        assertEquals(403, customerBGet.statusCode(), customerBGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBGet.body(), "$.code"));

        assertEquals(200, putPresigned(uploadUrl, bytes, "application/pdf").statusCode());

        HttpResponse<String> customerBComplete = postNoBodyWithToken(
                "/v1/invoices/" + invoiceId + "/complete", "complete-sec-b", customerBToken, "corr-sec-b-comp");
        assertEquals(403, customerBComplete.statusCode(), customerBComplete.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBComplete.body(), "$.code"));
        assertEquals("UPLOAD_REQUESTED", JsonPath.read(
                getWithToken("/v1/invoices/" + invoiceId, customerAToken).body(), "$.status"));

        HttpResponse<String> customerAComplete = postNoBodyWithToken(
                "/v1/invoices/" + invoiceId + "/complete", "complete-sec-a", customerAToken, "corr-sec-a-comp");
        assertEquals(200, customerAComplete.statusCode(), customerAComplete.body());
        assertEquals("PROCESSED", JsonPath.read(customerAComplete.body(), "$.status"));

        HttpResponse<String> customerADownload = getWithToken(
                "/v1/invoices/" + invoiceId + "/download-url", customerAToken);
        assertEquals(200, customerADownload.statusCode(), customerADownload.body());
        assertNotNull(JsonPath.read(customerADownload.body(), "$.downloadUrl"));

        HttpResponse<String> customerBDownload = getWithToken(
                "/v1/invoices/" + invoiceId + "/download-url", customerBToken);
        assertEquals(403, customerBDownload.statusCode(), customerBDownload.body());
        assertEquals("FORBIDDEN", JsonPath.read(customerBDownload.body(), "$.code"));

        HttpResponse<String> auditorGet = getWithToken("/v1/invoices/" + invoiceId, auditorToken);
        assertEquals(200, auditorGet.statusCode(), auditorGet.body());
        HttpResponse<String> auditorDownload = getWithToken(
                "/v1/invoices/" + invoiceId + "/download-url", auditorToken);
        assertEquals(200, auditorDownload.statusCode(), auditorDownload.body());
        HttpResponse<String> auditorCreate = postWithToken("/v1/invoices/upload-requests", "up-sec-aud",
                auditorToken, "corr-sec-aud", uploadBody(
                        "ord_inv_sec_aud", "aud.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(403, auditorCreate.statusCode(), auditorCreate.body());
        assertEquals("FORBIDDEN", JsonPath.read(auditorCreate.body(), "$.code"));

        HttpResponse<String> writerCreate = postWithToken("/v1/invoices/upload-requests", "up-sec-writer",
                writerOnlyToken, "corr-sec-writer", uploadBody(
                        "ord_inv_sec_writer", "writer.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(201, writerCreate.statusCode(), writerCreate.body());
        String writerInvoiceId = JsonPath.read(writerCreate.body(), "$.invoiceId");
        HttpResponse<String> writerGet = getWithToken("/v1/invoices/" + writerInvoiceId, writerOnlyToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private static String uploadBody(String orderId, String fileName, String contentType, long size, String sha256) {
        return """
                {"orderId":"%s","fileName":"%s","contentType":"%s","sizeBytes":%d,"sha256":"%s"}
                """.formatted(orderId, fileName, contentType, size, sha256);
    }

    private HttpResponse<String> putPresigned(String url, byte[] bytes, String contentType) throws Exception {
        HttpRequest request = HttpRequest.newBuilder(URI.create(url))
                .header("Content-Type", contentType)
                .timeout(Duration.ofSeconds(10))
                .PUT(HttpRequest.BodyPublishers.ofByteArray(bytes))
                .build();
        return client.send(request, HttpResponse.BodyHandlers.ofString());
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

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return postNoBodyWithToken(path, idempotencyKey, adminToken, correlationId);
    }

    private HttpResponse<String> postNoBodyWithToken(
            String path, String idempotencyKey, String token, String correlationId) throws Exception {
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
                {"name":"%s","description":"Invoice API scope %s","protocol":"openid-connect",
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
                   {"name":"invoice-audience","protocol":"openid-connect",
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

### File 34.16: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceOutboxRelayIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceOutboxRelayIntegrationTests.java`

Full application-repository-relative path: `services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceOutboxRelayIntegrationTests.java`

Status: `UPDATED` — Disables order-reference property in test context only.

```java
package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.outbox.InvoiceOutboxRelay;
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
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.invoices.storage-events.scheduling-enabled=false", "ecommerce.invoices.order-reference.enabled=false"})
class InvoiceOutboxRelayIntegrationTests {
    private static final String KAFKA_IMAGE =
            "apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f";
    private static final String MINIO_IMAGE =
            "cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a";
    private static final int KAFKA_PORT = 19092;

    private static final class MinioContainer extends GenericContainer<MinioContainer> {
        MinioContainer(DockerImageName image) {
            super(image);
            addEnv("MINIO_ROOT_USER", "minioadmin");
            addEnv("MINIO_ROOT_PASSWORD", "minioadmin");
            setCommand("server", "/tmp/data", "--address", ":9000", "--console-address", ":9001");
            addExposedPort(9000);
            setWaitStrategy(Wait.forHttp("/minio/health/live").forPort(9000)
                    .withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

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
    static final MinioContainer MINIO = new MinioContainer(DockerImageName.parse(MINIO_IMAGE));

    static {
        POSTGRES.start();
        MINIO.start();
        KAFKA.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.invoices.storage.endpoint",
                () -> "http://127.0.0.1:" + MINIO.getMappedPort(9000));
        registry.add("ecommerce.invoices.storage.region", () -> "us-east-1");
        registry.add("ecommerce.invoices.storage.access-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.secret-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.bucket", () -> "invoice-documents");
        registry.add("ecommerce.outbox.kafka.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.outbox.kafka.max-attempts", () -> "2");
        registry.add("ecommerce.outbox.kafka.batch-size", () -> "20");
        registry.add("ecommerce.outbox.kafka.send-timeout-ms", () -> "10000");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        MINIO.close();
        POSTGRES.close();
    }

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    InvoiceOutboxRelay relay;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() throws Exception {
        Instant now = Instant.parse("2026-12-16T10:00:00Z");
        UUID validId = UUID.randomUUID();
        UUID validEventId = UUID.randomUUID();
        Object payload = objectMapper.readTree("""
                {"invoiceId": "inv_relay_1", "orderId": "ord_relay_1", "documentId": "doc_relay_1", "objectKey": "invoices/inv_relay_1.pdf", "status": "PROCESSED", "contentType": "application/pdf", "sizeBytes": 1234, "processedAt": "2026-12-16T10:00:00Z"}
                """);
        String envelope = envelope(validEventId, "invoices.invoice.processed.v1", "invoice-service", "Invoice",
                "inv_relay_1", "ecom.invoices.v1-invoices.invoice.processed.v1-value", "corr-relay-1", now, payload);
        Map<String, String> headers = Map.of("eventType", "invoices.invoice.processed.v1",
                "correlationId", "corr-relay-1", "schemaSubject", "ecom.invoices.v1-invoices.invoice.processed.v1-value");
        insertOutbox(validId, validEventId, "invoices.invoice.processed.v1", "inv_relay_1", envelope,
                objectMapper.writeValueAsString(headers), now);

        UUID failingId = UUID.randomUUID();
        UUID failingEventId = UUID.randomUUID();
        String failingEnvelope = envelope(failingEventId, "bogus.event.v1", "invoice-service", "Invoice",
                "inv_relay_1", "bogus-value", "corr-relay-2", now, Map.of("value", "x"));
        insertOutbox(failingId, failingEventId, "bogus.event.v1", "inv_relay_1", failingEnvelope,
                "{}", now);

        InvoiceOutboxRelay.RelayResult first = relay.relayDueEvents();
        assertEquals(2, first.processed(), first.toString());
        assertEquals(1, first.published(), first.toString());
        assertEquals(1, first.failed(), first.toString());

        ConsumerRecord<String, String> record = awaitRecord("ecom.invoices.v1", "inv_relay_1");
        assertEquals("inv_relay_1", record.key());
        assertNotNull(record.headers().lastHeader("eventId"));
        assertNotNull(record.headers().lastHeader("eventType"));
        assertNotNull(record.headers().lastHeader("schemaSubject"));
        assertNotNull(record.headers().lastHeader("correlationId"));
        assertEquals(validEventId.toString(),
                new String(record.headers().lastHeader("eventId").value(), StandardCharsets.UTF_8));
        assertContractEnvelope(objectMapper, record.value(), "invoices.invoice.processed.v1", "ecom.invoices.v1-invoices.invoice.processed.v1-value");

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

        InvoiceOutboxRelay.RelayResult second = relay.relayDueEvents();
        assertEquals(1, second.processed(), second.toString());
        assertEquals(0, second.published(), second.toString());
        assertEquals(1, second.failed(), second.toString());
        Map<String, Object> deadLettered = jdbcTemplate.queryForMap(
                "SELECT published_at, attempts, last_error FROM outbox WHERE id = ?", failingId);
        assertNull(deadLettered.get("published_at"));
        assertEquals(2, ((Number) deadLettered.get("attempts")).intValue());
        assertTrue(deadLettered.get("last_error").toString().contains("No Kafka topic mapping"));

        InvoiceOutboxRelay.RelayResult third = relay.relayDueEvents();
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
        assertEquals("invoice-service", envelope.get("producer").asString());
        JsonNode payload = envelope.get("payload");
        for (JsonNode required : schema.get("properties").get("payload").get("required")) {
            assertTrue(payload.has(required.asString()), "Missing payload field " + required.asString());
        }
    }
}
```

### File 34.17: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceStorageEventIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceStorageEventIntegrationTests.java`

Full application-repository-relative path: `services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceStorageEventIntegrationTests.java`

Status: `UPDATED` — Disables order-reference property in test context only.

```java
package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.outbox.InvoiceEventFactory;
import com.example.ecommerce.invoice.repository.InvoiceRepository;
import com.example.ecommerce.invoice.service.FileValidation;
import com.example.ecommerce.invoice.service.InvoiceStorageEventConsumer;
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
import software.amazon.awssdk.core.sync.RequestBody;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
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
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false",
                "ecommerce.invoices.storage-events.scheduling-enabled=false", "ecommerce.invoices.order-reference.enabled=false"})
class InvoiceStorageEventIntegrationTests {
    private static final String KAFKA_IMAGE =
            "apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f";
    private static final String MINIO_IMAGE =
            "cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a";
    private static final int KAFKA_PORT = 19092;
    private static final String BUCKET = "invoice-documents";
    private static final String EICAR =
            "X5O!P%@AP[4\\PZX54(P^)7CC)7}$EICAR-STANDARD-ANTIVIRUS-TEST-FILE!$H+H*";

    private static final class MinioContainer extends GenericContainer<MinioContainer> {
        MinioContainer(DockerImageName image) {
            super(image);
            addEnv("MINIO_ROOT_USER", "minioadmin");
            addEnv("MINIO_ROOT_PASSWORD", "minioadmin");
            setCommand("server", "/tmp/data", "--address", ":9000", "--console-address", ":9001");
            addExposedPort(9000);
            setWaitStrategy(Wait.forHttp("/minio/health/live").forPort(9000)
                    .withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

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
    static final MinioContainer MINIO = new MinioContainer(DockerImageName.parse(MINIO_IMAGE));
    static final KafkaContainer KAFKA = new KafkaContainer();

    static {
        POSTGRES.start();
        MINIO.start();
        KAFKA.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.invoices.storage.endpoint",
                () -> "http://127.0.0.1:" + MINIO.getMappedPort(9000));
        registry.add("ecommerce.invoices.storage.region", () -> "us-east-1");
        registry.add("ecommerce.invoices.storage.access-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.secret-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.bucket", () -> BUCKET);
        registry.add("ecommerce.outbox.kafka.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.invoices.storage-events.bootstrap-servers",
                () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.invoices.storage-events.group-id", () -> "invoice-storage-test");
        registry.add("ecommerce.invoices.storage-events.max-attempts", () -> "2");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        MINIO.close();
        POSTGRES.close();
    }

    @Autowired
    JdbcTemplate jdbcTemplate;

    @Autowired
    InvoiceRepository invoiceRepository;

    @Autowired
    InvoiceEventFactory eventFactory;

    @Autowired
    InvoiceStorageEventConsumer consumer;

    @Autowired
    S3Client s3Client;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void storageEventsAuthoritativelyCompleteProcessQuarantineRetryDeadLetterAndDeduplicate() throws Exception {
        byte[] validPdf = "%PDF-1.4 storage event proof".getBytes(StandardCharsets.US_ASCII);
        Invoice processedInvoice = seedInvoice("inv_storage_ok", "ord_storage_ok", "storage-ok.pdf", validPdf);
        putObject(processedInvoice.objectKey(), validPdf);
        String okEventId = UUID.randomUUID().toString();
        String okEnvelope = envelope(okEventId, processedInvoice, validPdf.length, "etag-ok");
        sendEvent(okEnvelope);
        PollTotals ok = pollUntil(result -> result.processed() > 0);
        assertEquals(1, ok.processed);

        assertEquals("PROCESSED", jdbcTemplate.queryForObject(
                "SELECT status FROM invoices WHERE id = 'inv_storage_ok'", String.class));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = 'inv_storage_ok'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'inv_storage_ok' AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class));
        Integer byteaColumns = jdbcTemplate.queryForObject("""
                SELECT count(*) FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name IN ('invoices', 'documents', 'storage_events')
                  AND data_type = 'bytea'
                """, Integer.class);
        assertEquals(0, byteaColumns);
        assertEquals("PROCESSED", jdbcTemplate.queryForObject(
                "SELECT status FROM storage_events WHERE event_id = ?", String.class, okEventId));

        // Duplicate eventId must be ignored without duplicate outbox/document/state.
        sendEvent(okEnvelope);
        PollTotals duplicate = pollUntil(result -> result.duplicates() > 0);
        assertEquals(1, duplicate.duplicates);
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = 'inv_storage_ok'", Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'inv_storage_ok' AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class));

        // Malware scan stage quarantines EICAR object and records failed event.
        byte[] infected = ("%PDF-1.4\n" + EICAR + "\n").getBytes(StandardCharsets.US_ASCII);
        Invoice infectedInvoice = seedInvoice(
                "inv_storage_bad", "ord_storage_bad", "infected.pdf", infected);
        putObject(infectedInvoice.objectKey(), infected);
        String badEventId = UUID.randomUUID().toString();
        sendEvent(envelope(badEventId, infectedInvoice, infected.length, "etag-bad"));
        PollTotals quarantined = pollUntil(result -> result.quarantined() > 0);
        assertEquals(1, quarantined.quarantined);
        assertEquals("QUARANTINED", jdbcTemplate.queryForObject(
                "SELECT status FROM invoices WHERE id = 'inv_storage_bad'", String.class));
        assertEquals("MALWARE_DETECTED", jdbcTemplate.queryForObject(
                "SELECT failure_reason FROM invoices WHERE id = 'inv_storage_bad'", String.class));
        String quarantinedKey = jdbcTemplate.queryForObject(
                "SELECT object_key FROM invoices WHERE id = 'inv_storage_bad'", String.class);
        assertTrue(quarantinedKey.startsWith("quarantine/uploads/inv_storage_bad/"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = 'inv_storage_bad' AND event_type = 'invoices.invoice.failed.v1'
                """, Integer.class));
        assertFalse(s3Client.listObjectsV2(builder -> builder.bucket(BUCKET).prefix(
                "uploads/inv_storage_bad/")).contents().iterator().hasNext());
        assertEquals("QUARANTINED", jdbcTemplate.queryForObject(
                "SELECT status FROM storage_events WHERE event_id = ?", String.class, badEventId));

        // Missing object retries; after maxAttempts it moves to DLQ and DEAD_LETTERED ledger.
        Invoice missingInvoice = seedInvoice("inv_storage_missing", "ord_storage_missing",
                "missing.pdf", validPdf);
        String missingEventId = UUID.randomUUID().toString();
        String missingEnvelope = envelope(missingEventId, missingInvoice, validPdf.length, "etag-missing");
        sendEvent(missingEnvelope);
        PollTotals retry = pollUntil(result -> result.deadLettered() > 0);
        assertEquals(1, retry.deadLettered);
        assertEquals("DEAD_LETTERED", jdbcTemplate.queryForObject(
                "SELECT status FROM storage_events WHERE event_id = ?", String.class, missingEventId));
        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT attempts FROM storage_events WHERE event_id = ?", Integer.class, missingEventId));
        ConsumerRecord<String, String> dlq = awaitDlqRecord(missingEnvelope);
        assertNotNull(dlq.headers().lastHeader("dlq-error"));
        String dlqError = new String(dlq.headers().lastHeader("dlq-error").value(), StandardCharsets.UTF_8);
        assertTrue(dlqError.contains("StorageEventRetryableException"), dlqError);

        // Malformed record goes directly to DLQ.
        sendEvent("{not-json");
        PollTotals poison = pollUntil(result -> result.deadLettered() > 0);
        assertEquals(1, poison.deadLettered);
        ConsumerRecord<String, String> poisonRecord = awaitDlqRecord("{not-json");
        assertTrue(new String(poisonRecord.headers().lastHeader("dlq-error").value(), StandardCharsets.UTF_8)
                .contains("IllegalArgumentException"));
    }

    private Invoice seedInvoice(
            String invoiceId, String orderId, String fileName, byte[] bytes) {
        Instant now = Instant.now();
        String objectKey = "uploads/" + invoiceId + "/" + fileName;
        Invoice invoice = new Invoice(
                invoiceId, orderId, "cust_storage", InvoiceStatus.UPLOAD_REQUESTED,
                "idem-" + invoiceId, "hash-" + invoiceId, "corr-" + invoiceId,
                fileName, "application/pdf", bytes.length, FileValidation.sha256Hex(bytes),
                objectKey, now.plus(Duration.ofMinutes(10)), null, null, null, now, now, 0);
        invoiceRepository.insert(invoice, eventFactory.uploadRequested(invoice));
        return invoice;
    }

    private void putObject(String objectKey, byte[] bytes) {
        s3Client.putObject(PutObjectRequest.builder()
                        .bucket(BUCKET).key(objectKey).contentType("application/pdf").build(),
                RequestBody.fromBytes(bytes));
    }

    private String envelope(String eventId, Invoice invoice, long sizeBytes, String etag) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("objectKey", invoice.objectKey());
        payload.put("bucket", BUCKET);
        payload.put("etag", etag);
        payload.put("sizeBytes", sizeBytes);
        payload.put("contentType", "application/pdf");
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId);
        envelope.put("eventType", "invoices.storage.object_uploaded.v1");
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", Instant.now().toString());
        envelope.put("producer", "invoice-storage");
        envelope.put("aggregateType", "Invoice");
        envelope.put("aggregateId", invoice.id());
        envelope.put("correlationId", invoice.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", "ecom.invoices.storage.v1-invoices.storage.object_uploaded.v1-value");
        envelope.put("payload", payload);
        return objectMapper.writeValueAsString(envelope);
    }

    private void sendEvent(String value) throws Exception {
        Properties config = new Properties();
        config.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.ACKS_CONFIG, "all");
        try (KafkaProducer<String, String> producer = new KafkaProducer<>(config)) {
            producer.send(new ProducerRecord<>("ecom.invoices.storage.v1", "inv", value))
                    .get(20, TimeUnit.SECONDS);
        }
    }

    private PollTotals pollUntil(Predicate condition) {
        int processed = 0;
        int quarantined = 0;
        int duplicates = 0;
        int deadLettered = 0;
        long deadline = System.nanoTime() + Duration.ofSeconds(45).toNanos();
        while (System.nanoTime() < deadline) {
            InvoiceStorageEventConsumer.PollResult result = consumer.pollOnce(Duration.ofMillis(500));
            processed += result.processed();
            quarantined += result.quarantined();
            duplicates += result.duplicates();
            deadLettered += result.deadLettered();
            PollTotals totals = new PollTotals(processed, quarantined, duplicates, deadLettered);
            if (condition.test(totals)) {
                return totals;
            }
        }
        throw new AssertionError("Timed out waiting for storage consumer condition");
    }

    @FunctionalInterface
    private interface Predicate {
        boolean test(PollTotals totals);
    }

    private record PollTotals(int processed, int quarantined, int duplicates, int deadLettered) {
    }

    private static ConsumerRecord<String, String> awaitDlqRecord(String expectedValue) {
        Properties config = new Properties();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ConsumerConfig.GROUP_ID_CONFIG, "invoice-storage-dlq-check-" + UUID.randomUUID());
        config.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest");
        config.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, "false");
        config.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        config.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        try (KafkaConsumer<String, String> dlqConsumer = new KafkaConsumer<>(config)) {
            dlqConsumer.subscribe(List.of("ecom.invoices.storage.dlq.v1"));
            long deadline = System.nanoTime() + Duration.ofSeconds(30).toNanos();
            while (System.nanoTime() < deadline) {
                ConsumerRecords<String, String> records = dlqConsumer.poll(Duration.ofMillis(500));
                for (ConsumerRecord<String, String> record : records) {
                    if (expectedValue.equals(record.value())) {
                        return record;
                    }
                }
            }
        }
        throw new AssertionError("Expected DLQ record not found");
    }
}
```

### File 34.18: `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle.lockfile`

Full application-repository-relative path: `services/invoice-service/gradle.lockfile`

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
io.netty:netty-buffer:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-base:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-compression:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-http2:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-http:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-marshalling:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-protobuf:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-common:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-handler:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-resolver:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-transport-classes-epoll:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-transport-native-unix-common:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-transport:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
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
org.apache.httpcomponents.client5:httpclient5:5.6.5=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.apache.httpcomponents.core5:httpcore5-h2:5.4.4=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.apache.httpcomponents.core5:httpcore5:5.4.4=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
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
org.reactivestreams:reactive-streams:1.0.4=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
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
software.amazon.awssdk:annotations:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:apache5-client:2.61.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
software.amazon.awssdk:arns:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:auth:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:aws-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:aws-query-protocol:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:aws-xml-protocol:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:bom:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:checksums-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:checksums:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:crt-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:endpoints-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:eventstream:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth-aws-eventstream:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth-aws:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-client-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:identity-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:json-utils:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:metrics-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:netty-nio-client:2.61.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
software.amazon.awssdk:profiles:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:protocol-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:regions:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:retries-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:retries:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:s3:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:sdk-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:third-party-jackson-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:utils-lite:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:utils:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-core:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-databind:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson:jackson-bom:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
empty=annotationProcessor,developmentOnly,testAndDevelopmentOnly,testAnnotationProcessor
```

---
## Production impact, choices, pros/cons and warnings

| Choice | Situation | Pros | Cons / production impact |
|---|---|---|---|
| Invoice calls order reference before new upload request | Invoice must reference real confirmed order owned by same customer | Prevents orphan/foreign/unconfirmed invoices; least-privilege service scope; service-to-service auth; idempotent replay skips call | Adds order-service latency/failure dependency; order-service down returns 409 ORDER_REFERENCE_INVALID (future 503/retry/circuit refinement); live cross-service E2E deferred to 38 |
| OAuth2 client-credentials token cache | Every invoice request needs service token | Avoids token call per request; short-lived token expiry margin; no secrets in code; env-ready | Secret rotation/Vault future slice 43; synchronized cache per instance; token error currently mapped to 409 |
| Require status CONFIRMED | Only confirmed orders should get invoices | Blocks pending/failed/cancelled orders; configurable required status | Proforma invoice flow would need config/ADR; default aligns checkout success |
| Owner field validation | Prevent customer A invoice for customer B order | Strong anti-IDOR/cross-tenant check using order customerRef | Admin/business creation for other customer needs explicit policy; current admin tests disable order-reference |
| Keyset cursor list | Large invoice history | Stable pagination under inserts; no OFFSET scan; parameterized SQL | Composite index `(owner_ref, created_at DESC, id DESC)` may be needed at scale; load test slice 55 tunes |
| Feature switch default true in yml | Isolated tests/local invoice without order-service | Tests deterministic; production default validation on | If env false in production validation bypassed silently; release gate must assert true and future startup guard/alarm needed |
| Unified 409 ORDER_REFERENCE_INVALID | Client sees validation failure uniformly | No leaking order ownership/existence details | Downstream outage indistinguishable from business conflict; future 503/retry/circuit breaker and metrics needed |

### Warnings — what NOT to implement wrongly

1. **Do not disable `ecommerce.invoices.order-reference.enabled` in production**; feature switch is only for isolated tests.
2. **Do not call order reference after inserting invoice**; rejected orders must create no invoice/outbox row; idempotent replay returns existing before call.
3. **Do not send customer user token to order internal endpoint**; use dedicated confidential service client with `orders.internal.reference`/audience `order-service`; never grant to browsers.
4. **Do not bypass owner check** when validate-owner=true; admin invoice creation needs explicit business policy/role and tests.
5. **Do not leak downstream error bodies/secrets in ProblemDetail or logs**; token/client secret must never be logged.
6. **Do not use OFFSET pagination or unsanitized dynamic filters**; parameterized keyset and enum validation only.
7. **Do not let `read.own` callers see other owners' invoices**; service forces ownerRef for own; tested.
8. **Do not claim live cross-service invoice→order validation is E2E-tested in this slice.** It is explicitly deferred to full E2E slice 38; order endpoint itself has real Keycloak service-client tests in reference 29.
9. **Do not store document bytes in DB;** list/query metadata only; object storage holds bytes.
10. **Do not silently change existing invoice statuses/UPLOAD_REQUESTED/PROCESSED/QUARANTINED semantics.**

## Validation commands and actual evidence

```bash
cd "$APP_ROOT"
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
cd services/invoice-service
./gradlew --no-daemon --console=plain --write-locks clean build
cd "$APP_ROOT"
./scripts/verify-contracts.sh
./scripts/build-all.sh
```

Actual results:
```text
./scripts/verify-contracts.sh  OK: 8 OpenAPI 3.1 contracts, 21 JSON schemas, 8 AsyncAPI channels/subjects validated
invoice-service ./gradlew --write-locks clean build   BUILD SUCCESSFUL
  InvoiceOutboxRelayIntegrationTests > relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() PASSED
  InvoiceServiceIntegrationTests > missingUploadValidationNotFoundAndHealthContractsWork() PASSED
  InvoiceServiceIntegrationTests > invalidMagicBytesAndChecksumMoveObjectToQuarantine() PASSED
  InvoiceServiceIntegrationTests > securityEnforcesJwtAudienceScopesAndInvoiceOwnership() PASSED
  InvoiceServiceIntegrationTests > listInvoicesSupportsOwnershipFiltersCursorAndValidation() PASSED
  InvoiceServiceIntegrationTests > uploadRequestCompleteDownloadLifecycleAndIdempotencyWork() PASSED
  InvoiceStorageEventIntegrationTests > storageEventsAuthoritativelyCompleteProcessQuarantineRetryDeadLetterAndDeduplicate() PASSED
  FileValidationTest > validatesMagicBytesAndSha256() PASSED
```
Root build/ECJ combined final validation after 34–36; ECJ invoice 0 warnings/0 errors; no suppressions.

New test with real PostgreSQL 18.7 + MinIO + Keycloak proves:
- A creates 2 upload requests, B creates 1; A filtered own order returns own invoice; A filtered B order returns empty; A limit=1 cursor next page returns second own invoice without B; auditor read.all sees B; invalid limit/status/from>to return 400.

### Honest validation history/limitations

- Checkstyle caught unused `OrderReferenceRejectedException` import in InvoiceService; removed and rebuilt.
- `OrderReferenceClient` is implemented/wired with feature flag, but this slice did not run a live invoice-service→order-service process-to-process test; deferred explicitly to E2E slice 38. No fake/mock claim made.
- No files removed, no cloud resources/credentials, no new dependency.
