# invoice-service — Invoicing bounded context

First bounded implementation slice for Invoicing with PostgreSQL metadata, real S3-compatible
object storage (MinIO in local tests) and OAuth2 resource-server security with per-customer
invoice ownership:

- `POST /v1/invoices/upload-requests` — create invoice metadata + presigned PUT URL with
  `Idempotency-Key`; requires `invoices.write`; records authenticated customer as `owner_ref`;
  writes `invoices.invoice.upload_requested.v1` outbox row
- `POST /v1/invoices/{invoiceId}/complete` — validate uploaded object (size, content type, SHA-256,
  magic bytes) → `PROCESSED` or quarantine to `QUARANTINED`; requires `invoices.write` and
  ownership (or `invoices.read.all`); writes processed/failed outbox rows
- `GET /v1/invoices/{invoiceId}` — invoice metadata/status; requires `invoices.read.own` with
  ownership or `invoices.read.all`
- `GET /v1/invoices/{invoiceId}/download-url` — short-lived presigned GET URL only when `PROCESSED`;
  requires `invoices.read.own` with ownership or `invoices.read.all`
- No document bytes are stored in PostgreSQL; documents metadata lives in `documents`; object bytes
  live in the bucket.

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `POST /v1/invoices/upload-requests` and `POST /v1/invoices/*/complete` require
  `SCOPE_invoices.write`.
- `GET /v1/invoices/*` and `GET /v1/invoices/*/download-url` require `SCOPE_invoices.read.own` or
  `SCOPE_invoices.read.all`.
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/invoices-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `invoice-service`).
- Customer identity comes from JWT claim `customer_id` (fallback `sub`). New upload requests store
  `owner_ref`; reads/downloads/complete require owner match unless the token has
  `invoices.read.all`. Cross-customer read/download/complete/idempotent replay returns
  `403 FORBIDDEN` without exposing invoice metadata or a presigned URL.
- Migration `V2__add_invoice_owner_ref.sql` adds `owner_ref`; pre-existing legacy rows receive
  `unassigned` so only `invoices.read.all` principals can access them.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope or
  ownership failures return `403 FORBIDDEN`; both include the request correlation ID.

## Boundary and deferred items

- Accepts only `application/pdf`, `image/png` and `image/jpeg`; max size is configured in
  `application.yml`. Magic bytes, expected SHA-256 and expected size are verified.
- Failed validation copies the object to the `quarantine/` prefix, deletes the upload key, marks the
  invoice `QUARANTINED` and writes `invoices.invoice.failed.v1` with a reason code.
- Presigned URLs are short-lived (`PT10M` default) and bound to the target object key/content type;
  they are only generated after authorization.
- Out of scope: list/cursor pagination, storage event notifications/queue consumer (client
  `complete` is the explicit confirmation in this slice), malware scanning engine, object-lifecycle
  IaC, outbox Kafka relay, production IdP federation, cloud deployment and Docker digest pinning.

## Local MinIO + PostgreSQL

Start MinIO and PostgreSQL:

```bash
docker run --rm -d --name ecom-invoice-minio \
  -p 127.0.0.1:19000:9000 \
  -e MINIO_ROOT_USER=minioadmin \
  -e MINIO_ROOT_PASSWORD=minioadmin \
  cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a \
  server /tmp/data --address :9000 --console-address :9001

docker run --rm -d --name ecom-invoice-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=invoices \
  -e POSTGRES_USER=invoices \
  -e POSTGRES_PASSWORD=invoices \
  postgres:18.7
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode with loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-invoice-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `invoices-proof`, public client `invoice-service` with audience
mapper `invoice-service` and username-sourced `customer_id` mapper, optional scopes
`invoices.write`, `invoices.read.own`, `invoices.read.all`, and synthetic users
`cust_invoice_admin` (all scopes), `cust_invoice_a`/`cust_invoice_b` (write + read.own),
`cust_invoice_auditor` (read.all) and `cust_invoice_writer` (write only). Their usernames are the
customer refs placed in `owner_ref`.

Run the service:

```bash
cd services/invoice-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/invoices-proof \
OAUTH_AUDIENCE=invoice-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/invoices \
INVOICE_STORAGE_ENDPOINT=http://127.0.0.1:19000 \
./gradlew --no-daemon bootRun
```

Smoke upload request with a bearer token carrying `invoices.write invoices.read.own` for
`cust_invoice_a`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/invoices/upload-requests \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-invoice-001' \
  -H 'X-Correlation-Id: local-invoice-1' \
  -d '{"orderId":"ord_demo_1","fileName":"invoice.pdf","contentType":"application/pdf","sizeBytes":29,"sha256":"<sha256>"}'

curl -i http://localhost:8080/v1/invoices/<INVOICE_ID> \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/invoices/<INVOICE_ID>
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

PostgreSQL 18.7, MinIO and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior
remains unverified until the approved cloud lab runs.
