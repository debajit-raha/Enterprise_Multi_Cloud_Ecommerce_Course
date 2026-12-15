# notification-service — Notification bounded context

First bounded implementation slice for Notification:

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
  - `GET /v1/notifications/{notificationId}`
  - `GET /v1/notifications?status=&from=&to=&limit=&cursor=`
- **No HTTP write endpoint**; notifications are event-driven only.
- Outbox events: `notifications.notification.sent.v1` and `notifications.notification.failed.v1`
  with pseudonymous `targetRef` (customer reference), never raw email/phone.
- RFC 9457 Problem Details, correlation ID filter, `/health/live`, DB-backed `/health/ready`,
  `/actuator/info`.

Out of scope for this slice: OAuth2/JWT security (`notifications.read`), Kafka listener/retry/DLQ
wiring, real email provider adapter, background retry scheduler, delivery receipt/webhook handling,
list pagination beyond cursor implemented here, cloud deployment and Docker image digest pinning.

## Local PostgreSQL

