# payment-service — Payments bounded context

First bounded implementation slice for Payments as an anti-corruption layer around a synthetic local
payment provider adapter:

- `POST /v1/payments/authorize` — authorize + capture by default (v1 sale), or authorize only with
  `"capture": false` for the delayed-capture lab; requires `Idempotency-Key`
- `POST /v1/payments/{paymentId}/capture` — delayed capture `AUTHORIZED → CAPTURED`
- `POST /v1/payments/{paymentId}/refund` — full or partial refund with `Idempotency-Key`
- `GET /v1/payments/{paymentId}` — payment state and provider reference
- `POST /v1/payments/webhooks/{provider}` — HMAC-SHA256 signed webhook verification and event-ID
  deduplication
- PostgreSQL persistence via Flyway, transactional outbox for authorized/captured/failed/refunded
  events, RFC 9457 Problem Details, `/health/live` and DB-backed `/health/ready`

Security boundary rules enforced by design:

- No card numbers, CVV, track data or raw payment credentials are accepted or stored.
- `paymentMethodToken` is a synthetic provider token only; provider reference is stored for
  reconciliation.
- The local `SyntheticPaymentProvider` is a deterministic course adapter, **not** a real provider
  integration. A real Stripe/sandbox adapter is a later bounded slice.

Out of scope for this slice: OAuth2/JWT security, real payment provider SDK/network calls, delayed
capture provider failure simulation beyond synthetic tokens, outbox Kafka relay, webhook business
reconciliation beyond verification/dedup, Docker digest pinning and cloud deployment.

## Local PostgreSQL for manual run

