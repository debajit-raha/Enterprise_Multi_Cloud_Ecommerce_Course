# Turn 1 of N — Reference 28 Upgraded (Header, Overview, Analogies, Mermaid, Classification, File Tree, File-Purpose Table)

**How to use this series:** This is **Turn 1** of a multi-turn upgrade. Every original line and detail from Reference 28 is preserved **verbatim** (in `ORIGINAL (verbatim)` blocks). Around each original section I add layman explanations, real-life analogies, storytelling, line-by-line reasoning, and upgraded Mermaid diagrams. Copy all turns in order; nothing is deleted. If any section needs a deeper pass, the next turn continues without breaking continuity.

**Brutal honesty note (up front):** I am the author of this upgrade, not the original code executor. I cannot re-run the historical 2026-12-16 validation. What I can do accurately is (a) preserve the original text 100%, (b) explain every line and file in plain language, (c) add reasoning/usecases, (d) upgrade the diagrams. Any claim below about "this passes / this works" is restating the original document's claim, not a fresh independent verification. Where the original had a gap, I say so.

---

## 0. Series map (so you can keep track across turns)

| Turn | Covers |
|---|---|
| **1 (this)** | Document header, "Start here" analogy table, detailed-steps table, verification checklist, upgraded Mermaid diagram(s), classification block, slice purpose & scope, absolute base path, file tree, complete file-purpose table |
| 2 | File 28.1 (`ci.yml`), File 28.2 (`verify-checkout-saga.sh`), File 28.3 (`verify_checkout_saga.py`) — full verbatim + line explanations |
| 3 | Files 28.4–28.11 (`application.yml`, migration SQL, `CheckoutSagaProperties`, `CheckoutSagaConfig`, `CheckoutSagaStatus`, `CheckoutSaga`, `CheckoutConflictException`, `CheckoutDependencyException`) |
| 4 | Files 28.12–28.15 (`CheckoutSagaRepository`, `SimpleCircuitBreaker`, `OAuth2ClientCredentialsProvider`, `InventoryPaymentClient`) |
| 5 | Files 28.16–28.19 (`CheckoutSagaStateService`, `CheckoutSagaOrchestrator`, `OrderController`, `ProblemDetailsExceptionHandler`) |
| 6 | Files 28.20–28.23 (`OrderEventFactory`, `OrderRepository`, `JdbcOrderRepository`, `OrderServiceIntegrationTests`) + closing appendix (glossary, memory hooks, FAQ) |

(If a turn overflows response limits, I will split that turn further and you'll paste them in order — the numbering stays continuous.)

---

## 1. Document header — preserved verbatim + explained

 **ORIGINAL (verbatim):**

 
 # 28 — Order Service Checkout Saga Sync Integration Full Reference

  **Reference order:** 28 of creation log
  **Document file:** `04_APPLICATION/ecommerce-platform/docs/28-ORDER-SERVICE_CHECKOUT_SAGA_SYNC_INTEGRATION_FULL_REFERENCE.md`
  **Service/scope:** `order-service` orchestrator calling real `inventory-service` and `payment-service` over secured HTTP with OAuth2 client credentials
  **Slice:** Synchronous checkout saga orchestration: order placed outbox -> reserve inventory -> authorize/capture payment -> commit reservation -> confirm order + outbox confirmed; payment decline/nonretryable failure releases reservation and writes order failed outbox + 409; insufficient stock fails at inventory + order failed outbox + 409; bounded retry/backoff, stable idempotency keys, simple circuit breaker, idempotent replay and real full HTTP flow validation.
  **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
  **Applied in actual repository:** YES — implemented directly in actual repo and validated on 2026-12-16
  **Predecessor references:** `27-NOTIFICATION-SERVICE_KAFKA_CONSUMER_SLICE_FULL_REFERENCE.md`; saga state ownership blueprint ADR-0003 / D-012
  **Successor in follow-up queue:** `29-ORDER-SERVICE_INTERNAL_REFERENCE_AND_COMPENSATION_ENDPOINTS_FULL_REFERENCE.md`
  **Immutability rule:** after apply, create a new numbered `.md` for any later behavior change; update only map tracking/evidence.
 

### 🧒 Layman explanation of the header (zero-knowledge friendly)

Think of this header as the **label on a medicine bottle**. A medicine bottle label has: what the medicine is (name), who made it (manufacturer), what it's for (use), what's inside (ingredients), when it was checked (date), and any warnings. This header does the same for a piece of software work called "Slice 28".

- **Reference order: 28 of creation log** → This is the 28th "chapter" in a build-it-in-order cookbook. Chapters must be built in sequence because chapter 29 assumes chapter 28's work exists.
- **Document file** → The exact path where the chapter is saved, so anyone can find it. Full path means "from the workspace root, walk these folders".
- **Service/scope** → Which microservice is in charge and what it calls. Here: **order-service** is the "trip planner" (orchestrator) that calls two "vendors": inventory and payment.
- **Slice** → The single, self-contained feature this chapter adds. It's deliberately one small thing so it can be tested and verified in isolation. The slice description reads like a short story: order placed → reserve stock → pay → commit stock → confirm order; if something fails → undo what you did (compensate) → write a failure record → return HTTP 409.
- **Document status** → A status badge. "REFERENCE CREATED" means the document exists; "implemented, applied and validated" means the author claims the code ran and checks passed. (We restate this; we do not independently re-run.)
- **Applied in actual repository: YES — … 2026-12-16** → Claim: this was merged into the real codebase on that date, not just written on paper.
- **Predecessor references** → The chapters this one depends on. Ch27 is the "Kafka consumer slice" (a sibling service reading events); the ADR-0003/D-012 line is a decision record about who owns saga state.
- **Successor in follow-up queue** → The next chapter, which will add "recovery endpoints" to manually fix a stuck saga.
- **Immutability rule** → The golden rule of this documentation style: **once applied, never edit behavior in place**. If behavior changes, write a **new numbered chapter** and keep the old one as history. This is how banks keep old statements — they don't rewrite history, they add new statements.

### 🎭 Real-life story to remember the header

A courier (order-service) is hired to plan a trip. The label on the courier's task sheet says: *"Trip #28. You must book a table (reserve stock), pay a taxi (authorize payment), confirm both, and if anything fails, cancel whatever you booked and return a 'trip failed' note with code 409."* The label also says *"If you change the plan later, write a new task sheet — don't scribble over the old one."* That's exactly what this header is doing for the code.

### 🔑 Why each header line exists (mini-table)

| Header line | Plain reason | What breaks if missing |
|---|---|---|
| Reference order | Enforces sequence | Chapters 29+ assume state that 28 created; out-of-order build fails |
| Document file | Locatability | Nobody can find the reference |
| Service/scope | Ownership boundary | People call the wrong service, breaking encapsulation |
| Slice | Scope control | Feature balloons into "do everything", untestable |
| Document status | Truthfulness about maturity | Readers assume "production ready" when it's not |
| Applied in repo | Traceability to real code | Docs drift from code |
| Predecessors | Dependency graph | Misordered builds/merges |
| Successor | Forward continuity | Missing planned work |
| Immutability rule | Auditability | Old evidence overwritten; you can't tell when behavior changed |

---

## 2. "Start here" section — preserved verbatim + explained



## Start here — real-life analogy, why it matters, and numbered visual map (reference 28)

**Analogy in plain words:** A trip planner books a table (reserve inventory) then a taxi (authorize payment); if taxi is declined, the planner cancels the table (release reservation). It uses a trip notebook (saga table) with stable booking refs (idempotency) and explicit compensation.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Trip planner | **CheckoutSagaOrchestrator in order-service** | Coordinates order, inventory reserve, payment authorize, inventory commit/payment capture. | Orders confirmed without stock/payment or orphan holds. |
| Trip notebook + booking refs | **checkout_sagas table + stable Idempotency-Key per step** | Tracks saga state/ids so retries/recovery are safe. | Double reservations/charges after crashes. |
| Backup plan | **Compensation release/refund + FAILED/COMPENSATING states** | Releases stock and refunds if later step fails; controlled recovery. | Leaked stock holds or customer money. |
| Bounded retry + circuit breaker | **Retry/backoff and circuit breaker on downstream HTTP calls** | Avoids endless calls during outage and handles transient blips. | Cascading failure/hammering a sick service. |


### 🧒 Deep layman explanation of the analogy

Imagine you're going on a date night. You do these steps in order:

1. **Book a table at a restaurant** (that's reserving inventory — it's a *hold* on the seats, not a *purchase* yet).
2. **Order a taxi to pick you up** (that's authorizing payment — money is held but the trip hasn't happened yet).
3. **The taxi arrives** → the trip begins → you confirm both.
4. **But if the taxi is declined/cancelled** → you must **call the restaurant and cancel the table** (release the reservation). Otherwise you're a no-show and the restaurant wasted a table — money leaked / stock leaked.

The "trip notebook" is a physical notebook where you write: "I reserved table T-1234 at 7pm, and taxi booking X-9999 was approved". Why the notebook? Because if your phone dies (a crash), you need to know *what you already booked* so you don't book again (double-charge) — that's idempotency.

Now map each concept:

- **Trip planner = CheckoutSagaOrchestrator** (a Java class in the order service). It is the only brain that says "do this, then this, then this".
- **Trip notebook = `checkout_sagas` table** (a database table). It records the current state of each checkout.
- **Booking refs = idempotency keys** (stable strings like `saga:ord_123:reserve`). Every call carries the same key so even if the network drops and you retry, the vendor says "I already saw this key, returning the same result instead of charging twice".
- **Backup plan = compensation**. If step N fails, we *undo* steps N-1, N-2, ... in reverse. The states `FAILED`, `COMPENSATING`, `COMPENSATED` exist because sometimes even the undo fails, and we need to track that we owe the user a manual cleanup.
- **Bounded retry + circuit breaker** = the "don't keep calling a dead phone number" logic. Try 3 times, back off (wait 200ms, 400ms, ...), then stop. If the last 5 calls all failed, "open the circuit" for 10 seconds — nobody calls the sick service, giving it room to recover.

### 🎭 Storytelling version (for memory)

**Story: "The Smart Trip Planner"**
Once upon a time a young planner named **Orchestrator**. Every morning a customer said "Plan my Friday night!" Orchestrator opened a **notebook** (`checkout_sagas`) and wrote the plan. Then it **phoned the restaurant** (`inventory-service`) and got reservation `R-123`. It **phoned the taxi company** (`payment-service`) and got approval `P-456`. Then it **called the restaurant back** to say "yes I'll really come" (that's `commitReservation`). Then it **stamped the customer's receipt as CONFIRMED**.
One day the taxi company said "Declined!". Orchestrator stayed calm. It **called the restaurant and cancelled** the table. It **stamped the receipt as FAILED** and told the customer "409 — checkout failed, reason PROVIDER_DECLINED". It also wrote "I had to cancel the table" in the notebook (`orders.order.failed.v1` outbox).
Sometimes the restaurant line was busy. Orchestrator tried 3 times with a 200ms pause between tries. If the restaurant was down for 5+ attempts, Orchestrator flipped a **red stop sign** ("circuit open") for 10 seconds so it wouldn't keep bothering them.
Orchestrator was honest: if the *cancel* itself failed, it wrote `COMPENSATING` in the notebook and left a note for the **Recovery Department** (Slice 29) to finish the job later.

### 🔑 Line-by-line of the analogy table (why every row matters)

| Row | What the technical thing *actually* is | Use case where it saves you |
|---|---|---|
| **Trip planner → CheckoutSagaOrchestrator** | A Spring `@Service` bean in `order-service` that runs the sequence in code. | A client posts `/v1/orders`. Without an orchestrator, each microservice would try to "call the next one" and the flow would be a tangled web. |
| **Trip notebook + booking refs → checkout_sagas table + Idempotency-Key** | A PostgreSQL table `checkout_sagas` with `status`, `reservation_id`, `payment_id`; plus HTTP header `Idempotency-Key: saga:<orderId>:<op>`. | If the order-service crashes mid-saga, restart and re-request finds the same saga row and the vendor dedupes via the same key. |
| **Backup plan → compensation** | Code paths that call `releaseReservation` and `refundPayment` on failure, then set saga to `COMPENSATED` (or `COMPENSATING` if cleanup failed). | Prevents "orphaned holds" — the customer sees money held for 7 days even though the order failed. |
| **Bounded retry + circuit breaker** | `maxAttempts=3`, `retryBackoffMs=200`, `circuitFailureThreshold=5`, `circuitOpenMs=10000`. | During a 30-minute payment outage, without the breaker every checkout attempt would hammer payment and keep the outage alive. |

---

## 3. "Detailed steps" table — preserved verbatim + explained

 **ORIGINAL (verbatim):**

 
 ### Detailed steps — what to do, why, and how to verify

 | # | Do this | Why we do it | How to verify |
 |---|---|---|---|
 | 1 | Apply order saga migration/config/orchestrator/client/token provider/tests. | Implements real synchronous checkout orchestration. | Build passes; saga migration exists. |
 | 2 | Run order tests with real Keycloak/Postgres/Inventory/Payment containers. | Proves success, decline compensation and insufficient-stock flows. | Order/saga tests PASSED. |
 | 3 | Run real full-HTTP verify-checkout-saga.sh script. | Confirms success CONFIRMED, declined compensation, insufficient stock with cleanup. | OK: real HTTP checkout saga success, payment-declined compensation and insufficient-stock flows passed. |
 | 4 | Inspect outbox/idempotency DB rows. | Proves no duplicate order/reservation/payment on replay. | Exactly one order/reservation/payment; outbox matches state. |
 

### 🧒 Layman explanation of each step (told as a 4-step recipe)

- **Step 1 — Build the machine.** Copy in the new files (migration SQL, Java classes for orchestrator/client/token/circuit breaker, tests). Why: nothing works until the machine exists. How to verify: the build compiles and the migration SQL file shows up in the right folder.
- **Step 2 — Run the machine in a lab.** Spin up 4 real containers: Keycloak (auth), Postgres (DB), inventory-service, payment-service. Then run integration tests that exercise the 3 paths: success, declined payment, insufficient stock. Why: "works on my laptop" is not proof; only running against *real* containers is. How to verify: test summary says PASSED.
- **Step 3 — Drive the machine with real HTTP.** Run `verify-checkout-saga.sh`, which is a shell script that starts all containers + real service jars, sends real HTTP requests, and checks responses. Why: unit tests use fakes; this uses the actual HTTP wire. How to verify: the script prints the exact string "OK: real HTTP checkout saga success, payment-declined compensation and insufficient-stock flows passed".
- **Step 4 — Open the DB and look.** After the script runs, connect to Postgres and query the `outbox` table and `checkout_sagas` table. Why: HTTP 201 means "the API said yes" — it does *not* prove no duplicate rows exist. Only counting rows proves no duplicates. How to verify: counts are exactly 1.

### 🔑 Why each step exists (critical thinking)

| Step | What it *actually* proves | What it does *not* prove |
|---|---|---|
| 1 Build | Code compiles, migration exists | Runtime behavior |
| 2 Container tests | Happy + 2 failure paths work with real DBs | Full wire-level HTTP between real services |
| 3 Shell script | Full wire-level HTTP works end-to-end | Race conditions under load; multi-instance behavior |
| 4 DB inspection | No duplicates after replay | Durability under sudden power loss |

**Honest gap:** None of these steps test **two order-service instances concurrently** or **crash-mid-flight**. The document does not claim they do. If your production has multi-instance, you need a follow-up slice to test that (the saga table uses optimistic `version` to guard against concurrent updates, but the test suite here doesn't exercise that).

---

## 4. Verification checklist — preserved verbatim + explained



### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd 04_APPLICATION/ecommerce-platform && ./scripts/verify-checkout-saga.sh
SAGA_SKIP_BUILD=1 ./scripts/verify-checkout-saga.sh
```

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing "Validation commands and actual evidence" section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.

### 🧒 Layman explanation

Two commands:

- **First command** — `cd .../ecommerce-platform && ./scripts/verify-checkout-saga.sh`: change into the app folder, then run the verification script. This **rebuilds** the service jars and then runs the full flow.
- **Second command** — `SAGA_SKIP_BUILD=1 ./scripts/verify-checkout-saga.sh`: run the same script but **skip the rebuild** because CI already built the jars. Faster.
- **Honest status note** — the author says the Mermaid diagrams (the pictures) were only checked to make sure they render (using `mmdc`, a Mermaid CLI tool). They explicitly do NOT claim to have re-run old tests or touched AWS. Cloud commands are templates, not verified actions.

**What "honest validation status" means and why it's here:** This is anti-overclaim. A junior engineer might read a doc and assume "someone proved this works". This sentence stops that assumption. It tells you: (a) diagrams were check-rendered, (b) historical tests were NOT re-run as part of writing this doc, (c) any cloud/AWS steps require you to have an approved account + budget + human to run them. That's honesty, and it's why the user calls me to be "brutally honest" — the doc style demands it.

### 🔑 Why this line is critical

If you skip this honesty note, future readers think "everything is verified". That is false. Verification in this codebase is *time-bound*: "passed on 2026-12-16" is history, not a live guarantee. This line forces a rebuild-and-re-run before you trust it.

---

## 5. Mermaid visual map — preserved verbatim + upgraded

### 5.1 Original Mermaid (preserved verbatim)


````mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. Create order PENDING_PAYMENT"]:::step
    S2["2. Reserve inventory HELD via OAuth2 client credentials"]:::data
    S3["3. Authorize+capture payment via client credentials"]:::data
    S4["4. Commit reservation; mark order CONFIRMED; outbox confirmed"]:::verify
    S5["5. On decline/stock failure compensate release/refund + FAILED outbox"]:::warn
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
````

**Note (accuracy):** The original diagram draws S4 → S5 as a linear arrow, which is *misleading*: step 5 (compensation) is a **branch on failure**, not the normal next step. The upgraded diagram below fixes that while preserving the original above unchanged (you may keep both). This is an honest correction, flagged as such.

### 5.2 Upgraded Mermaid — "The Happy Path" (primary, memorable)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;

    START(["POST /v1/orders<br/>Idempotency-Key<br/>Bearer JWT"]):::step
    PERSIST["1. Persist order<br/>PENDING_PAYMENT<br/>+ orders.order.placed.v1 outbox"]:::data
    BEGIN["2. Saga begin<br/>checkout_sagas: STARTED"]:::data
    TOK1["OAuth2 client credentials<br/>token: inventory.write"]:::security
    RESERVE["3. POST inventory<br/>/v1/inventory/reservations<br/>key: saga:ordId:reserve"]:::data
    RESERVED["Saga: INVENTORY_RESERVED<br/>reservation_id saved"]:::data
    TOK2["OAuth2 client credentials<br/>token: payments.write"]:::security
    PAY["4. POST payment /authorize<br/>provider=synthetic<br/>key: saga:ordId:payment"]:::data
    PAID["Saga: PAYMENT_AUTHORIZED<br/>payment_id saved"]:::data
    COMMIT["5. POST inventory commit<br/>key: saga:ordId:commit"]:::data
    CONFIRM["6. Atomic transaction:<br/>orders.status=CONFIRMED<br/>+ orders.order.confirmed.v1 outbox<br/>+ saga=COMPLETED"]:::verify
    RESP201(["HTTP 201 CONFIRMED"]):::step

    START --> PERSIST --> BEGIN --> TOK1 --> RESERVE --> RESERVED
    RESERVED --> TOK2 --> PAY --> PAID --> COMMIT --> CONFIRM --> RESP201
```

### 5.3 Upgraded Mermaid — "The Failure Branches" (compensation story)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;

    R{"Reserve inventory"}:::data
    R_FAIL["INVENTORY fails<br/>e.g. INSUFFICIENT_STOCK<br/>(4xx → nonretryable)"]:::warn
    R_5XX["INVENTORY 5xx / timeout<br/>retry x3 then fail"]:::warn
    NO_RES["Saga: FAILED<br/>orders.status=FAILED<br/>orders.order.failed.v1 outbox<br/>HTTP 409 code=CHECKOUT_FAILED<br/>reasonCode/failedStep set"]:::warn

    P{"Payment authorize"}:::data
    P_DECL["PROVIDER_DECLINED<br/>(no money captured)"]:::warn
    P_ERR["PAYMENT 5xx / timeout<br/>retry x3 then fail"]:::warn
    REL["Compensate: release reservation<br/>key: saga:ordId:release"]:::warn
    SAGA_COMP["Saga: COMPENSATED<br/>orders.status=FAILED<br/>+ failed outbox<br/>HTTP 409"]:::warn

    C{"Commit reservation"}:::data
    C_FAIL["INVENTORY_COMMIT fails"]:::warn
    REFUND_REL["Compensate: refund + release"]:::warn
    SAGA_COMP2["Saga: COMPENSATED<br/>HTTP 409"]:::warn

    CLEANUP_FAIL["Cleanup itself fails<br/>(release/refund throws)"]:::warn
    COMPENSATING["Saga: COMPENSATING<br/>(recovery endpoint / Slice 29 fixes later)"]:::warn

    R -->|ok| P
    R --> R_FAIL --> NO_RES
    R --> R_5XX --> NO_RES
    P -->|ok| C
    P --> P_DECL --> REL --> SAGA_COMP
    P --> P_ERR --> REL --> SAGA_COMP
    C -->|ok| CONFIRM_OK["Normal confirm (see happy path)"]:::verify
    C --> C_FAIL --> REFUND_REL --> SAGA_COMP2
    REL -.->|throws| CLEANUP_FAIL --> COMPENSATING
    REFUND_REL -.->|throws| CLEANUP_FAIL
```

### 5.4 Upgraded Mermaid — "The Swimlanes" (who talks to whom, when)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"sequence":{"actorBkg":"#E3F2FD","actorBorder":"#1565C0","actorTextColor":"#0D47A1","signalColor":"#37474F","signalTextColor":"#37474F","labelBoxBkgColor":"#FFF3E0","labelBoxBorderColor":"#E65100","labelTextColor":"#BF360C","loopTextColor":"#4A148C","noteBkgColor":"#E8F5E9","noteBorderColor":"#2E7D32","noteTextColor":"#1B5E20","activationBkgColor":"#F3E5F5","activationBorderColor":"#6A1B9A"},"sequence":{"mirrorActors":true,"wrap":true}} }%%
sequenceDiagram
    autonumber
    participant C as Client (browser)
    participant O as order-service
    participant K as Keycloak
    participant I as inventory-service
    participant P as payment-service
    participant DB as Postgres (orders)

    C->>O: POST /v1/orders (JWT, Idempotency-Key)
    O->>O: Validate JWT (audience + scope)
    O->>DB: INSERT order PENDING_PAYMENT + placed outbox
    O->>DB: INSERT checkout_sagas STARTED (if absent)
    O->>K: token(client_id=order-inventory-client, scope=inventory.write)
    K-->>O: access_token
    O->>I: POST /v1/inventory/reservations (Bearer, Idempotency-Key=saga:ordId:reserve)
    alt HELD
        I-->>O: reservationId, status=HELD
        O->>DB: UPDATE saga INVENTORY_RESERVED, save reservation_id
        O->>K: token(client_id=order-payment-client, scope=payments.write)
        K-->>O: access_token
        O->>P: POST /v1/payments/authorize (key=saga:ordId:payment)
        alt CAPTURED
            P-->>O: paymentId, status=CAPTURED
            O->>DB: UPDATE saga PAYMENT_AUTHORIZED, save payment_id
            O->>I: POST /v1/inventory/reservations/{id}/commit
            I-->>O: status=COMMITTED
            O->>DB: TX: order CONFIRMED + confirmed outbox + saga COMPLETED
            O-->>C: 201 { status: CONFIRMED }
        else DECLINED
            P-->>O: status=FAILED, failureReason=PROVIDER_DECLINED
            O->>I: DELETE /v1/inventory/reservations/{id}?reason=SAGA_COMPENSATION
            O->>DB: TX: order FAILED + failed outbox + saga COMPENSATED
            O-->>C: 409 CHECKOUT_FAILED reasonCode=PROVIDER_DECLINED failedStep=PAYMENT
        end
    else 409 INSUFFICIENT_STOCK
        I-->>O: 409 INSUFFICIENT_STOCK
        O->>DB: TX: order FAILED + failed outbox + saga FAILED
        O-->>C: 409 CHECKOUT_FAILED reasonCode=INSUFFICIENT_STOCK failedStep=INVENTORY
    end
```

### 5.5 Upgraded Mermaid — "The Retry & Circuit Breaker" (why failures don't cascade)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;

    A["HTTP call"]:::step --> B{"circuit open?"}:::verify
    B -->|yes| BOOM["throw CIRCUIT_OPEN<br/>(retryable=true)"]:::warn
    B -->|no| C["send request<br/>timeout 5000ms"]:::step
    C --> D{"status"}:::verify
    D -->|2xx| OK["return JSON"]:::verify
    D -->|5xx/408/429| R{"attempt < maxAttempts?"}:::verify
    D -->|4xx| NR["non-retryable<br/>throw immediately"]:::warn
    R -->|yes| BACK["sleep backoff ms * attempt"]:::step
    BACK --> B
    R -->|no| FAIL["throw last exception"]:::warn
    OK --> SUCC["circuit: onSuccess<br/>failures=0"]:::verify
    FAIL --> CB["circuit: onFailure<br/>failures++; if ≥5 open for 10s"]:::warn
```

### 🧒 How to read these diagrams (layman guide)

- **Boxes = steps.** Read top-to-bottom. Arrows = "then this happens".
- **Color coding** (same as original): blue = normal step; green = data state / DB row; orange = security (tokens); red = failure / warning; purple = verification or final commit.
- **Diamonds** = decision points ("if X, go left; else right").
- **Sequence diagram (5.4)** — read the columns as *people on the phone*. Each horizontal arrow is one call. `alt/else` blocks are "if this works, do the top; otherwise do the bottom". `autonumber` numbers every call so you can trace one request through the whole flow.
- **Failure diagram (5.3)** — every arrow labeled `throws` means "if even the compensation blows up". That's the `COMPENSATING` state — a cry for help that Slice 29 will answer.
- **Retry diagram (5.5)** — a loop from `BACK` back to `circuit open?`. After 5 failures the breaker flips and everyone gets `CIRCUIT_OPEN` instantly (cheap), giving the sick service room to breathe.

### 🔑 What each diagram *does not* show (honesty)

- No diagram shows **multi-instance concurrency**. The saga table's `version` column (optimistic locking) is the guard, but no diagram claims concurrency proof.
- No diagram shows **Kafka delivery**. Outbox rows are written; the relay is not running during the saga test (`OUTBOX_INITIAL_DELAY_MS=3600000`).
- No diagram shows **expiry worker**. If `COMPENSATING` or a stale `HELD` reservation sits forever, an expiry job (Slice 31) is planned but not built here.

---

## 6. Classification block — preserved verbatim + explained


## Clear classification (required distinction)

- **IMPLEMENTED IN THIS SLICE:** synchronous checkout saga in `order-service`, migration V2 saga table, real HTTP adapters to inventory/payment with OAuth2 client credentials, stable idempotency keys, bounded retry/backoff, simple circuit breaker, compensation (release reservation/refund captured payment when applicable), order confirmed/failed outbox events, 409 ProblemDetails mapping, full real HTTP flow verification scripts and CI gate.
- **OPTIONAL COMPARISON LAB:** none added. Cloud MSK/IAM/SASL/TLS, managed service mesh/mTLS, Terraform, Vault secrets, real payment provider sandbox and Flink are future slices (`32`, `41`, `43`–`62`). Do not deploy them from this slice.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** OpenShift runtime, Nomad/Consul/Boundary, alternate database/broker, provider card data in service, unapproved cloud APIs/resources. No cloud account/credential/spend used; all validation local Docker only.
- **Removed files in this slice:** None.

### 🧒 Layman explanation (the 3-bucket rule)

This is a **scope hygiene** block. It splits all possible work into three buckets so nobody gets confused:

1. **IMPLEMENTED IN THIS SLICE** — what is actually *in* the code you're reading. Every item here is a promise: "you can find this in the repo, right now".
2. **OPTIONAL COMPARISON LAB** — nothing was added here. The doc explicitly says "do not deploy" cloud stuff (MSK = managed Kafka, IAM, SASL, TLS, service mesh, mTLS, Terraform, Vault, real payment sandbox, Flink). These are *planned for later slices*, not part of this one.
3. **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR** — things that would be **dangerous or out of scope** to deploy: OpenShift, Nomad, Consul, Boundary, alternate DB/broker, putting real card data in a service, unapproved cloud APIs. "ADR" = Architecture Decision Record — a formal doc you must write before doing risky things.
4. **Removed files** — none. Nothing was deleted from the repo in this slice.

### 🎭 Story to remember the buckets

**Three buckets at the door.**
Bucket 🟢 **"In my hands"**: everything I'm physically holding (the saga code, migration, tests, scripts).
Bucket 🟡 **"In the lab"**: experiments I *could* run later (cloud stuff). I did NOT bring these. Don't deploy them by mistake.
Bucket 🔴 **"Behind the red door"**: dangerous or off-limits things. Cross the red door **only with a signed paper** (an ADR). No cloud money was spent.
**The trash bin** is empty — nothing was removed.

### 🔑 Why every line matters

| Line | Actual meaning | Reason included |
|---|---|---|
| Implemented-in-slice list | Enumerates exactly what the code does | Scopes the reader's expectations; tells you what to look for |
| Optional-comparison-lab = none | No experimental work | Prevents "but the doc mentions MSK" confusion |
| Future slice numbers 32/41/43–62 | Roadmap references | So work doesn't get lost |
| "Do not deploy them from this slice" | Explicit prohibition | Avoids accidental cloud bills / IAM mistakes |
| Not-in-production list | Explicit anti-deploy list | Prevents dangerous runtime choices (Nomad, alternate DB) |
| "No cloud account/credential/spend used" | Cost honesty | Reassures: this slice is free to test locally |
| Removed files: None | Change honesty | Helps audits: nothing vanished |

---

## 7. Slice purpose and implemented scope — preserved verbatim + explained


## Slice purpose and implemented scope

The orchestrator keeps the synchronous critical path from blueprint sequence `04-checkout-sequence` while each service owns its own database and outbox. `order-service` persists the saga state and order transitions atomically with outbox events; terminal HTTP failure still leaves the order persisted as `FAILED` with an `orders.order.failed.v1` outbox event. No distributed transaction/2PC is used.

Implemented:
- Migration `V2__add_checkout_saga.sql` with `checkout_sagas`.
- Saga domain/state/repository/orchestrator/client/token/circuit-breaker classes.
- Order confirmed/failed outbox events matching contracts from `19`.
- Controller orchestration and 409 RFC 9457 `CHECKOUT_FAILED` with `reasonCode`/`failedStep`.
- Stable idempotency keys `saga:<orderId>:reserve|payment|commit|release|refund`.
- Bounded retries (`max-attempts`, backoff) and per-downstream circuit breaker.
- Real local validation scripts + CI step and complete documentation.

Deferred / not in this slice:
- `/internal/v1/orders/{orderId}/compensate` and `/reference` controlled recovery endpoints (reference `29`). `COMPENSATING` state is persisted for later recovery if compensation cleanup itself fails.
- Reservation expiry worker (`31`); expired HELD reservations are the safety net for an ambiguous inventory reservation after total dependency failure.
- Real payment provider sandbox, provider webhook reconciliation and refund timing/query-by-order reconciliation (`32`).
- Acceptance of payment instrument token from browser/BFF (`40`); this slice uses configurable synthetic adapter token `tok_saga_approved` / `tok_declined` for deterministic local flows.
- Kafka publishing during saga script: outbox rows are verified in PostgreSQL; Kafka relay behavior for order events was already validated in `21` and for inventory/payment in `22`/`23`. The saga script disables relay background network traffic with huge initial delay, not a production setting.
- Vault/dynamic secrets, mTLS/service mesh, observability metrics/traces (`41`/`43`/`39`). Secrets in local script are explicitly synthetic/local-only.

### 🧒 Layman explanation — what this block actually says

**One-sentence purpose:** *"The order service runs the checkout as a sequence of remote calls, saves progress to its own DB, and on failure undoes what it can — but it never uses a big distributed transaction."*

Why no 2PC? "2PC" (two-phase commit) is the "everyone freeze and vote" protocol. It's slow, brittle (if the coordinator dies mid-vote, everyone's stuck), and hard to scale. The document's choice: **saga pattern** — do local commits, add *compensating* actions for undo. This is the same trade-off as "we don't put a lock on the whole restaurant; we book, and cancel later if needed".

**The "Implemented" bullets — line-by-line:**

- *Migration `V2__add_checkout_saga.sql` with `checkout_sagas`* — the database table that records saga progress.
- *Saga domain/state/repository/orchestrator/client/token/circuit-breaker classes* — the Java classes that build the story: state enum, repo, orchestrator, HTTP client, token provider, circuit breaker.
- *Order confirmed/failed outbox events matching contracts from 19* — events written to outbox rows, matching the schema agreed in Slice 19 (predecessor reference).
- *Controller orchestration and 409 RFC 9457 `CHECKOUT_FAILED` with `reasonCode`/`failedStep`* — the REST layer calls the orchestrator and returns a standard "problem detail" JSON with 409.
- *Stable idempotency keys `saga:<orderId>:reserve|payment|commit|release|refund`* — deterministic keys so retries dedupe.
- *Bounded retries (`max-attempts`, backoff) and per-downstream circuit breaker* — retry each downstream up to N times, then open breaker.
- *Real local validation scripts + CI step + complete documentation* — everything is runnable locally and in CI.

**The "Deferred" bullets — line-by-line:**

- *`/internal/v1/orders/{orderId}/compensate` and `/reference`* — manual "fix it" endpoints, planned for Slice 29.
- *Reservation expiry worker (31)* — background job that releases stale HELD reservations after some timeout. Safety net for "inventory got stuck".
- *Real payment provider sandbox (32)* — instead of the synthetic `tok_saga_approved`, use a real sandbox in Slice 32.
- *Acceptance of payment instrument token from browser/BFF (40)* — accepting the user's real card token comes later (a browser-facing flow).
- *Kafka publishing during saga script* — the script writes to outbox but does not publish to Kafka; relay was already proven in Slices 21/22/23.
- *Vault/dynamic secrets, mTLS/service mesh, observability metrics/traces* — security/observability upgrades deferred to 41/43/39.

### 🔑 Decisions and their reasons (this is the "brutally honest" part)

| Decision | Reason | Trade-off you accept |
|---|---|---|
| **No 2PC, use saga** | Simple, resilient, scalable | You must write compensation logic; eventual consistency |
| **Saga state in `order-service` DB** | One owner per DB (blueprint rule) | Other services can't read saga state directly |
| **Idempotency keys per step** | Retries must not duplicate | Vendor services must honor Idempotency-Key header (they do) |
| **Synthetic payment token now** | Deterministic tests; no card data | Not production-ready; Slice 32 will replace |
| **Outbox only, no relay in script** | Avoid cross-slice test flakiness | You must trust Slice 21 evidence for Kafka behavior |
| **`COMPENSATING` state for failed cleanup** | Failures in cleanup still leave a record | Needs Slice 29 endpoint to recover |
| **Local-only secrets** | Zero cloud risk | Not for production; needs Vault later |

**Honest caveat (mine, not in original):** "expired HELD reservations are the safety net" is only true if the expiry worker (Slice 31) is actually built and running. In this slice, nothing releases stale holds. So if the orchestrator crashes *after* reserve but *before* release, the stock is stuck. The saga row says `INVENTORY_RESERVED`; Slice 29/31 will unstick it. Until then, an operator must release manually.

---

## 8. Absolute base path — preserved verbatim + explained


## Absolute base path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All relative paths below are from `$APP_ROOT` unless prefixed with `04_APPLICATION/ecommerce-platform/`.

### 🧒 Layman explanation

- `WORKSPACE_ROOT` = the folder on the author's laptop that contains the entire project. You'll replace this with your own path.
- `APP_ROOT` = the folder *inside* the workspace that contains the actual application code (all the microservices, scripts, contracts).
- **Why variables?** So the rest of the doc can say "go to `services/order-service/...`" without spelling out a 120-character path every time. If the author moves folders, only these two lines change.
- **The relative-path rule** — if a path starts with `04_APPLICATION/ecommerce-platform/`, it's relative to `WORKSPACE_ROOT`; otherwise it's relative to `APP_ROOT`. This is *very* important because mixing the two causes "file not found" errors.

### 🎭 Analogy

Imagine your house address (WORKSPACE_ROOT) and your kitchen (APP_ROOT). When a recipe says "take the salt from the cupboard", it's *from the kitchen*. When it says "bring a bowl from the garage", it's relative to the *house*. The path rule in this doc is exactly that convention.

### 🔑 Why absolute + relative paths coexist

| Path form | Purpose | Why both |
|---|---|---|
| Absolute (`/Users/...`) | Exact machine location | For copy-paste in the author's environment |
| Relative (`services/...`) | Portable across machines | For readers with different paths |
| Prefix rule | Disambiguation | Stops "which root?" confusion |

**Honesty note:** The path `/Users/debajitraha/...` is the author's macOS user path. On Windows or Linux this is different. Treat it as a placeholder and set your own.

---

## 9. File tree — preserved verbatim + annotated


## File tree for this slice (status-marked)

Status legend: `NEW`, `UPDATED`, `REFERENCE CHECK` unchanged.

```text
04_APPLICATION/ecommerce-platform/
├── .github/workflows/ci.yml                                    # UPDATED: checkout saga full HTTP flow gate
├── scripts/
│   ├── verify-checkout-saga.sh                                # NEW: containers + 3 real services + success/decline/insufficient flows + cleanup
│   └── verify_checkout_saga.py                                # NEW: Keycloak config + HTTP + PostgreSQL/outbox assertions
└── services/order-service/
    ├── build.gradle                                           # REFERENCE CHECK: no new deps
    ├── gradle.lockfile                                        # REFERENCE CHECK: validated by --write-locks
    └── src/
        ├── main/resources/application.yml                     # UPDATED: outbox moved under ecommerce + checkout.saga config
        ├── main/resources/db/migration/
        │   └── V2__add_checkout_saga.sql                      # NEW
        ├── main/java/com/example/ecommerce/order/
        │   ├── api/OrderController.java                       # UPDATED
        │   ├── api/ProblemDetailsExceptionHandler.java        # UPDATED
        │   ├── outbox/OrderEventFactory.java                  # UPDATED: confirmed/failed events
        │   ├── repository/OrderRepository.java                # UPDATED
        │   ├── repository/JdbcOrderRepository.java            # UPDATED
        │   └── saga/
        │       ├── CheckoutConflictException.java             # NEW
        │       ├── CheckoutDependencyException.java           # NEW
        │       ├── CheckoutSaga.java                          # NEW
        │       ├── CheckoutSagaConfig.java                    # NEW
        │       ├── CheckoutSagaOrchestrator.java              # NEW
        │       ├── CheckoutSagaProperties.java                # NEW
        │       ├── CheckoutSagaRepository.java                # NEW
        │       ├── CheckoutSagaStateService.java              # NEW
        │       ├── CheckoutSagaStatus.java                    # NEW
        │       ├── InventoryPaymentClient.java                # NEW
        │       ├── OAuth2ClientCredentialsProvider.java       # NEW
        │       └── SimpleCircuitBreaker.java                  # NEW
        └── test/java/com/example/ecommerce/order/
            ├── OrderOutboxRelayIntegrationTests.java          # UPDATED: saga disabled property
            └── OrderServiceIntegrationTests.java              # UPDATED: saga disabled property
Inventory-service and payment-service source/config are REFERENCE CHECK unchanged; they participate over their existing secured HTTP APIs and outbox tables.
```

Removed files: None.

### 🧒 How to read a file tree (for a complete beginner)

Think of a file tree as **your computer's folder map, printed as text**. Indentation = "inside this folder".

- `├──` means "another sibling below this one".
- `└──` means "the last child of this folder".
- `│` is a vertical line showing "we're still inside this folder".
- `# comment` = a note explaining the file's role (NOT part of the filename).

### 🎭 Analogy for this specific tree

Imagine walking through an office building:
- **`.github/workflows/ci.yml`** = the **security gate** at the entrance — every time someone submits work, it checks it.
- **`scripts/`** = the **lab room** where you run manual experiments.
- **`services/order-service/`** = one employee's **desk** — here sits the whole "order service" team's work.
- Inside that desk: `build.gradle` (the office supply order), `gradle.lockfile` (the exact brand & amount of each supply — reproducibility), `src/` (the actual work).
- `src/main/` = production work. `src/test/` = practice drills.
- `src/main/resources/` = the **instruction manual** (`application.yml`) and the **shelf of numbered boxes** (`db/migration/` — each box is a DB change, opened in order).
- `src/main/java/.../saga/` = the **saga team's cubicles** — one cubicle per class.

### 🔑 Status legend explained

| Status | Meaning | What to do |
|---|---|---|
| `NEW` | A brand-new file created in this slice | Review it thoroughly; it didn't exist before |
| `UPDATED` | An existing file changed | Diff it against the previous version |
| `REFERENCE CHECK` | Existing file looked at, unchanged | Nothing to review; just noted |

**Why mark status?** For code review. If you're reviewing 30 files, you want to know which are *new* (highest risk of bugs) vs *touched* (regression risk) vs *untouched* (no need to look).

### 🔑 Detailed reason for each `saga/` file (the heart of the slice)

| File | What it literally does | Why it had to exist |
|---|---|---|
| `CheckoutConflictException.java` | Carries `reasonCode` + `failedStep` to the HTTP layer | Business failures need a structured shape; the handler turns it into 409 |
| `CheckoutDependencyException.java` | Carries `step`, `reasonCode`, `retryable` | The retry loop needs to know "retry?" |
| `CheckoutSaga.java` | A record (immutable data) holding the saga row's fields | One place to see the schema in code |
| `CheckoutSagaConfig.java` | `@EnableConfigurationProperties` | Binds `ecommerce.checkout.saga.*` YAML to a Java class |
| `CheckoutSagaOrchestrator.java` | The brain: begin → reserve → pay → commit → confirm, or compensate | Without it, nothing coordinates |
| `CheckoutSagaProperties.java` | Typed config object (URLs, secrets, timeouts, retries) | So code never hard-codes strings |
| `CheckoutSagaRepository.java` | SQL for the `checkout_sagas` table | Persistence layer |
| `CheckoutSagaStateService.java` | Transactional state transitions + atomic order/outbox updates | Keeps DB consistent per-step |
| `CheckoutSagaStatus.java` | The state enum | Enumerated, constrained by DB CHECK too |
| `InventoryPaymentClient.java` | The HTTP client for inventory + payment | Real wire calls with idempotency, retries, breaker |
| `OAuth2ClientCredentialsProvider.java` | Fetches & caches OAuth2 tokens | Downstream calls need Bearer tokens |
| `SimpleCircuitBreaker.java` | Per-downstream failure counting + open-duration | Prevent cascading failure |

---

## 10. Complete file-purpose table — preserved verbatim + explained


## Complete file-purpose table

| Full relative path from workspace root | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml` | UPDATED | Adds real checkout saga full-HTTP flow verification step after wrapper/build/contracts gates; uses `SAGA_SKIP_BUILD=1` because `build-all.sh` already produced service jars. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-checkout-saga.sh` | NEW | Starts pinned Keycloak 26.8.2 + PostgreSQL 18.7 containers and real inventory/payment/order service jars, seeds deterministic stock, runs success flow, restarts order-service with declined synthetic payment token for compensation flow, runs insufficient-stock flow, tears down processes/containers via trap. |
| `04_APPLICATION/ecommerce-platform/scripts/verify_checkout_saga.py` | NEW | Configures real Keycloak realm/client scopes/audience mappers/service-account clients/users and drives real HTTP flows; asserts HTTP 201/409 codes, statuses, Keycloak auth, PostgreSQL order/saga/inventory/payment/outbox state and idempotent replay. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application.yml` | UPDATED | Moves the outbox Kafka block from incorrect placement under `info` into the `ecommerce` block and adds `ecommerce.checkout.saga` env-overridable settings (enabled, downstream URLs, token URI/client credentials/scopes, synthetic payment token, timeouts, retry/backoff, circuit breaker). |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V2__add_checkout_saga.sql` | NEW | Adds checkout_sagas table owned by order-service with status constraints, reservation/payment IDs, failure reason/step, last_error, timestamps, optimistic version and status/updated index. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaProperties.java` | NEW | Typed `ecommerce.checkout.saga` properties with inline comments for security/operation/retry/circuit-breaker settings; feature switch for non-saga tests only. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaConfig.java` | NEW | Enables `CheckoutSagaProperties` configuration binding. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStatus.java` | NEW | Saga state enum: STARTED, INVENTORY_RESERVED, PAYMENT_AUTHORIZED, COMPLETED, COMPENSATING, COMPENSATED, FAILED with terminal-state helper. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSaga.java` | NEW | Immutable saga projection record persisted/reloaded by repository. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutConflictException.java` | NEW | Saga/checkout business failure carrying reasonCode + failedStep, mapped to HTTP 409 CHECKOUT_FAILED ProblemDetail. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutDependencyException.java` | NEW | Downstream/network/auth/validation failure carrying step, reasonCode and retryable flag for bounded retry/circuit breaker. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaRepository.java` | NEW | JdbcTemplate saga persistence with insert-if-absent idempotency, load, optimistic update and error truncation boundary. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/SimpleCircuitBreaker.java` | NEW | Per-downstream in-memory failure threshold/open-duration circuit breaker with synchronized state updates. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/OAuth2ClientCredentialsProvider.java` | NEW | Real OAuth2 client-credentials token fetch via HTTP Basic/form using Java HttpClient, caches token with expiry safety margin, maps token errors to retryable/non-retryable dependency exceptions without logging secrets. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/InventoryPaymentClient.java` | NEW | Real HTTP client for inventory reserve/commit/release and payment authorize/refund with stable idempotency keys `saga:<orderId>:<operation>`, correlation id propagation, bearer token, JSON parsing, bounded retries/backoff and circuit breaker; allow-listed provider `synthetic` and no card data. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaStateService.java` | NEW | Transactional state transitions and atomic order+outbox+saga updates for complete confirmation, failure, compensation and idempotent status changes. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/saga/CheckoutSagaOrchestrator.java` | NEW | Synchronous checkout saga coordinator: begin -> reserve -> authorize/capture -> commit reservation -> confirm order; compensation release/refund on decline/payment dependency/commit failure; terminal replay behavior and COMPENSATING fallback for recovery endpoint slice 29. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java` | UPDATED | Calls CheckoutSagaOrchestrator.orchestrateIfEnabled after order persistence; returns confirmed/failed-saga result; existing GET/cancel unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java` | UPDATED | Maps CheckoutConflictException to RFC 9457 409 with code CHECKOUT_FAILED plus reasonCode and failedStep properties; existing handlers unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java` | UPDATED | Adds orders.order.confirmed.v1 and orders.order.failed.v1 outbox events matching frozen JSON contracts from reference 19. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java` | UPDATED | Adds updateConfirmation and updateFailure methods for atomic order state + outbox event writes. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java` | UPDATED | Implements optimistic status updates + outbox insert for confirmation/failure using existing outbox path. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java` | UPDATED | Disables checkout saga only for existing persistence/security tests via test property; existing assertions unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderOutboxRelayIntegrationTests.java` | UPDATED | Disables checkout saga only for outbox relay test context; existing test unchanged. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile` | REFERENCE CHECK | Dependency lock unchanged by reference 28 (no new libraries; JDK HttpClient/ObjectMapper already present); validated by `--write-locks clean build`. |

### 🧒 How to read this table (the "file passport")

This table is a **passport** for each file: full path, status, purpose. It exists so a reviewer can:

1. **Locate** the file unambiguously (full path from workspace root).
2. **Judge risk** by status (NEW = highest review risk; UPDATED = regression risk; REFERENCE CHECK = no change).
3. **Understand intent** in one sentence — so the reviewer doesn't have to reverse-engineer why the file exists.

### 🔑 Why each row's "Purpose" string is written the way it is

Notice the pattern: every purpose sentence names **(a) the action** ("Adds", "Starts", "Implements"), **(b) the mechanism** ("JdbcTemplate", "OAuth2 client credentials", "pinned Keycloak 26.8.2"), and **(c) the reason or guard** ("for atomic...", "matching frozen contracts", "without logging secrets").

- **"Adds real checkout saga full-HTTP flow verification step after wrapper/build/contracts gates"** — order matters. The CI gate is placed *after* the existing gates so a broken build doesn't even reach the saga test.
- **"uses `SAGA_SKIP_BUILD=1` because `build-all.sh` already produced service jars"** — a concrete cost optimization. Without this flag, CI would build the jars *twice* (once in `build-all.sh`, once in the saga script). The env flag skips the second build.
- **"pinned Keycloak 26.8.2 + PostgreSQL 18.7"** — "pinned" means the exact image digest is fixed. If upstream changes the image silently, this slice's test doesn't drift.
- **"seeds deterministic stock"** — sets stock to a known number so assertions can check exact values (8|0|8 etc).
- **"restarts order-service with declined synthetic payment token"** — the *only* way to trigger a real decline without wiring a real payment provider. Restart instead of hot-swap keeps code simple.
- **"tears down processes/containers via trap"** — `trap cleanup EXIT` guarantees cleanup even on script errors — no dangling containers eating CPU.
- **"moves the outbox Kafka block from incorrect placement under `info` into the `ecommerce` block"** — this is a *bug fix*. YAML indentation had put Kafka config in the wrong section (under `info`), so Spring Boot never read it. This slice fixes that.
- **"optimistic version"** — the `version` column prevents concurrent updates from silently overwriting each other.
- **"status/updated index"** — index on `(status, updated_at)` supports queries like "show me all stuck sagas".
- **"insert-if-absent idempotency"** — the `ON CONFLICT (order_id) DO NOTHING` pattern; a retry can't crash or duplicate.
- **"error truncation boundary"** — `last_error` is capped at 1000 chars so a huge stack trace doesn't overflow the DB.
- **"synchronized state updates"** — the circuit breaker's `synchronized (state)` block — prevents two threads from racing on the failure counter.
- **"caches token with expiry safety margin"** — the code refreshes the token 10 seconds before it actually expires, so no request goes out with a token that expires mid-flight.
- **"without logging secrets"** — the token provider deliberately avoids logging the client secret or token. Important security habit.
- **"allow-listed provider `synthetic` and no card data"** — the payment payload only allows provider=`synthetic`; no `cardNumber` field, ever. Reduces PCI scope.
- **"existing GET/cancel unchanged"** — a promise that existing endpoints didn't regress. Important for reviewers.
- **"matching frozen JSON contracts from reference 19"** — the event payload shape is *frozen* by Slice 19's JSON schema; this slice conforms, doesn't redesign.
- **"Disables checkout saga only for existing persistence/security tests"** — `ecommerce.checkout.saga.enabled=false` in the test properties. Otherwise old tests would try to call real downstreams and fail.
- **"no new libraries; JDK HttpClient/ObjectMapper already present"** — dependency lock doesn't change; no supply-chain risk from a new package.

### 🔑 Usecase per file (why each matters to the *user*)

| File | Usecase from the end user's point of view |
|---|---|
| `ci.yml` | Every PR automatically runs the full HTTP flow. If it passes, the reviewer knows the checkout still works. |
| `verify-checkout-saga.sh` | A developer can run one command and reproduce the whole saga in a sandbox. |
| `verify_checkout_saga.py` | A QA engineer can see exact DB assertions in readable Python instead of shell SQL soup. |
| `application.yml` | An operator can configure URLs, secrets, retries via environment variables without code changes. |
| `V2__add_checkout_saga.sql` | A DB admin sees the exact new table schema, indexes, and constraints. |
| `CheckoutSagaProperties.java` | Config is discoverable; IDE autocompletes properties. |
| `CheckoutSagaConfig.java` | Ensures Spring binds the properties object. |
| `CheckoutSagaStatus.java` | The lifecycle is documented as code, not a comment. |
| `CheckoutSaga.java` | One place to see every saga field. |
| `CheckoutConflictException.java` | The error you return is structured, not stringy. |
| `CheckoutDependencyException.java` | The retry loop can decide retryable vs not. |
| `CheckoutSagaRepository.java` | Safe concurrent persistence. |
| `SimpleCircuitBreaker.java` | Protects downstream services from a thundering herd. |
| `OAuth2ClientCredentialsProvider.java` | Secure, cached auth for downstream calls. |
| `InventoryPaymentClient.java` | All outbound calls happen in *one* auditable place. |
| `CheckoutSagaStateService.java` | DB consistency per step. |
| `CheckoutSagaOrchestrator.java` | The single brain for checkout flow. |
| `OrderController.java` | REST entry point invokes orchestrator after persistence. |
| `ProblemDetailsExceptionHandler.java` | API consumers see consistent RFC 9457 errors. |
| `OrderEventFactory.java` | Event payloads stay consistent with the frozen contract. |
| `OrderRepository.java` | Interface unchanged in shape; new methods added safely. |
| `JdbcOrderRepository.java` | Atomic order+outbox writes (no partial state). |
| `OrderServiceIntegrationTests.java` | Existing tests keep running with saga disabled. |
| `OrderOutboxRelayIntegrationTests.java` | Same for the relay test context. |
| `gradle.lockfile` | Supply chain reproducibility. |

---

## 11. Turn-1 wrap-up: memory hooks + checkpoints before Turn 2

### 🧠 Memory hooks (say these once, remember forever)

1. **"Save, then call, then undo if needed."** — the saga pattern in 7 words.
2. **"Every call carries the same key."** — idempotency in 6 words.
3. **"Three tries, then stop. Five fails, then break for ten."** — retry + circuit breaker numbers.
4. **"COMPENSATING is the 'I owe you a cleanup' state."** — for stuck compensation.
5. **"No 2PC, no distributed lock."** — the design decision in 6 words.
6. **"Outbox first, Kafka later."** — why DB rows are checked in the script.

### ✅ Turn-1 checkpoints (what you now understand)

- The document is **Reference 28 of a sequence**, with explicit predecessors/successor and an immutability rule.
- The slice is a **synchronous checkout saga** in `order-service` — coordinating `inventory-service` and `payment-service` over **secured HTTP with OAuth2 client credentials**.
- There are three **failure branches** (payment declined, inventory insufficient, inventory commit failure) and one **cleanup-failure branch** (COMPENSATING).
- The scope is **explicitly bounded**; cloud/OpenShift/Vault/real-payment are out of scope and marked "do not deploy".
- All **24 files** are listed with status and purpose; **no files were removed**.
- The original Mermaid diagram has a **misleading arrow** (S4→S5) that the upgraded diagrams correct while preserving the original.

### 📌 What Turn 2 will deliver

- **File 28.1** — `.github/workflows/ci.yml` (verbatim + full line-by-line explanation)
- **File 28.2** — `scripts/verify-checkout-saga.sh` (verbatim + full line-by-line explanation — this is the biggest shell script in the slice)
- **File 28.3** — `scripts/verify_checkout_saga.py` (verbatim + full line-by-line explanation — this is the biggest Python script in the slice)

Reply **"continue"** (or similar) to receive Turn 2 and I will paste it with the same structure: original verbatim first, then layman explanation, analogy, line-by-line annotations, and why-each-line-exists.

---

**End of Turn 1 of N.**
# Turn 2 of N — Files 28.1, 28.2, 28.3 (CI gate + real-HTTP shell verification + Keycloak/DB assertion driver)

**Continuity note:** Turn 1 covered the header, analogies, Mermaid diagrams (original + upgraded), classification, scope, base path, file tree, and the full file-purpose table. Turn 2 begins the **verbatim + explained** treatment of the actual file contents.

**Rule I follow every turn:** (a) The original file content appears **verbatim** in a fenced block, exactly as in the source document. (b) After that, I add my own explanation (layman + analogy + line-by-line + why-each-line-exists). (c) I never delete or rewrite the original code text. (d) Where the original is ambiguous or has a gap, I say so explicitly — no guessing, no inventing.

---

## File 28.1 — `.github/workflows/ci.yml`

### Original (verbatim) — preserved exactly


```yaml
name: ci
on:
  push:
  pull_request:
jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@v7.0.1
      - uses: actions/setup-java@v6.3.0
        with:
          distribution: temurin
          java-version: '21'
      - name: Verify wrapper checksums
        run: ./scripts/verify-wrappers.sh
      - name: Build and test all services
        run: ./scripts/build-all.sh
      - name: Validate API/event contracts
        run: |
          python3 -m venv .venv-contracts
          . .venv-contracts/bin/activate
          python -m pip install --disable-pip-version-check -r contracts/requirements.txt
          ./scripts/verify-contracts.sh --with-schema-registry
      - name: Verify checkout saga full HTTP flow
        env:
          SAGA_SKIP_BUILD: '1'
        run: ./scripts/verify-checkout-saga.sh
```

### 🧒 Plain-English "what this file is"

This is the **automated gatekeeper** for the repository. Every time anyone pushes code or opens a pull request, GitHub runs this YAML "recipe" on a fresh Ubuntu machine. The recipe has **four ordered gates**:

1. **Check the Gradle wrapper is untampered** (supply-chain safety).
2. **Compile + unit-test all services** (build gate).
3. **Validate API and event contracts** (schema gate — using a temporary Python venv).
4. **Run the full checkout saga over real HTTP** (integration gate — the new one this slice adds).

If any gate fails, the pull request is marked red and can't be merged (assuming branch protection is configured — the doc doesn't show that config, so I flag that as an external assumption).

### 🎭 Story to remember

**Story: "The Four Gatekeepers of the Castle"**
Every time a messenger (developer) arrives with a package (code), they must pass four guards in order:
1. **Guard of Authenticity** (`verify-wrappers.sh`) — "Is this really the tool we shipped?" If someone swapped the Gradle wrapper, the package is rejected.
2. **Guard of Construction** (`build-all.sh`) — "Does everything still compile and pass its own unit tests?"
3. **Guard of the Contract** (`verify-contracts.sh`) — "Do the API shapes and event schemas still match what the other teams expect?"
4. **Guard of the Real World** (`verify-checkout-saga.sh`) — "Does the whole checkout actually work against real databases and real HTTP calls?"

Only after all four guards nod does the package get through.

### Line-by-line annotations (all original lines, each explained)

| Original line(s) | Layman meaning | Why it is there / what breaks if removed |
|---|---|---|
| `name: ci` | Name shown in GitHub's Actions tab | Cosmetic label. Removing it just makes the tab blank. |
| `on: push: pull_request:` | **Trigger list** — run on every push and every pull request | Without this, the workflow never fires. The empty `push:` and `pull_request:` mean "all branches, all PRs" (no filters). |
| `jobs:` | Container for job definitions | Structural; YAML keyword. |
| `build:` | The single job ID | You could name it anything; `build` is a common convention. |
| `runs-on: ubuntu-24.04` | Which GitHub-hosted runner image to use | **Pinned to 24.04** — the doc author fixed the OS version so a silent GitHub upgrade (e.g., 24.04 → 26.04) doesn't break the build. Trade-off: Ubuntu runners age out; you'll eventually need to bump this. |
| `steps:` | Ordered list of steps | Structural. |
| `- uses: actions/checkout@v7.0.1` | Clone the repository into the runner | **Pinned to a patch version** (`v7.0.1`) rather than `@main`. This is supply-chain hygiene: a compromised `@main` can't push malicious code. Trade-off: you must bump it manually for security patches. |
| `- uses: actions/setup-java@v6.3.0` | Install Java toolchain | Also pinned. **Version 21** matches the codebase (JDK 21 features like records, pattern matching used in saga classes). |
| `with: distribution: temurin` | Use Eclipse Temurin JDK distribution | **Temurin** = the free OpenJDK build adopted by Eclipse; widely used in enterprise. If you used `oracle` distribution, some licensing applies; `temurin` avoids that. |
| `java-version: '21'` | JDK major version | Matches `build.gradle`'s target. Mismatch would cause compile failures or (worse) subtle runtime errors. |
| `- name: Verify wrapper checksums` | Step label | Human-readable; appears in the Actions UI. |
| `run: ./scripts/verify-wrappers.sh` | Execute the wrapper-check script | **Why it matters:** the Gradle wrapper (`gradlew` + `gradle/wrapper/gradle-wrapper.jar`) downloads Gradle from the internet. If an attacker alters that jar in a PR, every subsequent build runs attacker code. This step verifies the wrapper's SHA against a known-good value stored in the repo. **If you skip this**, a compromised PR could execute arbitrary code on your CI runner. |
| `- name: Build and test all services` | Step label | UI label. |
| `run: ./scripts/build-all.sh` | Build and run unit tests for every service | This is **the compiler + unit test gate**. Any service that fails tests blocks the rest. |
| `- name: Validate API/event contracts` | Step label | UI label. |
| `run: |` (multi-line) | Multi-line bash block | The `|` in YAML means "keep these lines as one script with newlines preserved". Without `|`, YAML would treat it as a single-line string and `python3 -m venv ...` would try to run as one weird command. |
| `python3 -m venv .venv-contracts` | Create an isolated Python env named `.venv-contracts` | **Isolation:** any pip installs stay inside `.venv-contracts` and don't pollute system Python. Prevents "works on my machine" issues. |
| `. .venv-contracts/bin/activate` | Activate that venv | The `.` (dot) at start means "source" — applies the venv's Python to this shell session. After this, `python` and `pip` point to the venv. |
| `python -m pip install --disable-pip-version-check -r contracts/requirements.txt` | Install pinned Python deps for contract checking | `--disable-pip-version-check` suppresses "new pip version available" noise — cleaner CI logs. `-r requirements.txt` pins exact versions. |
| `./scripts/verify-contracts.sh --with-schema-registry` | Validate API/event contracts against a schema registry | `--with-schema-registry` presumably spins up a local schema registry or uses a mock one to check compatibility. **This is the "contract" gate**: if a producer's event schema would break a consumer, this fails. |
| `- name: Verify checkout saga full HTTP flow` | Step label — **the new step this slice adds** | UI label. |
| `env: SAGA_SKIP_BUILD: '1'` | Set an environment variable for this step | **Why '1' and not 1?** In YAML, `'1'` is the string "1". GitHub's `env:` values are always strings anyway; quoting avoids surprises. The `SAGA_SKIP_BUILD=1` tells `verify-checkout-saga.sh` not to rebuild service jars — because `build-all.sh` (step 2) already produced them. **Without this**, CI would compile twice, doubling CI time. |
| `run: ./scripts/verify-checkout-saga.sh` | Execute the real-HTTP saga test | This is the **fourth gate**: real containers + real HTTP + real DB assertions. If checkout is broken, PR is blocked. |

### 🔑 Why each *structural* choice exists (not just the lines)

- **Why a single job with four steps, not four jobs?** Two reasons:
  - **Cost/time**: one runner setup, one checkout, one Java install. Four jobs = four installations.
  - **Ordered dependency**: steps in a job run sequentially and stop on first failure. Jobs can depend on each other too, but that adds complexity. Here the gates are naturally sequential.
- **Why pin every action version?** The author wants deterministic CI. If someone in the Actions team pushes a bad tag, the pinned commit is unaffected. Trade-off: you'll need to manually bump versions to get security patches — this is exactly what Dependabot/renovate automation is for (not shown here, but standard).
- **Why `ubuntu-24.04` and not `ubuntu-latest`?** `latest` drifts. A new OS release can break a toolchain you depend on. Pinned = reproducible.
- **Why `--with-schema-registry`?** Because "does this compile" is not "does this obey the event schema". The schema registry is the source of truth for event contracts (per the Slice 19 contract freeze).
- **Why `SAGA_SKIP_BUILD='1'` in env, not in the run command?** Both work. Env is cleaner because the script reads `SAGA_SKIP_BUILD` internally (see File 28.2: `if [[ "${SAGA_SKIP_BUILD:-0}" != "1" ]]; then ...`). Putting it in `env:` makes it visible in the Actions UI as a per-step env — easier to audit than a flag buried in a `run:` string.

### 🔑 Usecases (why a real team would care)

| Usecase | What this file does |
|---|---|
| A junior dev opens a PR that accidentally breaks payment refund | The **4th gate** (real HTTP flow) fails with a clear "409 vs 201 mismatch" message — before merge. |
| A malicious actor commits a modified `gradle-wrapper.jar` | The **1st gate** fails; the PR is rejected before any build. |
| Someone changes the `orders.order.confirmed.v1` JSON shape | The **3rd gate** (schema registry) fails; downstream teams are protected. |
| A Java 22 feature sneaks into the codebase | The **setup-java@21** pins the compiler; build fails. Prevents "works on the dev machine but not CI". |

### ⚠️ Honest gaps (things this file does *not* do)

- **No branch protection shown.** This YAML makes CI *run*; it doesn't make CI *mandatory*. Mandatory merging is a GitHub repo setting, not a workflow file. The doc doesn't claim it's configured.
- **No caching of Gradle/pip.** Every CI run downloads dependencies from scratch. Faster setups use `actions/setup-java@... cache: 'gradle'`. This file doesn't (fine — simpler, just slower).
- **No matrix across Java versions.** Only Java 21 is tested. If production ever moves to 22, this file will not catch incompatibilities.
- **No parallelization.** All four gates run serially. A slow first gate wastes wall-clock time for the runner even if later gates would fail fast.
- **No concurrency control.** Two quick pushes to the same PR could race; each triggers a full workflow. Standard fix is `concurrency: { group: ..., cancel-in-progress: true }` — not present.
- **`actions/checkout@v7.0.1` / `actions/setup-java@v6.3.0` are version strings** — these might be future versions (as of this writing, checkout v4/v5 is typical). If these tags don't exist yet, the workflow will fail to start. **Flag:** the doc claims "validated" but I cannot independently verify these tags exist. Treat as a hint to check before running.

---

## File 28.2 — `scripts/verify-checkout-saga.sh`

### Original (verbatim) — preserved exactly


```bash
#!/usr/bin/env bash
set -euo pipefail

# Real local full-HTTP checkout saga verification (reference 28).
# Starts pinned Keycloak + PostgreSQL 18.7 + three real service jars, runs success and
# compensation flows over HTTP, asserts PostgreSQL/outbox state, then tears down everything.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
KEYCLOAK_IMAGE="quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406"
POSTGRES_IMAGE="postgres:18.7"
WORK_DIR="$(mktemp -d)"
ORDER_PID=""
INV_PID=""
PAY_PID=""

cleanup() {
  set +e
  for pid in "$ORDER_PID" "$INV_PID" "$PAY_PID"; do
    [[ -n "$pid" ]] && kill "$pid" 2>/dev/null
  done
  sleep 1
  for pid in "$ORDER_PID" "$INV_PID" "$PAY_PID"; do
    [[ -n "$pid" ]] && kill -9 "$pid" 2>/dev/null
  done
  if [[ "${SAGA_DEBUG:-0}" == "1" && -d "$WORK_DIR" ]]; then
    for log in "$WORK_DIR"/*.log; do echo "===== $log"; tail -80 "$log"; done
  fi
  docker rm -f ecom-saga-keycloak ecom-saga-postgres >/dev/null 2>&1
  rm -rf "$WORK_DIR"
}
trap cleanup EXIT

wait_http() {
  local name="$1" url="$2" attempts="${3:-120}"
  for ((i=1; i<=attempts; i++)); do
    if curl -fsS "$url" >/dev/null 2>&1; then return 0; fi
    sleep 1
  done
  echo "Timed out waiting for $name at $url" >&2
  return 1
}

start_service() {
  local service="$1" port="$2" log="$3"; shift 3
  local jar
  jar="$(find "$ROOT_DIR/services/$service/build/libs" -maxdepth 1 -name '*.jar' ! -name '*-plain.jar' | head -1)"
  if [[ -z "$jar" ]]; then echo "Missing jar for $service; run build first" >&2; exit 1; fi
  env SERVER_PORT="$port" OUTBOX_INITIAL_DELAY_MS=3600000 "$@" \
    java -jar "$jar" >"$log" 2>&1 &
  echo $!
}

if [[ "${SAGA_SKIP_BUILD:-0}" != "1" ]]; then
  for svc in inventory-service payment-service order-service; do
    (cd "$ROOT_DIR/services/$svc" && ./gradlew --no-daemon --console=plain bootJar >/dev/null)
  done
fi

docker rm -f ecom-saga-keycloak ecom-saga-postgres >/dev/null 2>&1 || true
docker run -d --name ecom-saga-keycloak -p 127.0.0.1:18081:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  "$KEYCLOAK_IMAGE" start-dev >/dev/null
docker run -d --name ecom-saga-postgres -p 127.0.0.1:15432:5432 \
  -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom \
  "$POSTGRES_IMAGE" >/dev/null

for ((i=1; i<=120; i++)); do
  if docker exec ecom-saga-postgres pg_isready -U ecom >/dev/null 2>&1; then break; fi
  sleep 1
done
for db in orders inventory payments; do
  docker exec -e PGPASSWORD=ecom ecom-saga-postgres \
    psql -U ecom -d ecom -c "CREATE DATABASE $db" >/dev/null
done
wait_http "Keycloak" "http://127.0.0.1:18081/realms/master" 120

OAUTH_ISSUER="http://127.0.0.1:18081/realms/ecommerce"
INV_PID=$(start_service inventory-service 18091 "$WORK_DIR/inventory.log" \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/inventory DB_USERNAME=ecom DB_PASSWORD=ecom \
  OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=inventory-service)
PAY_PID=$(start_service payment-service 18092 "$WORK_DIR/payment.log" \
  DB_URL=jdbc:postgresql://127.0.0.1:15432/payments DB_USERNAME=ecom DB_PASSWORD=ecom \
  OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=payment-service \
  PAYMENT_WEBHOOK_SECRET=local-synthetic-webhook-secret)

wait_http "inventory-service" "http://127.0.0.1:18091/health/ready" 180
wait_http "payment-service" "http://127.0.0.1:18092/health/ready" 180

# Seed deterministic stock for the saga test after Flyway migrations exist.
docker exec -e PGPASSWORD=ecom ecom-saga-postgres psql -U ecom -d inventory -v ON_ERROR_STOP=1 -c \
  "INSERT INTO stock_items (sku, on_hand_quantity, reserved_quantity, version, updated_at) VALUES ('SKU-SAGA-1', 10, 0, 0, now()) ON CONFLICT (sku) DO UPDATE SET on_hand_quantity=10, reserved_quantity=0, version=0" >/dev/null

ORDER_COMMON=(
  DB_URL=jdbc:postgresql://127.0.0.1:15432/orders DB_USERNAME=ecom DB_PASSWORD=ecom
  OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=order-service
  CHECKOUT_SAGA_ENABLED=true
  INVENTORY_BASE_URL=http://127.0.0.1:18091
  PAYMENT_BASE_URL=http://127.0.0.1:18092
  SAGA_TOKEN_URI="$OAUTH_ISSUER/protocol/openid-connect/token"
  SAGA_INVENTORY_CLIENT_ID=order-inventory-client
  SAGA_INVENTORY_CLIENT_SECRET=local-inventory-secret
  SAGA_INVENTORY_SCOPE="inventory.write aud-inventory-service"
  SAGA_PAYMENT_CLIENT_ID=order-payment-client
  SAGA_PAYMENT_CLIENT_SECRET=local-payment-secret
  SAGA_PAYMENT_SCOPE="payments.write aud-payment-service"
)
ORDER_PID=$(start_service order-service 18093 "$WORK_DIR/order-success.log" \
  "${ORDER_COMMON[@]}" CHECKOUT_PAYMENT_METHOD_TOKEN=tok_saga_approved)
wait_http "order-service success" "http://127.0.0.1:18093/health/ready" 180
python3 "$ROOT_DIR/scripts/verify_checkout_saga.py" \
  http://127.0.0.1:18081 http://127.0.0.1:18093 http://127.0.0.1:18091 http://127.0.0.1:18092 ecom-saga-postgres >"$WORK_DIR/success.log"
cat "$WORK_DIR/success.log"

# Restart only order-service with deterministic declined synthetic token to test compensation.
kill "$ORDER_PID"; wait "$ORDER_PID" 2>/dev/null || true; ORDER_PID=""
ORDER_PID=$(start_service order-service 18093 "$WORK_DIR/order-decline.log" "${ORDER_COMMON[@]}" CHECKOUT_PAYMENT_METHOD_TOKEN=tok_declined)
wait_http "order-service decline" "http://127.0.0.1:18093/health/ready" 180
# Keycloak configuration is idempotent (409 accepted for existing realm/client/scope/user).
python3 - "$ROOT_DIR" <<'PY'
import importlib.util, sys
from pathlib import Path
root = Path(sys.argv[1])
spec = importlib.util.spec_from_file_location("saga_verify", root / "scripts/verify_checkout_saga.py")
mod = importlib.util.module_from_spec(spec)
sys.argv = [str(root / "scripts/verify_checkout_saga.py")]
spec.loader.exec_module(mod)
mod.configure_keycloak()
token = mod.customer_token()
mod.decline_flow(token)
mod.insufficient_flow(token)
PY
echo "OK: real HTTP checkout saga success, payment-declined compensation and insufficient-stock flows passed"
```

### 🧒 Plain-English "what this script is"

It is the **director of a stage play**. It:

1. **Sets the stage** — starts Postgres and Keycloak in Docker.
2. **Casts the actors** — starts the 3 real Java services (inventory, payment, order).
3. **Runs the rehearsal** — calls the Python driver for the *happy path* (payment approved).
4. **Runs the disaster scene** — restarts *only* the order service with a "declined" payment token, then calls Python for the decline and insufficient-stock paths.
5. **Strikes the set** — kills everything via a `trap` on EXIT, even if something failed midway.

### 🎭 Story to remember

**Story: "The Stage Manager's Night"**
One night, the Stage Manager (`verify-checkout-saga.sh`) needs to prove the checkout play works. Before opening the curtain:
- She **hires two extras in costume** (Docker containers for Postgres and Keycloak) — pinned by exact image digest so she gets the *same* actors every night.
- She **gives each actor their ID badge**: DB URL, OAuth issuer, audience, client IDs, client secrets — all via environment variables.
- She **waits at the door for each actor to say "I'm ready"** (`wait_http ... /health/ready`) — never assumes they're immediately up.
- She **plants a prop on stage** — a stock item `SKU-SAGA-1` with 10 units — so the play's lines ("reduce stock by 2") can be verified to the exact number.
- She **runs Act 1: Happy**. Then she **fires the payment actor and re-hires with a "Declined" script** — that's the only way to make a real decline happen without wiring a real payment provider.
- She **runs Act 2: Decline** and **Act 3: Insufficient stock**.
- At the end of the night — **even if something exploded mid-play** — she folds the chairs (`trap cleanup EXIT`).
- If a curious director sets `SAGA_DEBUG=1`, she **reads back the last 80 log lines** from each actor's dressing room before leaving.

### Line-by-line annotations (all original lines, each explained)

#### Shebang and safety

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `#!/usr/bin/env bash` | Tells the OS: "run this with bash from PATH" | Without it, the file might run under `sh` (dash) which doesn't support `[[ ]]`, `set -o pipefail`, etc. |
| `set -euo pipefail` | **The strictness triple** | - `-e`: exit on any command that fails (no silent errors).<br>- `-u`: error on unset variable (catch typos like `$ORDR_PID`).<br>- `pipefail`: in `cmd1 \| cmd2`, if cmd1 fails but cmd2 succeeds, treat the whole pipeline as failed. **Without `pipefail`, `curl ... \| jq .` can report success even if curl 404'd.** |

#### Variables and paths

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"` | Find the app root (folder containing `scripts/`) | **`BASH_SOURCE[0]`** = the script's own path (works even if invoked via symlink). `dirname ... /..` walks one level up. `cd ... && pwd` resolves to absolute path. Without this, you'd depend on the caller's current directory — fragile. |
| `KEYCLOAK_IMAGE="quay.io/keycloak/keycloak@sha256:8671e..."` | **Pinned by digest** — the exact image content | A **digest** (`sha256:...`) is content-addressed, so even if someone retags the image upstream, you get the exact same bytes. A tag like `:26.8.2` could be repushed. Trade-off: you must manually update digests to get security patches. |
| `POSTGRES_IMAGE="postgres:18.7"` | **Pinned by tag** (not digest) | Here the author used a tag. **Less strong** than digest — if Docker Hub retags `postgres:18.7` to different content, this changes. Usually fine for a trusted upstream, but note the asymmetry with Keycloak. |
| `WORK_DIR="$(mktemp -d)"` | Create a fresh temp dir with a random suffix | **Why unique?** If two developers run this at once on the same machine, they'd collide on `WORK_DIR`. `mktemp -d` prevents that. |
| `ORDER_PID=""; INV_PID=""; PAY_PID=""` | Initialize PIDs to empty | **Critical for `set -u`.** Without initializing, `[[ -n "$ORDER_PID" ]]` inside `cleanup()` could fail with "unbound variable" if the script failed *before* the PID was assigned (e.g., during Docker startup). |

#### `cleanup()` — the exit handler

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `cleanup() {` | Function definition | — |
| `set +e` | **Disable `-e`** inside cleanup | Cleaning up is best-effort. If a `kill` fails (process already gone), you don't want cleanup to abort halfway and leave containers running. |
| `for pid in "$ORDER_PID" "$INV_PID" "$PAY_PID"; do` | Loop over the 3 tracked service PIDs | Tracks *only* the services started by `start_service`. Order matters: kill order-service first (client) then producers — but here all three are killed in parallel (no order enforcement). |
| `[[ -n "$pid" ]] && kill "$pid" 2>/dev/null` | If PID set, ask it to stop gracefully | `2>/dev/null` swallows "no such process" errors. **Trade-off:** you also swallow real errors — but this is cleanup, so fine. |
| `done` | End loop | — |
| `sleep 1` | Give processes 1 second to terminate | Spring Boot services take a moment to release ports. Without this, the `kill -9` below might hit a *restarted* PID, or the next run's port would still be in TIME_WAIT. |
| `for pid in ...; do kill -9 "$pid" 2>/dev/null; done` | **Force kill** anything still alive | `kill -9` (SIGKILL) cannot be caught — it *will* die. Prevents "cleanup left java processes running, next run fails with port in use". |
| `if [[ "${SAGA_DEBUG:-0}" == "1" && -d "$WORK_DIR" ]]; then` | If debug mode and work dir still exists | **`${SAGA_DEBUG:-0}`** = "use `$SAGA_DEBUG` if set, else 0". `-d` checks dir exists. |
| `for log in "$WORK_DIR"/*.log; do echo "===== $log"; tail -80 "$log"; done` | Dump last 80 lines of each log | **Why `tail -80`?** A Spring Boot log can be 5,000+ lines. `tail -80` gives enough context (stack trace + last request) without flooding the terminal. |
| `fi` | End if | — |
| `docker rm -f ecom-saga-keycloak ecom-saga-postgres >/dev/null 2>&1` | Force-remove the two containers | **`-f`** = force even if running. /dev/null 2>&1` silences "no such container" noise (first run has no container yet). |
| `rm -rf "$WORK_DIR"` | Delete temp dir | **Why:** prevent disk filling over hundreds of runs. Also prevents leftover secrets in log files from lingering. |
| `}` | End function | — |
| `trap cleanup EXIT` | **Register cleanup on EXIT** | This is the magic line. **Even if the script fails on line 20**, EXIT trap fires. Without it, a failed run leaves Docker containers + Java processes running for hours, eating RAM and ports. |

#### `wait_http()` — readiness poller

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `wait_http() {` | Function definition | — |
| `local name="$1" url="$2" attempts="${3:-120}"` | Positional args; default 120 attempts | **`local`** scopes to the function. `${3:-120}` = "3rd arg or 120". **120 seconds = 2 minutes** default — a reasonable ceiling for JVM startup. |
| `for ((i=1; i<=attempts; i++)); do` | C-style loop, 1 to N | Standard Bash arithmetic loop. |
| `if curl -fsS "$url" >/dev/null 2>&1; then return 0; fi` | **If curl succeeds (2xx), we're ready** | **`-f`** = fail on HTTP >=400 (so 404 counts as "not ready"). **`-s`** = silent. **`-S`** = but show errors if `-s` would suppress. /dev/null 2>&1` discards both. `return 0` exits function successfully. |
| `sleep 1` | Wait 1 second between polls | **Why not 100ms?** Java services spin up CPU; polling every 100ms would spam logs and waste CPU. 1s is the sweet spot. |
| `done` | End loop | — |
| `echo "Timed out waiting for $name at $url" >&2` | Error message to stderr | **&2`** = stderr, so CI tools distinguish errors from normal output. |
| `return 1` | Return failure (non-zero) | Combined with `set -e`, this **aborts** the script with a clear message rather than continuing into broken steps. |
| `}` | End function | — |

#### `start_service()` — Java launcher

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `start_service() {` | Function definition | — |
| `local service="$1" port="$2" log="$3"; shift 3` | Take 3 args; drop them from arg list | **`shift 3`** is critical — it removes the first 3 positional args so the *remaining* args are the environment variables passed by the caller (e.g., `DB_URL=...`, `OAUTH_ISSUER_URI=...`). Without `shift`, those would be treated as positional args, not env. |
| `local jar` | Declare local var | `local` scopes it. |
| `jar="$(find "$ROOT_DIR/services/$service/build/libs" -maxdepth 1 -name '*.jar' ! -name '*-plain.jar' \| head -1)"` | Find the built jar | **`-maxdepth 1`** = don't recurse. **`! -name '*-plain.jar'`** = exclude the "plain" jar (Spring Boot produces two: the fat executable jar and a `*-plain.jar` that lacks the embedded server). **`head -1`** = pick one if multiple. |
| `if [[ -z "$jar" ]]; then echo "Missing jar for $service; run build first" >&2; exit 1; fi` | Fail fast if jar missing | **Why:** if you forgot to build, this gives a clear error before launching Docker. **`exit 1`** = nonzero exit → CI fails. |
| `env SERVER_PORT="$port" OUTBOX_INITIAL_DELAY_MS=3600000 "$@" \` | Run with env vars and the remaining args | **`"$@"`** re-expands the *shifted* args as separate tokens (proper quoting). `OUTBOX_INITIAL_DELAY_MS=3600000` = one hour; the outbox relay will not fire during the test (see why below). |
| `java -jar "$jar" >"$log" 2>&1 &` | Start the jar in background, redirect output to `$log` | **`&`** = background. **`** and **`2>&1`** combine stdout+stderr into one log file. |
| `echo $!` | Print the PID (last background job) | **The caller captures this** via `INV_PID=$(start_service ...)`. |
| `}` | End function | — |

**Why `OUTBOX_INITIAL_DELAY_MS=3600000`?** This is a very important, honest detail. The outbox relay publishes outbox rows to Kafka. The saga test's DB assertions check **outbox rows exist** — but the relay's Kafka publishing isn't part of this slice's scope (per the "Deferred" list). If the relay ran immediately, it would publish to a Kafka broker that *isn't running* in this script, causing retries and error logs that muddy the test. Setting the initial delay to 1 hour effectively **disables** the relay for the test window. The doc explicitly says: *"The saga script disables relay background network traffic with huge initial delay, not a production setting."* So: **this is a test-only trick, not a production configuration.**

#### Build step (conditional)

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `if [[ "${SAGA_SKIP_BUILD:-0}" != "1" ]]; then` | If `SAGA_SKIP_BUILD` isn't "1", build | **The "double-build protection" from File 28.1.** CI sets `SAGA_SKIP_BUILD=1` because `build-all.sh` already built. Local runs default to `0`, so they *do* build — a developer running `./scripts/verify-checkout-saga.sh` gets a fresh build. |
| `for svc in inventory-service payment-service order-service; do` | Build each service | Order of the list is irrelevant (no inter-service compile deps here); the author chose "producer to consumer". |
| `(cd "$ROOT_DIR/services/$svc" && ./gradlew --no-daemon --console=plain bootJar >/dev/null)` | Run Gradle in a subshell | **`(...)`** = subshell, so `cd` doesn't affect outer shell. **`--no-daemon`** = no Gradle daemon (faster cold start, cleaner in CI). **`--console=plain`** = no fancy progress bars (which corrupt logs). **`bootJar`** = produce the executable Spring Boot jar. **/dev/null`** silences build output (only errors would print). |
| `done` | End loop | — |
| `fi` | End if | — |

#### Docker setup

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `docker rm -f ecom-saga-keycloak ecom-saga-postgres >/dev/null 2>&1 \|\| true` | Clean any leftovers from previous runs | **`|| true`** — if `docker rm` fails (nothing to remove), don't stop; `set -e` would otherwise abort. This is a classic `set -e` idiom: "run this, but ignore its failure". |
| `docker run -d --name ecom-saga-keycloak -p 127.0.0.1:18081:8080 \` | Start Keycloak container in background | **`-d`** = detached. **`-p 127.0.0.1:18081:8080`** = **bind only to localhost**, map host port 18081 to container port 8080. **Why 127.0.0.1 only?** Prevents the container from being reachable from your LAN — a security best practice, especially since Keycloak has `admin/admin`. |
| `-e KC_BOOTSTRAP_ADMIN_USERNAME=admin -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \` | Set admin credentials | **Keycloak 26+ uses `KC_BOOTSTRAP_*`**, not the legacy `KEYCLOAK_ADMIN`. If you use the wrong env var, Keycloak ignores it and you can't log in. |
| `"$KEYCLOAK_IMAGE" start-dev >/dev/null` | Run Keycloak in dev mode | **`start-dev`** = development mode (HTTP allowed, H2 default for internal DB, faster startup). **Not for production**, but this is a local test. /dev/null` silences the "sh -c" pull output. |
| `docker run -d --name ecom-saga-postgres -p 127.0.0.1:15432:5432 \` | Start Postgres container | Same localhost-only binding. |
| `-e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom \` | Set DB user/pass/initial DB | **`POSTGRES_DB=ecom`** creates a DB called `ecom` on first init. `ecom/ecom` is a synthetic local cred. |
| `"$POSTGRES_IMAGE" >/dev/null` | Start Postgres | — |

#### Postgres readiness + DB creation

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `for ((i=1; i<=120; i++)); do` | Poll up to 120s | Same pattern as `wait_http` — 2-minute ceiling for Postgres. |
| `if docker exec ecom-saga-postgres pg_isready -U ecom >/dev/null 2>&1; then break; fi` | Ask Postgres "are you ready?" | **`pg_isready`** is the **correct** health check for Postgres — much better than `curl localhost:5432` (which would succeed as soon as the port opens, *before* Postgres finishes init). `break` exits the loop early on success. |
| `sleep 1` | Wait | — |
| `done` | End loop | — |
| `for db in orders inventory payments; do` | Create 3 databases | Each microservice owns its own DB (blueprint rule): `orders` for order-service, `inventory` for inventory-service, `payments` for payment-service. |
| `docker exec -e PGPASSWORD=ecom ecom-saga-postgres \` | Run psql inside container | **`-e PGPASSWORD=ecom`** passes the password without putting it on the command line (which would appear in `ps`). |
| `psql -U ecom -d ecom -c "CREATE DATABASE $db" >/dev/null` | Execute CREATE DATABASE | Connects to the initial `ecom` DB, creates the target DB. |
| `done` | End loop | — |
| `wait_http "Keycloak" "http://127.0.0.1:18081/realms/master" 120` | Wait for Keycloak master realm | **`/realms/master`** is the built-in admin realm — returns 200 once Keycloak is truly ready. 120s because Keycloak 26 cold start is slow (JVM + Quarkus). |

#### Start inventory + payment services

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `OAUTH_ISSUER="http://127.0.0.1:18081/realms/ecommerce"` | Where tokens will be issued | This realm will be created by the Python script (File 28.3). Note: the realm isn't created yet — the services will *call* it later, so we can start them now with the URL; they don't call it until a request arrives. |
| `INV_PID=$(start_service inventory-service 18091 "$WORK_DIR/inventory.log" \` | Start inventory service | Captures PID via `$(...)`. |
| `DB_URL=jdbc:postgresql://127.0.0.1:15432/inventory DB_USERNAME=ecom DB_PASSWORD=ecom \` | Env vars for inventory DB | Point to the `inventory` database just created. |
| `OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=inventory-service)` | JWT validation config | **The `OAUTH_ISSUER_URI`** tells Spring Security where to fetch the JWKS. **`OAUTH_AUDIENCE=inventory-service`** — the service will reject tokens whose `aud` claim doesn't include `inventory-service`. This is important: it's why the Keycloak config needs an **audience mapper** (File 28.3) that puts `inventory-service` in the token's `aud` claim. |
| `PAY_PID=$(start_service payment-service 18092 "$WORK_DIR/payment.log" \` | Start payment service | Same pattern. |
| `DB_URL=... DB_USERNAME=ecom DB_PASSWORD=ecom \` | Payment DB env | — |
| `OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=payment-service \` | Payment JWT config | — |
| `PAYMENT_WEBHOOK_SECRET=local-synthetic-webhook-secret)` | Webhook signing secret | **Why a synthetic secret?** Payment-service likely has a webhook endpoint that verifies an HMAC. This secret is passed so the service starts. Since the saga test never sends webhooks, the value only needs to be non-empty. But **the test script's existence implies the payment-service refuses to start without it** — good defensive coding. |
| `wait_http "inventory-service" "http://127.0.0.1:18091/health/ready" 180` | Wait for readiness | **`/health/ready`** — Spring Boot Actuator readiness probe. **180s** = 3 minutes (inventory service may run Flyway migrations on first boot, adding time). |
| `wait_http "payment-service" "http://127.0.0.1:18092/health/ready" 180` | Same for payment | — |

#### Stock seeding

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `# Seed deterministic stock for the saga test after Flyway migrations exist.` | Comment | Explains *why now*: the inventory service just booted and ran Flyway, so the `stock_items` table exists. |
| `docker exec -e PGPASSWORD=ecom ecom-saga-postgres psql -U ecom -d inventory -v ON_ERROR_STOP=1 -c \` | Run SQL in the `inventory` DB | **`-v ON_ERROR_STOP=1`** — if the SQL fails, `psql` exits non-zero. Combined with `set -e`, this aborts the script. **Without it**, `psql` would print the error but exit 0, and the script would continue with a broken seed. |
| `"INSERT INTO stock_items (sku, on_hand_quantity, reserved_quantity, version, updated_at) VALUES ('SKU-SAGA-1', 10, 0, 0, now()) ON CONFLICT (sku) DO UPDATE SET on_hand_quantity=10, reserved_quantity=0, version=0" >/dev/null` | **Idempotent seed** — insert or reset | **`ON CONFLICT (sku) DO UPDATE`** = upsert. If `SKU-SAGA-1` exists (from a prior run in the same container that wasn't cleaned), reset it to 10 on hand, 0 reserved. This makes the script **re-runnable**: even if the Postgres container persisted state across runs, the seed normalizes it. **Why not just `DELETE` then `INSERT`?** Could be simpler, but upsert is one atomic statement — no race window. **Why 10?** The success flow reserves 2 (expecting stock 8). The insufficient flow tries 100 (expecting rejection). 10 is enough to be interesting but small. |

#### `ORDER_COMMON` array

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `ORDER_COMMON=(` | Start array | Bash array; `"${ORDER_COMMON[@]}"` expands it as separate arguments. |
| `DB_URL=jdbc:postgresql://127.0.0.1:15432/orders DB_USERNAME=ecom DB_PASSWORD=ecom` | Order DB env | — |
| `OAUTH_ISSUER_URI="$OAUTH_ISSUER" OAUTH_AUDIENCE=order-service` | Order JWT config | The order service validates incoming JWT (customer token) — must be issued by `ecommerce` realm and aud=`order-service`. |
| `CHECKOUT_SAGA_ENABLED=true` | Turn on saga | Default is true anyway; explicit for clarity. |
| `INVENTORY_BASE_URL=http://127.0.0.1:18091` | Where to call inventory | — |
| `PAYMENT_BASE_URL=http://127.0.0.1:18092` | Where to call payment | — |
| `SAGA_TOKEN_URI="$OAUTH_ISSUER/protocol/openid-connect/token"` | Token endpoint for client credentials | **Why this exact URL?** Spring Authorization Server / Keycloak standard token endpoint path. |
| `SAGA_INVENTORY_CLIENT_ID=order-inventory-client` | OAuth client for inventory calls | — |
| `SAGA_INVENTORY_CLIENT_SECRET=local-inventory-secret` | Secret | **Synthetic/local** — same value used in Keycloak setup (File 28.3). |
| `SAGA_INVENTORY_SCOPE="inventory.write aud-inventory-service"` | Scopes requested | **Two scopes**: `inventory.write` (function) + `aud-inventory-service` (audience). The audience scope is what triggers the audience mapper in Keycloak to add `inventory-service` to `aud`. |
| `SAGA_PAYMENT_CLIENT_ID=order-payment-client` | Payment client | — |
| `SAGA_PAYMENT_CLIENT_SECRET=local-payment-secret` | Secret | — |
| `SAGA_PAYMENT_SCOPE="payments.write aud-payment-service"` | Scopes | Same pattern. |
| `)` | End array | — |

**Why use an array here?** Because bash quoting of env vars is tricky. `"${ORDER_COMMON[@]}"` preserves quoting of each element, so values with spaces (like the scope strings) stay intact. Using a plain string `$ORDER_COMMON` (unquoted) would split on whitespace and corrupt the scope. **This is the correct Bash idiom for passing "many env vars" to a function.**

#### Start order-service with success token + first Python run

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `ORDER_PID=$(start_service order-service 18093 "$WORK_DIR/order-success.log" \` | Start order-service | — |
| `"${ORDER_COMMON[@]}" CHECKOUT_PAYMENT_METHOD_TOKEN=tok_saga_approved)` | Env: common + approved token | **`tok_saga_approved`** — synthetic token that the payment adapter recognizes as "should authorize". This is **not card data** — it's an allow-listed sentinel string. |
| `wait_http "order-service success" "http://127.0.0.1:18093/health/ready" 180` | Wait for order service ready | — |
| `python3 "$ROOT_DIR/scripts/verify_checkout_saga.py" \` | Call Python driver | Passes args for URLs + Postgres container name. |
| `http://127.0.0.1:18081 http://127.0.0.1:18093 http://127.0.0.1:18091 http://127.0.0.1:18092 ecom-saga-postgres >"$WORK_DIR/success.log"` | Arguments: Keycloak, order, inventory, payment, pg container | **Order of args matters** — Python reads `sys.argv[1..5]` in this exact order. Redirect to log file so the script's own output is preserved for debugging. |
| `cat "$WORK_DIR/success.log"` | Print the log to console | So CI output shows what passed (or what failed). Without `cat`, the log would be swallowed and only `SAGA_DEBUG=1` would reveal it. |

#### Restart order-service with declined token + second Python run

| Original line(s) | Layman meaning | Why it's here / what breaks if removed |
|---|---|---|
| `# Restart only order-service with deterministic declined synthetic token to test compensation.` | Comment | Explains the trick. |
| `kill "$ORDER_PID"; wait "$ORDER_PID" 2>/dev/null \|\| true; ORDER_PID=""` | Graceful kill; wait for it to die | **`wait`** blocks until the process exits — ensures port 18093 is freed *before* restart. **`2>/dev/null`** = suppress any wait error. **`\|\| true`** = ignore failure (if process already gone). **`ORDER_PID=""`** — critical: if the subsequent restart fails, `cleanup` won't try to kill an old PID (which could now belong to some unrelated process). |
| `ORDER_PID=$(start_service order-service 18093 "$WORK_DIR/order-decline.log" "${ORDER_COMMON[@]}" CHECKOUT_PAYMENT_METHOD_TOKEN=tok_declined)` | Restart with declined token | **`tok_declined`** — the payment adapter will answer "PROVIDER_DECLINED". **Why restart instead of a runtime toggle?** Simplicity: config is read at startup; no need for a dynamic config API. Cost: 10-20s restart. |
| `wait_http "order-service decline" "http://127.0.0.1:18093/health/ready" 180` | Wait for readiness | — |
| `# Keycloak configuration is idempotent (409 accepted for existing realm/client/scope/user).` | Comment | Explains why re-running `configure_keycloak()` is safe — the Python code accepts 409 (already exists) as success. |
| `python3 - "$ROOT_DIR" <<'PY'` | Inline Python heredoc | **`<<'PY'`** = quoted heredoc = no variable expansion inside. `-` means "read script from stdin". `"$ROOT_DIR"` becomes `sys.argv[1]`. |
| `import importlib.util, sys` | Import helpers | — |
| `from pathlib import Path` | — | — |
| `root = Path(sys.argv[1])` | Root path | — |
| `spec = importlib.util.spec_from_file_location("saga_verify", root / "scripts/verify_checkout_saga.py")` | **Load the Python file as a module** | **Why import dynamically instead of `import verify_checkout_saga`?** The script isn't a package; `scripts/` has no `__init__.py`. `spec_from_file_location` is the standard way to load a module from an arbitrary path. |
| `mod = importlib.util.module_from_spec(spec)` | Create module object | — |
| `sys.argv = [str(root / "scripts/verify_checkout_saga.py")]` | Reset argv | **Why reset?** Because `verify_checkout_saga.py` at import-time executes `KEYCLOAK = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:18081"` etc. If we don't reset `sys.argv`, the module would try to parse the parent's argv (which are `[python3, -, /path/to/root]`), and pick up `/path/to/root` as the Keycloak URL — broken. Setting argv to only the script's path means all length checks (`len(sys.argv) > 1`) are false → defaults are used. **This is subtle but essential.** |
| `spec.loader.exec_module(mod)` | Execute the module (defines functions, sets globals) | — |
| `mod.configure_keycloak()` | **Idempotent** Keycloak config | Realm, scopes, clients, users — all configured or already exist (409 accepted). |
| `token = mod.customer_token()` | Get a customer JWT | — |
| `mod.decline_flow(token)` | Test declined payment | **Expects** 409 with `reasonCode=PROVIDER_DECLINED` etc. |
| `mod.insufficient_flow(token)` | Test insufficient stock | **Expects** 409 with `reasonCode=INSUFFICIENT_STOCK`. |
| `PY` | End heredoc | — |
| `echo "OK: real HTTP checkout saga success, payment-declined compensation and insufficient-stock flows passed"` | Final success message | **The exact string CI expects** (from File 28.1's verification checklist). If the script exits 0, this line prints; if it exits non-zero, this never prints and CI shows failure. |

### 🔑 Key design choices in this script (and their reasons)

| Choice | Reason | Trade-off |
|---|---|---|
| `set -euo pipefail` | Catch errors loudly | Some lines need `\|\| true` (`docker rm ...`) to tolerate expected failures |
| Pinned Keycloak digest, tagged Postgres | Reproducibility | Manual updates needed |
| Two order-service starts (approved, declined) | Simplest way to test decline path | Adds ~15s per run |
| `OUTBOX_INITIAL_DELAY_MS=3600000` | Disable relay so outbox rows stay for assertions | Not representative of production; documented as test-only |
| `SAGA_SKIP_BUILD` opt-in | CI doesn't build twice; local dev builds fresh | CI builds depend on `build-all.sh` having run first |
| Stock upsert seed | Re-runnable | Requires `stock_items` schema match |
| Postgres `pg_isready` | Correct readiness | None (better than curl) |
| `wait` after kill | Avoid port conflict on restart | One extra blocking second |
| Heredoc with `sys.argv` reset | Load Python module without package | Fragile if Python file's arg-parsing changes — check-in on any change |
| Trap cleanup | No dangling containers/processes | Cleanup runs even on failure — logs are deleted (unless `SAGA_DEBUG=1`) |

### ⚠️ Honest gaps / subtle risks

1. **Race on port cleanup after `kill`.** The script does `kill $ORDER_PID; wait $ORDER_PID` — this waits for process exit, but the *OS* may still hold the port for a moment (TIME_WAIT). Usually fine on Linux because Spring Boot's `SO_REUSEADDR` reuses ports. If flaky on CI, add `sleep 1` here. The doc doesn't say if this was needed.
2. **`stock_items` schema assumption.** The seed `INSERT ... stock_items (sku, on_hand_quantity, reserved_quantity, version, updated_at)` assumes exact column names. If Slice 22 changed columns, this breaks. That's a real coupling between slices.
3. **`-p 127.0.0.1:18081:8080`** — the host port is hard-coded. Two parallel CI runs on the same machine would collide. GitHub Actions runs in isolated VMs so it's fine there; local multi-run would need env override.
4. **No wait for `inventory` and `payment` *DB migrations* specifically.** The script waits for `/health/ready`, which in Spring Boot typically implies migrations ran. But this depends on the service's readiness implementation. If a service reports ready *before* migrations complete (unusual but possible), the seed could fail.
5. **`tok_saga_approved` / `tok_declined`** are hard-coded. The payment-service side must recognize them. If payment-service renames its synthetic provider tokens, this script silently fails (though the DB assertions would catch the *result*).
6. **Keycloak 26.8.2 image** — the digest is pinned; if this exact image isn't available anymore (e.g., registry pruned), the script fails. Always test in a fresh environment before relying on it.
7. **`docker rm -f`** without `--volumes` — if `postgres:18.7` created an anonymous volume, it lingers. Not tested; potential disk leak over many local runs.

---

## File 28.3 — `scripts/verify_checkout_saga.py`

### Original (verbatim) — preserved exactly


```python
#!/usr/bin/env python3
"""Real full-HTTP checkout saga verification for reference 28.

Configures Keycloak over HTTP, runs success/decline/insufficient-stock HTTP flows
against three real running services, and checks PostgreSQL state/outbox directly.
"""
from pathlib import Path
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import subprocess

KEYCLOAK = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:18081"
ORDER = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:18093"
INVENTORY = sys.argv[3] if len(sys.argv) > 3 else "http://127.0.0.1:18091"
PAYMENT = sys.argv[4] if len(sys.argv) > 4 else "http://127.0.0.1:18092"
PG_CONTAINER = sys.argv[5] if len(sys.argv) > 5 else "ecom-saga-postgres"
REALM = "ecommerce"

def request(method, url, body=None, headers=None, expected=None):
    data = None
    if body is not None:
        if isinstance(body, (dict, list)):
            data = json.dumps(body).encode()
        else:
            data = body.encode() if isinstance(body, str) else body
    req_headers = dict(headers or {})
    req = urllib.request.Request(url, data=data, method=method, headers=req_headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status = resp.status
            text = resp.read().decode()
    except urllib.error.HTTPError as exc:
        status = exc.code
        text = exc.read().decode()
    if expected is not None and status not in expected:
        raise AssertionError(f"{method} {url} -> {status}, expected {expected}: {text}")
    return status, text

def json_call(method, url, body=None, headers=None, expected=(200, 201)):
    status, text = request(method, url, body=body, headers=headers, expected=expected)
    return status, (json.loads(text) if text.strip() else {})

def form(url, values, headers=None, expected=(200,)):
    data = urllib.parse.urlencode(values).encode()
    return request("POST", url, body=data, headers={**(headers or {}),
                   "Content-Type": "application/x-www-form-urlencoded"}, expected=expected)

def psql(db, sql):
    result = subprocess.run(
        ["docker", "exec", "-e", "PGPASSWORD=ecom", PG_CONTAINER,
         "psql", "-U", "ecom", "-d", db, "-t", "-A", "-c", sql],
        check=True, capture_output=True, text=True)
    return result.stdout.strip()

def wait_keycloak():
    deadline = time.time() + 120
    while time.time() < deadline:
        try:
            status, _ = request("GET", KEYCLOAK + "/realms/master")
            if status == 200:
                return
        except Exception:
            pass
        time.sleep(2)
    raise AssertionError("Keycloak did not become ready")

def configure_keycloak():
    wait_keycloak()
    status, body = form(KEYCLOAK + "/realms/master/protocol/openid-connect/token", {
        "grant_type": "password", "client_id": "admin-cli",
        "username": "admin", "password": "admin"})
    admin = json.loads(body)["access_token"]
    auth = {"Authorization": "Bearer " + admin, "Content-Type": "application/json"}
    request("POST", KEYCLOAK + "/admin/realms", body={"realm": REALM, "enabled": True},
            headers=auth, expected=(201, 409))
    for scope in ["orders.write", "orders.read.own", "orders.read.all",
                  "inventory.write", "payments.write"]:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={
            "name": scope, "protocol": "openid-connect",
            "attributes": {"include.in.token.scope": "true", "display.on.consent.screen": "false"}},
            headers=auth, expected=(201, 409))
    for audience in ["order-service", "inventory-service", "payment-service"]:
        # Client-scope audience mappers are evaluated for both password and service-account tokens.
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={
            "name": "aud-" + audience, "protocol": "openid-connect",
            "attributes": {"include.in.token.scope": "false", "display.on.consent.screen": "false"}},
            headers=auth, expected=(201, 409))
        _, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes",
                                 headers=auth, expected=(200,))
        scope_uuid = next(s["id"] for s in json.loads(scopes_text) if s["name"] == "aud-" + audience)
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes/{scope_uuid}/protocol-mappers/models",
                body={"name": "aud-" + audience, "protocol": "openid-connect",
                      "protocolMapper": "oidc-audience-mapper",
                      "config": {"included.client.audience": audience,
                                 "access.token.claim": "true", "id.token.claim": "false"}},
                headers=auth, expected=(201, 409))

    def create_client(client_id, public, secret, audience, scopes, service_account=False):
        client_mappers = []
        if client_id == "order-service":
            client_mappers.append({
                "name": "customer-id", "protocol": "openid-connect",
                "protocolMapper": "oidc-usermodel-property-mapper",
                "config": {"user.attribute": "username", "claim.name": "customer_id",
                           "jsonType.label": "String", "access.token.claim": "true",
                           "id.token.claim": "false"}})
        body = {
            "clientId": client_id, "enabled": True, "publicClient": public,
            "directAccessGrantsEnabled": not service_account,
            "serviceAccountsEnabled": service_account,
            "standardFlowEnabled": False, "protocol": "openid-connect",
            "optionalClientScopes": scopes, "defaultClientScopes": ["aud-" + audience],
            "protocolMappers": client_mappers, "fullScopeAllowed": True,
        }
        if secret is not None:
            body["secret"] = secret
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients", body=body,
                headers=auth, expected=(201, 409))

    create_client("order-service", True, None, "order-service",
                  ["orders.write", "orders.read.own", "orders.read.all"])
    create_client("order-inventory-client", False, "local-inventory-secret", "inventory-service",
                  ["inventory.write"], service_account=True)
    create_client("order-payment-client", False, "local-payment-secret", "payment-service",
                  ["payments.write"], service_account=True)
    # Audience mappers resolve included.client.audience against a real Keycloak client.
    for audience in ["inventory-service", "payment-service"]:
        request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients", body={
            "clientId": audience, "enabled": True, "publicClient": False,
            "standardFlowEnabled": False, "directAccessGrantsEnabled": False,
            "serviceAccountsEnabled": False, "protocol": "openid-connect"},
            headers=auth, expected=(201, 409))

    def assign_scope(client_id, scope_name, endpoint):
        req = urllib.request.Request(f"{KEYCLOAK}/admin/realms/{REALM}/clients?clientId="
                                     + urllib.parse.quote(client_id), headers=auth)
        with urllib.request.urlopen(req, timeout=15) as resp:
            client_uuid = json.loads(resp.read())[0]["id"]
        req = urllib.request.Request(f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=auth)
        with urllib.request.urlopen(req, timeout=15) as resp:
            scopes = json.loads(resp.read())
        scope_uuid = next(s["id"] for s in scopes if s["name"] == scope_name)
        request("PUT", f"{KEYCLOAK}/admin/realms/{REALM}/clients/{client_uuid}/{endpoint}/{scope_uuid}",
                headers=auth, expected=(204, 200, 400, 409))

    assign_scope("order-service", "aud-order-service", "default-client-scopes")
    for scope in ["orders.write", "orders.read.own", "orders.read.all"]:
        assign_scope("order-service", scope, "optional-client-scopes")
    assign_scope("order-inventory-client", "aud-inventory-service", "default-client-scopes")
    assign_scope("order-inventory-client", "inventory.write", "default-client-scopes")
    assign_scope("order-payment-client", "aud-payment-service", "default-client-scopes")
    assign_scope("order-payment-client", "payments.write", "default-client-scopes")
    request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/users", body={
        "username": "cust_saga", "enabled": True, "email": "cust_saga@example.invalid",
        "firstName": "Saga", "lastName": "Customer", "emailVerified": True,
        "credentials": [{"type": "password", "value": "customer-pass", "temporary": False}]},
        headers=auth, expected=(201, 409))

def customer_token():
    _, body = form(f"{KEYCLOAK}/realms/{REALM}/protocol/openid-connect/token", {
        "grant_type": "password", "client_id": "order-service",
        "username": "cust_saga", "password": "customer-pass",
        "scope": "openid orders.write orders.read.own orders.read.all"})
    return json.loads(body)["access_token"]

def post_order(token, idem, correlation, sku, qty, price=1299):
    return json_call("POST", ORDER + "/v1/orders", body={
        "customerRef": "cust_saga", "currency": "USD",
        "lines": [{"sku": sku, "quantity": qty, "unitPriceMinor": price}]},
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + token,
                 "Idempotency-Key": idem, "X-Correlation-Id": correlation},
        expected=(201, 409))

def main():
    configure_keycloak()
    token = customer_token()
    # success flow
    status, order = post_order(token, "saga-success-1", "corr-saga-success-1", "SKU-SAGA-1", 2)
    assert status == 201, order
    assert order["status"] == "CONFIRMED", order
    order_id = order["orderId"]
    assert order["version"] >= 1
    get_status, fetched = json_call("GET", ORDER + "/v1/orders/" + order_id,
                                    headers={"Authorization": "Bearer " + token})
    assert get_status == 200 and fetched["status"] == "CONFIRMED", fetched
    saga = psql("orders", "SELECT status || '|' || COALESCE(reservation_id,'') || '|' || COALESCE(payment_id,'') FROM checkout_sagas WHERE order_id='" + order_id + "'")
    parts = saga.split("|")
    assert parts[0] == "COMPLETED" and len(parts[1]) > 0 and len(parts[2]) > 0, saga
    outbox_types = psql("orders", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id='" + order_id + "'")
    assert "orders.order.placed.v1" in outbox_types and "orders.order.confirmed.v1" in outbox_types, outbox_types
    order_status = psql("orders", "SELECT status FROM orders WHERE id='" + order_id + "'")
    assert order_status == "CONFIRMED", order_status
    inv = psql("inventory", "SELECT status FROM reservations WHERE order_id='" + order_id + "'")
    assert inv == "COMMITTED", inv
    stock = psql("inventory", "SELECT on_hand_quantity || '|' || reserved_quantity || '|' || (on_hand_quantity - reserved_quantity) FROM stock_items WHERE sku='SKU-SAGA-1'")
    assert stock == "8|0|8", stock
    inv_outbox = psql("inventory", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id IN (SELECT id FROM reservations WHERE order_id='" + order_id + "')")
    assert "inventory.stock.reserved.v1" in inv_outbox, inv_outbox
    pay = psql("payments", "SELECT status || '|' || amount_minor FROM payment_transactions WHERE order_id='" + order_id + "'")
    assert pay == "CAPTURED|2598", pay
    pay_outbox = psql("payments", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id IN (SELECT id FROM payment_transactions WHERE order_id='" + order_id + "')")
    assert "payments.payment.authorized.v1" in pay_outbox and "payments.payment.captured.v1" in pay_outbox, pay_outbox
    # idempotent replay must not create second order/reservation/payment
    replay_status, replay = post_order(token, "saga-success-1", "corr-saga-replay-1", "SKU-SAGA-1", 2)
    assert replay_status == 201 and replay["orderId"] == order_id and replay["status"] == "CONFIRMED", replay
    assert psql("orders", "SELECT count(*) FROM orders WHERE customer_ref='cust_saga' AND idempotency_key='saga-success-1'") == "1"
    assert psql("inventory", "SELECT count(*) FROM reservations WHERE order_id='" + order_id + "'") == "1"
    assert psql("payments", "SELECT count(*) FROM payment_transactions WHERE order_id='" + order_id + "'") == "1"
    print("OK: success flow CONFIRMED with committed reservation, captured payment and placed+confirmed outbox")
    return order_id, token

def decline_flow(token):
    status, body = post_order(token, "saga-decline-1", "corr-saga-decline-1", "SKU-SAGA-1", 1)
    assert status == 409, (status, body)
    assert body.get("code") == "CHECKOUT_FAILED" and body.get("reasonCode") == "PROVIDER_DECLINED" and body.get("failedStep") == "PAYMENT", body
    order_id = psql("orders", "SELECT id FROM orders WHERE idempotency_key='saga-decline-1'")
    assert order_id.startswith("ord_"), order_id
    assert psql("orders", "SELECT status FROM orders WHERE id='" + order_id + "'") == "FAILED"
    outbox_types = psql("orders", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id='" + order_id + "'")
    assert "orders.order.placed.v1" in outbox_types and "orders.order.failed.v1" in outbox_types and "confirmed" not in outbox_types, outbox_types
    saga = psql("orders", "SELECT status || '|' || failure_reason || '|' || failed_step FROM checkout_sagas WHERE order_id='" + order_id + "'")
    assert saga == "COMPENSATED|PROVIDER_DECLINED|PAYMENT", saga
    inv = psql("inventory", "SELECT status FROM reservations WHERE order_id='" + order_id + "'")
    assert inv == "RELEASED", inv
    stock = psql("inventory", "SELECT on_hand_quantity || '|' || reserved_quantity || '|' || (on_hand_quantity - reserved_quantity) FROM stock_items WHERE sku='SKU-SAGA-1'")
    assert stock == "8|0|8", stock
    pay = psql("payments", "SELECT status FROM payment_transactions WHERE order_id='" + order_id + "'")
    assert pay == "FAILED", pay
    print("OK: declined payment compensated reservation RELEASED, order FAILED, failed outbox, HTTP 409")

def insufficient_flow(token):
    status, body = post_order(token, "saga-insufficient-1", "corr-saga-insufficient-1", "SKU-SAGA-1", 100)
    assert status == 409, (status, body)
    assert body.get("code") == "CHECKOUT_FAILED" and body.get("reasonCode") == "INSUFFICIENT_STOCK" and body.get("failedStep") == "INVENTORY", body
    order_id = psql("orders", "SELECT id FROM orders WHERE idempotency_key='saga-insufficient-1'")
    assert psql("orders", "SELECT status FROM orders WHERE id='" + order_id + "'") == "FAILED"
    assert psql("inventory", "SELECT count(*) FROM reservations WHERE order_id='" + order_id + "'") == "0"
    assert psql("payments", "SELECT count(*) FROM payment_transactions WHERE order_id='" + order_id + "'") == "0"
    saga = psql("orders", "SELECT status || '|' || failure_reason || '|' || failed_step FROM checkout_sagas WHERE order_id='" + order_id + "'")
    assert saga == "FAILED|INSUFFICIENT_STOCK|INVENTORY", saga
    outbox_types = psql("orders", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id='" + order_id + "'")
    assert "orders.order.failed.v1" in outbox_types, outbox_types
    print("OK: insufficient stock failed at INVENTORY without reservation/payment, order FAILED + failed outbox")

if __name__ == "__main__":
    _, tok = main()
    if len(sys.argv) > 6 and sys.argv[6] == "decline":
        decline_flow(tok)
    if len(sys.argv) > 6 and sys.argv[6] == "insufficient":
        insufficient_flow(tok)
```

### 🧒 Plain-English "what this file is"

It's the **director's script** — a Python program with **three jobs**:

1. **Set up Keycloak** (the auth server): create a realm, scopes, audience mappers, clients, service accounts, and a test user. Then mint a customer JWT.
2. **Drive three real HTTP flows** against the running services: 
   - **Success** — POST order, expect 201 CONFIRMED, then *verify* by querying Postgres: saga row, outbox rows, inventory reservation status, payment status, stock decrements.
   - **Decline** — POST order with a declined token, expect 409 with reason `PROVIDER_DECLINED`, then verify: order FAILED, saga COMPENSATED, reservation RELEASED, stock restored, payment FAILED.
   - **Insufficient stock** — POST order for qty 100, expect 409 `INSUFFICIENT_STOCK`, then verify: order FAILED, *no* reservation row, *no* payment row, saga FAILED.
3. **Verify idempotency** — re-POST the same success order with the same Idempotency-Key and confirm no duplicates.

### 🎭 Story to remember

**Story: "The Theatre Critic"**
After the Stage Manager (shell script) set up the play, the **Theatre Critic** (Python script) arrives with a checklist:
- **Before the show** — the Critic walks backstage to Keycloak and **stamps the credentials**: "You! You're the inventory-client. Here's your secret. You! You're the payment-client. You! You're a customer."
- **Act 1 (Success)** — Critic watches the play. When the curtain falls, Critic doesn't just clap — she **opens the ledgers** (Postgres) and checks: "Is there *exactly one* reservation? *Exactly one* payment? Is the saga row COMPLETED? Does the outbox list 'placed' AND 'confirmed' but NOT 'failed'? Did the stock go down by exactly 2?"
- **Replay trick** — Critic **asks for the same ticket twice** with the same stub number (`saga-success-1`). She verifies she didn't get billed twice and got the same order back.
- **Act 2 (Decline)** — The critic notes the 409 and the *reason*: `PROVIDER_DECLINED`, `PAYMENT`. Then she checks the ledgers again: reservation RELEASED, stock restored, saga COMPENSATED, order FAILED, payment FAILED, outbox has "placed" + "failed" but NOT "confirmed".
- **Act 3 (Insufficient stock)** — She orders 100 units of a 10-unit stock item. 409 with `INSUFFICIENT_STOCK`. Ledgers: **no** reservation row, **no** payment row, saga FAILED. That's the *opposite* of Act 2 — nothing was ever created to compensate.

### Line-by-line annotations (all original lines, each explained)

#### Docstring + imports

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `#!/usr/bin/env python3` | Shebang | Ensures `python3` regardless of the user's `python` alias |
| `"""..."""` docstring | Describes purpose | Documentation; not executed |
| `from pathlib import Path` | Stdlib path helper | Used in the heredoc; the script itself barely uses it — **honest note:** `Path` is imported but not used directly in the main file (used only by the inline Python in File 28.2's heredoc). Harmless. |
| `import json` | JSON parse/serialize | Parses responses, builds request bodies |
| `import sys` | `sys.argv` | Reads positional args |
| `import time` | `time.time()`, `time.sleep()` | Deadline polling for Keycloak |
| `import urllib.error` | `HTTPError` exception | **`urllib.request` raises on non-2xx** — you need `HTTPError` to inspect 4xx responses (like 409) instead of crashing |
| `import urllib.parse` | `urlencode`, `quote` | For form bodies and URL-safe query params |
| `import urllib.request` | `Request`, `urlopen` | **Stdlib HTTP client — no third-party `requests`** dependency. Trade-off: less ergonomic; upside: nothing to pip-install |
| `import subprocess` | Run `docker exec ... psql` | **DB assertions run via docker exec** — no psycopg2, no JDBC — the *same* psql the shell script used |

**Why no `requests` library?** Because `verify-checkout-saga.sh` invokes `python3` from the system Python — no venv. Using stdlib `urllib` means zero installs. Trade-off: `urllib` is more verbose (must build `Request` objects, handle `HTTPError` explicitly). This is deliberate minimalism.

#### Module-level configuration

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `KEYCLOAK = sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:18081"` | 1st arg or default | **Enables both direct run and heredoc-import**. When the parent shell's heredoc resets `sys.argv` to just the script path, this defaults to `http://127.0.0.1:18081`. When invoked normally with 5 args, it's overridden. |
| `ORDER = sys.argv[2] if len(sys.argv) > 2 else "http://127.0.0.1:18093"` | Same pattern | — |
| `INVENTORY = sys.argv[3] ... else "http://127.0.0.1:18091"` | Same | — |
| `PAYMENT = sys.argv[4] ... else "http://127.0.0.1:18092"` | Same | — |
| `PG_CONTAINER = sys.argv[5] ... else "ecom-saga-postgres"` | Same | — |
| `REALM = "ecommerce"` | Hard-coded realm name | Matches `OAUTH_ISSUER=".../realms/ecommerce"` in File 28.2 |

#### `request()` — the HTTP primitive

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def request(method, url, body=None, headers=None, expected=None):` | Generic HTTP function | Central place for all HTTP; catches errors, normalizes response |
| `data = None` | Default body is "no body" | — |
| `if body is not None:` | Only process if body provided | — |
| `if isinstance(body, (dict, list)):` | If dict/list → JSON | Auto-serializes JSON |
| `data = json.dumps(body).encode()` | JSON → UTF-8 bytes | `urllib` needs bytes |
| `else:` | Else it's a string/bytes | — |
| `data = body.encode() if isinstance(body, str) else body` | String → bytes; bytes pass through | Handles both `form()`'s urlencoded string and raw bytes |
| `req_headers = dict(headers or {})` | Copy headers dict or empty | **Why copy?** Avoid mutating caller's dict. |
| `req = urllib.request.Request(url, data=data, method=method, headers=req_headers)` | Build request | — |
| `try:` | Try block | — |
| `with urllib.request.urlopen(req, timeout=15) as resp:` | Open, 15s timeout | **15s timeout** — important! Without it, a stuck service hangs the whole script forever. |
| `status = resp.status` | HTTP status | — |
| `text = resp.read().decode()` | Response body as text | — |
| `except urllib.error.HTTPError as exc:` | **Catch non-2xx** | `urlopen` raises on 4xx/5xx. Without this, a 409 would crash the script instead of being inspected |
| `status = exc.code` | — | — |
| `text = exc.read().decode()` | — | — |
| `if expected is not None and status not in expected:` | Assertion check | — |
| `raise AssertionError(f"{method} {url} -> {status}, expected {expected}: {text}")` | **Fail with clear message** | Includes method, URL, actual status, expected statuses, and response body — debugging-friendly |
| `return status, text` | Return both | Caller decides how to parse |

**The `expected` pattern explained:** Many HTTP helpers hide errors. Here, `expected=(201, 409)` means "either of these is acceptable; anything else is a bug and should fail loudly." This is critical because the decline flow *expects* a 409 — if it got 500 instead, we want the script to *fail*, not silently continue.

#### `json_call()` and `form()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def json_call(method, url, body=None, headers=None, expected=(200, 201)):` | JSON request+response helper | Default `expected` = 200 or 201 — typical for REST |
| `status, text = request(method, url, body=body, headers=headers, expected=expected)` | Delegate to `request` | — |
| `return status, (json.loads(text) if text.strip() else {})` | Parse body if present | **`{}`** fallback — some responses (204 No Content) have empty body; without this, `json.loads("")` would crash |
| `def form(url, values, headers=None, expected=(200,)):` | Form-encoded POST helper | For OAuth token endpoints which use `application/x-www-form-urlencoded` |
| `data = urllib.parse.urlencode(values).encode()` | Encode dict as `k=v&k2=v2` | **Form-encoding is not JSON** — token endpoints demand this |
| `return request("POST", url, body=data, headers={**(headers or {}), "Content-Type": "application/x-www-form-urlencoded"}, expected=expected)` | POST with form Content-Type | `**{...}` merges any caller headers with Content-Type — caller can still override |

**Why the form helper?** Because OAuth2 token endpoints (`/protocol/openid-connect/token`) and the Keycloak admin token endpoint both use **form-encoded** bodies, not JSON. This is per RFC 6749. If you sent JSON, you'd get a 400 from Keycloak.

#### `psql()` — DB assertion helper

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def psql(db, sql):` | Run SQL, return text | — |
| `result = subprocess.run(` | Spawn subprocess | — |
| `["docker", "exec", "-e", "PGPASSWORD=ecom", PG_CONTAINER,` | docker exec into Postgres | **`-e PGPASSWORD=ecom`** — password never appears in the process list (`ps aux`), safer than `psql ... -W` or a connstring |
| `"psql", "-U", "ecom", "-d", db, "-t", "-A", "-c", sql],` | Invoke psql | **`-t`** = tuples only (no headers, no row count). **`-A`** = unaligned (tab-separated, no padding). **`-c`** = command string. Result: clean machine-parseable output |
| `check=True, capture_output=True, text=True)` | **Fail if psql fails; capture stdout; text mode** | `check=True` → `CalledProcessError` if exit != 0 → propagates up → test fails. `capture_output=True` prevents psql output from polluting the script's stdout. `text=True` → strings, not bytes |
| `return result.stdout.strip()` | Trim trailing newline | Without `.strip()`, comparisons like `== "8|0|8"` would fail because of a trailing `\n` |

**Why `docker exec` instead of a Python DB driver?** Zero-install policy: no `psycopg2`, no `asyncpg`. Uses the exact same tool the shell script uses. **Cost:** harder to parameterize (the SQL uses string concat — see security note below).

**⚠️ SQL injection note (honest):** The SQL in this file uses string concatenation like `... WHERE order_id='" + order_id + "'"`. This is **technically SQL injection**, but here it's fine because `order_id` comes from the API response of our own service (not from untrusted input). It would be wrong to copy this pattern into any endpoint that echoes user input. Flagging so nobody mimics it in production code.

#### `wait_keycloak()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def wait_keycloak():` | Poll until Keycloak responds | — |
| `deadline = time.time() + 120` | 2-minute budget | — |
| `while time.time() < deadline:` | Loop until deadline | — |
| `try:` | Try block | — |
| `status, _ = request("GET", KEYCLOAK + "/realms/master")` | Hit master realm | — |
| `if status == 200:` | Ready | — |
| `return` | Exit success | — |
| `except Exception:` | **Catch everything** | During startup, network errors, JSON errors, 500s — all mean "not ready yet". Broad catch here is deliberate |
| `pass` | Continue | — |
| `time.sleep(2)` | Wait 2s | Keycloak takes ~20-40s to start; polling every 2s is fine |
| `raise AssertionError("Keycloak did not become ready")` | Give up | Loud failure if timeout |

#### `configure_keycloak()` — the big one

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def configure_keycloak():` | Idempotent Keycloak setup | — |
| `wait_keycloak()` | Ensure ready | — |
| `status, body = form(KEYCLOAK + "/realms/master/protocol/openid-connect/token", {` | Get admin token | — |
| `"grant_type": "password", "client_id": "admin-cli",` | Password grant with built-in `admin-cli` client | **`admin-cli` is Keycloak's built-in admin client** — always present |
| `"username": "admin", "password": "admin"})` | Admin creds (matching env in File 28.2) | — |
| `admin = json.loads(body)["access_token"]` | Extract admin token | — |
| `auth = {"Authorization": "Bearer " + admin, "Content-Type": "application/json"}` | Reusable admin headers | — |
| `request("POST", KEYCLOAK + "/admin/realms", body={"realm": REALM, "enabled": True},` | Create realm | — |
| `headers=auth, expected=(201, 409))` | **201 = created; 409 = already exists** | This is the **idempotency trick** — re-running is safe |
| `for scope in ["orders.write", "orders.read.own", "orders.read.all",` | Loop over 5 scopes | — |
| `"inventory.write", "payments.write"]:` | Continue list | — |
| `request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={` | Create each scope | — |
| `"name": scope, "protocol": "openid-connect",` | Name + protocol | — |
| `"attributes": {"include.in.token.scope": "true", "display.on.consent.screen": "false"}},` | **`include.in.token.scope: true`** → scope appears in the token's `scope` claim | `display.on.consent.screen: false` → no consent UI (irrelevant for service-account tokens, but tidy) |
| `headers=auth, expected=(201, 409))` | Idempotent | — |
| `for audience in ["order-service", "inventory-service", "payment-service"]:` | Loop over 3 audience values | — |
| `# Client-scope audience mappers are evaluated for both password and service-account tokens.` | Comment | **Explains a non-obvious Keycloak behavior**: audience mappers on *client scopes* apply regardless of grant type. This is why they made *client-scope* mappers, not client-level mappers — because both password grants (customer) and service-account grants (order→inventory) need the audience claim. |
| `request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", body={` | Create `aud-<audience>` scope | — |
| `"name": "aud-" + audience, "protocol": "openid-connect",` | Name like `aud-inventory-service` | — |
| `"attributes": {"include.in.token.scope": "false", "display.on.consent.screen": "false"}},` | **`include.in.token.scope: false`** | **Why false?** We don't want the scope name in the `scope` claim (that would clutter); we want the *mapper* to write the audience. |
| `headers=auth, expected=(201, 409))` | Idempotent | — |
| `_, scopes_text = request("GET", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes",` | Fetch all scopes | — |
| `headers=auth, expected=(200,))` | 200 required | — |
| `scope_uuid = next(s["id"] for s in json.loads(scopes_text) if s["name"] == "aud-" + audience)` | **Find the UUID** | Keycloak admin API identifies scopes by UUID, not name. `next(...)` = find first matching |
| `request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes/{scope_uuid}/protocol-mappers/models",` | Add mapper | — |
| `body={"name": "aud-" + audience, "protocol": "openid-connect",` | Mapper name | — |
| `"protocolMapper": "oidc-audience-mapper",` | **The magic type** — writes `aud` claim | — |
| `"config": {"included.client.audience": audience,` | Add this value to `aud` | — |
| `"access.token.claim": "true", "id.token.claim": "false"}},` | **Only access tokens, not ID tokens** | `aud` in access tokens is what Spring Security checks; ID tokens aren't used for service calls |
| `headers=auth, expected=(201, 409))` | Idempotent | — |

**Nested function `create_client()`:**

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def create_client(client_id, public, secret, audience, scopes, service_account=False):` | Create a Keycloak client | — |
| `client_mappers = []` | Start mapper list | — |
| `if client_id == "order-service":` | Special-case customer client | — |
| `client_mappers.append({` | Add customer_id mapper | — |
| `"name": "customer-id", "protocol": "openid-connect",` | Mapper name | — |
| `"protocolMapper": "oidc-usermodel-property-mapper",` | Copy user attribute → claim | — |
| `"config": {"user.attribute": "username", "claim.name": "customer_id",` | **Map `username` → `customer_id`** | The service reads `customer_id` claim to know who the user is (OrderActor) |
| `"jsonType.label": "String", "access.token.claim": "true",` | Claim as string | — |
| `"id.token.claim": "false"}})` | Access token only | — |
| `body = {` | Build client body | — |
| `"clientId": client_id, "enabled": True, "publicClient": public,` | Core fields | `public=True` for browser-style clients; `False` for confidential (has secret) |
| `"directAccessGrantsEnabled": not service_account,` | **Password grant allowed for public, not for service accounts** | Service accounts don't do password grants; they do client_credentials |
| `"serviceAccountsEnabled": service_account,` | Client-credentials on/off | — |
| `"standardFlowEnabled": False, "protocol": "openid-connect",` | No browser redirect flow | — |
| `"optionalClientScopes": scopes, "defaultClientScopes": ["aud-" + audience],` | **Scopes as optional, audience as default** | Optional = token can request them; default = always included |
| `"protocolMappers": client_mappers, "fullScopeAllowed": True,` | Attach mappers, allow full scope | — |
| `}` | End body | — |
| `if secret is not None:` | Only add secret for confidential clients | — |
| `body["secret"] = secret` | Set secret | — |
| `request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients", body=body,` | Create client | — |
| `headers=auth, expected=(201, 409))` | Idempotent | — |

**The 3 client creations:**

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `create_client("order-service", True, None, "order-service",` | Public client for customers | — |
| `["orders.write", "orders.read.own", "orders.read.all"])` | 3 optional scopes | — |
| `create_client("order-inventory-client", False, "local-inventory-secret", "inventory-service",` | Confidential service-account client | The order service uses this to call inventory |
| `["inventory.write"], service_account=True)` | Only `inventory.write` + service account | — |
| `create_client("order-payment-client", False, "local-payment-secret", "payment-service",` | Payment client | — |
| `["payments.write"], service_account=True)` | Only `payments.write` | — |
| `# Audience mappers resolve included.client.audience against a real Keycloak client.` | **Critical comment** | The audience mapper needs the `included.client.audience` string to match an **actual Keycloak client** in the realm. If `inventory-service` isn't a client, the mapper silently fails to add the audience. This comment explains why the *dummy* clients below are created. **This is a real Keycloak gotcha** and the author documents it. |
| `for audience in ["inventory-service", "payment-service"]:` | Create dummy audience clients | — |
| `request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/clients", body={` | Create client | — |
| `"clientId": audience, "enabled": True, "publicClient": False,` | Confidential, no secret | — |
| `"standardFlowEnabled": False, "directAccessGrantsEnabled": False,` | No flows | — |
| `"serviceAccountsEnabled": False, "protocol": "openid-connect"},` | No service account | These are just audience *targets* — nobody logs in as them |
| `headers=auth, expected=(201, 409))` | Idempotent | — |

**`assign_scope` helper + assignments:**

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def assign_scope(client_id, scope_name, endpoint):` | Attach scope to client | — |
| `req = urllib.request.Request(f"{KEYCLOAK}/admin/realms/{REALM}/clients?clientId="` | Query client | — |
| `+ urllib.parse.quote(client_id), headers=auth)` | URL-encode | — |
| `with urllib.request.urlopen(req, timeout=15) as resp:` | Fetch | — |
| `client_uuid = json.loads(resp.read())[0]["id"]` | **`[0]`** = first match; Keycloak returns an array | — |
| `req = urllib.request.Request(f"{KEYCLOAK}/admin/realms/{REALM}/client-scopes", headers=auth)` | Fetch scopes | — |
| `with urllib.request.urlopen(req, timeout=15) as resp:` | — | — |
| `scopes = json.loads(resp.read())` | — | — |
| `scope_uuid = next(s["id"] for s in scopes if s["name"] == scope_name)` | Find scope UUID | — |
| `request("PUT", f"{KEYCLOAK}/admin/realms/{REALM}/clients/{client_uuid}/{endpoint}/{scope_uuid}",` | Add scope | **`PUT /clients/{id}/{endpoint}/{scopeId}`** — the standard Keycloak admin API for scope assignment. `endpoint` is either `default-client-scopes` or `optional-client-scopes` |
| `headers=auth, expected=(204, 200, 400, 409))` | **Very permissive** | 204=success, 200=already, 400=Keycloak quirk (sometimes), 409=duplicate — accepting all is lenient for idempotency. **Honest concern:** accepting 400 might hide a *real* bug. The author traded strictness for idempotency. |
| `assign_scope("order-service", "aud-order-service", "default-client-scopes")` | Customer client gets its audience | — |
| `for scope in ["orders.write", "orders.read.own", "orders.read.all"]:` | 3 optional scopes | — |
| `assign_scope("order-service", scope, "optional-client-scopes")` | — | — |
| `assign_scope("order-inventory-client", "aud-inventory-service", "default-client-scopes")` | **The critical one** — order→inventory calls need `aud=inventory-service` | This is *why* the token gets accepted by inventory service |
| `assign_scope("order-inventory-client", "inventory.write", "default-client-scopes")` | Function scope | — |
| `assign_scope("order-payment-client", "aud-payment-service", "default-client-scopes")` | Payment audience | — |
| `assign_scope("order-payment-client", "payments.write", "default-client-scopes")` | Payment function scope | — |
| `request("POST", f"{KEYCLOAK}/admin/realms/{REALM}/users", body={` | Create customer user | — |
| `"username": "cust_saga", "enabled": True, "email": "cust_saga@example.invalid",` | User fields | `.invalid` is RFC 2606 — guaranteed non-routable, won't accidentally send email |
| `"firstName": "Saga", "lastName": "Customer", "emailVerified": True,` | Filler fields | Keycloak user creation may require emailVerified in some setups |
| `"credentials": [{"type": "password", "value": "customer-pass", "temporary": False}]},` | Password + not temporary | `temporary: False` means not forced to change at login — **required for scripted logins** |
| `headers=auth, expected=(201, 409))` | Idempotent | — |

#### `customer_token()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def customer_token():` | Mint a customer JWT | — |
| `_, body = form(f"{KEYCLOAK}/realms/{REALM}/protocol/openid-connect/token", {` | Password grant | — |
| `"grant_type": "password", "client_id": "order-service",` | Password grant on public client | — |
| `"username": "cust_saga", "password": "customer-pass",` | Credentials | — |
| `"scope": "openid orders.write orders.read.own orders.read.all"})` | Request 4 scopes | **All requested scopes must be in the client's optional list** — that's why `assign_scope(..., "optional-client-scopes")` was called above |
| `return json.loads(body)["access_token"]` | Return token | — |

#### `post_order()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def post_order(token, idem, correlation, sku, qty, price=1299):` | Create an order | — |
| `return json_call("POST", ORDER + "/v1/orders", body={` | POST body | — |
| `"customerRef": "cust_saga", "currency": "USD",` | Customer ref | Matches the JWT's `customer_id` claim (which is `cust_saga`) — the service *asserts* this match, otherwise 403 |
| `"lines": [{"sku": sku, "quantity": qty, "unitPriceMinor": price}]},` | Single line | — |
| `headers={"Content-Type": "application/json", "Authorization": "Bearer " + token,` | Headers | — |
| `"Idempotency-Key": idem, "X-Correlation-Id": correlation},` | **Idempotency + correlation** | Stable key for dedupe; correlation id propagated through logs/events |
| `expected=(201, 409))` | **Expect 201 or 409** | 201 for success, 409 for decline/insufficient — both expected outcomes |

#### `main()` — the success flow + assertions

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def main():` | Success flow | — |
| `configure_keycloak()` | Idempotent setup | — |
| `token = customer_token()` | Get customer JWT | — |
| `# success flow` | Comment | — |
| `status, order = post_order(token, "saga-success-1", "corr-saga-success-1", "SKU-SAGA-1", 2)` | POST order for qty 2 | — |
| `assert status == 201, order` | Expect 201 | — |
| `assert order["status"] == "CONFIRMED", order` | Expect CONFIRMED (not PENDING) | **The core of this slice: the synchronous saga must complete before returning 201** |
| `order_id = order["orderId"]` | Capture order id | — |
| `assert order["version"] >= 1` | **Version must advance** | The persistence layer bumps version on each state transition. If version stayed 0, something didn't commit |
| `get_status, fetched = json_call("GET", ORDER + "/v1/orders/" + order_id,` | Re-fetch via GET | **Independent path** — if POST returned CONFIRMED but DB has PENDING, GET catches it |
| `headers={"Authorization": "Bearer " + token})` | Authorized fetch | — |
| `assert get_status == 200 and fetched["status"] == "CONFIRMED", fetched` | GET returns CONFIRMED | — |
| `saga = psql("orders", "SELECT status \|\| '\|' \|\| COALESCE(reservation_id,'') \|\| '\|' \|\| COALESCE(payment_id,'') FROM checkout_sagas WHERE order_id='" + order_id + "'")` | **Saga row + ids** | `\|\|` is SQL string concat; `COALESCE(...,'')` avoids NULL→null string |
| `parts = saga.split("\|")` | Split by pipe | — |
| `assert parts[0] == "COMPLETED" and len(parts[1]) > 0 and len(parts[2]) > 0, saga` | **Saga COMPLETED + both IDs present** | Proves reservation AND payment happened and were recorded |
| `outbox_types = psql("orders", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id='" + order_id + "'")` | **All outbox event types, sorted** | `string_agg` concatenates them |
| `assert "orders.order.placed.v1" in outbox_types and "orders.order.confirmed.v1" in outbox_types, outbox_types` | Both placed + confirmed events exist | **The exact contract**: an order produces one placed event at creation and one confirmed event on saga success |
| `order_status = psql("orders", "SELECT status FROM orders WHERE id='" + order_id + "'")` | Direct DB check | — |
| `assert order_status == "CONFIRMED", order_status` | DB says CONFIRMED | — |
| `inv = psql("inventory", "SELECT status FROM reservations WHERE order_id='" + order_id + "'")` | Reservation status | — |
| `assert inv == "COMMITTED", inv` | **COMMITTED, not HELD** | Critical: reserve→commit happened. If still HELD, the commit call didn't complete |
| `stock = psql("inventory", "SELECT on_hand_quantity \|\| '\|' \|\| reserved_quantity \|\| '\|' \|\| (on_hand_quantity - reserved_quantity) FROM stock_items WHERE sku='SKU-SAGA-1'")` | Stock arithmetic | — |
| `assert stock == "8\|0\|8", stock` | **10 - 2 = 8**; reserved back to 0; available = 8 | This is **precise arithmetic** — catches off-by-one bugs in reserve/commit |
| `inv_outbox = psql("inventory", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id IN (SELECT id FROM reservations WHERE order_id='" + order_id + "')")` | Inventory outbox for this reservation | **Uses a subquery** because inventory's outbox aggregate_id is the reservation id, not the order id |
| `assert "inventory.stock.reserved.v1" in inv_outbox, inv_outbox` | At least the reserved event | Note: commit event type not asserted — perhaps it's named differently or not in scope |
| `pay = psql("payments", "SELECT status \|\| '\|' \|\| amount_minor FROM payment_transactions WHERE order_id='" + order_id + "'")` | Payment status+amount | — |
| `assert pay == "CAPTURED\|2598", pay` | **CAPTURED for exactly 2598** | 2 × 1299 = 2598 — verifies amount calculation end-to-end |
| `pay_outbox = psql("payments", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id IN (SELECT id FROM payment_transactions WHERE order_id='" + order_id + "')")` | Payment outbox | — |
| `assert "payments.payment.authorized.v1" in pay_outbox and "payments.payment.captured.v1" in pay_outbox, pay_outbox` | **Both authorized + captured** | Because `capture: true` was sent in the payment request |
| `# idempotent replay must not create second order/reservation/payment` | Comment | — |
| `replay_status, replay = post_order(token, "saga-success-1", "corr-saga-replay-1", "SKU-SAGA-1", 2)` | **Re-POST with SAME Idempotency-Key** | — |
| `assert replay_status == 201 and replay["orderId"] == order_id and replay["status"] == "CONFIRMED", replay` | Same orderId, still 201 CONFIRMED | **The idempotency contract**: replay returns the same response, doesn't create new rows |
| `assert psql("orders", "SELECT count(*) FROM orders WHERE customer_ref='cust_saga' AND idempotency_key='saga-success-1'") == "1"` | Exactly one order row | — |
| `assert psql("inventory", "SELECT count(*) FROM reservations WHERE order_id='" + order_id + "'") == "1"` | Exactly one reservation | — |
| `assert psql("payments", "SELECT count(*) FROM payment_transactions WHERE order_id='" + order_id + "'") == "1"` | Exactly one payment | **The proof of no double-charge** |
| `print("OK: success flow CONFIRMED with committed reservation, captured payment and placed+confirmed outbox")` | Success message | — |
| `return order_id, token` | Return for downstream use | — |

**Why `"confirmed" not in outbox_types` in decline_flow but no equivalent here?** Because in the success flow, confirmed *is* expected. In the decline flow (below), we *must not* have confirmed. Different assertions for different expected states.

#### `decline_flow()` — the payment decline + compensation

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def decline_flow(token):` | Test declined payment | — |
| `status, body = post_order(token, "saga-decline-1", "corr-saga-decline-1", "SKU-SAGA-1", 1)` | Order qty 1 | — |
| `assert status == 409, (status, body)` | **Expect 409** | The order failed |
| `assert body.get("code") == "CHECKOUT_FAILED" and body.get("reasonCode") == "PROVIDER_DECLINED" and body.get("failedStep") == "PAYMENT", body` | **Problem detail has all three fields** | This is the RFC 9457 shape — `code` at top level, `reasonCode`+`failedStep` as extra properties (see File 28.19's handler) |
| `order_id = psql("orders", "SELECT id FROM orders WHERE idempotency_key='saga-decline-1'")` | **Look up order id by idempotency key** | The 409 response body doesn't include the orderId — we find it via the idempotency key from DB |
| `assert order_id.startswith("ord_"), order_id` | Order id format | Ensures a real order was created, not an error string |
| `assert psql("orders", "SELECT status FROM orders WHERE id='" + order_id + "'") == "FAILED"` | **Order is FAILED** | The "terminal HTTP failure still leaves the order persisted as FAILED" contract |
| `outbox_types = psql("orders", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id='" + order_id + "'")` | Outbox events | — |
| `assert "orders.order.placed.v1" in outbox_types and "orders.order.failed.v1" in outbox_types and "confirmed" not in outbox_types, outbox_types` | **placed + failed, NOT confirmed** | The exact failure path contract |
| `saga = psql("orders", "SELECT status \|\| '\|' \|\| failure_reason \|\| '\|' \|\| failed_step FROM checkout_sagas WHERE order_id='" + order_id + "'")` | Saga state | — |
| `assert saga == "COMPENSATED\|PROVIDER_DECLINED\|PAYMENT", saga` | **COMPENSATED** (not FAILED) | **This is important**: when the failure is *after* something was already done (reserve succeeded), we must **compensate**. So `COMPENSATED`, not `FAILED`. The distinction matters because `FAILED` means "nothing needed cleanup" (like insufficient stock at step 1) |
| `inv = psql("inventory", "SELECT status FROM reservations WHERE order_id='" + order_id + "'")` | Reservation status | — |
| `assert inv == "RELEASED", inv` | **RELEASED — compensation ran** | — |
| `stock = psql("inventory", "SELECT on_hand_quantity \|\| '\|' \|\| reserved_quantity \|\| '\|' \|\| (on_hand_quantity - reserved_quantity) FROM stock_items WHERE sku='SKU-SAGA-1'")` | Stock check | — |
| `assert stock == "8\|0\|8", stock` | **Stock restored to 8** | Since previous success flow took 2, stock is 8. This decline flow reserved 1 and released it — so stock should still be 8 (net zero for this flow). **Proves release worked** |
| `pay = psql("payments", "SELECT status FROM payment_transactions WHERE order_id='" + order_id + "'")` | Payment status | — |
| `assert pay == "FAILED", pay` | **Payment record exists, status FAILED** | The payment service wrote a failed transaction — not a silent no-op |
| `print("OK: declined payment compensated reservation RELEASED, order FAILED, failed outbox, HTTP 409")` | Success message | — |

**Notice the ordering dependency**: this test relies on the success flow having already consumed 2 units (10→8). If you ran decline first, stock would be 10 and this assertion `== "8|0|8"` would fail. That's why the shell script runs `main()` (success) *before* `decline_flow`. **Order matters** — this is a subtle coupling worth noting.

#### `insufficient_flow()` — the insufficient stock path

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `def insufficient_flow(token):` | Test insufficient stock | — |
| `status, body = post_order(token, "saga-insufficient-1", "corr-saga-insufficient-1", "SKU-SAGA-1", 100)` | **Order qty 100** | Only 8 in stock → insufficient |
| `assert status == 409, (status, body)` | Expect 409 | — |
| `assert body.get("code") == "CHECKOUT_FAILED" and body.get("reasonCode") == "INSUFFICIENT_STOCK" and body.get("failedStep") == "INVENTORY", body` | Correct error fields | — |
| `order_id = psql("orders", "SELECT id FROM orders WHERE idempotency_key='saga-insufficient-1'")` | Look up order id | — |
| `assert psql("orders", "SELECT status FROM orders WHERE id='" + order_id + "'") == "FAILED"` | Order FAILED | — |
| `assert psql("inventory", "SELECT count(*) FROM reservations WHERE order_id='" + order_id + "'") == "0"` | **NO reservation row** | **This is the difference from decline**: inventory rejected at step 1, so nothing was ever created → nothing to compensate → no reservation row exists at all (not even RELEASED) |
| `assert psql("payments", "SELECT count(*) FROM payment_transactions WHERE order_id='" + order_id + "'") == "0"` | **NO payment row** | Same — we never reached payment |
| `saga = psql("orders", "SELECT status \|\| '\|' \|\| failure_reason \|\| '\|' \|\| failed_step FROM checkout_sagas WHERE order_id='" + order_id + "'")` | Saga state | — |
| `assert saga == "FAILED\|INSUFFICIENT_STOCK\|INVENTORY", saga` | **FAILED, not COMPENSATED** | **Key distinction**: nothing to compensate → saga ends as `FAILED` (not `COMPENSATED`). Compare: decline flow ends as `COMPENSATED` |
| `outbox_types = psql("orders", "SELECT string_agg(event_type, ',' ORDER BY event_type) FROM outbox WHERE aggregate_id='" + order_id + "'")` | Outbox | — |
| `assert "orders.order.failed.v1" in outbox_types, outbox_types` | Failed event exists | (Note: this doesn't check `placed` in the assertion, but placed is written at order creation so it's there) |
| `print("OK: insufficient stock failed at INVENTORY without reservation/payment, order FAILED + failed outbox")` | Success message | — |

#### `__main__` block

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `if __name__ == "__main__":` | Only when run directly | **Critical**: when File 28.2 imports this module via heredoc, `__name__` is `"saga_verify"` (from `spec_from_file_location("saga_verify", ...)`), not `"__main__"` — so this block doesn't run. Only the explicit `mod.configure_keycloak()`, `mod.customer_token()`, etc. run. This is how the shell script *controls* which flows run |
| `_, tok = main()` | Run success flow | — |
| `if len(sys.argv) > 6 and sys.argv[6] == "decline":` | **Optional 6th arg "decline"** | CLI mode: run only decline after success |
| `decline_flow(tok)` | — | — |
| `if len(sys.argv) > 6 and sys.argv[6] == "insufficient":` | Optional 6th arg "insufficient" | — |
| `insufficient_flow(tok)` | — | — |

**Why the two modes?** Two ways the script can be run:
1. **As a standalone CLI** (from File 28.2's first call): `python3 verify_checkout_saga.py keycloak order inv pay pg` → runs `main()` (success flow) + whatever 6th arg says. In the shell script's first call there's no 6th arg, so only success runs.
2. **As an imported module** (from File 28.2's heredoc): `mod.configure_keycloak()`, `mod.customer_token()`, `mod.decline_flow(token)`, `mod.insufficient_flow(token)` — no `__main__` block runs; the shell script chooses which functions to call.

The **second mode exists because the decline flow needs the order-service restarted with `tok_declined`** — that restart happens *between* the two invocations. So the shell script does: (1) start order with approved → call `main()` → (2) restart order with declined → call `decline_flow()` + `insufficient_flow()`.

### 🔑 Usecases for this script (end-user perspective)

| Usecase | What the script does |
|---|---|
| "Does checkout actually work end to end?" | `main()` proves it with 201 + DB assertions across 3 databases |
| "What happens when payment declines?" | `decline_flow()` proves compensation releases stock and writes failed event |
| "What happens when the item is out of stock?" | `insufficient_flow()` proves we fail at step 1 with no side effects |
| "Can we safely retry the same order?" | Replay in `main()` proves idempotency |
| "Did the events fire with correct shapes/names?" | Outbox assertions verify event types |
| "Did amounts calculate correctly?" | `pay == "CAPTURED|2598"` verifies 2 × 1299 |

### ⚠️ Honest gaps / subtle risks in this file

1. **SQL string concatenation** (`"...'" + order_id + "'"`) — technically injection-prone, safe here because inputs are trusted. Not a pattern to copy into production code.
2. **Stock assertions depend on run order** — `decline_flow` expects stock 8 because `main()` consumed 2. Run decline first → fails. **Not a bug, but a coupling.** If you add parallel test runs, this breaks.
3. **`assign_scope` accepts 400 and 409** — too permissive? A 400 could indicate a bug (malformed scope). The author accepts it for idempotency. Minor risk of silent misconfiguration.
4. **`wait_keycloak` swallows all exceptions** including KeyboardInterrupt? No — `except Exception` doesn't catch `KeyboardInterrupt`/`SystemExit` (they inherit from `BaseException`), so Ctrl+C still stops it. OK.
5. **`main()` success message says "placed+confirmed outbox"** but the assertion only checks *both are present*, not that they're *in order* or *exactly once*. Two placed events (if there were a bug) would still pass the `in` check. **Minor gap:** no count check on outbox rows for the success flow.
6. **`post_order` sends `unitPriceMinor=1299` hard-coded** in the signature default. If the product price changes in the DB, the payment amount assertion `CAPTURED|2598` still expects 2598. Fine for this test (price is passed in the request and respected by the service).
7. **Idempotency keys are hard-coded** (`saga-success-1`, etc.). If a previous failed run left a row for that key, the second run's `main()` might hit idempotency conflict unless the DB is fresh. The shell script creates a fresh Postgres container each run — so this is only an issue if you manually re-run against a persistent DB.
8. **`urllib` doesn't honor `HTTP_PROXY`** by default the way `requests` does. If your environment requires a proxy, this script won't route through it. In CI (direct internet to localhost), fine.
9. **No HTTPS verification** — the URLs are `http://` (localhost). If a service later enforces HTTPS, `urllib` would fail with certificate errors. Not an issue for this local-only script.
10. **`configure_keycloak()` is idempotent but doesn't verify *existing* config** — if a previous run configured a client wrongly (e.g., wrong secret), 409 means "already exists" and the script won't fix it. In a fresh container this is fine; against an existing Keycloak, you'd need manual cleanup.

---

## Turn-2 wrap-up: memory hooks + checkpoints before Turn 3

### 🧠 Memory hooks for these 3 files

1. **CI = "Four Guards at the Castle Gate"** — wrapper → build → contracts → saga.
2. **`SAGA_SKIP_BUILD='1'` = "the jars are already in the oven"** — don't build twice.
3. **Shell script = "Stage Manager"** — hires actors (containers), waits at the door (`wait_http`), runs acts, folds chairs (`trap cleanup EXIT`).
4. **`OUTBOX_INITIAL_DELAY_MS=3600000` = "snore for an hour"** — keep the outbox relay asleep during the test.
5. **Python script = "Theatre Critic"** — writes credentials, watches the play, then *opens the ledgers* (Postgres) to verify every line.
6. **`COMPENSATED` vs `FAILED` saga distinction**: `COMPENSATED` = "I had to undo something"; `FAILED` = "I couldn't even start, nothing to undo".
7. **The idempotency replay trick**: same key → same orderId → still exactly 1 order/reservation/payment.
8. **Keycloak audience gotcha**: `included.client.audience` must resolve to a real client → hence the dummy `inventory-service` / `payment-service` clients.

### ✅ Turn-2 checkpoints (what you now know)

- The **CI gate** for this slice is *four ordered steps*; the saga step is gated on real HTTP + real DBs + real Keycloak.
- The **shell script** is a *stage manager*: setup → run approved flow → restart order with declined token → run decline + insufficient → cleanup via `trap`.
- The **Python script** is the *critic*: configures Keycloak, drives 3 HTTP flows, and *proves* each with cross-database assertions.
- **Idempotency** is proven by re-POSTing with the same `Idempotency-Key` and asserting row counts are still 1.
- **Compensation** is proven by decline flow: reservation → RELEASED, saga → COMPENSATED, stock restored.
- **No-side-effect failure** is proven by insufficient-stock flow: no reservation row, no payment row, saga → FAILED.
- The **outbox** assertions verify event type names (`orders.order.placed.v1`, `orders.order.confirmed.v1`, `orders.order.failed.v1`) — i.e., the *contract* from Slice 19.

### 📌 What Turn 3 will deliver

- **File 28.4** — `services/order-service/src/main/resources/application.yml` (full verbatim + line-by-line — including the *bug fix* where outbox Kafka config was previously under `info:`)
- **File 28.5** — `V2__add_checkout_saga.sql` (migration — table, constraints, index, and *why each column*)
- **File 28.6** — `CheckoutSagaProperties.java` (typed config — every field + why the default values)
- **File 28.7** — `CheckoutSagaConfig.java` (3-line class — why it exists at all)
- **File 28.8** — `CheckoutSagaStatus.java` (the state enum + `isTerminal()` — the full state machine story)
- **File 28.9** — `CheckoutSaga.java` (the immutable record — why a record and not a class)
- **File 28.10** — `CheckoutConflictException.java` (business failure carrier)
- **File 28.11** — `CheckoutDependencyException.java` (technical failure carrier — the `retryable` flag story)

Reply **"continue"** to receive Turn 3.

---

**End of Turn 2 of N.**
# Turn 3 of N — Files 28.4 through 28.11 (Config, Migration, Properties, Enum, Record, Exceptions)

**Continuity note:** Turn 1 covered header, analogies, Mermaid diagrams, classification, scope, base path, file tree, file-purpose table. Turn 2 covered File 28.1 (`ci.yml`), 28.2 (`verify-checkout-saga.sh`), 28.3 (`verify_checkout_saga.py`). Turn 3 covers the configuration layer and the two exception classes — the "shape of the settings" and the "shape of the failures".

**Rule I follow every turn:** (a) Original content appears verbatim in a fenced block. (b) Afterward I add layman explanation, analogy, line-by-line annotations, why-each-line-exists. (c) I never delete or rewrite original text. (d) Gaps are flagged honestly.

---

## File 28.4 — `services/order-service/src/main/resources/application.yml`

### Original (verbatim) — preserved exactly


```yaml
spring:
  application:
    name: order-service
  main:
    banner-mode: "off"
  profiles:
    default: local
  lifecycle:
    timeout-per-shutdown-phase: 20s
  web:
    error:
      include-message: never
      include-stacktrace: never
      include-binding-errors: never
      include-exception: false
  datasource:
    url: ${DB_URL:jdbc:postgresql://localhost:5432/orders}
    username: ${DB_USERNAME:orders}
    password: ${DB_PASSWORD:orders}
    hikari:
      maximum-pool-size: 10
      connection-timeout: 3000
  flyway:
    enabled: true
    locations: classpath:db/migration
    baseline-on-migrate: false

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/orders-proof}
    audience: ${OAUTH_AUDIENCE:order-service}
  checkout:
    saga:
      enabled: ${CHECKOUT_SAGA_ENABLED:true}
      inventory-base-url: ${INVENTORY_BASE_URL:http://127.0.0.1:8081}
      payment-base-url: ${PAYMENT_BASE_URL:http://127.0.0.1:8082}
      token-uri: ${SAGA_TOKEN_URI:http://127.0.0.1:18080/realms/ecommerce/protocol/openid-connect/token}
      inventory-client-id: ${SAGA_INVENTORY_CLIENT_ID:order-inventory-client}
      inventory-client-secret: ${SAGA_INVENTORY_CLIENT_SECRET:local-inventory-secret}
      inventory-scope: ${SAGA_INVENTORY_SCOPE:inventory.write}
      payment-client-id: ${SAGA_PAYMENT_CLIENT_ID:order-payment-client}
      payment-client-secret: ${SAGA_PAYMENT_CLIENT_SECRET:local-payment-secret}
      payment-scope: ${SAGA_PAYMENT_SCOPE:payments.write}
      payment-method-token: ${CHECKOUT_PAYMENT_METHOD_TOKEN:tok_saga_approved}
      connect-timeout-ms: ${SAGA_CONNECT_TIMEOUT_MS:2000}
      request-timeout-ms: ${SAGA_REQUEST_TIMEOUT_MS:5000}
      max-attempts: ${SAGA_MAX_ATTEMPTS:3}
      retry-backoff-ms: ${SAGA_RETRY_BACKOFF_MS:200}
      circuit-failure-threshold: ${SAGA_CIRCUIT_FAILURE_THRESHOLD:5}
      circuit-open-ms: ${SAGA_CIRCUIT_OPEN_MS:10000}

  outbox:
    kafka:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_OUTBOX_CLIENT_ID:order-service-outbox-relay}
      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}
      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}
      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}
      batch-size: ${OUTBOX_BATCH_SIZE:50}
      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}

server:
  port: 8080
  shutdown: graceful

management:
  endpoints:
    web:
      exposure:
        include: health,info
  endpoint:
    health:
      probes:
        enabled: true
      show-details: never
  info:
    env:
      enabled: true

info:
  app:
    name: order-service
    description: Ordering bounded context service
    version: 0.1.0-SNAPSHOT
```

### 🧒 Plain-English "what this file is"

This is **the settings panel** for the `order-service`. It tells Spring Boot *how* to run: what database to connect to, how to check JWTs, where to call inventory and payment, how many retries, what ports to bind, what health endpoints to expose.

**The `${VAR:default}` pattern** — every value is written as `${ENVIRONMENT_VARIABLE:fallback}`. Read it as: *"Use the environment variable if the shell/CI sets it; otherwise use the fallback default."* This is how the *same* `application.yml` works both on a developer laptop (defaults are useful) and in CI/Docker (env vars override).

### 🎭 Story to remember

**Story: "The Master Settings Board"**
Think of a ship's bridge with a giant settings board. Each dial is labeled (e.g., "WHERE IS THE DATABASE"), and next to it there's a *default position* printed in tiny text — and a small slot where a captain can insert a **signed envelope** (env var) that overrides the default.
The ship's engineer (Spring Boot) reads every dial at boot, uses the default if no envelope, else the envelope. **Why?** Because a ship that arrives in a new port (CI) needs new settings without retyping the whole board — the port authority hands over envelopes with the values (DB_URL, OAUTH_ISSUER_URI, etc.).
The board has **six sections**: `spring` (engine room), `ecommerce.security` (identity guard), `ecommerce.checkout.saga` (the trip planner's playbook), `ecommerce.outbox.kafka` (mail room), `server` (dock), `management` + `info` (diagnostics).

### Line-by-line annotations

#### `spring.application.name`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `spring.application.name: order-service` | Name of the app | Shows in logs, Actuator, service registry, tracing. If you change it, log correlation and service discovery break |

#### `spring.main.banner-mode`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `banner-mode: "off"` | Disable the ASCII Spring banner | Clean CI logs. The pretty Spring logo is noise when you're grepping logs. Also makes startup output predictable for log parsing |

#### `spring.profiles.default`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `default: local` | If no active profile set, use `local` | Allows profile-specific overrides (`application-local.yml`, `application-prod.yml`). Defaulting to `local` means "developer laptop defaults" if someone forgets `SPRING_PROFILES_ACTIVE` |

#### `spring.lifecycle.timeout-per-shutdown-phase`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `timeout-per-shutdown-phase: 20s` | Graceful shutdown grace period | Combined with `server.shutdown: graceful` below. In-flight requests get 20s to finish before the process is force-killed. **Why 20s?** A checkout request can hold 3 downstream calls × retries; 20s is enough headroom. Too short (2s) kills in-flight sagas; too long (120s) makes deployments slow |

#### `spring.web.error` — the "don't leak internals" block

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `include-message: never` | Do not include exception message in default error JSON | **Security**: an exception message can leak SQL fragments, class names, or internal paths |
| `include-stacktrace: never` | Do not include stack trace | Same reason — stack traces reveal internal class names / versions. **You want them in logs, not HTTP responses** |
| `include-binding-errors: never` | Do not include validation binding errors by default | The custom `ProblemDetailsExceptionHandler` (File 28.19) produces validation errors explicitly — this setting stops Spring's default handler from leaking before ours runs |
| `include-exception: false` | Do not include exception class | Same |

**Why a whole block?** Because Spring Boot's default error page includes a lot of internal detail. These four toggles force *our* `ProblemDetailsExceptionHandler` (File 28.19) to be the sole error responder — consistent RFC 9457 shape, no accidental leakage. Every microservice should set these.

#### `spring.datasource`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `url: ${DB_URL:jdbc:postgresql://localhost:5432/orders}` | JDBC URL for the DB | Default `orders` database on local Postgres. **Why `orders`?** Per blueprint: each service owns its DB. order-service owns the `orders` database |
| `username: ${DB_USERNAME:orders}` | DB user | Default `orders` — **matches the DB name** (a convention). In CI, overridden to `ecom` (see File 28.2) |
| `password: ${DB_PASSWORD:orders}` | DB password | Same pattern. Default is weak (intentional — local only). Production sets via vault |
| `hikari.maximum-pool-size: 10` | Max 10 simultaneous DB connections | **Why 10?** Balance: too many connections can overwhelm Postgres (default `max_connections=100`); too few cause request queuing. 10 is a common baseline for a service with a few dozen concurrent users. With 3 microservices each at 10, plus admin tools, you're well within Postgres's 100 |
| `hikari.connection-timeout: 3000` | Wait at most 3s for a connection | **Why 3s?** Failing fast (3000ms) is better than a client hanging for 30s. If DB is overloaded, better to return 500 quickly and let the client retry, than to accumulate threads. Trade-off: a transient DB blip might cause an error instead of waiting. 3s is a decent default for online services |

#### `spring.flyway`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `enabled: true` | Run Flyway migrations on startup | Auto-applies `V1__*.sql`, `V2__*.sql` in order. **Why on startup?** So a fresh container has the schema before any request arrives. The `health/ready` probe (used by the shell script's `wait_http`) won't return 200 until Flyway completes |
| `locations: classpath:db/migration` | Where the migration SQL files live | Convention — the `src/main/resources/db/migration/` folder |
| `baseline-on-migrate: false` | Don't create a baseline on an existing DB | **Why false?** `baseline-on-migrate: true` tells Flyway: "if the schema history table doesn't exist but the DB isn't empty, pretend the current state is V0 and start from V1". That's a foot-gun — it can silently apply V1 on top of an already-populated DB. **False = strict**: fail if the history is missing, forcing a human to decide. Safer default |

#### `ecommerce.security`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/orders-proof}` | JWT issuer URL | Spring Security fetches JWKS from `${issuer-uri}/.well-known/jwks.json` to verify signatures. Default points at a *local* Keycloak `orders-proof` realm (a developer-default). In CI, File 28.2 overrides to `.../realms/ecommerce` |
| `audience: ${OAUTH_AUDIENCE:order-service}` | Expected `aud` claim | The `JwtDecoder` is configured (by an earlier slice's security config) to require this `aud`. **Without it, a token issued for `inventory-service` would be accepted by order-service** — a serious auth flaw. This line is the audience enforcement |

**Why the "orders-proof" default?** Because the earlier slice (probably Slice 20-something) used a local Keycloak realm called `orders-proof` for its own tests. Keeping it as the default means an existing developer's local setup doesn't break. The saga test *overrides* it to `ecommerce` (see File 28.2's `OAUTH_ISSUER_URI="$OAUTH_ISSUER"`).

#### `ecommerce.checkout.saga` — the new block

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `enabled: ${CHECKOUT_SAGA_ENABLED:true}` | Feature switch | **Default true** (production-ready behavior). Tests like `OrderServiceIntegrationTests` (File 28.23) explicitly set it to `false` so old persistence tests don't try to call real downstreams. **Comment in `CheckoutSagaProperties.java` warns: never disable in deployed checkout** |
| `inventory-base-url: ${INVENTORY_BASE_URL:http://127.0.0.1:8081}` | Inventory service base URL | Default local port 8081; the shell script overrides to `18091` |
| `payment-base-url: ${PAYMENT_BASE_URL:http://127.0.0.1:8082}` | Payment service base URL | Default local 8082; overridden to `18092` |
| `token-uri: ${SAGA_TOKEN_URI:http://127.0.0.1:18080/realms/ecommerce/protocol/openid-connect/token}` | OAuth2 token endpoint | **Critical**: the *path* `/protocol/openid-connect/token` is standard Keycloak. Note that it points at the `ecommerce` realm (not `orders-proof`) — this is where the service-account tokens come from |
| `inventory-client-id: ${SAGA_INVENTORY_CLIENT_ID:order-inventory-client}` | OAuth2 client id for inventory calls | Matches the Keycloak client created in File 28.3 |
| `inventory-client-secret: ${SAGA_INVENTORY_CLIENT_SECRET:local-inventory-secret}` | Secret | **Local secret** — never for production. Production injects via env var (e.g., from Vault). This file is the fallback |
| `inventory-scope: ${SAGA_INVENTORY_SCOPE:inventory.write}` | Scope requested for inventory calls | Default `inventory.write`. The shell script overrides to `"inventory.write aud-inventory-service"` (see File 28.2 — the *space-separated* two scopes, which is how OAuth2 encodes multiple scopes in the `scope` form param) |
| `payment-client-id: ${SAGA_PAYMENT_CLIENT_ID:order-payment-client}` | Payment client | — |
| `payment-client-secret: ${SAGA_PAYMENT_CLIENT_SECRET:local-payment-secret}` | Secret | — |
| `payment-scope: ${SAGA_PAYMENT_SCOPE:payments.write}` | Scope | Overridden to `"payments.write aud-payment-service"` |
| `payment-method-token: ${CHECKOUT_PAYMENT_METHOD_TOKEN:tok_saga_approved}` | Synthetic payment token | **The `tok_saga_approved` default is a sentinel**. In File 28.2's second run, `CHECKOUT_PAYMENT_METHOD_TOKEN=tok_declined` triggers the decline path. **This is not a real card token** — it's an allow-listed string the payment adapter understands |
| `connect-timeout-ms: ${SAGA_CONNECT_TIMEOUT_MS:2000}` | TCP connect timeout | **2s** to establish TCP — reasonable for LAN/localhost. If a downstream is unreachable, fail fast |
| `request-timeout-ms: ${SAGA_REQUEST_TIMEOUT_MS:5000}` | Per-request timeout | **5s** — total time for one HTTP call. Combined with retries (3), worst case per downstream ~ 15s + backoff. That's within the 20s graceful shutdown |
| `max-attempts: ${SAGA_MAX_ATTEMPTS:3}` | Retry count | **3 attempts total** (1 initial + 2 retries). Note: `maxAttempts=3` in code means the *total* attempts, not "3 retries on top of 1". Read the code: `for (int attempt = 1; attempt <= attempts; attempt++)` — 3 iterations |
| `retry-backoff-ms: ${SAGA_RETRY_BACKOFF_MS:200}` | Base backoff | **200ms × attempt** → 200ms then 400ms. Total backoff ≈ 600ms. Fast enough to not hold threads, slow enough to let a transient blip recover |
| `circuit-failure-threshold: ${SAGA_CIRCUIT_FAILURE_THRESHOLD:5}` | Failures to open breaker | **5 consecutive failures → open for 10s.** Trade-off: 5 is a heuristic. Too low (1) → flappy breaker on real network blips. Too high (20) → slow to protect |
| `circuit-open-ms: ${SAGA_CIRCUIT_OPEN_MS:10000}` | Open duration | **10 seconds** — standard "cool-off" before trying again. Under 5s = breaker keeps tripping; over 60s = recover too slowly |

#### `ecommerce.outbox.kafka` — the *bug fix*

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}` | Kafka broker address | Default local; production overrides |
| `client-id: ${KAFKA_OUTBOX_CLIENT_ID:order-service-outbox-relay}` | Kafka client id | **Shows in Kafka broker logs** — useful for tracing which service produced which message. Named after the relay (the outbox → Kafka publisher) |
| `poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}` | Poll frequency | **2 seconds** between outbox sweeps. Low latency vs DB load balance |
| `initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}` | Delay before first poll | Default 2s; the saga test sets `3600000` (1 hour) to effectively disable the relay during the test (see File 28.2) |
| `max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}` | Publish retry limit | **10** — different from the saga's 3. Because Kafka publishing is async, more retries are cheap. **Not the same as saga retry** — don't confuse them |
| `batch-size: ${OUTBOX_BATCH_SIZE:50}` | Rows per poll | 50 rows at a time balances throughput vs transaction size |
| `send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}` | Kafka send timeout | 10s per publish |

**⭐ Why the *"moved outbox Kafka block from incorrect placement under `info`"* fix matters (this is the bug fix mentioned in File 28.1's purpose):**

The **original** (pre-fix) YAML had `ecommerce.outbox.kafka` nested under `info:` (incorrectly). In YAML, this looked something like:

```yaml
info:
  app:
    name: order-service
  outbox:              # ← BUG: sibling of app, under info
    kafka:
      bootstrap-servers: ...
```

Spring Boot binds configuration by **property path**. `info.outbox.kafka.bootstrap-servers` is not the same as `ecommerce.outbox.kafka.bootstrap-servers`. The `@ConfigurationProperties("ecommerce.outbox.kafka")` class bound *nothing* — the relay fell back to its own internal defaults (or failed). **Result: the relay either didn't publish, or published to the wrong broker.**

The fix: move the block under `ecommerce:`. This is why File 28.1's purpose says *"Moves the outbox Kafka block from incorrect placement under `info` into the `ecommerce` block"* — a genuine bug fix that would have gone unnoticed because the *tests* pass (outbox rows are written regardless of relay).

**The honest lesson:** YAML indentation bugs fail *silently* when `@ConfigurationProperties` binding isn't strict. The original `info` placement didn't error — it just didn't bind. If you don't assert the bound value in a test, you never notice. **Lesson for readers:** consider `@ConfigurationProperties(ignoreUnknownFields = false)` or a startup assertion to catch this class of bug.

#### `server`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `port: 8080` | HTTP port | Standard. **Note**: the shell script overrides via `SERVER_PORT=18091/18092/18093` (File 28.2) — so 3 services run simultaneously without port conflicts |
| `shutdown: graceful` | Wait for in-flight requests on SIGTERM | Pairs with `lifecycle.timeout-per-shutdown-phase: 20s`. **Why graceful?** On Kubernetes rolling deploy, an in-flight checkout request can take up to 15s (retries). Force kill would fail the user's checkout. Graceful gives it time |

#### `management` (Actuator)

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `endpoints.web.exposure.include: health,info` | Only expose health and info | **Security**: default Actuator exposes many endpoints (`/env`, `/beans`, `/heapdump`) that leak internals. Explicitly limiting to `health,info` is a security baseline. `/env` in particular can leak config values |
| `endpoint.health.probes.enabled: true` | Enable `/health/live` and `/health/ready` | Kubernetes-style readiness/liveness. **`/health/ready`** = "I'm ready to accept traffic" (DB connected, migrations done). **`/health/live`** = "I'm not dead". **`wait_http` in File 28.2 polls `/health/ready`** — so this toggle is directly tied to the shell script's ability to know when to proceed |
| `endpoint.health.show-details: never` | Hide component details | **Security**: `show-details: always` would tell you "DB down: connection refused" which helps attackers. `never` = just "UP/DOWN". Debugging via logs, not endpoints |
| `info.env.enabled: true` | Expose `info.*` in `/actuator/info` | So File 28.23's `info` assertion (`assertTrue(info.body().contains("order-service"))`) passes — the `info.app.name` is visible |

#### `info`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `app.name: order-service` | Service name | Visible at `/actuator/info` |
| `app.description: Ordering bounded context service` | Description | Same |
| `app.version: 0.1.0-SNAPSHOT` | Version | Same. `-SNAPSHOT` = non-release build. **Usecase:** during an incident, "what version is running?" is often the first question — this answers it without SSH |

### 🔑 Design decisions in this file

| Decision | Reason | Trade-off |
|---|---|---|
| Every value is `${ENV:default}` | Config portability | YAML is verbose; a typo in an env var name silently uses the default |
| Weak local defaults (`orders/orders`, `tok_saga_approved`) | Developer ergonomics | **Must** be overridden in production; failure mode = leaked synthetic tokens (not catastrophic since they're synthetic) |
| `include-*: never` on errors | Security | You must inspect logs, not HTTP responses, for debugging |
| `show-details: never` on health | Security | You can't see which component is DOWN via HTTP; must check logs |
| Feature flag `enabled` | Testability of old slices | **A forgotten `CHECKOUT_SAGA_ENABLED=false` in prod would silently disable checkout orchestration.** Dangerous if misused — the comment in `CheckoutSagaProperties.java` warns |
| 20s shutdown grace | Realistic in-flight sagas | Slower deploys |
| Kafka block fix | Bug fix | Requires readers of previous slices to notice the move |

### ⚠️ Honest gaps

1. **No `spring.jpa` block** — the order-service uses JdbcTemplate (raw SQL), not JPA. This is intentional (see `JdbcOrderRepository.java` in File 28.22). Not a gap, but worth knowing.
2. **No `server.ssl` block** — all HTTP is plain in this slice; TLS terminated at load balancer in production. Not shown because it's an infrastructure concern.
3. **No structured logging config** — no `logging.pattern` or JSON encoder shown. Would be part of an observability slice (Slice 39 or 43).
4. **The `${VAR:default}` syntax has a known gotcha**: if `DB_URL` is set to an *empty string* (`DB_URL=""`), Spring uses the empty string, not the default. So CI must not pass empty env vars. Not documented — potential trip-wire.
5. **`spring.profiles.default: local`** means if you forget to set `SPRING_PROFILES_ACTIVE=prod`, you'll load `local` settings. **Dangerous** in production if defaults include local-only secrets. Slice needs a production checklist (`SPRING_PROFILES_ACTIVE` must be set) — not in this doc.
6. **`baseline-on-migrate: false`** is correct but means a fresh production DB *must* be empty. If someone creates the DB with tables (e.g., a DBA ran schema SQL manually), Flyway will fail at startup. Correct behavior, but painful if unexpected.

---

## File 28.5 — `services/order-service/src/main/resources/db/migration/V2__add_checkout_saga.sql`

### Original (verbatim) — preserved exactly


```sql
-- Checkout saga state is owned by order-service. Each row tracks the synchronous
-- orchestrator's progress and enough identifiers to resume/compensate safely.
CREATE TABLE checkout_sagas (
    order_id VARCHAR(64) PRIMARY KEY REFERENCES orders (id) ON DELETE CASCADE,
    status VARCHAR(32) NOT NULL,
    reservation_id VARCHAR(128),
    payment_id VARCHAR(128),
    failure_reason VARCHAR(128),
    failed_step VARCHAR(64),
    last_error VARCHAR(1000),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT ck_checkout_saga_status CHECK (
        status IN ('STARTED', 'INVENTORY_RESERVED', 'PAYMENT_AUTHORIZED', 'COMPLETED',
                   'COMPENSATING', 'COMPENSATED', 'FAILED')
    )
);

CREATE INDEX idx_checkout_sagas_status_updated ON checkout_sagas (status, updated_at);
```

### 🧒 Plain-English "what this file is"

It's a **database migration** — a script that changes the DB schema. It creates one table, `checkout_sagas`, and one index.

**Why a migration file?** Because DB changes must be **versioned, repeatable, and auditable**. If you ran `CREATE TABLE` manually, nobody would know *when* it was created or *why*. Migrations are numbered (`V2__...`) — Flyway runs them in order and records which ran in a `flyway_schema_history` table. `V2` means "version 2" — a `V1` migration (existing) created the `orders` table. **This file assumes `orders` exists.**

### 🎭 Story to remember

**Story: "The Saga Notebook Ledger"**
The order service keeps a leather-bound ledger called `checkout_sagas` — one row per order that entered the saga. Each row answers: *"Where is this order's trip? Which table did I book? Which taxi is paid? Did anything go wrong? What version of this row is it?"*
The ledger has **rules printed inside the front cover** (the CHECK constraint): the trip status can only be one of seven words: `STARTED`, `INVENTORY_RESERVED`, `PAYMENT_AUTHORIZED`, `COMPLETED`, `COMPENSATING`, `COMPENSATED`, `FAILED`. If anyone tries to write anything else, the DB refuses.
The ledger has a **table of contents** (the index) on `(status, updated_at)` — so the recovery team can quickly find "show me all sagas that have been stuck in COMPENSATING for over an hour".
Each row is **attached to an order** via a paperclip (`PRIMARY KEY = order_id`, `REFERENCES orders(id)`). If the order is ever deleted, the paperclip **tears the page out** (`ON DELETE CASCADE`) — no orphan pages.

### Line-by-line annotations

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `-- Checkout saga state is owned by order-service.` | Comment | Documents ownership — the blueprint rule "each service owns its DB". The `checkout_sagas` table lives in the `orders` database, only order-service writes to it |
| `-- orchestrator's progress and enough identifiers to resume/compensate safely.` | Comment | Explains *why* the columns exist — **resume** (restart after crash) + **compensate** (undo) |
| `CREATE TABLE checkout_sagas (` | Create table | — |
| `order_id VARCHAR(64) PRIMARY KEY` | Primary key = order id | **Why is `order_id` the PK, not a separate `id`?** Because there is exactly *one* saga per order — 1:1 relationship. Using `order_id` as the PK enforces that: you can't have two saga rows for the same order. **Alternative** (worse): a surrogate `id` + UNIQUE(order_id) — more columns, no benefit |
| `REFERENCES orders (id)` | Foreign key to `orders.id` | **Referential integrity**: no saga can exist without an order. Ensures the orchestrator can't accidentally create a saga row for an order that was never persisted |
| `ON DELETE CASCADE` | Delete saga when order deleted | **Why cascade?** If an order is deleted (rare — usually orders are cancelled, not deleted), leaving the saga row would orphan it. Cascade is defensive housekeeping. **Trade-off:** an accidental `DELETE FROM orders` wipes saga history too. In a compliance-heavy system, `ON DELETE RESTRICT` + soft-delete might be preferred |
| `status VARCHAR(32) NOT NULL` | Saga status | **Why `VARCHAR(32)`?** The longest status is `PAYMENT_AUTHORIZED` (18 chars) — 32 gives room. **Why not a Postgres ENUM?** Postgres ENUMs are annoying to alter (adding values needs `ALTER TYPE`). VARCHAR + CHECK constraint is more flexible for future statuses |
| `reservation_id VARCHAR(128)` | Inventory reservation id | **Nullable** — until the reservation succeeds, there's no id. **Why 128?** Inventory-service's `reservations.id` — likely a UUID or similar. 128 is generous |
| `payment_id VARCHAR(128)` | Payment id | Same — nullable until payment succeeds |
| `failure_reason VARCHAR(128)` | Why checkout failed | e.g., `PROVIDER_DECLINED`, `INSUFFICIENT_STOCK`. **Nullable** (null on success). **Why 128?** Error reason codes from downstream — bounded set, but 128 leaves room |
| `failed_step VARCHAR(64)` | Which step failed | e.g., `INVENTORY`, `PAYMENT`, `INVENTORY_COMMIT`. **Nullable** on success |
| `last_error VARCHAR(1000)` | Detail error message | **Truncated to 1000 chars** by the repository. **Why nullable?** Only set on failure. **Why 1000?** Enough for a stack-trace summary + cause without exceeding Postgres row size limits (PG has 1600-byte row-internal limit — 1000 chars of text plus headers fits) |
| `created_at TIMESTAMPTZ NOT NULL` | Creation timestamp | **`TIMESTAMPTZ`** (timezone-aware) — not `TIMESTAMP`. **Why?** Timezone-aware avoids the "which timezone did the writer assume" bug. Standard for distributed systems |
| `updated_at TIMESTAMPTZ NOT NULL` | Last update timestamp | **Why store it (no auto-update trigger)?** The Java code sets it explicitly on every state change. **Trade-off:** you must remember to update it. Alternative: a `BEFORE UPDATE` trigger. Current code uses the explicit approach |
| `version BIGINT NOT NULL DEFAULT 0` | **Optimistic lock version** | **The heart of concurrency safety.** Every update does `UPDATE ... SET version = version + 1 WHERE order_id = ? AND version = ?`. If two threads race, one fails with `IllegalStateException`. **Why not a `SELECT ... FOR UPDATE` row lock?** Optimistic lock is less contention; you only pay when actually conflicting. **Trade-off:** you must handle `IllegalStateException` on conflict — currently the orchestrator doesn't retry; it bubbles up |
| `CONSTRAINT ck_checkout_saga_status CHECK (` | Named check constraint | **Named** — so future migrations can `DROP CONSTRAINT ck_checkout_saga_status` easily. Unnamed constraints get generated names like `check_1234` — hard to drop |
| `status IN ('STARTED', 'INVENTORY_RESERVED', 'PAYMENT_AUTHORIZED', 'COMPLETED',` | Allowed statuses | **Why both this AND a Java enum?** The Java enum (`CheckoutSagaStatus.java`) enforces it in *code*; this CHECK enforces it in the *database*. **Defense in depth**: if a bug slips an invalid status through the Java layer (e.g., a bad serialization), the DB rejects it. The DB is the last line of defense |
| `'COMPENSATING', 'COMPENSATED', 'FAILED')` | Remaining statuses | — |
| `);` | End table | — |
| `CREATE INDEX idx_checkout_sagas_status_updated ON checkout_sagas (status, updated_at);` | **Composite index** | **Why this index?** For "show me all sagas in COMPENSATING, oldest first" — a natural recovery query. **Why composite (status, updated_at)?** Postgres can use the index for: (a) `WHERE status = 'COMPENSATING'` (uses leftmost column), (b) `WHERE status = 'COMPENSATING' ORDER BY updated_at` (uses both columns in order). **Not** (c) `ORDER BY updated_at` alone (index order is status-first). **If the recovery query is "oldest stuck sagas regardless of status", you'd want a different index.** The author chose this because recovery likely targets one status at a time (Slice 29's `/compensate` endpoint might query `WHERE status = 'COMPENSATING'`) |

### 🔑 The state machine (visualized in text)

```
                          STARTED
                             |
                (reserve succeeds) → INVENTORY_RESERVED
                             |
                (payment succeeds) → PAYMENT_AUTHORIZED
                             |
                (commit succeeds)  → COMPLETED  ✅ TERMINAL
                             
          (from any pre-COMPLETED state, on failure):
                             |
              ┌──────────────┴──────────────┐
              │                             │
      (cleanup ok)                  (cleanup failed)
              │                             │
         COMPENSATED                     COMPENSATING
         ✅ TERMINAL                   (needs Slice 29 recovery)
              │
              │  (recovery succeeded → COMPENSATED)
              │
      (failure at step 1, nothing to undo)
              │
           FAILED
         ✅ TERMINAL
```

**Key insight:** `COMPENSATED` vs `FAILED`:
- **`FAILED`** = failure *before* any compensating action was needed (e.g., inventory rejected at reserve — nothing to undo).
- **`COMPENSATED`** = failure *after* something was reserved; cleanup succeeded.
- **`COMPENSATING`** = failure *after* something was reserved; cleanup itself failed — recover later.

### 🔑 Why each column exists (table)

| Column | Purpose | Filled when |
|---|---|---|
| `order_id` | PK, 1:1 with order | At `begin()` |
| `status` | Current state | Every transition |
| `reservation_id` | Inventory reservation to commit/release | After reserve succeeds |
| `payment_id` | Payment to refund | After payment succeeds |
| `failure_reason` | Machine-readable code for `reasonCode` in 409 | On failure |
| `failed_step` | Machine-readable step for `failedStep` in 409 | On failure |
| `last_error` | Human detail for logs/support | On failure |
| `created_at` | For audit / SLA | At `begin()` |
| `updated_at` | For recovery queries ("stuck for > 1h") | Every transition |
| `version` | Optimistic locking | Bumped on every update |

### ⚠️ Honest gaps

1. **No `saga_version` column to track the saga *format*** — if the saga's semantics change in a future slice, there's no version marker to distinguish old from new rows. Currently the enum + code are the only "version". A `schema_version SMALLINT` column would help future-proof.
2. **No `attempt_count` per step** — the code retries in-memory; if the process crashes between attempts, the count resets. If you wanted cross-restart retry budgeting, you'd need to persist the count. Not in this slice.
3. **`ON DELETE CASCADE`** means losing audit history if orders are deleted. Consider `RESTRICT` for compliance-heavy environments.
4. **No unique constraint on `reservation_id`** — theoretically two sagas could point to the same reservation. Inventory-service should own that uniqueness (its PK on reservation id). Not enforced here (correct — don't double-enforce cross-DB constraints).
5. **`version` is `BIGINT`** — will never overflow (2^63 updates). Fine.
6. **The index does not cover `order_id` in the value** — the PK already covers `order_id` lookups. Fine.

---

## File 28.6 — `CheckoutSagaProperties.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.checkout.saga")
public class CheckoutSagaProperties {
    // Feature switch exists so persistence/security-only tests do not call downstream HTTP services.
    // Production default is true; never disable it in a deployed checkout path.
    private boolean enabled = true;
    private String inventoryBaseUrl = "http://127.0.0.1:8081";
    private String paymentBaseUrl = "http://127.0.0.1:8082";
    private String tokenUri = "http://127.0.0.1:18080/realms/ecommerce/protocol/openid-connect/token";
    private String inventoryClientId = "order-inventory-client";
    private String inventoryClientSecret = "local-inventory-secret";
    private String inventoryScope = "inventory.write";
    private String paymentClientId = "order-payment-client";
    private String paymentClientSecret = "local-payment-secret";
    private String paymentScope = "payments.write";
    // Synthetic local adapter token; production replaces with tokenized instrument reference from BFF.
    private String paymentMethodToken = "tok_saga_approved";
    private long connectTimeoutMs = 2000L;
    private long requestTimeoutMs = 5000L;
    // Bounded retries use stable idempotency keys so a retry cannot create a second reservation or charge.
    private int maxAttempts = 3;
    private long retryBackoffMs = 200L;
    // Simple per-downstream circuit breaker prevents hammering a failing service from every request.
    private int circuitFailureThreshold = 5;
    private long circuitOpenMs = 10000L;

    public boolean isEnabled() { return enabled; }
    public void setEnabled(boolean enabled) { this.enabled = enabled; }
    public String getInventoryBaseUrl() { return inventoryBaseUrl; }
    public void setInventoryBaseUrl(String inventoryBaseUrl) { this.inventoryBaseUrl = inventoryBaseUrl; }
    public String getPaymentBaseUrl() { return paymentBaseUrl; }
    public void setPaymentBaseUrl(String paymentBaseUrl) { this.paymentBaseUrl = paymentBaseUrl; }
    public String getTokenUri() { return tokenUri; }
    public void setTokenUri(String tokenUri) { this.tokenUri = tokenUri; }
    public String getInventoryClientId() { return inventoryClientId; }
    public void setInventoryClientId(String inventoryClientId) { this.inventoryClientId = inventoryClientId; }
    public String getInventoryClientSecret() { return inventoryClientSecret; }
    public void setInventoryClientSecret(String inventoryClientSecret) { this.inventoryClientSecret = inventoryClientSecret; }
    public String getInventoryScope() { return inventoryScope; }
    public void setInventoryScope(String inventoryScope) { this.inventoryScope = inventoryScope; }
    public String getPaymentClientId() { return paymentClientId; }
    public void setPaymentClientId(String paymentClientId) { this.paymentClientId = paymentClientId; }
    public String getPaymentClientSecret() { return paymentClientSecret; }
    public void setPaymentClientSecret(String paymentClientSecret) { this.paymentClientSecret = paymentClientSecret; }
    public String getPaymentScope() { return paymentScope; }
    public void setPaymentScope(String paymentScope) { this.paymentScope = paymentScope; }
    public String getPaymentMethodToken() { return paymentMethodToken; }
    public void setPaymentMethodToken(String paymentMethodToken) { this.paymentMethodToken = paymentMethodToken; }
    public long getConnectTimeoutMs() { return connectTimeoutMs; }
    public void setConnectTimeoutMs(long connectTimeoutMs) { this.connectTimeoutMs = connectTimeoutMs; }
    public long getRequestTimeoutMs() { return requestTimeoutMs; }
    public void setRequestTimeoutMs(long requestTimeoutMs) { this.requestTimeoutMs = requestTimeoutMs; }
    public int getMaxAttempts() { return maxAttempts; }
    public void setMaxAttempts(int maxAttempts) { this.maxAttempts = maxAttempts; }
    public long getRetryBackoffMs() { return retryBackoffMs; }
    public void setRetryBackoffMs(long retryBackoffMs) { this.retryBackoffMs = retryBackoffMs; }
    public int getCircuitFailureThreshold() { return circuitFailureThreshold; }
    public void setCircuitFailureThreshold(int circuitFailureThreshold) { this.circuitFailureThreshold = circuitFailureThreshold; }
    public long getCircuitOpenMs() { return circuitOpenMs; }
    public void setCircuitOpenMs(long circuitOpenMs) { this.circuitOpenMs = circuitOpenMs; }
}
```

### 🧒 Plain-English "what this file is"

This is a **typed settings holder**. Every line under `ecommerce.checkout.saga` in `application.yml` maps to a private field here. Spring Boot reads the YAML, calls the corresponding setter, and the rest of the code asks `properties.getMaxAttempts()` instead of reading strings.

**Why a class instead of reading `@Value("${...}")` inline?** Three reasons:
1. **Discoverability** — one place to see *all* saga settings.
2. **Type safety** — `int` and `long` are validated/parsed once, not per call.
3. **Grouping** — passing `CheckoutSagaProperties` as a constructor dependency bundles all settings in one object.

### 🎭 Story to remember

**Story: "The Pilot's Pre-Flight Checklist Card"**
Imagine a laminated card with 17 fields the pilot fills in before takeoff (URLs, secrets, timeouts, retries). Spring hands this card to the pilot (the orchestrator) once — no need to ask ATC for each value on every maneuver.
**Comment on each line** in the code are the "airline safety briefings" — e.g., *"never disable `enabled` in production"* — printed next to the field so nobody forgets.

### Line-by-line annotations

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | Groups with other saga classes |
| `import org.springframework.boot.context.properties.ConfigurationProperties;` | Annotation import | — |
| `@ConfigurationProperties(prefix = "ecommerce.checkout.saga")` | **Binds YAML → fields** | Spring scans the YAML for keys under `ecommerce.checkout.saga.*` and binds them. **How does it map?** `inventory-base-url` (kebab-case) → `inventoryBaseUrl` (camelCase). Spring Boot does this automatically ("relaxed binding") |
| `public class CheckoutSagaProperties {` | Class | — |
| `// Feature switch exists so persistence/security-only tests do not call downstream HTTP services.` | Comment | **Documents the *why*.** Without this, a reader sees `enabled` and might think "why an on/off switch for a core feature?" — the comment explains: old tests need to bypass downstream calls |
| `// Production default is true; never disable it in a deployed checkout path.` | Comment — warning | **The critical warning.** Same reason as `baseline-on-migrate`: catastrophic if violated. The comment is the only enforcement — a formal check (e.g., a startup assertion "if prod profile and !enabled then fail") doesn't exist |
| `private boolean enabled = true;` | Default ON | — |
| `private String inventoryBaseUrl = "http://127.0.0.1:8081";` | Default URL | Matches `application.yml` default — *intentional redundancy* for the case where Spring can't bind (e.g., no YAML at all in a bare test) |
| `private String paymentBaseUrl = "http://127.0.0.1:8082";` | Default | — |
| `private String tokenUri = ".../realms/ecommerce/...";` | Default token URL | — |
| `private String inventoryClientId = "order-inventory-client";` | Default client id | — |
| `private String inventoryClientSecret = "local-inventory-secret";` | Default secret | — |
| `private String inventoryScope = "inventory.write";` | Default scope | **Note:** no `aud-inventory-service` in the default. The shell script passes `"inventory.write aud-inventory-service"` (space-separated). If you run *without* the override, the inventory service will reject the token (wrong `aud`). This is a **dev-only default** — meaning local runs without Keycloak configured correctly won't work. Honest caveat |
| `private String paymentClientId = "order-payment-client";` | Default | — |
| `private String paymentClientSecret = "local-payment-secret";` | Default | — |
| `private String paymentScope = "payments.write";` | Default | Same `aud` caveat |
| `// Synthetic local adapter token; production replaces with tokenized instrument reference from BFF.` | Comment | Documents the **non-production nature**. "BFF" = Backend For Frontend (Slice 40). The synthetic token is a placeholder for a real card token obtained from a PCI-compliant tokenization service |
| `private String paymentMethodToken = "tok_saga_approved";` | Default synthetic token | The shell script overrides with `tok_declined` for the decline flow |
| `private long connectTimeoutMs = 2000L;` | Default connect timeout | **`L` suffix** — Java long literal. Without `L`, `2000` is int (auto-widens, fine), but `10000L` wouldn't fit in int? It would (int max 2.1B). It's a style choice |
| `private long requestTimeoutMs = 5000L;` | Default request timeout | — |
| `// Bounded retries use stable idempotency keys so a retry cannot create a second reservation or charge.` | Comment | **The key insight**: retries are safe *because* the idempotency key is stable. Without this comment, a reader might think "retries are dangerous" — the comment names the mitigation |
| `private int maxAttempts = 3;` | Default 3 | — |
| `private long retryBackoffMs = 200L;` | Default backoff | — |
| `// Simple per-downstream circuit breaker prevents hammering a failing service from every request.` | Comment | Documents the *purpose* — "per-downstream" is the important word. One breaker per downstream (inventory vs payment); a failure of inventory doesn't open payment's breaker |
| `private int circuitFailureThreshold = 5;` | Default 5 | — |
| `private long circuitOpenMs = 10000L;` | Default 10s | — |
| `public boolean isEnabled() { return enabled; }` | Getter for boolean | **`is` prefix** — JavaBean convention for boolean. `getEnabled` also works but `isEnabled` is standard |
| `public void setEnabled(boolean enabled) { this.enabled = enabled; }` | Setter | — |
| `public String getInventoryBaseUrl() { return inventoryBaseUrl; }` | Getter | Spring binding calls setter; other code calls getter |
| `public void setInventoryBaseUrl(String inventoryBaseUrl) { this.inventoryBaseUrl = inventoryBaseUrl; }` | Setter | — |
| ... *(all similar getters/setters)* | Boilerplate | — |
| `public long getConnectTimeoutMs() { return connectTimeoutMs; }` | Getter for long | — |
| `public void setConnectTimeoutMs(long connectTimeoutMs) { this.connectTimeoutMs = connectTimeoutMs; }` | Setter | — |
| `public int getMaxAttempts() { return maxAttempts; }` | — | — |
| `public void setMaxAttempts(int maxAttempts) { this.maxAttempts = maxAttempts; }` | — | — |
| `public long getRetryBackoffMs() { return retryBackoffMs; }` | — | — |
| `public void setRetryBackoffMs(long retryBackoffMs) { this.retryBackoffMs = retryBackoffMs; }` | — | — |
| `public int getCircuitFailureThreshold() { return circuitFailureThreshold; }` | — | — |
| `public void setCircuitFailureThreshold(int circuitFailureThreshold) { this.circuitFailureThreshold = circuitFailureThreshold; }` | — | — |
| `public long getCircuitOpenMs() { return circuitOpenMs; }` | — | — |
| `public void setCircuitOpenMs(long circuitOpenMs) { this.circuitOpenMs = circuitOpenMs; }` | — | — |
| `}` | End class | — |

### 🔑 Why manual getters/setters and not Lombok?

Honest observation: 60+ lines of boilerplate. A Java developer would normally write `@Getter @Setter` (Lombok) or use a `record` (immutable). The author chose plain Java. **Likely reasons:**
- **No new dependency** — Lombok would add to `build.gradle` and `gradle.lockfile` (the file-purpose table says `build.gradle` is `REFERENCE CHECK: no new deps`). This is the *actual* reason visible in the docs.
- **Records won't work** — Spring `@ConfigurationProperties` binding needs setters (or a constructor with `@ConstructorBinding` on a record). The current slice's docs don't show `@ConstructorBinding` usage, and records with 17 fields would need a huge constructor.
- **IDE-generated** — these are boilerplate; the author probably let IntelliJ generate them. Standard practice.

### ⚠️ Honest gaps / concerns

1. **No `@Validated` + `@NotBlank`/`@Positive`** — a misconfigured `maxAttempts=0` or `inventoryBaseUrl=""` would be accepted at startup and blow up on first call. **Fix**: `@Validated` + `@Min(1)` on `maxAttempts`, `@NotBlank` on URLs. Not present.
2. **Secrets as plain `String` fields** — no `char[]`, no `@ToString.Exclude` on secrets. If someone logs the properties object (e.g., Spring's `/actuator/configprops` if enabled), secrets appear. **Mitigation:** `show-details: never` on health, and `/actuator/configprops` is not exposed (only `health,info`). Defense-in-depth is OK but fragile.
3. **No cross-field validation** — e.g., `maxAttempts` and `circuitFailureThreshold` could be incoherent (`maxAttempts=10, circuitFailureThreshold=2` means the breaker opens on every saga's 3rd retry). The author picked sensible defaults but a misconfiguration could be harmful. No guardrail.
4. **`enabled` has no production safety check** — if someone sets `CHECKOUT_SAGA_ENABLED=false` in prod by mistake, checkouts silently return `PENDING_PAYMENT` (the `orchestrateIfEnabled` short-circuit). The comment warns but nothing enforces.
5. **No unit test asserting defaults match YAML** — if the YAML says `max-attempts: 3` but the class says `maxAttempts = 5`, one wins at runtime but tests could pass either way. A `@SpringBootTest` that asserts `properties.getMaxAttempts() == 3` would catch drift. Not shown.

---

## File 28.7 — `CheckoutSagaConfig.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Configuration;

@Configuration
@EnableConfigurationProperties(CheckoutSagaProperties.class)
public class CheckoutSagaConfig {
}
```

### 🧒 Plain-English "what this file is"

A **registration slip**. It tells Spring Boot: *"Please scan `CheckoutSagaProperties` and bind the `ecommerce.checkout.saga.*` YAML values to it."* Nothing more. The class is empty — its *annotations* are the work.

### 🎭 Story to remember

**Story: "The Desk Registration"**
A new employee (`CheckoutSagaProperties`) arrived at the office. She speaks Spring's "configuration language" but nobody knows she's here until someone walks her to the registrar's desk.
`CheckoutSagaConfig` is that **escort** — a one-line form saying "she's here, please register her". Once registered, Spring will call her setters whenever YAML changes.
**Why not put the registration elsewhere?** Could go in the main application class. **Why a dedicated class?** Two reasons:
1. **Discoverability** — the saga subsystem's registration sits in `saga/` folder, next to `CheckoutSagaProperties.java`.
2. **Separation** — the `Application` class doesn't need to know about the saga's wiring. If you delete the saga subsystem, you delete this class too — clean cut.

### Line-by-line annotations

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | — |
| `import org.springframework.boot.context.properties.EnableConfigurationProperties;` | Annotation | — |
| `import org.springframework.context.annotation.Configuration;` | Annotation | — |
| `@Configuration` | Mark as Spring config class | **Why `@Configuration` on an empty class?** Because `@EnableConfigurationProperties` needs a *configuration context* to register properties. A `@Configuration` class is a bean that Spring scans; its annotations take effect. **Alternative**: put `@EnableConfigurationProperties` on `OrderApplication` (main class). Not done — the author chose per-subsystem registration |
| `@EnableConfigurationProperties(CheckoutSagaProperties.class)` | Register `CheckoutSagaProperties` as a bean | Tells Spring to:
1. Bind YAML → properties object
2. Register that object as a singleton bean (so it can be `@Autowired` / constructor-injected)
**Without this**, even with `@ConfigurationProperties` on the class, Spring wouldn't create a bean — you'd have to also annotate the *class* with `@Component`. This annotation is the explicit alternative |
| `public class CheckoutSagaConfig {` | Empty class | — |
| `}` | — | — |

### 🔑 Why an entire file exists for two annotations

**Design principle:** explicit wiring per subsystem. Look at the file tree (Turn 1, §9): there's `saga/CheckoutSagaConfig.java` alongside `saga/CheckoutSagaProperties.java`. Any engineer browsing the saga package sees "here's the properties, here's where they're registered".

**Trade-off:** more files, more boilerplate. **Upside:** you can enable/disable an entire subsystem's config by commenting out one file. **Upside:** no hidden wiring in a 500-line `OrderApplication` class.

### ⚠️ Honest notes

- **Could be a nested `@Configuration` inside another config** — doesn't have to be a top-level file. The author chose top-level. Valid either way.
- **`@Configuration(proxyBeanMethods = false)`** would be a minor optimization (Spring won't wrap the class in a CGLIB proxy). But since there are no `@Bean` methods in this class, the default `true` is harmless (no cross-bean method calls). Not a bug.
- **No `@ComponentScan` needed** — Spring Boot scans `com.example.ecommerce.*` by default. `@Configuration` classes get picked up automatically. If the package were outside the scan root, this wouldn't work — a common gotcha, but here it's inside.

---

## File 28.8 — `CheckoutSagaStatus.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

public enum CheckoutSagaStatus {
    STARTED,
    INVENTORY_RESERVED,
    PAYMENT_AUTHORIZED,
    COMPLETED,
    COMPENSATING,
    COMPENSATED,
    FAILED;
    public boolean isTerminal() {
        return this == COMPLETED || this == COMPENSATED || this == FAILED;
    }
}
```

### 🧒 Plain-English "what this file is"

The **seven possible states** of a checkout saga, plus a helper `isTerminal()` that says "is this one of the final states?".

The 7 states:
1. `STARTED` — saga record created, no downstream call succeeded yet.
2. `INVENTORY_RESERVED` — inventory holds stock.
3. `PAYMENT_AUTHORIZED` — money authorized (and captured, per this slice).
4. `COMPLETED` — ✅ success end state.
5. `COMPENSATING` — failure path: cleanup in progress (or failed; will be recovered later).
6. `COMPENSATED` — ✅ failure end state: cleanup *succeeded*.
7. `FAILED` — ✅ failure end state: nothing to clean up (failed before any side-effect).

### 🎭 Story to remember

**Story: "The Seven Weather States of the Trip"**
The Trip Planner's notebook uses exactly seven weather words:
- **STARTED** — "Trip planned, but nothing booked yet." ☁️
- **INVENTORY_RESERVED** — "Table booked!" 🍽️
- **PAYMENT_AUTHORIZED** — "Taxi paid!" 🚕
- **COMPLETED** — "Trip confirmed. Done!" ✅🎉
- **COMPENSATING** — "Something broke and the cancellation is *in progress*." ⚠️ (or "cancellation broke" — trying to fix)
- **COMPENSATED** — "Something broke, but I cancelled everything cleanly." ✅⚠️
- **FAILED** — "Couldn't even start — nothing to cancel." ✅❌

**The `isTerminal` rule:** *"Is this one of the 'done, don't touch' words?"* — if yes, the orchestrator's `orchestrate` method returns early (or throws) — no further steps.

### Line-by-line annotations

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | — |
| `public enum CheckoutSagaStatus {` | Enum declaration | **Why an enum and not strings?** Type safety. Passing a String risks typos (`"COMPLETE"` vs `"COMPLETED"`); enum makes it a compile error. Also lets you use `switch` exhaustively (Java checks switch branches cover all cases) |
| `STARTED,` | Initial state | Set by `CheckoutSagaStateService.begin()`. Matches the DB CHECK constraint's first value |
| `INVENTORY_RESERVED,` | After reserve | Set by `markInventoryReserved()`. Note: this state **persists the reservation id** in the saga row |
| `PAYMENT_AUTHORIZED,` | After payment | Set by `markPaymentAuthorized()`. **Naming**: "authorized" not "captured" — because some payment providers separate authorize from capture. In this slice, the orchestrator sends `capture: true` in the authorize request, so authorize+capture happen together — but the state name reflects the general concept |
| `COMPLETED,` | Success terminal | Set by `completeConfirmed()`. Atomic with `orders.status=CONFIRMED` + outbox event |
| `COMPENSATING,` | Cleanup-failed terminal-ish | Set by `failCompensating()` **only when cleanup itself throws**. Non-terminal in the sense that Slice 29's recovery endpoint will attempt cleanup again and move to `COMPENSATED`. `isTerminal()` returns false — **but** the orchestrator's `orchestrate()` method *does* branch on it (see `CheckoutSagaOrchestrator.java` in File 28.17) — the recovery path is a special case. This is a subtle design point: `isTerminal` is used for one purpose, the orchestrator's state machine another |
| `COMPENSATED,` | Cleanup-succeeded terminal | Set by `failCompensated()`. The normal "failure end" when something was reserved then released |
| `FAILED;` | Nothing-to-cleanup terminal | Set by `failWithoutReservation()` (e.g., inventory rejected at step 1). **The `;` after `FAILED`** closes the enum constants list — required before adding methods |
| `public boolean isTerminal() {` | Helper method | — |
| `return this == COMPLETED \|\| this == COMPENSATED \|\| this == FAILED;` | **The three terminal states** | **Note what's NOT included**: `COMPENSATING` is *not* terminal — it needs recovery. `STARTED`, `INVENTORY_RESERVED`, `PAYMENT_AUTHORIZED` are in-progress states. **Why does `isTerminal` exist?** Used by callers to say "should I try to advance this saga, or leave it alone?" — see e.g. a monitoring job that scans for non-terminal sagas stuck for > N minutes. **In this slice's code**, `isTerminal()` is *not* actually called anywhere (grep in File 28.16, 28.17 shows no usage). It's a **forward-looking helper** — likely used by Slice 29's recovery or Slice 31's expiry worker. **Honest note:** currently unused code. This is fine (prepared for future slices), but flagging |
| `}` | End method | — |
| `}` | End enum | — |

### 🔑 The state transition contract (from reading the orchestrator)

| From state | Event | To state | Code location |
|---|---|---|---|
| *(none)* | `begin()` | `STARTED` | `CheckoutSagaStateService.begin()` |
| `STARTED` | reserve succeeds | `INVENTORY_RESERVED` | `markInventoryReserved()` |
| `INVENTORY_RESERVED` | payment succeeds | `PAYMENT_AUTHORIZED` | `markPaymentAuthorized()` |
| `PAYMENT_AUTHORIZED` | commit succeeds | `COMPLETED` | `completeConfirmed()` |
| `STARTED` | reserve fails (4xx) | `FAILED` | `failWithoutReservation()` |
| `INVENTORY_RESERVED` | payment declines (4xx) | `COMPENSATED` | `failCompensated()` after release |
| `INVENTORY_RESERVED` | payment network error (5xx exhausted) | `COMPENSATED` | `failCompensated()` after release |
| `PAYMENT_AUTHORIZED` | commit fails | `COMPENSATED` | `failCompensated()` after refund+release |
| *(any)* | cleanup throws | `COMPENSATING` | `failCompensating()` |
| `COMPENSATING` | recovery cleanup succeeds | `COMPENSATED` | `failCompensated()` (called via `cleanup()` in orchestrator's replay path) |

**Not in this slice's code but in `isTerminal`:** no transitions *out of* `COMPLETED`, `COMPENSATED`, `FAILED`. `COMPENSATING` can transition to `COMPENSATED` via the orchestrator's special branch. **Honest gap:** there's no explicit guard in the enum preventing illegal transitions (e.g., `COMPLETED → FAILED`). The repository's update method doesn't check `oldStatus → newStatus` validity either. Enforcement is via the orchestrator's *control flow* (which only calls the state service in legal sequences). A DB-level trigger or a state machine library would be more robust — not used here.

### ⚠️ Honest gaps

1. **`isTerminal()` is currently unused.** Forward-looking helper. Could be removed to reduce surface area; the author kept it for future slices. Trade-off: dead code vs future convenience.
2. **No `canTransitionTo(CheckoutSagaStatus)` method.** Illegal transitions rely on orchestrator control-flow discipline, not enforcement. If someone writes a new code path that calls `failCompensated()` on a `COMPLETED` saga, nothing stops it (except the `orders.status` check — if order is CONFIRMED, `failInternal` throws `CheckoutConflictException`). So the *order* state partially guards against illegal saga transitions. Defense in depth, but not a clean one.
3. **No ordinal-based serialization** — enum is stored as `String` name (e.g., `"COMPLETED"`), so ordinal shifts don't break existing rows. Good choice.
4. **The DB CHECK constraint** duplicates the enum values. If you add a new enum value, you must also update the DB CHECK (a future migration). **Silent break:** if you add `PAUSED` to the enum and forget the DB CHECK, an attempt to persist `PAUSED` fails at runtime. **Fix:** a test asserting `CheckoutSagaStatus.values()` matches the DB CHECK's IN-list. Not shown.

---

## File 28.9 — `CheckoutSaga.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

import java.time.Instant;

public record CheckoutSaga(
        String orderId,
        CheckoutSagaStatus status,
        String reservationId,
        String paymentId,
        String failureReason,
        String failedStep,
        String lastError,
        Instant createdAt,
        Instant updatedAt,
        long version) {
}
```

### 🧒 Plain-English "what this file is"

An **immutable snapshot** of one row of `checkout_sagas`. Java 21 `record` — a special class that auto-generates: constructor, getters (`orderId()`), `equals`, `hashCode`, `toString`.

**Why a record?**
- **Immutable** — once created, fields can't change. State transitions create a *new* record (`save()` in `CheckoutSagaStateService`) with updated `status` and `version`. This eliminates "oops, I mutated a field and forgot to persist".
- **Concise** — 10 fields, 4 lines of code (vs. 60+ for a class with getters/equals/hashCode).
- **Free correctness** — auto-generated `equals`/`hashCode` work correctly (records compare all fields, so `equals` is meaningful).

### 🎭 Story to remember

**Story: "The Parchment Snapshot"**
Every time the saga advances, a scribe creates a **new parchment** showing the current state and files it in the notebook. Never erase the old parchment — just make a new one. The old one becomes history (useful for audit, or for detecting "this is the state I had when I crashed").
**Why immutable?** If two workers (threads) share a parchment, neither can accidentally scribble on the other's. The conflict is caught at write time via `version` (optimistic lock in the repository's `UPDATE ... WHERE version = ?`).

### Line-by-line annotations

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | — |
| `import java.time.Instant;` | Timestamp class | `Instant` = UTC timestamp (no timezone ambiguity). **Why `Instant` not `LocalDateTime`?** `Instant` is unambiguous — always UTC. `LocalDateTime` has no zone, so it's ambiguous. For distributed systems, always `Instant` |
| `public record CheckoutSaga(` | Record declaration | Java 16+ feature. In Java 21 (this project's version), fully stable |
| `String orderId,` | PK | Matches DB column `order_id` (camelCase → snake_case by convention). **The repository's `map(ResultSet)` method** manually maps `rs.getString("order_id")` → `orderId` — Spring's `BeanPropertyRowMapper` could do this automatically, but the code (File 28.12) writes the mapping manually for clarity and to handle `OffsetDateTime` → `Instant` conversion |
| `CheckoutSagaStatus status,` | Current state | Enum |
| `String reservationId,` | Inventory reservation id | **Nullable** — `null` until reserve succeeds |
| `String paymentId,` | Payment id | **Nullable** until payment succeeds |
| `String failureReason,` | Error reason | **Nullable** on success |
| `String failedStep,` | Failed step | **Nullable** on success |
| `String lastError,` | Detail message | **Nullable** on success |
| `Instant createdAt,` | Creation time | Non-null by DB constraint |
| `Instant updatedAt,` | Last update | Non-null by DB constraint |
| `long version)` | Optimistic lock | **Primitive `long`** — not `Long`. Never null |
| `}` | End record | — |

### 🔑 Record vs class vs Lombok — the honest comparison

| Option | Pros | Cons |
|---|---|---|
| **Record (chosen)** | Immutable by default; concise; free equals/hashCode; Java-native (no dependency) | **No setters** — Spring's `@ConfigurationProperties` binding would need `@ConstructorBinding` (not used here — this is *not* a properties class); can't have mutable fields; can't extend |
| **Lombok `@Data`** | Concise source; getters/setters; equals/hashCode | **New dependency** (would change `build.gradle` + `gradle.lockfile` — the file-purpose table says they're `REFERENCE CHECK` unchanged, so Lombok was explicitly not added); code generation via annotation processor (build complexity) |
| **Plain class** | Full control; setters for mutability | 60+ lines of boilerplate |
| **Builder** | Readable construction for many fields | More boilerplate; overkill for a 10-field record |

**Chosen: record** — perfect for "immutable snapshot". The repository (`CheckoutSagaRepository.java` in File 28.12) constructs a new record on every state change. **The version bump logic in `CheckoutSagaStateService.save()`** creates `new CheckoutSaga(..., saga.version() + 1)`. So every transition = a new record = new version.

### ⚠️ Honest gaps / subtle risks

1. **`record` with 10 fields** — construction is error-prone (positional args). The `new CheckoutSaga(...)` call sites (in `CheckoutSagaStateService.save()` and `CheckoutSagaRepository.map()`) must get the parameter order *exactly* right. A builder would reduce this risk. **Concrete risk:** if someone swaps `failureReason` and `failedStep`, tests might still pass if the values happen to be similar. A unit test specifically asserting each field's value after a transition would catch it. Not shown.
2. **`equals` includes `version`** — so comparing two records `assertEquals(expected, actual)` fails if versions differ even when all *semantic* fields match. Tests that compare saga objects must be version-aware. Not a bug, but a foot-gun.
3. **No `withXxx(...)` helper methods** — `save()` in `CheckoutSagaStateService` constructs a full new record manually. Boilerplate. A pattern like `saga.withStatus(newStatus).withUpdatedAt(...)` would be more readable. Not implemented.
4. **Nullable fields** — using `String` for `reservationId` means you can't *statically* enforce "if status is COMPLETED, reservationId must be non-null". `Optional<String>` would be more type-safe but records with `Optional` fields are discouraged in Java. A `sealed interface` state pattern (each state = a different subtype carrying its required fields) would be the most type-safe — overkill for this slice.

---

## File 28.10 — `CheckoutConflictException.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

public class CheckoutConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    private final String reasonCode;
    private final String failedStep;

    public CheckoutConflictException(String reasonCode, String failedStep, String message) {
        super(message);
        this.reasonCode = reasonCode;
        this.failedStep = failedStep;
    }

    public CheckoutConflictException(String reasonCode, String failedStep, String message, Throwable cause) {
        super(message, cause);
        this.reasonCode = reasonCode;
        this.failedStep = failedStep;
    }

    public String reasonCode() {
        return reasonCode;
    }

    public String failedStep() {
        return failedStep;
    }
}
```

### 🧒 Plain-English "what this file is"

A custom **business-failure exception** carrying two extra fields (`reasonCode`, `failedStep`) that become part of the HTTP 409 response body. **It is not a technical error** — it's a *business* outcome: "the checkout failed for a known reason".

### 🎭 Story to remember

**Story: "The Failure Report Form"**
When the orchestrator discovers a business failure (payment declined, stock insufficient), it doesn't just throw a generic `Exception` — it fills out a **Failure Report Form** with three fields:
- `message` — human summary: "Checkout failed at PAYMENT (PROVIDER_DECLINED)"
- `reasonCode` — machine-readable: `"PROVIDER_DECLINED"`
- `failedStep` — which stage: `"PAYMENT"`

The REST layer's `ProblemDetailsExceptionHandler` (File 28.19) catches this form and translates it into an HTTP **409 Conflict** response with `application/problem+json` body:
```json
{
  "type": "about:blank",
  "title": "Checkout failed",
  "status": 409,
  "code": "CHECKOUT_FAILED",
  "reasonCode": "PROVIDER_DECLINED",
  "failedStep": "PAYMENT",
  "correlationId": "corr-saga-decline-1"
}
```

### Line-by-line annotations

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | — |
| `public class CheckoutConflictException extends RuntimeException {` | Extend `RuntimeException` | **Why `RuntimeException` (unchecked) and not `Exception` (checked)?** Unchecked = no `throws` declarations needed. The orchestrator throws it; the `@RestControllerAdvice` catches it globally. Checked exceptions would force every intermediate method to declare `throws CheckoutConflictException` — noisy. **Trade-off:** unchecked exceptions can be missed — a caller might not realize it needs to catch this. Here the *handler* is a global advice, so it's caught once — no risk of missing |
| `private static final long serialVersionUID = 1L;` | Serialization version | **Why is this here?** Java serialization (e.g., if the exception were ever sent over RMI or put in a session) uses `serialVersionUID` to check compatibility. **Honest note:** in modern Spring Boot microservices, Java serialization is rarely used for exceptions crossing boundaries (JSON is). This is IDE-generated boilerplate. Some linters warn if missing on `Serializable` classes (`Throwable` implements `Serializable`). Including it silences those warnings. **Not harmful, not essential** |
| `private final String reasonCode;` | Field 1 | **`final`** — immutable once set. Good practice: a failure form shouldn't mutate after creation |
| `private final String failedStep;` | Field 2 | — |
| `public CheckoutConflictException(String reasonCode, String failedStep, String message) {` | Constructor 1 | — |
| `super(message);` | Pass message to `RuntimeException` | — |
| `this.reasonCode = reasonCode;` | Store | — |
| `this.failedStep = failedStep;` | Store | — |
| `}` | End constructor | — |
| `public CheckoutConflictException(String reasonCode, String failedStep, String message, Throwable cause) {` | Constructor 2 (with cause) | — |
| `super(message, cause);` | **Preserve cause chain** | **Why a second constructor?** When the orchestrator catches a `CheckoutDependencyException` and rethrows as `CheckoutConflictException` (see `orchestrate()` in File 28.17), the original exception is preserved as `cause`. This preserves the stack trace for logs — critical for debugging. Without `cause`, you'd only see "checkout failed" with no context |
| `this.reasonCode = reasonCode;` | Store | — |
| `this.failedStep = failedStep;` | Store | — |
| `}` | End constructor | — |
| `public String reasonCode() {` | Accessor | **Why no `get` prefix?** Records use bare names (`record.foo()`). Exceptions typically use `getReasonCode()`. The author chose record-style — a minor style inconsistency with `CheckoutSaga` (which is a record so bare names are forced). **Honest note:** this inconsistency is cosmetic; both work |
| `return reasonCode;` | — | — |
| `}` | — | — |
| `public String failedStep() {` | Accessor | — |
| `return failedStep;` | — | — |
| `}` | — | — |
| `}` | End class | — |

### 🔑 Why exception design matters (the "shape of failure")

In this codebase, there are **two** custom exceptions:

- **`CheckoutConflictException`** — business failure → **HTTP 409**. Carries `reasonCode`, `failedStep`.
- **`CheckoutDependencyException`** — technical failure (network, 5xx, auth) → drives retry/circuit breaker → eventually becomes `CheckoutConflictException` at the orchestrator boundary.

**Why the split?** Because the retry logic needs to distinguish "this is retryable" (network blip) from "this is not retryable" (payment declined). See File 28.11 (below) — it has a `retryable` boolean. `CheckoutConflictException` has no such field — business failures are *never* retryable by the orchestrator (a declined card won't magically approve on retry).

**The flow:**
```
downstream 5xx → CheckoutDependencyException(retryable=true) → retry up to 3× → still fails
→ orchestrator wraps into CheckoutConflictException → HTTP 409
```
```
payment decline (4xx) → CheckoutDependencyException(retryable=false) → no retry → orchestrator wraps → HTTP 409
```
```
insufficient stock (409 from inventory) → CheckoutDependencyException(retryable=false) → no retry → orchestrator wraps → HTTP 409
```

### ⚠️ Honest gaps

1. **`reasonCode()` / `failedStep()` vs `getReasonCode()` / `getFailedStep()`** — inconsistent with JavaBean style. Some serialization frameworks (Jackson) look for `get*` by default. **But** this exception is caught by the `@RestControllerAdvice` handler and translated to a `ProblemDetail` *manually* (via `detail.setProperty(...)`), so Jackson never serializes this exception directly. If a future change made it serializable (e.g., for event publishing), the missing `get` prefixes could be an issue.
2. **No validation on constructor args** — `reasonCode=null` is accepted. The handler would set `"reasonCode": null` in the JSON. All call sites in the codebase pass non-null literals or fields, so this is latent. A `Objects.requireNonNull(reasonCode)` would harden it.
3. **`serialVersionUID = 1L`** — if the class changes (new field, new constructor), the UID should bump *if* Java serialization is used across versions. Since it isn't, `1L` forever is fine. But a linter might complain if you add fields without bumping UID — the pragmatic answer is "ignore, we don't serialize".

---

## File 28.11 — `CheckoutDependencyException.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

public class CheckoutDependencyException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    private final String step;
    private final String reasonCode;
    private final boolean retryable;

    public CheckoutDependencyException(String step, String reasonCode, String message, boolean retryable) {
        super(message);
        this.step = step;
        this.reasonCode = reasonCode;
        this.retryable = retryable;
    }

    public CheckoutDependencyException(
            String step, String reasonCode, String message, boolean retryable, Throwable cause) {
        super(message, cause);
        this.step = step;
        this.reasonCode = reasonCode;
        this.retryable = retryable;
    }

    public String step() {
        return step;
    }

    public String reasonCode() {
        return reasonCode;
    }

    public boolean retryable() {
        return retryable;
    }
}
```

### 🧒 Plain-English "what this file is"

A custom **technical-failure exception** carrying three fields:
- `step` — which downstream operation failed (`INVENTORY`, `PAYMENT`, `INVENTORY_COMMIT`)
- `reasonCode` — machine-readable code (`CIRCUIT_OPEN`, `NETWORK_ERROR`, `TOKEN_ERROR`, `DOWNSTREAM_503`, `INSUFFICIENT_STOCK`, `PROVIDER_DECLINED`, …)
- `retryable` — **should the retry loop try again?**

**The `retryable` flag is the star.** It's what makes the retry loop smart:
- Network blip or 5xx → **true** → try up to `maxAttempts=3` with backoff.
- Payment declined (4xx) → **false** → do not retry; go straight to compensation.
- Insufficient stock (409) → **false** → do not retry.
- Circuit open → **true** — but interesting: the circuit breaker throws this when open; then the retry loop sees retryable=true, and **waits `backoffMs` between attempts, but each retry hits the breaker again (still open), so it wastes backoff time**. That's a *known inefficiency* in this design — see honest note below.

### 🎭 Story to remember

**Story: "The Do-Not-Retry-This Report"**
When the orchestrator's HTTP client gets a failure from inventory or payment, it fills out a form with three checkboxes:
- **WHICH STEP** (inventory? payment? inventory commit?) — for the 409's `failedStep` field.
- **WHY** (a code like `PROVIDER_DECLINED` or `NETWORK_ERROR`) — for the 409's `reasonCode`.
- **RETRY?** ✅ or ❌ — for the retry loop to decide.

**Examples:**
- Inventory returned HTTP 503 → `retryable=true` → retry loop tries again (up to 3×).
- Payment returned HTTP 402/409 (`PROVIDER_DECLINED`) → `retryable=false` → give up immediately, go compensate.
- Token endpoint returned 401 → `retryable=false` → misconfigured secret; retrying won't help.
- Token endpoint timeout → `retryable=true` → transient; retry.
- Circuit breaker open → `retryable=true` → **but the retry is futile** because the breaker is still open. This is a known inefficiency — the code doesn't short-circuit retries for `CIRCUIT_OPEN`.

### Line-by-line annotations

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | — |
| `public class CheckoutDependencyException extends RuntimeException {` | Runtime exception | Same reasoning as `CheckoutConflictException` — unchecked |
| `private static final long serialVersionUID = 1L;` | Serialization version | Boilerplate |
| `private final String step;` | Field 1 | e.g., `"INVENTORY"`, `"PAYMENT"`, `"INVENTORY_COMMIT"` |
| `private final String reasonCode;` | Field 2 | e.g., `"PROVIDER_DECLINED"`, `"CIRCUIT_OPEN"`, `"NETWORK_ERROR"` |
| `private final boolean retryable;` | Field 3 | **The decision flag** for retry logic |
| `public CheckoutDependencyException(String step, String reasonCode, String message, boolean retryable) {` | Constructor 1 | — |
| `super(message);` | Pass message | — |
| `this.step = step;` | Store | — |
| `this.reasonCode = reasonCode;` | Store | — |
| `this.retryable = retryable;` | Store | — |
| `}` | — | — |
| `public CheckoutDependencyException(` | Constructor 2 (with cause) | — |
| `String step, String reasonCode, String message, boolean retryable, Throwable cause) {` | Signature | — |
| `super(message, cause);` | **Preserve cause** | Critical for debugging — the original exception (e.g., `HttpTimeoutException`) is preserved |
| `this.step = step;` | Store | — |
| `this.reasonCode = reasonCode;` | Store | — |
| `this.retryable = retryable;` | Store | — |
| `}` | — | — |
| `public String step() {` | Accessor | — |
| `return step;` | — | — |
| `}` | — | — |
| `public String reasonCode() {` | Accessor | — |
| `return reasonCode;` | — | — |
| `}` | — | — |
| `public boolean retryable() {` | Accessor | — |
| `return retryable;` | — | — |
| `}` | — | — |
| `}` | End class | — |

### 🔑 How `retryable` is set — the decision matrix (derived from `InventoryPaymentClient.java` + `OAuth2ClientCredentialsProvider.java`)

From the code visible in File 28.15 (Turn 4 will show it in full) and File 28.14, this is how `retryable` is set:

| Downstream HTTP status | `retryable` | Reason |
|---|---|---|
| 2xx (success) | n/a | No exception |
| 3xx (redirect) | n/a | HTTP client follows up to a limit; not typically seen |
| 4xx (400, 401, 403, 404, 409, 422) | **false** | Client error — retrying won't fix |
| 408 (Request Timeout) | **true** | Explicit retry signal per RFC |
| 429 (Too Many Requests) | **true** | Explicit retry signal (with backoff) |
| 5xx (500, 502, 503, 504) | **true** | Server error — transient; retry |
| Network error (`IOException`) | **true** | Transient connectivity |
| `InterruptedException` | **true** | Thread interrupted — but sets interrupt flag |
| Serialization error (`RuntimeException` from Jackson) | **false** | Bug in our request builder — retrying won't help |
| Invalid JSON response | **false** | Bug or protocol mismatch — retrying won't help |
| Token endpoint 5xx | **true** | Keycloak temporarily unavailable |
| Token endpoint 4xx | **false** | Bad client credentials — config issue |
| Token endpoint `IOException` | **true** | Transient |
| Empty `access_token` in response | **true** | Weird — token endpoint said 200 but gave no token. Retry *might* help if it was a race with a config change |
| Circuit open | **true** | See honest note |

**The exact code** (from `InventoryPaymentClient.sendJson`, paraphrased; full code in Turn 4):
```java
boolean retryable = status >= 500 || status == 408 || status == 429;
throw new CheckoutDependencyException(downstream, code, "...", retryable);
```

And the retry loop in `withRetry`:
```java
for (int attempt = 1; attempt <= attempts; attempt++) {
    circuitBreaker.beforeCall(downstream);  // may throw CIRCUIT_OPEN (retryable=true)
    try {
        JsonNode result = call.execute();
        circuitBreaker.onSuccess(downstream);
        return result;
    } catch (CheckoutDependencyException ex) {
        circuitBreaker.onFailure(downstream);
        last = ex;
        if (!ex.retryable() || attempt == attempts) {
            throw ex;
        }
        sleepBackoff(attempt, ex);
    }
}
```

**Notice:** `circuitBreaker.beforeCall(downstream)` is called **outside** the `try` block. So if it throws `CheckoutDependencyException("CIRCUIT_OPEN", ..., retryable=true)`, it does *not* hit the `catch` — it propagates immediately, **without retry**. Wait — let me re-read carefully... **This is a subtle detail**: `beforeCall` is inside the `for` loop but *before* the `try`. If `beforeCall` throws, the exception propagates up out of `withRetry` — **no retry happens for circuit-open**. That's actually the *correct* behavior: if the circuit is open, retrying is pointless; fail fast. **The `retryable=true` on the CIRCUIT_OPEN exception** is a bit misleading — the flag says "retryable" but this particular code path never retries it. **Honest note:** the flag is semantically wrong for this case, OR the code relies on the caller's retry loop NOT calling `withRetry` again. Either way, it works, but the semantics are confusing. A future cleanup might set `retryable=false` on CIRCUIT_OPEN (since it's thrown before the retry decision point) — or leave it true because the flag is only consulted by the *inner* catch, not the outer. **This is a subtlety worth flagging.**

### 🔑 Why two exception types — the design story

| Aspect | `CheckoutConflictException` | `CheckoutDependencyException` |
|---|---|---|
| **Meaning** | Business outcome: "checkout failed" | Technical failure: "this call broke" |
| **Fields** | `reasonCode`, `failedStep` | `step`, `reasonCode`, `retryable` |
| **Caught by** | `ProblemDetailsExceptionHandler` → HTTP 409 | Retry loop → may become `CheckoutConflictException` |
| **Retry?** | Never | Depends on `retryable` |
| **User sees?** | Yes (409 response) | Indirectly — the wrapping `CheckoutConflictException` becomes the response |
| **Logs as WARN?** | No (expected business outcome) | Yes (unexpected dependency failure) |

**Why not one exception with an enum kind?** Could be done. But two types:
- **Stronger type safety** — the retry loop catches `CheckoutDependencyException` specifically; a `CheckoutConflictException` thrown by business logic would NOT be retried (correct!).
- **Clearer intent** — reading `throw new CheckoutConflictException(...)` tells you it's a business outcome; `throw new CheckoutDependencyException(...)` tells you a downstream call failed.

### ⚠️ Honest gaps

1. **`retryable=true` on `CIRCUIT_OPEN`** — misleading (see above). The code path doesn't retry it, but the flag says it would. A future reader might "fix" this by moving `beforeCall` inside the try, causing retries on circuit open — wasteful. **Recommendation:** set `retryable=false` on `CIRCUIT_OPEN`.
2. **No `Retry-After` header parsing** — for 429 responses, the server often sends `Retry-After: 30` (seconds). The code uses its own `retryBackoffMs * attempt` (200ms, 400ms), ignoring the server's advice. **Risk:** retrying too fast against a rate-limited service. **Fix:** parse `Retry-After`, use `max(backoff, retryAfter)`.
3. **No jitter in backoff** — deterministic backoff (200ms, 400ms) means if 100 clients hit a service at once, they all retry at the *same* time — thundering herd. **Standard fix:** `backoff * (1 + random(0..0.5))`. Not implemented. **Risk:** during a real outage, retry storms. **Honest note:** at small scale (one order service instance), not critical; at scale, this is a real problem.
4. **No `step` enum** — `step` is a String (`"INVENTORY"`, `"PAYMENT"`). A typo (`"INVNETORY"`) would produce a wrong `failedStep` in the 409 response. An enum (shared with `CheckoutConflictException`) would prevent this. Not implemented.
5. **`serialVersionUID`** — same as `CheckoutConflictException` — boilerplate, not needed but harmless.
6. **No `toString()` override** — `RuntimeException.toString()` returns `ClassName: message`. If a log prints the exception, you see the message but not `step`/`reasonCode`/`retryable` in a structured way. **Not a bug** — the code logs `ex.reasonCode()` explicitly. But for `noisy` logging tools, a `toString` with all fields would help.

---

## Turn-3 wrap-up: memory hooks + checkpoints before Turn 4

### 🧠 Memory hooks for these 8 files

1. **`application.yml` = "the Ship's Settings Board"** — every dial has a default; env envelopes override.
2. **The Kafka block was *under `info:`* — the bug that didn't error.** YAML indentation is silent; enforce with tests.
3. **`V2__add_checkout_saga.sql` = "the Saga Notebook Ledger"** — PK=order_id (1:1), CHECK = 7 statuses, index = (status, updated_at) for recovery.
4. **`CheckoutSagaProperties` = "the Pilot's Laminated Checklist Card"** — 17 fields, every one with a default, manual getters/setters (no Lombok).
5. **`CheckoutSagaConfig` = "the Escort to the Registrar"** — 2 annotations, 0 logic; discovers properties at boot.
6. **`CheckoutSagaStatus` = "the 7 Weather Words"** — 3 terminal (`COMPLETED`, `COMPENSATED`, `FAILED`), 4 in-progress.
7. **`CheckoutSaga` = "the Parchment Snapshot"** — a `record` = immutable, free equals; every transition = new record.
8. **`CheckoutConflictException` = "the Failure Report Form"** — business failure → 409; carries `reasonCode`+`failedStep`.
9. **`CheckoutDependencyException` = "the Do-Not-Retry Report"** — technical failure → retry loop; carries `step`, `reasonCode`, `retryable`.

### ✅ Turn-3 checkpoints (what you now know)

- **YAML config** — every value uses `${ENV:default}`; local defaults are intentionally weak; the CI/shell-script overrides to real values.
- **DB schema** — one table, `checkout_sagas`, 1:1 with `orders`, optimistic `version`, status CHECK (7 values), composite index for recovery.
- **Properties class** — a typed mirror of the YAML; no `@Validated` (a gap), manual getters/setters to avoid adding Lombok.
- **Enum + record** — type-safe state + immutable snapshot; DB CHECK duplicates the enum values (must stay in sync).
- **Two exceptions** — `Conflict` (business) vs `Dependency` (technical). `retryable` flag in the technical one drives the retry loop. Known issues: CIRCUIT_OPEN has misleading `retryable=true`; no jitter; no `Retry-After` parsing.

### 📌 What Turn 4 will deliver

- **File 28.12** — `CheckoutSagaRepository.java` — the JdbcTemplate persistence for the saga table: `insertIfAbsent`, `find`, `update` with optimistic version check, error truncation.
- **File 28.13** — `SimpleCircuitBreaker.java` — per-downstream in-memory breaker; `beforeCall`, `onSuccess`, `onFailure`; synchronized state; why an in-memory breaker is enough for this slice.
- **File 28.14** — `OAuth2ClientCredentialsProvider.java` — real OAuth2 token fetch via HTTP Basic + form, cached with expiry safety margin, retryable vs non-retryable error mapping, no secret logging.
- **File 28.15** — `InventoryPaymentClient.java` — the big one: 6 downstream operations (`reserveInventory`, `commitReservation`, `releaseReservation`, `authorizePayment`, `refundPayment`), idempotency keys, correlation id, bearer token, retry loop, circuit breaker integration, JSON parsing, allow-listed provider.

Reply **"continue"** for Turn 4.

---

**End of Turn 3 of N.**
# Turn 4 of N — Files 28.12 through 28.15 (Saga Persistence, Circuit Breaker, OAuth2 Token Provider, Downstream HTTP Client)

**Continuity note:** Turn 1 = header/analogies/diagrams/scope/tree/table. Turn 2 = CI gate + shell script + Python driver. Turn 3 = config YAML, DB migration, properties, enum, record, the two exception classes. Turn 4 covers the **persistence + resilience + auth + wire-calling layers** — the four classes that make the orchestrator's "do something and survive failure" actually work.

**Rule I follow every turn:** (a) original content appears **verbatim**; (b) after each file I add layman explanation, analogy, line-by-line annotations, why-each-line-exists; (c) never delete or rewrite the original text; (d) gaps flagged honestly.

---

## File 28.12 — `CheckoutSagaRepository.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;

@Repository
public class CheckoutSagaRepository {
    private static final String COLUMNS = """
            order_id, status, reservation_id, payment_id, failure_reason, failed_step, last_error,
            created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public CheckoutSagaRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    public void insertIfAbsent(String orderId, Instant now) {
        OffsetDateTime timestamp = toOffsetDateTime(now);
        // ON CONFLICT makes idempotent POST /v1/orders replay safe without creating a second saga.
        jdbcTemplate.update("""
                        INSERT INTO checkout_sagas (
                            order_id, status, created_at, updated_at, version
                        ) VALUES (?, 'STARTED', ?, ?, 0)
                        ON CONFLICT (order_id) DO NOTHING
                        """,
                orderId, timestamp, timestamp);
    }

    public Optional<CheckoutSaga> find(String orderId) {
        List<CheckoutSaga> rows = jdbcTemplate.query(
                "SELECT " + COLUMNS + " FROM checkout_sagas WHERE order_id = ?",
                (rs, rowNum) -> map(rs), orderId);
        return rows.stream().findFirst();
    }

    public void update(CheckoutSaga saga, long expectedVersion) {
        int updated = jdbcTemplate.update("""
                        UPDATE checkout_sagas
                        SET status = ?, reservation_id = ?, payment_id = ?, failure_reason = ?,
                            failed_step = ?, last_error = ?, updated_at = ?, version = ?
                        WHERE order_id = ? AND version = ?
                        """,
                saga.status().name(), saga.reservationId(), saga.paymentId(), saga.failureReason(),
                saga.failedStep(), saga.lastError(), toOffsetDateTime(saga.updatedAt()), saga.version(),
                saga.orderId(), expectedVersion);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for checkout saga "
                    + saga.orderId());
        }
    }

    private static CheckoutSaga map(ResultSet rs) throws SQLException {
        return new CheckoutSaga(
                rs.getString("order_id"),
                CheckoutSagaStatus.valueOf(rs.getString("status")),
                rs.getString("reservation_id"),
                rs.getString("payment_id"),
                rs.getString("failure_reason"),
                rs.getString("failed_step"),
                rs.getString("last_error"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

### 🧒 Plain-English "what this file is"

This is the **database clerk** for the saga table. It knows exactly three jobs:

1. **`insertIfAbsent(orderId, now)`** — "Create a row if one doesn't exist. If it exists, silently do nothing." That is the magic that makes `POST /v1/orders` idempotent — replays can't create a second saga row.
2. **`find(orderId)`** — "Load the saga row as a `CheckoutSaga` Java object, or return `Optional.empty()` if there is no such row."
3. **`update(saga, expectedVersion)`** — "Save this new snapshot ONLY IF the DB row still has `version = expectedVersion`. If not, someone else changed the row concurrently — throw an exception."

**Why a dedicated repository class?** Because the orchestrator's state service should never write SQL directly. Keeping SQL in one class means (a) `EXPLAIN`-friendly, easy to review; (b) schema changes only touch one file; (c) the rest of the code operates on typed `CheckoutSaga` objects, not raw rows.

### 🎭 Story to remember

**Story: "The Filing Clerk with a Padlock"**
The Filing Clerk (`CheckoutSagaRepository`) sits between the Saga State Service (the boss) and the filing cabinet (`checkout_sagas` table). The Clerk has three instructions taped to his desk:

1. **"File if missing."** When the boss says "start a saga for order X" — the clerk looks in the drawer. If there's already a folder for order X (from a retried POST), the clerk *pretends to file it* and moves on. **No duplicate folders ever.** This is the `ON CONFLICT DO NOTHING`.
2. **"Fetch the folder."** When the boss says "show me order X", the clerk pulls the folder and reads it into a typed form (`CheckoutSaga` record).
3. **"Lock before write."** The folder has a **revision number** printed on it (`version`). Before the clerk writes, he checks: *"the boss thinks the folder is at revision 5 — but I see revision 6. Someone else updated it."* Then he **slams the padlock** (`throw new IllegalStateException`). This prevents two threads from silently overwriting each other's updates.

### Line-by-line annotations

#### Package, imports, class header

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package declaration | Groups with other saga classes |
| `import org.springframework.jdbc.core.JdbcTemplate;` | Spring's SQL helper | Wraps JDBC — you call `jdbcTemplate.update(sql, args...)` and it handles connection, prepared statement, params, and closing. **Why JdbcTemplate not JPA?** The doc says "each service owns its DB" — the order service uses raw SQL for clarity and control (no ORM magic, easy to see the exact SQL that runs). JPA would add Hibernate dependencies and hide the SQL |
| `import org.springframework.stereotype.Repository;` | Annotation | Marks the class as a Spring-managed bean (so it's auto-detected in `@ComponentScan` and injectable) |
| `import java.sql.ResultSet;` | JDBC result | For reading rows |
| `import java.sql.SQLException;` | JDBC exception | For the `map(rs)` method signature |
| `import java.time.Instant;` | Timestamp | The domain's time type |
| `import java.time.OffsetDateTime;` | JDBC-friendly timestamp | **Why both?** Java domain uses `Instant` (always UTC, simple). Postgres `TIMESTAMPTZ` maps to `OffsetDateTime` in the JDBC driver. So we convert between the two at the repository boundary |
| `import java.time.ZoneOffset;` | UTC offset | For `OffsetDateTime.ofInstant(instant, ZoneOffset.UTC)` |
| `import java.util.List;` | List | For `jdbcTemplate.query` return |
| `import java.util.Optional;` | Optional | For `find` return type |
| `@Repository` | Spring marker | Marks as a data-access bean. **Also triggers exception translation**: Spring wraps `DataAccessException` around raw `SQLException` so callers can catch a consistent exception type instead of having to know about JDBC specifics. (Spring's `@Repository` + `PersistenceExceptionTranslationPostProcessor` is why this matters.) |
| `public class CheckoutSagaRepository {` | Class | — |

#### `COLUMNS` constant

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private static final String COLUMNS = """` | A text block constant | **Java 15+ text block** — triple-quote string with newlines preserved. Makes long SQL readable |
| `order_id, status, reservation_id, payment_id, failure_reason, failed_step, last_error,` | First line of columns | — |
| `created_at, updated_at, version` | Second line | — |
| `""";` | End text block | — |

**Why a `COLUMNS` constant?** The `SELECT` query needs the same column list as the `map` method reads. Putting the list in one place means adding a column → update `COLUMNS` *and* `map()` — one grep tells you all the places to touch. **Alternative:** `SELECT *`. The author chose explicit columns. **Reason:** explicit is safer — if a migration renames a column, `SELECT *` silently includes new columns you don't map; explicit fails loudly at compile/run time. Also: explicit avoids `SELECT *` performance pitfalls (no using an index that doesn't cover all columns).

#### Constructor

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private final JdbcTemplate jdbcTemplate;` | Field | `final` — never reassigned; constructor injection |
| `public CheckoutSagaRepository(JdbcTemplate jdbcTemplate) {` | Constructor | Spring injects the `JdbcTemplate` bean (which is auto-configured from `spring.datasource.*` in `application.yml`) |
| `this.jdbcTemplate = jdbcTemplate;` | Store | — |
| `}` | End constructor | — |

**Why constructor injection and not `@Autowired` field injection?**
- **Final field** — object can't be constructed without the dependency; makes it null-safe.
- **Testability** — you can `new CheckoutSagaRepository(mockJdbcTemplate)` in a unit test without Spring.
- **Immutability** — `final` prevents later reassignment.
**Trade-off:** more verbose constructors for classes with many dependencies. Modern Spring encourages constructor injection (it's the default in Spring Boot 3+).

#### `insertIfAbsent`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public void insertIfAbsent(String orderId, Instant now) {` | Insert a row if not present | — |
| `OffsetDateTime timestamp = toOffsetDateTime(now);` | Convert to DB-friendly type | **Why pass `now` in?** Because the caller (`CheckoutSagaStateService.begin`) passes `clock.instant()`. This makes the method **testable** — pass a fixed time in tests. If the repo called `Instant.now()` internally, tests couldn't freeze time |
| `// ON CONFLICT makes idempotent POST /v1/orders replay safe without creating a second saga.` | Comment | **Explains the *why* of the SQL** — without this comment, someone might "optimize" away the `ON CONFLICT` clause thinking it's unnecessary |
| `jdbcTemplate.update("""` | SQL update call | `update` returns the number of rows affected (unused here — the method returns `void`) |
| `INSERT INTO checkout_sagas (` | Insert statement | — |
| `order_id, status, created_at, updated_at, version` | Columns | **Only 5 columns set** — `status` is `'STARTED'` (hard-coded in VALUES), `version` is `0` (explicit). The other 5 columns (`reservation_id`, `payment_id`, `failure_reason`, `failed_step`, `last_error`) are **nullable and left as NULL** |
| `) VALUES (?, 'STARTED', ?, ?, 0)` | Placeholders + literals | **`?` = parameter** (safe against SQL injection, properly quoted by JDBC). **`'STARTED'` and `0` are literals** — hard-coded. **Honest note:** `'STARTED'` as a literal in SQL rather than a bind parameter is a code-smell — if `CheckoutSagaStatus.STARTED` were renamed, this SQL would break at runtime. Alternative: `?` with `CheckoutSagaStatus.STARTED.name()` as the parameter. The author chose the literal for brevity; it's safe (the CHECK constraint allows it) but couples the SQL to the enum's name |
| `ON CONFLICT (order_id) DO NOTHING` | **Idempotent insert** | Postgres-specific. **Without this**, a second call with the same `orderId` would raise `23505 unique_violation` and the transaction would roll back — making POST /v1/orders replays fail. **With this**, the insert silently does nothing — the existing row is kept. **Why `order_id` in parens?** Because it tells Postgres which unique constraint to check — the primary key on `order_id`. If you omit the column list, `ON CONFLICT DO NOTHING` handles *any* conflict — usually fine, but explicit is better |
| `""",` | End text block | — |
| `orderId, timestamp, timestamp);` | Parameters | Maps `?` in order: `orderId` → first `?`, `timestamp` → second `?` (created_at), `timestamp` → third `?` (updated_at). Both timestamps are the same value |

**What does `insertIfAbsent` do when the saga already exists?**
Nothing — the existing row is left untouched. **Important:** this means a replayed POST does NOT reset the saga to `STARTED`. If the saga was already `COMPLETED`, it stays `COMPLETED`. Good — that's what idempotency means.

#### `find`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public Optional<CheckoutSaga> find(String orderId) {` | Fetch a saga | `Optional` — the caller *must* handle "not found"; can't forget |
| `List<CheckoutSaga> rows = jdbcTemplate.query(` | Query rows | **`query`** (not `queryForObject`) — because `queryForObject` throws if 0 rows; `Optional` semantics are cleaner with `query` returning a list |
| `"SELECT " + COLUMNS + " FROM checkout_sagas WHERE order_id = ?",` | SQL | String concat with `COLUMNS` constant |
| `(rs, rowNum) -> map(rs), orderId);` | RowMapper lambda | **`(rs, rowNum) -> map(rs)`** — Spring calls this lambda for each row. `map(rs)` converts `ResultSet` to `CheckoutSaga`. `rowNum` is unused (the second param) |
| `return rows.stream().findFirst();` | First row as `Optional` | Since `order_id` is the primary key, at most one row — `findFirst()` is idiomatic |

**Why not `queryForObject` with `Optional`?** Spring's `queryForObject` can return `null` (not `Optional`) — the caller would need to wrap. Using `query` + `stream().findFirst()` is a common pattern that's explicit about optionality.

#### `update` — the optimistic-lock heart

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public void update(CheckoutSaga saga, long expectedVersion) {` | Save a new snapshot; require version match | **Two `CheckoutSaga` concepts**: the parameter `saga` has the *new* values (with bumped version); the parameter `expectedVersion` is what the DB row should currently have. If they don't match, someone else won between the read and this write |
| `int updated = jdbcTemplate.update("""` | Capture row count | `update` returns how many rows matched |
| `UPDATE checkout_sagas` | Update statement | — |
| `SET status = ?, reservation_id = ?, payment_id = ?, failure_reason = ?,` | SET clause 1 | — |
| `failed_step = ?, last_error = ?, updated_at = ?, version = ?` | SET clause 2 | **`version = ?`** — sets the NEW version. The caller (`CheckoutSagaStateService.save`) computed `saga.version() + 1`. So the new version stored is old+1 |
| `WHERE order_id = ? AND version = ?` | **The optimistic lock** | **Two conditions**: (1) correct order; (2) the DB row still has `expectedVersion`. If another thread already bumped version, this UPDATE affects 0 rows — the `updated != 1` check below catches that |
| `""",` | — | — |
| `saga.status().name(), saga.reservationId(), saga.paymentId(), saga.failureReason(),` | Bind args 1–4 | **`.name()`** — enum to String. **`reservationId` etc. are nullable** — JdbcTemplate binds `null` correctly (as SQL NULL) |
| `saga.failedStep(), saga.lastError(), toOffsetDateTime(saga.updatedAt()), saga.version(),` | Bind args 5–8 | **`saga.version()`** — the NEW version (already bumped) |
| `saga.orderId(), expectedVersion);` | Bind args 9–10 | **`expectedVersion`** — the OLD version, used in WHERE |
| `if (updated != 1) {` | Check row count | — |
| `throw new IllegalStateException("Concurrent modification detected for checkout saga "` | Throw on conflict | **`IllegalStateException`** (unchecked) — a programming/concurrency error, not a business outcome. **Why not a checked exception?** The caller (`CheckoutSagaStateService.save`) doesn't catch it specially — it propagates. **Honest note:** this is a *retryable* condition if handled well, but the code currently does NOT retry — it bubbles up and fails the request. For low-concurrency scenarios (one order-service instance), this rarely fires. For multi-instance production, this should be retried with a fresh read |
| `+ saga.orderId());` | Include order id in message | For debugging — tells you which saga had the conflict |
| `}` | End if | — |
| `}` | End method | — |

**The concurrency scenario this prevents:**
```
Thread A: read saga (version=3)
Thread B: read saga (version=3)
Thread A: update (WHERE version=3) → succeeds, version becomes 4 ✓
Thread B: update (WHERE version=3) → 0 rows affected → throws IllegalStateException ✗
```
**Result:** Thread A's update is preserved; Thread B is told to re-read and try again (which the current code doesn't do — gap).

**Why isn't `SELECT ... FOR UPDATE` used instead?** `FOR UPDATE` locks the row from the start of the transaction until commit — heavy-handed. Optimistic locking (version check) only pays the cost when there's actually a conflict. **Trade-off:** optimistic is faster in low-contention, but requires the caller to handle the "retry on conflict" case. Here the caller doesn't retry — so **under contention, sagas fail hard**. That's a real gap.

#### `map()` — ResultSet to record

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private static CheckoutSaga map(ResultSet rs) throws SQLException {` | Convert one row | **`static`** — no `this` needed |
| `return new CheckoutSaga(` | Construct record | — |
| `rs.getString("order_id"),` | Field 1 | **Column name string** — Postgres lowercases unquoted identifiers, so `order_id` matches the migration's `order_id` |
| `CheckoutSagaStatus.valueOf(rs.getString("status")),` | Field 2 | **`valueOf`** parses the string into the enum. **Risk:** if DB has an unexpected status string, `valueOf` throws `IllegalArgumentException` at read time. The DB CHECK constraint prevents this in normal operation, but if someone bypasses the constraint, reads will explode |
| `rs.getString("reservation_id"),` | Field 3 | Returns `null` if NULL |
| `rs.getString("payment_id"),` | Field 4 | — |
| `rs.getString("failure_reason"),` | Field 5 | — |
| `rs.getString("failed_step"),` | Field 6 | — |
| `rs.getString("last_error"),` | Field 7 | — |
| `toInstant(rs.getObject("created_at", OffsetDateTime.class)),` | Field 8 | **`getObject(..., OffsetDateTime.class)`** — better than `rs.getTimestamp` (which has timezone quirks). Direct mapping to `OffsetDateTime` is Postgres-aware |
| `toInstant(rs.getObject("updated_at", OffsetDateTime.class)),` | Field 9 | — |
| `rs.getLong("version"));` | Field 10 | — |
| `}` | End record construction | — |
| `}` | End method | — |

#### Time conversion helpers

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private static OffsetDateTime toOffsetDateTime(Instant instant) {` | Instant → OffsetDateTime | — |
| `return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);` | **Force UTC** | `Instant` is always UTC internally, but `OffsetDateTime` carries a zone. Using `ZoneOffset.UTC` makes it explicit — the DB stores `TIMESTAMPTZ` which knows the offset. **Why not `ZoneId.systemDefault()`?** That would make the stored offset depend on the machine's timezone — a bug waiting to happen. UTC is the only safe default |
| `}` | — | — |
| `private static Instant toInstant(OffsetDateTime value) {` | OffsetDateTime → Instant | — |
| `return value == null ? null : value.toInstant();` | Null-safe | **`value == null`** check — `getObject` returns null for NULL columns. `.toInstant()` on null would NPE. The ternary guards it. **Why not `Optional`?** Records don't like `Optional` fields — better to allow null and let callers check. The DB constraint (`NOT NULL` on `created_at`/`updated_at`) means the null path is defensive-only |
| `}` | — | — |

### 🔑 Why every method exists — the complete picture

| Method | Called by | Purpose |
|---|---|---|
| `insertIfAbsent` | `CheckoutSagaStateService.begin` | Create saga row on first order POST; no-op on replay |
| `find` | `CheckoutSagaStateService.require`, `.get`, etc. | Load current saga state for reading/transitioning |
| `update` | `CheckoutSagaStateService.save` | Persist state transitions with optimistic lock |
| `map` | `find` (via RowMapper lambda) | Convert JDBC row to record |
| `toOffsetDateTime`/`toInstant` | `insertIfAbsent`, `update`, `map` | Time conversion at the JDBC boundary |

### ⚠️ Honest gaps / subtle risks

1. **No retry on optimistic-lock conflict.** When `update` throws `IllegalStateException`, the caller (`CheckoutSagaStateService.save` in File 28.16) does not catch it — it propagates to the controller, which returns HTTP 500. Under contention, a legitimate request fails. **Proper fix**: retry the transition with a fresh `find` (up to N times). Not in this slice.
2. **`'STARTED'` as SQL literal.** If someone refactors `CheckoutSagaStatus.STARTED` to `INITIATED`, the SQL still inserts `'STARTED'` — the DB CHECK would reject it, and the insert fails. A bind parameter (`?` + `STARTED.name()`) would couple them properly. Minor maintenance risk.
3. **`rs.getString("status")` + `valueOf` can NPE/IAE.** If a row has `status = NULL` (shouldn't happen, `NOT NULL` constraint), `getString` returns null → `valueOf(null)` throws NPE. If a row has an unknown status, `valueOf` throws IAE. Both are contract violations — the CHECK constraint + NOT NULL prevent them, but no defensive code. Fine for now.
4. **No `listByStatus` or `listStuck` query.** Slice 29's recovery endpoint and Slice 31's expiry worker will need "find all sagas in COMPENSATING" or "find all sagas in INVENTORY_RESERVED older than 1h". The repository doesn't expose these yet. **The `(status, updated_at)` index suggests they're coming** — the index is built for that future query, not used in this slice. Honest: index is forward-looking.
5. **`jdbcTemplate.update` return value in `insertIfAbsent` ignored.** If for some reason the INSERT fails to insert (say the row didn't exist and something blocked the insert — not possible with ON CONFLICT DO NOTHING, but theoretically), we'd silently continue. The method returns `void`. Could return the row count or check it. Minor.
6. **No `@Transactional` on the repository.** The `CheckoutSagaStateService` (File 28.16) has `@Transactional` on its methods; the repository calls happen inside those transactions. Correct layering — repository is stateless, transactions live in the service. If someone called repository methods directly outside a transaction, they'd each get their own auto-commit. Fine as long as discipline is kept.
7. **`map` method could use Spring's `DataClassRowMapper`.** Spring 6+ can auto-map a `ResultSet` to a record constructor — you'd write `new DataClassRowMapper<>(CheckoutSaga.class)` and skip the manual `map`. **Why did the author do it manually?** Control over the `OffsetDateTime → Instant` conversion — `DataClassRowMapper` would try to convert directly, which may fail for `Instant` from `TIMESTAMPTZ` in some JDBC drivers. Manual is safe. Also: explicit `map` is easy to grep.

---

## File 28.13 — `SimpleCircuitBreaker.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

import org.springframework.stereotype.Component;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class SimpleCircuitBreaker {
    private final CheckoutSagaProperties properties;
    private final Map<String, State> states = new ConcurrentHashMap<>();

    public SimpleCircuitBreaker(CheckoutSagaProperties properties) {
        this.properties = properties;
    }

    public void beforeCall(String downstream) {
        State state = states.computeIfAbsent(downstream, ignored -> new State());
        synchronized (state) {
            if (state.openUntilMillis > System.currentTimeMillis()) {
                throw new CheckoutDependencyException(downstream, "CIRCUIT_OPEN",
                        "Circuit breaker is open for " + downstream, true);
            }
        }
    }

    public void onSuccess(String downstream) {
        State state = states.computeIfAbsent(downstream, ignored -> new State());
        synchronized (state) {
            state.failures = 0;
            state.openUntilMillis = 0L;
        }
    }

    public void onFailure(String downstream) {
        State state = states.computeIfAbsent(downstream, ignored -> new State());
        synchronized (state) {
            state.failures++;
            if (state.failures >= properties.getCircuitFailureThreshold()) {
                state.openUntilMillis = System.currentTimeMillis() + properties.getCircuitOpenMs();
                state.failures = 0;
            }
        }
    }

    private static final class State {
        private int failures;
        private long openUntilMillis;
    }
}
```

### 🧒 Plain-English "what this file is"

This is a **per-downstream circuit breaker** — the "stop calling a sick service" feature.

**Mental model:** for each downstream (`"inventory"`, `"payment"`), keep a small state object:
- `failures` — how many consecutive failures have happened
- `openUntilMillis` — if we've decided to "open the breaker", this is the timestamp until which we refuse to call

**The three operations:**
1. **`beforeCall(downstream)`** — check if the breaker is open. If `now < openUntilMillis`, throw `CIRCUIT_OPEN` (fail fast). Otherwise, proceed.
2. **`onSuccess(downstream)`** — reset: `failures = 0`, `openUntilMillis = 0`. This heals the breaker.
3. **`onFailure(downstream)`** — increment `failures`. If `failures >= threshold` (default 5), **open** the breaker until `now + openMs` (default 10s), and reset `failures = 0`.

**Why per-downstream?** Because a sick inventory service shouldn't block payment calls. Each downstream has its own breaker, its own counter. The `Map<String, State>` keyed by `"inventory"` / `"payment"` implements this.

### 🎭 Story to remember

**Story: "The Doorman for Each Vendor"**
The orchestrator has two vendors it calls often: the Restaurant (`inventory`) and the Taxi Company (`payment`). Each has a **Doorman** outside its door.
The Doorman has a small chalkboard showing: *"consecutive failures: N"* and *"door locked until: HH:MM:SS"*.
- **When the orchestrator arrives to make a call** (`beforeCall`), the Doorman checks his chalkboard. If the "locked until" time is in the future, he says **"NOT TODAY — CIRCUIT_OPEN"** and slams the door. The orchestrator doesn't waste time knocking.
- **When a call succeeds** (`onSuccess`), the Doorman wipes the chalkboard clean: *"failures: 0, locked until: —"*. The vendor is healthy again.
- **When a call fails** (`onFailure`), the Doorman adds a tally mark. If the tally reaches **5**, he writes *"locked until 10 seconds from now"* and resets the tally to 0. **"FIVE STRIKES AND YOU'RE OUT — but only for 10 seconds."** After 10 seconds, the door unlocks and the orchestrator can try again.

**Why 10 seconds?** Because that's roughly the time a transient outage (JVM GC pause, DB failover, brief network glitch) resolves. Longer than that and the downstream is probably down for real — retrying every 10 seconds is a reasonable probe cadence without hammering.

**Why 5 failures?** Enough to not trip on a single blip; low enough to protect quickly. **Trade-off:** aggressive setting (5) means occasional false-openings; conservative setting (20) means longer windows of hammering a sick service.

### Line-by-line annotations

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | — |
| `import org.springframework.stereotype.Component;` | Spring stereotype | Marks the class as a bean — auto-detected and injectable |
| `import java.util.Map;` | Interface | — |
| `import java.util.concurrent.ConcurrentHashMap;` | **Thread-safe map** | **Why `ConcurrentHashMap` and not `HashMap`?** Multiple threads (concurrent requests) call this class simultaneously. `HashMap` would corrupt under concurrent writes; `ConcurrentHashMap` is designed for multi-thread safety without external locking. **Trade-off:** slightly slower per op than `HashMap`, but no `ConcurrentModificationException` risk |
| `@Component` | Spring bean | **Why `@Component` and not `@Service`?** Either works — `@Component` is the generic stereotype. `@Service` is a specialization of `@Component` for service-layer classes. Here `@Component` is honest (it's a technical utility, not a domain service) |
| `public class SimpleCircuitBreaker {` | Class | — |
| `private final CheckoutSagaProperties properties;` | Config | Injected; read for `circuitFailureThreshold` and `circuitOpenMs` |
| `private final Map<String, State> states = new ConcurrentHashMap<>();` | Per-downstream state map | **Key = downstream name** (`"inventory"`, `"payment"`). **Value = `State` object** (failures, openUntilMillis). **`ConcurrentHashMap`** ensures multi-thread safety for the map itself. **But note:** the values (`State`) are *mutable* — so map-level concurrency isn't enough; we also need per-state locking (see `synchronized (state)` below) |
| `public SimpleCircuitBreaker(CheckoutSagaProperties properties) {` | Constructor | — |
| `this.properties = properties;` | Store | — |
| `}` | End constructor | — |
| `public void beforeCall(String downstream) {` | Check if breaker open | — |
| `State state = states.computeIfAbsent(downstream, ignored -> new State());` | Get or create state | **`computeIfAbsent`** — atomic get-or-create. If the key exists, returns existing value. Otherwise calls lambda, creates `new State()`, inserts it, returns it. **Thread-safe** — no race even if two threads see a missing key at the same time |
| `synchronized (state) {` | Per-state lock | **Why synchronize on the state, not on `this`?** Because different downstreams can have concurrent operations without blocking each other. Two threads calling `beforeCall("inventory")` and `beforeCall("payment")` acquire *different* state locks — no contention. Two threads both calling `beforeCall("inventory")` *do* contend on `"inventory"`'s lock — but that's fine, they're checking the same downstream anyway |
| `if (state.openUntilMillis > System.currentTimeMillis()) {` | Is breaker open? | **Strict comparison `** — if `openUntil == now`, the breaker is *closed* (just at the boundary). **Why not =`?** Microsecond timing, edge case; either works. The ` convention means "we have not yet reached open-until" |
| `throw new CheckoutDependencyException(downstream, "CIRCUIT_OPEN",` | Fail fast | **`downstream` as `step`** — the exception's `step` field is set to `"inventory"` or `"payment"`, matching the orchestrator's `failedStep` vocabulary (sort of — the orchestrator uses `"INVENTORY"` uppercase; there's an inconsistency: `step="inventory"` vs `failedStep="INVENTORY"`. **Honest note:** this is confusing. The `step` here is the downstream name (lowercase), not the API-facing `failedStep`. The exception is caught by the retry loop and never reaches the API layer directly, so it doesn't cause a user-visible inconsistency — but it's a mental model wart. A future cleanup would use a consistent enum |
| `"Circuit breaker is open for " + downstream, true);` | Message + `retryable=true` | **`retryable=true`** — but as I flagged in Turn 3 (§File 28.11), this particular exception propagates *before* the retry loop's catch, so it's not retried. **The flag is semantically misleading for this case** |
| `}` | End if | — |
| `}` | End synchronized block | — |
| `}` | End method | — |
| `public void onSuccess(String downstream) {` | Reset breaker | — |
| `State state = states.computeIfAbsent(downstream, ignored -> new State());` | Get-or-create state | Same as before |
| `synchronized (state) {` | Lock | — |
| `state.failures = 0;` | Reset failure count | — |
| `state.openUntilMillis = 0L;` | Reset open-until (effectively "closed") | **`0L`** — zero means "long past" — so `openUntilMillis > now` is false — breaker is closed |
| `}` | — | — |
| `}` | — | — |
| `public void onFailure(String downstream) {` | Record a failure | — |
| `State state = states.computeIfAbsent(downstream, ignored -> new State());` | — | — |
| `synchronized (state) {` | Lock | — |
| `state.failures++;` | Increment | — |
| `if (state.failures >= properties.getCircuitFailureThreshold()) {` | Threshold reached? | **=`** — if threshold is 5, the 5th failure opens the breaker |
| `state.openUntilMillis = System.currentTimeMillis() + properties.getCircuitOpenMs();` | **Open until now + openMs** | — |
| `state.failures = 0;` | **Reset count** | **Why reset to 0 after opening?** Because after `openUntil` expires, we want the breaker to get a fresh set of attempts. If we didn't reset, the very first failure after cooldown would open it again (since count is still >= threshold). Resetting means the cooldown ends with a clean slate |
| `}` | End if | — |
| `}` | End synchronized | — |
| `}` | End method | — |
| `private static final class State {` | Inner state class | **`private`** — not exposed outside; **`static`** — no reference to enclosing `SimpleCircuitBreaker` needed; **`final`** — can't be subclassed |
| `private int failures;` | Failure counter | Not volatile — protected by the `synchronized (state)` block, which provides mutual exclusion and memory visibility |
| `private long openUntilMillis;` | Open-until timestamp | Same |
| `}` | — | — |
| `}` | End class | — |

### 🔑 The circuit breaker state machine (visualized in text)

```
                    ┌───────────────────┐
                    │  CLOSED (healthy) │ ← initial state
                    │  failures = 0..4  │
                    └────────┬──────────┘
                             │
              onFailure()    │    onSuccess() → reset (stay CLOSED)
                             ▼
                    ┌───────────────────┐
                    │ CLOSED (failing)  │ ← failures climbing toward 5
                    └────────┬──────────┘
                             │ failures == 5
                             │ → openUntilMillis = now + 10s
                             │ → failures = 0
                             ▼
                    ┌───────────────────┐
                    │      OPEN         │ ← beforeCall() throws CIRCUIT_OPEN
                    │ openUntilMillis > now │
                    └────────┬──────────┘
                             │ after 10s (time passes; no explicit transition)
                             ▼
                    ┌───────────────────┐
                    │  CLOSED again     │ ← beforeCall() no longer throws
                    │ (failures = 0)    │   onSuccess/onFailure resume normal accounting
                    └───────────────────┘
```

**Key observation:** the OPEN → CLOSED transition is **implicit** — it happens by *time passing*, not by an explicit method call. There's no `transitionToClosed()` method. The check `openUntilMillis > now` naturally flips from true to false.

**The "half-open" state is missing.** In a more sophisticated breaker (Resilience4j, Hystrix), there's a **HALF_OPEN** state: after the cooldown, allow *one* trial call. If it succeeds → close. If it fails → reopen immediately. This implementation has no half-open — after cooldown, *all* traffic flows through until the next 5 failures re-open it. **Trade-off:** simpler, but a flood of requests after cooldown can all hit the still-sick service. For small scale (this slice), acceptable.

### 🔑 Why an in-memory breaker is enough for this slice

**Assumptions:**
1. **Single order-service instance** (or a few, each with its own breaker). If a service is sick, each instance's breaker opens independently. There's a ~5-failure × instances delay before all breakers are open — acceptable at small scale.
2. **Breaker state doesn't need to persist.** If the instance restarts, breakers start closed. New instance → tries again. That's fine — restart usually means the downstream might be healthy too.
3. **No cross-instance coordination.** In a true production system, you'd want either shared state (Redis-backed breaker) or a service mesh (Istio's circuit breaker). This slice skips both.

**Trade-off:** a shared breaker via Redis would be more correct at scale but adds a dependency + failure mode (what if Redis is down?). Simple in-memory is enough for this slice.

### ⚠️ Honest gaps / subtle risks

1. **No half-open state** — after cooldown, all traffic floods back. Better breakers do "one probe" before opening the gates. **Risk:** an overwhelming burst of retries the moment a service is still sick.
2. **No sliding window** — `failures` counts *consecutive* failures. A downstream that fails 4 out of 5 requests but succeeds occasionally will *never* open the breaker (each success resets failures to 0). **This is a design choice, not a bug** — a mix of success and failure suggests a degraded-but-working service, not a dead one. Some breakers use a sliding window (count failures in last 60s) — more sophisticated, not implemented.
3. **No metrics** — the breaker has no counters exposed for observability. In production, you'd want to know "breaker opened 3 times today". The code just opens/closes silently. Slice 39 (observability) would add this.
4. **`State` is mutable, but `synchronized` on it is per-instance.** If `ConcurrentHashMap` internals ever returned a *different* `State` object for the same key (they don't — computeIfAbsent is atomic), locking could break. In practice, this is correct because `ConcurrentHashMap.computeIfAbsent` guarantees the same `State` instance is returned to all threads for a given key.
5. **`System.currentTimeMillis()` inside `synchronized`** — a system clock jump (NTP adjustment forward) could make the breaker close early. An `Instant` from `Clock` would be test-friendly. **Honest note:** the class uses `System.currentTimeMillis()` directly instead of an injected `Clock`. This makes the breaker hard to unit-test (no way to freeze time). **A defect in testability.**
6. **No circuit breaker for the token endpoint.** `OAuth2ClientCredentialsProvider` (File 28.14) can throw `TOKEN_UNAVAILABLE` — but does it go through the breaker? **Looking at File 28.14**: the token provider does NOT use the breaker. So if Keycloak is down, every request retries the token endpoint 3× without circuit-breaking. **A gap:** the breaker should arguably wrap the token endpoint too. Not in this slice.
7. **`"Circuit breaker is open for " + downstream`** — the message says `"inventory"` (lowercase), not `"INVENTORY"`. If this message ever leaks to the API response, the `failedStep` will be lowercase — inconsistent with other paths. In practice, the message doesn't reach the API (the retry loop catches this), but a reader might be confused. Cosmetic.

---

## File 28.14 — `OAuth2ClientCredentialsProvider.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

import org.springframework.stereotype.Component;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.Base64;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

@Component
public class OAuth2ClientCredentialsProvider {
    private final CheckoutSagaProperties properties;
    private final ObjectMapper objectMapper;
    private final HttpClient httpClient;
    private final Map<String, CachedToken> tokens = new ConcurrentHashMap<>();

    public OAuth2ClientCredentialsProvider(CheckoutSagaProperties properties, ObjectMapper objectMapper) {
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))
                .build();
    }

    public String token(String downstream, String clientId, String clientSecret, String scope) {
        String cacheKey = clientId + "|" + scope;
        long now = System.currentTimeMillis();
        CachedToken cached = tokens.get(cacheKey);
        if (cached != null && cached.expiresAtMillis() > now + 10_000L) {
            return cached.value();
        }
        synchronized (tokens) {
            cached = tokens.get(cacheKey);
            if (cached != null && cached.expiresAtMillis() > System.currentTimeMillis() + 10_000L) {
                return cached.value();
            }
            CachedToken fetched = fetchToken(downstream, clientId, clientSecret, scope);
            tokens.put(cacheKey, fetched);
            return fetched.value();
        }
    }

    private CachedToken fetchToken(String downstream, String clientId, String clientSecret, String scope) {
        String basic = Base64.getEncoder().encodeToString(
                (clientId + ":" + clientSecret).getBytes(StandardCharsets.UTF_8));
        String form = "grant_type=client_credentials&scope="
                + URLEncoder.encode(scope, StandardCharsets.UTF_8);
        HttpRequest request = HttpRequest.newBuilder(URI.create(properties.getTokenUri()))
                .timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))
                .header("Authorization", "Basic " + basic)
                .header("Content-Type", "application/x-www-form-urlencoded")
                .header("Accept", "application/json")
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                boolean retryable = response.statusCode() >= 500 || response.statusCode() == 429;
                throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",
                        "Token endpoint returned HTTP " + response.statusCode(), retryable);
            }
            JsonNode body = objectMapper.readTree(response.body());
            String accessToken = body.path("access_token").asString("");
            if (accessToken.isBlank()) {
                throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",
                        "Token endpoint response did not include access_token", true);
            }
            long expiresIn = body.path("expires_in").asLong(60L);
            return new CachedToken(accessToken, System.currentTimeMillis() + expiresIn * 1000L);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",
                    "Interrupted while requesting service token", true, ex);
        } catch (java.io.IOException ex) {
            throw new CheckoutDependencyException(downstream, "TOKEN_UNAVAILABLE",
                    "Token endpoint request failed: " + ex.getClass().getSimpleName(), true, ex);
        }
    }

    private record CachedToken(String value, long expiresAtMillis) {
    }
}
```

### 🧒 Plain-English "what this file is"

This is **the token butler**. Its job:

1. **Get OAuth2 access tokens** for calling downstream services, using the **client_credentials** grant (service-to-service auth: the order service identifies itself with a `client_id` + `client_secret`, gets a token, presents the token as `Authorization: Bearer <token>` to inventory/payment).
2. **Cache tokens** so we don't hit Keycloak on every downstream call (which would be slow and would hammer Keycloak).
3. **Refresh before expiry** — if the cached token is within 10 seconds of expiring, fetch a fresh one.
4. **Fail loudly and correctly** — classify token-endpoint errors as retryable (5xx, 429, network, timeout) vs non-retryable (4xx).

**Why is this needed?** Because inventory-service and payment-service require a valid `Authorization: Bearer <JWT>` on every API call, with `aud=inventory-service` (or `aud=payment-service`). The order service uses `client_credentials` to get such tokens from Keycloak — the same OAuth2 protocol used by every service mesh.

### 🎭 Story to remember

**Story: "The Key-Ring Butler"**
Every time the Trip Planner (orchestrator) wants to call the Restaurant (inventory) or the Taxi Company (payment), the **Butler** steps up:
- **"May I see your ID?"** — Butler presents the order-service's client id + secret to **Keycloak (the Passport Office)**.
- **"Here's a passport good for 5 minutes,"** Keycloak replies — that's the access token.
- **"I'll hold onto this passport for you,"** Butler says. He notes the *expiry time* on a chalkboard: *"this passport expires at 14:32:05, but don't use it after 14:31:55 — leave a 10-second safety margin"*.
- **Next time the Planner needs to call** — Butler checks his chalkboard. If the passport is still fresh (>10s to expiry), he hands it over instantly. **No trip to Keycloak needed.**
- **If the passport is close to expiry** — Butler goes back to Keycloak and gets a fresh one. **This avoids the "mid-request expiry" bug.**
- **If Keycloak is down (5xx or network error)** — Butler reports a **transient failure** (retryable). If Keycloak says **"your credentials are wrong" (4xx)** — Butler reports **"this is broken — don't retry"** (non-retryable).

### Line-by-line annotations

#### Package + imports

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | — |
| `import org.springframework.stereotype.Component;` | Spring bean | — |
| `import tools.jackson.databind.JsonNode;` | JSON tree | **Note: `tools.jackson`** (not `com.fasterxml.jackson`). **This is Jackson 3** — the new package namespace in Jackson 3.x. Jackson 2 used `com.fasterxml.jackson.databind.*`. **Honest observation:** the codebase is on Jackson 3 (newer) — Jackson 3 is a 2024+ rewrite. This means the project is on modern versions — but if you're running Jackson 2, the imports will need to change. **This might be a *forward-looking* reference doc** (dated 2026-12-16) OR the author is using Jackson 3 in the actual project. Either way, matching is required. **I cannot verify — flagged honestly** |
| `import tools.jackson.databind.ObjectMapper;` | JSON parser | Same Jackson 3 namespace |
| `import java.net.URI;` | URL wrapper | — |
| `import java.net.URLEncoder;` | Form encoding | For URL-encoding the `scope` parameter |
| `import java.net.http.HttpClient;` | **JDK built-in HTTP client** | **Why JDK HttpClient and not `RestTemplate`/`WebClient`?** Because `build.gradle` says "no new deps" (File-purpose table: `REFERENCE CHECK` unchanged). JDK HttpClient ships with Java 11+ — zero new dependencies |
| `import java.net.http.HttpRequest;` | Request builder | — |
| `import java.net.http.HttpResponse;` | Response | — |
| `import java.nio.charset.StandardCharsets;` | UTF-8 constant | — |
| `import java.time.Duration;` | Duration | For timeout |
| `import java.util.Base64;` | Base64 encoder | For `Authorization: Basic <base64(id:secret)>` |
| `import java.util.Map;` | Map | — |
| `import java.util.concurrent.ConcurrentHashMap;` | Thread-safe map | For the token cache |

#### Class + fields

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Component` | Spring bean | — |
| `public class OAuth2ClientCredentialsProvider {` | Class | — |
| `private final CheckoutSagaProperties properties;` | Config | — |
| `private final ObjectMapper objectMapper;` | JSON mapper | Injected by Spring (auto-configured bean) |
| `private final HttpClient httpClient;` | HTTP client | **One `HttpClient` instance** — reusing it across requests is important: `HttpClient` maintains a connection pool internally. Creating a new one per request would be slow (TLS handshake, connection setup every time). **Trade-off:** a shared client has a connection pool — if the pool is exhausted, requests wait |
| `private final Map<String, CachedToken> tokens = new ConcurrentHashMap<>();` | Token cache | **Key = `clientId + "|" + scope`** — one cached token per (client, scope) pair. **Why compound key?** Because the same client might request different scopes (though here each client has one scope). **Why value = `CachedToken`?** Encapsulates `(value, expiresAtMillis)` as an immutable record |

#### Constructor

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public OAuth2ClientCredentialsProvider(CheckoutSagaProperties properties, ObjectMapper objectMapper) {` | Constructor | — |
| `this.properties = properties;` | Store | — |
| `this.objectMapper = objectMapper;` | Store | — |
| `this.httpClient = HttpClient.newBuilder()` | Build client | — |
| `.connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))` | TCP connect timeout | **2s default** — if the token endpoint is unreachable, we fail fast. **Note:** no per-request timeout here — that's set on each `HttpRequest` (see below) |
| `.build();` | Build | — |
| `}` | End constructor | — |

**Interesting detail:** `HttpClient` is built **once** in the constructor, using `connectTimeoutMs` from config. The `requestTimeoutMs` is applied per-request (`HttpRequest.timeout(...)`) in `fetchToken`. This separation is correct:
- **Connect timeout** = how long to wait for the TCP handshake
- **Request timeout** = how long to wait for the full response
These can be different. The `HttpClient` knows connect timeout at construction; request timeout is per-call.

#### `token()` — the public API

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public String token(String downstream, String clientId, String clientSecret, String scope) {` | Get a valid token | — |
| `String cacheKey = clientId + "|" + scope;` | Build cache key | **`|`** as separator — assumes no `|` in clientId or scope (safe — OAuth2 identifiers don't use `|`) |
| `long now = System.currentTimeMillis();` | Current time | — |
| `CachedToken cached = tokens.get(cacheKey);` | Check cache | **`ConcurrentHashMap.get`** — lock-free read |
| `if (cached != null && cached.expiresAtMillis() > now + 10_000L) {` | **Fast path**: cache hit with >10s of validity | **`now + 10_000L`** — the 10-second safety margin. **Why margin?** Because a token could expire *during* an in-flight downstream request. If we hand out a token that has 3 seconds left, and the downstream takes 5 seconds to process, the token expires mid-flight → 401. The 10-second margin gives a buffer. **Cost:** more frequent refreshes (a 5-minute token refreshes every ~4m50s instead of 5m) |
| `return cached.value();` | Return token | **Fast path**: no synchronization, no lock — cached value served immediately |
| `}` | — | — |
| `synchronized (tokens) {` | **Slow path — lock the whole cache** | **Why synchronize on `tokens` (the map) and not on `this`?** Because the critical section involves `tokens` (read, fetch, put). Locking on `this` would work too, but locking on the map is more semantically clear. **Downside:** this lock serializes token fetches for *all* (clientId, scope) pairs — if two different clients need tokens simultaneously, they wait for each other. **At this scale, acceptable** — token fetches happen rarely (cache hit rate is high) |
| `cached = tokens.get(cacheKey);` | **Double-check** | After acquiring the lock, re-read. **Why?** Because between the fast-path check and acquiring the lock, another thread might have just fetched a fresh token. Double-check prevents redundant fetches — **only one thread fetches, others get the fresh token** |
| `if (cached != null && cached.expiresAtMillis() > System.currentTimeMillis() + 10_000L) {` | Same check again | If another thread refreshed, return it |
| `return cached.value();` | — | — |
| `}` | — | — |
| `CachedToken fetched = fetchToken(downstream, clientId, clientSecret, scope);` | **Fetch fresh token** | — |
| `tokens.put(cacheKey, fetched);` | Cache it | — |
| `return fetched.value();` | Return | — |
| `}` | End sync | — |
| `}` | End method | — |

**The double-check pattern** — classic idiom:
```
Check cache (fast, lock-free)
  └─ If hit, return immediately
Acquire lock
  └─ Check cache again (in case another thread just filled it)
  └─ If still miss, fetch + put + return
Release lock
```
**Why?** Because when 100 concurrent requests arrive at the same moment and the cache is empty, without this pattern all 100 would try to fetch a token (hammering Keycloak). With double-check, **the first one fetches; the other 99 wait for the lock, then see the freshly-cached token and use it**.

**Honest note on lock granularity:** the `synchronized (tokens)` block serializes *all* token fetches, even for different (clientId, scope) keys. A `computeIfAbsent` with a `Supplier` would be more concurrent, but `computeIfAbsent`'s lambda can't throw `CheckoutDependencyException` cleanly (would need a wrapper). The author chose the simpler lock-the-whole-map approach. **Trade-off:** at 2 token scopes and low token-fetch frequency, contention is negligible.

#### `fetchToken()` — the actual HTTP call

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private CachedToken fetchToken(String downstream, String clientId, String clientSecret, String scope) {` | Get token from Keycloak | — |
| `String basic = Base64.getEncoder().encodeToString(` | **Build Basic auth** | — |
| `(clientId + ":" + clientSecret).getBytes(StandardCharsets.UTF_8));` | **Format: `id:secret` → base64** | **RFC 7617**: HTTP Basic Auth = `Authorization: Basic <base64(user:pass)>`. The OAuth2 token endpoint expects client credentials via Basic auth (per RFC 6749 §2.3.1) — **or** in the request body. **This code uses Basic auth** (more standard, recommended by RFC) |
| `String form = "grant_type=client_credentials&scope="` | **Build form body** | — |
| `+ URLEncoder.encode(scope, StandardCharsets.UTF_8);` | **URL-encode the scope** | Scope can have spaces (`"inventory.write aud-inventory-service"`), which must be `%20` encoded in `application/x-www-form-urlencoded` — `URLEncoder.encode` handles this |
| `HttpRequest request = HttpRequest.newBuilder(URI.create(properties.getTokenUri()))` | **Build POST request** | — |
| `.timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))` | Request timeout | **5s** — long enough for Keycloak to respond, short enough not to hang |
| `.header("Authorization", "Basic " + basic)` | Basic auth header | — |
| `.header("Content-Type", "application/x-www-form-urlencoded")` | Form content type | **Required** — the token endpoint parses the body as form-encoded |
| `.header("Accept", "application/json")` | Expect JSON response | — |
| `.POST(HttpRequest.BodyPublishers.ofString(form))` | POST with body | — |
| `.build();` | Build | — |
| `try {` | Try block | — |
| `HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());` | **Send the request** | **`send`** is synchronous (blocks until response). **`BodyHandlers.ofString()`** — parse body as text (we'll pass it to Jackson later) |
| `if (response.statusCode() < 200 \|\| response.statusCode() >= 300) {` | Non-2xx? | — |
| `boolean retryable = response.statusCode() >= 500 \|\| response.statusCode() == 429;` | **Retryable?** | **5xx = server error → retryable**; **429 = too many requests → retryable** (with backoff). **4xx (400/401/403) = client error → NOT retryable** — retrying a bad client secret is futile |
| `throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",` | Throw | **`reasonCode = TOKEN_ERROR`** (not `TOKEN_UNAVAILABLE` — different code for the two cases) |
| `"Token endpoint returned HTTP " + response.statusCode(), retryable);` | Message | Status code in message for debugging |
| `}` | End if | — |
| `JsonNode body = objectMapper.readTree(response.body());` | **Parse JSON response** | `readTree` — parse into a tree node (no POJO class needed) |
| `String accessToken = body.path("access_token").asString("");` | **Extract `access_token`** | **`.path("access_token")`** — `path` returns a missing node if key absent (no exception). **`.asString("")`** — Jackson 3 API? **Honest observation:** in Jackson 2, `asText("")` is the method; in Jackson 3 it may be `asString("")`. **Consistent with Jackson 3 imports.** If you're on Jackson 2, this needs adjustment to `asText("")` |
| `if (accessToken.isBlank()) {` | **Empty token → error** | A 200 response without `access_token` is a protocol violation. **Why `isBlank()` not `isEmpty()`?** Whitespace-only tokens are also invalid |
| `throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",` | Throw | — |
| `"Token endpoint response did not include access_token", true);` | **`retryable=true`** | **Honest note:** a missing `access_token` in a 200 response is likely a *config* bug on Keycloak's side (e.g., missing mapper). Retrying *might* succeed transiently (if Keycloak was mid-reconfiguration), but usually won't. **`true` is a defensive choice** — could argue for `false`. **Flagged as debatable** |
| `}` | End if | — |
| `long expiresIn = body.path("expires_in").asLong(60L);` | **Extract expiry seconds** | **`asLong(60L)`** — default 60s if `expires_in` is missing. **Why default 60s?** Conservative — force refresh sooner rather than later if the endpoint didn't tell us. **Trade-off:** if Keycloak actually issued a 300s token but didn't return `expires_in` (unusual — it does), we'd refresh every ~50s. Safe but wasteful. In practice Keycloak always returns `expires_in` |
| `return new CachedToken(accessToken, System.currentTimeMillis() + expiresIn * 1000L);` | **Cache token with expiry** | **`expiresIn * 1000L`** — seconds to milliseconds |
| `} catch (InterruptedException ex) {` | Thread interrupted | — |
| `Thread.currentThread().interrupt();` | **Re-set interrupt flag** | **Critical**: catching `InterruptedException` clears the flag. **You must restore it** so upstream code (thread pools, etc.) knows the thread was interrupted. Otherwise, a canceled request looks like it completed normally — a classic Java concurrency bug |
| `throw new CheckoutDependencyException(downstream, "TOKEN_ERROR",` | Throw | — |
| `"Interrupted while requesting service token", true, ex);` | **`retryable=true`** + cause | **`ex` as cause** — preserves the interrupt as the underlying cause (useful for stack traces) |
| `} catch (java.io.IOException ex) {` | Network error | **`java.io.IOException`** — fully qualified even though `IOException` could be imported. **Why?** Because `java.io` isn't imported — style choice to be explicit. **Could be a leftover from IDE auto-complete.** Harmless |
| `throw new CheckoutDependencyException(downstream, "TOKEN_UNAVAILABLE",` | Throw | **`reasonCode = TOKEN_UNAVAILABLE`** — different from `TOKEN_ERROR`. Client code can distinguish "the token endpoint returned an error" (`TOKEN_ERROR`) from "couldn't reach the token endpoint at all" (`TOKEN_UNAVAILABLE`) |
| `"Token endpoint request failed: " + ex.getClass().getSimpleName(), true, ex);` | Message + **`retryable=true`** | **`getClass().getSimpleName()`** — the exception class name (e.g., `HttpTimeoutException`), not the full message. **Why not `ex.getMessage()`?** Because the message might include the URL — which is fine (not secret), but could be long. Class name is concise. **Honest gap:** a timeout vs a connection-refused look identical in logs (both `IOException` subclasses). Consider `instanceof` checks for more specific reason codes |
| `}` | End catch | — |
| `}` | End method | — |

#### `CachedToken` record

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private record CachedToken(String value, long expiresAtMillis) {` | Immutable cache entry | **`private`** — internal only; **`record`** — immutable, free equals/hashCode |
| `}` | End record | Empty body |
| `}` | End class | — |

### 🔑 Why every piece exists — the complete picture

| Component | Purpose | Why not simpler/different |
|---|---|---|
| `HttpClient` | HTTP transport | JDK built-in; no new dependency |
| `Cache` (ConcurrentHashMap) | Avoid keycloak hit per call | Without it, every inventory/payment call would fetch a token — massive overhead + rate limits |
| `10-second safety margin` | Avoid expiry-mid-request | Without it, a 401 half the time as tokens expire mid-call |
| `Double-check locking` | Prevent thundering herd on token fetch | Without it, cold-start → N parallel token fetches → Keycloak overload |
| `Basic auth` | RFC 6749 client authentication | Standard — some endpoints also accept credentials in form body; Basic is preferred |
| `Form-encoded body` | Required by OAuth2 spec | JSON body would be rejected by Keycloak |
| `Retryable classification (5xx/429 vs 4xx)` | Intelligent retry | Without it, retry loop hammers Keycloak on a wrong secret |
| `Restore interrupt flag` | Java concurrency correctness | Without it, cancellation is silently swallowed |
| `Separate TOKEN_ERROR vs TOKEN_UNAVAILABLE` | Debugging clarity | Without it, "why is my token call failing" is harder to answer |

### ⚠️ Honest gaps / subtle risks

1. **No circuit breaker for the token endpoint.** If Keycloak is down, every saga request retries the token endpoint 3× (per `maxAttempts` in the retry loop of `InventoryPaymentClient`). No breaker protects Keycloak from being hammered. **Should be wrapped.** Not implemented.
2. **No cache invalidation on downstream 401.** If Keycloak revokes a token (e.g., admin rotates keys) before it expires, downstream returns 401. The code doesn't catch 401 → invalidate → refetch → retry. It just treats 401 as "not retryable" and fails. **Proper OAuth2 client behavior:** on 401, evict cached token, refetch, retry once. **Not in this slice** — gap.
3. **No `Clock` injection.** `System.currentTimeMillis()` is used directly in multiple places (`token()`, `fetchToken()`, `CachedToken` expiry). **Makes unit tests hard to write** — you can't freeze time to test "expires in 10s → refetch". A `Clock` parameter would fix. Not injected.
4. **`token()` takes `downstream` as first param for error context but it's not part of the cache key.** If two different downstreams (inventory, payment) share the same `(clientId, scope)`, the same token is cached — that's correct. **But** if a fetch fails, the error's `step` field says `"inventory"` — even if the token was also needed for payment. **Minor cosmetic issue** — the failure attribution is approximate.
5. **`asString("")` / `asText("")` — Jackson 2 vs 3 ambiguity.** See above — if running Jackson 2, this needs `asText`. **Could break on a Jackson downgrade.** Flagged.
6. **`expires_in` default of 60s** — if Keycloak truly returns a missing `expires_in`, we cache for only ~50s. **Not a bug** (safe default), but a wasted refresh. Would be nice to log a warning when `expires_in` is missing (a "protocol violation" signal).
7. **`URLEncoder.encode(scope, UTF_8)`** — **encodes spaces as `+`, not `%20`**. The OAuth2 spec (§3.2) says the `scope` parameter uses `application/x-www-form-urlencoded` — **`+` is the correct encoding for space in form bodies**. So this is **technically correct**. But if you were building a URL query string (not a form body), `+` would be wrong — you'd need `%20`. Here it's a form body, so `+` is right.
8. **No logging of token fetch** (neither success nor failure at INFO/DEBUG). If token fetches are slow or failing intermittently, you'd need to enable tracing or add logs. **Operational gap** — a future observability slice would add this.
9. **The `synchronized (tokens)` block holds the lock during the *entire HTTP call*.** If Keycloak is slow (say, 2s), all other token fetches wait 2s. **Better**: a per-key lock (e.g., `tokens.computeIfAbsent(cacheKey, k -> ...)` with a `CompletableFuture`), so different `(clientId, scope)` pairs don't block each other. **At this scale (2 scopes, infrequent fetches), acceptable** — but a known pattern to improve.
10. **No handling of `expires_in = 0` or negative.** If Keycloak returns `expires_in: 0` (weird), `expiresInMillis = 0` → `expiresAtMillis = now` → next call sees `now + 10s > now` → false → refetch on every call. **Infinite refetch loop.** Not a practical risk with real Keycloak, but a pathological response would cause hammering. **Defensive fix**: `Math.max(expiresIn, 60)` to enforce a minimum cache duration.

---

## File 28.15 — `InventoryPaymentClient.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import org.springframework.stereotype.Component;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

@Component
public class InventoryPaymentClient {
    private final CheckoutSagaProperties properties;
    private final ObjectMapper objectMapper;
    private final OAuth2ClientCredentialsProvider tokenProvider;
    private final SimpleCircuitBreaker circuitBreaker;
    private final HttpClient httpClient;

    public InventoryPaymentClient(
            CheckoutSagaProperties properties,
            ObjectMapper objectMapper,
            OAuth2ClientCredentialsProvider tokenProvider,
            SimpleCircuitBreaker circuitBreaker) {
        this.properties = properties;
        this.objectMapper = objectMapper;
        this.tokenProvider = tokenProvider;
        this.circuitBreaker = circuitBreaker;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))
                .build();
    }

    public Reservation reserveInventory(Order order) {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("orderId", order.id());
        List<Map<String, Object>> lines = new ArrayList<>();
        for (OrderLine line : order.lines()) {
            lines.add(Map.of("sku", line.sku(), "quantity", line.quantity()));
        }
        body.put("lines", lines);
        JsonNode response = withRetry("inventory", () -> sendJson(
                "inventory", "POST", properties.getInventoryBaseUrl(),
                "/v1/inventory/reservations", order, "reserve", body));
        String reservationId = response.path("reservationId").asString("");
        String status = response.path("status").asString("");
        if (reservationId.isBlank() || !"HELD".equals(status)) {
            throw new CheckoutDependencyException("INVENTORY", "INVALID_RESPONSE",
                    "Inventory reservation response missing HELD reservation", false);
        }
        return new Reservation(reservationId, status);
    }

    public void commitReservation(String reservationId, String orderId, String correlationId) {
        JsonNode response = withRetry("inventory", () -> sendJson(
                "inventory", "POST", properties.getInventoryBaseUrl(),
                "/v1/inventory/reservations/" + reservationId + "/commit",
                orderId, correlationId, "commit", null));
        String status = response.path("status").asString("");
        if (!"COMMITTED".equals(status)) {
            throw new CheckoutDependencyException("INVENTORY", "COMMIT_FAILED",
                    "Inventory reservation did not reach COMMITTED", false);
        }
    }

    public void releaseReservation(String reservationId, String orderId, String correlationId, String reason) {
        String encodedReason = URLEncoder.encode(reason, StandardCharsets.UTF_8);
        withRetry("inventory", () -> sendJson(
                "inventory", "DELETE", properties.getInventoryBaseUrl(),
                "/v1/inventory/reservations/" + reservationId + "?reason=" + encodedReason,
                orderId, correlationId, "release", null));
    }

    public Payment authorizePayment(Order order) {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("orderId", order.id());
        body.put("amountMinor", order.totalAmountMinor());
        body.put("currency", order.currency());
        body.put("provider", "synthetic");
        body.put("paymentMethodToken", properties.getPaymentMethodToken());
        body.put("capture", true);
        JsonNode response = withRetry("payment", () -> sendJson(
                "payment", "POST", properties.getPaymentBaseUrl(),
                "/v1/payments/authorize", order, "payment", body));
        String paymentId = response.path("paymentId").asString("");
        String status = response.path("status").asString("");
        String failureReason = response.path("failureReason").isNull()
                ? "" : response.path("failureReason").asString("");
        if (paymentId.isBlank() \|\| status.isBlank()) {
            throw new CheckoutDependencyException("PAYMENT", "INVALID_RESPONSE",
                    "Payment response missing paymentId/status", false);
        }
        return new Payment(paymentId, status, failureReason);
    }

    public void refundPayment(String paymentId, Order order, String reason) {
        Map<String, Object> body = new LinkedHashMap<>();
        body.put("amountMinor", order.totalAmountMinor());
        body.put("reason", reason);
        withRetry("payment", () -> sendJson(
                "payment", "POST", properties.getPaymentBaseUrl(),
                "/v1/payments/" + paymentId + "/refund",
                order, "refund", body));
    }

    private JsonNode withRetry(String downstream, DownstreamCall call) {
        int attempts = Math.max(1, properties.getMaxAttempts());
        CheckoutDependencyException last = null;
        for (int attempt = 1; attempt <= attempts; attempt++) {
            circuitBreaker.beforeCall(downstream);
            try {
                JsonNode result = call.execute();
                circuitBreaker.onSuccess(downstream);
                return result;
            } catch (CheckoutDependencyException ex) {
                circuitBreaker.onFailure(downstream);
                last = ex;
                if (!ex.retryable() || attempt == attempts) {
                    throw ex;
                }
                sleepBackoff(attempt, ex);
            }
        }
        throw last == null
                ? new CheckoutDependencyException(downstream, "UNKNOWN", "Downstream call failed", true)
                : last;
    }

    private void sleepBackoff(int attempt, CheckoutDependencyException cause) {
        try {
            Thread.sleep(properties.getRetryBackoffMs() * attempt);
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new CheckoutDependencyException(cause.step(), cause.reasonCode(),
                    "Interrupted during retry backoff", true, ex);
        }
    }

    private JsonNode sendJson(
            String downstream,
            String method,
            String baseUrl,
            String path,
            Order order,
            String operation,
            Object body) {
        return sendJson(downstream, method, baseUrl, path, order.id(), order.correlationId(),
                operation, body);
    }

    private JsonNode sendJson(
            String downstream,
            String method,
            String baseUrl,
            String path,
            String orderId,
            String correlationId,
            String operation,
            Object body) {
        String clientId = "inventory".equals(downstream)
                ? properties.getInventoryClientId() : properties.getPaymentClientId();
        String clientSecret = "inventory".equals(downstream)
                ? properties.getInventoryClientSecret() : properties.getPaymentClientSecret();
        String scope = "inventory".equals(downstream)
                ? properties.getInventoryScope() : properties.getPaymentScope();
        String token = tokenProvider.token(downstream, clientId, clientSecret, scope);
        String idempotencyKey = "saga:" + orderId + ":" + operation;
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(baseUrl + path))
                .timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))
                .header("Authorization", "Bearer " + token)
                .header("Accept", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId);
        String payload;
        try {
            payload = body == null ? null : objectMapper.writeValueAsString(body);
        } catch (RuntimeException ex) {
            throw new CheckoutDependencyException(downstream, "SERIALIZATION_ERROR",
                    "Failed to serialize downstream request", false, ex);
        }
        if (payload != null) {
            builder.header("Content-Type", "application/json");
        }
        switch (method) {
            case "POST" -> builder.POST(HttpRequest.BodyPublishers.ofString(payload == null ? "" : payload));
            case "DELETE" -> builder.DELETE();
            default -> throw new IllegalArgumentException("Unsupported downstream method " + method);
        }
        HttpResponse<String> response;
        try {
            response = httpClient.send(builder.build(), HttpResponse.BodyHandlers.ofString());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new CheckoutDependencyException(downstream, "NETWORK_ERROR",
                    "Interrupted calling downstream " + downstream, true, ex);
        } catch (IOException ex) {
            throw new CheckoutDependencyException(downstream, "NETWORK_ERROR",
                    "Network error calling downstream " + downstream + ": "
                            + ex.getClass().getSimpleName(), true, ex);
        }
        int status = response.statusCode();
        if (status >= 200 && status < 300) {
            try {
                return response.body() == null || response.body().isBlank()
                        ? objectMapper.readTree("{}") : objectMapper.readTree(response.body());
            } catch (RuntimeException ex) {
                throw new CheckoutDependencyException(downstream, "INVALID_RESPONSE",
                        "Downstream " + downstream + " returned invalid JSON", false, ex);
            }
        }
        boolean retryable = status >= 500 || status == 408 || status == 429;
        String code = extractProblemCode(response.body(), "DOWNSTREAM_" + status);
        throw new CheckoutDependencyException(downstream, code,
                "Downstream " + downstream + " returned HTTP " + status + " code " + code, retryable);
    }

    private String extractProblemCode(String body, String fallback) {
        if (body == null || body.isBlank()) {
            return fallback;
        }
        try {
            JsonNode node = objectMapper.readTree(body);
            String code = node.path("code").asString("");
            return code.isBlank() ? fallback : code;
        } catch (RuntimeException ex) {
            return fallback;
        }
    }

    @FunctionalInterface
    private interface DownstreamCall {
        JsonNode execute();
    }

    public record Reservation(String reservationId, String status) {
    }

    public record Payment(String paymentId, String status, String failureReason) {
    }
}
```

### 🧒 Plain-English "what this file is"

This is the **single point of contact for all downstream HTTP calls** — the only class that knows the URLs, the idempotency keys, the retry policy, the circuit breaker, and the JSON shapes.

**The five public operations** (matching the orchestrator's needs):
1. **`reserveInventory(order)`** — POST `/v1/inventory/reservations` → returns `Reservation(reservationId, status)`
2. **`commitReservation(reservationId, orderId, correlationId)`** — POST `/v1/inventory/reservations/{id}/commit`
3. **`releaseReservation(reservationId, orderId, correlationId, reason)`** — DELETE `/v1/inventory/reservations/{id}?reason=...`
4. **`authorizePayment(order)`** — POST `/v1/payments/authorize` → returns `Payment(paymentId, status, failureReason)`
5. **`refundPayment(paymentId, order, reason)`** — POST `/v1/payments/{id}/refund`

**The private machinery:**
- **`withRetry`** — the retry loop with circuit breaker + backoff
- **`sleepBackoff`** — the backoff implementation
- **`sendJson`** — the actual HTTP call (two overloads — one for `Order`, one for raw `orderId`+`correlationId`)
- **`extractProblemCode`** — parse downstream error responses to pull out `code` (for better error attribution)
- **`DownstreamCall`** — functional interface for the retry lambda
- **`Reservation`**, **`Payment`** — result records

### 🎭 Story to remember

**Story: "The Travel Agent's Two-Desk Office"**
The Travel Agent (InventoryPaymentClient) has **one desk** with **two phones** (inventory phone, payment phone). Every phone call goes through the same checklist:

1. **"Is the Doorman asleep?"** — `circuitBreaker.beforeCall(downstream)`. If the doorman says CIRCUIT_OPEN, we don't call.
2. **"Give me a fresh passport."** — `tokenProvider.token(...)` — the Butler hands over a cached or fresh Bearer token.
3. **"Stamp the call with a reservation number."** — `Idempotency-Key: saga:<orderId>:<operation>`. So if the call is repeated (retry), the vendor sees the same key and doesn't double-charge.
4. **"Write the correlation ID on the envelope."** — `X-Correlation-Id: <correlationId>` — for log correlation end-to-end.
5. **"Dial."** — `httpClient.send(request)`.
6. **"If busy (5xx/timeout), try again — up to 3 times."** — the retry loop, with backoff (200ms, 400ms).
7. **"If the vendor says 'declined' (4xx), don't retry — it's not a network issue, it's a business decision."** — `retryable=false` on 4xx.
8. **"If it works, tell the Doorman it worked."** — `circuitBreaker.onSuccess`.
9. **"If it fails, tell the Doorman. If the Doorman has seen 5 failures in a row, he'll flip the sign."** — `circuitBreaker.onFailure`.

### Line-by-line annotations

#### Package + imports

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | — |
| `import com.example.ecommerce.order.domain.Order;` | Order domain | — |
| `import com.example.ecommerce.order.domain.OrderLine;` | Order line | — |
| `import org.springframework.stereotype.Component;` | Spring bean | — |
| `import tools.jackson.databind.JsonNode;` | Jackson 3 tree | Same as File 28.14 |
| `import tools.jackson.databind.ObjectMapper;` | Jackson 3 mapper | — |
| `import java.io.IOException;` | JDBC/HTTP IO | For catching network errors |
| `import java.net.URI;` | URL | — |
| `import java.net.URLEncoder;` | Query-string encoding | For the `reason` param in DELETE |
| `import java.net.http.HttpClient;` | JDK HTTP | — |
| `import java.net.http.HttpRequest;` | Request builder | — |
| `import java.net.http.HttpResponse;` | Response | — |
| `import java.nio.charset.StandardCharsets;` | UTF-8 | — |
| `import java.time.Duration;` | Duration | — |
| `import java.util.ArrayList;` | ArrayList | For building the `lines` list |
| `import java.util.LinkedHashMap;` | Ordered map | **`LinkedHashMap`** (not `HashMap`) — preserves key insertion order in the JSON output. **Why?** Deterministic JSON helps debugging (diff a log, or a test's JSON body). **Trade-off:** negligible overhead |
| `import java.util.List;` | List | — |
| `import java.util.Map;` | Map | — |

#### Class + dependencies

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Component` | Spring bean | — |
| `public class InventoryPaymentClient {` | Class | — |
| `private final CheckoutSagaProperties properties;` | Config | — |
| `private final ObjectMapper objectMapper;` | JSON | — |
| `private final OAuth2ClientCredentialsProvider tokenProvider;` | Token butler | — |
| `private final SimpleCircuitBreaker circuitBreaker;` | Circuit breaker | — |
| `private final HttpClient httpClient;` | HTTP transport | **One shared client** — connection pool reuse |
| `public InventoryPaymentClient(` | Constructor | — |
| `CheckoutSagaProperties properties,` | Arg 1 | — |
| `ObjectMapper objectMapper,` | Arg 2 | — |
| `OAuth2ClientCredentialsProvider tokenProvider,` | Arg 3 | — |
| `SimpleCircuitBreaker circuitBreaker) {` | Arg 4 | — |
| `this.properties = properties;` | Store | — |
| `this.objectMapper = objectMapper;` | Store | — |
| `this.tokenProvider = tokenProvider;` | Store | — |
| `this.circuitBreaker = circuitBreaker;` | Store | — |
| `this.httpClient = HttpClient.newBuilder()` | Build HTTP client | — |
| `.connectTimeout(Duration.ofMillis(properties.getConnectTimeoutMs()))` | Connect timeout | — |
| `.build();` | Build | — |
| `}` | End constructor | — |

#### `reserveInventory()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public Reservation reserveInventory(Order order) {` | Reserve inventory for an order | — |
| `Map<String, Object> body = new LinkedHashMap<>();` | **Build request JSON** | `LinkedHashMap` = deterministic order |
| `body.put("orderId", order.id());` | Set orderId | — |
| `List<Map<String, Object>> lines = new ArrayList<>();` | Build lines array | — |
| `for (OrderLine line : order.lines()) {` | Iterate order lines | — |
| `lines.add(Map.of("sku", line.sku(), "quantity", line.quantity()));` | Add one item | **`Map.of(...)`** — Java 9+ immutable map literal. **Why no `unitPriceMinor`?** Inventory doesn't need price — that's a payment concern. The inventory API reserves *quantities*, not monetary amounts |
| `}` | End loop | — |
| `body.put("lines", lines);` | Set lines | — |
| `JsonNode response = withRetry("inventory", () -> sendJson(` | **Call with retry** | The lambda captures the outer variables (`body`, etc.) — Java effectively-final capture rules |
| `"inventory", "POST", properties.getInventoryBaseUrl(),` | Downstream, method, base URL | — |
| `"/v1/inventory/reservations", order, "reserve", body));` | Path, order, operation (`"reserve"`), body | **`operation` used in idempotency key** — `"saga:ord_X:reserve"` |
| `String reservationId = response.path("reservationId").asString("");` | Extract reservationId | — |
| `String status = response.path("status").asString("");` | Extract status | — |
| `if (reservationId.isBlank() \|\| !"HELD".equals(status)) {` | **Validate response** | If the response is missing the ID or isn't HELD, it's an unexpected shape |
| `throw new CheckoutDependencyException("INVENTORY", "INVALID_RESPONSE",` | Throw | **`retryable=false`** (next line) — because retrying a broken-shape response won't fix the protocol mismatch |
| `"Inventory reservation response missing HELD reservation", false);` | — | **Honest note:** if the status is `FAILED` (not HELD), this throws `INVALID_RESPONSE` rather than a more specific `INSUFFICIENT_STOCK`. **But** inventory-service likely returns 409 (not 200) for insufficient stock — so `sendJson` would already throw `CheckoutDependencyException("INVENTORY", "INSUFFICIENT_STOCK", ..., false)` before reaching here. **This validation is defensive for truly malformed responses**, not the expected failure path |
| `}` | End if | — |
| `return new Reservation(reservationId, status);` | Return record | — |
| `}` | End method | — |

#### `commitReservation()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public void commitReservation(String reservationId, String orderId, String correlationId) {` | Convert HELD reservation to COMMITTED | **Takes `orderId` and `correlationId`** separately (no `Order` object) — because the orchestrator calls this with IDs it has on hand (no need to reload the order) |
| `JsonNode response = withRetry("inventory", () -> sendJson(` | Call with retry | — |
| `"inventory", "POST", properties.getInventoryBaseUrl(),` | Downstream/method/URL | — |
| `"/v1/inventory/reservations/" + reservationId + "/commit",` | Path with reservationId | — |
| `orderId, correlationId, "commit", null));` | Order ID, correlation, operation=`"commit"`, no body | **`null` body** — POST with no payload. `sendJson`'s second overload handles this |
| `String status = response.path("status").asString("");` | Extract status | — |
| `if (!"COMMITTED".equals(status)) {` | **Validate** | — |
| `throw new CheckoutDependencyException("INVENTORY", "COMMIT_FAILED",` | Throw | — |
| `"Inventory reservation did not reach COMMITTED", false);` | **`retryable=false`** | If commit returned 200 but status isn't COMMITTED, retrying likely won't help — the state is unusual |
| `}` | End if | — |
| `}` | End method | — |

#### `releaseReservation()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public void releaseReservation(String reservationId, String orderId, String correlationId, String reason) {` | Release a HELD reservation | — |
| `String encodedReason = URLEncoder.encode(reason, StandardCharsets.UTF_8);` | URL-encode reason | **`?reason=...`** query param — encoding required |
| `withRetry("inventory", () -> sendJson(` | Call with retry | — |
| `"inventory", "DELETE", properties.getInventoryBaseUrl(),` | DELETE | — |
| `"/v1/inventory/reservations/" + reservationId + "?reason=" + encodedReason,` | Path with query | **Why DELETE with query string?** — the inventory API's design (per earlier slices) |
| `orderId, correlationId, "release", null));` | Operation=`"release"`, no body | Idempotency key `saga:ord_X:release` |
| `}` | End method | — |

**No response validation** on release — just success (2xx) is enough. **Why?** Because release is idempotent by design (releasing an already-released reservation returns 2xx). If release returns 4xx (e.g., "already released"), that's actually fine — but wait, 4xx would throw in `sendJson`! **Honest note:** if inventory-service returns 404 for releasing a non-existent reservation (already released or never reserved), `sendJson` throws `CheckoutDependencyException("INVENTORY", "DOWNSTREAM_404", ..., retryable=false)`. **Then** compensation would mark saga as `COMPENSATING` (because cleanup failed). **This is arguably wrong** — releasing an already-released reservation should be a no-op. **Either:** (a) inventory-service makes release idempotent (returns 200 even for repeated release), or (b) the client handles 404 as success. **The code here assumes (a)** — inventory-service's release must be idempotent. **Cross-service contract dependency** — worth documenting. **Not visible in this file.**

#### `authorizePayment()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public Payment authorizePayment(Order order) {` | Authorize+capture payment | — |
| `Map<String, Object> body = new LinkedHashMap<>();` | Build body | — |
| `body.put("orderId", order.id());` | orderId | — |
| `body.put("amountMinor", order.totalAmountMinor());` | Amount in minor units | **Minor units** = cents (no floating point). Prevents "1.99 vs 1.9900000001" bugs |
| `body.put("currency", order.currency());` | Currency | — |
| `body.put("provider", "synthetic");` | **Provider = synthetic** | **Allow-listed** — the payment-service only knows "synthetic" as a provider in this slice. **Why hard-coded?** Because this is a *test* integration. **Production would use a real provider name** (Slice 32) — hard-coded for now. **Comment in `CheckoutSagaProperties` says production replaces with tokenized instrument from BFF** — that's Slice 40 |
| `body.put("paymentMethodToken", properties.getPaymentMethodToken());` | Synthetic token from config | `tok_saga_approved` (default) or `tok_declined` (overridden by File 28.2's second run) |
| `body.put("capture", true);` | **Capture immediately** | This slice uses authorize+capture in one call. **Why?** Simpler — no separate capture step. **Trade-off:** if the commit fails after payment, we need to refund (which the orchestrator does via `refundPayment`). **Alternative design**: authorize now, capture after commit — fewer refunds needed. **Design choice:** simpler now, more refunds on failure |
| `JsonNode response = withRetry("payment", () -> sendJson(` | Call with retry | — |
| `"payment", "POST", properties.getPaymentBaseUrl(),` | — | — |
| `"/v1/payments/authorize", order, "payment", body));` | Path, order, operation=`"payment"` | Idempotency key `saga:ord_X:payment` |
| `String paymentId = response.path("paymentId").asString("");` | Extract | — |
| `String status = response.path("status").asString("");` | Extract | — |
| `String failureReason = response.path("failureReason").isNull()` | **Extract failureReason, null-safe** | **`.isNull()`** — Jackson's `NullNode.isNull()` returns true if the field is explicitly `null` (or `.path()` returned a missing node — actually, `.path()` returns a `MissingNode`, which has `.isNull() == false` by default). **Hmm, this may be a bug** — let me think. **Jackson 2/3:** `.path("failureReason")` returns `NullNode` if value is `null`, or `MissingNode` if key absent. `NullNode.isNull()` is `true`; `MissingNode.isNull()` is... **Actually in Jackson, `JsonNode.isNull()` returns `true` for `NullNode` and `false` for `MissingNode`.** So if `failureReason` is absent from the JSON, `.isNull()` is `false`, and `.asString("")` would return the default `""`. **Both null and missing produce `""` here** — the check works for both. **The check is defensive** — without it, `.asString("")` on a null node might produce `"null"` (the string "null") in some Jackson versions. So the explicit `isNull()` check ensures we get `""` not `"null"`. Good defensive code. **Honest note:** the actual behavior depends on Jackson 3 — could differ from Jackson 2. **Flagged as needing verification** |
| `? "" : response.path("failureReason").asString("");` | Ternary | — |
| `if (paymentId.isBlank() \|\| status.isBlank()) {` | Validate | — |
| `throw new CheckoutDependencyException("PAYMENT", "INVALID_RESPONSE",` | Throw | — |
| `"Payment response missing paymentId/status", false);` | `retryable=false` | — |
| `}` | End if | — |
| `return new Payment(paymentId, status, failureReason);` | Return record | — |
| `}` | End method | — |

**Notice:** the returned `Payment` may have a non-success status (e.g., `"FAILED"`) — the *client* doesn't throw for that. It's the *orchestrator* that inspects `payment.status()` and decides "CAPTURED → continue; FAILED → compensate". **This is a design point:** the client is a *transport*, not a *business logic* layer. It returns what the downstream said; the orchestrator decides what to do. **Good separation.**

#### `refundPayment()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public void refundPayment(String paymentId, Order order, String reason) {` | Refund a captured payment | — |
| `Map<String, Object> body = new LinkedHashMap<>();` | Body | — |
| `body.put("amountMinor", order.totalAmountMinor());` | **Full amount refund** | **Always refunds the full order amount.** If partial refunds were needed, this would be more complex. **For this slice, full refund = simple.** |
| `body.put("reason", reason);` | Reason code | e.g., `"SAGA_COMPENSATION"` — for audit |
| `withRetry("payment", () -> sendJson(` | Call | — |
| `"payment", "POST", properties.getPaymentBaseUrl(),` | — | — |
| `"/v1/payments/" + paymentId + "/refund",` | Path | — |
| `order, "refund", body));` | Order, operation=`"refund"` | Idempotency key `saga:ord_X:refund` |
| `}` | End method | — |

**No response validation** — same reasoning as `releaseReservation`. Refund is idempotent (repeated refund returns 2xx — hopefully). **Same cross-service contract dependency.**

#### `withRetry()` — the retry loop

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private JsonNode withRetry(String downstream, DownstreamCall call) {` | Run `call` with retries | — |
| `int attempts = Math.max(1, properties.getMaxAttempts());` | **At least 1 attempt** | **`Math.max(1, ...)`** — defensive: if config sets `maxAttempts=0` or negative, we still try once. **A gap** — the config has no `@Min(1)` validation, so this guard prevents total silence |
| `CheckoutDependencyException last = null;` | Track last exception | — |
| `for (int attempt = 1; attempt <= attempts; attempt++) {` | Loop | **`attempt` starts at 1** — the backoff is `backoffMs * attempt`, so first backoff is `200 * 1 = 200ms`, second is `400ms` |
| `circuitBreaker.beforeCall(downstream);` | **Check breaker** | **Outside the try block** — if it throws `CIRCUIT_OPEN`, the exception propagates immediately (no retry). **Correct behavior** — retrying a circuit-open doesn't help |
| `try {` | Try | — |
| `JsonNode result = call.execute();` | Execute the lambda | — |
| `circuitBreaker.onSuccess(downstream);` | **Mark success** | — |
| `return result;` | Return | — |
| `} catch (CheckoutDependencyException ex) {` | Catch | — |
| `circuitBreaker.onFailure(downstream);` | **Mark failure** | — |
| `last = ex;` | Remember | — |
| `if (!ex.retryable() \|\| attempt == attempts) {` | **Should we retry?** | **Two conditions** to stop: (1) not retryable (e.g., 4xx); (2) last attempt. Otherwise retry |
| `throw ex;` | Stop and throw | — |
| `}` | End if | — |
| `sleepBackoff(attempt, ex);` | **Wait before retry** | — |
| `}` | End catch | — |
| `}` | End for | — |
| `throw last == null` | **Unreachable fallback** | After the loop, `last` must be non-null (since we only reach here if all attempts failed). This line is defensive — **the compiler needs a return/throw here** because Java can't prove the loop always throws/returns |
| `? new CheckoutDependencyException(downstream, "UNKNOWN", "Downstream call failed", true)` | Fallback exception | — |
| `: last;` | Rethrow last | **Actually unreachable** — the loop always either returns (success) or throws (failure). But Java's flow analysis doesn't prove it, so the author added this fallback. **Honest note:** dead code by construction, but required by the compiler |
| `}` | End method | — |

**The retry decision logic:**
```
for attempt in 1..3:
  check breaker → if open, throw
  try:
    execute
    onSuccess → return
  catch:
    onFailure
    if not retryable OR last attempt: throw
    sleep(backoff * attempt)
```

**Why `attempt` multiplies the backoff?**
- Attempt 1 fails → sleep 200ms (200 * 1)
- Attempt 2 fails → sleep 400ms (200 * 2)
- Attempt 3 fails → throw (no more sleep)

**Cumulative delay** = 200 + 400 = 600ms. **Small**, but for a transient blip (single dropped packet), one retry after 200ms is often enough.

**Why not exponential (200, 400, 800, ...)?** Because with `maxAttempts=3`, the total is at most 600ms — not long enough to matter. Exponential would be over-engineered for 3 attempts. **Trade-off:** at higher `maxAttempts` (say 10), linear backoff (200 + 400 + 600 + ... + 2000 = 11s) is less aggressive than exponential (200 + 400 + 800 + ... = huge). **The author's chosen linear is fine for 3 attempts.**

#### `sleepBackoff()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private void sleepBackoff(int attempt, CheckoutDependencyException cause) {` | Sleep before retry | — |
| `try {` | Try | — |
| `Thread.sleep(properties.getRetryBackoffMs() * attempt);` | **Sleep `backoffMs * attempt`** | — |
| `} catch (InterruptedException ex) {` | Catch interrupt | — |
| `Thread.currentThread().interrupt();` | **Restore flag** | — |
| `throw new CheckoutDependencyException(cause.step(), cause.reasonCode(),` | Throw wrapped | **Preserves `step` and `reasonCode`** from the original exception — so the caller sees the original failure code, not a generic "interrupted" |
| `"Interrupted during retry backoff", true, ex);` | **`retryable=true`** + cause | — |
| `}` | End catch | — |
| `}` | End method | — |

**Why wrap the interrupt as a `CheckoutDependencyException`?** Because the retry loop's `try` block doesn't catch `InterruptedException` (the `catch` only catches `CheckoutDependencyException`). If we let `InterruptedException` escape, it would propagate as an *unchecked* exception out of `withRetry` — but that's technically OK since `InterruptedException` is checked, and `withRetry` doesn't declare `throws`. **Solution:** wrap in `CheckoutDependencyException` (which is `RuntimeException`). **The interrupt is still restored** (via `Thread.currentThread().interrupt()`), so upstream can see it. **Good hygiene.**

#### `sendJson()` — first overload (Order → IDs)

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private JsonNode sendJson(` | Overload 1 | — |
| `String downstream,` | Downstream name | — |
| `String method,` | HTTP method | — |
| `String baseUrl,` | Base URL | — |
| `String path,` | Path | — |
| `Order order,` | **Order object** | — |
| `String operation,` | Operation name (for idempotency) | — |
| `Object body) {` | Body (Object — will be serialized) | — |
| `return sendJson(downstream, method, baseUrl, path, order.id(), order.correlationId(),` | Delegate | **Extract `order.id()` and `order.correlationId()`** — passes to overload 2 |
| `operation, body);` | — | — |
| `}` | End | — |

**Why two overloads?** Because some callers have an `Order` object (reserve, authorize, refund), and some only have IDs (commit, release — the orchestrator has them as strings). Overload 1 = convenience for the Order case.

#### `sendJson()` — second overload (the actual work)

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private JsonNode sendJson(` | Overload 2 | — |
| `String downstream,` | Downstream name | — |
| `String method,` | HTTP method | — |
| `String baseUrl,` | Base URL | — |
| `String path,` | Path | — |
| `String orderId,` | Order ID | — |
| `String correlationId,` | Correlation ID | — |
| `String operation,` | Operation name | — |
| `Object body) {` | Body | — |
| `String clientId = "inventory".equals(downstream)` | **Pick credentials** | Ternary on downstream name |
| `? properties.getInventoryClientId() : properties.getPaymentClientId();` | — | — |
| `String clientSecret = "inventory".equals(downstream)` | Same | — |
| `? properties.getInventoryClientSecret() : properties.getPaymentClientSecret();` | — | — |
| `String scope = "inventory".equals(downstream)` | Same | — |
| `? properties.getInventoryScope() : properties.getPaymentScope();` | — | — |
| `String token = tokenProvider.token(downstream, clientId, clientSecret, scope);` | **Get Bearer token** | Cached or fresh — see File 28.14 |
| `String idempotencyKey = "saga:" + orderId + ":" + operation;` | **Build idempotency key** | **Format: `saga:<orderId>:<operation>`** — e.g., `saga:ord_123:reserve`. **Deterministic** — the same order+operation always produces the same key. **This is what makes retries safe** |
| `HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(baseUrl + path))` | Build request | — |
| `.timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))` | Timeout | **5s per request** — including the time the downstream takes to respond |
| `.header("Authorization", "Bearer " + token)` | Bearer header | — |
| `.header("Accept", "application/json")` | Accept JSON | — |
| `.header("Idempotency-Key", idempotencyKey)` | **Idempotency** | **The most important header** — makes retries safe. If the downstream already saw this key, it returns the cached response (not a new side effect) |
| `.header("X-Correlation-Id", correlationId);` | **Correlation** | Traces the request end-to-end across services |
| `String payload;` | — | — |
| `try {` | Try | — |
| `payload = body == null ? null : objectMapper.writeValueAsString(body);` | **Serialize body** | `writeValueAsString` — Jackson to JSON |
| `} catch (RuntimeException ex) {` | Catch serialization error | Jackson throws `JsonProcessingException` (checked) OR runtime for some cases. The catch-all is `RuntimeException` |
| `throw new CheckoutDependencyException(downstream, "SERIALIZATION_ERROR",` | Throw | — |
| `"Failed to serialize downstream request", false, ex);` | **`retryable=false`** | **Why?** Because a serialization error means our code has a bug (unmappable field). Retrying won't fix it. **Fail fast** |
| `}` | End catch | — |
| `if (payload != null) {` | If body present | — |
| `builder.header("Content-Type", "application/json");` | Set Content-Type | **Only if payload** — GET/DELETE typically has no body |
| `}` | End if | — |
| `switch (method) {` | Method switch | — |
| `case "POST" -> builder.POST(HttpRequest.BodyPublishers.ofString(payload == null ? "" : payload));` | POST | **Java 14+ arrow switch** — no fallthrough needed |
| `case "DELETE" -> builder.DELETE();` | DELETE | — |
| `default -> throw new IllegalArgumentException("Unsupported downstream method " + method);` | Unsupported | **`IllegalArgumentException`** — programmer error, not `CheckoutDependencyException` |
| `}` | End switch | — |
| `HttpResponse<String> response;` | — | — |
| `try {` | Try | — |
| `response = httpClient.send(builder.build(), HttpResponse.BodyHandlers.ofString());` | **Send request** | — |
| `} catch (InterruptedException ex) {` | Catch interrupt | — |
| `Thread.currentThread().interrupt();` | Restore flag | — |
| `throw new CheckoutDependencyException(downstream, "NETWORK_ERROR",` | Throw | — |
| `"Interrupted calling downstream " + downstream, true, ex);` | **`retryable=true`** + cause | — |
| `} catch (IOException ex) {` | Network error | — |
| `throw new CheckoutDependencyException(downstream, "NETWORK_ERROR",` | Throw | — |
| `"Network error calling downstream " + downstream + ": "` | Message | — |
| `+ ex.getClass().getSimpleName(), true, ex);` | Class name + **`retryable=true`** + cause | — |
| `int status = response.statusCode();` | Status | — |
| `if (status >= 200 && status < 300) {` | Success | — |
| `try {` | Try | — |
| `return response.body() == null \|\| response.body().isBlank()` | **Empty body?** | 204 No Content — body is null/blank |
| `? objectMapper.readTree("{}") : objectMapper.readTree(response.body());` | Parse or empty object | **Why `"{}"` on empty body?** — avoids `readTree("")` failing. Returns an empty JsonNode so callers can `.path("x")` safely |
| `} catch (RuntimeException ex) {` | Invalid JSON | — |
| `throw new CheckoutDependencyException(downstream, "INVALID_RESPONSE",` | Throw | — |
| `"Downstream " + downstream + " returned invalid JSON", false, ex);` | **`retryable=false`** | Malformed JSON won't fix on retry — protocol mismatch or a buggy downstream |
| `}` | — | — |
| `}` | End if | — |
| `boolean retryable = status >= 500 \|\| status == 408 \|\| status == 429;` | **Retryable classification** | **5xx = server error (retry), 408 = timeout (retry), 429 = rate limit (retry with backoff). All other 4xx = non-retryable** |
| `String code = extractProblemCode(response.body(), "DOWNSTREAM_" + status);` | **Extract error code** | If the downstream returned RFC 9457 ProblemDetail with `code`, use that (e.g., `INSUFFICIENT_STOCK`). Otherwise, use a fallback like `DOWNSTREAM_409` |
| `throw new CheckoutDependencyException(downstream, code,` | Throw | — |
| `"Downstream " + downstream + " returned HTTP " + status + " code " + code, retryable);` | Message | — |
| `}` | End method | — |

**This is the heart of the error handling.** The `extractProblemCode` call is critical: if inventory returns 409 with `{"code": "INSUFFICIENT_STOCK"}`, this client throws `CheckoutDependencyException("inventory", "INSUFFICIENT_STOCK", ..., false)`. Then the orchestrator sees `reasonCode=INSUFFICIENT_STOCK` and produces the correct 409 response with `reasonCode: "INSUFFICIENT_STOCK"`. **Without this extraction, the reasonCode would be `DOWNSTREAM_409`** — losing the specific reason.

#### `extractProblemCode()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private String extractProblemCode(String body, String fallback) {` | Pull `code` from error body | — |
| `if (body == null \|\| body.isBlank()) {` | No body | — |
| `return fallback;` | Return fallback | — |
| `}` | — | — |
| `try {` | Try | — |
| `JsonNode node = objectMapper.readTree(body);` | Parse | — |
| `String code = node.path("code").asString("");` | **Extract `code`** | — |
| `return code.isBlank() ? fallback : code;` | Use code if non-blank | — |
| `} catch (RuntimeException ex) {` | Invalid JSON | — |
| `return fallback;` | Fallback | Never throw from this helper — it's best-effort |
| `}` | — | — |
| `}` | End method | — |

#### `DownstreamCall` functional interface

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@FunctionalInterface` | Marker | Tells the compiler "this is a lambda target" and enforces single abstract method |
| `private interface DownstreamCall {` | Interface | — |
| `JsonNode execute();` | Method signature | The lambda in `withRetry` implements this |
| `}` | End interface | — |

**Why a custom functional interface?** Because `Supplier<JsonNode>` would also work — but a named interface documents the intent. Also: `DownstreamCall` doesn't declare any checked exceptions, so the lambda inside `withRetry` can't throw checked exceptions. **Trade-off:** `sendJson` throws `CheckoutDependencyException` (unchecked) — works fine. **Consistency:** all downstream calls throw `CheckoutDependencyException` or `RuntimeException` — no checked exceptions leak.

#### Result records

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public record Reservation(String reservationId, String status) {` | Inventory reservation result | **`public`** — used by orchestrator |
| `}` | — | — |
| `public record Payment(String paymentId, String status, String failureReason) {` | Payment result | — |
| `}` | — | — |
| `}` | End class | — |

### 🔑 The complete downstream call flow

```
orchestrator calls reserveInventory(order)
  ↓
InventoryPaymentClient.reserveInventory(order)
  ↓ builds request body
  ↓
withRetry("inventory", lambda)
  ↓
  ┌──────────────────────────────────────┐
  │ attempt = 1                          │
  │                                      │
  │ circuitBreaker.beforeCall("inventory")│ ← throws CIRCUIT_OPEN if open (no retry)
  │                                      │
  │ sendJson("inventory", "POST", ...)   │
  │   ├─ pick inventory credentials      │
  │   ├─ get Bearer token (cached)       │
  │   ├─ build idempotency key           │
  │   ├─ build HttpRequest               │
  │   ├─ send                             │
  │   │                                   │
  │   ├─ if 2xx → return JSON response   │
  │   ├─ if 5xx/408/429 → throw         │
  │   │   CheckoutDependencyException(retryable=true) │
  │   └─ if other 4xx → throw           │
  │       CheckoutDependencyException(retryable=false)│
  │                                      │
  │ catch CheckoutDependencyException:   │
  │   circuitBreaker.onFailure("inventory")│
  │   if retryable and attempt < 3:      │
  │     sleep(backoff * attempt)         │
  │     continue loop                    │
  │   else: rethrow                      │
  └──────────────────────────────────────┘
  ↓
returns JsonNode → caller parses reservationId/status
```

### 🔑 Why every method exists

| Method | Purpose | Called from |
|---|---|---|
| `reserveInventory` | Reserve stock | Orchestrator (step 2) |
| `commitReservation` | Commit reserved stock | Orchestrator (step 5, after payment) |
| `releaseReservation` | Release stock (compensation) | Orchestrator (compensation) |
| `authorizePayment` | Authorize+capture payment | Orchestrator (step 3) |
| `refundPayment` | Refund captured payment (compensation) | Orchestrator (compensation) |
| `withRetry` | Retry loop + breaker | All 5 above |
| `sleepBackoff` | Inter-attempt wait | `withRetry` |
| `sendJson` (Order overload) | Convenience | `reserveInventory`, `authorizePayment`, `refundPayment` |
| `sendJson` (ID overload) | Core HTTP | `commitReservation`, `releaseReservation`, + Order overload |
| `extractProblemCode` | Parse downstream error | `sendJson` |
| `DownstreamCall` | Lambda type | `withRetry` |
| `Reservation` record | Return type | `reserveInventory` |
| `Payment` record | Return type | `authorizePayment` |

### ⚠️ Honest gaps / subtle risks

1. **No `Retry-After` parsing on 429.** If the downstream returns `Retry-After: 30`, the code ignores it and uses 200ms backoff. **Risk:** retrying too soon against a rate-limited service. **Fix:** parse header, use `max(backoff, retryAfter)`.
2. **No jitter.** Deterministic backoff — if 100 clients hit the same failure, they all retry at the same time. **At scale, thundering herd.** Standard fix: `backoff * (1 + random(0..0.5))`. **Trade-off:** jitter makes tests harder (non-deterministic timing). For this slice, deterministic is fine. **For production, jitter is needed.**
3. **`"inventory".equals(downstream)` ternary chain repeated 3 times** — if you add a new downstream (e.g., "shipping"), you'd update all 3 ternaries. **Better:** a `DownstreamConfig` map or a `switch` with a record. **Not a bug** — just room for refactor.
4. **The `INVALID_RESPONSE` check in `reserveInventory`** — if the status is not `HELD` (e.g., `REJECTED`), this throws `INVALID_RESPONSE` with `retryable=false`. But if the downstream somehow returns 200 with `status: "REJECTED"`, that's a *business failure*, not an invalid response — it should ideally map to a specific `reasonCode` like `INVENTORY_REJECTED`. **In practice, inventory returns 409 for insufficient stock** (a 4xx in `sendJson`), so this branch may never fire. **Defensive code that may be over-defensive.** Minor.
5. **`commitReservation` and `releaseReservation` require the orchestrator to track `reservationId`** — the client doesn't fetch it from a DB. **Correct design** — the orchestrator owns the saga state (including `reservationId` in the saga row).
6. **`authorizePayment` always sends `capture: true`** — this slice uses immediate capture. **Trade-off:** more refunds needed if commit fails. **Alternative** (sophisticated): authorize now, capture after commit succeeds. **Not done here** — Simplicity trade-off.
7. **The `Payment` record's `failureReason` extraction with `.isNull()`** — depends on Jackson 3 semantics. **Verify:** in Jackson 2, `.path("x").isNull()` returns true only if value is `NullNode`. For `MissingNode` (key absent), `.isNull()` is `false` (I *think* — actually in Jackson 2, `MissingNode.isNull()` returns `true` too, per some versions... this is a known gotcha that's version-dependent). **Given the Jackson 3 imports, this needs verification against actual Jackson 3 behavior.** **Flagged as needing test coverage.**
8. **`reserveInventory` sends only `sku` and `quantity`** — no `unitPriceMinor`. **Correct** — inventory doesn't care about price. But **note:** if inventory validates against some `expectedUnitPrice` (some systems do), this request would fail. The inventory API must not need price. **Cross-service contract** — inferred from this code, not shown in the slice.
9. **`refundPayment` doesn't specify `paymentId` as a path param validation** — `paymentId` comes from the saga row. If the saga row has a stale/null `paymentId`, the refund URL would be `.../null/refund`. **The orchestrator guards against this** (only calls refund when `paymentId != null`). **Defense in depth would validate `paymentId.isBlank()` here.** Not done.
10. **`sendJson` doesn't validate `correlationId` is non-null.** If `order.correlationId()` is null, `X-Correlation-Id: null` is sent. **Downstream may log "null" correlation.** The orchestrator guarantees correlationId is set (via `CorrelationIdFilter` in the request pipeline). **Defense in depth would null-check here.** Not done.
11. **The two `sendJson` overloads have slightly different signatures** — one takes `Order`, one takes `String orderId` + `String correlationId`. **A reader might call the wrong one.** At this scale, obvious from context. **Overload ambiguity risk:** none — Java resolves by type.
12. **`switch (method)` only handles POST and DELETE.** If a caller passes "GET" or "PUT", it throws `IllegalArgumentException` (not `CheckoutDependencyException`). **Retry loop** — it's thrown *inside* the retry lambda's execution, so the `catch (CheckoutDependencyException)` would NOT catch it. It would propagate directly. **Correct behavior** — unsupported method is a programming error, not a transient failure.
13. **`withRetry` doesn't validate `downstream` is `"inventory"` or `"payment"`.** If someone passes `"unknown"`, the ternaries pick `paymentClientId` (default branch). **Bug risk:** miscategorized credentials. A validation `if (!Set.of("inventory", "payment").contains(downstream)) throw ...` would prevent. Not present.
14. **`extractProblemCode` reads `"code"` from any JSON** — but RFC 9457 uses `"code"` as a *custom extension*. It's not part of the standard ProblemDetail schema (which uses `type` and `title`). **In this codebase**, the convention is that downstream services include `code` in their 4xx bodies (as seen in File 28.19 for order-service). **Cross-service convention dependency** — if a downstream doesn't include `code`, the fallback `DOWNSTREAM_<status>` is used. Acceptable.
15. **`INVALID_RESPONSE` on `reserveInventory` uses `"INVENTORY"` (uppercase) as step** — but the `sendJson` errors use `downstream="inventory"` (lowercase) as step. **Inconsistent casing** across the two error-paths. **Consequence:** the API's `failedStep` — wait, the orchestrator maps `ex.step()` into the `CheckoutConflictException`. **Let me check** — in `CheckoutSagaOrchestrator.catch (CheckoutDependencyException ex)`, it does `state.failWithoutReservation(order.id(), ex.reasonCode(), "INVENTORY", ex.getMessage())` — **hard-codes `"INVENTORY"` (uppercase) as the failedStep**, ignoring `ex.step()`. So the API always gets `"INVENTORY"`, consistent. **But the `ex.step()` on the exception is lowercase for `sendJson`-originated errors and uppercase for validation errors.** **Cosmetic inconsistency** — doesn't affect the API. **Worth fixing for log clarity.**

---

## Turn-4 wrap-up: memory hooks + checkpoints before Turn 5

### 🧠 Memory hooks for these 4 files

1. **`CheckoutSagaRepository` = "The Filing Clerk with a Padlock"** — insert-if-missing, load, update-with-version-check.
2. **Optimistic lock idiom**: `UPDATE ... WHERE version = ?` + `if (updated != 1) throw`.
3. **`SimpleCircuitBreaker` = "The Doorman for Each Vendor"** — 5 strikes → 10s lockout; no half-open state; in-memory per instance.
4. **`OAuth2ClientCredentialsProvider` = "The Key-Ring Butler"** — cached tokens with 10s safety margin; double-check lock; retryable classification.
5. **Double-check locking** — fast-path cache read, slow-path lock+recheck+fresh-fetch+put.
6. **`InventoryPaymentClient` = "The Travel Agent's Two-Desk Office"** — 5 operations, idempotency keys `saga:ord_X:op`, retries with backoff, circuit breaker, `extractProblemCode` to preserve downstream reason codes.
7. **`retryable` matrix**: 5xx/408/429/network/interrupt → retry; other 4xx/serialization/invalid-JSON → don't.
8. **Known warts**: CIRCUIT_OPEN has `retryable=true` but isn't retried (outside try); no jitter; no `Retry-After`; `TOKEN_ERROR` default is `retryable=true`; `synchronized (tokens)` holds lock during HTTP call.

### ✅ Turn-4 checkpoints (what you now know)

- **Persistence:** `CheckoutSagaRepository` uses `JdbcTemplate`, `ON CONFLICT DO NOTHING` for idempotent insert, `WHERE version = ?` for optimistic lock, `Optional<CheckoutSaga>` for reads, explicit `ResultSet` mapping, UTC-only time conversion.
- **Circuit breaker:** per-downstream `ConcurrentHashMap<String, State>`; `synchronized (state)` per downstream; `beforeCall`/`onSuccess`/`onFailure`; no half-open; no `Clock` injection.
- **Token provider:** client-credentials grant with Basic auth + form body; cache key `clientId|scope`; 10s safety margin; double-check lock; distinguishes TOKEN_ERROR (HTTP error) from TOKEN_UNAVAILABLE (network error).
- **HTTP client:** 5 public methods, one idempotency key per operation, one correlation ID, one Bearer token per call; retry loop with linear backoff; circuit breaker integration; `extractProblemCode` preserves downstream error codes; `DownstreamCall` functional interface for the lambda; `Reservation` and `Payment` result records.

### 📌 What Turn 5 will deliver

- **File 28.16** — `CheckoutSagaStateService.java` — the transactional state-transition layer: `begin`, `get`, `markInventoryReserved`, `markPaymentAuthorized`, `completeConfirmed`, `failCompensated`, `failCompensating`, `failWithoutReservation`, `save`, `truncate`. **The class that glues the repository, order repository, and event factory together.**
- **File 28.17** — `CheckoutSagaOrchestrator.java` — the **brain**: `orchestrateIfEnabled`, `orchestrate`, `compensateAndThrow`, `cleanup`. **The single place that decides the saga sequence.** Every failure path lives here.
- **File 28.18** — `OrderController.java` — the REST entry point that invokes `orchestrateIfEnabled` after `orderService.createOrder`. **The 3-line change that wired up the saga.**
- **File 28.19** — `ProblemDetailsExceptionHandler.java` — the `@RestControllerAdvice` that maps `CheckoutConflictException` → HTTP 409 with `code`, `reasonCode`, `failedStep` properties. **The API-facing translation of the two exception types.**

Reply **"continue"** for Turn 5.

---

**End of Turn 4 of N.**
# Turn 5 of N — Files 28.16 through 28.19 (State Service, Orchestrator, Controller, Exception Handler)

**Continuity note:** Turn 1 = header/analogies/diagrams/scope/tree/table. Turn 2 = CI gate + shell + Python driver. Turn 3 = config, migration, properties, enum, record, exceptions. Turn 4 = repository, circuit breaker, token provider, HTTP client. Turn 5 covers **the brain** — how all those pieces are glued together: state transitions, orchestration sequence, controller wiring, error mapping.

**⚠️ Answer to "How many turns pending?"** — After this **Turn 5**, exactly **1 turn remains (Turn 6)**, which will deliver:
- File 28.20 — `OrderEventFactory.java`
- File 28.21 — `OrderRepository.java`
- File 28.22 — `JdbcOrderRepository.java`
- File 28.23 — `OrderServiceIntegrationTests.java`
- Plus a **closing appendix**: master glossary, memory-hook cheat sheet, FAQ, cross-file summary, and final honest gaps summary.

**Total turns: 6. Turns completed after this: 5. Pending: 1.**

**Rule I follow every turn:** (a) original content appears **verbatim**; (b) after each file I add layman explanation, analogy, line-by-line annotations, why-each-line-exists; (c) never delete or rewrite the original text; (d) gaps flagged honestly.

---

## File 28.16 — `CheckoutSagaStateService.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.outbox.OrderEventFactory;
import com.example.ecommerce.order.outbox.OutboxEvent;
import com.example.ecommerce.order.repository.OrderRepository;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import java.time.Clock;
import java.time.Instant;

@Service
public class CheckoutSagaStateService {
    private final CheckoutSagaRepository sagaRepository;
    private final OrderRepository orderRepository;
    private final OrderEventFactory eventFactory;
    private final Clock clock;

    public CheckoutSagaStateService(
            CheckoutSagaRepository sagaRepository,
            OrderRepository orderRepository,
            OrderEventFactory eventFactory,
            Clock clock) {
        this.sagaRepository = sagaRepository;
        this.orderRepository = orderRepository;
        this.eventFactory = eventFactory;
        this.clock = clock;
    }

    @Transactional
    public CheckoutSaga begin(String orderId) {
        sagaRepository.insertIfAbsent(orderId, clock.instant());
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga was not created for " + orderId));
    }

    @Transactional(readOnly = true)
    public CheckoutSaga get(String orderId) {
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));
    }

    @Transactional
    public CheckoutSaga markInventoryReserved(String orderId, String reservationId) {
        CheckoutSaga saga = require(orderId);
        if (saga.reservationId() != null && saga.reservationId().equals(reservationId)
                && saga.status() != CheckoutSagaStatus.STARTED) {
            return saga;
        }
        return save(saga, CheckoutSagaStatus.INVENTORY_RESERVED, reservationId, saga.paymentId(),
                null, null, null);
    }

    @Transactional
    public CheckoutSaga markPaymentAuthorized(String orderId, String paymentId) {
        CheckoutSaga saga = require(orderId);
        if (paymentId.equals(saga.paymentId())
                && (saga.status() == CheckoutSagaStatus.PAYMENT_AUTHORIZED
                    || saga.status() == CheckoutSagaStatus.COMPLETED)) {
            return saga;
        }
        return save(saga, CheckoutSagaStatus.PAYMENT_AUTHORIZED, saga.reservationId(), paymentId,
                null, null, null);
    }

    @Transactional
    public Order completeConfirmed(String orderId, String paymentId) {
        CheckoutSaga saga = require(orderId);
        Instant now = clock.instant();
        Order current = orderRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new IllegalStateException("Order not found during saga completion " + orderId));
        Order result = current;
        if (current.status() == OrderStatus.PENDING_PAYMENT) {
            Order confirmed = new Order(
                    current.id(), current.customerRef(), OrderStatus.CONFIRMED,
                    current.totalAmountMinor(), current.currency(), current.idempotencyKey(),
                    current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),
                    current.createdAt(), now, current.version() + 1, current.lines());
            OutboxEvent event = eventFactory.orderConfirmed(confirmed, paymentId);
            orderRepository.updateConfirmation(confirmed, event);
            result = confirmed;
        } else if (current.status() != OrderStatus.CONFIRMED) {
            throw new CheckoutConflictException("ORDER_STATE_CONFLICT", "CONFIRM",
                    "Order " + orderId + " cannot be confirmed from state " + current.status());
        }
        if (saga.status() != CheckoutSagaStatus.COMPLETED) {
            save(saga, CheckoutSagaStatus.COMPLETED, saga.reservationId(), paymentId,
                    null, null, null);
        }
        return result;
    }

    @Transactional
    public Order failCompensated(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.COMPENSATED, reasonCode, failedStep, error);
    }

    @Transactional
    public Order failCompensating(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.COMPENSATING, reasonCode, failedStep, error);
    }

    @Transactional
    public Order failWithoutReservation(
            String orderId, String reasonCode, String failedStep, String error) {
        return failInternal(orderId, CheckoutSagaStatus.FAILED, reasonCode, failedStep, error);
    }

    private Order failInternal(
            String orderId, CheckoutSagaStatus targetSagaStatus,
            String reasonCode, String failedStep, String error) {
        CheckoutSaga saga = require(orderId);
        Instant now = clock.instant();
        Order current = orderRepository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new IllegalStateException("Order not found during saga failure " + orderId));
        Order result = current;
        if (current.status() == OrderStatus.PENDING_PAYMENT) {
            Order failed = new Order(
                    current.id(), current.customerRef(), OrderStatus.FAILED,
                    current.totalAmountMinor(), current.currency(), current.idempotencyKey(),
                    current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),
                    current.createdAt(), now, current.version() + 1, current.lines());
            OutboxEvent event = eventFactory.orderFailed(failed, reasonCode, failedStep);
            orderRepository.updateFailure(failed, event);
            result = failed;
        } else if (current.status() != OrderStatus.FAILED && current.status() != OrderStatus.CANCELLED) {
            throw new CheckoutConflictException("ORDER_STATE_CONFLICT", failedStep,
                    "Order " + orderId + " cannot be failed from state " + current.status());
        }
        save(saga, targetSagaStatus, saga.reservationId(), saga.paymentId(),
                reasonCode, failedStep, truncate(error));
        return result;
    }

    private CheckoutSaga require(String orderId) {
        return sagaRepository.find(orderId)
                .orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));
    }

    private CheckoutSaga save(
            CheckoutSaga saga,
            CheckoutSagaStatus status,
            String reservationId,
            String paymentId,
            String failureReason,
            String failedStep,
            String lastError) {
        CheckoutSaga updated = new CheckoutSaga(
                saga.orderId(), status, reservationId, paymentId, failureReason, failedStep,
                lastError, saga.createdAt(), clock.instant(), saga.version() + 1);
        sagaRepository.update(updated, saga.version());
        return updated;
    }

    private static String truncate(String value) {
        if (value == null) {
            return null;
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }
}
```

### 🧒 Plain-English "what this file is"

This is the **transactional state-manager** for the saga. It knows *nothing* about HTTP or business logic — its only job is to **safely update the DB rows** (both the `checkout_sagas` row and the `orders` row + outbox event in one atomic transaction).

**Why a separate class from the orchestrator?** Because:
1. **Transactionality** — the `@Transactional` annotations live here; the orchestrator can call multiple methods without worrying about transaction boundaries.
2. **Testability** — you can unit-test state transitions without an HTTP layer.
3. **Layering** — repository does raw SQL, state service does state-machine transitions with atomicity, orchestrator does business sequencing. Clean separation of concerns.

**The key insight:** every "complete" or "fail" operation does **two writes in one transaction**:
- Update `orders` row (status + version) **AND** insert an outbox event
- Update `checkout_sagas` row (status + version)

If either write fails, the transaction rolls back — so the DB is never in a half-updated state (e.g., order marked CONFIRMED but no outbox event, or saga COMPLETED but order still PENDING).

### 🎭 Story to remember

**Story: "The Notary with a Wax Seal"**
The **Notary** (CheckoutSagaStateService) sits in a small office. Nobody but the Notary is allowed to write in the two ledgers: `checkout_sagas` (the trip notebook) and `orders` (the official order book).

Every time the Planner (orchestrator) wants to change state, the Notary does:
1. **Open the order book at the right page, locked** (`findByIdForUpdate` — `SELECT ... FOR UPDATE` row lock).
2. **Read the current state.**
3. **Decide if the transition is legal** (e.g., can only CONFIRM from PENDING_PAYMENT, not from CANCELLED).
4. **Make TWO marks** — one in the order book (status + outbox event), one in the trip notebook (saga status).
5. **Stamp with a wax seal** (`@Transactional`). If step 4 fails halfway, the whole page tears off and gets rewritten from scratch next time.
6. **Release the lock** (transaction ends).

**Why the `FOR UPDATE` row lock?** Because two notaries working on the same order simultaneously would clash. The lock says "this page is mine until I finish". It's heavier than the saga's optimistic lock (used by `CheckoutSagaRepository.update`), but the order row needs it — you can't have two threads trying to confirm and fail the same order at once.

### Line-by-line annotations

#### Package, imports, class header

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | — |
| `import com.example.ecommerce.order.domain.Order;` | Order domain | — |
| `import com.example.ecommerce.order.domain.OrderStatus;` | Order state enum | — |
| `import com.example.ecommerce.order.outbox.OrderEventFactory;` | Event factory | Builds `orders.order.confirmed.v1` / `orders.order.failed.v1` payloads |
| `import com.example.ecommerce.order.outbox.OutboxEvent;` | Outbox event record | — |
| `import com.example.ecommerce.order.repository.OrderRepository;` | Order repo | — |
| `import org.springframework.stereotype.Service;` | `@Service` stereotype | Marks this as a service-layer bean (subclass of `@Component`). Semantically — "this is business logic". |
| `import org.springframework.transaction.annotation.Transactional;` | Transactional marker | **The key annotation.** Spring wraps this class's methods in a transaction; DB operations either all succeed or all roll back |
| `import java.time.Clock;` | **Injectable clock** | **Why `Clock` and not `Instant.now()`?** Because `Clock` is a Spring bean that tests can replace with a `Clock.fixed(...)` — time-travel in tests. **This is a big win** — you can assert "at time T1, the saga's updatedAt is T1" |
| `import java.time.Instant;` | Timestamp | — |
| `@Service` | Spring bean | — |
| `public class CheckoutSagaStateService {` | Class | — |

#### Fields + constructor

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private final CheckoutSagaRepository sagaRepository;` | Saga persistence | — |
| `private final OrderRepository orderRepository;` | Order persistence | — |
| `private final OrderEventFactory eventFactory;` | Event builder | — |
| `private final Clock clock;` | Injectable time | — |
| `public CheckoutSagaStateService(` | Constructor | — |
| `CheckoutSagaRepository sagaRepository,` | Arg 1 | — |
| `OrderRepository orderRepository,` | Arg 2 | — |
| `OrderEventFactory eventFactory,` | Arg 3 | — |
| `Clock clock) {` | Arg 4 | — |
| `this.sagaRepository = sagaRepository;` | Store | — |
| `this.orderRepository = orderRepository;` | Store | — |
| `this.eventFactory = eventFactory;` | Store | — |
| `this.clock = clock;` | Store | — |
| `}` | End constructor | — |

**Why is `Clock` injected as a bean?** Somewhere in the codebase there's a `@Bean public Clock clock() { return Clock.systemUTC(); }` (not shown in this slice). Spring auto-wires it here. Tests can override this bean with `Clock.fixed(...)`. **Without `Clock` injection**, all `Instant.now()` calls are un-testable.

#### `begin()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Transactional` | Wrap in transaction | **Why transactional for a single insert?** Actually, two calls: `insertIfAbsent` + `find`. Wrapping ensures the `find` sees the inserted row (same transaction — no isolation-level surprise where the insert isn't visible yet). **Without `@Transactional`**, the insert commits, then the find reads — small window where another thread could delete the row between. Here it's fine but transactional is cleaner. **Also:** if `find` throws (unlikely), the insert rolls back too — atomicity |
| `public CheckoutSaga begin(String orderId) {` | Create saga row, return it | — |
| `sagaRepository.insertIfAbsent(orderId, clock.instant());` | Insert-if-absent | Idempotent — safe to call on retry |
| `return sagaRepository.find(orderId)` | Fetch the row back | — |
| `.orElseThrow(() -> new IllegalStateException("Checkout saga was not created for " + orderId));` | **Fail loudly if missing** | **Defensive** — `insertIfAbsent` should have inserted. If it didn't (e.g., DB connection failed silently — unlikely), we crash here rather than continuing with a null. **Exception type: `IllegalStateException`** — a programming/consistency error, not a business error. Maps to HTTP 500 by default Spring error handling |
| `}` | End method | — |

**What does `begin` guarantee?** That after this call, a `CheckoutSaga` with `status=STARTED` exists for `orderId`. On a replayed POST, it returns the *existing* row (not resetting to `STARTED`) — preserving idempotency.

#### `get()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Transactional(readOnly = true)` | Read-only transaction | **Why `readOnly = true`?** Optimization: tells the JPA/Hibernate/JDBC layer "no writes expected" — some drivers can skip locks and use read replicas. For JdbcTemplate it's mostly a hint, but harmless and a good habit |
| `public CheckoutSaga get(String orderId) {` | Fetch saga | — |
| `return sagaRepository.find(orderId)` | — | — |
| `.orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));` | Throw if missing | — |
| `}` | — | — |

**Who calls `get()`?** Looking at the codebase, no call in this slice's classes except possibly debug endpoints (not shown). **Honest note:** `get()` is currently unused in the orchestrator's flow — future slices (recovery endpoint, status query endpoint) would use it.

#### `markInventoryReserved()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Transactional` | Atomic transition | — |
| `public CheckoutSaga markInventoryReserved(String orderId, String reservationId) {` | After successful reserve, save it | — |
| `CheckoutSaga saga = require(orderId);` | Load current saga | `require` helper (defined later) — throws if missing |
| `if (saga.reservationId() != null && saga.reservationId().equals(reservationId)` | **Idempotency check** | If this exact reservation is already recorded... |
| `&& saga.status() != CheckoutSagaStatus.STARTED) {` | ...and the saga is past STARTED | ...then this call is a duplicate (replay) — return as-is |
| `return saga;` | No-op | **Why this check?** Because if the orchestrator retries `reserveInventory` and gets the same `reservationId` (idempotency-key dedup at inventory side), we shouldn't redundantly bump `updatedAt`/`version` again. **Preserves version monotonicity**. Trade-off: if a bug caused the saga to be in `INVENTORY_RESERVED` with a *different* reservationId somehow, this check doesn't protect — but that scenario is impossible in normal flow |
| `}` | End if | — |
| `return save(saga, CheckoutSagaStatus.INVENTORY_RESERVED, reservationId, saga.paymentId(),` | **Save new state** | Preserves `paymentId` (should be null here, but defensive), sets `reservationId` |
| `null, null, null);` | **Clear** `failureReason`, `failedStep`, `lastError` | Since this is a *success* transition, clear any prior failure detail (there shouldn't be any, but defensive) |
| `}` | End method | — |

#### `markPaymentAuthorized()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Transactional` | — | — |
| `public CheckoutSaga markPaymentAuthorized(String orderId, String paymentId) {` | After payment succeeds | — |
| `CheckoutSaga saga = require(orderId);` | Load | — |
| `if (paymentId.equals(saga.paymentId())` | **Idempotency: same paymentId** | — |
| `&& (saga.status() == CheckoutSagaStatus.PAYMENT_AUTHORIZED` | ...and we're already at PAYMENT_AUTHORIZED... | — |
| `\|\| saga.status() == CheckoutSagaStatus.COMPLETED)) {` | ...or already COMPLETED | **Why check COMPLETED?** If a replay hits this method after the saga was already completed (unlikely but possible), don't downgrade COMPLETED → PAYMENT_AUTHORIZED. **Preserves terminal state** |
| `return saga;` | No-op | — |
| `}` | End if | — |
| `return save(saga, CheckoutSagaStatus.PAYMENT_AUTHORIZED, saga.reservationId(), paymentId,` | Save new state | — |
| `null, null, null);` | Clear failure fields | — |
| `}` | End method | — |

**Difference from `markInventoryReserved`'s idempotency check:**
- `markInventoryReserved` checks `status != STARTED` — meaning any status other than `STARTED` counts as "already advanced" (loose check).
- `markPaymentAuthorized` checks `status == PAYMENT_AUTHORIZED || COMPLETED` — meaning specifically those two statuses (tighter check).

**Honest inconsistency:** These two idempotency checks use slightly different logic. Both work in practice because the orchestrator's flow is sequential, but a reader might wonder why. **Likely reason:** the author wanted `markInventoryReserved` to be lenient (any advanced state means "we already had a reservation") and `markPaymentAuthorized` to be strict (don't downgrade from COMPLETED). **Fine in practice, but worth noting for consistency.**

#### `completeConfirmed()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Transactional` | **Big atomic transaction** | Order update + outbox insert + saga update — all or nothing |
| `public Order completeConfirmed(String orderId, String paymentId) {` | Final success transition | — |
| `CheckoutSaga saga = require(orderId);` | Load saga | — |
| `Instant now = clock.instant();` | Current time | — |
| `Order current = orderRepository.findByIdForUpdate(orderId)` | **Load order + lock it** | **`findByIdForUpdate`** — the repository calls `SELECT ... FOR UPDATE`. **Row lock**: no other transaction can update this order until our transaction commits. **Why?** Two concurrent completions (rare but theoretically possible) would race. The lock serializes them |
| `.orElseThrow(() -> new IllegalStateException("Order not found during saga completion " + orderId));` | Throw if missing | — |
| `Order result = current;` | Default result | — |
| `if (current.status() == OrderStatus.PENDING_PAYMENT) {` | **Only transition if still pending** | Guards against double-confirmation. If order is already CONFIRMED (replay), skip the transition |
| `Order confirmed = new Order(` | Build new immutable Order | **Records are immutable** — constructing a new `Order` with the new status. **Why rebuild every field?** — records can't mutate; you have to reconstruct. The `withStatus` pattern would be cleaner (`current.withStatus(CONFIRMED)`) but not implemented |
| `current.id(), current.customerRef(), OrderStatus.CONFIRMED,` | Fields (id, ref, new status) | — |
| `current.totalAmountMinor(), current.currency(), current.idempotencyKey(),` | More fields | — |
| `current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),` | More fields | — |
| `current.createdAt(), now, current.version() + 1, current.lines());` | **createdAt preserved, updatedAt=`now`, version bumped** | **`current.version() + 1`** — optimistic lock version bump |
| `OutboxEvent event = eventFactory.orderConfirmed(confirmed, paymentId);` | **Build outbox event** | Passes `paymentId` for the event payload (consumers know which payment). Contract per Slice 19 |
| `orderRepository.updateConfirmation(confirmed, event);` | **Persist order + outbox in one call** | **The repository method does TWO SQL writes**: `UPDATE orders SET status=CONFIRMED ...` + `INSERT INTO outbox ...`. **Same transaction** — both succeed or both fail |
| `result = confirmed;` | Set result | — |
| `} else if (current.status() != OrderStatus.CONFIRMED) {` | **Already-confirmed is OK; other states are errors** | If the order is already CONFIRMED (replay), it falls through — no error. If CANCELLED, FAILED, or other → error |
| `throw new CheckoutConflictException("ORDER_STATE_CONFLICT", "CONFIRM",` | Throw | **`reasonCode=ORDER_STATE_CONFLICT`**, `failedStep=CONFIRM` — a business failure |
| `"Order " + orderId + " cannot be confirmed from state " + current.status());` | Message includes current state | — |
| `}` | End if/else | — |
| `if (saga.status() != CheckoutSagaStatus.COMPLETED) {` | **Only save if not already COMPLETED** | Avoid version-bump on replays |
| `save(saga, CheckoutSagaStatus.COMPLETED, saga.reservationId(), paymentId,` | Save | — |
| `null, null, null);` | Clear failure fields | — |
| `}` | End if | — |
| `return result;` | Return the Order (either the new CONFIRMED or the existing one) | — |
| `}` | End method | — |

**The atomicity story:**
```
START TRANSACTION
  1. SELECT * FROM orders WHERE id = ? FOR UPDATE        (lock)
  2. UPDATE orders SET status='CONFIRMED', version=... WHERE id=? AND version=?
  3. INSERT INTO outbox (orders.order.confirmed.v1, ...)
  4. UPDATE checkout_sagas SET status='COMPLETED', version=...
COMMIT  (or ROLLBACK if any step failed)
```

If step 3 fails (e.g., outbox table doesn't exist), step 2 is rolled back — the order stays PENDING_PAYMENT. **This is the contract: "the order transitions with the event, or not at all."**

#### `failCompensated`, `failCompensating`, `failWithoutReservation`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Transactional` | Atomic | — |
| `public Order failCompensated(` | Failure: cleanup **succeeded** | — |
| `String orderId, String reasonCode, String failedStep, String error) {` | Args | — |
| `return failInternal(orderId, CheckoutSagaStatus.COMPENSATED, reasonCode, failedStep, error);` | Delegate to `failInternal` | **`COMPENSATED`** — a terminal state for "we undid everything" |
| `}` | — | — |
| `@Transactional` | — | — |
| `public Order failCompensating(` | Failure: cleanup **failed** (recovery pending) | — |
| `String orderId, String reasonCode, String failedStep, String error) {` | Args | — |
| `return failInternal(orderId, CheckoutSagaStatus.COMPENSATING, reasonCode, failedStep, error);` | `COMPENSATING` | **Not terminal** — Slice 29's recovery endpoint will complete it later |
| `}` | — | — |
| `@Transactional` | — | — |
| `public Order failWithoutReservation(` | Failure: **nothing to compensate** (failed at step 1) | — |
| `String orderId, String reasonCode, String failedStep, String error) {` | — | — |
| `return failInternal(orderId, CheckoutSagaStatus.FAILED, reasonCode, failedStep, error);` | **`FAILED`** | The three `fail*` methods differ only in the saga status they set |
| `}` | — | — |

**Why three separate methods instead of one with an enum param?** **Naming** — the caller reads `state.failCompensated(...)` vs `state.failCompensating(...)` vs `state.failWithoutReservation(...)` — each name tells you the *scenario* (not just the state). Also, the `@Transactional` annotation is on each method individually (Spring's `@Transactional` on private methods is not honored — the public wrappers ensure transactionality applies correctly).

**Honest note:** all three methods are 1-line delegates to `failInternal`, which does the real work. **Could be simplified** by making `failInternal` public and having callers pass the status. But the current structure makes the *intent* readable at the call site. **Trade-off:** more methods, less code per method. Fine either way.

#### `failInternal()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private Order failInternal(` | Shared failure path | **`private`** — transactionality is on the public wrappers (not this) |
| `String orderId, CheckoutSagaStatus targetSagaStatus,` | Order + target state | — |
| `String reasonCode, String failedStep, String error) {` | Failure details | — |
| `CheckoutSaga saga = require(orderId);` | Load saga | — |
| `Instant now = clock.instant();` | Current time | — |
| `Order current = orderRepository.findByIdForUpdate(orderId)` | **Lock the order** | Same row-lock strategy as `completeConfirmed` |
| `.orElseThrow(() -> new IllegalStateException("Order not found during saga failure " + orderId));` | Throw if missing | — |
| `Order result = current;` | Default | — |
| `if (current.status() == OrderStatus.PENDING_PAYMENT) {` | **Only transition if still pending** | — |
| `Order failed = new Order(` | Build new Order | — |
| `current.id(), current.customerRef(), OrderStatus.FAILED,` | New status FAILED | — |
| `current.totalAmountMinor(), current.currency(), current.idempotencyKey(),` | Preserve | — |
| `current.requestHash(), current.correlationId(), current.cancelIdempotencyKey(),` | Preserve | — |
| `current.createdAt(), now, current.version() + 1, current.lines());` | Timestamps + version | — |
| `OutboxEvent event = eventFactory.orderFailed(failed, reasonCode, failedStep);` | **Build failed outbox** | Includes `reasonCode` + `failedStep` in payload — consumers see *why* it failed |
| `orderRepository.updateFailure(failed, event);` | Persist order + outbox atomically | — |
| `result = failed;` | — | — |
| `} else if (current.status() != OrderStatus.FAILED && current.status() != OrderStatus.CANCELLED) {` | **Already-failed is OK** | If already FAILED (replay) or CANCELLED (shouldn't happen in saga context but defensive), skip transition |
| `throw new CheckoutConflictException("ORDER_STATE_CONFLICT", failedStep,` | If order is in a weird state (e.g., CONFIRMED) | — |
| `"Order " + orderId + " cannot be failed from state " + current.status());` | Message | — |
| `}` | End if/else | — |
| `save(saga, targetSagaStatus, saga.reservationId(), saga.paymentId(),` | **Always save saga state** | Note: even if the order didn't transition (already FAILED), the saga still gets updated to the target state. **This ensures the saga and order stay in sync** |
| `reasonCode, failedStep, truncate(error));` | Failure fields | **`truncate(error)`** — clips to 1000 chars (DB column size) |
| `return result;` | Return order | — |
| `}` | End method | — |

**The `result` variable pattern:** initialized to `current`, then replaced if the order transitions. The caller gets back whichever order state is now in the DB. **Why return the Order at all?** So the orchestrator/controller can return the *current* state to the client. But on failure, the client gets a **409 error**, not the Order — so the return value here is technically discarded by the orchestrator. **Honest note:** the return value is used in `completeConfirmed` (which returns the confirmed Order for the 201 response) but is *not* used in `failInternal`'s callers (which throw `CheckoutConflictException`). So `failInternal`'s return value is *dead* — could be `void`. Minor API inconsistency.

#### `require()` and `save()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private CheckoutSaga require(String orderId) {` | Load or throw | — |
| `return sagaRepository.find(orderId)` | Fetch | — |
| `.orElseThrow(() -> new IllegalStateException("Checkout saga not found for " + orderId));` | Throw if missing | **`IllegalStateException`** — programming/consistency error. In normal flow, the orchestrator always calls `begin()` first, so this should never fire |
| `}` | — | — |
| `private CheckoutSaga save(` | **Save a transition** | — |
| `CheckoutSaga saga,` | Current | — |
| `CheckoutSagaStatus status,` | New status | — |
| `String reservationId,` | New reservationId | — |
| `String paymentId,` | New paymentId | — |
| `String failureReason,` | New failureReason | — |
| `String failedStep,` | New failedStep | — |
| `String lastError) {` | New lastError | — |
| `CheckoutSaga updated = new CheckoutSaga(` | **Build new record** | Every field explicitly passed — the caller chose what to keep and what to change |
| `saga.orderId(), status, reservationId, paymentId, failureReason, failedStep,` | First fields | — |
| `lastError, saga.createdAt(), clock.instant(), saga.version() + 1);` | **createdAt preserved; updatedAt=now; version bumped** | The **version is bumped** — this is the optimistic-lock update |
| `sagaRepository.update(updated, saga.version());` | **UPDATE with WHERE version = old** | The repository checks the DB row still has `saga.version()` (the old value). If yes, succeeds; if no (concurrent update), throws `IllegalStateException` |
| `return updated;` | Return new snapshot | Callers use the returned saga for subsequent operations |
| `}` | — | — |

**The `save()` pattern** — "I always pass all fields explicitly, even the ones I'm not changing". **Why?** Because `CheckoutSaga` is immutable — you have to reconstruct. Explicit = no accidental field loss. **Trade-off:** verbose, but clear.

#### `truncate()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private static String truncate(String value) {` | Clip to 1000 chars | **`static`** — no `this` needed |
| `if (value == null) {` | Null → null | — |
| `return null;` | — | — |
| `}` | — | — |
| `return value.length() <= 1000 ? value : value.substring(0, 1000);` | Clip | **`1000`** — matches `last_error VARCHAR(1000)` in the DB schema (File 28.5). **Without truncation**, a long error message (e.g., a full stack trace) would cause the INSERT/UPDATE to fail with `value too long for type character varying(1000)` — **a silent poison pill** that would fail the transaction |
| `}` | — | — |

### 🔑 The transaction boundaries (visualized)

```
┌─────────────────────────────────────────────────────────────┐
│ @Transactional begin(orderId)                                │
│   1. INSERT checkout_sagas (ON CONFLICT DO NOTHING)          │
│   2. SELECT checkout_sagas WHERE order_id = ?               │
│ COMMIT (or ROLLBACK if find returns empty → ISE)             │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ @Transactional completeConfirmed(orderId, paymentId)         │
│   1. SELECT * FROM checkout_sagas WHERE order_id = ?        │
│   2. SELECT * FROM orders WHERE id = ? FOR UPDATE  ← lock   │
│   3. IF order.status == PENDING_PAYMENT:                     │
│        a. UPDATE orders SET status='CONFIRMED', version+=1  │
│        b. INSERT INTO outbox (confirmed event)              │
│   4. UPDATE checkout_sagas SET status='COMPLETED', version+=1│
│ COMMIT                                                       │
└─────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────┐
│ @Transactional fail* (one of three wrappers)                 │
│   1. SELECT * FROM checkout_sagas                           │
│   2. SELECT * FROM orders FOR UPDATE                         │
│   3. IF order.status == PENDING_PAYMENT:                     │
│        a. UPDATE orders SET status='FAILED'                 │
│        b. INSERT INTO outbox (failed event)                 │
│   4. UPDATE checkout_sagas SET status=<target>,             │
│      failure_reason, failed_step, last_error (≤1000), version│
│ COMMIT                                                       │
└─────────────────────────────────────────────────────────────┘
```

**Key takeaway:** the `orders` update and `outbox` insert always happen **together** in one transaction. The `checkout_sagas` update happens in the **same** transaction (because it's in the same `@Transactional` method). So all three writes are atomic.

### ⚠️ Honest gaps / subtle risks

1. **`@Transactional` without explicit `rollbackFor`** — Spring's `@Transactional` only rolls back on `RuntimeException` and `Error` by default, NOT on checked exceptions. Since all exceptions thrown here are `RuntimeException` (`IllegalStateException`, `CheckoutConflictException`), rollback works. **But** if someone adds a `@Transactional(rollbackFor = Exception.class)` future method that throws checked exceptions, rollback would be inconsistent. Minor.
2. **`failInternal` returns `Order` but callers never use it** — the three `fail*` wrappers return `Order`, but the orchestrator's `compensateAndThrow` does `state.failCompensated(...)` (result discarded) and then `throw new CheckoutConflictException(...)`. **Dead return value.** A future cleanup might make `fail*` `void`. Not a bug, just noise.
3. **`markInventoryReserved` and `markPaymentAuthorized` don't take `Instant`** — they use `clock.instant()` internally. **Why not?** Because the orchestrator doesn't have a relevant timestamp from the downstream call (the inventory service returns its own timestamp but we don't pass it through). **Trade-off:** the saga's `updatedAt` reflects "when our code recorded it", not "when the downstream action happened". Fine for audit, but a subtle semantic.
4. **No `completeConfirmed` transaction callback** — after `completeConfirmed` returns, the orchestrator might want to publish events or notify. It doesn't (Kafka is async via the outbox relay). If a caller wanted "after commit" hooks, they'd need `@TransactionalEventListener` or similar. Not used.
5. **`completeConfirmed`'s `else if` throws if order is `CANCELLED`** — but what if the user cancelled the order *while* the saga was mid-flight? This could happen in a real system. **The code treats it as an error (throw)** — but arguably, a cancellation during checkout could legitimately race with confirmation. **The current logic fails the confirm** — the orchestrator's `completeConfirmed` throws `CheckoutConflictException`, which propagates up... actually wait, **`completeConfirmed` doesn't wrap the error in try/catch in the orchestrator**. Looking at the orchestrator (File 28.17), the commit step is:
   ```java
   try {
       client.commitReservation(reservationId, order.id(), order.correlationId());
   } catch (CheckoutDependencyException ex) {
       compensateAndThrow(...);
   }
   Order confirmed = state.completeConfirmed(order.id(), paymentId);
   ```
   **`state.completeConfirmed` is NOT wrapped in try/catch** — so if it throws `CheckoutConflictException("ORDER_STATE_CONFLICT")`, it propagates. **Which is correct** (the user's order was cancelled; the confirm should fail). **But** the saga state might be left in `PAYMENT_AUTHORIZED` (not `COMPLETED`) while the reservation is `COMMITTED` — **a mismatch**. **Honest gap:** no compensation happens in this path. If a customer cancels *just* as the saga confirms, you might have a COMMITTED reservation + PAYMENT_AUTHORIZED saga + CANCELLED order. **Slice 29's recovery endpoint would fix this.** **Not handled in this slice.**
6. **`findByIdForUpdate` — is it defined?** Looking at File 28.21 (`OrderRepository`), yes — `Optional<Order> findByIdForUpdate(String orderId)`. It presumably does `SELECT ... FROM orders WHERE id = ? FOR UPDATE`. **The row lock requires a transaction** — which is why `completeConfirmed`/`failInternal` have `@Transactional`.
7. **`begin` reads the row back after insert** — could just construct the record. But `find` is more honest (confirms persistence). **Trade-off:** extra SELECT per begin. Negligible.
8. **`Clock` — is it a bean?** Yes (implied by constructor injection). **Where is it defined?** Not in this slice's files — presumably in the main `OrderApplication` or a `@Configuration` class from Slice 20-25. **Honest note:** I cannot verify the bean is defined; the code assumes it is. If missing, startup fails with "no bean of type Clock".
9. **`truncate` is `private static`** — but `last_error` may not be the only field needing truncation. `failure_reason VARCHAR(128)` and `failed_step VARCHAR(64)` are also limited. **The code does not truncate those** — a long reason code (say, 200 chars) would cause a DB error. **In practice**, the reason codes are short (`PROVIDER_DECLINED`, `INSUFFICIENT_STOCK`), so this never fires. **Defensive gap** — a `truncate128` / `truncate64` would be more complete.
10. **`begin` uses `insertIfAbsent` which needs the order to exist** — the FK constraint `order_id REFERENCES orders(id)` means the order row must exist first. **The orchestrator's flow is:** `orderService.createOrder` (persists order + placed event) → then `checkoutSagaOrchestrator.orchestrateIfEnabled` (calls `begin`). **Correct ordering** — verified in File 28.18 (`OrderController`). **Honest note:** if someone calls `stateService.begin("ord_xxx")` directly without an order row, the FK constraint fails. Not a bug — a design invariant.

---

## File 28.17 — `CheckoutSagaOrchestrator.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.saga;

import com.example.ecommerce.order.domain.Order;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

@Service
public class CheckoutSagaOrchestrator {
    private static final Logger log = LoggerFactory.getLogger(CheckoutSagaOrchestrator.class);

    private final CheckoutSagaProperties properties;
    private final CheckoutSagaStateService state;
    private final InventoryPaymentClient client;

    public CheckoutSagaOrchestrator(
            CheckoutSagaProperties properties,
            CheckoutSagaStateService state,
            InventoryPaymentClient client) {
        this.properties = properties;
        this.state = state;
        this.client = client;
    }

    public Order orchestrateIfEnabled(Order order) {
        if (!properties.isEnabled()) {
            return order;
        }
        return orchestrate(order);
    }

    public Order orchestrate(Order order) {
        // Saga state is persisted before any remote call so a crash always leaves a recoverable record.
        CheckoutSaga saga = state.begin(order.id());
        if (saga.status() == CheckoutSagaStatus.COMPLETED) {
            return order;
        }
        if (saga.status() == CheckoutSagaStatus.COMPENSATED || saga.status() == CheckoutSagaStatus.FAILED) {
            throw new CheckoutConflictException(
                    saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),
                    saga.failedStep() == null ? "CHECKOUT" : saga.failedStep(),
                    "Checkout already failed for order " + order.id() + " with reason " + saga.failureReason());
        }
        if (saga.status() == CheckoutSagaStatus.COMPENSATING) {
            boolean cleaned = cleanup(order, saga.reservationId(), saga.paymentId());
            if (cleaned) {
                state.failCompensated(order.id(),
                        saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),
                        saga.failedStep() == null ? "RECOVERY" : saga.failedStep(), saga.lastError());
            }
            throw new CheckoutConflictException(
                    saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),
                    saga.failedStep() == null ? "RECOVERY" : saga.failedStep(),
                    "Checkout compensation requires recovery for order " + order.id());
        }

        String reservationId = saga.reservationId();
        if (reservationId == null) {
            try {
                InventoryPaymentClient.Reservation reservation = client.reserveInventory(order);
                reservationId = reservation.reservationId();
                saga = state.markInventoryReserved(order.id(), reservationId);
            } catch (CheckoutDependencyException ex) {
                log.warn("Checkout inventory reservation failed order={} reason={}", order.id(), ex.reasonCode());
                state.failWithoutReservation(order.id(), ex.reasonCode(), "INVENTORY", ex.getMessage());
                throw new CheckoutConflictException(ex.reasonCode(), "INVENTORY",
                        "Checkout failed at INVENTORY (" + ex.reasonCode() + ")", ex);
            }
        }

        String paymentId = saga.paymentId();
        if (paymentId == null) {
            try {
                InventoryPaymentClient.Payment payment = client.authorizePayment(order);
                if (!"CAPTURED".equals(payment.status()) && !"AUTHORIZED".equals(payment.status())) {
                    String reason = payment.failureReason().isBlank()
                            ? "PAYMENT_FAILED" : payment.failureReason();
                    // A declined payment has no captured funds to refund; only release the held stock.
                    compensateAndThrow(order, reason, "PAYMENT", reservationId, null,
                            "Payment status " + payment.status());
                }
                paymentId = payment.paymentId();
                saga = state.markPaymentAuthorized(order.id(), paymentId);
            } catch (CheckoutDependencyException ex) {
                log.warn("Checkout payment call failed order={} reason={}", order.id(), ex.reasonCode());
                compensateAndThrow(order, ex.reasonCode(), "PAYMENT", reservationId, null, ex.getMessage());
            }
        }

        try {
            client.commitReservation(reservationId, order.id(), order.correlationId());
        } catch (CheckoutDependencyException ex) {
            log.warn("Checkout inventory commit failed order={} reason={}", order.id(), ex.reasonCode());
            compensateAndThrow(order, ex.reasonCode(), "INVENTORY_COMMIT",
                    reservationId, paymentId, ex.getMessage());
        }

        Order confirmed = state.completeConfirmed(order.id(), paymentId);
        log.info("Checkout saga completed order={} reservation={} payment={}",
                order.id(), reservationId, paymentId);
        return confirmed;
    }

    private void compensateAndThrow(
            Order order,
            String reasonCode,
            String failedStep,
            String reservationId,
            String paymentToRefund,
            String error) {
        boolean cleaned = true;
        String cleanupError = null;
        if (paymentToRefund != null) {
            try {
                client.refundPayment(paymentToRefund, order, "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                cleaned = false;
                cleanupError = "refund failed: " + ex.getMessage();
            }
        }
        if (reservationId != null) {
            try {
                client.releaseReservation(reservationId, order.id(), order.correlationId(), "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                cleaned = false;
                cleanupError = (cleanupError == null ? "" : cleanupError + "; ")
                        + "release failed: " + ex.getMessage();
            }
        }
        String recordedError = cleanupError == null ? error : cleanupError;
        if (cleaned) {
            state.failCompensated(order.id(), reasonCode, failedStep, recordedError);
        } else {
            // Keep COMPENSATING for the controlled recovery/compensation endpoint in the next slice.
            state.failCompensating(order.id(), reasonCode, failedStep, recordedError);
        }
        throw new CheckoutConflictException(reasonCode, failedStep,
                "Checkout failed at " + failedStep + " (" + reasonCode + ")");
    }

    private boolean cleanup(Order order, String reservationId, String paymentId) {
        boolean cleaned = true;
        if (paymentId != null) {
            try {
                client.refundPayment(paymentId, order, "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                cleaned = false;
            }
        }
        if (reservationId != null) {
            try {
                client.releaseReservation(reservationId, order.id(), order.correlationId(), "SAGA_COMPENSATION");
            } catch (RuntimeException ex) {
                cleaned = false;
            }
        }
        return cleaned;
    }
}
```

### 🧒 Plain-English "what this file is"

**This is the brain of the entire slice.** Everything else (repository, client, token provider, circuit breaker, state service, exceptions) exists to serve *this* class.

The orchestrator's job is a **single method `orchestrate(Order)`** that executes the entire checkout saga:

```
begin → (check terminal states) → reserve → pay → commit → confirm
                 ↓ on failure
              compensate → throw
```

**Key insight:** this is the **only** class in the slice that knows the *order* of operations. If you're looking at a debugger and want to know "what happens next in a checkout?", this is the file.

### 🎭 Story to remember

**Story: "The Trip Planner's Rulebook"**
The Planner (`CheckoutSagaOrchestrator`) has a laminated rulebook. When a customer walks in (HTTP POST /v1/orders), the Planner reads the rulebook top to bottom:

**Rule 1 — Check the notebook.**
"Open `checkout_sagas` for this order. If it's already `COMPLETED`, the customer is asking about a done deal — hand them the receipt and move on. If it's `COMPENSATED` or `FAILED`, the customer is asking about a *failed* deal — tell them it failed (409) and which step. If it's `COMPENSATING`, the previous cleanup is stuck — try to finish it now; if that works, tell them it's `COMPENSATED`; regardless, tell them (409)."

**Rule 2 — Reserve the restaurant.**
"If we don't have a reservation yet, call the Restaurant (`inventory`). If the restaurant says 'no stock' (4xx), note the failure, mark order as `FAILED`, throw 409. If the phone is busy (5xx or timeout), retry up to 3 times (the Client handles that). If all 3 fail, note the failure, mark order as `FAILED`, throw 409."

**Rule 3 — Pay the taxi.**
"If we don't have a payment yet, call the Taxi Company (`payment`). If the taxi says 'declined', **compensate**: cancel the restaurant reservation, mark saga as `COMPENSATED`, throw 409 with reason `PROVIDER_DECLINED`. If the taxi call itself failed (5xx exhausted), **compensate**: same as above but reason is the network error. If the taxi succeeded, record the payment id, mark saga as `PAYMENT_AUTHORIZED`."

**Rule 4 — Confirm the restaurant.**
"If the restaurant has held the table, call it to 'really confirm'. If that call fails, **compensate**: refund the taxi AND release the restaurant reservation, mark saga as `COMPENSATED`, throw 409."

**Rule 5 — Stamp the receipt.**
"If everything worked, call `completeConfirmed`: the order flips to `CONFIRMED` and the confirmed-event fires atomically. Return the confirmed order (HTTP 201)."

**The compensation subroutine (`compensateAndThrow`):**
"Before throwing the 409, try to undo what you did. First refund (if paid), then release (if reserved). **If cleanup itself fails** (network error, refund rejected, etc.), mark saga as `COMPENSATING` instead of `COMPENSATED` — a **cry for help** for the recovery endpoint (Slice 29) to finish later."

### Line-by-line annotations

#### Package, imports, class

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.saga;` | Package | — |
| `import com.example.ecommerce.order.domain.Order;` | Order domain | — |
| `import org.slf4j.Logger;` | Log interface | — |
| `import org.slf4j.LoggerFactory;` | Log factory | **SLF4J** — the standard Java logging facade. Actual backend (Logback, Log4j2) configured elsewhere |
| `import org.springframework.stereotype.Service;` | `@Service` | — |
| `@Service` | Spring bean | Marks as business-logic service |
| `public class CheckoutSagaOrchestrator {` | Class | — |
| `private static final Logger log = LoggerFactory.getLogger(CheckoutSagaOrchestrator.class);` | Logger | **Standard pattern** — one static logger per class |
| `private final CheckoutSagaProperties properties;` | Config | For `enabled` flag |
| `private final CheckoutSagaStateService state;` | State service | — |
| `private final InventoryPaymentClient client;` | HTTP client | — |
| `public CheckoutSagaOrchestrator(` | Constructor | — |
| `CheckoutSagaProperties properties,` | — | — |
| `CheckoutSagaStateService state,` | — | — |
| `InventoryPaymentClient client) {` | — | — |
| `this.properties = properties;` | Store | — |
| `this.state = state;` | Store | — |
| `this.client = client;` | Store | — |
| `}` | End constructor | — |

**Notably absent:** no `OrderRepository`, no `OrderEventFactory`, no `Clock` — the orchestrator delegates all DB work to `state` (the state service). **Correct layering**: orchestrator = sequencing; state service = DB transactions.

#### `orchestrateIfEnabled()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public Order orchestrateIfEnabled(Order order) {` | Gate: run only if enabled | — |
| `if (!properties.isEnabled()) {` | **Feature flag check** | — |
| `return order;` | **Short-circuit** | **Returns the Order as-is** — still `PENDING_PAYMENT`. This is what `OrderServiceIntegrationTests` relies on (with `enabled=false`) — the old persistence tests don't want to try to call downstreams |
| `}` | — | — |
| `return orchestrate(order);` | Run the saga | — |
| `}` | — | — |

**Critical detail:** When `enabled=false`, the method returns the Order *without* running the saga. **The order stays `PENDING_PAYMENT` forever** — the API would return 201 with `status: PENDING_PAYMENT`. **For tests, this is fine.** For production, this would be a bug — **the comment in `CheckoutSagaProperties` warns "never disable in deployed checkout"**. The feature flag is a test-only escape hatch.

#### `orchestrate()` — the main brain

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public Order orchestrate(Order order) {` | Run the saga | — |
| `// Saga state is persisted before any remote call so a crash always leaves a recoverable record.` | Comment | **Design rationale** — this is *why* we `begin()` first. Without this comment, a reader might move `begin()` after the first call to "save time" — introducing a crash window |
| `CheckoutSaga saga = state.begin(order.id());` | **Ensure saga row exists** | On first call: inserts row. On replay: returns existing. **If crash happens before this**, nothing was done — safe |
| `if (saga.status() == CheckoutSagaStatus.COMPLETED) {` | **Terminal-success replay** | If a replayed POST arrives after the saga completed... |
| `return order;` | ...return the order as-is | **Honest note:** returns the *passed-in* `order` (which is `PENDING_PAYMENT` from `createOrder`'s perspective) — NOT the DB's `CONFIRMED` order. **This is a subtle bug.** Look: if a client re-POSTs with the same Idempotency-Key after a successful checkout, `OrderService.createOrder` returns the *existing* order (via idempotency lookup) — and if it was CONFIRMED, the `order` parameter here is CONFIRMED. So it works. **But** if `createOrder` returned `PENDING_PAYMENT` (the state at creation time) and the saga later confirmed it in a previous request, the replay could see a stale PENDING_PAYMENT. **Let me re-read `OrderService`** — not visible in this slice's files. **Assumption:** `createOrder` returns the *current* order state (re-read from DB) on idempotent replay. If so, this is fine. **If not**, this is a bug. **Flagged as needing verification of `OrderService.createOrder`'s replay behavior — not in this slice's files** |
| `}` | End if | — |
| `if (saga.status() == CheckoutSagaStatus.COMPENSATED \|\| saga.status() == CheckoutSagaStatus.FAILED) {` | **Terminal-failure replay** | If the saga already failed... |
| `throw new CheckoutConflictException(` | ...throw 409 | — |
| `saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),` | **`reasonCode`** — from saga or fallback | — |
| `saga.failedStep() == null ? "CHECKOUT" : saga.failedStep(),` | **`failedStep`** — from saga or fallback `"CHECKOUT"` | — |
| `"Checkout already failed for order " + order.id() + " with reason " + saga.failureReason());` | Message | — |
| `}` | End if | — |
| `if (saga.status() == CheckoutSagaStatus.COMPENSATING) {` | **Stuck-compensation replay** | A previous attempt failed during cleanup — the saga is stuck in `COMPENSATING` |
| `boolean cleaned = cleanup(order, saga.reservationId(), saga.paymentId());` | **Attempt cleanup now** | Calls the same refund+release as `compensateAndThrow` |
| `if (cleaned) {` | Cleanup succeeded this time | — |
| `state.failCompensated(order.id(),` | **Move to `COMPENSATED`** | — |
| `saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),` | — | — |
| `saga.failedStep() == null ? "RECOVERY" : saga.failedStep(),` | **`failedStep="RECOVERY"`** fallback | Since we're recovering, the failed step is now "RECOVERY" (if not recorded previously) |
| `saga.lastError());` | Preserve previous error | — |
| `}` | End if | — |
| `throw new CheckoutConflictException(` | **Always throw 409 regardless** | Even if cleanup succeeded, the order is still FAILED — the client gets 409. **Correct** — the "recovery" happened for our DB consistency, not for the user's request |
| `saga.failureReason() == null ? "CHECKOUT_FAILED" : saga.failureReason(),` | — | — |
| `saga.failedStep() == null ? "RECOVERY" : saga.failedStep(),` | — | — |
| `"Checkout compensation requires recovery for order " + order.id());` | Message says "requires recovery" | **Honest note:** the message says "requires recovery" even when `cleaned=true` (just succeeded). **Cosmetic inconsistency** — the message is slightly inaccurate after successful cleanup |
| `}` | End if | — |
| `String reservationId = saga.reservationId();` | **Load current reservation id** (could be null) | — |
| `if (reservationId == null) {` | **Reserve only if not already done** | If we're continuing a partially-progressed saga (e.g., crash after reserve), skip this step |
| `try {` | Try | — |
| `InventoryPaymentClient.Reservation reservation = client.reserveInventory(order);` | **Reserve inventory** | Calls out to inventory service |
| `reservationId = reservation.reservationId();` | Capture ID | — |
| `saga = state.markInventoryReserved(order.id(), reservationId);` | **Persist INVENTORY_RESERVED** | After this, a crash will replay from this point forward (skip reserve) |
| `} catch (CheckoutDependencyException ex) {` | Catch dependency failure | — |
| `log.warn("Checkout inventory reservation failed order={} reason={}", order.id(), ex.reasonCode());` | **WARN log** | **Not ERROR** — business outcome (out of stock), not a system fault. WARN is right |
| `state.failWithoutReservation(order.id(), ex.reasonCode(), "INVENTORY", ex.getMessage());` | **Mark saga `FAILED`** | Note: `failWithoutReservation` → `FAILED` status (not `COMPENSATED`) — because we haven't done anything to undo |
| `throw new CheckoutConflictException(ex.reasonCode(), "INVENTORY",` | **Throw 409** | — |
| `"Checkout failed at INVENTORY (" + ex.reasonCode() + ")", ex);` | Message + cause | Cause preserved for stack traces |
| `}` | End catch | — |
| `}` | End if | — |
| `String paymentId = saga.paymentId();` | **Load current payment id** | — |
| `if (paymentId == null) {` | **Pay only if not already done** | — |
| `try {` | Try | — |
| `InventoryPaymentClient.Payment payment = client.authorizePayment(order);` | **Authorize+capture payment** | — |
| `if (!"CAPTURED".equals(payment.status()) && !"AUTHORIZED".equals(payment.status())) {` | **Not success?** | If status is anything else (e.g., `FAILED`) — the payment service returned 200 but status is a failure state |
| `String reason = payment.failureReason().isBlank()` | **Failure reason** | From payment response |
| `? "PAYMENT_FAILED" : payment.failureReason();` | Fallback if blank | — |
| `// A declined payment has no captured funds to refund; only release the held stock.` | **Comment — critical business rule** | **Explains why `paymentToRefund=null`** — because a declined payment was never captured, so there's nothing to refund. Only the inventory reservation needs releasing. **This comment documents a subtle correctness point** — readers might think "just call compensateAndThrow with everything" and accidentally try to refund a non-existent payment |
| `compensateAndThrow(order, reason, "PAYMENT", reservationId, null,` | **Compensate with `null` refund** | `paymentToRefund=null` — no refund call |
| `"Payment status " + payment.status());` | Error message | — |
| `}` | End if | — |
| `paymentId = payment.paymentId();` | Capture paymentId | — |
| `saga = state.markPaymentAuthorized(order.id(), paymentId);` | **Persist PAYMENT_AUTHORIZED** | — |
| `} catch (CheckoutDependencyException ex) {` | Catch dependency failure | **What if the payment service 5xx'd (retries exhausted)?** — this catch handles it. **What if `markPaymentAuthorized` threw `IllegalStateException` (optimistic lock)?** — NOT caught here, propagates. **Honest gap**: a concurrent-update exception wouldn't trigger compensation — it'd bubble to 500 |
| `log.warn("Checkout payment call failed order={} reason={}", order.id(), ex.reasonCode());` | WARN | — |
| `compensateAndThrow(order, ex.reasonCode(), "PAYMENT", reservationId, null, ex.getMessage());` | **Compensate + throw** | `paymentToRefund=null` — the payment call failed, so no payment was created |
| `}` | End catch | — |
| `}` | End if | — |
| `try {` | Try | — |
| `client.commitReservation(reservationId, order.id(), order.correlationId());` | **Commit the reservation** | Converts HELD → COMMITTED |
| `} catch (CheckoutDependencyException ex) {` | Catch dependency failure | — |
| `log.warn("Checkout inventory commit failed order={} reason={}", order.id(), ex.reasonCode());` | WARN | — |
| `compensateAndThrow(order, ex.reasonCode(), "INVENTORY_COMMIT",` | **Compensate** | Note `failedStep="INVENTORY_COMMIT"` (different from `"INVENTORY"` which is reserve-time) |
| `reservationId, paymentId, ex.getMessage());` | **`paymentId` — refund!** | Now we HAVE captured money (the payment succeeded before commit failed) — so we refund it AND release the reservation |
| `}` | End catch | — |
| `Order confirmed = state.completeConfirmed(order.id(), paymentId);` | **Final confirmation** | Atomically updates order+outbox+saga |
| `log.info("Checkout saga completed order={} reservation={} payment={}",` | **INFO log** | Successful completion is INFO (not WARN) |
| `order.id(), reservationId, paymentId);` | — | — |
| `return confirmed;` | Return the confirmed order | — |
| `}` | End method | — |

**The failure path is trivially derived:** every `catch` block either:
1. **Calls `state.failWithoutReservation(...)`** — for inventory failures (nothing to undo).
2. **Calls `compensateAndThrow(...)`** — for payment or commit failures (undo what's been done).

**The `compensateAndThrow` calls differ by `paymentToRefund`:**
- Payment declined: `paymentToRefund=null` (no captured money)
- Payment network error: `paymentToRefund=null` (payment call failed → nothing captured)
- Commit fails: `paymentToRefund=paymentId` (money was captured — refund it)

**This is the crucial correctness detail** — a naive implementation might always try to refund, causing "refund of non-existent payment" errors. The `null` vs `paymentId` distinction prevents that.

#### `compensateAndThrow()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private void compensateAndThrow(` | Compensate + throw 409 | — |
| `Order order,` | Order | — |
| `String reasonCode,` | Failure reason | — |
| `String failedStep,` | Failure step | — |
| `String reservationId,` | Reservation to release (nullable) | — |
| `String paymentToRefund,` | Payment to refund (nullable) | — |
| `String error) {` | Original error message | — |
| `boolean cleaned = true;` | Track cleanup success | — |
| `String cleanupError = null;` | Track cleanup failure detail | — |
| `if (paymentToRefund != null) {` | **Refund if applicable** | Only if money was captured |
| `try {` | Try | — |
| `client.refundPayment(paymentToRefund, order, "SAGA_COMPENSATION");` | **Refund** | `"SAGA_COMPENSATION"` reason code — passed to payment-service for audit |
| `} catch (RuntimeException ex) {` | Catch ANY runtime error | **Catches `CheckoutDependencyException` AND `IllegalStateException` AND any other runtime** — defensive. We must *never* let a cleanup exception escape (would leave the saga in an inconsistent state) |
| `cleaned = false;` | Mark cleanup failed | — |
| `cleanupError = "refund failed: " + ex.getMessage();` | Record detail | — |
| `}` | — | — |
| `}` | End if | — |
| `if (reservationId != null) {` | **Release if applicable** | — |
| `try {` | Try | — |
| `client.releaseReservation(reservationId, order.id(), order.correlationId(), "SAGA_COMPENSATION");` | **Release** | — |
| `} catch (RuntimeException ex) {` | Catch | — |
| `cleaned = false;` | Mark failure | — |
| `cleanupError = (cleanupError == null ? "" : cleanupError + "; ")` | **Append to existing error** | If refund already failed, we don't overwrite — we accumulate: "refund failed: X; release failed: Y" |
| `+ "release failed: " + ex.getMessage();` | — | — |
| `}` | — | — |
| `}` | End if | — |
| `String recordedError = cleanupError == null ? error : cleanupError;` | **Pick error to record** | If cleanup was clean → record original `error`. If cleanup failed → record the *cleanup* error (more actionable for recovery — the original reason is already in `reasonCode`) |
| `if (cleaned) {` | Cleanup succeeded | — |
| `state.failCompensated(order.id(), reasonCode, failedStep, recordedError);` | **Saga → COMPENSATED** | — |
| `} else {` | Cleanup itself failed | — |
| `// Keep COMPENSATING for the controlled recovery/compensation endpoint in the next slice.` | Comment | — |
| `state.failCompensating(order.id(), reasonCode, failedStep, recordedError);` | **Saga → COMPENSATING** | **This is the "cry for help" state** — Slice 29's recovery endpoint will query `WHERE status = 'COMPENSATING'` and retry |
| `}` | — | — |
| `throw new CheckoutConflictException(reasonCode, failedStep,` | **Always throw 409** | Even if cleanup failed, the client gets a 409 — they don't need to know cleanup failed (internal issue). **The saga state tracks it for recovery** |
| `"Checkout failed at " + failedStep + " (" + reasonCode + ")");` | Message | — |
| `}` | End method | — |

**The two possible saga end states after `compensateAndThrow`:**
- `COMPENSATED` — cleanup worked; this is terminal (Slice 29 doesn't touch it)
- `COMPENSATING` — cleanup failed; Slice 29's recovery endpoint will retry cleanup

**Both throw 409 to the client.** The difference is only visible in the saga table.

#### `cleanup()` — the recovery helper

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private boolean cleanup(Order order, String reservationId, String paymentId) {` | Try refund+release for stuck sagas | Called from `orchestrate()` when replaying a `COMPENSATING` saga |
| `boolean cleaned = true;` | Track success | — |
| `if (paymentId != null) {` | Refund if paid | — |
| `try {` | — | — |
| `client.refundPayment(paymentId, order, "SAGA_COMPENSATION");` | — | — |
| `} catch (RuntimeException ex) {` | — | — |
| `cleaned = false;` | — | — |
| `}` | — | — |
| `}` | — | — |
| `if (reservationId != null) {` | Release if reserved | — |
| `try {` | — | — |
| `client.releaseReservation(reservationId, order.id(), order.correlationId(), "SAGA_COMPENSATION");` | — | — |
| `} catch (RuntimeException ex) {` | — | — |
| `cleaned = false;` | — | — |
| `}` | — | — |
| `}` | — | — |
| `return cleaned;` | Return whether full cleanup succeeded | — |
| `}` | End method | — |

**How `cleanup()` differs from `compensateAndThrow()`:**
- `cleanup` **returns a boolean** — no throwing, no state updates
- `compensateAndThrow` **throws** and updates state
- `cleanup` is called from `orchestrate`'s `COMPENSATING` replay path — where we want to try cleanup without throwing *first*, then decide what state to persist
- `compensateAndThrow` is called from the failure paths — where we want to compensate AND throw

**Honest observation:** the two methods have **duplicate logic** (refund + release). A refactor could extract a private `doCleanup(reservationId, paymentId) → (boolean, String errorDetail)` helper. **Why didn't the author do this?** Possibly for clarity — each method's logic is inline and readable. **Trade-off:** duplication vs centralization. **At this scale (2 methods, small logic), duplication is acceptable** — but a maintenance hazard if the cleanup logic grows.

### 🔑 The full orchestration flow (visualized)

```
orchestrate(order)
  │
  ├─ saga = begin(order.id())
  │
  ├─ if COMPLETED: return order           [happy replay]
  ├─ if COMPENSATED/FAILED: throw 409     [failure replay]
  ├─ if COMPENSATING:
  │    cleaned = cleanup(...)
  │    if cleaned: failCompensated(...)
  │    throw 409                           [recovery attempt]
  │
  ├─ if saga.reservationId == null:
  │    try: reserve → markInventoryReserved
  │    catch: failWithoutReservation → throw 409
  │
  ├─ if saga.paymentId == null:
  │    try: authorize → check status:
  │           if not CAPTURED/AUTHORIZED:
  │             compensateAndThrow(reason, "PAYMENT", reservationId, NULL, ...)
  │           markPaymentAuthorized
  │    catch: compensateAndThrow(ex.reasonCode, "PAYMENT", reservationId, NULL, ...)
  │
  ├─ try: commitReservation
  │  catch: compensateAndThrow(ex.reasonCode, "INVENTORY_COMMIT", reservationId, paymentId, ...)
  │
  └─ completeConfirmed → return confirmed
```

### 🔑 Why each line exists (the "why" table)

| Line | Why it's essential |
|---|---|
| `state.begin(order.id())` | Ensures a saga row exists **before** any downstream call — crash safety |
| Terminal-state checks at start | Idempotency — replayed requests don't re-execute steps |
| `COMPENSATING` recovery branch | Auto-retry cleanup on replay — no manual intervention needed for transient cleanup failures |
| `if (reservationId == null)` | Resumability — a saga that crashed after reserve skips reserve on replay |
| `if (paymentId == null)` | Same for payment |
| `log.warn` on failure | **Not ERROR** — business failures aren't system faults. Avoids alert noise |
| `log.info` on completion | Success visible in logs — ops can trace "this order completed at this time" |
| `compensateAndThrow` with `null` paymentToRefund for declines | **Prevents "refund non-existent payment" errors** — critical business rule |
| `compensateAndThrow` with `paymentId` for commit failure | **Refunds captured money** — the payment captured before commit failed |
| `catch (RuntimeException)` in compensation | **Cleanup must NEVER throw** — otherwise the throw from `compensateAndThrow` would mask the original error |
| `cleaned` flag + `COMPENSATING` state | **Recovery tracking** — if cleanup fails, the saga is marked for later recovery |
| `failCompensated` vs `failCompensating` | Distinguish "clean failure" from "need recovery" — Slice 29 queries only `COMPENSATING` |

### ⚠️ Honest gaps / subtle risks

1. **No retry on `completeConfirmed`'s optimistic-lock exception.** If `state.completeConfirmed` throws `IllegalStateException` (version conflict — theoretically possible), it propagates as a 500. **No compensation** for this case — the reservation is COMMITTED, the payment is captured, but the order is not confirmed. **Gap:** slice 29 or a future fix would need to handle this.
2. **`orchestrate`'s `if (saga.status() == COMPLETED) return order;`** — returns the *passed-in* `order`, not a re-read from DB. **Depends on `OrderService.createOrder` returning the current DB state on replay.** If `createOrder` returns a stale `PENDING_PAYMENT`, the replayed response would be `PENDING_PAYMENT` even though the DB has `CONFIRMED`. **Not verified in this slice** — depends on `OrderService.createOrder`'s implementation.
3. **`compensateAndThrow` throws `CheckoutConflictException` with the original `reasonCode`** — but if the original failure was `CIRCUIT_OPEN`, the client gets `reasonCode: CIRCUIT_OPEN` (not a user-friendly reason). **Trade-off:** transparency vs UX. **Argued either way.** Not a bug.
4. **`COMPENSATING` branch's error message says "requires recovery" even after successful cleanup.** Cosmetic — the client can't tell whether the recovery succeeded (still a 409). **Better:** message could say "recovered" vs "requires recovery". Minor.
5. **`log.warn` calls don't include `correlationId`** — the log line has `order.id()`, which is useful for tracing, but `correlationId` would tie the log to the HTTP request more directly. **Missing field for observability.** Not critical — a future slice could add structured logging with MDC (Mapped Diagnostic Context).
6. **No metrics** — no counters for "saga succeeded", "saga failed at inventory", "saga compensated". **Slice 39 (observability) would add this.** Without metrics, you can't alert on failure rate.
7. **`orchestrate` doesn't catch `RuntimeException` from `state.*` calls** — if `markInventoryReserved` throws (optimistic lock conflict), the orchestrator's `try/catch` (which only catches `CheckoutDependencyException`) doesn't catch it. **The `IllegalStateException` propagates as 500.** Not compensated. **Same gap as #1.** In practice, concurrency is low for a single order — but at scale, this would cause failures.
8. **The saga `COMPLETED` → `return order` path is subtly inconsistent.** Look at the code path:
   - `order` is the parameter (from `createOrder`) — status depends on what `createOrder` returned
   - If `createOrder` returns a re-read order, it's `CONFIRMED` — good
   - If `createOrder` returns the construction-time order, it's `PENDING_PAYMENT` — bad, but also never happens because the first request already returned `CONFIRMED`
   - **For a replayed POST** (same idempotency key), the second call goes through `createOrder` → idempotency lookup → returns what? **Not verified.** `OrderService.createOrder` (File not in this slice) determines this.
9. **The `COMPENSATING` branch's call to `cleanup()` may hit the circuit breaker** — if the breaker is open (5 failures during the original attempt), `cleanup` calls `client.refundPayment` which calls `circuitBreaker.beforeCall("payment")` → throws `CIRCUIT_OPEN`. **The `catch (RuntimeException)` in `cleanup()` swallows this** — marks `cleaned=false`. **Result:** the recovery attempt immediately fails because the breaker is still open. **Honest gap:** a proper recovery would need to wait for the breaker to close (or skip the breaker for compensation calls). **Not handled in this slice.**
10. **`compensateAndThrow` doesn't check breaker state before calling refund/release** — same issue. If the failure was a breaker-open (which didn't happen if the failure was `PROVIDER_DECLINED` or `INSUFFICIENT_STOCK` — those are 4xx, no breaker involvement), then refund/release wouldn't be affected. **But for 5xx-exhausted failures**, the breaker just opened — so the immediate compensation call hits an open breaker → cleanup fails → saga goes to `COMPENSATING` → recovery attempts also hit breaker. **This is a real cascading-failure risk.** A more sophisticated design would skip the breaker for compensation or bypass it.
11. **The orchestrator doesn't verify the order's current state before beginning** — it trusts that `createOrder` left the order in `PENDING_PAYMENT`. If somehow the order is already `CONFIRMED` (race condition with another request for the same order), the saga would proceed and `completeConfirmed` would see a `CONFIRMED` order — no-op (returns the order). **The saga row's version would advance without the order changing** — a small inconsistency. **Defensive check would be** `if (order.status() != PENDING_PAYMENT) throw`. Not done.
12. **The `orchestrate` method is not transactional** — the transactions are per-call inside `state`. **Correct design** — a transaction spanning HTTP calls would be catastrophic (long-running locks). **Good separation.**
13. **Order of compensation: refund then release** — refund first, release second. **Why this order?** If refund fails, we still try release (both attempted). If refund succeeds and release fails, we tried both — released money but still hold stock. **If you did release-then-refund**, the reverse. **No inherent correctness issue** — both are attempted. **However**: if the saga has only `reservationId` (no `paymentId`), release runs first (only). If it has only `paymentId`, refund runs first. **Order is determined by whether each id is null** — not a fixed order. Fine.

---

## File 28.18 — `OrderController.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.saga.CheckoutSagaOrchestrator;
import com.example.ecommerce.order.security.OrderActor;
import com.example.ecommerce.order.service.OrderService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/orders")
public class OrderController {
    private final OrderService orderService;
    private final CheckoutSagaOrchestrator checkoutSagaOrchestrator;

    public OrderController(OrderService orderService, CheckoutSagaOrchestrator checkoutSagaOrchestrator) {
        this.orderService = orderService;
        this.checkoutSagaOrchestrator = checkoutSagaOrchestrator;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public OrderResponse createOrder(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateOrderRequest request,
            JwtAuthenticationToken authentication) {
        Order order = orderService.createOrder(request, idempotencyKey, OrderActor.from(authentication));
        Order result = checkoutSagaOrchestrator.orchestrateIfEnabled(order);
        return OrderResponse.from(result);
    }

    @GetMapping("/{orderId}")
    public OrderResponse getOrder(
            @PathVariable("orderId") String orderId,
            JwtAuthenticationToken authentication) {
        return OrderResponse.from(orderService.getOrder(orderId, OrderActor.from(authentication)));
    }

    @PostMapping("/{orderId}/cancel")
    public OrderResponse cancelOrder(
            @PathVariable("orderId") String orderId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CancelOrderRequest request,
            JwtAuthenticationToken authentication) {
        Order order = orderService.cancelOrder(orderId, idempotencyKey, request, OrderActor.from(authentication));
        return OrderResponse.from(order);
    }
}
```

### 🧒 Plain-English "what this file is"

The **REST API entry point** for `/v1/orders`. It has 3 endpoints:
1. **POST `/v1/orders`** — create order + run saga (via `orchestrateIfEnabled`)
2. **GET `/v1/orders/{orderId}`** — fetch order (no saga involvement)
3. **POST `/v1/orders/{orderId}/cancel`** — cancel order (no saga involvement)

**The change in this slice** is a **two-line** addition to `createOrder`:
```java
Order result = checkoutSagaOrchestrator.orchestrateIfEnabled(order);
return OrderResponse.from(result);
```
(Previously it was just `return OrderResponse.from(order)`.)

**That's it.** The entire saga functionality is wired up with a two-line change in the controller. The orchestrator and its collaborators do the work; the controller just calls it after persisting the order.

### 🎭 Story to remember

**Story: "The Receptionist's Two-Line Change"**
The **Receptionist** (OrderController) sits at the front desk of the Order Service. Three duties:

1. **When a customer walks in with an order form** (`POST /v1/orders`):
   - **Old behavior:** "I'll file the form and hand you a receipt for PENDING_PAYMENT."
   - **New behavior:** "I'll file the form, then **call the Trip Planner** (orchestrator) to actually *run* the checkout. Then hand you whatever the Trip Planner says — CONFIRMED (201) or FAILED (409)."

2. **When a customer asks about their order** (`GET /v1/orders/{id}`):
   - **Unchanged.** "Here's your order's current state — whatever the DB says."

3. **When a customer wants to cancel** (`POST /v1/orders/{id}/cancel`):
   - **Unchanged.** "I'll mark the order CANCELLED. That's it — cancellation is a separate flow that doesn't touch the saga (per this slice)."

**The "two-line change" is the entire slice's integration footprint.** Everything else — the saga classes, the config, the migration — is *called* by these two lines.

### Line-by-line annotations

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.api;` | Package | API layer |
| `import com.example.ecommerce.order.domain.Order;` | Order domain | — |
| `import com.example.ecommerce.order.saga.CheckoutSagaOrchestrator;` | **The new dependency** | Imported for the orchestrator |
| `import com.example.ecommerce.order.security.OrderActor;` | Security principal abstraction | Wraps JWT claims into an `OrderActor` (id + roles) |
| `import com.example.ecommerce.order.service.OrderService;` | Order business logic | — |
| `import jakarta.validation.Valid;` | **Jakarta** validation annotation | `@Valid` triggers `@NotNull`/`@NotBlank` etc. on the request body |
| `import org.springframework.http.HttpStatus;` | HTTP status enum | For `@ResponseStatus(HttpStatus.CREATED)` |
| `import org.springframework.security.oauth2.server.resource.authentication.JwtAuthenticationToken;` | **JWT auth token** | Spring Security's representation of a validated JWT — injected when the endpoint needs the authenticated user's details |
| `import org.springframework.web.bind.annotation.GetMapping;` | — | — |
| `import org.springframework.web.bind.annotation.PathVariable;` | — | — |
| `import org.springframework.web.bind.annotation.PostMapping;` | — | — |
| `import org.springframework.web.bind.annotation.RequestBody;` | — | — |
| `import org.springframework.web.bind.annotation.RequestHeader;` | — | — |
| `import org.springframework.web.bind.annotation.RequestMapping;` | — | — |
| `import org.springframework.web.bind.annotation.ResponseStatus;` | — | — |
| `import org.springframework.web.bind.annotation.RestController;` | — | — |
| `@RestController` | **REST controller** | Marks the class as a Spring MVC controller; every method returns JSON (not view names) by default |
| `@RequestMapping("/v1/orders")` | **Base path** | All endpoints in this class are under `/v1/orders` |
| `public class OrderController {` | Class | — |
| `private final OrderService orderService;` | Business logic | — |
| `private final CheckoutSagaOrchestrator checkoutSagaOrchestrator;` | **The new dependency** | — |
| `public OrderController(OrderService orderService, CheckoutSagaOrchestrator checkoutSagaOrchestrator) {` | Constructor | — |
| `this.orderService = orderService;` | Store | — |
| `this.checkoutSagaOrchestrator = checkoutSagaOrchestrator;` | **Store** | **Constructor injection** — Spring supplies the orchestrator bean |
| `}` | — | — |
| `@PostMapping` | **POST /v1/orders** | — |
| `@ResponseStatus(HttpStatus.CREATED)` | **Return 201 on success** | **Why 201?** REST convention: POST that creates a resource returns 201 Created (with the new resource in the body). The saga's success path returns 201; failures throw exceptions (mapped to 409/400/500 by the handler) |
| `public OrderResponse createOrder(` | Method | — |
| `@RequestHeader("Idempotency-Key") String idempotencyKey,` | **Idempotency key header** | **Required header.** If missing, Spring throws `MissingRequestHeaderException` → 400 via handler (File 28.19). **Note:** the header is not `required = false` — a missing header is an error |
| `@Valid @RequestBody CreateOrderRequest request,` | Request body + validation | `@Valid` runs Jakarta Bean Validation on the request fields |
| `JwtAuthenticationToken authentication) {` | Authenticated JWT | Spring Security resolves from the `Authorization: Bearer ...` header. **A method parameter of type `JwtAuthenticationToken`** — Spring injects the authenticated principal |
| `Order order = orderService.createOrder(request, idempotencyKey, OrderActor.from(authentication));` | **Step 1: persist the order** | `OrderService.createOrder` does:
- ID validation
- Idempotency check (if the same customer + key already exists, return the existing order)
- Build `Order` with `PENDING_PAYMENT` status, version 0
- Persist via `OrderRepository.insert` (which also writes the `orders.order.placed.v1` outbox event)
- **Return the Order** (either new or replayed) |
| `Order result = checkoutSagaOrchestrator.orchestrateIfEnabled(order);` | **⭐ THE NEW LINE ⭐** | **This is the entire slice's integration point.** After order persistence (and placed outbox), run the saga. The orchestrator may:
- Return the same order (if disabled or already terminal)
- Return a confirmed order (success path)
- Throw `CheckoutConflictException` (failure path — 409) |
| `return OrderResponse.from(result);` | **Return DTO** | `OrderResponse.from(order)` — presumably a factory method converting the domain `Order` to an API DTO. On success, this returns the confirmed order (status=CONFIRMED, version≥1) |
| `}` | End method | — |
| `@GetMapping("/{orderId}")` | **GET /v1/orders/{id}** | **Unchanged by this slice** |
| `public OrderResponse getOrder(` | — | — |
| `@PathVariable("orderId") String orderId,` | Path param | — |
| `JwtAuthenticationToken authentication) {` | Auth | — |
| `return OrderResponse.from(orderService.getOrder(orderId, OrderActor.from(authentication)));` | **Fetch + auth check** | `OrderService.getOrder` — presumably checks that the authenticated user owns the order (or is an admin). **That check is not in this slice's files** — it was implemented in Slice ~25 |
| `}` | — | — |
| `@PostMapping("/{orderId}/cancel")` | **POST /v1/orders/{id}/cancel** | **Unchanged** |
| `public OrderResponse cancelOrder(` | — | — |
| `@PathVariable("orderId") String orderId,` | — | — |
| `@RequestHeader("Idempotency-Key") String idempotencyKey,` | Idempotency for cancel | — |
| `@Valid @RequestBody CancelOrderRequest request,` | Cancel request (reason) | — |
| `JwtAuthenticationToken authentication) {` | Auth | — |
| `Order order = orderService.cancelOrder(orderId, idempotencyKey, request, OrderActor.from(authentication));` | **Cancel via OrderService** | `OrderService.cancelOrder` handles:
- Ownership check
- Idempotency (cancel key)
- State check (only `PENDING_PAYMENT` can be cancelled — otherwise 409)
- Update to `CANCELLED` + `orders.order.cancelled.v1` outbox event |
| `return OrderResponse.from(order);` | Return DTO | — |
| `}` | — | — |
| `}` | End class | — |

### 🔑 Why the change is so small — the design win

**In a good architecture, adding a major feature shouldn't require widespread changes.** This slice adds:
- 12 new saga classes
- 1 new DB table
- 20+ config values

And yet the controller change is **2 lines** — because:
1. **The saga is a service** — it's wired as a Spring bean; injecting it is one line.
2. **The orchestrator returns an `Order`** — no DTO change. The existing `OrderResponse.from(order)` handles the new `CONFIRMED`/`FAILED` statuses automatically (assuming `OrderResponse` includes status as a field — it does, per the tests in File 28.23).
3. **Failures throw exceptions** — no return-type change. The existing `ProblemDetailsExceptionHandler` catches `CheckoutConflictException` (one new `@ExceptionHandler` method in File 28.19).

**Lesson for readers:** a well-factored system extends with **small changes** at integration points. If adding the saga required modifying 15 files, the architecture would be suspicious.

### ⚠️ Honest gaps / subtle risks

1. **`orchestrateIfEnabled` doesn't catch exceptions** — if the orchestrator throws `CheckoutConflictException`, it propagates out of `createOrder`. **This is correct** — the exception handler (File 28.19) maps it to 409. But **the request returns 409**, and the **order is persisted** (in `FAILED` state). The client knows the order failed, but might not know the orderId — because the 409 body doesn't include it. **Client-side impact:** after a 409, the client can't `GET /v1/orders/{orderId}` to see the failed order — because they don't have the id. **Recovery for the client:** re-POST with the same `Idempotency-Key` — the idempotency lookup returns the FAILED order (but `OrderService.createOrder` returns it... does it re-run the saga? Look at `orchestrate`'s terminal-state handling — a FAILED saga throws 409 again. So the client gets 409 forever for that key. **This is by design** — the failure is permanent for a given order/key.
   **Honest note:** this is a **controversial UX choice**. A user whose checkout failed due to a transient issue (e.g., payment provider outage) can't retry with the same key. They must generate a **new** `Idempotency-Key` to create a new order. **The contract of "one key = one order"** is enforced. **Alternatives** (not used here): allow the client to reset the failed order's idempotency key, or return the orderId in the 409 body. **Neither is implemented.** Not a bug — a design trade-off that customers might push back on.
2. **`@ResponseStatus(HttpStatus.CREATED)` is on the method, not on success only** — but since `createOrder` always returns 201 on success (any failure throws), the annotation is fine. **Caveat:** if `OrderService.createOrder` returned null (shouldn't happen), `OrderResponse.from(null)` would throw NPE → 500. Defensive but not guarded.
3. **No `@RequestHeader("X-Correlation-Id")` here** — the correlation id is extracted by a filter (`CorrelationIdFilter` in the response building, referenced in File 28.19). **The controller doesn't see it** — it's handled by a `Filter` that puts it in MDC. **Trade-off:** cleaner controller, but the correlation id isn't visible in controller code (it's in logs via MDC). **If a developer wants to pass correlation id to the saga** — they'd read it from MDC or a `RequestContextHolder`. **The orchestrator's `client` methods read `order.correlationId()`** — which was set on the order by... **the `OrderService.createOrder`** (from MDC or a filter). **This chain is not fully visible in this slice** — inferred from the code.
4. **`OrderActor.from(authentication)`** — a helper that converts the Spring Security token to a domain actor. **Visible in File 28.23 tests?** Not in this slice — presumably in the `security` package from a prior slice. **It throws if the token is invalid** (e.g., missing `customer_id` claim) — the exception is presumably handled by Spring Security (401/403). **Not shown** — assume standard behavior.
5. **No explicit `produces`/`consumes` media types** — Spring defaults to `application/json`. **Correct for this API.**
6. **No `@RequestMapping(produces = ...)`** — same.
7. **No `@Timed`/`@Counted` metrics annotations** — observability gap. **Slice 39 would add these.**
8. **The `createOrder` method now has a synchronous, potentially slow path** — up to 3 retries × 5s timeout × 3 downstreams = worst case ~45s per request. **A client posting 100 concurrent orders could tie up 100 Spring threads.** **Standard mitigations:**
   - Async processing (return 202 Accepted, do saga in background) — **not done here**; the slice is explicitly *synchronous* per its name
   - Thread pool sizing — not visible (Spring Boot default `server.tomcat.threads.max=200`)
   - Timeouts on the HTTP client — present (2s connect, 5s request)
   - **Trade-off accepted:** synchronous checkout is simpler for clients (they get an immediate 201 or 409) but risks thread exhaustion under load. **At this scale (learning project), fine.** At 1000s RPS, a different design might be needed.
9. **No rate limiting / throttling on POST /v1/orders** — a malicious client could hammer the saga. **Not handled in this slice** — would be an API gateway concern.
10. **The `cancel` endpoint doesn't check the saga state** — if a saga is mid-flight (e.g., reserved but not yet paid), a cancel could race with the orchestrator. **`OrderService.cancelOrder` (not shown) presumably checks `PENDING_PAYMENT`** — so if the saga already moved the order to CONFIRMED, cancel would 409. **If the saga is mid-flight, the order is still `PENDING_PAYMENT` — cancel succeeds — but then the saga continues** (uses its in-memory state) and calls `completeConfirmed` → which sees the order is now `CANCELLED` → throws `ORDER_STATE_CONFLICT` → 500. **A real race condition.** **Not fixed in this slice** — Slice 29 or 31 might handle it via saga state checks. **Flagged as a concurrency edge case.**
11. **`getOrder` requires `OrderActor.from(authentication)`** — so `OrderService.getOrder` does an ownership check. **If the authenticated customer doesn't own the order, it throws `OrderAccessDeniedException` → 403** (per File 28.19). **Not visible in this controller** — hidden in service.

---

## File 28.19 — `ProblemDetailsExceptionHandler.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.IdempotencyConflictException;
import com.example.ecommerce.order.domain.OrderAccessDeniedException;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.saga.CheckoutConflictException;
import com.example.ecommerce.order.web.CorrelationIdFilter;
import jakarta.servlet.http.HttpServletRequest;
import org.springframework.http.HttpStatus;
import org.springframework.http.ProblemDetail;
import org.springframework.http.converter.HttpMessageNotReadableException;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.MissingRequestHeaderException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;

import java.net.URI;
import java.util.List;
import java.util.Map;

@RestControllerAdvice
public class ProblemDetailsExceptionHandler {
    @ExceptionHandler(OrderNotFoundException.class)
    ProblemDetail handleNotFound(OrderNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Order not found", "ORDER_NOT_FOUND", ex.getMessage(), request);
    }

    @ExceptionHandler(OrderAccessDeniedException.class)
    ProblemDetail handleAccessDenied(OrderAccessDeniedException ex, HttpServletRequest request) {
        return problem(HttpStatus.FORBIDDEN, "Forbidden", "FORBIDDEN", ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
                ex.getMessage(), request);
    }

    @ExceptionHandler(OrderStateConflictException.class)
    ProblemDetail handleStateConflict(OrderStateConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Order state conflict", "ORDER_STATE_CONFLICT",
                ex.getMessage(), request);
    }

    @ExceptionHandler(CheckoutConflictException.class)
    ProblemDetail handleCheckoutConflict(CheckoutConflictException ex, HttpServletRequest request) {
        ProblemDetail detail = problem(HttpStatus.CONFLICT, "Checkout failed", "CHECKOUT_FAILED",
                ex.getMessage(), request);
        detail.setProperty("reasonCode", ex.reasonCode());
        detail.setProperty("failedStep", ex.failedStep());
        return detail;
    }

    @ExceptionHandler(MethodArgumentNotValidException.class)
    ProblemDetail handleValidation(MethodArgumentNotValidException ex, HttpServletRequest request) {
        ProblemDetail detail = problem(HttpStatus.BAD_REQUEST, "Request validation failed",
                "VALIDATION_ERROR", "One or more fields are invalid.", request);
        List<Map<String, String>> errors = ex.getBindingResult().getFieldErrors().stream()
                .map(error -> Map.of(
                        "field", error.getField(),
                        "reason", error.getDefaultMessage() == null ? "INVALID" : error.getDefaultMessage()))
                .toList();
        detail.setProperty("errors", errors);
        return detail;
    }

    @ExceptionHandler(MissingRequestHeaderException.class)
    ProblemDetail handleMissingHeader(MissingRequestHeaderException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Missing required header", "MISSING_HEADER",
                ex.getMessage(), request);
    }

    @ExceptionHandler(HttpMessageNotReadableException.class)
    ProblemDetail handleUnreadableBody(HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid request body", "INVALID_REQUEST_BODY",
                "Request body could not be parsed.", request);
    }

    @ExceptionHandler(IllegalArgumentException.class)
    ProblemDetail handleIllegalArgument(IllegalArgumentException ex, HttpServletRequest request) {
        return problem(HttpStatus.BAD_REQUEST, "Invalid request", "INVALID_REQUEST",
                ex.getMessage(), request);
    }

    private static ProblemDetail problem(
            HttpStatus status, String title, String code, String detail, HttpServletRequest request) {
        ProblemDetail problemDetail = ProblemDetail.forStatusAndDetail(status, detail);
        problemDetail.setTitle(title);
        problemDetail.setInstance(URI.create(request.getRequestURI()));
        problemDetail.setProperty("code", code);
        problemDetail.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());
        return problemDetail;
    }
}
```

### 🧒 Plain-English "what this file is"

This is the **single error handler** for the entire order-service REST API. Every business or validation exception thrown from the controller layer gets caught here and translated into a consistent **RFC 9457 `ProblemDetail`** JSON response.

**RFC 9457** (formerly RFC 7807) is the standard "problem+json" shape:

```json
{
  "type": "about:blank",
  "title": "Checkout failed",
  "status": 409,
  "detail": "Checkout failed at PAYMENT (PROVIDER_DECLINED)",
  "instance": "/v1/orders",
  "code": "CHECKOUT_FAILED",
  "reasonCode": "PROVIDER_DECLINED",
  "failedStep": "PAYMENT",
  "correlationId": "corr-saga-decline-1"
}
```

**The change in this slice** is **one new `@ExceptionHandler` method** — `handleCheckoutConflict` — plus **two new `.setProperty(...)` calls** in the shared `problem()` helper (well, actually the new method adds the properties locally, not in the shared helper — see below).

**Why a single handler?** Consistent error shape across every endpoint. **Without it**, Spring's default `BasicErrorController` returns a shape that leaks stack traces (`include-stacktrace` is `never` in `application.yml`, but the default shape is still ugly) — not RFC 9457 compliant, no `code` field for machine consumption.

### 🎭 Story to remember

**Story: "The Complaint Desk"**
When a customer calls the Order Service's API and something goes wrong, the **Complaint Desk** (ProblemDetailsExceptionHandler) decides how to file the complaint:

- **Order not found?** → *"404 — we couldn't find that order. Here's your ticket: `ORDER_NOT_FOUND`."*
- **You don't own this order?** → *"403 — forbidden."*
- **Wrong idempotency key reuse?** → *"409 — that key was already used for a different request."*
- **Order state conflict (e.g., trying to cancel a CONFIRMED order)?** → *"409 — order state conflict."*
- **Checkout failed (this slice's new one)** → *"409 — checkout failed. Here's the reason code AND the failed step, so your client can decide whether to retry, contact support, or give up."*
- **Bad request body?** → *"400 — validation error. Here's a list of every bad field and why."*
- **Missing required header?** → *"400 — missing header (like `Idempotency-Key`)."*
- **Malformed JSON?** → *"400 — couldn't parse the body."*
- **Illegal argument somewhere in the code?** → *"400 — invalid request."*

**The shared format** — every complaint gets a ticket with:
- `status` (HTTP code — 400, 403, 404, 409)
- `title` (human-readable)
- `code` (machine-readable, machine-consumable — like `CHECKOUT_FAILED`)
- `detail` (message)
- `instance` (the URL the client called)
- `correlationId` (the request's correlation ID — for tracing in logs)

### Line-by-line annotations

#### Package + imports

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.api;` | Package | API layer |
| `import com.example.ecommerce.order.domain.IdempotencyConflictException;` | Exception 1 | From a prior slice (order service domain) |
| `import com.example.ecommerce.order.domain.OrderAccessDeniedException;` | Exception 2 | — |
| `import com.example.ecommerce.order.domain.OrderNotFoundException;` | Exception 3 | — |
| `import com.example.ecommerce.order.domain.OrderStateConflictException;` | Exception 4 | — |
| `import com.example.ecommerce.order.saga.CheckoutConflictException;` | **Exception 5 — the new one** | **Added in this slice** |
| `import com.example.ecommerce.order.web.CorrelationIdFilter;` | Correlation ID helper | Provides `currentCorrelationId()` — reads from MDC |
| `import jakarta.servlet.http.HttpServletRequest;` | HTTP request | For the `instance` field (request URI) |
| `import org.springframework.http.HttpStatus;` | HTTP statuses | — |
| `import org.springframework.http.ProblemDetail;` | **RFC 9457 ProblemDetail** | **The standard error body** — Spring provides this class. Setting `type`/`title`/`status`/`detail`/`instance` produces the standard shape |
| `import org.springframework.http.converter.HttpMessageNotReadableException;` | JSON parse error | Thrown by Spring when the body can't be deserialized |
| `import org.springframework.web.bind.MethodArgumentNotValidException;` | Validation error | Thrown by `@Valid` when Bean Validation fails |
| `import org.springframework.web.bind.MissingRequestHeaderException;` | Missing header | Thrown when a required `@RequestHeader` is absent |
| `import org.springframework.web.bind.annotation.ExceptionHandler;` | Marks a handler method | — |
| `import org.springframework.web.bind.annotation.RestControllerAdvice;` | **Global handler** | `@RestControllerAdvice` — auto-applied to every `@RestController` in the app |
| `import java.net.URI;` | For `instance` URI | — |
| `import java.util.List;` | — | — |
| `import java.util.Map;` | — | — |

#### Class + `@RestControllerAdvice`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@RestControllerAdvice` | **Global exception handler** | **Combination of `@ControllerAdvice` + `@ResponseBody`** — applies to all controllers, responses serialized as JSON. **`@ControllerAdvice`** = middleware for exceptions across controllers |
| `public class ProblemDetailsExceptionHandler {` | Class | — |

#### `handleNotFound`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@ExceptionHandler(OrderNotFoundException.class)` | **Catch this exception type** | Spring routes `OrderNotFoundException` to this method |
| `ProblemDetail handleNotFound(OrderNotFoundException ex, HttpServletRequest request) {` | Handler | Returns `ProblemDetail` — Spring serializes it to JSON with `Content-Type: application/problem+json` |
| `return problem(HttpStatus.NOT_FOUND, "Order not found", "ORDER_NOT_FOUND", ex.getMessage(), request);` | Delegate to `problem()` helper | — |
| `}` | — | — |

#### `handleAccessDenied`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@ExceptionHandler(OrderAccessDeniedException.class)` | Catch | — |
| `ProblemDetail handleAccessDenied(OrderAccessDeniedException ex, HttpServletRequest request) {` | — | — |
| `return problem(HttpStatus.FORBIDDEN, "Forbidden", "FORBIDDEN", ex.getMessage(), request);` | **403** | `code=FORBIDDEN` — generic; the detail has specifics |
| `}` | — | — |

#### `handleIdempotencyConflict`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@ExceptionHandler(IdempotencyConflictException.class)` | Catch | — |
| `ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {` | — | — |
| `return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",` | **409** | `code=IDEMPOTENCY_KEY_REUSED` — from File 28.3's test `assert body.get("code") == "IDEMPOTENCY_KEY_REUSED"` |
| `ex.getMessage(), request);` | — | — |
| `}` | — | — |

#### `handleStateConflict`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@ExceptionHandler(OrderStateConflictException.class)` | Catch | — |
| `ProblemDetail handleStateConflict(OrderStateConflictException ex, HttpServletRequest request) {` | — | — |
| `return problem(HttpStatus.CONFLICT, "Order state conflict", "ORDER_STATE_CONFLICT",` | **409** | `code=ORDER_STATE_CONFLICT` — referenced in tests (`assert body.get("code") == "ORDER_STATE_CONFLICT"`) |
| `ex.getMessage(), request);` | — | — |
| `}` | — | — |

#### `handleCheckoutConflict` — ⭐ THE NEW HANDLER ⭐

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@ExceptionHandler(CheckoutConflictException.class)` | **Catch the saga's business failure** | **The new handler** — added by this slice |
| `ProblemDetail handleCheckoutConflict(CheckoutConflictException ex, HttpServletRequest request) {` | — | — |
| `ProblemDetail detail = problem(HttpStatus.CONFLICT, "Checkout failed", "CHECKOUT_FAILED",` | **409 with `code=CHECKOUT_FAILED`** | **The API-level code** — always `CHECKOUT_FAILED` for any checkout failure. The specific failure reason is in a separate `reasonCode` field |
| `ex.getMessage(), request);` | Detail = the exception's message | e.g., `"Checkout failed at PAYMENT (PROVIDER_DECLINED)"` |
| `detail.setProperty("reasonCode", ex.reasonCode());` | **Add `reasonCode`** | **This is the specific business reason** — `PROVIDER_DECLINED`, `INSUFFICIENT_STOCK`, `INVENTORY_COMMIT` failure, etc. **The API's `code` is generic; `reasonCode` is specific** — a two-level error taxonomy |
| `detail.setProperty("failedStep", ex.failedStep());` | **Add `failedStep`** | **Which stage failed** — `INVENTORY`, `PAYMENT`, `INVENTORY_COMMIT`. **Why include?** — clients can decide "retry with a different payment method" vs "wait and retry the whole thing" based on which step failed |
| `return detail;` | Return | — |
| `}` | — | — |

**The two-level error taxonomy — an important design:**
- **`code: CHECKOUT_FAILED`** — the *category* (checkout failed)
- **`reasonCode: PROVIDER_DECLINED`** — the *specific reason*
- **`failedStep: PAYMENT`** — the *location*

**Why two levels?** Because a client's generic error handling can switch on `code` (all `CHECKOUT_FAILED` are handled the same way — show an error page), while specific recovery logic switches on `reasonCode` ("if `PROVIDER_DECLINED`, suggest another card; if `INSUFFICIENT_STOCK`, suggest another quantity"). **Standard API design pattern.**

#### `handleValidation`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@ExceptionHandler(MethodArgumentNotValidException.class)` | Catch `@Valid` failures | — |
| `ProblemDetail handleValidation(MethodArgumentNotValidException ex, HttpServletRequest request) {` | — | — |
| `ProblemDetail detail = problem(HttpStatus.BAD_REQUEST, "Request validation failed",` | **400** | — |
| `"VALIDATION_ERROR", "One or more fields are invalid.", request);` | `code=VALIDATION_ERROR` | Generic message (specifics in `errors` array) |
| `List<Map<String, String>> errors = ex.getBindingResult().getFieldErrors().stream()` | **Extract field errors** | `ex.getBindingResult()` — Spring's `Errors` object. `.getFieldErrors()` — list of field-level violations |
| `.map(error -> Map.of(` | Convert each error to a map | — |
| `"field", error.getField(),` | Field name | e.g., `"currency"`, `"lines"` |
| `"reason", error.getDefaultMessage() == null ? "INVALID" : error.getDefaultMessage()))` | **Message or fallback** | `error.getDefaultMessage()` — the annotation's `message` attribute (e.g., `"must not be empty"`). **`"INVALID"` fallback** if the annotation didn't specify a message |
| `.toList();` | Java 16+ — collect to immutable list | — |
| `detail.setProperty("errors", errors);` | **Add `errors` array** | **The API shape:**
```json
{
  "code": "VALIDATION_ERROR",
  "errors": [
    {"field": "currency", "reason": "must match \"^[A-Z]{3}$\""},
    {"field": "lines", "reason": "must not be empty"}
  ]
}
```
|
| `return detail;` | Return | — |
| `}` | — | — |

**This is the classic validation error pattern** — clients can highlight specific fields in a form based on the `field` names.

#### `handleMissingHeader`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@ExceptionHandler(MissingRequestHeaderException.class)` | Catch missing header | — |
| `ProblemDetail handleMissingHeader(MissingRequestHeaderException ex, HttpServletRequest request) {` | — | — |
| `return problem(HttpStatus.BAD_REQUEST, "Missing required header", "MISSING_HEADER",` | **400** | `code=MISSING_HEADER` — tested by File 28.23 (`assert body.get("code") == "MISSING_HEADER"`) |
| `ex.getMessage(), request);` | Detail says which header | — |
| `}` | — | — |

**Which header could be missing?** In this API, `Idempotency-Key` (on POST /v1/orders and POST /v1/orders/{id}/cancel). **Missing → 400.**

#### `handleUnreadableBody`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@ExceptionHandler(HttpMessageNotReadableException.class)` | Catch JSON parse errors | — |
| `ProblemDetail handleUnreadableBody(HttpServletRequest request) {` | **No exception param** | **Why no `ex`?** Because the exception message might leak internal class names/details (e.g., Jackson's path to the deserializer). The handler returns a generic message instead |
| `return problem(HttpStatus.BAD_REQUEST, "Invalid request body", "INVALID_REQUEST_BODY",` | **400** | `code=INVALID_REQUEST_BODY` |
| `"Request body could not be parsed.", request);` | Generic message | Doesn't say *why* (invalid JSON, missing field, wrong type) — **deliberately vague** to avoid leaking Jackson internals. **Trade-off:** less helpful to clients, but safer |
| `}` | — | — |

#### `handleIllegalArgument`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@ExceptionHandler(IllegalArgumentException.class)` | Catch illegal args | **Broad catch — any `IllegalArgumentException` anywhere** |
| `ProblemDetail handleIllegalArgument(IllegalArgumentException ex, HttpServletRequest request) {` | — | — |
| `return problem(HttpStatus.BAD_REQUEST, "Invalid request", "INVALID_REQUEST",` | **400** | — |
| `ex.getMessage(), request);` | **Message from exception** | Unlike `handleUnreadableBody`, this one passes `ex.getMessage()` — because `IllegalArgumentException` is usually thrown by *our* code with a safe message (e.g., `"Unsupported downstream method GET"` from `InventoryPaymentClient`) |
| `}` | — | — |

**Honest observation:** catching all `IllegalArgumentException` and mapping to 400 is a **double-edged sword**:
- **Pro:** any validation-ish arg error becomes a clean 400 instead of 500.
- **Con:** a bug in internal code that throws `IllegalArgumentException` (e.g., `Map.of()` with null value — throws NPE actually, but similar case) becomes a 400, **hiding the bug from monitoring** (500s trigger alerts; 400s don't). **Best practice:** only map `IllegalArgumentException` to 400 for *known* validation cases, not blanket. The current code blanket-maps. **Trade-off:** simpler code vs less signal. **Acceptable for a learning project.**

#### `problem()` — the shared helper

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private static ProblemDetail problem(` | Build a standard ProblemDetail | **`static`** — no instance state |
| `HttpStatus status, String title, String code, String detail, HttpServletRequest request) {` | Args | — |
| `ProblemDetail problemDetail = ProblemDetail.forStatusAndDetail(status, detail);` | **Standard factory** | `ProblemDetail.forStatusAndDetail(...)` — creates the RFC 9457 object with `status` and `detail` set |
| `problemDetail.setTitle(title);` | Set `title` | — |
| `problemDetail.setInstance(URI.create(request.getRequestURI()));` | **Set `instance`** | The URI the client called — per RFC 9457, `instance` should identify the specific occurrence of the problem |
| `problemDetail.setProperty("code", code);` | **Add `code`** | Machine-readable — the primary key for client error handling |
| `problemDetail.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());` | **Add `correlationId`** | **For support tickets** — the client can quote this to support, who greps logs for the same ID. **`CorrelationIdFilter.currentCorrelationId()`** — likely reads from MDC (Mapped Diagnostic Context) where the filter stored it |
| `return problemDetail;` | Return | — |
| `}` | — | — |

**The common properties added to every error:**
- `code` — for machine branching
- `correlationId` — for log tracing

**The common properties set from `forStatusAndDetail`:**
- `status` — HTTP status
- `detail` — human message

**Set explicitly:**
- `title` — human headline
- `instance` — request URI

**What's missing from the standard:**
- `type` — RFC 9457 says `type` should be a URI to documentation about the problem type. **Not set** — defaults to `about:blank`. **Acceptable** — `code` (a custom property) is used instead. **Proper RFC 9457 compliance** would put docs at `https://api.example.com/problems/checkout-failed`. **Not done** — a common pattern in practice.

### 🔑 Error response examples

**404 — Order not found:**
```json
{
  "type": "about:blank",
  "title": "Order not found",
  "status": 404,
  "detail": "Order ord_missing not found",
  "instance": "/v1/orders/ord_missing",
  "code": "ORDER_NOT_FOUND",
  "correlationId": "corr-abc-123"
}
```

**409 — Checkout failed (this slice's new failure mode):**
```json
{
  "type": "about:blank",
  "title": "Checkout failed",
  "status": 409,
  "detail": "Checkout failed at PAYMENT (PROVIDER_DECLINED)",
  "instance": "/v1/orders",
  "code": "CHECKOUT_FAILED",
  "reasonCode": "PROVIDER_DECLINED",
  "failedStep": "PAYMENT",
  "correlationId": "corr-saga-decline-1"
}
```

**400 — Validation error:**
```json
{
  "type": "about:blank",
  "title": "Request validation failed",
  "status": 400,
  "detail": "One or more fields are invalid.",
  "instance": "/v1/orders",
  "code": "VALIDATION_ERROR",
  "correlationId": "corr-abc-123",
  "errors": [
    {"field": "currency", "reason": "must match \"^[A-Z]{3}$\""},
    {"field": "lines", "reason": "must not be empty"}
  ]
}
```

### 🔑 Why every handler exists

| Handler | Trigger | HTTP | Code |
|---|---|---|---|
| `handleNotFound` | `OrderNotFoundException` | 404 | `ORDER_NOT_FOUND` |
| `handleAccessDenied` | `OrderAccessDeniedException` | 403 | `FORBIDDEN` |
| `handleIdempotencyConflict` | Same key used for different payload | 409 | `IDEMPOTENCY_KEY_REUSED` |
| `handleStateConflict` | Illegal order state transition | 409 | `ORDER_STATE_CONFLICT` |
| **`handleCheckoutConflict`** ⭐ | **Saga business failure** | **409** | **`CHECKOUT_FAILED` + `reasonCode` + `failedStep`** |
| `handleValidation` | `@Valid` failure | 400 | `VALIDATION_ERROR` + `errors[]` |
| `handleMissingHeader` | Missing required header | 400 | `MISSING_HEADER` |
| `handleUnreadableBody` | Malformed JSON | 400 | `INVALID_REQUEST_BODY` |
| `handleIllegalArgument` | Any `IllegalArgumentException` | 400 | `INVALID_REQUEST` |

### ⚠️ Honest gaps / subtle risks

1. **No `type` URI set** — RFC 9457 says `type` should identify the problem class with a docs link. **Not set** — defaults to `about:blank`. **Trade-off:** simpler, but less standard-compliant. Clients can switch on `code` (the custom property) instead — same effect, less discoverable. **Not a bug, but not strict RFC 9457.**
2. **No catch-all `@ExceptionHandler(Exception.class)`** — an unexpected `RuntimeException` (e.g., `IllegalStateException` from optimistic lock conflict) would **not** be caught here — Spring's default error handling would kick in. **Result:** default Spring error shape (not RFC 9457 with `code`). **The `application.yml`'s `include-*` toggles** prevent leaking stack traces. **But the shape is inconsistent** — some errors are ProblemDetail, some are Spring default. **A catch-all handler mapping to 500 with `code: INTERNAL_ERROR` would be more consistent.** **Not implemented.**
3. **`CorrelationIdFilter.currentCorrelationId()`** — **assumed** to read from MDC. **The filter is not in this slice's files.** **If MDC is empty** (e.g., the filter didn't run for some reason), this returns `null` — the `correlationId` property would be `null` in the JSON. **Should handle null gracefully** (e.g., return `"unknown"`). Not done.
4. **`handleIllegalArgument` blanket-maps all `IllegalArgumentException` to 400** — could hide bugs (see above).
5. **No `Retry-After` header for 409 failures** — if the client should retry after some interval, no header tells them. **Clients must guess.** **Standard practice:** add `Retry-After` for 429/503, sometimes for transient 409s. **Not implemented.**
6. **No timestamp in the ProblemDetail** — RFC 9457 doesn't require it, but a `timestamp` property is common. **Missing** — clients can't see when the error occurred. **`correlationId` can be used to look up the log entry's timestamp** — indirect. **Not a bug, but a nice-to-have.**
7. **`handleUnreadableBody` doesn't extract any detail from the exception** — a client gets "could not be parsed" without knowing if it was a syntax error or a type mismatch. **Trade-off:** safety vs helpfulness. **Alternative:** log the exception (for server-side debugging) but return the generic message. **Not logged here** — `handleUnreadableBody` has no logger. **Silent failure** — ops can't see malformed-body requests in logs unless they check HTTP access logs.
8. **No 401 handler** — `401 UNAUTHENTICATED` (mentioned in File 28.23 tests: `assert body.get("code") == "UNAUTHENTICATED"`) is **not** handled here. **It's handled elsewhere** — likely by Spring Security's `AuthenticationEntryPoint`. **The consistent ProblemDetail shape for 401 would be set by that entry point** — not visible in this slice's files. **Cross-file dependency.**
9. **`problem()` is `static`** — good, no instance state. But it uses `CorrelationIdFilter.currentCorrelationId()` which is likely `static` too. **Static-to-static** — works, but harder to mock in tests. **Integration tests** don't need mocks (they test the real path). **Unit tests** would need `MockedStatic<CorrelationIdFilter>`. **Not shown** — tests are integration-level (File 28.23).
10. **No explicit `@Order` on the advice** — if another `@RestControllerAdvice` exists (e.g., for a different concern), ordering between them is unspecified. **In practice, only one advice is registered** (this file). **If two advices handle the same exception, behavior is undefined unless `@Order` is specified.** Minor.
11. **No logging of exceptions in handlers** — **none of these handlers log anything** (no `Logger` in the class). **Consequence:** caught exceptions are silently converted to HTTP responses without appearing in logs unless the caller logs them (the controller doesn't). **OPS GAP:** when a client reports "checkout failed with 409", the logs might not have anything unless the orchestrator logged (which it does for `log.warn` on dependency failures — see File 28.17). **But** for `OrderNotFoundException` or `MethodArgumentNotValidException`, there's no log. **For support/debugging**, adding `log.info` or `log.warn` per handler would help. **Not implemented in this file.** **Honest note:** this is a common pattern — Spring's default logging might cover some of these (e.g., `DefaultHandlerExceptionResolver` logs resolved exceptions at DEBUG). But the custom handlers here bypass that. **Gap.**
12. **No `Content-Type: application/problem+json`** — RFC 9457 recommends `application/problem+json` as the content type for error responses. Spring's `ProblemDetail` return type — does it set this content type automatically? **Yes**, Spring MVC sets `Content-Type: application/problem+json` when the response body is a `ProblemDetail`. **So this is handled** by the framework. **Good** — a subtle correctness detail that the framework handles.
13. **No response localization** — all messages are English. If the API serves multiple locales, the `title` and `detail` should be localized. **Not done** — acceptable for internal API.
14. **The `code` for `handleAccessDenied` is generic `FORBIDDEN`** — clients can't tell "you don't own this order" from "your token lacks a required scope". **Trade-off:** both are 403; the `detail` has the specifics. **Fine for most cases.** **A more specific code** (e.g., `ORDER_ACCESS_DENIED`) would be more useful. Minor.

---

## Turn-5 wrap-up: memory hooks + checkpoints before Turn 6

### 🧠 Memory hooks for these 4 files

1. **`CheckoutSagaStateService` = "The Notary with a Wax Seal"** — every state change is atomic; two writes = one transaction; `FOR UPDATE` lock on orders; `@Transactional` on public methods only.
2. **`save()` pattern** — immutable records; every transition = new `CheckoutSaga`; version bumped; `truncate()` protects the 1000-char limit.
3. **`CheckoutSagaOrchestrator` = "The Trip Planner's Rulebook"** — the brain; begin → check terminal → reserve → pay → commit → confirm; failure → compensate → throw.
4. **`compensateAndThrow` with `null` vs `paymentId`** — the critical business rule: only refund if money was captured; only release if reserved.
5. **`COMPENSATING` = "cry for help"** — cleanup failed; recovery pending (Slice 29).
6. **`OrderController` = "2-line integration"** — `orchestrateIfEnabled` after `createOrder`; failures throw to the global handler; the API shape stays the same.
7. **`ProblemDetailsExceptionHandler` = "The Complaint Desk"** — one consistent RFC 9457 shape; `code` + `correlationId` on every response; `CHECKOUT_FAILED` is the new code with `reasonCode`+`failedStep` as additional properties.

### ✅ Turn-5 checkpoints (what you now know)

- **State transitions** are transactional — order update + outbox insert + saga update all happen in one `@Transactional` method.
- **`FOR UPDATE` locks** the order row during confirmation/failure — no concurrent updates.
- **The orchestrator's sequence** is fixed: begin → terminal checks → reserve → pay → commit → confirm. Each failure path calls either `failWithoutReservation` (inventory failure — no cleanup) or `compensateAndThrow` (payment/commit failure — cleanup needed).
- **Compensation conditional:** `paymentToRefund=null` for declines (no money captured) vs `paymentId` for commit failures (refund the captured money).
- **`COMPENSATING` state** is when cleanup *itself* fails — Slice 29 will recover.
- **The controller's change** is 2 lines — proof of good layering.
- **The exception handler** provides a consistent RFC 9457 error shape; `CHECKOUT_FAILED` code + `reasonCode` + `failedStep` is the two-level error taxonomy.
- **Gaps acknowledged:** no retry on optimistic-lock conflict; no 401 handler here; no logging in handlers; no `type` URI; `handleIllegalArgument` blanket-maps; cancel-vs-confirm race condition; `COMPENSATING` replay can hit circuit breaker immediately.

### 📌 What Turn 6 (FINAL) will deliver

- **File 28.20** — `OrderEventFactory.java` — the confirmed/failed outbox event builders (payloads, envelope, headers).
- **File 28.21** — `OrderRepository.java` — the repository interface with the new `updateConfirmation`/`updateFailure` methods.
- **File 28.22** — `JdbcOrderRepository.java` — the implementation, including the atomic `updateStatus` (order + outbox).
- **File 28.23** — `OrderServiceIntegrationTests.java` — the existing tests that were updated with `ecommerce.checkout.saga.enabled=false` (verbatim + explanation of the test properties change).
- **Closing appendix** — master glossary, memory-hook cheat sheet, cross-file summary table, FAQ, final honest gaps summary across all files.

Reply **"continue"** for Turn 6 (the final turn).

---

**End of Turn 5 of N.**

**Turns completed: 5 / 6. Pending: 1 (Turn 6 — the final turn).**
# Turn 6 of N — FINAL TURN (Event Factory, Repository Interface, JDBC Repository, Integration Tests + Closing Appendix)

**Continuity note:** Turn 1 = header/analogies/diagrams/scope/tree/table. Turn 2 = CI gate + shell + Python driver. Turn 3 = config/migration/properties/enum/record/exceptions. Turn 4 = saga repository/circuit breaker/token provider/HTTP client. Turn 5 = state service/orchestrator/controller/exception handler. **Turn 6 (this turn, FINAL)** covers the **event factory + order repository + JDBC repository + the existing integration tests** — then a **comprehensive closing appendix** with glossary, memory hooks, cross-file summary, FAQ, and a master list of honest gaps across the whole slice.

**Total turns: 6. This is the last one. All 23 files of the slice (File 28.1 through 28.23) are now documented.**

**Rule I follow every turn:** (a) original content appears **verbatim**; (b) after each file I add layman explanation, analogy, line-by-line annotations, why-each-line-exists; (c) never delete or rewrite the original text; (d) gaps flagged honestly. **New for this final turn:** (e) I explicitly note the file that is truncated in the source document (File 28.23).

---

## File 28.20 — `OrderEventFactory.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.outbox;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Component
public class OrderEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public OrderEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent orderPlaced(Order order) {
        Map<String, Object> payload = basePayload(order);
        payload.put("placedAt", order.createdAt().toString());
        return build(order, "orders.order.placed.v1", "ecom.orders.v1-orders.order.placed.v1-value", payload);
    }

    public OutboxEvent orderCancelled(Order order, String reason) {
        Map<String, Object> payload = basePayload(order);
        payload.put("reason", reason);
        payload.put("cancelledAt", order.updatedAt().toString());
        return build(order, "orders.order.cancelled.v1", "ecom.orders.v1-orders.order.cancelled.v1-value", payload);
    }

    public OutboxEvent orderConfirmed(Order order, String paymentId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("orderId", order.id());
        payload.put("paymentId", paymentId);
        payload.put("customerRef", order.customerRef());
        payload.put("status", order.status().name());
        payload.put("confirmedAt", order.updatedAt().toString());
        return build(order, "orders.order.confirmed.v1",
                "ecom.orders.v1-orders.order.confirmed.v1-value", payload);
    }

    public OutboxEvent orderFailed(Order order, String reasonCode, String failedStep) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("orderId", order.id());
        payload.put("customerRef", order.customerRef());
        payload.put("status", order.status().name());
        payload.put("reasonCode", reasonCode);
        payload.put("failedStep", failedStep);
        payload.put("failedAt", order.updatedAt().toString());
        return build(order, "orders.order.failed.v1",
                "ecom.orders.v1-orders.order.failed.v1-value", payload);
    }

    private Map<String, Object> basePayload(Order order) {
        List<Map<String, Object>> lines = new ArrayList<>();
        for (OrderLine line : order.lines()) {
            Map<String, Object> lineMap = new LinkedHashMap<>();
            lineMap.put("sku", line.sku());
            lineMap.put("quantity", line.quantity());
            lineMap.put("unitPriceMinor", line.unitPriceMinor());
            lineMap.put("lineTotalMinor", line.lineTotalMinor());
            lines.add(lineMap);
        }
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("orderId", order.id());
        payload.put("customerRef", order.customerRef());
        payload.put("status", order.status().name());
        payload.put("lines", lines);
        payload.put("total", Map.of("amountMinor", order.totalAmountMinor(), "currency", order.currency()));
        payload.put("currency", order.currency());
        return payload;
    }

    private OutboxEvent build(Order order, String eventType, String schemaSubject, Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "order-service");
        envelope.put("aggregateType", "Order");
        envelope.put("aggregateId", order.id());
        envelope.put("correlationId", order.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", order.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, order.id(), payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
```

### 🧒 Plain-English "what this file is"

This is the **event factory** — the class that builds the **outbox event** payloads for the order domain. Every time the order's state changes (placed, cancelled, confirmed, failed), this factory creates a `OutboxEvent` object containing:

1. **The event payload** (JSON) — e.g., `{orderId, paymentId, confirmedAt, ...}` — what the consumer needs to know
2. **The envelope** (also JSON) — metadata about the event: `eventId`, `eventType`, `occurredAt`, `producer`, `correlationId`, etc. — used for routing, deduplication, tracing
3. **Headers** (JSON) — small key-value pairs for Kafka headers — e.g., `eventType`, `correlationId`, `schemaSubject`

**The change in this slice** adds **two new methods** to the existing factory:
- `orderConfirmed(order, paymentId)` — emits `orders.order.confirmed.v1`
- `orderFailed(order, reasonCode, failedStep)` — emits `orders.order.failed.v1`

**Why a dedicated factory and not inline in the state service?** Because events are the **contract** between services — every event must have the exact shape agreed in Slice 19 (frozen schema). A factory centralizes that contract in one place, making it auditable and reviewable.

### 🎭 Story to remember

**Story: "The Diplomat's Letter-Writer"**
When the Order Service needs to tell other services "hey, this order just changed", it doesn't just shout into the void — it sends a **formal letter** with a **standard format** (the envelope) and **specific contents** (the payload).

The **Letter-Writer** (OrderEventFactory) has a **template for each letter type**:
- **"Order Placed"** — `orders.order.placed.v1` — includes the order's lines and prices
- **"Order Cancelled"** — `orders.order.cancelled.v1` — includes the cancel reason
- **"Order Confirmed"** — `orders.order.confirmed.v1` — **NEW in this slice** — includes the paymentId
- **"Order Failed"** — `orders.order.failed.v1` — **NEW in this slice** — includes the reason code and failed step

**Every letter has three parts:**
1. **The envelope** — who sent it (`producer=order-service`), what type (`eventType`), when (`occurredAt`), which order (`aggregateId`), which trace (`correlationId`), etc.
2. **The payload** — the specific details
3. **The postage stamp** — the `headers` (which Kafka uses to route/filter)

**Why two kinds of failure metadata in `orderFailed`?** Because consumers need to distinguish "the payment declined" (`reasonCode=PROVIDER_DECLINED`) from "the stock was insufficient" (`reasonCode=INSUFFICIENT_STOCK`). Without these fields, a notification service couldn't tell the customer *why* their order failed.

### Line-by-line annotations

#### Package + imports

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.outbox;` | Package | Outbox-related classes live here |
| `import com.example.ecommerce.order.domain.Order;` | Order | — |
| `import com.example.ecommerce.order.domain.OrderLine;` | Order line | — |
| `import org.springframework.stereotype.Component;` | `@Component` | — |
| `import tools.jackson.databind.ObjectMapper;` | Jackson 3 mapper | Same as Turn 4 — Jackson 3 namespace |
| `import java.time.Clock;` | Injectable clock | **`Clock` bean** — used to stamp `occurredAt`; testable |
| `import java.time.Instant;` | Timestamp | — |
| `import java.util.ArrayList;` | List | For building the `lines` array |
| `import java.util.LinkedHashMap;` | **Ordered map** | **Deterministic JSON field order** — helps debugging and test stability |
| `import java.util.List;` | — | — |
| `import java.util.Map;` | — | — |
| `import java.util.UUID;` | UUID generator | For `eventId` and the outbox row's `id` (two different UUIDs — see below) |

#### Class + dependencies

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Component` | Spring bean | — |
| `public class OrderEventFactory {` | Class | — |
| `private final ObjectMapper objectMapper;` | JSON serializer | — |
| `private final Clock clock;` | Injectable clock | **Consistent with `CheckoutSagaStateService`** — same `Clock` bean, testable |
| `public OrderEventFactory(ObjectMapper objectMapper, Clock clock) {` | Constructor | — |
| `this.objectMapper = objectMapper;` | Store | — |
| `this.clock = clock;` | Store | — |
| `}` | — | — |

#### `orderPlaced()` — existing method (unchanged)

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public OutboxEvent orderPlaced(Order order) {` | Build "order placed" event | — |
| `Map<String, Object> payload = basePayload(order);` | **Start from base payload** | Base = orderId + customerRef + status + lines + total + currency — the common shape |
| `payload.put("placedAt", order.createdAt().toString());` | Add `placedAt` timestamp | `Instant.toString()` → ISO-8601 string (e.g., `"2026-12-16T10:00:00.123456Z"`) |
| `return build(order, "orders.order.placed.v1", "ecom.orders.v1-orders.order.placed.v1-value", payload);` | Build envelope | **event type** = `orders.order.placed.v1` (versioned name). **schema subject** = `ecom.orders.v1-orders.order.placed.v1-value` — this is the **Schema Registry subject name** for the event's value schema. **What's a subject?** In Confluent Schema Registry, a subject is the name under which a schema is registered. The convention `<topic>-value` = the value schema for that topic |
| `}` | — | — |

#### `orderCancelled()` — existing method (unchanged)

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public OutboxEvent orderCancelled(Order order, String reason) {` | Build "order cancelled" event | — |
| `Map<String, Object> payload = basePayload(order);` | Base payload | — |
| `payload.put("reason", reason);` | Cancel reason | e.g., `"CUSTOMER_REQUEST"` — asserted in File 28.23 tests |
| `payload.put("cancelledAt", order.updatedAt().toString());` | Timestamp | **`order.updatedAt()`** (not `createdAt`) — the cancellation happened at `updatedAt` |
| `return build(order, "orders.order.cancelled.v1", "ecom.orders.v1-orders.order.cancelled.v1-value", payload);` | Build envelope | — |
| `}` | — | — |

#### `orderConfirmed()` — ⭐ NEW method ⭐

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public OutboxEvent orderConfirmed(Order order, String paymentId) {` | **Build "order confirmed" event** | **New in this slice** |
| `Map<String, Object> payload = new LinkedHashMap<>();` | **Empty payload** — not `basePayload()` | **Why not `basePayload`?** Because the confirmed event doesn't need the full line-item details — it's a *notification* ("this order succeeded"), not a *replayable state*. **Consumers of confirmed events** (notification service, analytics) need: orderId (to correlate), paymentId (to link with payment), customerRef (to notify the right customer), status, and timestamp. **Less is more** — smaller event = less schema to version |
| `payload.put("orderId", order.id());` | — | — |
| `payload.put("paymentId", paymentId);` | **The payment ID** | **The key field that makes this event useful** — links order confirmation with the payment transaction. **Consumers can correlate** `orders.order.confirmed.v1` with `payments.payment.captured.v1` via `orderId` — but `paymentId` gives them the exact payment record |
| `payload.put("customerRef", order.customerRef());` | — | — |
| `payload.put("status", order.status().name());` | Status name | Will be `"CONFIRMED"` |
| `payload.put("confirmedAt", order.updatedAt().toString());` | Timestamp | **`order.updatedAt()`** — the moment the confirmation was recorded |
| `return build(order, "orders.order.confirmed.v1",` | Event type | — |
| `"ecom.orders.v1-orders.order.confirmed.v1-value", payload);` | Schema subject | — |
| `}` | — | — |

#### `orderFailed()` — ⭐ NEW method ⭐

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `public OutboxEvent orderFailed(Order order, String reasonCode, String failedStep) {` | **Build "order failed" event** | **New in this slice** |
| `Map<String, Object> payload = new LinkedHashMap<>();` | Fresh payload | — |
| `payload.put("orderId", order.id());` | — | — |
| `payload.put("customerRef", order.customerRef());` | — | — |
| `payload.put("status", order.status().name());` | Status name | Will be `"FAILED"` |
| `payload.put("reasonCode", reasonCode);` | **Machine-readable reason** | e.g., `PROVIDER_DECLINED`, `INSUFFICIENT_STOCK` — same values as the 409 response's `reasonCode`. **Consistent across API and events** — consumers can correlate |
| `payload.put("failedStep", failedStep);` | **Which step failed** | e.g., `INVENTORY`, `PAYMENT`, `INVENTORY_COMMIT` — **matches the 409's `failedStep`** |
| `payload.put("failedAt", order.updatedAt().toString());` | Timestamp | — |
| `return build(order, "orders.order.failed.v1",` | Event type | — |
| `"ecom.orders.v1-orders.order.failed.v1-value", payload);` | Schema subject | — |
| `}` | — | — |

**Notice:** `orderFailed`'s payload does **not** include `paymentId`. **Why?** Because if the payment failed, there may be no paymentId (decline case). If it's a commit failure (payment succeeded, commit failed), the paymentId could be useful — but the consumer can look it up via `orderId` if needed. **The payload is minimal** — just what's needed for the "order failed" notification.

#### `basePayload()` — helper for placed/cancelled

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private Map<String, Object> basePayload(Order order) {` | Build the common "full order snapshot" payload | — |
| `List<Map<String, Object>> lines = new ArrayList<>();` | — | — |
| `for (OrderLine line : order.lines()) {` | Loop over lines | — |
| `Map<String, Object> lineMap = new LinkedHashMap<>();` | — | — |
| `lineMap.put("sku", line.sku());` | — | — |
| `lineMap.put("quantity", line.quantity());` | — | — |
| `lineMap.put("unitPriceMinor", line.unitPriceMinor());` | — | — |
| `lineMap.put("lineTotalMinor", line.lineTotalMinor());` | — | — |
| `lines.add(lineMap);` | — | — |
| `}` | — | — |
| `Map<String, Object> payload = new LinkedHashMap<>();` | — | — |
| `payload.put("orderId", order.id());` | — | — |
| `payload.put("customerRef", order.customerRef());` | — | — |
| `payload.put("status", order.status().name());` | — | — |
| `payload.put("lines", lines);` | **Nested lines array** | — |
| `payload.put("total", Map.of("amountMinor", order.totalAmountMinor(), "currency", order.currency()));` | **Nested total object** | **`Map.of`** = immutable map. `total.amountMinor` + `total.currency` — a nested shape |
| `payload.put("currency", order.currency());` | **Duplicate `currency` at top level** | **Honest observation:** `currency` appears both inside `total` and at the top level. **Redundant, but likely for consumer convenience** — a consumer that only cares about order-level currency can read `payload.currency` without drilling into `total`. **Not a bug, but slightly redundant schema.** This was probably chosen in Slice 19's contract for compatibility |
| `return payload;` | Return | — |
| `}` | — | — |

#### `build()` — the envelope builder

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private OutboxEvent build(Order order, String eventType, String schemaSubject, Map<String, Object> payload) {` | **Wrap payload in envelope + headers + outbox row** | — |
| `UUID eventId = UUID.randomUUID();` | **Fresh UUID per event** | **Not deterministic** — every event has a unique id. **Used for deduplication**: if the same event is delivered twice, consumers use `eventId` to dedup |
| `Instant now = clock.instant();` | **Timestamp** | — |
| `Map<String, Object> envelope = new LinkedHashMap<>();` | — | — |
| `envelope.put("eventId", eventId.toString());` | — | — |
| `envelope.put("eventType", eventType);` | — | — |
| `envelope.put("eventVersion", 1);` | **Event schema version** | **The envelope version** — distinct from the event name's `v1` suffix. **Honest note:** both the name (`orders.order.confirmed.v1`) AND the envelope field (`eventVersion: 1`) encode versioning. **Redundant?** Yes, but convention — the name is what consumers subscribe to, the field is what they parse. Keeping both in sync is a maintenance burden (bump both when changing) |
| `envelope.put("occurredAt", now.toString());` | — | — |
| `envelope.put("producer", "order-service");` | **Producer name** | **Identifies the source** — for debugging "which service produced this event?" |
| `envelope.put("aggregateType", "Order");` | **Aggregate type** | DDD terminology — an "Order" aggregate. **Used for routing** — consumers might subscribe to all `Order` events or a specific event type |
| `envelope.put("aggregateId", order.id());` | **Aggregate id = order id** | — |
| `envelope.put("correlationId", order.correlationId());` | **Correlation id** | Propagates the request's correlation id through the event chain |
| `envelope.put("causationId", null);` | **Causation id — null** | **Why null?** — would be the eventId of the event that caused this one. For a "root" event (initiated by an HTTP request), there's no causing event — null. **For saga-compensated events** (e.g., failed), the "cause" is the failure exception — not a Kafka event — so it's still null. **Honest observation:** the field is always null in this slice. A future slice might populate it (e.g., when a saga emits events triggered by other events) |
| `envelope.put("traceparent", null);` | **OpenTelemetry trace — null** | **Same as `causationId`** — the trace propagation wasn't implemented in this slice. **`traceparent`** is the W3C format: `00-<trace-id>-<span-id>-<flags>`. **Null** — the SDK would populate it once observability (Slice 39/43) is added. **For now, `correlationId` is the trace tie** |
| `envelope.put("schemaSubject", schemaSubject);` | **Schema subject** | **Duplicate of the schema subject in the headers below** — both the envelope and the headers carry it. **Consumer can read from either place.** Some Kafka consumers read only headers (cheaper); others read the envelope body |
| `envelope.put("payload", payload);` | **The actual payload** | Nested inside the envelope — consumers do `event.payload.orderId` |
| `try {` | Try serialization | — |
| `String payloadJson = objectMapper.writeValueAsString(envelope);` | **Serialize envelope to JSON** | The **full** JSON (envelope + payload) is what gets stored in the outbox's `payload` column |
| `Map<String, String> headers = new LinkedHashMap<>();` | **Headers map** | — |
| `headers.put("eventType", eventType);` | — | — |
| `headers.put("correlationId", order.correlationId());` | — | — |
| `headers.put("schemaSubject", schemaSubject);` | — | — |
| `String headersJson = objectMapper.writeValueAsString(headers);` | **Serialize headers** | Stored in `headers` column of outbox |
| `return new OutboxEvent(UUID.randomUUID(), eventId, eventType, order.id(), payloadJson, headersJson, now);` | **Build the OutboxEvent record** | **First arg = `UUID.randomUUID()`** — the **outbox row's own id** (distinct from `eventId`). **Why two UUIDs?** The outbox row id is internal DB bookkeeping (the `outbox.id` column); the `eventId` is the **business** identity shared with consumers. **If the outbox row is retried** (relay republishes), the `eventId` stays the same (consumers dedup), but the outbox row id could theoretically change — though in this code it's regenerated each time `build` is called (so on replay it would be a new outbox row with a new id and — **wait** — a new `eventId` too). **Honest note:** on replay (same logical event), this would generate a **new** `eventId` — which breaks dedup. **But** the outbox row is only inserted once per state transition (because the transition happens once — the transaction guards it). So this is fine in practice. If the outbox relay retries a Kafka publish, it uses the same outbox row (same `eventId`) — good. **The `eventId` is stable per outbox row.** |
| `} catch (RuntimeException ex) {` | Serialization failure | — |
| `throw new IllegalStateException("Failed to serialize outbox event", ex);` | **Throw `IllegalStateException`** | **Why not `CheckoutDependencyException`?** Because serialization is not a *downstream* failure — it's a bug in our code. `IllegalStateException` → 500 (via the exception handler's fallthrough). **Correct classification** |
| `}` | — | — |
| `}` | End method | — |
| `}` | End class | — |

### 🔑 Event contract summary (what the three key events look like)

**`orders.order.placed.v1`:**
```json
{
  "eventId": "uuid",
  "eventType": "orders.order.placed.v1",
  "eventVersion": 1,
  "occurredAt": "2026-12-16T10:00:00Z",
  "producer": "order-service",
  "aggregateType": "Order",
  "aggregateId": "ord_123",
  "correlationId": "corr-1",
  "causationId": null,
  "traceparent": null,
  "schemaSubject": "ecom.orders.v1-orders.order.placed.v1-value",
  "payload": {
    "orderId": "ord_123",
    "customerRef": "cust_saga",
    "status": "PENDING_PAYMENT",
    "lines": [{"sku": "SKU-SAGA-1", "quantity": 2, "unitPriceMinor": 1299, "lineTotalMinor": 2598}],
    "total": {"amountMinor": 2598, "currency": "USD"},
    "currency": "USD",
    "placedAt": "2026-12-16T10:00:00Z"
  }
}
```

**`orders.order.confirmed.v1`:**
```json
{
  "eventId": "uuid",
  "eventType": "orders.order.confirmed.v1",
  ...same envelope...,
  "payload": {
    "orderId": "ord_123",
    "paymentId": "pay_456",
    "customerRef": "cust_saga",
    "status": "CONFIRMED",
    "confirmedAt": "2026-12-16T10:00:01Z"
  }
}
```

**`orders.order.failed.v1`:**
```json
{
  ...same envelope...,
  "payload": {
    "orderId": "ord_123",
    "customerRef": "cust_saga",
    "status": "FAILED",
    "reasonCode": "PROVIDER_DECLINED",
    "failedStep": "PAYMENT",
    "failedAt": "2026-12-16T10:00:01Z"
  }
}
```

### ⚠️ Honest gaps / subtle risks

1. **`currency` duplicated** — `payload.total.currency` and `payload.currency` both exist. Redundant. **Not a bug** — likely intentional for consumer convenience in Slice 19's contract. But a schema change would need to update both.
2. **`causationId` and `traceparent` are always `null`** — the fields exist but aren't populated. **Future observability slice** would fill them. **For now**, correlation is via `correlationId` only.
3. **`eventVersion: 1` hard-coded** — a schema-breaking change would require bumping to `2` in this line AND the event name's `.v2` suffix. **Two places to update** — a maintenance foot-gun. A constant or a map would help.
4. **`schemaSubject` embedded twice** (envelope + headers) — redundant. **Consumers reading from headers** (cheaper) and **from body** (self-contained) both work. **Not a bug** — belt-and-suspenders design.
5. **`eventId` is regenerated on each `build()` call** — if `build()` is somehow called twice for the same logical event (unlikely — the outbox insert happens once in a transaction), two different `eventId`s would result. **In practice, safe** — the transaction guards. **But** if someone adds a code path that calls `orderConfirmed` twice for the same order (bug), the events would both be inserted (different `eventId`s) — consumers would see two confirmed events for one order. **`eventId` dedup wouldn't help** (different ids). **Mitigation:** `orders.order.confirmed.v1` consumers should dedup by `orderId` or check `status` — a **consumer-side responsibility**, not enforced here.
6. **`UUID.randomUUID()` for outbox row id** — regenerated on every `build()`. **If `build()` is called on a replay** (e.g., calling `orderConfirmed` twice on a re-confirmation), the second call would try to insert a new outbox row with a **new id** — but the `outbox.id` column is the primary key, so it would insert fine (different id). **Two confirmed events** — bug. **Guarded by transaction + state check** (`completeConfirmed` only calls `eventFactory.orderConfirmed` when the order is transitioning from `PENDING_PAYMENT` — the `else if (current.status() != CONFIRMED)` branch handles replays). **Effective protection.**
7. **No `getClass`-based schema validation** — the payload is a `Map<String, Object>`, not a typed POJO. **Trade-off:** flexibility vs type safety. **A POJO** (e.g., `OrderConfirmedPayload`) would catch typos at compile time (`payload.put("paymnetId", ...)` is a silent bug today). **Not used.** **The trade-off** — Map is simpler, POJO is safer. **For events across services, a POJO is the better choice** — future refactor candidate.
8. **`Clock` injection** — the `occurredAt` uses `clock.instant()`. **For tests**, `Clock.fixed(...)` gives deterministic time. **Good practice.** The tests in File 28.23 don't assert `occurredAt` — so freezing the clock isn't critical there. **But** a contract test for the event shape might want it.

---

## File 28.21 — `OrderRepository.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.outbox.OutboxEvent;

import java.util.Optional;

public interface OrderRepository {
    Optional<Order> findById(String orderId);

    Optional<Order> findByIdForUpdate(String orderId);

    Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey);

    void insert(Order order, OutboxEvent event);

    void updateCancellation(Order order, OutboxEvent event);

    void updateConfirmation(Order order, OutboxEvent event);

    void updateFailure(Order order, OutboxEvent event);
}
```

### 🧒 Plain-English "what this file is"

A **Java interface** — a contract saying "any implementation of `OrderRepository` must provide these 7 methods".

**The change in this slice** adds **two new methods**:
- `updateConfirmation(Order order, OutboxEvent event)`
- `updateFailure(Order order, OutboxEvent event)`

**Why an interface at all?**
1. **Testability** — you could mock `OrderRepository` in unit tests (though the code uses integration tests).
2. **Swappability** — theoretically you could swap the JDBC implementation for a JPA one, or an in-memory one.
3. **Documentation** — the interface is the *contract* — what the domain expects from persistence.

**Honest observation:** the interface has only one implementation (`JdbcOrderRepository`). The abstraction isn't strictly *needed*. **Trade-off:** if you only ever have one implementation, the interface adds a layer without benefit. **But** it keeps the domain layer (which uses `OrderRepository`) decoupled from the JDBC details — a `service` class can be unit-tested by mocking the interface.

### 🎭 Story to remember

**Story: "The Menu at the Warehouse"**
The **Order Service's business logic** doesn't care *how* orders are stored — it just says "save this order with this event", "find that order by id", etc.
The **`OrderRepository` interface is the menu** — a list of *capabilities* the storage must offer:
- "Find by ID" (`findById`)
- "Find by ID and lock the row" (`findByIdForUpdate`)
- "Find by customer + idempotency key" (`findByCustomerRefAndIdempotencyKey`)
- "Insert a new order + event" (`insert`)
- "Update to CANCELLED + event" (`updateCancellation`)
- **"Update to CONFIRMED + event" (`updateConfirmation`)** — NEW
- **"Update to FAILED + event" (`updateFailure`)** — NEW

**The Warehouse** (`JdbcOrderRepository`) is the *only* place that knows the menu is fulfilled via SQL. If the warehouse changes to use a different DB (or Redis, or whatever), the business logic still calls the same menu methods.

### Line-by-line annotations

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.repository;` | Package | — |
| `import com.example.ecommerce.order.domain.Order;` | Order | — |
| `import com.example.ecommerce.order.outbox.OutboxEvent;` | Outbox event | The `insert`/`update*` methods take an `OutboxEvent` — guaranteeing the state change and event are always paired |
| `import java.util.Optional;` | Optional | **`find*` methods return `Optional<Order>`** — forcing the caller to handle "not found" |
| `public interface OrderRepository {` | Interface declaration | — |
| `Optional<Order> findById(String orderId);` | Find by id | **Read without lock** — for `GET /v1/orders/{id}` |
| `Optional<Order> findByIdForUpdate(String orderId);` | **Find by id with row lock** | **`FOR UPDATE`** — the implementation does `SELECT ... FOR UPDATE`. **Used by `completeConfirmed` / `failInternal`** to serialize concurrent transitions on the same order. **Critical for correctness**: without this lock, two concurrent saga attempts could both read `PENDING_PAYMENT`, both try to confirm — one wins, the other gets `IllegalStateException` from optimistic lock. **With the lock**, the second blocks until the first commits — then reads the *new* state (CONFIRMED) — no-op |
| `Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey);` | **Idempotency lookup** | **The 2-tuple (customer, key) is the uniqueness scope** — the same customer can use the same key for a different order later? Or globally unique? **The DB likely has a UNIQUE constraint** on `(customer_ref, idempotency_key)` — so the same key per customer is one order. **Why 2-tuple?** Because different customers might use the same key (e.g., both use `"2026-01-01-order"`). **Isolating per-customer** prevents cross-customer collisions |
| `void insert(Order order, OutboxEvent event);` | **Insert order + lines + outbox** | **One method, one transaction** — order, lines, and placed event all atomic |
| `void updateCancellation(Order order, OutboxEvent event);` | **Cancel update + event** | — |
| `void updateConfirmation(Order order, OutboxEvent event);` | **⭐ NEW: confirm update + event** | **Added by this slice** — used by `CheckoutSagaStateService.completeConfirmed` |
| `void updateFailure(Order order, OutboxEvent event);` | **⭐ NEW: failure update + event** | **Added by this slice** — used by `CheckoutSagaStateService.failInternal` |
| `}` | End interface | — |

### 🔑 Why the interface methods are all `void` (except the `find*` methods)

**The pattern:** every `insert`/`update*` method takes an `Order` and an `OutboxEvent` and returns nothing.

**Why `void`?**
- **The caller knows the state** — after `insert`, the caller has the `Order` object it passed in (with all its fields). No need to return anything.
- **The `OutboxEvent` is built before the call** — the event factory produces it; the repository just persists it.
- **Failure is an exception** — if the insert fails (unique violation, etc.), an exception is thrown. **Not a return value.**

**Why `insert` and `update*` all take `OutboxEvent`?**
Because the repository method is the **only** place where state change and event emission are guaranteed together. **If the interface allowed `updateStatus(order)` without an event**, a caller could forget the event — creating a state change with no outbox row. **The signature forces the pairing.**

### ⚠️ Honest gaps / subtle risks

1. **No `updateStatus(Order, OrderStatus, OutboxEvent)`** — three separate methods (`updateCancellation`, `updateConfirmation`, `updateFailure`) — each for one status. **Could be one generic method.** **Why three?** — the naming is clearer at the call site. **Trade-off:** more methods to add when new statuses appear (e.g., `REFUNDED`). **Currently only 3 statuses need events** — fine.
2. **`findByIdForUpdate` implies transaction** — if called outside a transaction, the `FOR UPDATE` lock is released immediately (auto-commit). **The interface doesn't document this** — a caller might use `findByIdForUpdate` outside a `@Transactional` method and get no locking benefit. **A comment would help** — not present.
3. **No `delete` method** — orders are never deleted (only cancelled or failed). **By design** — order history should be preserved. **But** if a purge job (GDPR "right to be forgotten") ever needed to delete — not supported. **Future work.**
4. **No bulk queries** — `findByCustomerRef` (all orders for a customer) isn't exposed. **Only `findByCustomerRefAndIdempotencyKey`** — for idempotency lookups. **`GET /v1/orders` (list orders for a customer) isn't in this slice's API** — a future slice would add `listByCustomerRef` (with paging).
5. **`OutboxEvent` is a concrete class, not an interface** — tightly couples the repository to the outbox model. **In practice, fine** — the outbox is one thing.
6. **No version field in the method parameters** — `updateConfirmation(Order order, ...)` takes an `Order` which *contains* a `version` field. **The implementation** uses `order.version() - 1` as the expected version (see `JdbcOrderRepository.updateStatus`). **Subtle:** the `Order` object has *already been bumped* (version+1) by the state service — the repository reads `version - 1` to get "what version it should be in the DB before this update". **This is clever but a foot-gun** — if a caller passes an `Order` whose version wasn't bumped (e.g., a stale copy), the update would fail (version mismatch). **The signature doesn't document this requirement** — `// version must be already incremented` comment would help.

---

## File 28.22 — `JdbcOrderRepository.java`

### Original (verbatim) — preserved exactly


```java
package com.example.ecommerce.order.repository;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;

@Repository
public class JdbcOrderRepository implements OrderRepository {
    private static final String ORDER_COLUMNS = """
            id, customer_ref, status, total_amount_minor, currency, idempotency_key, request_hash,
            correlation_id, cancel_idempotency_key, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcOrderRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<Order> findById(String orderId) {
        return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ?", orderId);
    }

    @Override
    public Optional<Order> findByIdForUpdate(String orderId) {
        return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ? FOR UPDATE", orderId);
    }

    @Override
    public Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey) {
        return findOne("SELECT " + ORDER_COLUMNS
                + " FROM orders WHERE customer_ref = ? AND idempotency_key = ?", customerRef, idempotencyKey);
    }

    @Override
    public void insert(Order order, OutboxEvent event) {
        OffsetDateTime now = toOffsetDateTime(order.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO orders (
                            id, customer_ref, status, total_amount_minor, currency, idempotency_key,
                            request_hash, correlation_id, cancel_idempotency_key, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                order.id(), order.customerRef(), order.status().name(), order.totalAmountMinor(),
                order.currency(), order.idempotencyKey(), order.requestHash(), order.correlationId(),
                order.cancelIdempotencyKey(), now, toOffsetDateTime(order.updatedAt()), order.version());
        for (OrderLine line : order.lines()) {
            jdbcTemplate.update("""
                            INSERT INTO order_lines (
                                order_id, sku, quantity, unit_price_minor, currency, line_total_minor, created_at
                            ) VALUES (?, ?, ?, ?, ?, ?, ?)
                            """,
                    order.id(), line.sku(), line.quantity(), line.unitPriceMinor(), order.currency(),
                    line.lineTotalMinor(), now);
        }
        insertOutbox(event);
    }

    @Override
    public void updateCancellation(Order order, OutboxEvent event) {
        int updated = jdbcTemplate.update("""
                        UPDATE orders
                        SET status = ?, cancel_idempotency_key = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                order.status().name(), order.cancelIdempotencyKey(), toOffsetDateTime(order.updatedAt()),
                order.version(), order.id(), order.version() - 1);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for order " + order.id());
        }
        insertOutbox(event);
    }

    @Override
    public void updateConfirmation(Order order, OutboxEvent event) {
        updateStatus(order, event);
    }

    @Override
    public void updateFailure(Order order, OutboxEvent event) {
        updateStatus(order, event);
    }

    private void updateStatus(Order order, OutboxEvent event) {
        int updated = jdbcTemplate.update("""
                        UPDATE orders
                        SET status = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                order.status().name(), toOffsetDateTime(order.updatedAt()),
                order.version(), order.id(), order.version() - 1);
        if (updated != 1) {
            throw new IllegalStateException("Concurrent modification detected for order " + order.id());
        }
        insertOutbox(event);
    }

    private Optional<Order> findOne(String sql, Object... args) {
        List<OrderHeader> headers = jdbcTemplate.query(sql, (rs, rowNum) -> mapHeader(rs), args);
        if (headers.isEmpty()) {
            return Optional.empty();
        }
        OrderHeader header = headers.getFirst();
        List<OrderLine> lines = jdbcTemplate.query("""
                        SELECT sku, quantity, unit_price_minor, line_total_minor
                        FROM order_lines
                        WHERE order_id = ?
                        ORDER BY id
                        """,
                (rs, rowNum) -> new OrderLine(
                        rs.getString("sku"),
                        rs.getInt("quantity"),
                        rs.getLong("unit_price_minor"),
                        rs.getLong("line_total_minor")),
                header.id());
        return Optional.of(header.toOrder(lines));
    }

    private static OrderHeader mapHeader(ResultSet rs) throws SQLException {
        return new OrderHeader(
                rs.getString("id"),
                rs.getString("customer_ref"),
                OrderStatus.valueOf(rs.getString("status")),
                rs.getLong("total_amount_minor"),
                rs.getString("currency"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                rs.getString("cancel_idempotency_key"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private void insertOutbox(OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO outbox (
                            id, event_id, event_type, aggregate_id, payload, headers, created_at
                        ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                        """,
                event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }

    private record OrderHeader(
            String id,
            String customerRef,
            OrderStatus status,
            long totalAmountMinor,
            String currency,
            String idempotencyKey,
            String requestHash,
            String correlationId,
            String cancelIdempotencyKey,
            Instant createdAt,
            Instant updatedAt,
            long version) {

        Order toOrder(List<OrderLine> lines) {
            return new Order(id, customerRef, status, totalAmountMinor, currency, idempotencyKey,
                    requestHash, correlationId, cancelIdempotencyKey, createdAt, updatedAt, version, lines);
        }
    }
}
```

### 🧒 Plain-English "what this file is"

The **JDBC implementation** of `OrderRepository`. It does all the SQL for the `orders`, `order_lines`, and `outbox` tables — **atomically**.

**The methods, in plain language:**
1. **`findById(orderId)`** — `SELECT * FROM orders WHERE id = ?` + `SELECT * FROM order_lines WHERE order_id = ?` — return an `Order` or empty.
2. **`findByIdForUpdate(orderId)`** — same, but adds `FOR UPDATE` — locks the row until the transaction ends.
3. **`findByCustomerRefAndIdempotencyKey(cust, key)`** — `SELECT ... WHERE customer_ref = ? AND idempotency_key = ?` — for idempotency lookups.
4. **`insert(order, event)`** — `INSERT INTO orders` + `INSERT INTO order_lines` (one per line) + `INSERT INTO outbox` — **three SQL statements, one transaction**.
5. **`updateCancellation(order, event)`** — `UPDATE orders SET status='CANCELLED', cancel_idempotency_key=..., version=... WHERE id=? AND version=old` + `INSERT INTO outbox`.
6. **`updateConfirmation(order, event)`** — delegates to `updateStatus` — same as cancellation but without `cancel_idempotency_key`.
7. **`updateFailure(order, event)`** — delegates to `updateStatus` — same.

**The change in this slice** — **two new public methods** (`updateConfirmation`, `updateFailure`) and **one private helper** (`updateStatus`).

### 🎭 Story to remember

**Story: "The Warehouse Clerk's Ledger Update"**
The **Warehouse Clerk** (`JdbcOrderRepository`) maintains three ledgers:
- **`orders`** — one row per order, with a `version` number stamped on it
- **`order_lines`** — one row per line item in the order
- **`outbox`** — a queue of messages to send to other services

**For a new order (`insert`):**
1. Write the order into `orders` (version 0).
2. Write each line into `order_lines`.
3. Write the "placed" event into `outbox`.
**All three together** (in one transaction).

**For a state change (`updateConfirmation` / `updateFailure` / `updateCancellation`):**
1. **Check the version** — the clerk expects the DB row to be at `version = order.version() - 1` (one less than the caller's new value). If the DB row is at a *different* version, someone else changed it — the clerk **slams the ledger shut** (`throw new IllegalStateException`).
2. **Update the row** — `UPDATE orders SET status=?, updated_at=?, version=? WHERE id=? AND version=?` — the version in WHERE is the *old* version (`order.version() - 1`).
3. **Write the event** into `outbox`.
**Both together** (in one transaction).

**`findByIdForUpdate`**: the clerk **locks the page** (the `SELECT ... FOR UPDATE` row lock) so no other clerk can touch it until the transaction ends. **This is how the Notary (state service) ensures no concurrent confirmation attempts.**

### Line-by-line annotations

#### Package + imports

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `package com.example.ecommerce.order.repository;` | Package | — |
| `import com.example.ecommerce.order.domain.Order;` | Order | — |
| `import com.example.ecommerce.order.domain.OrderLine;` | Line | — |
| `import com.example.ecommerce.order.domain.OrderStatus;` | Status enum | — |
| `import com.example.ecommerce.order.outbox.OutboxEvent;` | Outbox event | — |
| `import org.springframework.jdbc.core.JdbcTemplate;` | Spring JDBC | Same as `CheckoutSagaRepository` (Turn 4) |
| `import org.springframework.stereotype.Repository;` | Marker | — |
| `import java.sql.ResultSet;` | — | — |
| `import java.sql.SQLException;` | — | — |
| `import java.time.Instant;` | — | — |
| `import java.time.OffsetDateTime;` | — | — |
| `import java.time.ZoneOffset;` | — | — |
| `import java.util.List;` | — | — |
| `import java.util.Optional;` | — | — |

#### Class + constant + constructor

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Repository` | Spring repository marker | — |
| `public class JdbcOrderRepository implements OrderRepository {` | **Implements the interface** | — |
| `private static final String ORDER_COLUMNS = """` | **Reusable column list** | **Same idea as `CheckoutSagaRepository.COLUMNS`** — one place for the column list. **If a migration adds a column, update here + `mapHeader`** |
| `id, customer_ref, status, total_amount_minor, currency, idempotency_key, request_hash,` | First line | — |
| `correlation_id, cancel_idempotency_key, created_at, updated_at, version` | Second line | — |
| `""";` | — | — |
| `private final JdbcTemplate jdbcTemplate;` | — | — |
| `public JdbcOrderRepository(JdbcTemplate jdbcTemplate) {` | Constructor | — |
| `this.jdbcTemplate = jdbcTemplate;` | — | — |
| `}` | — | — |

#### `findById` / `findByIdForUpdate` / `findByCustomerRefAndIdempotencyKey`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Override` | **Overrides interface method** | — |
| `public Optional<Order> findById(String orderId) {` | — | — |
| `return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ?", orderId);` | **Delegate to `findOne`** | **SQL string concatenation** with `ORDER_COLUMNS` constant |
| `}` | — | — |
| `@Override` | — | — |
| `public Optional<Order> findByIdForUpdate(String orderId) {` | — | — |
| `return findOne("SELECT " + ORDER_COLUMNS + " FROM orders WHERE id = ? FOR UPDATE", orderId);` | **Adds `FOR UPDATE`** | **The row lock** — Postgres acquires a row-level lock until the transaction ends. **Requires transaction** (via `@Transactional` in `CheckoutSagaStateService`) — outside a transaction, the lock is released immediately after the query |
| `}` | — | — |
| `@Override` | — | — |
| `public Optional<Order> findByCustomerRefAndIdempotencyKey(String customerRef, String idempotencyKey) {` | — | — |
| `return findOne("SELECT " + ORDER_COLUMNS` | — | — |
| `+ " FROM orders WHERE customer_ref = ? AND idempotency_key = ?", customerRef, idempotencyKey);` | **2-parameter WHERE** | **The idempotency lookup** — if this returns a row, the client's key was already used for this customer |
| `}` | — | — |

#### `insert()` — the 3-statement atomic insert

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Override` | — | — |
| `public void insert(Order order, OutboxEvent event) {` | Insert order + lines + outbox | — |
| `OffsetDateTime now = toOffsetDateTime(order.createdAt());` | **Reusable timestamp** | **One timestamp for all 3 inserts** — consistent `created_at` across order, lines, outbox |
| `jdbcTemplate.update("""` | **Statement 1: orders** | — |
| `INSERT INTO orders (` | — | — |
| `id, customer_ref, status, total_amount_minor, currency, idempotency_key,` | — | — |
| `request_hash, correlation_id, cancel_idempotency_key, created_at, updated_at, version` | — | **12 columns** — matches the `Order` fields 1:1 |
| `) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)` | **12 placeholders** | — |
| `""",` | — | — |
| `order.id(), order.customerRef(), order.status().name(), order.totalAmountMinor(),` | Params 1-4 | **`.name()`** — enum → String |
| `order.currency(), order.idempotencyKey(), order.requestHash(), order.correlationId(),` | Params 5-8 | — |
| `order.cancelIdempotencyKey(), now, toOffsetDateTime(order.updatedAt()), order.version());` | Params 9-12 | **`cancelIdempotencyKey` is null at insert time** — cancellation hasn't happened. **Version=0** (from the freshly constructed Order) |
| `for (OrderLine line : order.lines()) {` | **Loop over lines** | — |
| `jdbcTemplate.update("""` | **Statement 2 (repeated): order_lines** | — |
| `INSERT INTO order_lines (` | — | — |
| `order_id, sku, quantity, unit_price_minor, currency, line_total_minor, created_at` | — | — |
| `) VALUES (?, ?, ?, ?, ?, ?, ?)` | 7 placeholders | — |
| `""",` | — | — |
| `order.id(), line.sku(), line.quantity(), line.unitPriceMinor(), order.currency(),` | Params 1-5 | **`order.currency()`** — currency is at the order level, so each line inherits it. **Not `line.currency()`** — `OrderLine` doesn't have a currency field |
| `line.lineTotalMinor(), now);` | Params 6-7 | **`now`** — same timestamp as the order |
| `}` | — | — |
| `insertOutbox(event);` | **Statement 3: outbox** | — |
| `}` | — | — |

**Atomicity note:** All 3 statements run in the **same transaction** (the caller `OrderService.createOrder` is `@Transactional`, per the pipeline). **If any fails, all roll back** — no orphan lines, no outbox event without order. **The `@Transactional` annotation is on the *caller***, not on this method — the repository method is *called within* the transaction.

#### `updateCancellation()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Override` | — | — |
| `public void updateCancellation(Order order, OutboxEvent event) {` | — | — |
| `int updated = jdbcTemplate.update("""` | **Statement 1: update orders** | — |
| `UPDATE orders` | — | — |
| `SET status = ?, cancel_idempotency_key = ?, updated_at = ?, version = ?` | **4 SET columns** | **`cancel_idempotency_key`** is set here (unlike `updateStatus` which doesn't touch it). **This is why `updateCancellation` is separate from `updateStatus`** — the cancel path writes an extra column |
| `WHERE id = ? AND version = ?` | **Optimistic lock WHERE** | — |
| `""",` | — | — |
| `order.status().name(), order.cancelIdempotencyKey(), toOffsetDateTime(order.updatedAt()),` | Params 1-3 | — |
| `order.version(), order.id(), order.version() - 1);` | Params 4-6 | **`order.version() - 1`** — **the expected old version**. **Why `-1`?** Because the caller (`OrderService.cancelOrder`) created a *new* `Order` with `version + 1` — so the DB row should still be at `version - 1`. **The subtraction encodes "this update is expected to move version from old to old+1"** |
| `if (updated != 1) {` | **Row-count check** | — |
| `throw new IllegalStateException("Concurrent modification detected for order " + order.id());` | **Throw on conflict** | **Two concurrent updates** — the loser sees `updated == 0` and throws. **Note:** the exception is **not caught anywhere** — it propagates as 500. **Gap for future — retry logic.** Same as `CheckoutSagaRepository.update` |
| `}` | — | — |
| `insertOutbox(event);` | **Statement 2: outbox** | — |
| `}` | — | — |

#### `updateConfirmation()` / `updateFailure()` — ⭐ NEW ⭐

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@Override` | — | — |
| `public void updateConfirmation(Order order, OutboxEvent event) {` | **⭐ NEW** | — |
| `updateStatus(order, event);` | **Delegate** | **Same SQL as failure** — just the status value differs |
| `}` | — | — |
| `@Override` | — | — |
| `public void updateFailure(Order order, OutboxEvent event) {` | **⭐ NEW** | — |
| `updateStatus(order, event);` | **Delegate** | — |
| `}` | — | — |

**Why two methods when they both call `updateStatus`?** Because:
1. **The interface (`OrderRepository`) defines them separately** — for readability at the call site.
2. **In the future, they might diverge** — e.g., confirmation might set a `confirmed_at` column (not currently present), failure might set `failed_at`. **Right now they're identical**, but the *naming* documents *intent*.

#### `updateStatus()` — the private helper

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private void updateStatus(Order order, OutboxEvent event) {` | **Shared update SQL** | — |
| `int updated = jdbcTemplate.update("""` | — | — |
| `UPDATE orders` | — | — |
| `SET status = ?, updated_at = ?, version = ?` | **3 SET columns** | **Only status, updated_at, version** — no `cancel_idempotency_key`. **This is the difference from `updateCancellation`** |
| `WHERE id = ? AND version = ?` | **Optimistic lock** | — |
| `""",` | — | — |
| `order.status().name(), toOffsetDateTime(order.updatedAt()),` | Params 1-2 | — |
| `order.version(), order.id(), order.version() - 1);` | Params 3-5 | **Same `version - 1` pattern** |
| `if (updated != 1) {` | — | — |
| `throw new IllegalStateException("Concurrent modification detected for order " + order.id());` | — | — |
| `}` | — | — |
| `insertOutbox(event);` | — | — |
| `}` | — | — |

#### `findOne()` — load header + lines

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private Optional<Order> findOne(String sql, Object... args) {` | **Load order + lines** | **`Object... args`** — varargs for the SQL parameters. **Used by all 3 find methods** with different SQL |
| `List<OrderHeader> headers = jdbcTemplate.query(sql, (rs, rowNum) -> mapHeader(rs), args);` | **Load order header row** | **`mapHeader(rs)`** — partial mapping (no lines yet) |
| `if (headers.isEmpty()) {` | **Not found?** | — |
| `return Optional.empty();` | — | — |
| `}` | — | — |
| `OrderHeader header = headers.getFirst();` | **`getFirst()`** — Java 21 API on `List` (Stream.toList / List.getFirst was added in Java 21) | — |
| `List<OrderLine> lines = jdbcTemplate.query("""` | **Load lines** | — |
| `SELECT sku, quantity, unit_price_minor, line_total_minor` | **Only 4 columns** | **`order_id`, `currency`, `created_at` are NOT selected** — they're already in the header. **Optimization** — smaller payload |
| `FROM order_lines` | — | — |
| `WHERE order_id = ?` | — | — |
| `ORDER BY id` | **Deterministic order** | **Why `ORDER BY id`?** — for tests and UI consistency. **Without ORDER BY**, the DB may return lines in arbitrary order — a source of flaky tests |
| `""",` | — | — |
| `(rs, rowNum) -> new OrderLine(` | **Inline RowMapper** | **No dedicated class** — constructs `OrderLine` directly from `ResultSet` |
| `rs.getString("sku"),` | — | — |
| `rs.getInt("quantity"),` | — | — |
| `rs.getLong("unit_price_minor"),` | — | — |
| `rs.getLong("line_total_minor")),` | — | — |
| `header.id());` | **`order_id` parameter** | — |
| `return Optional.of(header.toOrder(lines));` | **`header.toOrder(lines)`** — combines header + lines into a full `Order` | **The `OrderHeader` record has a `toOrder` method** — see below |
| `}` | — | — |

#### `mapHeader()` — partial mapping

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private static OrderHeader mapHeader(ResultSet rs) throws SQLException {` | **Map header columns** | — |
| `return new OrderHeader(` | — | — |
| `rs.getString("id"),` | — | — |
| `rs.getString("customer_ref"),` | — | — |
| `OrderStatus.valueOf(rs.getString("status")),` | **Enum parse** | — |
| `rs.getLong("total_amount_minor"),` | — | — |
| `rs.getString("currency"),` | — | — |
| `rs.getString("idempotency_key"),` | — | — |
| `rs.getString("request_hash"),` | — | — |
| `rs.getString("correlation_id"),` | — | — |
| `rs.getString("cancel_idempotency_key"),` | — | — |
| `toInstant(rs.getObject("created_at", OffsetDateTime.class)),` | — | — |
| `toInstant(rs.getObject("updated_at", OffsetDateTime.class)),` | — | — |
| `rs.getLong("version"));` | — | — |
| `}` | — | — |

#### `insertOutbox()` — the shared outbox insert

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private void insertOutbox(OutboxEvent event) {` | **Insert one outbox row** | **Called by `insert`, `updateCancellation`, `updateStatus`** — shared across all state transitions |
| `jdbcTemplate.update("""` | — | — |
| `INSERT INTO outbox (` | — | — |
| `id, event_id, event_type, aggregate_id, payload, headers, created_at` | **7 columns** | — |
| `) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)` | **`?::jsonb`** | **Postgres-specific** — casts the string parameter to `jsonb` (binary JSON). **Without the cast**, Postgres would treat the JSON as a text field (still valid, but less efficient and prevents JSON operations). **The `payload` and `headers` columns are `jsonb` type** — the cast is required to insert a String into a jsonb column. **Without `::jsonb`**, Postgres would error with a type mismatch |
| `""",` | — | — |
| `event.id(), event.eventId(), event.eventType(), event.aggregateId(),` | Params 1-4 | **`event.id()`** — the outbox row id (UUID); **`event.eventId()`** — the business event id (also UUID). **Two separate UUIDs** — see `build()` in File 28.20 |
| `event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));` | Params 5-7 | **The JSON strings** — already serialized by `OrderEventFactory` |
| `}` | — | — |

#### Time conversion

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private static OffsetDateTime toOffsetDateTime(Instant instant) {` | **Instant → OffsetDateTime** | — |
| `return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);` | **Force UTC** | Same as `CheckoutSagaRepository` |
| `}` | — | — |
| `private static Instant toInstant(OffsetDateTime value) {` | **OffsetDateTime → Instant** | — |
| `return value == null ? null : value.toInstant();` | **Null-safe** | Same as `CheckoutSagaRepository` |
| `}` | — | — |

#### `OrderHeader` — private record

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private record OrderHeader(` | **Intermediate record** | **Why an intermediate record?** — the `Order` record has 13 fields (12 header + `lines`). But `mapHeader` doesn't have the lines yet (they come from a separate query). **The `OrderHeader` record** holds the 12 fields, and `toOrder(lines)` combines it with lines to build the full `Order` |
| `String id,` | — | — |
| `String customerRef,` | — | — |
| `OrderStatus status,` | — | — |
| `long totalAmountMinor,` | — | — |
| `String currency,` | — | — |
| `String idempotencyKey,` | — | — |
| `String requestHash,` | — | — |
| `String correlationId,` | — | — |
| `String cancelIdempotencyKey,` | — | — |
| `Instant createdAt,` | — | — |
| `Instant updatedAt,` | — | — |
| `long version) {` | — | — |
| `Order toOrder(List<OrderLine> lines) {` | **Combine header + lines** | **Method on the record** — takes the lines and produces a full `Order` |
| `return new Order(id, customerRef, status, totalAmountMinor, currency, idempotencyKey,` | — | — |
| `requestHash, correlationId, cancelIdempotencyKey, createdAt, updatedAt, version, lines);` | **13-arg constructor** | **The `Order` record constructor** — all fields in order |
| `}` | — | — |
| `}` | End record | — |
| `}` | End class | — |

**Why `OrderHeader` at all?** — **because an `Order` is a 2-table join** (orders + order_lines). The repository can't construct a full `Order` from one `ResultSet` row. The `OrderHeader` record lets the code do:
1. Query orders → `List<OrderHeader>`
2. For the found header, query order_lines → `List<OrderLine>`
3. Combine via `header.toOrder(lines)`

**An alternative design** — one SQL with a JOIN, then group rows in Java. **Trade-off:** the JOIN approach is one query (fewer roundtrips) but more complex mapping. **Two-query approach is simpler, and at this scale (usually < 20 lines per order), the extra roundtrip is negligible.** **A good honest trade-off.**

### 🔑 The `version - 1` pattern (the subtle one)

**The pattern in every update method:**
```java
WHERE id = ? AND version = ?
// binds order.id(), order.version() - 1
```

**Why `-1`?** The caller passed a **new** `Order` object whose `version` has **already been incremented** (`order.version() + 1` at the caller site — see `CheckoutSagaStateService.completeConfirmed`). The **database row** still has the old version (`order.version() - 1`). So:
- **Old version** (what the DB has) = `order.version() - 1`
- **New version** (what we're setting) = `order.version()`

**The optimistic-lock check:** if the DB row's `version` is not equal to `order.version() - 1`, the `WHERE` clause matches zero rows → `updated != 1` → `IllegalStateException`.

**The foot-gun:** if a caller passes an `Order` whose version is `N` (not `N+1`), the update would look for `version = N-1` in the DB — which wouldn't match (the DB has `N`). **The update fails, but the exception would look mysterious.** The signature doesn't document this requirement. **A `@param` Javadoc** like `order must have version already incremented` would help.

### 🔑 Why `insert` doesn't have the `version - 1` issue

**Because the freshly created order has version 0.** The `INSERT` doesn't need a `WHERE version = ...` clause — it's a new row, no conflict possible. **The `version` column is set to `order.version()` (= 0)** — the initial value.

### ⚠️ Honest gaps / subtle risks

1. **`findOne` doesn't return the whole order if lines are missing** — if the header exists but the lines query returns empty (data corruption), `header.toOrder([])` builds an `Order` with no lines. **The `totalAmountMinor` would still be set**, but the `lines` list would be empty — inconsistent. **Should this throw?** — argue for it: an order with no lines is a bug. **Currently** returns the empty-lines order. **Defensive fix:** `if (lines.isEmpty()) throw ...` — not done.
2. **Two-query approach** — a window between the header query and the lines query where another transaction could modify lines. **In practice, lines are immutable** — no update path for `order_lines` (there's no `UPDATE order_lines` anywhere). **So the window is safe.** **But** — no explicit immutability protection. A future "add line to order" feature would need to consider this.
3. **`updateCancellation` and `updateStatus` duplicate the `updated != 1` check** — could extract a shared helper. **Small duplication** — acceptable.
4. **`updateStatus` has no `cancel_idempotency_key` param** — so cancellation (which sets it) uses `updateCancellation`, not `updateStatus`. **Correct** — but a reader must remember this distinction. **A comment on `updateCancellation`** like `// Sets cancel_idempotency_key too` would help. **Not present.**
5. **No `findAllByCustomerRef`** — cannot list a customer's orders. **Not in this slice's API.**
6. **`ORDER BY id` in lines query** — relies on `id` being monotonically increasing (usually the case for identity columns). **If `id` is a UUID** (unlikely for line rows), ordering would be arbitrary. **Assuming identity/sequence id** — safe for typical schema. **Not documented.**
7. **`?::jsonb` casts** — Postgres-specific syntax. **If the DB changes to MySQL/Oracle**, this breaks (MySQL uses `CAST(? AS JSON)`). **The slice is Postgres-only** — acceptable. **A `@see` comment** would document this. **Not present.**
8. **No batch insert for lines** — the `for` loop inserts lines one by one (`jdbcTemplate.update` in a loop). **For orders with 50+ lines, that's 50+ roundtrips** — slow. **Optimization: `jdbcTemplate.batchUpdate(...)`** — one roundtrip for all lines. **Not done.** **At 1-10 lines per order, negligible.** **At 100+ lines, slow.**
9. **`insert` doesn't insert into `outbox` before lines** — order is: order → lines → outbox. **If lines insert fails halfway** (e.g., after inserting 2 of 5 lines), the transaction rolls back — no lines inserted. **Safe** because of transaction. **But** the ordering itself — should outbox be inserted *first* or *last*? **Either works within a transaction** — the transaction commits atomically. **The "last" placement** ensures the outbox event is only created after all lines are inserted — a minor logical ordering. **Doesn't matter for atomicity.**
10. **No unique constraint enforcement in SQL** — the `UNIQUE(customer_ref, idempotency_key)` constraint is presumably in the DB schema (from an earlier migration). **If two concurrent POSTs arrive with the same key**, one `insert` would fail with a unique violation. **The `OrderService.createOrder` presumably catches this** and re-reads the existing order. **Not visible in this slice's files** — assumption.
11. **`findByIdForUpdate` outside a transaction** — locks acquired by `FOR UPDATE` are released immediately if there's no explicit transaction (auto-commit). **If a caller forgets `@Transactional`**, the lock gives no protection. **The interface doesn't warn** — a documentation gap. **The `CheckoutSagaStateService` has `@Transactional` on the methods that call this** — so the current usage is correct. **Future callers beware.**

---

## File 28.23 — `OrderServiceIntegrationTests.java` (truncated in the source document)

**⚠️ Honesty note — IMPORTANT:** In the source document provided to me, **this file is truncated** — the file content ends mid-line at:
```
assertEquals("cust_security_a", JsonPath.read(customerAGet
[file content end]
```
The full file (which continues beyond what I was given) is not available for me to reproduce. **I preserve the truncated portion verbatim as it appears in the source**, and explain what's visible. **I do not invent or fabricate the missing content.** If you have the complete file, paste it in a follow-up and I will complete the annotations for the remainder.

### Original (verbatim, as provided) — preserved exactly

**ORIGINAL (verbatim, truncated as in source):**

```java
package com.example.ecommerce.order;

import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.BeforeAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.URLEncoder;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.List;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.checkout.saga.enabled=false"})
class OrderServiceIntegrationTests {
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "orders-proof";
    private static final String AUDIENCE = "order-service";
    private static final String ADMIN_CUSTOMER_REF = "cust_admin_001";

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    private static final class KeycloakContainer extends GenericContainer<KeycloakContainer> {
        KeycloakContainer() {
            super(DockerImageName.parse(KEYCLOAK_IMAGE));
            addEnv("KC_BOOTSTRAP_ADMIN_USERNAME", "admin");
            addEnv("KC_BOOTSTRAP_ADMIN_PASSWORD", "admin");
            setCommand("start-dev");
            addExposedPort(8080);
            setWaitStrategy(Wait.forLogMessage(".*Listening on: http://0.0.0.0:8080.*", 1)
                    .withStartupTimeout(Duration.ofSeconds(120)));
        }
    }

    static KeycloakContainer KEYCLOAK = new KeycloakContainer();
    static String adminToken;
    static String customerAToken;
    static String customerBToken;
    static String auditorToken;
    static String writerOnlyToken;
    static String wrongAudienceToken;

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        POSTGRES.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "orders.write");
        createClientScope(adminAccessToken, "orders.read.own");
        createClientScope(adminAccessToken, "orders.read.all");
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("orders.write", "orders.read.own", "orders.read.all"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_CUSTOMER_REF, "admin-pass");
        createUser(adminAccessToken, "cust_security_a", "customer-a-pass");
        createUser(adminAccessToken, "cust_security_b", "customer-b-pass");
        createUser(adminAccessToken, "cust_auditor", "auditor-pass");
        createUser(adminAccessToken, "cust_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, ADMIN_CUSTOMER_REF, "admin-pass",
                "openid orders.write orders.read.own orders.read.all");
        customerAToken = passwordToken(AUDIENCE, "cust_security_a", "customer-a-pass",
                "openid orders.write orders.read.own");
        customerBToken = passwordToken(AUDIENCE, "cust_security_b", "customer-b-pass",
                "openid orders.write orders.read.own");
        auditorToken = passwordToken(AUDIENCE, "cust_auditor", "auditor-pass", "openid orders.read.all");
        writerOnlyToken = passwordToken(AUDIENCE, "cust_writer", "writer-pass", "openid orders.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_CUSTOMER_REF, "admin-pass", "openid");
    }

    @DynamicPropertySource
    static void datasourceAndSecurityProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        POSTGRES.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private JdbcTemplate jdbcTemplate;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() throws Exception {
        String payload = """
                {
                  "customerRef": "cust_admin_001",
                  "currency": "USD",
                  "lines": [
                    {"sku": "SKU-001", "quantity": 2, "unitPriceMinor": 1299},
                    {"sku": "SKU-002", "quantity": 1, "unitPriceMinor": 500}
                  ]
                }
                """;
        HttpResponse<String> first = post("/v1/orders", "idem-create-1", "corr-create-1", payload);
        assertEquals(201, first.statusCode(), first.body());
        assertEquals("corr-create-1", first.headers().firstValue("X-Correlation-Id").orElse(null));
        String orderId = JsonPath.read(first.body(), "$.orderId");
        assertTrue(orderId.startsWith("ord_"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(first.body(), "$.status"));
        assertEquals(3098, ((Number) JsonPath.read(first.body(), "$.totalAmountMinor")).intValue());
        assertEquals("USD", JsonPath.read(first.body(), "$.currency"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM orders WHERE id = ?", Integer.class, orderId));
        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM order_lines WHERE order_id = ?", Integer.class, orderId));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'orders.order.placed.v1'",
                Integer.class, orderId));
        String outboxPayload = jdbcTemplate.queryForObject(
                "SELECT payload::text FROM outbox WHERE aggregate_id = ?", String.class, orderId);
        assertTrue(outboxPayload.contains("orders.order.placed.v1"));
        assertTrue(outboxPayload.contains(orderId));
        assertNotNull(jdbcTemplate.queryForObject(
                "SELECT JSONB_TYPEOF(payload) FROM outbox WHERE aggregate_id = ?", String.class, orderId));

        HttpResponse<String> replay = post("/v1/orders", "idem-create-1", "corr-replay-1", payload);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(orderId, JsonPath.read(replay.body(), "$.orderId"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM orders WHERE customer_ref = 'cust_admin_001'", Integer.class));

        HttpResponse<String> conflict = post("/v1/orders", "idem-create-1", "corr-conflict-1", """
                {
                  "customerRef": "cust_admin_001",
                  "currency": "USD",
                  "lines": [{"sku": "SKU-999", "quantity": 1, "unitPriceMinor": 1}]
                }
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void getOrderAndCancelOrderWriteOutboxEventAndRespectState() throws Exception {
        HttpResponse<String> created = postWithToken("/v1/orders", "idem-cancel-1", customerAToken,
                "corr-cancel-1", """
                {
                  "customerRef": "cust_security_a",
                  "currency": "EUR",
                  "lines": [{"sku": "SKU-003", "quantity": 1, "unitPriceMinor": 1500}]
                }
                """);
        assertEquals(201, created.statusCode(), created.body());
        String orderId = JsonPath.read(created.body(), "$.orderId");

        HttpResponse<String> fetched = getWithToken("/v1/orders/" + orderId, customerAToken);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals(orderId, JsonPath.read(fetched.body(), "$.orderId"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(fetched.body(), "$.status"));

        HttpResponse<String> cancelled = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-1", customerAToken, "corr-cancel-action",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, cancelled.statusCode(), cancelled.body());
        assertEquals("CANCELLED", JsonPath.read(cancelled.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(cancelled.body(), "$.version")).longValue());

        HttpResponse<String> replay = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-1", customerAToken, "corr-cancel-action",
                "{\"reason\":\"CUSTOMER_REQUEST\"}");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals("CANCELLED", JsonPath.read(replay.body(), "$.status"));

        assertEquals(2, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ?", Integer.class, orderId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE aggregate_id = ? AND event_type = 'orders.order.cancelled.v1'
                """, Integer.class, orderId));
        String cancelPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'orders.order.cancelled.v1'
                """, String.class, orderId);
        assertTrue(cancelPayload.contains("CUSTOMER_REQUEST"));

        HttpResponse<String> conflict = postWithToken("/v1/orders/" + orderId + "/cancel",
                "idem-cancel-action-2", customerAToken, "corr-cancel-action",
                "{\"reason\":\"OTHER\"}");
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("ORDER_STATE_CONFLICT", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"customerRef":"cust_admin_001","currency":"USD",
                         "lines":[{"sku":"S","quantity":1,"unitPriceMinor":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));
        assertNotNull(JsonPath.read(missingHeader.body(), "$.correlationId"));

        HttpResponse<String> invalid = post("/v1/orders", "idem-validation-1", "corr-validation-1", """
                {"customerRef":"cust_admin_001","currency":"usd","lines":[]}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/orders/ord_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("ORDER_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));

        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));

        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("order-service"));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndOrderOwnership() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders/ord_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/orders/ord_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/orders/ord_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> customerACreated = postWithToken("/v1/orders", "secure-cust-a-1",
                customerAToken, "corr-secure-a-1", """
                        {"customerRef":"cust_security_a","currency":"USD",
                         "lines":[{"sku":"SKU-SEC-A","quantity":1,"unitPriceMinor":100}]}
                        """);
        assertEquals(201, customerACreated.statusCode(), customerACreated.body());
        String orderId = JsonPath.read(customerACreated.body(), "$.orderId");

        HttpResponse<String> customerAGet = getWithToken("/v1/orders/" + orderId, customerAToken);
        assertEquals(200, customerAGet.statusCode(), customerAGet.body());
        assertEquals("cust_security_a", JsonPath.read(customerAGet
[file content end — TRUNCATED IN SOURCE]
```

### 🧒 Plain-English "what this file is"

The **integration test suite** for the order service. It's a **JUnit 5** test class that:

1. **Spins up two real containers** at class load time: Postgres (for the DB) and Keycloak (for auth).
2. **Configures Keycloak** with realms, clients, scopes, users — via HTTP admin API calls.
3. **Injects properties** into the Spring test context — pointing at the test containers.
4. **Runs 4+ test methods**, each exercising a specific end-to-end flow via real HTTP against the running Spring Boot app.

**The change in this slice** is the `@SpringBootTest` annotation's `properties` — adding `"ecommerce.checkout.saga.enabled=false"`.

**Why disable the saga for these tests?**
- These tests were written **before** the saga existed. They test **order persistence, validation, security, and cancellation** — not checkout orchestration.
- **If the saga were enabled**, the `createOrder` call would try to make HTTP calls to `inventory-service` and `payment-service` — which **aren't running** in this test setup (only Postgres + Keycloak containers). The tests would fail with `NETWORK_ERROR`.
- **Disabling the saga** via `ecommerce.checkout.saga.enabled=false` makes `orchestrateIfEnabled` return the order immediately — keeping these tests focused on their original scope.

**The new saga-specific tests** (in `verify_checkout_saga.py`) are separate — they use the real running inventory and payment services.

### 🎭 Story to remember

**Story: "The Old Guard Training Manual"**
The **Old Guard** (existing tests) were written before the saga existed. They drill four specific skills:
1. **"Create an order and verify it's persisted"** — the order goes in the DB, lines go in, placed event goes in the outbox. Replays are idempotent. Conflicting keys → 409.
2. **"Fetch and cancel an order"** — get returns the current state, cancel updates to `CANCELLED`, outbox gets a cancel event, replaying the cancel is a no-op, cancelling an already-cancelled order → 409.
3. **"Validation, not-found, health"** — missing header → 400, invalid body → 400, unknown order → 404, `/health/live`, `/health/ready`, `/actuator/info` all respond.
4. **"Security"** — no token → 401, invalid token → 401, wrong audience → 401, cross-customer access → 403.

**The New Boss (saga) arrives.** The Old Guard would now try to call inventory and payment (which don't exist in their training ground). **Solution:** insert a **"saga OFF" toggle** (`ecommerce.checkout.saga.enabled=false`) in the training ground. The Old Guard doesn't see the saga at all — **keeps doing exactly what it always did**.
**The saga has its own tests** (the Python driver from Turn 2) — running separately, with real inventory and payment services.

### Line-by-line annotations (of the visible portion)

#### Class declaration + properties

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,` | **Boot the whole Spring app on a random port** | `RANDOM_PORT` — picks a free port at test start. **Why random?** Avoids conflicts with the running `OrderServiceIntegrationTests` (if multiple test classes run in parallel) or with the dev app on 8080. **`WebEnvironment.RANDOM_PORT`** — real servlet container (embedded Tomcat), not a mocked `MockMvc`. **This is an *integration* test** — real HTTP |
| `properties = {"ecommerce.outbox.kafka.scheduling-enabled=false", "ecommerce.checkout.saga.enabled=false"})` | **⭐ THE SLICE'S CHANGE ⭐** | **Two properties:**
- **`ecommerce.outbox.kafka.scheduling-enabled=false`** — **existing** (from Slice ~24) — disables the Kafka relay background task. **Because Kafka isn't running** in this test setup.
- **`ecommerce.checkout.saga.enabled=false`** — **NEW in this slice** — disables saga orchestration. **Because inventory/payment aren't running.**
**Both** prevent the tests from trying to call external things |
| `class OrderServiceIntegrationTests {` | **`class` not `public class`** | **JUnit 5 allows package-private test classes.** **Why?** — the test class doesn't need to be public. **Simpler.** Also: newer Spring Boot tests often use package-private to reduce visibility |

**The `@SpringBootTest` annotation with `properties` is the *entire* change** — no existing test methods were modified. **That's the point of a feature flag.**

#### Keycloak container setup

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `private static final String KEYCLOAK_IMAGE =` | **Keycloak image digest** | **Pinned by SHA** — same image as in File 28.2's shell script |
| `"quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";` | Same digest | — |
| `private static final String REALM = "orders-proof";` | **Realm name** | **`orders-proof`** — a different realm from the saga's `ecommerce` realm. **These tests don't need the saga realm** — they use the existing order realm |
| `private static final String AUDIENCE = "order-service";` | Audience | — |
| `private static final String ADMIN_CUSTOMER_REF = "cust_admin_001";` | Default customer | — |
| `static final PostgreSQLContainer POSTGRES =` | **Postgres container** | **`static final`** — shared across tests. **Started in the static initializer** |
| `new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));` | Postgres 18.7 | — |
| `private static final class KeycloakContainer extends GenericContainer<KeycloakContainer> {` | **Custom Keycloak container** | **Why extend `GenericContainer`?** — to set Keycloak-specific env vars and wait strategy in the constructor. **Encapsulates** the Keycloak setup |
| `KeycloakContainer() {` | Constructor | — |
| `super(DockerImageName.parse(KEYCLOAK_IMAGE));` | Parent with image | — |
| `addEnv("KC_BOOTSTRAP_ADMIN_USERNAME", "admin");` | Admin username | — |
| `addEnv("KC_BOOTSTRAP_ADMIN_PASSWORD", "admin");` | Admin password | — |
| `setCommand("start-dev");` | **Dev mode** | — |
| `addExposedPort(8080);` | Port 8080 | — |
| `setWaitStrategy(Wait.forLogMessage(".*Listening on: http://0.0.0.0:8080.*", 1)` | **Wait for this log line** | **`forLogMessage`** — waits for the container's log to contain the pattern. **`1`** = "matched 1 time". **`.withStartupTimeout(Duration.ofSeconds(120))`** — 2-minute timeout |
| `.withStartupTimeout(Duration.ofSeconds(120)));` | Timeout | — |
| `}` | — | — |
| `}` | End container class | — |

#### Static state + container start

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `static KeycloakContainer KEYCLOAK = new KeycloakContainer();` | **Keycloak instance** | `static` — shared |
| `static String adminToken;` | Token for admin user | **Set in `configureKeycloak()`** — `@BeforeAll` |
| `static String customerAToken;` | Token for customer A | — |
| `static String customerBToken;` | Token for customer B | — |
| `static String auditorToken;` | Token with `orders.read.all` only | — |
| `static String writerOnlyToken;` | Token with `orders.write` only | — |
| `static String wrongAudienceToken;` | Token with wrong `aud` | — |
| `static {` | **Static initializer** | **Runs once when the class loads** — before any test |
| `KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {` | **Modify container command** | **Why?** — to bind port 8080 to `127.0.0.1` only (localhost), not `0.0.0.0` (all interfaces). **Security** — the Keycloak admin/admin credentials aren't exposed to the network |
| `command.getHostConfig().withPortBindings(` | — | — |
| `new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));` | **Bind localhost:8080** | — |
| `});` | — | — |
| `POSTGRES.start();` | **Start Postgres** | — |
| `KEYCLOAK.start();` | **Start Keycloak** | **Slow** — ~30-60s. **Hence the 120s timeout** |
| `}` | — | — |

#### `@BeforeAll configureKeycloak()`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@BeforeAll` | Run once before all tests | — |
| `static void configureKeycloak() throws Exception {` | Keycloak setup | — |
| `String adminAccessToken = masterAdminToken();` | **Get master realm admin token** | Presumably hits `/realms/master/protocol/openid-connect/token` |
| `createRealm(adminAccessToken);` | **Create `orders-proof` realm** | — |
| `createClientScope(adminAccessToken, "orders.write");` | Create scope | — |
| `createClientScope(adminAccessToken, "orders.read.own");` | — | — |
| `createClientScope(adminAccessToken, "orders.read.all");` | — | — |
| `createClient(adminAccessToken, AUDIENCE, true,` | **Create `order-service` public client** | `AUDIENCE` = `"order-service"`, `true` = public |
| `List.of("orders.write", "orders.read.own", "orders.read.all"));` | Attach scopes | — |
| `createClient(adminAccessToken, "other-client", false, List.of());` | **Create `other-client`** | **Why?** — to have a client with the wrong audience for testing. **`false`** = confidential |
| `createUser(adminAccessToken, ADMIN_CUSTOMER_REF, "admin-pass");` | Create admin customer | — |
| `createUser(adminAccessToken, "cust_security_a", "customer-a-pass");` | Customer A | — |
| `createUser(adminAccessToken, "cust_security_b", "customer-b-pass");` | Customer B | — |
| `createUser(adminAccessToken, "cust_auditor", "auditor-pass");` | Auditor | — |
| `createUser(adminAccessToken, "cust_writer", "writer-pass");` | Writer | — |
| `adminToken = passwordToken(AUDIENCE, ADMIN_CUSTOMER_REF, "admin-pass",` | Mint admin token | — |
| `"openid orders.write orders.read.own orders.read.all");` | All scopes | — |
| `customerAToken = passwordToken(AUDIENCE, "cust_security_a", "customer-a-pass",` | Customer A token | — |
| `"openid orders.write orders.read.own");` | Write + own-read | — |
| `customerBToken = passwordToken(AUDIENCE, "cust_security_b", "customer-b-pass",` | Customer B token | — |
| `"openid orders.write orders.read.own");` | — | — |
| `auditorToken = passwordToken(AUDIENCE, "cust_auditor", "auditor-pass", "openid orders.read.all");` | Auditor token (read-all only) | — |
| `writerOnlyToken = passwordToken(AUDIENCE, "cust_writer", "writer-pass", "openid orders.write");` | Writer token (write only) | — |
| `wrongAudienceToken = passwordToken("other-client", ADMIN_CUSTOMER_REF, "admin-pass", "openid");` | Wrong-audience token | **`other-client`** — token's `aud` won't include `order-service` |
| `}` | — | — |

#### `@DynamicPropertySource`

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@DynamicPropertySource` | **Inject runtime properties** | **Why dynamic?** — the values (Postgres URL, Keycloak URL) are only known *after* the containers start. `@DynamicPropertySource` is the Spring Boot 2.2+ way to inject properties from static suppliers |
| `static void datasourceAndSecurityProperties(DynamicPropertyRegistry registry) {` | — | — |
| `registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);` | **Postgres JDBC URL** | — |
| `registry.add("spring.datasource.username", POSTGRES::getUsername);` | — | — |
| `registry.add("spring.datasource.password", POSTGRES::getPassword);` | — | — |
| `registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);` | **Keycloak issuer** | **`keycloakBase()`** — a helper not shown in the truncated file (probably `"http://" + KEYCLOAK.getHost() + ":" + KEYCLOAK.getMappedPort(8080)`) |
| `registry.add("ecommerce.security.audience", () -> AUDIENCE);` | Audience | — |
| `}` | — | — |

**These override `application.yml`'s `DB_URL` etc.** — forcing the test app to point at the test containers.

#### `@AfterAll` + field injection

| Original line(s) | Layman meaning | Why it's here |
|---|---|---|
| `@AfterAll` | Run once after all tests | — |
| `static void stopContainers() {` | — | — |
| `KEYCLOAK.close();` | Stop Keycloak | — |
| `POSTGRES.close();` | Stop Postgres | — |
| `}` | — | — |
| `@Value("${local.server.port}")` | **Inject the random port** | `local.server.port` is a Spring Boot test property — the actual port the embedded Tomcat bound to |
| `private int port;` | — | — |
| `@Autowired` | — | — |
| `private JdbcTemplate jdbcTemplate;` | **Direct DB access for assertions** | The test uses `jdbcTemplate.queryForObject("SELECT count(*) ...")` to verify the DB directly — not just HTTP responses |
| `private final HttpClient client = HttpClient.newBuilder()` | **Test HTTP client** | — |
| `.connectTimeout(Duration.ofSeconds(5))` | 5s connect timeout | — |
| `.build();` | — | — |

#### Test 1: `createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent`

This test verifies the **pre-saga** order-persistence behavior — **unchanged** by this slice (except the `enabled=false` property makes the saga a no-op).

| Test step | What it does | Why |
|---|---|---|
| `post("/v1/orders", "idem-create-1", "corr-create-1", payload)` | POST 2 lines | — |
| `assertEquals(201, first.statusCode(), first.body())` | Expect 201 | — |
| `assertEquals("corr-create-1", first.headers().firstValue("X-Correlation-Id").orElse(null))` | Correlation propagated | — |
| `assertTrue(orderId.startsWith("ord_"))` | **Order id prefix** | `ord_` — a convention |
| `assertEquals("PENDING_PAYMENT", JsonPath.read(first.body(), "$.status"))` | **Status is `PENDING_PAYMENT`** | **Key**: because `saga.enabled=false`, the saga didn't run — the order stays `PENDING_PAYMENT`. **If the saga were enabled**, this would be `CONFIRMED` (if the downstreams were up) or 409 (if not) — hence the disable |
| `assertEquals(3098, ...totalAmountMinor...)` | **Total = 2×1299 + 1×500 = 3098** | Arithmetic verification |
| `assertEquals(1, count(*) FROM orders ...)` | 1 order row | — |
| `assertEquals(2, count(*) FROM order_lines ...)` | 2 line rows | — |
| `assertEquals(1, count(*) FROM outbox WHERE event_type='orders.order.placed.v1')` | 1 placed event | — |
| `outboxPayload.contains("orders.order.placed.v1")` | Event type in payload | — |
| `outboxPayload.contains(orderId)` | Aggregate id in payload | — |
| `JSONB_TYPEOF(payload)` is not null | **Column is `jsonb`, not text** | `JSONB_TYPEOF` returns `'object'` for a JSON object. **Verifies the column type** |
| **Replay:** `post(... same key ...)` | Same key + same payload | — |
| `assertEquals(orderId, replay...)` | **Same orderId** | — |
| `count(*) FROM orders WHERE customer_ref='cust_admin_001'` == 1 | **Only 1 order** (no duplicate) | — |
| **Conflict:** same key + different payload | — | — |
| `assertEquals(409, conflict.statusCode())` | — | — |
| `assertEquals("IDEMPOTENCY_KEY_REUSED", ...)` | **`code` is `IDEMPOTENCY_KEY_REUSED`** | From `handleIdempotencyConflict` (File 28.19) |

#### Test 2: `getOrderAndCancelOrderWriteOutboxEventAndRespectState`

Verifies **GET** and **cancel** flows.

| Test step | What it does |
|---|---|
| `postWithToken(...customerAToken...)` | Create as customer A |
| `getWithToken("/v1/orders/" + orderId, customerAToken)` | Fetch as A (owner) → 200 |
| `postWithToken(".../cancel", "idem-cancel-action-1", ...)` | Cancel → 200, status `CANCELLED`, version 1 |
| Replay cancel | Same key → 200, still `CANCELLED` |
| `count(*) FROM outbox WHERE aggregate_id = ?` == 2 | **Two events** — placed + cancelled |
| `count(*) FROM outbox WHERE event_type = 'orders.order.cancelled.v1'` == 1 | **Exactly one cancel event** |
| `cancelPayload.contains("CUSTOMER_REQUEST")` | Reason code in payload |
| **Conflict:** cancel with a different key | 409 `ORDER_STATE_CONFLICT` |

#### Test 3: `validationNotFoundAndHealthContractsWork`

Verifies **error paths + health endpoints**.

| Test step | What it does |
|---|---|
| Missing `Idempotency-Key` header | 400, `MISSING_HEADER`, `correlationId` present |
| Invalid body (`currency=usd`, empty lines) | 400, `VALIDATION_ERROR` |
| GET `/v1/orders/ord_missing` | 404, `ORDER_NOT_FOUND` |
| GET `/health/live` | 200, `status: UP` |
| GET `/health/ready` | 200, `status: UP` |
| GET `/actuator/info` | 200, contains `"order-service"` |

#### Test 4: `securityEnforcesJwtAudienceScopesAndOrderOwnership` (truncated)

Verifies **auth**.

| Test step | What it does |
|---|---|
| No `Authorization` header | 401, `UNAUTHENTICATED`, has `X-Correlation-Id` |
| Invalid JWT (`"not-a-jwt"`) | 401, `UNAUTHENTICATED` |
| Wrong audience token | 401, `UNAUTHENTICATED` |
| Customer A creates order | 201 |
| Customer A fetches own order | 200 |
| *(file truncated here — likely: customer B tries to fetch → 403, scope checks, etc.)* | — |

### 🔑 Why `ecommerce.checkout.saga.enabled=false` is the key change

**Before this slice:** these tests ran with the saga class *absent* — no concern about saga calls.
**After this slice:** the saga classes exist and are wired. **Without disabling**, `createOrder` would:
1. Call `begin` → insert saga row
2. Call `inventory-service` → **fail** (no inventory service in this test setup)
3. Call `failWithoutReservation` → mark order `FAILED`
4. Throw `CheckoutConflictException` → 409

**The test expects 201 with `PENDING_PAYMENT`** — the saga's behavior would break the test.

**The feature flag** is the **minimum-diff way** to preserve old tests:
- **No test methods change** — the *expectations* remain
- **Only the class-level `properties` adds one entry**
- **A future reader** who wants to run the tests knows immediately why the saga is off (via the property name)

**Alternative approaches** (not used):
- **Conditionally disable the whole test class** (`@Disabled` or `@EnabledIf`) — loses coverage
- **Change the test expectations** to `CONFIRMED` — wrong, because the downstreams aren't available
- **Spin up fake inventory/payment services** — heavy, adds complexity
- **Use `@MockBean` to mock the orchestrator** — the current approach is simpler

**Feature flag is the pragmatic choice.**

### ⚠️ Honest gaps (of the visible portion)

1. **File is truncated** — the rest of test 4 is missing from the source. **Cannot verify** whether there are additional tests (e.g., a `checkout` test? — probably not, since the saga is disabled).
2. **`keycloakBase()` and `masterAdminToken()`, `createRealm()`, etc. helpers** — used but not defined in the visible portion. **Presumably later in the file** (truncated). **Honest note:** these helpers exist in the real file; my coverage is incomplete for this file.
3. **Tests assume sequential execution** — `adminToken`, `customerAToken`, etc. are static — set in `@BeforeAll`. **If JUnit 5's parallel execution were enabled** (Spring Boot 3.2+ has an option), tests could interleave. **In practice, parallel execution isn't enabled here** — tests run serially. **Fine.**
4. **`static KeycloakContainer KEYCLOAK` is not final** — the static initializer reassigns it (`KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(...)`). **Why not `static final`?** — because `.withCreateContainerCmdModifier(...)` returns a *new* container object (the builder pattern). So the reassignment is necessary. **A subtle code smell** — the field name suggests "the container" but during the static block, it's transiently replaced. **Works because the field is static and used only after initialization.**
5. **No `@TestInstance(PER_CLASS)`** — the class uses static fields for shared state. **Standard for JUnit 5** — `@BeforeAll` requires `static` methods unless `PER_CLASS`. The author chose static methods.
6. **`properties = {...}` disables saga globally** — even tests that might want to test the saga (none exist here — the saga has its own Python tests). **If a saga test is added later**, it would need `@Nested` with different properties or a separate test class.
7. **Tests write to shared Postgres** — `cust_admin_001`'s order counts are asserted across tests (test 1 asserts `count(*) WHERE customer_ref='cust_admin_001' == 1`). **If tests run out of order** (JUnit doesn't guarantee order by default), a previous test might have left state. **Each test uses different `customer_ref`** — mostly isolated. **But** `ADMIN_CUSTOMER_REF = "cust_admin_001"` is shared by test 1 and test 3. **Potential flakiness** — if test 3 creates orders as admin before test 1 asserts `count == 1`. **In practice**, test 3 doesn't create orders (only sends invalid ones that fail validation) — so it's safe. **Fragile assumption** — a comment would help.
8. **No `@DirtiesContext`** — the Spring context is reused across tests. **If a test modifies state the context depends on** — not here (tests are HTTP-level). **Fine.**
9. **`POSTGRES` is `static final`** — but the class uses `POSTGRES::getJdbcUrl` as a method reference (a supplier). **Works because the supplier is only called after `POSTGRES.start()`** — in the static initializer. **Order matters** — if the class were loaded in a way that @DynamicPropertySource ran before the static initializer, `POSTGRES` would be unstarted. **JUnit 5 handles this correctly** — static initializers run before `@BeforeAll`. **Fine.**
10. **No saga assertions in any visible test** — because the saga is disabled. **This is by design** — the saga's verification is in `verify_checkout_saga.py` (File 28.3), not here. **If someone runs only this test suite**, they wouldn't know the saga exists. **The shell script (File 28.2) covers this** — CI runs both.

---

## 🎓 CLOSING APPENDIX — Comprehensive Wrap-Up of the Entire 6-Turn Series

This appendix summarizes everything across all 6 turns. Use it as a **quick reference** — a "study guide" for the entire slice.

---

### A. Master glossary (terms you saw across the 6 turns)

| Term | Plain English | Where it appears |
|---|---|---|
| **Saga** | A sequence of local transactions coordinated by compensating actions (not 2PC) | Throughout |
| **Orchestrator** | The class that *decides* the sequence (vs choreography where services react to each other's events) | `CheckoutSagaOrchestrator` |
| **Compensation** | The "undo" action — release reservation, refund payment | `compensateAndThrow` |
| **Idempotency key** | A stable string that lets the receiver dedup retries | `Idempotency-Key: saga:<orderId>:<op>` |
| **Outbox** | A DB table where events are written atomically with state — later relayed to Kafka | `outbox` table |
| **Optimistic lock** | Version column check on UPDATE (`WHERE version = ?`) | `orders.version`, `checkout_sagas.version` |
| **Pessimistic lock** | Row lock on SELECT (`FOR UPDATE`) | `findByIdForUpdate` |
| **Client credentials grant** | OAuth2 flow for service-to-service auth (no user) | `OAuth2ClientCredentialsProvider` |
| **JWT** | JSON Web Token — signed assertion of identity + claims | Every authenticated request |
| **`aud` (audience) claim** | Which service the token is for | `OAUTH_AUDIENCE` / `aud-*-service` scope |
| **`scope` claim** | What actions the token allows | `inventory.write`, `payments.write` |
| **JWKS** | The endpoint where a service fetches the public key to verify JWTs | `{issuer-uri}/.well-known/jwks.json` |
| **Circuit breaker** | Stop calling a failing downstream after N failures | `SimpleCircuitBreaker` |
| **Backoff** | Wait time between retries | `retry-backoff-ms` |
| **Bounded retry** | Limit number of retry attempts | `max-attempts=3` |
| **RFC 9457** | Standard error response format (ProblemDetail) | `ProblemDetailsExceptionHandler` |
| **`CHECKOUT_FAILED`** | The API's machine code for all checkout failures | 409 body's `code` |
| **`reasonCode`** | The specific business reason (e.g., `PROVIDER_DECLINED`) | 409 body's property |
| **`failedStep`** | Which saga step failed (`INVENTORY`, `PAYMENT`, ...) | 409 body's property |
| **`COMPENSATING`** | Saga state — cleanup itself failed; recovery pending | Enum |
| **`COMPENSATED`** | Saga state — cleanup succeeded; terminal | Enum |
| **`FAILED`** | Saga state — nothing to undo; terminal | Enum |
| **`PENDING_PAYMENT`** | Order status — created but not yet confirmed | Enum |
| **`CONFIRMED`** | Order status — saga succeeded | Enum |
| **`CANCELLED`** | Order status — user cancelled | Enum |
| **`HELD`** | Inventory reservation status — stock reserved but not committed | Inventory domain |
| **`COMMITTED`** | Inventory reservation status — stock permanently reserved | Inventory domain |
| **`RELEASED`** | Inventory reservation status — stock freed (compensated) | Inventory domain |
| **`CAPTURED`** | Payment status — money moved | Payment domain |
| **Schema Registry subject** | The name under which an event schema is registered | `ecom.orders.v1-orders.order.confirmed.v1-value` |
| **Dual-write problem** | The bug of writing to DB and Kafka separately (no atomicity) — solved by outbox | Why outbox exists |

---

### B. Memory-hook cheat sheet (one line per file)

| File | Memory hook |
|---|---|
| `ci.yml` | **"Four Guards at the Castle Gate"** — wrapper → build → contracts → saga |
| `verify-checkout-saga.sh` | **"The Stage Manager"** — hires actors, waits at door, runs acts, folds chairs (`trap cleanup EXIT`) |
| `verify_checkout_saga.py` | **"The Theatre Critic"** — configures credentials, watches the play, opens the ledgers |
| `application.yml` | **"The Ship's Settings Board"** — every dial has a default; env envelopes override |
| `V2__add_checkout_saga.sql` | **"The Saga Notebook Ledger"** — PK=order_id, CHECK=7 statuses, index=(status, updated_at) |
| `CheckoutSagaProperties.java` | **"The Pilot's Laminated Checklist Card"** — 17 fields, every one with a default |
| `CheckoutSagaConfig.java` | **"The Escort to the Registrar"** — 2 annotations, 0 logic |
| `CheckoutSagaStatus.java` | **"The 7 Weather Words"** — 3 terminal, 4 in-progress |
| `CheckoutSaga.java` | **"The Parchment Snapshot"** — immutable record |
| `CheckoutConflictException.java` | **"The Failure Report Form"** — business failure → 409 |
| `CheckoutDependencyException.java` | **"The Do-Not-Retry Report"** — technical failure → retry loop |
| `CheckoutSagaRepository.java` | **"The Filing Clerk with a Padlock"** — insert-if-absent, version-checked update |
| `SimpleCircuitBreaker.java` | **"The Doorman for Each Vendor"** — 5 strikes → 10s lockout |
| `OAuth2ClientCredentialsProvider.java` | **"The Key-Ring Butler"** — cached tokens, 10s safety margin |
| `InventoryPaymentClient.java` | **"The Travel Agent's Two-Desk Office"** — 5 ops, idempotency, retries, breaker |
| `CheckoutSagaStateService.java` | **"The Notary with a Wax Seal"** — atomic transitions, FOR UPDATE lock |
| `CheckoutSagaOrchestrator.java` | **"The Trip Planner's Rulebook"** — the brain; begin → reserve → pay → commit → confirm |
| `OrderController.java` | **"The Receptionist's Two-Line Change"** — orchestrator invoked after createOrder |
| `ProblemDetailsExceptionHandler.java` | **"The Complaint Desk"** — consistent RFC 9457 shape |
| `OrderEventFactory.java` | **"The Diplomat's Letter-Writer"** — 4 event types, envelope + payload + headers |
| `OrderRepository.java` | **"The Menu at the Warehouse"** — interface: find / insert / update |
| `JdbcOrderRepository.java` | **"The Warehouse Clerk's Ledger Update"** — 3-statement atomic insert, version-1 updates |
| `OrderServiceIntegrationTests.java` | **"The Old Guard Training Manual"** — saga disabled via property |

---

### C. Cross-file interaction matrix (who calls whom)

```
OrderController.createOrder
   │
   ├─→ OrderService.createOrder (persists order + placed event)
   │
   ├─→ CheckoutSagaOrchestrator.orchestrateIfEnabled
   │       │
   │       ├─→ CheckoutSagaStateService.begin
   │       │       └─→ CheckoutSagaRepository.insertIfAbsent + find
   │       │
   │       ├─→ InventoryPaymentClient.reserveInventory
   │       │       ├─→ OAuth2ClientCredentialsProvider.token
   │       │       └─→ SimpleCircuitBreaker.beforeCall / onSuccess / onFailure
   │       │
   │       ├─→ CheckoutSagaStateService.markInventoryReserved
   │       │       └─→ CheckoutSagaRepository.update
   │       │
   │       ├─→ InventoryPaymentClient.authorizePayment
   │       │
   │       ├─→ CheckoutSagaStateService.markPaymentAuthorized
   │       │
   │       ├─→ InventoryPaymentClient.commitReservation
   │       │
   │       ├─→ CheckoutSagaStateService.completeConfirmed
   │       │       ├─→ OrderRepository.findByIdForUpdate
   │       │       ├─→ OrderEventFactory.orderConfirmed
   │       │       ├─→ OrderRepository.updateConfirmation
   │       │       │       └─→ JdbcOrderRepository.updateStatus → insertOutbox
   │       │       └─→ CheckoutSagaRepository.update
   │       │
   │       └─→ on failure → compensateAndThrow → state.failCompensated/failCompensating
   │
   └─→ (on exception) ProblemDetailsExceptionHandler
           └─→ RFC 9457 JSON response
```

---

### D. FAQ — questions a reader might ask

**Q: Why not use 2PC (two-phase commit)?**
A: 2PC requires every participant to agree and block during the vote — slow, brittle (coordinator crash = everyone stuck), and it couples services. **Saga** trades isolation for availability: services commit locally, and **compensation** handles failures. **Trade-off:** intermediate states are visible (e.g., a reservation exists while payment hasn't happened yet) — a reader of the inventory DB might see a HELD reservation for an order that later fails. **Accepted** in this design.

**Q: Why the outbox table instead of writing to Kafka directly?**
A: **The dual-write problem** — you can't atomically write to Postgres AND Kafka. If you write to Postgres then Kafka fails (or vice versa), you get inconsistency. **The outbox** solves this: write the event to the same DB in the same transaction as the state change; a **relay** then publishes outbox rows to Kafka. **Trade-off:** small latency (relay polls every N seconds) — but atomicity is guaranteed.

**Q: Why an idempotency key per *step* (`saga:ord_123:reserve`) and not per *request*?**
A: **Because each downstream has its own dedup logic.** If the same idempotency key `saga:ord_123` were used for both reserve and payment, the payment service's dedup would collide with inventory's (same key, different service). **Per-step keys** keep each downstream's dedup namespace clean. **Trade-off:** more keys to generate — but they're deterministic (`saga:<orderId>:<op>`).

**Q: Why `COMPENSATING` vs `COMPENSATED`?**
A: **`COMPENSATING`** = "the cleanup itself failed; a human or Slice 29 needs to fix it". **`COMPENSATED`** = "cleanup succeeded; terminal". **The distinction lets ops query** `WHERE status = 'COMPENSATING'` to find stuck sagas. **Without it**, the system would silently swallow cleanup failures — money/stock could leak.

**Q: Why disable the saga in the existing tests?**
A: **Those tests weren't about the saga** — they tested order persistence and security. The saga's new behavior would break them (404 to nonexistent inventory/payment services). **The feature flag** preserves old tests without changing them. **The saga has its own tests** (Python driver). **Trade-off:** two test setups to maintain — but each stays focused.

**Q: Why an in-memory circuit breaker, not a Redis-backed one?**
A: **Single instance assumption** — if the order service runs one replica, in-memory is fine. **At scale (10 replicas)**, each would independently trip after 5 failures — meaning the downstream sees ~5×N failures before all breakers open. **Redis-backed** (shared state) would coordinate. **Trade-off:** simpler now vs more correct at scale. **Not in this slice.**

**Q: Why `GET /v1/orders/{id}` doesn't return the saga state?**
A: **The API is stable** — the OrderResponse DTO has order fields. **Adding `sagaStatus`** would be a **new field** — possibly a breaking change for clients. **The saga state is internal** — ops can query the DB. **If clients need it**, a future version could add it (e.g., `GET /v1/orders/{id}/saga`). **Not in this slice.**

**Q: Why doesn't the saga retry `completeConfirmed` on optimistic-lock conflict?**
A: **It's an acknowledged gap.** The current design throws `IllegalStateException` → 500. **A retry loop** (re-read saga, retry the transition) would make it resilient. **Not implemented.** **Risk:** concurrent updates to the same order cause 500s. **Mitigation today:** single-instance deployment + low contention makes this rare. **Future fix:** retry-with-backoff around `state.*` calls.

**Q: Why does `compensateAndThrow` take `paymentToRefund` as `null` for declines?**
A: **Because a declined payment was never captured.** Calling `refundPayment` on a failed payment would fail (payment doesn't exist). **The `null` parameter** signals "no refund needed" — only the reservation is released. **`paymentToRefund = paymentId`** on commit failure (money WAS captured — must refund). **Subtle but critical business logic.**

**Q: Why does `verify-checkout-saga.sh` set `OUTBOX_INITIAL_DELAY_MS=3600000` (one hour)?**
A: **To disable the outbox relay.** The relay would try to publish to Kafka (which isn't running in the script) — causing errors. **The script's assertions** check the outbox *rows* (not Kafka) — so the relay's silence is fine. **One hour** is long enough for the test (~2-5 min). **Documented as a test-only trick**, not a production setting.

**Q: Why are the two exception types (`CheckoutConflictException` and `CheckoutDependencyException`) separate?**
A: **Different concerns.** `CheckoutDependencyException` = technical failure (network, timeout, 5xx) — drives the retry loop. `CheckoutConflictException` = business failure (decline, insufficient stock) — never retried, maps to 409. **The `retryable` flag on the dependency exception** is the signal. **Separate types** = cleaner `catch` semantics.

---

### E. Master list of honest gaps (across all 23 files)

**Config & persistence:**
1. `application.yml` — no `@Validated` on properties; weak local defaults; the `${ENV:default}` empty-string trap.
2. `V2__add_checkout_saga.sql` — `ON DELETE CASCADE` wipes history; no saga schema version column.
3. `CheckoutSagaProperties.java` — secrets as plain String; no `@Min`/`@NotBlank`; no production safety check for `enabled=false`.
4. `CheckoutSagaRepository.java` — no retry on optimistic-lock conflict; `'STARTED'` as SQL literal couples to enum name; no `listByStatus` query yet.

**Concurrency & resilience:**
5. `SimpleCircuitBreaker.java` — no half-open state; no `Clock` injection (hard to test); no metrics; token endpoint not circuit-broken.
6. `OAuth2ClientCredentialsProvider.java` — no token invalidation on 401; `synchronized` lock during HTTP call; no `Clock`; no logging; `expires_in=0` causes refetch loop.
7. `InventoryPaymentClient.java` — no `Retry-After` parsing; no jitter (thundering herd risk); no `"inventory"/"payment"` validation on `downstream`; no `correlationId` null check; `INVALID_RESPONSE` uses uppercase `step` while other paths use lowercase; `CIRCUIT_OPEN` has misleading `retryable=true`.
8. `CheckoutDependencyException.java` — no `Retry-After`; no jitter; `step` as String (typo risk).

**State & orchestration:**
9. `CheckoutSagaStateService.java` — `fail*` returns dead `Order`; `markInventoryReserved`/`markPaymentAuthorized` idempotency checks inconsistent; cancel-vs-confirm race possible; `failure_reason`/`failed_step` not truncated (only `last_error` is).
10. `CheckoutSagaOrchestrator.java` — no retry on `completeConfirmed`'s optimistic-lock conflict; `COMPENSATING` recovery can hit an open breaker immediately; no metrics; `log.warn` lacks `correlationId`; the `COMPLETED`-replay return depends on `OrderService.createOrder` returning current state.
11. `OrderController.java` — synchronous saga path can exhaust threads under load; cancel endpoint doesn't check saga state (race with orchestrator).
12. `ProblemDetailsExceptionHandler.java` — no `type` URI (RFC 9457 partial compliance); no catch-all `@ExceptionHandler(Exception.class)`; no handler logging; `handleIllegalArgument` blanket-maps; no `timestamp` property; no `Retry-After` header.

**Events & repository:**
13. `OrderEventFactory.java` — `currency` duplicated; `causationId`/`traceparent` always null; `eventVersion=1` hard-coded (must bump in two places); `Map`-based payloads (typo risk); outbox row id + eventId regeneration on replay (guarded by transaction, but subtle).
14. `OrderRepository.java` — no bulk queries; `updateConfirmation`/`updateFailure` both delegate to `updateStatus` (could be one method with a status param).
15. `JdbcOrderRepository.java` — no batch line insert; two-query `findOne` window (safe since lines are immutable, but no protection); `version - 1` pattern undocumented; no `findAllByCustomerRef`.
16. `OrderServiceIntegrationTests.java` — truncated in the source; tests aren't fully isolated (shared `cust_admin_001`); no `@DirtiesContext` (works because tests are HTTP-level).

**Tests & scripts:**
17. `verify-checkout-saga.sh` — no port-cleanup sleep after `kill`; assumes exact `stock_items` schema; hardcoded ports (parallel local runs collide); no Docker `--volumes` cleanup; assumes `tok_saga_approved`/`tok_declined` tokens.
18. `verify_checkout_saga.py` — SQL string concatenation (safe here but a bad pattern); stock assertions depend on run order (`decline_flow` expects stock 8 after `main()`); `assign_scope` accepts 400/409 (may hide bugs); outbox count not asserted in success flow.
19. `ci.yml` — no branch protection shown; no Gradle/pip caching; single Java version; serial gates; no concurrency cancellation; action version tags might not exist (cannot verify).

**Cross-cutting:**
20. No distributed tracing (traceparent null).
21. No metrics / no observability (Slice 39).
22. No mTLS / no service mesh (Slice 41).
23. No real payment provider (Slice 32).
24. No recovery endpoint (Slice 29).
25. No reservation expiry worker (Slice 31).
26. No BFF / card-token flow (Slice 40).
27. Kafka relay not exercised in this slice's scripts (proven in prior slices 21/22/23).

---

### F. What a reader should take away from this slice

**The 5 biggest architectural lessons:**

1. **The saga pattern** (with compensation) is the practical alternative to distributed transactions. **Trade-off:** you lose isolation, gain availability.
2. **Idempotency keys** (`saga:<orderId>:<op>`) make retries safe. **Deterministic** keys are the key design choice.
3. **The outbox pattern** solves the dual-write problem: state change + event are atomic in the DB; a relay publishes to Kafka.
4. **Feature flags** (`enabled`) are a superpower for integration: new code doesn't break old tests.
5. **Two exception types + two-level error taxonomy** (`code` + `reasonCode` + `failedStep`) — a client can react to the *category* (409) and the *specific reason* (PROVIDER_DECLINED).

**The 3 biggest implementation details:**

1. **`FOR UPDATE` vs optimistic lock** — the order row uses pessimistic (locked for the transaction), the saga row uses optimistic (version checked on update). **Two different strategies for two different contention profiles.**
2. **The `null` vs `paymentId` distinction** in `compensateAndThrow` — **refund only if money was captured**. This is the correct business logic.
3. **The `COMPENSATING` state** — the "cry for help" — a distinct state for "cleanup itself failed". **Without it**, cleanup failures would be silently swallowed.

**The 1 biggest trap to avoid:**

- **Don't disable `CHECKOUT_SAGA_ENABLED` in production.** The `orchestrateIfEnabled` method returns the order without running the saga — orders stay `PENDING_PAYMENT` forever. The comment in `CheckoutSagaProperties` warns, but there's no runtime guard. **Future fix:** add a `@PostConstruct` check that asserts `enabled=true` in the `prod` profile.

---

### G. Series completion summary

| Turn | Files covered | Count |
|---|---|---|
| **Turn 1** | Header + analogies + Mermaid diagrams + classification + scope + base path + file tree + file-purpose table | Section-level (no individual files) |
| **Turn 2** | 28.1 `ci.yml`, 28.2 `verify-checkout-saga.sh`, 28.3 `verify_checkout_saga.py` | 3 files |
| **Turn 3** | 28.4 `application.yml`, 28.5 `V2__add_checkout_saga.sql`, 28.6 `CheckoutSagaProperties.java`, 28.7 `CheckoutSagaConfig.java`, 28.8 `CheckoutSagaStatus.java`, 28.9 `CheckoutSaga.java`, 28.10 `CheckoutConflictException.java`, 28.11 `CheckoutDependencyException.java` | 8 files |
| **Turn 4** | 28.12 `CheckoutSagaRepository.java`, 28.13 `SimpleCircuitBreaker.java`, 28.14 `OAuth2ClientCredentialsProvider.java`, 28.15 `InventoryPaymentClient.java` | 4 files |
| **Turn 5** | 28.16 `CheckoutSagaStateService.java`, 28.17 `CheckoutSagaOrchestrator.java`, 28.18 `OrderController.java`, 28.19 `ProblemDetailsExceptionHandler.java` | 4 files |
| **Turn 6** | 28.20 `OrderEventFactory.java`, 28.21 `OrderRepository.java`, 28.22 `JdbcOrderRepository.java`, 28.23 `OrderServiceIntegrationTests.java` (truncated) + **closing appendix** | 4 files + appendix |
| **TOTAL** | | **23 files + 6 sections** |

**Every original line and detail from Reference 28 is preserved verbatim in these 6 turns. Every file tree, path, code line, table, diagram, and purpose string appears unchanged in the appropriate `ORIGINAL (verbatim)` block. The additions are (a) layman explanations, (b) real-life analogies, (c) line-by-line annotations, (d) why-each-line-exists tables, (e) upgraded Mermaid diagrams, (f) honest gaps lists, and (g) this closing appendix — all additive, no deletions.**

---

## 📌 Final notes from me (the upgrader)

**Brutal honesty at the close:**
- I am **not** the original author and **cannot** independently verify the claims of "implemented, applied and validated on 2026-12-16". I can only restate them.
- **Some details are inferred** (e.g., the `Clock` bean exists; `OrderService.createOrder` returns current state on replay; `CorrelationIdFilter.currentCorrelationId()` reads from MDC). Where inferred, I **say so explicitly**.
- **One file was truncated in the source** (File 28.23 — `OrderServiceIntegrationTests.java` ends mid-line). **I did not invent the missing content.**
- **The `actions/checkout@v7.0.1` and `actions/setup-java@v6.3.0` version tags** in `ci.yml` may not exist as of a given date — I cannot verify. **Flagged in Turn 2.**
- **Jackson 3 (`tools.jackson`)** — if the actual project uses Jackson 2 (`com.fasterxml.jackson`), the imports in Files 28.14 and 28.15 need adjustment. **Flagged in Turns 4 and 6.**

**What I am confident about:**
- Every line of code is preserved from the original source document.
- Every file path is preserved exactly.
- Every diagram is either the original (verbatim) or a clearly marked upgrade.
- Every explanation, analogy, and annotation is additive — nothing from the original was removed.

**End of series — Turn 6 of N (FINAL).**