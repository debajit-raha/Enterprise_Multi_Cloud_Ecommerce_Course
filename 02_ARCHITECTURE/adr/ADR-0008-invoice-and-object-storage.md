# ADR-0008: Invoice Document Workflow and Object Storage

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Application owner + security owner (not assigned)
- Related work packages: ARCH-01, COMP-01, APP-INVOICE

## Context and problem

Invoices are files. Uploading them through an application server wastes memory and bandwidth,
exposes the service to large payloads and makes malware handling harder. The course must teach a
realistic presigned-upload workflow with validation, quarantine, idempotency and lifecycle rules,
and it must not pretend that a successful upload means a valid invoice.

## Decision drivers

- Never proxy large files through the application.
- Private object storage; no public bucket.
- Short-lived, scoped upload/download URLs.
- Validate content, not just the declared content type.
- Duplicate storage notifications must not duplicate invoice rows.
- Quarantine invalid files.
- Retention and deletion are explicit.

## Options considered

1. **Multipart upload through the invoice service.** Simple to code, but high memory/bandwidth,
   harder to scale and exposes the service to large payloads. Rejected.
2. **Client uploads directly to a public bucket.** Cheap, but unacceptable security. Rejected.
3. **Presigned PUT to a private bucket; storage event → queue → service validates and moves the
   object.** Chosen.
4. **Server-side copy after upload without quarantine.** Simpler, but invalid files remain in the
   accepted area. Rejected.
5. **Database BLOB storage.** Rejected: bloats the database and backups.

## Decision

### Flow

```text
1. POST /v1/invoices/upload-requests
   → validate order reference (order-service API)
   → create Invoice PENDING_UPLOAD
   → return presigned PUT URL + object key + expiry

2. Client PUTs the file directly to object storage.

3. Object storage emits an event to a queue.

4. invoice-service consumes:
   → verify object exists, size, content type, magic bytes, checksum
   → optional malware scanner
   → move to accepted/ or quarantine/
   → update Invoice PROCESSED or REJECTED
   → outbox event invoice.processed / invoice.failed

5. GET /v1/invoices/{id}/download-url
   → authorize ownership
   → return short-lived presigned GET URL for accepted objects only
```

### Rules

- Object keys are server-generated: `invoices/<env>/<orderId>/<invoiceId>/<uuid>`.
- Presigned PUT expiry: 5-15 minutes (proposal).
- Allowed content types and maximum size are explicit.
- The service checks magic bytes and size after upload; the declared content type is not trusted.
- `pending/`, `accepted/` and `quarantine/` prefixes are separate.
- Only `accepted/` objects can be downloaded.
- Duplicate storage events are idempotent by object key/version and invoice ID.
- Malware scanning is an extension point. If not implemented in v1, the lab must say so.
- Lifecycle rules delete pending/quarantine objects after a short period and accepted objects after
  the retention period.
- No public bucket, no public object ACL, no long-lived URL.

## Consequences and trade-offs

Positive:

- The service is not a file proxy.
- Upload scales with object storage.
- Invalid files are isolated.
- Duplicate notifications are safe.
- Retention is enforceable.

Negative:

- The client must handle a two-step flow (request URL, then upload).
- Storage event delivery is at-least-once and can be duplicated or delayed.
- Presigned URL leakage is a risk if logs or clients mishandle it.
- Magic-byte validation is not a full malware defense.

Mitigations:

- Short expiry, scoped key, no URL logging.
- Idempotent consumer and state machine guards.
- Quarantine and optional scanner.
- Document the limitation clearly.

## Security and privacy impact

- Private bucket with block-public-access.
- Presigned URLs are bearer credentials; treat them as secrets.
- Object keys do not contain personal data.
- Download requires an authorization check before URL issuance.
- Quarantined files are never served.
- Retention limits exposure.

## Cost and operational impact

- Object storage and requests are cheap at demo scale.
- Event notifications and queues add small cost.
- Lifecycle rules control storage growth.
- Scanner compute is optional and costed separately.
- Teardown must delete objects, versions and lifecycle remnants.

## Local development impact

- The local object-storage product must support presigned URLs and event notifications.
- If it does not, that part of the workflow is tested against a real disposable cloud bucket and
  the limitation is documented.
- Local queue/event delivery uses the local Kafka or a local queue emulator; the choice is
  documented.

## Cloud deployment and teardown impact

- S3 bucket, policy, notification configuration, queue and lifecycle rules are Terraform-owned.
- CDK is excluded from this course run; no CDK stack owns an invoice bucket.
- Teardown deletes objects and versions; residual check includes the bucket and any replicas.
- KMS keys used for bucket encryption have a deletion window.

## Testing and evidence required

- Valid file → PROCESSED once.
- Invalid type/magic bytes → REJECTED and quarantined.
- Oversized file → rejected before or after upload as designed.
- Expired URL → denied.
- Wrong-tenant/object-key access → denied.
- Duplicate storage event → one invoice transition.
- Download of a quarantined object → denied.
- Lifecycle deletion evidence.
- Malware scanner behavior (if implemented) or explicit NOT_IMPLEMENTED label.

## Official references

- Workspace: `DATA_OWNERSHIP.md`, `SECURITY_AND_INGRESS.md` §8, `SYSTEM_CONTEXT_AND_JOURNEYS.md`
  J6-J7.
- Blueprint Part 22 (invoice upload and S3 workflows), Part 13 (S3 security).
- External references for S3 presigned URLs, event notifications and lifecycle are to be recorded
  with URL and access date in `10_RESEARCH/` during COMP-01. No external URL is asserted here.
