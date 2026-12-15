# invoice-service — Invoicing bounded context

First bounded implementation slice for Invoicing with PostgreSQL metadata and real S3-compatible
object storage (MinIO in local tests):

- `POST /v1/invoices/upload-requests` — create invoice metadata + presigned PUT URL with
  `Idempotency-Key`; writes `invoices.invoice.upload_requested.v1` outbox row
- `POST /v1/invoices/{invoiceId}/complete` — validate uploaded object (size, content type, SHA-256,
  magic bytes) → `PROCESSED` or quarantine to `QUARANTINED`; writes processed/failed outbox rows
- `GET /v1/invoices/{invoiceId}` — invoice metadata/status
- `GET /v1/invoices/{invoiceId}/download-url` — short-lived presigned GET URL only when `PROCESSED`
- No document bytes are stored in PostgreSQL; documents metadata lives in `documents`; object bytes
  live in the bucket.

## Boundary and deferred items

- The first slice accepts only `application/pdf`, `image/png` and `image/jpeg`; max size is
  configured in `application.yml`. Magic bytes, expected SHA-256 and expected size are verified.
- Failed validation copies the object to the `quarantine/` prefix, deletes the upload key, marks the
  invoice `QUARANTINED` and writes `invoices.invoice.failed.v1` with a reason code.
- Out of scope: OAuth2/JWT security and scope checks, list/cursor pagination, storage event
  notifications/queue consumer (client `complete` is the explicit confirmation in this slice),
  malware scanning engine, object-lifecycle IaC, outbox Kafka relay, cloud deployment and Docker
  digest pinning.

## Local MinIO + PostgreSQL

