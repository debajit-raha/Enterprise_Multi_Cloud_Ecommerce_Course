# analytics-service — Analytics bounded context

Bounded implementation slice for Analytics as a **read-only query service** over PostgreSQL
read models with OAuth2 resource-server security.

## Flink boundary (important)

`analytics-service` is NOT the projection writer and is NOT a Kafka consumer in the Flink profile.
Flink jobs (`sales-daily-v1`, `order-rate-v1`, `failure-signals-v1`) own projection writes to the
read-model tables in the production target architecture (ADR-0016). This slice provides:

- Flyway-managed read-model schema (`sales_daily`, `order_rate`, `failure_signals`)
- read-only query API secured by `analytics.read`
- integration tests that insert synthetic projection rows directly to simulate Flink output
- no HTTP write API, no outbox, no Kafka producer/consumer

The Flink job implementation and deployment are a separate streaming slice and are not claimed as
implemented here.

## Read API

- `GET /v1/analytics/sales-summary?from=YYYY-MM-DD&to=YYYY-MM-DD&currency=USD`
- `GET /v1/analytics/order-rate?from=ISO-INSTANT&to=ISO-INSTANT`
- `GET /v1/analytics/failures?from=YYYY-MM-DD&to=YYYY-MM-DD&source=PAYMENT`
  (`source` optional: `PAYMENT`, `INVOICE`, `INVENTORY`)

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- All three `/v1/analytics/*` GET endpoints require `SCOPE_analytics.read`.
- Every other route and HTTP method (including POST/PUT/DELETE on analytics paths) is denied by
  default (`anyRequest().denyAll()`); anonymous write attempts get `401 UNAUTHENTICATED`,
  authenticated write attempts get `403 FORBIDDEN`.
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/analytics-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `analytics-service`). Tokens must
  contain the configured issuer (normalised without a trailing slash) and audience.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope or
  denied write method returns `403 FORBIDDEN`; both include the request correlation ID.

Out of scope: Flink job code, Kafka consumption, scheduled projection rebuild, list pagination beyond
bounded date/time ranges, production IdP federation, BFF cookies/refresh-token flow, mTLS/service
mesh, WAF, PQC/TLS lab, Vault/Terraform/IaC, cloud deployment and Docker image digest pinning.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-analytics-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=analytics \
  -e POSTGRES_USER=analytics \
  -e POSTGRES_PASSWORD=analytics \
  postgres:18.7
```

Start Keycloak on loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-analytics-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `analytics-proof`, public client `analytics-service` with
audience mapper `analytics-service`, optional scope `analytics.read`, and synthetic users
`analytics_reader` (`analytics.read`) and `analytics_limited` (no analytics scope).

Run the service:

```bash
cd services/analytics-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/analytics-proof \
OAUTH_AUDIENCE=analytics-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/analytics \
./gradlew --no-daemon bootRun
```

Smoke query with a bearer token carrying `analytics.read` for `analytics_reader`:

```bash
TOKEN='<access-token>'
curl -i 'http://localhost:8080/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD' \
  -H "Authorization: Bearer $TOKEN"

curl -i 'http://localhost:8080/v1/analytics/sales-summary?from=2026-12-14&to=2026-12-15&currency=USD'
# -> 401 UNAUTHENTICATED Problem Details without Authorization

curl -i -X POST 'http://localhost:8080/v1/analytics/sales-summary' \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{}'
# -> 403 FORBIDDEN (read-only service)

curl -i http://localhost:8080/health/live
# -> 200 with no token
```

PostgreSQL 18.7 and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior remains
unverified until the approved cloud lab runs.
