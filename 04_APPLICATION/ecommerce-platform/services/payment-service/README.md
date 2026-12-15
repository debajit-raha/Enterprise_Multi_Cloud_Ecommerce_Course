# payment-service — Payments bounded context

First bounded implementation slice for Payments as an anti-corruption layer around a synthetic local
payment provider adapter, secured as an OAuth2 resource server:

- `POST /v1/payments/authorize` — authorize + capture by default (v1 sale), or authorize only with
  `"capture": false` for the delayed-capture lab; requires `Idempotency-Key` and `payments.write`
- `POST /v1/payments/{paymentId}/capture` — delayed capture `AUTHORIZED → CAPTURED`; requires
  `payments.write`
- `POST /v1/payments/{paymentId}/refund` — full or partial refund with `Idempotency-Key`; requires
  `payments.write`
- `GET /v1/payments/{paymentId}` — payment state and provider reference; requires `payments.read`
- `POST /v1/payments/webhooks/{provider}` — public endpoint protected by HMAC-SHA256 signature
  verification and provider event-ID deduplication (no JWT; provider signature is the boundary)
- PostgreSQL persistence via Flyway, transactional outbox for authorized/captured/failed/refunded
  events, RFC 9457 Problem Details, `/health/live` and DB-backed `/health/ready`

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `POST /v1/payments/webhooks/*` is public to the JWT filter chain **only** because the webhook
  handler enforces HMAC-SHA256 signature verification (`X-Provider-Signature`) and event-ID
  deduplication (`X-Provider-Event-Id`); invalid signatures return `401 INVALID_WEBHOOK_SIGNATURE`.
- `POST /v1/payments/authorize`, `POST /v1/payments/*/capture` and `POST /v1/payments/*/refund`
  require `SCOPE_payments.write` (service-only writes; no customer scope).
- `GET /v1/payments/*` requires `SCOPE_payments.read` (staff/service reads).
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/payments-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `payment-service`). Tokens must contain
  the configured issuer (normalised without a trailing slash) and audience.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope
  returns `403 FORBIDDEN`; both include the request correlation ID.

Security boundary rules enforced by design:

- No card numbers, CVV, track data or raw payment credentials are accepted or stored.
- `paymentMethodToken` is a synthetic provider token only; provider reference is stored for
  reconciliation.
- The local `SyntheticPaymentProvider` is a deterministic course adapter, **not** a real provider
  integration. A real Stripe/sandbox adapter is a later bounded slice.
- `PAYMENT_WEBHOOK_SECRET` must be supplied from a secret store in non-local environments; the
  local default is synthetic and must never be reused in a deployed environment.

Out of scope for this slice: real payment provider SDK/network calls, production secret-manager /
KMS / HSM integration, outbox Kafka relay, webhook business reconciliation beyond verification/dedup,
refund ownership rules beyond service scope, cloud deployment.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-payments-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=payments \
  -e POSTGRES_USER=payments \
  -e POSTGRES_PASSWORD=payments \
  postgres:18.7
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode with loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-payments-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `payments-proof`, public client `payment-service` with audience
mapper `payment-service`, optional scopes `payments.read` and `payments.write`, and synthetic users
`payment_admin` (both scopes), `payment_reader` (`payments.read`) and `payment_writer`
(`payments.write`).

Run the service:

```bash
cd services/payment-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/payments-proof \
OAUTH_AUDIENCE=payment-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/payments \
PAYMENT_WEBHOOK_SECRET=local-synthetic-webhook-secret \
./gradlew --no-daemon bootRun
```

Smoke authorize with a bearer token carrying `payments.read payments.write` for `payment_admin`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/payments/authorize \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-payment-001' \
  -H 'X-Correlation-Id: local-payments-1' \
  -d '{"orderId":"ord_demo_1","amountMinor":1299,"currency":"USD","provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}'

curl -i http://localhost:8080/v1/payments/<PAYMENT_ID> \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/payments/<PAYMENT_ID>
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

Webhook calls are not authenticated with JWT; they must carry a valid
`X-Provider-Signature: <hex hmac-sha256(payload)>` and `X-Provider-Event-Id`. Invalid signatures are
rejected with `401 INVALID_WEBHOOK_SIGNATURE`; replay of the same event ID returns
`DUPLICATE_IGNORED`.

PostgreSQL 18.7 and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior remains
unverified until the approved cloud lab runs.
