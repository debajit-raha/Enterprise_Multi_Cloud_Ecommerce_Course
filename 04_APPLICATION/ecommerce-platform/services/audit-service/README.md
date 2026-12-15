# audit-service — Audit bounded context

Bounded implementation slice for Audit with OAuth2 resource-server security:

- Append-only PostgreSQL `audit_records` partitioned by month (`occurred_at`) plus
  `audit_event_dedup` for global eventId idempotency.
- Database trigger blocks UPDATE and DELETE on `audit_records` (append-only enforcement).
- Internal idempotent ingestion boundary `AuditService.ingest(String envelopeJson)` for future
  Kafka consumers (shared event envelope); **no HTTP write endpoint** exists and all non-GET
  methods are denied by default.
- Read API:
  - `GET /v1/audit/records?aggregateId=&eventType=&from=&to=&limit=&cursor=` — cursor pagination,
    ordered by `occurredAt DESC, id DESC`; requires `audit.read`
  - `GET /v1/audit/records/{recordId}` — single audit record; requires `audit.read`
- RFC 9457 Problem Details, correlation ID filter, `/health/live`, DB-backed `/health/ready`,
  `/actuator/info`.

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `GET /v1/audit/records` and `GET /v1/audit/records/{recordId}` require `SCOPE_audit.read`.
- Every other route and HTTP method (including POST/PUT/PATCH/DELETE on `/v1/audit/records`) is
  denied by default (`anyRequest().denyAll()`); authenticated callers get `403 FORBIDDEN`,
  unauthenticated callers get `401 UNAUTHENTICATED`. The read-only HTTP boundary is tested to
  ensure no audit row can be written over HTTP.
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/audit-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `audit-service`). Tokens must contain
  the configured issuer (normalised without a trailing slash) and audience.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope
  returns `403 FORBIDDEN`; both include the request correlation ID.
- Internal ingestion remains a non-HTTP service boundary for the Kafka consumer slice; audit records
  are never writable through the public API.

Out of scope for this slice: Kafka listener wiring and retry/DLQ handling (ingestion boundary is
provided for the streaming slice), automatic monthly partition maintenance job, object-storage
archive (D-058 deferred), production IdP federation, BFF cookies/refresh-token flow, mTLS/service
mesh, WAF, PQC/TLS lab, Vault/Terraform/IaC, cloud deployment and Docker image digest pinning.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-audit-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=audit \
  -e POSTGRES_USER=audit \
  -e POSTGRES_PASSWORD=audit \
  postgres:18.7
```

Start Keycloak on loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-audit-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `audit-proof`, public client `audit-service` with audience
mapper `audit-service`, optional scope `audit.read`, and synthetic users `audit_reader`
(`audit.read`) and `audit_limited` (no audit scope).

Run the service:

```bash
cd services/audit-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/audit-proof \
OAUTH_AUDIENCE=audit-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/audit \
./gradlew --no-daemon bootRun
```

Smoke query with a bearer token carrying `audit.read` for `audit_reader`:

```bash
TOKEN='<access-token>'
curl -i 'http://localhost:8080/v1/audit/records?limit=5' \
  -H "Authorization: Bearer $TOKEN"

curl -i 'http://localhost:8080/v1/audit/records?limit=5'
# -> 401 UNAUTHENTICATED Problem Details without Authorization

curl -i -X POST http://localhost:8080/v1/audit/records \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"eventId":"evt_http_write"}'
# -> 403 FORBIDDEN (no HTTP write endpoint)

curl -i http://localhost:8080/health/live
# -> 200 with no token
```

PostgreSQL 18.7 and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior remains
unverified until the approved cloud lab runs.
