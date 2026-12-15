# Diagram Guide: How to Read Every Architecture Picture

- Artifact: A-19
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED; diagrams RENDERED but not human-REVIEWED**
- Standard: ADR-0020

## How to use this guide

1. Read the title of the diagram.
2. Read the "one-sentence story" below it.
3. Follow the numbered arrows in order.
4. Read the decision it supports.
5. Read what the diagram deliberately leaves out.
6. Ask the class question.

The numbers in the guide match the numbers in the diagram. If they do not, the diagram is wrong
and must be fixed before teaching.

## 1. System context — `01-system-context.mmd`

**Question it answers:** Who uses the platform, and what external services does it depend on?

**One-sentence story:** Three groups of people walk into one mall; the mall depends on an ID desk,
a bank, a post office, a noticeboard company and the building owner.

**How to read it:**

1. The **shopper** browses, buys and downloads an invoice.
2. **Staff** manage the catalogue, finance and audit.
3. **Operations** deploy, observe and tear down the environment.
4. The platform validates a token with the **OIDC identity provider**.
5. It charges or refunds through the **payment sandbox**.
6. It sends messages through the **email/SMS provider**.
7. It publishes and consumes events through **Confluent Cloud**.
8. It runs on **AWS** compute, data and network services.

**What it deliberately omits:** individual services, databases, topics and internal network hops.
Those belong in the container and deployment views.

**Decision it supports:** the platform boundary and external dependencies. See D-001, D-002 and
`SYSTEM_CONTEXT_AND_JOURNEYS.md`.

**Class question:** Which external dependency would hurt the shopper most if it disappeared for an
hour?

## 2. Request path — `02-request-path.mmd`

**Question it answers:** How does one request get from a browser to a service and its data?

**One-sentence story:** A visitor enters the mall through the front door, passes the security desk,
walks down the private corridor and enters the right shop. The directory tells the guard which
shops are open.

**How to read it:**

1. The browser sends an HTTPS request.
2. CloudFront and WAF forward it after TLS, caching and filtering.
3. API Gateway fetches the identity provider's keys (dashed line: control, not per-request data).
4. API Gateway sends the request through VPC Link.
5. The internal ALB routes to a healthy target.
6. The service reads or writes only its own database.
7. The service registers and sends heartbeats to Consul.
8. The ALB discovers healthy targets through Consul.

**What it deliberately omits:** the other seven services. The path is the same; showing all eight
would create the same overlap problem the first diagram had.

**Important:** Consul does **not** carry the request in this profile. It supplies health and
discovery information. The mesh profile is a separate advanced lab.

**Decision it supports:** edge ingress, private routing and Consul's role. See ADR-0005, ADR-0015
and D-021, D-067.

**Class question:** If Consul is down, should existing requests fail? Why or why not?

## 3. Service ownership — `03-service-ownership.mmd`

**Question it answers:** Which service owns which data, and who is allowed to write it?

**One-sentence story:** Every shop has exactly one stockroom key. The analytics shop reads the
report board, but the conveyor-belt machine writes it.

**How to read it:**

1. Catalogue owns products and SKUs in DynamoDB.
2. Orders owns orders and saga state in PostgreSQL.
3. Inventory owns stock and reservations in PostgreSQL.
4. Payments owns payment state in PostgreSQL.
5. Invoices owns invoice metadata in PostgreSQL **and** invoice objects in S3-compatible storage.
6. Audit owns append-only partitioned records in PostgreSQL.
7. Notifications owns delivery attempts in PostgreSQL.
8. Analytics is read-only; Flink writes its read models.
9. The shared platform row at the bottom is not a business data owner: Confluent/Kafka carries
   events, Consul carries discovery/config, and OTel/ELK/Tempo carries telemetry.

**What it deliberately omits:** table columns, indexes and event payloads. Those are in
`DATA_OWNERSHIP.md` and `API_AND_EVENT_INVENTORY.md`.

**Decision it supports:** one writer per aggregate, Flink ownership of projections, and shared
platform components not becoming hidden data owners. See ADR-0002, ADR-0016 and D-005, D-069.

**Class question:** Why is a shared database a shortcut that destroys the ownership story?

## 4. Checkout sequence — `04-checkout-sequence.mmd`

**Question it answers:** What happens, in order, when a shopper presses "Place order"?

**One-sentence story:** The cashier checks the stockroom, takes payment, writes the receipt, then
tells the noticeboard. If payment fails, the stockroom puts the item back.

**How to read it (autonumbered):**

1. Shopper sends `POST /v1/orders` with an idempotency key.
2. Order service writes `order.placed` to the outbox and publishes it.
3. Order service asks inventory to reserve stock.
4. Inventory returns a `HELD` reservation.
5. Order service asks payment to authorize and capture the sale.
6. Payment returns a captured reference.
7. Order service commits the reservation.
8. Order service marks the order `CONFIRMED` and publishes `order.confirmed`.
9. Notification consumes `order.confirmed`.
10. Shopper receives `201 Created`.
11. If payment is declined, payment returns the reason.
12. Order service releases the reservation.
13. Order service publishes `order.failed`.
14. Shopper receives a conflict response.
15. If stock is unavailable, inventory rejects the reservation.
16. Order service publishes `order.failed`.
17. Shopper receives a conflict response.

The bottom note is the rule for a timeout: query the downstream state before retrying, and never
charge twice.

**What it deliberately omits:** internal retry timing, exact HTTP status mapping and provider
payloads. Those belong in the implementation and API contract.

**Decision it supports:** synchronous critical path, orchestrated saga, compensation and
idempotency. See ADR-0003, D-011 to D-014.

**Class question:** At which numbered step is a duplicate request most dangerous, and what protects
us?

## 5. Event backbone — `05-event-backbone.mmd`

**Question it answers:** How do business facts travel from producers to independent consumers?

**One-sentence story:** Shops pin notices to one town board; the auditor, the analyst and the
messenger read them without blocking the shop.

**How to read it:**

1. Six services publish domain events to Confluent Cloud or Kafka.
2. Audit consumes every business event and appends a record.
3. Flink consumes events and computes projections.
4. Notification consumes order, payment and invoice events.
5. Flink writes the analytics read model; `analytics-service` serves queries.

**What it deliberately omits:** per-event routing. The full producer/consumer matrix is in
`API_AND_EVENT_INVENTORY.md` §5. Showing every edge here would create the crossing lines the first
draft had.

**Decision it supports:** asynchronous side effects, schema governance and Flink as the analytics
writer. See ADR-0004, ADR-0007, ADR-0016, ADR-0017 and D-015, D-069, D-070.

**Class question:** Why should the order service not know the name of every consumer?

## 6. Observability and tracing — `06-observability-tracing.mmd`

**Question it answers:** How do metrics, traces and logs work together to explain a failure?

**One-sentence story:** The meter, the camera and the front-desk diary are different records; one
trace ID lets you move between them.

**How to read it:**

1. The eight services send OTLP telemetry to the OpenTelemetry Collector.
2. Traces go to Tempo or Jaeger.
3. Metrics go to Prometheus.
4. Logs go to Fluent Bit or Logstash.
5. Logs are indexed in Elasticsearch.
6. Grafana raises a symptom alert through Alertmanager.
7. Grafana links a slow span to the matching Kibana logs.

The red note explains the trace: one request creates spans at the edge, order, inventory, payment
and the Kafka consumer, all sharing the same `traceId`. The other red note is the redaction rule:
no tokens, card data, PII or presigned URLs.

**What it deliberately omits:** sampling percentages, retention days and dashboard JSON. Those are
environment decisions and must be measured.

**Decision it supports:** OTel instrumentation, ELK for logs, Prometheus for metrics, Tempo/X-Ray
for traces. See ADR-0009, ADR-0018 and D-037 to D-040, D-071.

**Class question:** If the error rate is high but traces look normal, which signal do you check next?

## 7. AWS deployment — `07-aws-deployment.mmd`

**Question it answers:** What does the platform look like inside one AWS account?

**One-sentence story:** Terraform builds one secure building; visitors enter through the front
door, and each shop has its own stockroom inside.

**How to read it:**

1. The operator approves account, region, budget and expiry.
2. Terraform plans, applies and later destroys the environment.
3. Route 53 provides DNS.
4. CloudFront and WAF provide the public edge.
5. API Gateway validates tokens and throttles; step 5 is the VPC Link into the internal ALB.
6. The internal ALB routes to ECS Fargate services across two AZs.
7. Services discover each other through Consul.
8. Services read and write RDS/Aurora PostgreSQL, DynamoDB and S3.
9. Services publish and consume through Confluent Cloud.
10. Telemetry goes to the OTel Collector and then CloudWatch/X-Ray or ELK/Tempo.
11. Logs are shipped to the ELK option when that path is selected.

**What it deliberately omits:** subnet CIDRs, security-group rules, IAM policy JSON, instance sizes
and prices. Those are Terraform and COMP-01 details, not architecture-story details.

**Important:** the CDK lab is **not** in this diagram. It is a separate, isolated teaching stack and
must not share these resources.

**Decision it supports:** Terraform ownership, AWS topology, private data services and the CDK
boundary. See ADR-0010, D-041, D-072.

**Class question:** Which resource in this picture is most likely to keep billing after a partial
destroy?

## 8. Invoice upload — `08-invoice-upload.mmd`

**Question it answers:** How does a large invoice file get into private storage safely?

**One-sentence story:** The clerk uses a locked dropbox; an inspector checks the file and moves it
to the accepted shelf or the quarantine room.

**How to read it (autonumbered):**

1. The finance user chooses a file and an order.
2. The browser sends `POST /v1/invoices/upload-requests`.
3. Invoice service validates the order reference.
4. Order service confirms the order belongs to the user.
5. Invoice service creates a `PENDING_UPLOAD` record and a server-side object key, then returns a
   short-lived presigned PUT URL to the browser.
6. The browser uploads directly to `pending/`.
7. Object storage emits an object-created event.
8. The queue delivers the event, possibly more than once.
9. The validation worker checks size, declared type, magic bytes and checksum.
10. A valid file moves to `accepted/`.
11. The invoice is marked `PROCESSED`.
12. `invoice.processed` is published to Kafka.
13. An invalid file moves to `quarantine/`.
14. The invoice is marked `REJECTED`.
15. `invoice.failed` is published to Kafka. Download is allowed only from `accepted/` with a fresh
    short-lived GET URL.

**What it deliberately omits:** malware-scanner vendor choice, exact file-size limits and lifecycle
durations. Those are configuration decisions and must be approved.

**Decision it supports:** direct upload, private storage, validation, quarantine and idempotency.
See ADR-0008 and D-033 to D-035.

**Class question:** Why is a successful upload not the same as a valid invoice?

## 9. Consul discovery — `09-consul-discovery.mmd`

**Question it answers:** How does one service find a healthy instance of another service?

**One-sentence story:** The order shop asks the building directory for the inventory shop; the
directory returns only a shop whose "open" sign is on.

**How to read it:**

1. `order-service` asks Consul DNS for a healthy inventory instance.
2. Consul reads its catalog.
3. Only passing health checks are returned.
4. `order-service` calls the returned instance.
5. Non-secret configuration is read from Consul KV.
6. Intentions allow or deny the call.
7. The optional mesh profile adds sidecars and mTLS for east-west traffic.

**What it deliberately omits:** ACL tokens, DNS forwarding configuration and server topology.
Those are Terraform/COMP-01 details.

**Decision it supports:** Consul discovery/config/intentions, with ALB remaining north-south
ingress. See ADR-0015 and D-067, D-068.

**Class question:** What is the difference between "healthy" and "correct"?

## Diagram quality checklist

Before a diagram is used in a lesson:

- [ ] The title states one question.
- [ ] Every arrow has a number or is clearly a control line.
- [ ] Numbers match this guide.
- [ ] Text is readable at 100% zoom and on a projector.
- [ ] No text is clipped at the exported width.
- [ ] Colours have strong contrast; colour is not the only meaning.
- [ ] The legend or guide explains every shape and colour.
- [ ] The diagram says what it omits.
- [ ] A human has reviewed it; rendering alone is not review.
