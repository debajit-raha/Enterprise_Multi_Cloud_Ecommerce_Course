# order-service — Ordering bounded context

Bounded implementation slice for the Ordering service with OAuth2 resource-server security:

- `POST /v1/orders` — creates a `PENDING_PAYMENT` order with `Idempotency-Key`; requires
  `orders.write` and the request `customerRef` must match the authenticated customer identity
- `GET /v1/orders/{orderId}` — returns the order and lines; requires `orders.read.own` for the
  owning customer or `orders.read.all` for staff/service readers
- `POST /v1/orders/{orderId}/cancel` — cancels an allowed state with `Idempotency-Key`; requires
  `orders.write` and ownership of the target order
- PostgreSQL persistence via Flyway migration
- transactional outbox row written atomically with the order mutation
- RFC 9457 Problem Details error responses with correlation ID
- `/health/live`, `/health/ready` and `/actuator/info`

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `POST /v1/orders` and `POST /v1/orders/{orderId}/cancel` require `SCOPE_orders.write`.
- `GET /v1/orders/{orderId}` requires `SCOPE_orders.read.own` or `SCOPE_orders.read.all`.
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/orders-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `order-service`). Tokens must contain the
  configured issuer (normalised without a trailing slash) and audience.
- Customer identity comes from JWT claim `customer_id` (falling back to `sub`). Creating orders or
  cancelling orders for a different `customerRef` is rejected with `403 FORBIDDEN`. Reading another
  customer's order requires `orders.read.all` and is otherwise rejected with `403 FORBIDDEN`.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope or
  ownership failures return `403 FORBIDDEN`; both include the request correlation ID.

Out of scope for this slice: synchronous calls to inventory and payment, outbox Kafka relay, order
history/list endpoints, production identity-provider federation, real payment/cloud deployment.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-orders-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=orders \
  -e POSTGRES_USER=orders \
  -e POSTGRES_PASSWORD=orders \
  postgres:18.7
```

Run the service:

```bash
cd services/order-service
./gradlew --no-daemon bootRun
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode with loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-orders-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `orders-proof`, public client `order-service` with audience
mapper `order-service`, a `customer_id` mapper sourced from username, optional scopes `orders.write`,
`orders.read.own` and `orders.read.all`, and synthetic users whose usernames are customer references
(`cust_admin_001`, `cust_security_a`, `cust_security_b`, `cust_auditor`, `cust_writer`).

Run service with security configuration:

```bash
cd services/order-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/orders-proof \
OAUTH_AUDIENCE=order-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/orders \
./gradlew --no-daemon bootRun
```

Smoke create with a bearer token carrying `orders.write` and username `cust_security_a`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/orders \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-order-001' \
  -H 'X-Correlation-Id: local-orders-1' \
  -d '{"customerRef":"cust_security_a","currency":"USD","lines":[{"sku":"SKU-001","quantity":1,"unitPriceMinor":1299}]}'

curl -i http://localhost:8080/v1/orders/<ORDER_ID>
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

DynamoDB is not used by order-service; PostgreSQL 18.7 and Keycloak 26.8.2 are real local
dependencies, not mocks. Cloud behavior remains unverified until the approved cloud lab runs.
