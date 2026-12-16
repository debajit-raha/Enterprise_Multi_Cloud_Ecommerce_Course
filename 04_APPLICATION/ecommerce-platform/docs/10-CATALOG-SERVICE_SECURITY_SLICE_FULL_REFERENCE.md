# 10 — catalog-service — Security Slice (OAuth2 Resource Server, JWT Audience, Scopes and RFC 9457 Security Errors) Full Reference

> **Reference order:** 10 of creation log (follow-up reference 02; first-slice references are 01–08)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/10-CATALOG-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Service:** `catalog-service`
> **Slice:** FOLLOW-UP UPDATE slice — OAuth2 resource-server security, JWT issuer/audience validation, `catalog.read`/`catalog.write` scopes, deny-by-default and RFC 9457 401/403 responses
> **Document status:** REFERENCE CREATED — validated in temporary copy
> **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build` passed; bootstrap + product API + security tests all passed)
> **Predecessor references:** `09-CATALOG-SERVICE_PRODUCT_API_FULL_REFERENCE.md` (latest applied catalog product API/DynamoDB/outbox slice)
> **Successor in follow-up queue:** `11-ORDER-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
> **Purpose of this document:** provide the complete self-contained implementation and validation reference for the `catalog-service` security slice. It secures the product API introduced by reference `09` with Spring Security OAuth2 resource-server JWT validation against a real local Keycloak 26.8.2 container, enforces `catalog.read` / `catalog.write` scopes, denies all other routes, and returns RFC 9457 Problem Details for 401/403 with correlation IDs. This is a new numbered reference; references `01` and `09` remain immutable.
> **File status marking used by this reference:** Existing catalog-service/shared files changed by this slice are `UPDATED`; new files are `NEW`; unchanged wrapper files are `COPIED`/`REFERENCE CHECK`; lockfiles are `GENERATED`. All unchanged bootstrap/product files remain governed by references `01` and `09`.
> **Immutability rule:** Once applied and validated in the actual repository, create a new numbered `.md` for any later slice (for example `11-ORDER-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`); never overwrite this document or edit applied files for an unrelated feature slice.
> **Production deployment gate:** no deployment is allowed unless all applicable feature gates pass — unit/integration/contract/smoke/edge-case/chaos/black-box/complete HTTP flow tests with real local dependencies — and a deployment report is generated showing PASS for every required check. A failed or skipped gate must produce a FAILED deployment report and block deployment. No production cloud claim is made from local DynamoDB Local/Keycloak results; real AWS DynamoDB and production identity-provider federation require an approved cloud lab with account/region/budget.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 10)

**Analogy in plain words:** At the club door, the bouncer checks three things: is the wristband real (signature/issuer), is it issued for this club (audience), and does it have the right color for the room (scope). Missing/bad wristband = 401; real wristband without right color = 403.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Wristband authenticity | **OAuth2 resource server validates JWT signature/issuer via Keycloak JWKS** | Only tokens from trusted realm accepted. | Forged/wrong-realm tokens accepted. |
| Club name on wristband | **audience validator (catalog-service)** | Token must be intended for this service. | Token for another service replayed here. |
| Room color permissions | **catalog.read vs catalog.write scopes** | Read/write separate; deny-by-default. | Any user can mutate products. |
| Polite denial slip | **RFC 9457 401/403 Problem Details with correlation ID** | Clear error shape without leaking tokens. | Confusing/leaky error pages. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply updated libs/build/yml/README, SecurityConfig and auth error handlers/tests. | Wires JWT validation and scope-based authorization. | Build passes. |
| 2 | Run catalog tests with real Keycloak pinned digest + DynamoDB Local. | Proves invalid/missing/wrong-audience 401, missing-scope 403, health public. | All catalog tests incl. security PASSED. |
| 3 | Start Keycloak/DynamoDB Local and run authenticated HTTP smoke. | Shows real token flow via password grant/synthetic user. | No token 401; valid token succeeds; scopes enforced. |
| 4 | Check protected routes reject unknown paths and never return stack traces. | Prevents public endpoints/leaks. | Only health/info public; errors are Problem Details. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd services/catalog-service && ./gradlew --no-daemon --console=plain --write-locks clean build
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
    S1["1. Request reaches resource server with/without bearer token"]:::step
    S2["2. JWT signature + issuer + audience validated"]:::security
    S3["3. Scope matcher allows catalog.read/write only"]:::security
    S4["4. 401 unauthenticated vs 403 forbidden Problem Details"]:::warn
    S5["5. Integration tests with real Keycloak prove deny cases"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Why this is a follow-up slice on an applied service

`catalog-service` product API/DynamoDB/outbox was applied and validated from reference `09`. Per the
immutability rule, reference `09` and its files are not overwritten; this new numbered reference
documents the complete security update slice and exactly which files are `UPDATED`/`NEW`.

## Important implementation notes (validated)

1. **Real local identity provider, not a mock:** integration tests run the pinned official Keycloak
   image `quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406`
   in `start-dev` mode and configure realm `catalog-proof`, client `catalog-service` (with audience
   mapper and optional scopes `catalog.read` / `catalog.write`), client `other-client` (no audience
   mapper for wrong-audience test), and synthetic users via the Keycloak Admin REST API. Tokens are
   obtained through the real OIDC password grant endpoint. Tests exercise real signature, issuer,
   audience, scope and error handling.
2. **Loopback binding is required for HTTP Keycloak 26 dev mode:** Keycloak treats non-loopback
   requests as requiring HTTPS. The test container binds container port `8080` to `127.0.0.1` via
   `withCreateContainerCmdModifier` + `PortBinding(Ports.Binding.bindIp("127.0.0.1"), ...)`. The
   returned container is assigned in the static initializer to avoid ignoring an AutoCloseable
   result (ECJ `-warn:+resource,+unused` reports 0 warnings). Wait strategy uses the real Keycloak
   startup log line `Listening on: http://0.0.0.0:8080` with a 120s timeout.
3. **Issuer normalization:** `SecurityConfig.jwtDecoder` strips a trailing slash from the configured
   issuer, uses `JwtValidators.createDefaultWithIssuer(normalizedIssuer)` (timestamp + issuer) and a
   custom audience validator requiring configured `audience` (`catalog-service`) in `aud`. JWKS is
   loaded from `<issuer>/protocol/openid-connect/certs`.
4. **Scope mapping:** Spring Security maps JWT `scope`/`scp` claims to authorities prefixed
   `SCOPE_`; rules require `SCOPE_catalog.read` for `GET /v1/products` and `/v1/products/**` and
   `SCOPE_catalog.write` for `POST`, `PUT`, `PATCH`, `DELETE` on products. Public:
   `/health/live`, `/health/ready`, `/actuator/info`. `anyRequest().denyAll()`.
5. **Problem Details security responses:** `RestAuthenticationEntryPoint` emits
   `401 UNAUTHENTICATED`; `RestAccessDeniedHandler` emits `403 FORBIDDEN`; both use
   `application/problem+json`, include request instance and `correlationId` from
   `CorrelationIdFilter.currentCorrelationId()`. Both wrap `response.getOutputStream()` in
   try-with-resources so ECJ resource analysis is clean without suppressions.
6. **Stateless:** CSRF disabled only for this stateless bearer-token API, sessions
   `STATELESS`; no cookies/login form; no default HTTP Basic.
7. **Existing product behavior preserved:** all existing 09 tests now send admin bearer tokens and
   still pass; 3 bootstrap tests continue to pass unchanged (public health/info). New security test
   validates no token -> 401, malformed token -> 401, wrong audience -> 401, reader GET -> 200,
   reader POST -> 403, writer GET -> 403, writer POST -> 201, public health without token -> 200.
8. **No suppressions/workarounds:** no `@SuppressWarnings("resource")`; ECJ
   `-warn:+resource,+unused` reports 0 warnings on catalog-service main + test sources.
9. **Local dependencies are real:** DynamoDB Local official AWS emulator and Keycloak official
   OIDC provider; neither is a mock. Real AWS DynamoDB and production IdP integration remain
   deferred to approved cloud/security lab slices.

## Scope of this security slice

Implemented:

- OAuth2 resource server with JWT verification (JWKS), issuer and audience validation.
- Scope-based authorization: `catalog.read` for product reads, `catalog.write` for product writes.
- Public health/readiness/actuator info unchanged; deny-by-default for every other route.
- RFC 9457 `401 UNAUTHENTICATED` and `403 FORBIDDEN` with correlation ID.
- Real Keycloak Testcontainers setup and integration test covering unauthenticated, invalid token,
  wrong audience, read-only principal, write-only principal, full-scope admin and public health.
- README security/local Keycloak manual smoke instructions.

Deliberately deferred to later bounded slices (do not claim these exist yet):

- Per-user ownership rules beyond API scopes (catalog is scope-based admin/customer read).
- Production identity-provider federation (AWS Cognito/Entra/Keycloak production realm), client
  credentials rotation, mTLS/service mesh, rate limiting/WAF.
- Applying equivalent security slices to order/inventory/payment/invoice/audit/notification/analytics
  services (`11`–`17`).
- DynamoDB Streams/outbox Kafka relay/schema registry, Terraform/Keycloak/IAM IaC, real AWS cloud
  verification, full OpenAPI contract tests, chaos/black-box deployment suite and deployment
  report generation (local pre-deployment validation only here).

## Absolute base path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All files below are under `$APP_ROOT`. Every heading gives workspace-root-relative and
application-repository-relative paths.

## File tree for this update slice (status-marked)

Status legend: `NEW` created by this slice; `UPDATED` existing applied file changed by this slice;
`COPIED` unchanged copied wrapper; `GENERATED` Gradle lockfile; `REFERENCE CHECK` unchanged.

```text
04_APPLICATION/ecommerce-platform/
├── gradle/
│   └── libs.versions.toml                         # UPDATED: + spring-security-oauth2-resource-server
└── services/
    └── catalog-service/
        ├── build.gradle                           # UPDATED: + OAuth2 resource server starter
        ├── README.md                              # UPDATED: security + local Keycloak instructions
        ├── src/main/resources/
        │   └── application.yml                    # UPDATED: ecommerce.security issuer-uri/audience
        ├── src/main/java/com/example/ecommerce/catalog/
        │   ├── config/
        │   │   └── SecurityConfig.java            # NEW
        │   └── web/
        │       ├── RestAuthenticationEntryPoint.java  # NEW
        │       └── RestAccessDeniedHandler.java       # NEW
        ├── src/test/java/com/example/ecommerce/catalog/
        │   └── ProductServiceIntegrationTests.java    # UPDATED: Keycloak + security tests + auth headers
        ├── gradlew / gradlew.bat / gradle-wrapper.jar # COPIED unchanged
        ├── gradle/wrapper/gradle-wrapper.properties   # REFERENCE CHECK unchanged
        ├── gradle.lockfile                            # GENERATED by --write-locks
        └── settings-gradle.lockfile                   # GENERATED by --write-locks
```

Unchanged files from references `01` and `09` (not modified by this slice): all other product
API/DynamoDB/outbox/config/domain/repository/service/api Java files, `CatalogServiceApplication.java`,
`PlatformHealthController.java`, `CatalogServiceApplicationTests.java`, `application-local.yml`,
`settings.gradle`, `Dockerfile`, wrapper files.

---

# 1. File status and purpose table (complete mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | UPDATED | Shared version catalog: adds `spring-security-oauth2-resource-server` alias mapped to `org.springframework.boot:spring-boot-starter-security-oauth2-resource-server`; retains all previously verified versions and `aws-sdk-dynamodb`. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle` | UPDATED | Adds `implementation libs.spring.security.oauth2.resource.server` so catalog-service becomes an OAuth2 resource server. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.security.issuer-uri` (`OAUTH_ISSUER_URI`, default local Keycloak realm URL) and `ecommerce.security.audience` (`OAUTH_AUDIENCE`, default `catalog-service`). |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/SecurityConfig.java` | NEW | Stateless Spring Security filter chain: public health/info, `catalog.read` GET, `catalog.write` mutating product endpoints, deny-all fallback, JWT decoder with issuer + audience validation, RFC 9457 entry point/access-denied handlers. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/RestAuthenticationEntryPoint.java` | NEW | Returns `401 UNAUTHENTICATED` Problem Details with correlation ID for missing/invalid/expired/wrong-audience JWT; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/RestAccessDeniedHandler.java` | NEW | Returns `403 FORBIDDEN` Problem Details with correlation ID when authenticated principal lacks required scope; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java` | UPDATED | Adds real Keycloak 26.8.2 Testcontainer (loopback-bound port via static block field reassignment for hostname discovery), realm/client/scopes/users via Admin REST API, token acquisition, bearer headers on existing product tests, and security test for 401/403/audience/scope/public health. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/README.md` | UPDATED | Documents security rules, issuer/audience env vars, local Keycloak run/token instructions, authenticated smoke commands and updated deferred items. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradlew` | COPIED | Gradle wrapper Unix script unchanged from references 01/09. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradlew.bat` | COPIED | Gradle wrapper Windows script unchanged. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar unchanged binary. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle/wrapper/gradle-wrapper.properties` | REFERENCE CHECK | Gradle 9.9.4 wrapper pin unchanged. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle.lockfile` | GENERATED | Updated dependency lock file produced by `--write-locks` after adding Spring Security OAuth2 resource server. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/settings-gradle.lockfile` | GENERATED | Settings/buildscript lock file produced by `--write-locks` (verified unchanged state). |

---

# 2. Updated shared version catalog, build and runtime files

## File: `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full path from application repository root:
`gradle/libs.versions.toml`

```toml
[versions]
java = "21"
springBoot = "4.2.0"
checkstyle = "14.5.0"
jacoco = "0.8.16"
postgresql = "42.7.15"
flyway = "13.14.0"
testcontainers = "2.0.5"
awsSdk = "2.61.0"

[libraries]
spring-boot-dependencies = { module = "org.springframework.boot:spring-boot-dependencies", version.ref = "springBoot" }
spring-boot-starter-webmvc = { module = "org.springframework.boot:spring-boot-starter-webmvc" }
spring-boot-starter-actuator = { module = "org.springframework.boot:spring-boot-starter-actuator" }
spring-security-oauth2-resource-server = { module = "org.springframework.boot:spring-boot-starter-security-oauth2-resource-server" }
spring-boot-starter-test = { module = "org.springframework.boot:spring-boot-starter-test" }
spring-boot-starter-validation = { module = "org.springframework.boot:spring-boot-starter-validation" }
spring-boot-starter-jdbc = { module = "org.springframework.boot:spring-boot-starter-jdbc" }
spring-boot-starter-flyway = { module = "org.springframework.boot:spring-boot-starter-flyway" }
postgresql-jdbc = { module = "org.postgresql:postgresql", version.ref = "postgresql" }
flyway-core = { module = "org.flywaydb:flyway-core", version.ref = "flyway" }
flyway-database-postgresql = { module = "org.flywaydb:flyway-database-postgresql", version.ref = "flyway" }
testcontainers-bom = { module = "org.testcontainers:testcontainers-bom", version.ref = "testcontainers" }
testcontainers-core = { module = "org.testcontainers:testcontainers" }
testcontainers-postgresql = { module = "org.testcontainers:testcontainers-postgresql" }
aws-sdk-bom = { module = "software.amazon.awssdk:bom", version.ref = "awsSdk" }
aws-sdk-s3 = { module = "software.amazon.awssdk:s3" }
aws-sdk-dynamodb = { module = "software.amazon.awssdk:dynamodb" }

[plugins]
springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle`

Full path from application repository root:
`services/catalog-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Catalogue bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.security.oauth2.resource.server
    implementation platform(libs.aws.sdk.bom)
    implementation libs.aws.sdk.dynamodb

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.core
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml`

Full path from application repository root:
`services/catalog-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: catalog-service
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
    name: catalog-service
    description: Catalogue bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/catalog-proof}
    audience: ${OAUTH_AUDIENCE:catalog-service}
  catalog:
    endpoint: ${CATALOG_DYNAMODB_ENDPOINT:http://127.0.0.1:18000}
    region: ${CATALOG_DYNAMODB_REGION:us-east-1}
    access-key: ${CATALOG_DYNAMODB_ACCESS_KEY:local}
    secret-key: ${CATALOG_DYNAMODB_SECRET_KEY:local}
    table-name: ${CATALOG_TABLE_NAME:ecom-catalog-local}
    auto-create-table: ${CATALOG_AUTO_CREATE_TABLE:false}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/README.md`

Full path from application repository root:
`services/catalog-service/README.md`

```markdown
# catalog-service — Catalogue bounded context

Catalogue service on DynamoDB single-table access patterns with product API, transactional
outbox rows in the same table and OAuth2 resource-server security validated against Keycloak.

## API

- `GET /v1/products?category=&status=ACTIVE&limit=20&cursor=` — GSI1 query (status partition,
  category prefix), cursor pagination
- `GET /v1/products/{productId}`
- `GET /v1/products/by-sku/{sku}`
- `POST /v1/products` — `Idempotency-Key` required; atomic conditional write of product item, SKU
  uniqueness item, idempotency item and `catalog.product.created.v1` outbox item
- `PUT /v1/products/{productId}` — full replacement with version check; supports SKU change with
  atomic old-SKU deletion/new-SKU conditional put; writes `catalog.product.updated.v1`
- `PATCH /v1/products/{productId}` — partial update with version check; writes
  `catalog.product.updated.v1`
- `DELETE /v1/products/{productId}` — soft archive with `If-Match: <version>` and optional
  `reason`; idempotent if already archived; writes `catalog.product.archived.v1`

Single-table layout (`ecom-catalog-<env>`):
- `PK=PRODUCT#<id>, SK=METADATA` product item with `GSI1PK=STATUS#<status>`,
  `GSI1SK=CATEGORY#<category>#<createdAt>#<productId>`
- `PK=SKU#<sku>, SK=UNIQUENESS` conditional SKU uniqueness item
- `PK=IDEMPOTENCY#<key>, SK=REQUEST` request hash + product ID
- `PK=OUTBOX#<eventId>, SK=EVENT` transactional outbox item (Kafka relay is a later slice)

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `GET /v1/products` and `GET /v1/products/**` require `SCOPE_catalog.read`.
- `POST/PUT/PATCH/DELETE` on `/v1/products/**` require `SCOPE_catalog.write`.
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/catalog-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `catalog-service`). Tokens must contain
  the configured issuer (normalised without a trailing slash) and audience.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope
  returns `403 FORBIDDEN`; both include the request correlation ID.

## Local DynamoDB Local (official AWS emulator)

```bash
docker run --rm -d --name ecom-catalog-dynamodb \
  -p 127.0.0.1:18000:8000 \
  amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86 \
  -jar DynamoDBLocal.jar -inMemory -sharedDb
```

Run with local auto-create enabled (production uses IaC table definition; default auto-create is
false):

```bash
cd services/catalog-service
CATALOG_DYNAMODB_ENDPOINT=http://127.0.0.1:18000 \
CATALOG_AUTO_CREATE_TABLE=true \
CATALOG_TABLE_NAME=ecom-catalog-local \
./gradlew --no-daemon bootRun
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode (pin the tested digest) with loopback HTTP:

```bash
docker run --rm -d --name ecom-catalog-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `catalog-proof`, public client `catalog-service` (audience
mapper `catalog-service`, optional scopes `catalog.read` and `catalog.write`) and users
`admin-user`/`reader-user`/`writer-user` through the Keycloak Admin REST API. For manual smoke,
configure the same realm/client/scopes/users and request a token from
`http://127.0.0.1:18080/realms/catalog-proof/protocol/openid-connect/token`.

Run service against Keycloak and DynamoDB Local:

```bash
cd services/catalog-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/catalog-proof \
OAUTH_AUDIENCE=catalog-service \
CATALOG_DYNAMODB_ENDPOINT=http://127.0.0.1:18000 \
CATALOG_AUTO_CREATE_TABLE=true \
CATALOG_TABLE_NAME=ecom-catalog-local \
./gradlew --no-daemon bootRun
```

Smoke create with a bearer token carrying `catalog.read catalog.write`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-product-001' \
  -H 'X-Correlation-Id: local-catalog-1' \
  -d '{"sku":"SKU-001","title":"Demo Product","priceAmountMinor":1299,"currency":"USD","category":"books"}'

curl -i http://localhost:8080/v1/products?limit=5
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

Out of scope for this slice: DynamoDB Streams/outbox Kafka relay, Terraform table/GSI and
Keycloak/IAM IaC, real AWS DynamoDB cloud verification (requires approved account/region/budget),
production identity-provider federation, fine-grained ownership rules beyond API scopes,
observability stack integration and cloud deployment. DynamoDB Local is the official local
emulator and Keycloak is a real local OIDC provider; both are real local dependencies, not mocks.
Cloud behavior remains unverified until the approved AWS lab runs.
```

---

# 3. New security Java files

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/SecurityConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/SecurityConfig.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/config/SecurityConfig.java`

```java
package com.example.ecommerce.catalog.config;

import com.example.ecommerce.catalog.web.RestAccessDeniedHandler;
import com.example.ecommerce.catalog.web.RestAuthenticationEntryPoint;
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
                        .requestMatchers(HttpMethod.GET, "/v1/products", "/v1/products/**")
                        .hasAuthority("SCOPE_catalog.read")
                        .requestMatchers(HttpMethod.POST, "/v1/products")
                        .hasAuthority("SCOPE_catalog.write")
                        .requestMatchers(HttpMethod.PUT, "/v1/products/**")
                        .hasAuthority("SCOPE_catalog.write")
                        .requestMatchers(HttpMethod.PATCH, "/v1/products/**")
                        .hasAuthority("SCOPE_catalog.write")
                        .requestMatchers(HttpMethod.DELETE, "/v1/products/**")
                        .hasAuthority("SCOPE_catalog.write")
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

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/RestAuthenticationEntryPoint.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/RestAuthenticationEntryPoint.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/RestAuthenticationEntryPoint.java`

```java
package com.example.ecommerce.catalog.web;

import jakarta.servlet.ServletOutputStream;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ProblemDetail;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;

@Component
public class RestAuthenticationEntryPoint implements AuthenticationEntryPoint {
    private final ObjectMapper objectMapper;

    public RestAuthenticationEntryPoint(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    public void commence(
            HttpServletRequest request,
            HttpServletResponse response,
            AuthenticationException authException) throws IOException {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(
                HttpStatus.UNAUTHORIZED, "Authentication is required to access this resource");
        problem.setTitle("Unauthorized");
        problem.setInstance(URI.create(request.getRequestURI()));
        problem.setProperty("code", "UNAUTHENTICATED");
        problem.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());
        response.setStatus(HttpStatus.UNAUTHORIZED.value());
        response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE);
        try (ServletOutputStream outputStream = response.getOutputStream()) {
            objectMapper.writeValue(outputStream, problem);
        }
    }
}
```

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/RestAccessDeniedHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/RestAccessDeniedHandler.java`

Full path from application repository root:
`services/catalog-service/src/main/java/com/example/ecommerce/catalog/web/RestAccessDeniedHandler.java`

```java
package com.example.ecommerce.catalog.web;

import jakarta.servlet.ServletOutputStream;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ProblemDetail;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.web.access.AccessDeniedHandler;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;

@Component
public class RestAccessDeniedHandler implements AccessDeniedHandler {
    private final ObjectMapper objectMapper;

    public RestAccessDeniedHandler(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    public void handle(
            HttpServletRequest request,
            HttpServletResponse response,
            AccessDeniedException accessDeniedException) throws IOException {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(
                HttpStatus.FORBIDDEN, "The authenticated principal lacks the required scope");
        problem.setTitle("Forbidden");
        problem.setInstance(URI.create(request.getRequestURI()));
        problem.setProperty("code", "FORBIDDEN");
        problem.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());
        response.setStatus(HttpStatus.FORBIDDEN.value());
        response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE);
        try (ServletOutputStream outputStream = response.getOutputStream()) {
            objectMapper.writeValue(outputStream, problem);
        }
    }
}
```

---

# 4. Updated integration test (complete file)

## File: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

Full path from application repository root:
`services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

```java
package com.example.ecommerce.catalog;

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
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.ScanRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanResponse;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.URLEncoder;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class ProductServiceIntegrationTests {
    private static final String DYNAMODB_IMAGE =
            "amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86";
    private static final String TABLE_NAME = "ecom-catalog-test";
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "catalog-proof";
    private static final String AUDIENCE = "catalog-service";
    private static final String ADMIN_USER = "admin-user";
    private static final String ADMIN_PASSWORD = "admin-pass";
    private static final String READER_USER = "reader-user";
    private static final String READER_PASSWORD = "reader-pass";
    private static final String WRITER_USER = "writer-user";
    private static final String WRITER_PASSWORD = "writer-pass";

    private static final class DynamoDbLocalContainer extends GenericContainer<DynamoDbLocalContainer> {
        DynamoDbLocalContainer() {
            super(DockerImageName.parse(DYNAMODB_IMAGE));
            addExposedPort(8000);
            setCommand("-jar", "DynamoDBLocal.jar", "-inMemory", "-sharedDb");
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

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

    static final DynamoDbLocalContainer DYNAMODB = new DynamoDbLocalContainer();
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
        DYNAMODB.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "catalog.read");
        createClientScope(adminAccessToken, "catalog.write");
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("catalog.read", "catalog.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_USER, ADMIN_PASSWORD);
        createUser(adminAccessToken, READER_USER, READER_PASSWORD);
        createUser(adminAccessToken, WRITER_USER, WRITER_PASSWORD);
        adminToken = passwordToken(AUDIENCE, ADMIN_USER, ADMIN_PASSWORD,
                "openid catalog.read catalog.write");
        readerToken = passwordToken(AUDIENCE, READER_USER, READER_PASSWORD, "openid catalog.read");
        writerToken = passwordToken(AUDIENCE, WRITER_USER, WRITER_PASSWORD, "openid catalog.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_USER, ADMIN_PASSWORD, "openid");
    }

    @DynamicPropertySource
    static void dynamoProperties(DynamicPropertyRegistry registry) {
        registry.add("ecommerce.catalog.endpoint",
                () -> "http://127.0.0.1:" + DYNAMODB.getMappedPort(8000));
        registry.add("ecommerce.catalog.region", () -> "us-east-1");
        registry.add("ecommerce.catalog.access-key", () -> "local");
        registry.add("ecommerce.catalog.secret-key", () -> "local");
        registry.add("ecommerce.catalog.table-name", () -> TABLE_NAME);
        registry.add("ecommerce.catalog.auto-create-table", () -> "true");
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        DYNAMODB.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private DynamoDbClient dynamoDbClient;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void createProductIsIdempotentEnforcesSkuUniquenessAndWritesOutbox() throws Exception {
        String body = productBody("SKU-CREATE-1", "Test Product One", 1299, "USD", "books");
        HttpResponse<String> created = post("/v1/products", "create-idem-1", "corr-create-1", body);
        assertEquals(201, created.statusCode(), created.body());
        String productId = JsonPath.read(created.body(), "$.productId");
        assertTrue(productId.startsWith("prd_"));
        assertEquals("SKU-CREATE-1", JsonPath.read(created.body(), "$.sku"));
        assertEquals("ACTIVE", JsonPath.read(created.body(), "$.status"));
        assertEquals(0L, ((Number) JsonPath.read(created.body(), "$.version")).longValue());
        assertEquals("corr-create-1", created.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> fetched = get("/v1/products/" + productId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("Test Product One", JsonPath.read(fetched.body(), "$.title"));
        HttpResponse<String> bySku = get("/v1/products/by-sku/SKU-CREATE-1");
        assertEquals(200, bySku.statusCode(), bySku.body());
        assertEquals(productId, JsonPath.read(bySku.body(), "$.productId"));

        HttpResponse<String> replay = post("/v1/products", "create-idem-1", "corr-create-2", body);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(productId, JsonPath.read(replay.body(), "$.productId"));
        assertEquals(1, countProductItems("SKU#SKU-CREATE-1"));

        HttpResponse<String> idemConflict = post("/v1/products", "create-idem-1", "corr-create-3",
                productBody("SKU-CREATE-1", "Different Title", 1299, "USD", "books"));
        assertEquals(409, idemConflict.statusCode(), idemConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(idemConflict.body(), "$.code"));

        HttpResponse<String> duplicateSku = post("/v1/products", "create-idem-2", "corr-create-4",
                productBody("SKU-CREATE-1", "Another Product", 500, "USD", "books"));
        assertEquals(409, duplicateSku.statusCode(), duplicateSku.body());
        assertEquals("SKU_ALREADY_EXISTS", JsonPath.read(duplicateSku.body(), "$.code"));

        List<Map<String, AttributeValue>> outbox = outboxItems(productId);
        assertEquals(1, outbox.size());
        assertEquals("catalog.product.created.v1", outbox.get(0).get("EVENT_TYPE").s());
        assertTrue(outbox.get(0).get("PAYLOAD").s().contains(productId));
        assertTrue(outbox.get(0).get("PAYLOAD").s().contains("SKU-CREATE-1"));
    }

    @Test
    void updatePatchVersionConflictsAndArchiveFlowWork() throws Exception {
        HttpResponse<String> created = post("/v1/products", "update-idem-1", "corr-update-1",
                productBody("SKU-UPD-1", "Initial Product", 1000, "USD", "books"));
        assertEquals(201, created.statusCode(), created.body());
        String productId = JsonPath.read(created.body(), "$.productId");

        HttpResponse<String> put = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-1", "Updated Product", 1500, "USD", "books", "ACTIVE", 0));
        assertEquals(200, put.statusCode(), put.body());
        assertEquals("Updated Product", JsonPath.read(put.body(), "$.title"));
        assertEquals(1L, ((Number) JsonPath.read(put.body(), "$.version")).longValue());

        HttpResponse<String> stalePut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-1", "Stale Update", 1600, "USD", "books", "ACTIVE", 0));
        assertEquals(409, stalePut.statusCode(), stalePut.body());
        assertEquals("PRODUCT_VERSION_CONFLICT", JsonPath.read(stalePut.body(), "$.code"));

        HttpResponse<String> patch = patch("/v1/products/" + productId, """
                {"title":"Patched Product","category":"electronics","version":1}
                """);
        assertEquals(200, patch.statusCode(), patch.body());
        assertEquals("Patched Product", JsonPath.read(patch.body(), "$.title"));
        assertEquals("electronics", JsonPath.read(patch.body(), "$.category"));
        assertEquals(2L, ((Number) JsonPath.read(patch.body(), "$.version")).longValue());

        HttpResponse<String> stalePatch = patch("/v1/products/" + productId, """
                {"title":"Stale Patch","version":1}
                """);
        assertEquals(409, stalePatch.statusCode(), stalePatch.body());
        assertEquals("PRODUCT_VERSION_CONFLICT", JsonPath.read(stalePatch.body(), "$.code"));

        HttpResponse<String> other = post("/v1/products", "update-idem-2", "corr-update-2",
                productBody("SKU-UPD-EXISTING", "Existing SKU", 700, "USD", "toys"));
        assertEquals(201, other.statusCode(), other.body());
        HttpResponse<String> skuConflictPut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-EXISTING", "Patched Product", 1500, "USD", "electronics", "ACTIVE", 2));
        assertEquals(409, skuConflictPut.statusCode(), skuConflictPut.body());
        assertEquals("SKU_ALREADY_EXISTS", JsonPath.read(skuConflictPut.body(), "$.code"));

        HttpResponse<String> skuChangePut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-NEW", "Patched Product", 1500, "USD", "electronics", "ACTIVE", 2));
        assertEquals(200, skuChangePut.statusCode(), skuChangePut.body());
        assertEquals("SKU-UPD-NEW", JsonPath.read(skuChangePut.body(), "$.sku"));
        assertEquals(404, get("/v1/products/by-sku/SKU-UPD-1").statusCode());
        assertEquals(200, get("/v1/products/by-sku/SKU-UPD-NEW").statusCode());

        HttpResponse<String> archive = delete("/v1/products/" + productId + "?reason=OBSOLETE", "3");
        assertEquals(200, archive.statusCode(), archive.body());
        assertEquals("ARCHIVED", JsonPath.read(archive.body(), "$.status"));
        assertEquals(4L, ((Number) JsonPath.read(archive.body(), "$.version")).longValue());

        HttpResponse<String> archiveReplay = delete("/v1/products/" + productId + "?reason=OBSOLETE", "3");
        assertEquals(200, archiveReplay.statusCode(), archiveReplay.body());
        assertEquals("ARCHIVED", JsonPath.read(archiveReplay.body(), "$.status"));

        List<String> eventTypes = outboxItems(productId).stream()
                .map(item -> item.get("EVENT_TYPE").s())
                .toList();
        assertEquals(1, eventTypes.stream().filter("catalog.product.created.v1"::equals).count());
        assertEquals(3, eventTypes.stream().filter("catalog.product.updated.v1"::equals).count());
        assertEquals(1, eventTypes.stream().filter("catalog.product.archived.v1"::equals).count());
    }

    @Test
    void listFilteringCursorPaginationValidationAndHealthContractsWork() throws Exception {
        for (int i = 1; i <= 3; i++) {
            HttpResponse<String> created = post("/v1/products", "list-idem-" + i, "corr-list-" + i,
                    productBody("SKU-LIST-" + i, "List Product " + i, 100L * i, "USD", "garden"));
            assertEquals(201, created.statusCode(), created.body());
        }
        HttpResponse<String> firstPage = get("/v1/products?status=ACTIVE&category=garden&limit=2");
        assertEquals(200, firstPage.statusCode(), firstPage.body());
        assertEquals(2, ((List<?>) JsonPath.read(firstPage.body(), "$.products")).size());
        String cursor = JsonPath.read(firstPage.body(), "$.nextCursor");
        assertNotNull(cursor);
        HttpResponse<String> secondPage = get(
                "/v1/products?status=ACTIVE&category=garden&limit=2&cursor=" + cursor);
        assertEquals(200, secondPage.statusCode(), secondPage.body());
        assertEquals(1, ((List<?>) JsonPath.read(secondPage.body(), "$.products")).size());
        assertNull(JsonPath.read(secondPage.body(), "$.nextCursor"));

        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?status=UNKNOWN").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?limit=0").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?cursor=bm90LWEtY3Vyc29y").body(), "$.code"));
        assertEquals(404, get("/v1/products/prd_missing").statusCode());
        assertEquals(404, get("/v1/products/by-sku/NO-SUCH-SKU").statusCode());
        assertEquals(400, post("/v1/products", "bad-validation", "corr-validation",
                "{\"sku\":\"\",\"title\":\"\",\"priceAmountMinor\":-1,\"currency\":\"usd\",\"category\":\"\"}")
                .statusCode());
        assertEquals(400, postNoHeader("/v1/products", """
                {"sku":"SKU-NO-HEADER","title":"No Header","priceAmountMinor":1,"currency":"USD","category":"books"}
                """).statusCode());
        HttpResponse<String> archiveNoHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/products/prd_missing"))
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .DELETE()
                .build());
        assertEquals(400, archiveNoHeader.statusCode(), archiveNoHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(archiveNoHeader.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("catalog-service"));
    }

    @Test
    void concurrentCreatesWithSameSkuProduceExactlyOneSuccess() throws Exception {
        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        try (ExecutorService executor = Executors.newFixedThreadPool(2)) {
            List<Future<Integer>> futures = new ArrayList<>();
            for (int i = 0; i < 2; i++) {
                int index = i;
                futures.add(executor.submit(() -> {
                    ready.countDown();
                    start.await();
                    return post("/v1/products", "concurrent-idem-" + index, "corr-concurrent-" + index,
                            productBody("SKU-CONCURRENT-1", "Concurrent Product " + index, 250, "USD", "toys"))
                            .statusCode();
                }));
            }
            ready.await();
            start.countDown();
            int created = 0;
            int conflicts = 0;
            for (Future<Integer> future : futures) {
                int status = future.get();
                if (status == 201) {
                    created++;
                } else if (status == 409) {
                    conflicts++;
                }
            }
            assertEquals(1, created);
            assertEquals(1, conflicts);
        }
        assertEquals(1, countProductItems("SKU#SKU-CONCURRENT-1"));
    }

    private List<Map<String, AttributeValue>> outboxItems(String aggregateId) {
        ScanResponse response = dynamoDbClient.scan(ScanRequest.builder()
                .tableName(TABLE_NAME)
                .filterExpression("begins_with(PK, :prefix) AND AGGREGATE_ID = :aggregateId")
                .expressionAttributeValues(Map.of(
                        ":prefix", AttributeValue.builder().s("OUTBOX#").build(),
                        ":aggregateId", AttributeValue.builder().s(aggregateId).build()))
                .build());
        return response.items();
    }

    private int countProductItems(String pk) {
        ScanResponse response = dynamoDbClient.scan(ScanRequest.builder()
                .tableName(TABLE_NAME)
                .filterExpression("PK = :pk")
                .expressionAttributeValues(Map.of(
                        ":pk", AttributeValue.builder().s(pk).build()))
                .build());
        return response.count() == null ? response.items().size() : response.count();
    }

    private static String productBody(
            String sku, String title, long priceAmountMinor, String currency, String category) {
        return """
                {"sku":"%s","title":"%s","priceAmountMinor":%d,"currency":"%s","category":"%s"}
                """.formatted(sku, title, priceAmountMinor, currency, category);
    }

    private static String updateBody(
            String sku, String title, long priceAmountMinor, String currency,
            String category, String status, long version) {
        return """
                {"sku":"%s","title":"%s","priceAmountMinor":%d,"currency":"%s","category":"%s","status":"%s","version":%d}
                """.formatted(sku, title, priceAmountMinor, currency, category, status, version);
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> postNoHeader(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> put(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .PUT(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> patch(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .method("PATCH", HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> delete(String path, String ifMatch) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Authorization", "Bearer " + adminToken)
                .header("If-Match", ifMatch)
                .timeout(Duration.ofSeconds(10))
                .DELETE()
                .build());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, adminToken);
    }

    private HttpResponse<String> getWithToken(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postWithToken(
            String path, String idempotencyKey, String token, String body) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }
    @Test
    void securityEnforcesJwtAudienceAndScopesWithProblemDetails() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/products"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/products", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/products", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> readerGet = getWithToken("/v1/products?limit=5", readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        HttpResponse<String> readerPost = postWithToken("/v1/products", "security-idem-reader",
                readerToken, productBody("SKU-SEC-READER", "Reader Forbidden", 100, "USD", "books"));
        assertEquals(403, readerPost.statusCode(), readerPost.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerPost.body(), "$.code"));

        HttpResponse<String> writerGet = getWithToken("/v1/products?limit=5", writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));
        HttpResponse<String> writerPost = postWithToken("/v1/products", "security-idem-writer",
                writerToken, productBody("SKU-SEC-WRITER", "Writer Allowed", 200, "USD", "books"));
        assertEquals(201, writerPost.statusCode(), writerPost.body());
        assertEquals("SKU-SEC-WRITER", JsonPath.read(writerPost.body(), "$.sku"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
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
                {"name":"%s","description":"Catalog API scope %s","protocol":"openid-connect",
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
        String mapper = withAudience
                ? """
                  "protocolMappers":[{"name":"catalog-audience","protocol":"openid-connect",
                   "protocolMapper":"oidc-audience-mapper",
                   "config":{"included.client.audience":"%s","access.token.claim":"true",
                   "id.token.claim":"false"}}],
                  """.formatted(AUDIENCE)
                : "";
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":true,
                 "directAccessGrantsEnabled":true,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 %s
                 "fullScopeAllowed":true}
                """.formatted(clientId, scopesJson, mapper);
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

---

# 5. Environment, commands and validation

## Real local dependency images (pinned by digest)

```text
amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86
quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406
```

DynamoDB Local runs with `-jar DynamoDBLocal.jar -inMemory -sharedDb`; Keycloak runs `start-dev`
with loopback port binding. Both are real local services used by integration tests (no mocks).

## Run tests/build in temporary copy or after applying

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/catalog-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

Expected catalog-service test output after applying this slice:

```text
BUILD SUCCESSFUL
CatalogServiceApplicationTests > healthReadyGeneratesCorrelationIdWhenMissing() PASSED
CatalogServiceApplicationTests > actuatorInfoIsExposedWithoutSecrets() PASSED
CatalogServiceApplicationTests > healthLiveReturnsUpAndEchoesSafeCorrelationId() PASSED
ProductServiceIntegrationTests > securityEnforcesJwtAudienceAndScopesWithProblemDetails() PASSED
ProductServiceIntegrationTests > listFilteringCursorPaginationValidationAndHealthContractsWork() PASSED
ProductServiceIntegrationTests > createProductIsIdempotentEnforcesSkuUniquenessAndWritesOutbox() PASSED
ProductServiceIntegrationTests > concurrentCreatesWithSameSkuProduceExactlyOneSuccess() PASSED
ProductServiceIntegrationTests > updatePatchVersionConflictsAndArchiveFlowWork() PASSED
```

Root validation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all 8 services build and test successfully with the secured catalog-service. Note that
`test-all.sh` starts real Docker dependencies (PostgreSQL, MinIO, DynamoDB Local, Keycloak) and may
take several minutes; all mandatory gates must pass before deployment is allowed.

Static diagnostics validation performed in temporary copy:

- Eclipse ECJ `-warn:+resource,+unused` on catalog-service main + test sources: 0 warnings.
- No `@SuppressWarnings("resource")` used anywhere.
- Build/test validated in temporary copy with all 8 services; root `build-all.sh` passed.

## Manual local run and authenticated HTTP flow

Start DynamoDB Local:

```bash
docker run --rm -d --name ecom-catalog-dynamodb \
  -p 127.0.0.1:18000:8000 \
  amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86 \
  -jar DynamoDBLocal.jar -inMemory -sharedDb
```

Start Keycloak on loopback HTTP:

```bash
docker run --rm -d --name ecom-catalog-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

Configure realm `catalog-proof`, public client `catalog-service` with optional scopes
`catalog.read`/`catalog.write` and audience mapper `catalog-service`, users
`admin-user`/`reader-user`/`writer-user` with passwords `admin-pass`/`reader-pass`/`writer-pass`
(same as the integration test's Admin REST API setup). Obtain a token:

```bash
TOKEN=$(curl -s -X POST \
  http://127.0.0.1:18080/realms/catalog-proof/protocol/openid-connect/token \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=password' \
  --data-urlencode 'client_id=catalog-service' \
  --data-urlencode 'username=admin-user' \
  --data-urlencode 'password=admin-pass' \
  --data-urlencode 'scope=openid catalog.read catalog.write' | jq -r .access_token)
```

Run service with security and local table creation:

```bash
cd "$APP_ROOT/services/catalog-service"
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/catalog-proof \
OAUTH_AUDIENCE=catalog-service \
CATALOG_DYNAMODB_ENDPOINT=http://127.0.0.1:18000 \
CATALOG_AUTO_CREATE_TABLE=true \
CATALOG_TABLE_NAME=ecom-catalog-local \
./gradlew --no-daemon bootRun
```

Authenticated and unauthenticated smoke calls:

```bash
curl -i http://localhost:8080/v1/products?limit=5
# 401 UNAUTHENTICATED Problem Details

curl -i -X POST http://localhost:8080/v1/products \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-secured-001' \
  -H 'X-Correlation-Id: local-secured-1' \
  -d '{"sku":"SKU-SEC-001","title":"Secured Demo","priceAmountMinor":1299,"currency":"USD","category":"books"}'

curl -i http://localhost:8080/v1/products?limit=5 \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/health/live
# 200 without token
```

Cleanup:

```bash
docker rm -f ecom-catalog-dynamodb ecom-catalog-keycloak
```

## Deployment report gate

For real deployment, the deployment report must be generated only from executed checks and must
record PASS/FAIL for every required category: unit, integration, contract, smoke, complete HTTP
flow, edge case, chaos/failure injection , regression, white box, ad-hoc and black-box tests. Any failure or skipped mandatory check
must mark the deployment report FAILED and block deployment. Local DynamoDB Local/Keycloak
validation is a pre-deployment prerequisite, not a cloud deployment result.

## Follow-up queue

This slice is `10`. Next reference in follow-up queue is
`11-ORDER-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`, then security slices for
inventory/payment/invoice/audit/notification/analytics (`12`–`17`), then outbox Kafka
relay/schema-compatibility slices (`18+`), then remaining deferred slices. No applied slice may be
overwritten; create a new numbered reference `.md` each time.
