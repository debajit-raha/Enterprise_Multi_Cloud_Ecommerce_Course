# inventory-service — Inventory bounded context

Bounded implementation slice for Inventory with OAuth2 resource-server security:

- `GET /v1/inventory/{sku}` — stock levels (`onHand`, `reserved`, `available`); requires
  `inventory.read`
- `POST /v1/inventory/reservations` — create HELD reservation with `Idempotency-Key`; requires
  `inventory.write`
- `POST /v1/inventory/reservations/{reservationId}/commit` — HELD → COMMITTED; requires
  `inventory.write`
- `DELETE /v1/inventory/reservations/{reservationId}?reason=...` — HELD → RELEASED, idempotent;
  requires `inventory.write`
- `POST /v1/inventory/adjustments` — admin stock adjustment with `Idempotency-Key`; requires
  `inventory.write` and `actorRef` must match authenticated `actor_ref` claim
- PostgreSQL persistence via Flyway, transactional outbox rows for reserved/released/adjusted events
- RFC 9457 Problem Details with correlation ID, `/health/live`, DB-backed `/health/ready`

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `GET /v1/inventory/*` requires `SCOPE_inventory.read`.
- `POST/DELETE /v1/inventory/reservations/**` and `POST /v1/inventory/adjustments` require
  `SCOPE_inventory.write`.
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/inventory-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `inventory-service`). Tokens must contain
  the configured issuer (normalised without a trailing slash) and audience.
- Adjustment audit integrity: `actor_ref` JWT claim (from synthetic username) must match
  `actorRef` in the adjustment request; mismatch is rejected with `403 FORBIDDEN`. This prevents a
  caller from spoofing another operator in adjustment events.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope or
  actor mismatch return `403 FORBIDDEN`; both include the request correlation ID.

Out of scope for this slice: automatic reservation expiry scheduler, outbox Kafka relay, synchronous
order-service callers, list/pagination, production identity-provider federation, cloud deployment.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-inventory-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=inventory \
  -e POSTGRES_USER=inventory \
  -e POSTGRES_PASSWORD=inventory \
  postgres:18.7
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode with loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-inventory-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `inventory-proof`, public client `inventory-service` with
audience mapper `inventory-service` and an `actor_ref` mapper sourced from username, optional scopes
`inventory.read` and `inventory.write`, and synthetic users `admin_synthetic` (both scopes),
`reader_user` (`inventory.read`) and `writer_user` (`inventory.write`).

Run the service:

```bash
cd services/inventory-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/inventory-proof \
OAUTH_AUDIENCE=inventory-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/inventory \
./gradlew --no-daemon bootRun
```

Smoke calls with a bearer token carrying `inventory.read inventory.write` for `admin_synthetic`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/inventory/adjustments \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-adjust-001' \
  -H 'X-Correlation-Id: local-inventory-1' \
  -d '{"sku":"SKU-001","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}'

curl -i http://localhost:8080/v1/inventory/SKU-001 \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/inventory/SKU-001
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

PostgreSQL 18.7 and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior remains
unverified until the approved cloud lab runs.
