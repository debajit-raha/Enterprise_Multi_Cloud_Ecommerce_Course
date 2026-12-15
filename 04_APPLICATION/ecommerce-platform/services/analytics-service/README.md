# analytics-service — Analytics bounded context

First bounded implementation slice for Analytics as a **read-only query service** over PostgreSQL
read models.

## Flink boundary (important)

`analytics-service` is NOT the projection writer and is NOT a Kafka consumer in the Flink profile.
Flink jobs (`sales-daily-v1`, `order-rate-v1`, `failure-signals-v1`) own projection writes to the
read-model tables in the production target architecture (ADR-0016). This slice provides:

- Flyway-managed read-model schema (`sales_daily`, `order_rate`, `failure_signals`)
- read-only query API
- integration tests that insert synthetic projection rows directly to simulate Flink output
- no HTTP write API, no outbox, no Kafka producer/consumer

The Flink job implementation and deployment are a separate streaming slice and are not claimed as
implemented here.

## Read API

- `GET /v1/analytics/sales-summary?from=YYYY-MM-DD&to=YYYY-MM-DD&currency=USD`
- `GET /v1/analytics/order-rate?from=ISO-INSTANT&to=ISO-INSTANT`
- `GET /v1/analytics/failures?from=YYYY-MM-DD&to=YYYY-MM-DD&source=PAYMENT`
  (`source` optional: `PAYMENT`, `INVOICE`, `INVENTORY`)

All endpoints are read-only; `POST`/`PUT`/`DELETE` on these paths return `405`. Out of scope:
OAuth2/JWT security (`analytics.read` scope), Flink job code, Kafka consumption, scheduled
projection rebuild, list pagination beyond bounded date/time ranges, cloud deployment and Docker
image digest pinning.

## Local PostgreSQL

