# notification-service — Notification bounded context

Bounded implementation slice for Notification with OAuth2 resource-server security:

- PostgreSQL `notifications` database: `notification_contacts` seeded with synthetic contacts only,
  `notification_attempts` with unique `event_id` idempotency, `outbox` for sent/failed events.
- Internal idempotent ingestion boundary `NotificationService.ingest(String envelopeJson)` for future
  Kafka consumers. Supported event types:
  - `orders.order.confirmed.v1` → template `ORDER_CONFIRMED`
  - `orders.order.cancelled.v1` → template `ORDER_CANCELLED`
  - `payments.payment.failed.v1` → template `PAYMENT_FAILED`
  - `invoices.invoice.processed.v1` → template `INVOICE_READY`
  - `invoices.invoice.failed.v1` → template `INVOICE_FAILED`
- Local deterministic `SyntheticEmailDelivery` adapter: contacts starting `bounce-` fail with
  `PROVIDER_REJECTED`; unknown contacts fail `CONTACT_NOT_FOUND`; disabled contacts fail
  `CONTACT_DISABLED`; otherwise status `SENT`.
- Read API:
  - `GET /v1/notifications/{notificationId}` — requires `notifications.read`
  - `GET /v1/notifications?status=&from=&to=&limit=&cursor=` — requires `notifications.read`
- **No HTTP write endpoint**; notifications are event-driven only and all write methods are denied
  by default.
- Outbox events: `notifications.notification.sent.v1` and `notifications.notification.failed.v1`
  with pseudonymous `targetRef` (customer reference), never raw email/phone.
- RFC 9457 Problem Details, correlation ID filter, `/health/live`, DB-backed `/health/ready`,
  `/actuator/info`.

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `GET /v1/notifications` and `GET /v1/notifications/{notificationId}` require
  `SCOPE_notifications.read`.
- Every other route and HTTP method (including POST/PUT/PATCH/DELETE on `/v1/notifications`) is
  denied by default (`anyRequest().denyAll()`); anonymous write attempts get `401 UNAUTHENTICATED`,
  authenticated write attempts get `403 FORBIDDEN`, and no notification row is created.
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/notifications-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `notification-service`). Tokens must
  contain the configured issuer (normalised without a trailing slash) and audience.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope
  returns `403 FORBIDDEN`; both include the request correlation ID and never include notification
  payload/target/raw contact data.
- Read responses expose only pseudonymous `targetRef`/`customerRef`; raw email addresses and synthetic
  contact details are never returned or placed in outbox events.

Out of scope for this slice: Kafka listener/retry/DLQ wiring, real email provider adapter,
background retry scheduler, delivery receipt/webhook handling, production IdP federation, BFF
cookies/refresh-token flow, mTLS/service mesh, WAF, PQC/TLS lab, Vault/Terraform/IaC, cloud
deployment and Docker image digest pinning.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-notifications-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=notifications \
  -e POSTGRES_USER=notifications \
  -e POSTGRES_PASSWORD=notifications \
  postgres:18.7
```

Start Keycloak on loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-notifications-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `notifications-proof`, public client `notification-service` with
audience mapper `notification-service`, optional scope `notifications.read`, and synthetic users
`notification_reader` (`notifications.read`) and `notification_limited` (no notification scope).

Run the service:

```bash
cd services/notification-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/notifications-proof \
OAUTH_AUDIENCE=notification-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/notifications \
./gradlew --no-daemon bootRun
```

Smoke query with a bearer token carrying `notifications.read` for `notification_reader`:

```bash
TOKEN='<access-token>'
curl -i 'http://localhost:8080/v1/notifications?limit=5' \
  -H "Authorization: Bearer $TOKEN"

curl -i 'http://localhost:8080/v1/notifications?limit=5'
# -> 401 UNAUTHENTICATED Problem Details without Authorization

curl -i -X POST http://localhost:8080/v1/notifications \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"eventId":"evt_http_write"}'
# -> 403 FORBIDDEN (no HTTP write endpoint)

curl -i http://localhost:8080/health/live
# -> 200 with no token
```

PostgreSQL 18.7 and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior remains
unverified until the approved cloud lab runs.
