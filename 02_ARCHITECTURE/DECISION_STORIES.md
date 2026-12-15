# Decision Stories: Plain-English Explanations for the Course

- Artifact: A-18
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Use with: `DECISION_LOG.md`, `adr/`, `DIAGRAM_GUIDE.md`

## How to use this document

Each story explains one architecture choice in ordinary language. The story is not the decision;
the decision is the sentence in bold. The story is a teaching aid, and every story ends with what
we gave up, because a decision without a trade-off is advertising, not architecture.

Use one story per lecture. Show the matching diagram, read the numbered steps, then ask the class
the closing question. Do not read the whole document in one sitting.

## Story 1 — The mall with eight shops, not one giant shop

**Analogy.** Imagine a mall with eight specialist shops: groceries, orders, stock, payments,
invoices, security records, messages and reports. Each shop has its own stockroom and its own
manager. If one shop changes its shelving, the other seven do not have to close.

**The decision in one sentence:** use eight business services, each owning one business capability
and its own data, instead of one application that does everything.

**Why.** A single application is easier at the start, but a change to invoices can break checkout,
and one team cannot deploy without coordinating everyone. Eight services let the course teach
failure isolation, independent deployment and clear data ownership.

**What we give up.** More repositories, more network calls, more dashboards and harder debugging.
A small team would be faster with a modular monolith. We accept that cost because the course is
about distributed systems, not because microservices are always better.

**When this hurts.** A simple report that needs data from three services becomes three calls and a
consistency problem. That is the moment to ask whether the boundary is wrong, not to add a shared
database.

**Class question.** Which shop would you merge first if the team were only three people?

Related: `SERVICE_BOUNDARIES.md`, ADR-0001, D-004.

## Story 2 — The cashier asks the stockroom before taking money

**Analogy.** A cashier does not charge a customer for a sofa and then discover that the stockroom
has none. The cashier checks the stockroom, then takes payment. If payment fails, the stockroom
puts the sofa back on hold.

**The decision in one sentence:** checkout uses synchronous calls to reserve stock and authorize
payment, with explicit compensation when a later step fails.

**Why.** The shopper needs an immediate answer. An event-only checkout would make the customer wait
for a message that may never arrive, and the course could not explain a deterministic result.

**What we give up.** Checkout now depends on inventory and payment being available. A slow payment
provider makes checkout slow. We reduce the blast radius with timeouts, circuit breakers and
idempotency, but we do not pretend the dependency is gone.

**When this hurts.** During a payment provider outage, checkout fails even though the catalogue is
healthy. That is an honest failure, not a bug to hide.

**Class question.** Why not reserve stock with an event and let the shopper poll?

Related: ADR-0003, `04-checkout-sequence.mmd`, D-011, D-012.

## Story 3 — Write the receipt before announcing the sale

**Analogy.** A shop writes the sale in its own ledger and puts the receipt in a tray. Only then does
an assistant take the receipt to the noticeboard. If the assistant is sick, the receipt waits in
the tray; it is not lost, and the ledger is already correct.

**The decision in one sentence:** every service writes its business change and an outbox record in
one database transaction, and a separate publisher sends the event afterwards.

**Why.** Writing the database and publishing to Kafka are two different systems. If one succeeds
and the other fails, the system lies. The outbox makes the database the source of truth and the
event a reliable consequence.

**What we give up.** Events are eventually consistent, not instant. The publisher must be
monitored, and duplicate delivery is normal, so consumers must be idempotent.

**When this hurts.** A dashboard can lag behind the order confirmation by seconds. The course must
teach "eventually" as a real property, not an excuse.

**Class question.** What happens if the publisher crashes after publishing but before marking the
row as sent?

Related: ADR-0004, D-015 to D-019.

## Story 4 — The front desk checks your ID once

**Analogy.** A visitor shows an ID at the front desk and receives a badge that says which rooms they
may enter. They do not show their passport again at every door.

**The decision in one sentence:** an external OIDC provider authenticates users and issues scoped
JWT access tokens; each service checks the token and the required scope.

**Why.** Authentication is a specialist problem. Building it into every service duplicates security
code and creates inconsistent rules. One identity provider gives a single login and a consistent
token format.

**What we give up.** The platform depends on the identity provider. A bad token configuration can
lock everyone out. Key rotation, issuer validation and clock skew become operational concerns.

**When this hurts.** A misconfigured audience claim rejects every request even though the user has
the right role. The lesson is to test tokens, not to weaken validation.

**Class question.** Why is "the gateway checked it" not enough authorization for an internal
service?

Related: ADR-0006, `SECURITY_AND_INGRESS.md`, D-026 to D-029.

## Story 5 — Use the town noticeboard, not eight private phone calls

**Analogy.** A shop that has a sale pins a notice to the town board. The bakery, the newspaper and
the accountant can all read it. The shop does not phone each one and hope nobody was out.

**The decision in one sentence:** business facts are published as versioned domain events to
Kafka/Confluent; audit, notifications, analytics and Flink consume independently.

**Why.** The order service should not know every future consumer. Events let new consumers join
without changing the producer, and they isolate a slow consumer from checkout.

**What we give up.** Eventual consistency, schema management and duplicate delivery. A consumer can
be minutes behind. Debugging a flow means following a trace, not reading one stack trace.

**When this hurts.** A schema change breaks an old consumer. That is why the course uses Schema
Registry and a compatibility gate instead of "just add a field".

**Class question.** Why is "everyone listens to everything" a bad topic design?

Related: ADR-0004, ADR-0007, ADR-0017, `05-event-backbone.mmd`.

## Story 6 — The accountant keeps a separate locked diary

**Analogy.** The shop's normal diary can be edited. The accountant's ledger is written in ink and
never erased. If someone changes the shop diary, the ledger still shows what really happened.

**The decision in one sentence:** `audit-service` owns an append-only record of business events,
separate from application logs and separate from the operational databases.

**Why.** Logs are for debugging and can be rotated. Audit records are for accountability and must
survive. Mixing them means a log cleanup can destroy evidence.

**What we give up.** Audit storage grows, and every event needs a stable schema. Corrections are new
records, not edits, so the query model is less convenient.

**When this hurts.** A privacy request asks to delete a customer record, but the audit trail must
retain the fact that a transaction occurred. The course must teach minimisation and legal review,
not blind deletion.

**Class question.** Why can an audit record not simply be a copy of the application log?

Related: ADR-0001, `DATA_OWNERSHIP.md`, D-009.

## Story 7 — The locked dropbox and the quarantine room

**Analogy.** A finance clerk does not hand a thick invoice to the receptionist and ask them to carry
it upstairs. They put it in a locked dropbox. An inspector checks it, then moves it to the accepted
shelf or the quarantine room.

**The decision in one sentence:** clients upload invoice files directly to private object storage
with a short-lived presigned URL; a worker validates the object and quarantines bad files.

**Why.** Proxying large files through the application wastes memory and bandwidth. A public bucket
is worse. Presigned uploads scale and keep the bucket private.

**What we give up.** A two-step upload flow, event delivery that can duplicate, and the need to
validate content after upload. A presigned URL is a bearer credential and must be treated as a
secret.

**When this hurts.** A user shares a presigned URL in a chat. The URL expires quickly, but the
lesson must still teach leakage handling.

**Class question.** Why is checking the file extension not enough?

Related: ADR-0008, `08-invoice-upload.mmd`, D-033 to D-035.

## Story 8 — Three cameras, one flight recorder

**Analogy.** A hotel has a power meter, a security camera and a front-desk diary. The meter shows
how much electricity is used. The camera shows the path a guest took. The diary records what was
said. You need all three to answer "why was room 4 slow and who was there?".

**The decision in one sentence:** use OpenTelemetry for traces and metrics, ELK for searchable
logs, and one trace ID across HTTP and Kafka.

**Why.** A metric can tell you the error rate rose. A trace can tell you the payment call was slow.
A log can tell you the exact decline reason. One signal alone leads to guessing.

**What we give up.** Storage, memory and operational work. ELK is heavy. Sampling means some traces
are missing. Logs can leak PII if redaction fails.

**When this hurts.** A learner enables full logging to debug and accidentally records an
authorization header. The redaction test exists because this happens.

**Class question.** Which signal would you check first for a 2-second checkout, and why?

Related: ADR-0009, ADR-0018, `06-observability-tracing.mmd`, D-037 to D-040.

## Story 9 — The building directory and the internal security desk

**Analogy.** A large office has a directory that knows which shops are open and which corridor they
are on. It also has a security desk that says which staff may enter which stockroom. The directory
does not replace the front door.

**The decision in one sentence:** Consul provides health-aware service discovery, non-secret
configuration and call intentions; the ALB remains the north-south front door.

**Why.** Hard-coded hostnames cannot remove an unhealthy instance. Consul gives the course a real
discovery and policy layer without creating a second public ingress.

**What we give up.** Another control plane to secure, back up and upgrade. Mesh sidecars add memory
and latency. Consul on ECS is not the same as Consul on Kubernetes.

**When this hurts.** Consul is down but the services are healthy. New calls cannot discover
targets. The lesson is to test the directory failure, not assume it never fails.

**Class question.** Why does Consul not replace the ALB?

Related: ADR-0015, `09-consul-discovery.mmd`, D-067, D-068.

## Story 10 — The conveyor-belt calculator

**Analogy.** A supermarket does not ask the manager to count every receipt by hand. A conveyor belt
carries receipts past a machine that counts, groups and spots unusual patterns. The machine writes
the daily board; the manager reads the board.

**The decision in one sentence:** Flink owns stateful analytics projections, and `analytics-service`
only reads the resulting models.

**Why.** Counting is easy until you need event time, late arrivals, recovery after a crash and
exactly-once sinks. Flink teaches those properly. Two consumers computing the same number would
create two truths.

**What we give up.** A second runtime, checkpoints, savepoints and a harder local setup. For a
simple counter, Flink is overkill.

**When this hurts.** A job upgrade is incompatible with an old savepoint. The course must practise
savepoint restore and rollback, not just the happy path.

**Class question.** When would a plain consumer be the better engineering choice?

Related: ADR-0016, `05-event-backbone.mmd`, D-069.

## Story 11 — Cook with real food, but use a training kitchen

**Analogy.** A cookery school uses real flour, real heat and real knives. It does not serve a photo
of a cake. It does use a training kitchen and a gas cut-off switch, because letting beginners loose
in a commercial kitchen is unsafe.

**The decision in one sentence:** integration, end-to-end, performance and cloud tests use real
services and a licensed real-world product dataset; synthetic identities and provider sandbox cards
are the only safety exceptions.

**Why.** A stub cannot prove that PostgreSQL locking, Kafka delivery, Consul discovery or AWS IAM
works. Real data exposes messy categories, prices and duplicates that hand-written samples hide.

**What we give up.** Setup time, storage, license review and cloud cost. Some tests cannot use real
customer data, by law and by ethics.

**When this hurts.** A dataset contains unexpected personal data. The answer is to scan, minimise
or reject it, not to pretend it is clean.

**Class question.** Why is a passing unit test with a mocked payment provider not evidence that
checkout works?

Related: ADR-0019, `REAL_DATA_AND_TEST_STRATEGY.md`, D-073.

## Story 12 — One instruction book, two toolboxes

**Analogy.** A furniture kit comes with one instruction book and two toolboxes. One toolbox builds
the main house; the other builds a small practice shed in the garden. If both toolboxes try to build
the same wall, the house falls down.

**The decision in one sentence:** Terraform owns every platform cloud resource in this course run;
the isolated CDK teaching lab is dropped from this run and kept only as an optional appendix.

**Why.** Two tools managing the same resource creates state drift and ambiguous destroy order.
Separate ownership gives clean teardown and honest evidence for each tool.

**What we give up.** Dropping the CDK lab means learners do not practise CDK in this run. If it is
reinstated later it duplicates a VPC, ALB and table, with two pipelines and two residual checks.

**When this hurts.** A learner tries to "fix" the lab by importing a Terraform resource. The
boundary rule and the review checklist exist to stop that.

**Class question.** Why is "both tools can manage it" a dangerous answer?

Related: ADR-0010, `07-aws-deployment.mmd`, D-041, D-072.

## Story 13 — Build the lighthouse on a real shore, then take it down

**Analogy.** A lighthouse school builds a small lighthouse on a real shore, checks that the light
turns, and then removes it before the tide comes back. It does not leave a lighthouse on every
coast and hope the bill is small.

**The decision in one sentence:** local-first development; cloud is a disposable, budgeted,
time-boxed demo with a mandatory residual check.

**Why.** A cloud-first course is expensive and slow. A local-only course cannot teach IAM, managed
networking or real teardown. The split gives both without an open-ended bill.

**What we give up.** Local fidelity differs from cloud. Two lifecycle paths must be tested. Some
features can only be proven in cloud.

**When this hurts.** A destroy leaves an Elastic IP or a snapshot that keeps billing. The residual
check is part of the lesson, not optional cleanup.

**Class question.** Why is "the console shows no running tasks" not proof that the environment is
gone?

Related: ADR-0013, D-056 to D-060.

## Story 14 — Practise the fire drill, not just the fire alarm

**Analogies.** A fire alarm that has never sounded is a decoration. A backup that has never been
restored is a hope. A circuit breaker that has never opened is a guess.

**The decision in one sentence:** every resilience mechanism has a deliberate failure test, and
every SLO is measured before it is claimed.

**Why.** Distributed systems fail in partial, confusing ways. The course must show a timeout, a
duplicate event, a poisoned message, a lost consumer and a failed restore.

**What we give up.** Time, controlled chaos and occasional messy evidence. A test that never fails
may be a test that never runs.

**When this hurts.** The failure test reveals the recovery job is broken. That is a successful
lesson, not a failed demo.

**Class question.** Which failure would you test first, and what would you measure?

Related: ADR-0009, `OBSERVABILITY_AND_RESILIENCE.md`, D-044 to D-047.

## Story 15 — A map needs a legend, not just streets

**Analogy.** A tourist map with every street in one colour is complete and useless. A good map has a
title, a legend, numbered landmarks and a "you are here" story.

**The decision in one sentence:** every course diagram answers one question, uses numbered flows,
high contrast and a companion reading guide with a story and a decision.

**Why.** A diagram that cannot be explained to a student is not finished. Numbered flows connect the
picture to the lesson script and make review possible.

**What we give up.** More diagrams, more files and manual readability review. Rendering is not proof
of clarity.

**When this hurts.** A service changes and the diagram and guide drift apart. They must be updated
in the same change.

**Class question.** Which diagram would you split first because it answers two questions at once?

Related: ADR-0020, `DIAGRAM_GUIDE.md`, `diagrams/`.
