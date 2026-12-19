# 🍕 Order-Service — The Kitchen Counter, the Receipt Book, and the Carbon-Copy Out-Tray (Kid-Friendly Zero-Knowledge Master Guide)

 **Reference order:** 02 of 08 (first-slice service references)
 **Document file:** `04_APPLICATION/ecommerce-platform/docs/02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
 **Service:** `order-service`
 **Slice:** First slice — ordering aggregate, PostgreSQL + Flyway, transactional outbox, REST API
 **Document status:** REFERENCE CREATED — validated in temporary copy
 **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed)
 **Predecessor:** `01-CATALOG-SERVICE_REPO-01_BOOTSTRAP_FULL_REFERENCE.md`
 **Successor:** `03-INVENTORY-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
 **Purpose of this document:** Complete first bounded slice for Ordering: PostgreSQL/Flyway orders + order_lines + outbox, create/get/cancel REST API, Idempotency-Key + request hash idempotency, Problem Details, correlation ID, health endpoints, real PostgreSQL 18.7 Testcontainers tests, Dockerfile and validation commands.
 **File status marking used by this reference:** All `services/order-service/` files are NEW for this slice. `gradle/libs.versions.toml` is UPDATED (adds PostgreSQL/Flyway/Validation/Testcontainers entries). Wrapper scripts/jar are COPIED; wrapper properties NEW; lock files GENERATED.
 **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.

---

## 🌟 READ THIS FIRST — The Story of the Pizza Shop Counter (for kids and grown-ups who are brand new)

Once upon a time, a family opened a **pizza shop** (this is `order-service` — the "ordering" shop of our toy-shop family).

Every time a customer came to the counter, **four magical things** happened at the same time. This is the entire document in one story. If you remember this story, you remember everything.

### 🍕 The Four Magical Things at the Counter

**1. 🧾 The Receipt Number (Idempotency-Key)**

 Imagine a customer comes in and says: *"I'd like a pizza."* You give them a **receipt number** — say `#42`. Now imagine the customer's phone dies, they panic, and they say the same thing again a second later. What should happen? **You should NOT make a second pizza!** You should look at the number `#42`, see that it's the same request, and hand back **the same receipt**.

 That's what **Idempotency-Key** does. The customer sends a key like `"demo-order-001"` with the request. If they send it again with the **same** body, we return **the same order** — no double charge. If they send **the same key with a different body**, we refuse politely (409 Conflict — "that receipt number was for something else!").

**2. 📖 The Order Book (the `orders` table in PostgreSQL)**

 You write the order in a big **ledger book** at the counter: customer name, what they ordered, how much money, and the current status. This is the `orders` table.

 Then you write the **line items** on a separate page (the `order_lines` table): "2 × pepperoni @ $12.99, 1 × cola @ $5.00." Why separate? Because one order can have **many** lines, and we want to look them up quickly.

**3. 🎫 The Carbon-Copy Out-Tray (the `outbox` table — the star of this document)**

 Here is the trickiest, most important idea in the entire document. Read slowly.

 The customer wants a pizza. You write the order in the ledger book. **But** — the **chef** (another shop, `kitchen-service`) needs to **know** about the order so they can start cooking.

 **The naive way:** write the order, then call the kitchen by phone. **What can go wrong?** You write the order, the phone is busy, the kitchen never gets called. Now the order is in the ledger but the chef never starts cooking. **The pizza is never made.** 😱

 **The clever way (transactional outbox):** In the **same pen stroke** that you write the order in the ledger book, you also write a **carbon-copy note** ("Order #42 was placed") and drop it in a special **out-tray** on the counter. Both the ledger entry **and** the out-tray note happen **together** — either both succeed or neither does.

 Later, a **messenger** (the outbox relay — not built yet in this slice!) comes along, picks up each note from the out-tray, and phones the kitchen. The note in the out-tray is **proof** that the order exists and **promises** the kitchen will be told. **No events are ever lost.**

 **That is the transactional outbox.** In code: `outbox` table, written inside the same `@Transactional` method as the `orders` insert.

**4. 🚦 The Traffic Light (OrderStatus state machine)**

 Orders move through states like a traffic light: `PENDING_PAYMENT` → `CONFIRMED` → `FULFILLING` → `COMPLETED`. Or they might go to `FAILED` or `CANCELLED`.

 But — **not every jump is allowed!** A `COMPLETED` order **cannot** become `CANCELLED`. A `CANCELLED` order **cannot** become `CONFIRMED`. The **traffic light** enforces the rules. If someone tries an illegal jump, we say **409 Conflict** ("you can't do that from here!"). That's the `OrderStatus.canTransitionTo(...)` method.

**5. 🗒️ The Polite Error Slip (RFC 9457 Problem Details)**

 Sometimes things go wrong. Instead of throwing a scary 500 error or leaking stack traces to customers, we hand out a **standard-sized polite slip** saying: "Here's what went wrong, here's the error code (`ORDER_NOT_FOUND`, `VALIDATION_ERROR`, `IDEMPOTENCY_KEY_REUSED`), here's the correlation ID for your support ticket."

 That's **RFC 9457 Problem Details** — a standard JSON format every tool understands. The `ProblemDetailsExceptionHandler` produces these slips automatically for every exception in our domain.

---

### 🧠 The Forever Memory Hook — Say it out loud

 **"Receipt number. Ledger. Out-tray. Traffic light. Polite slip."**

 Five things. Five fingers. If you remember those five, you remember this entire document.

| Kid phrase | Technical thing | Where it lives |
|---|---|---|
| **Receipt number** | Idempotency-Key + request hash | `OrderService.createOrder(...)`, `orders` table |
| **Ledger** | `orders` table | `V1__create_orders_schema.sql` |
| **Out-tray** | `outbox` table (transactional outbox) | `V1__create_orders_schema.sql`, `JdbcOrderRepository.insert(...)` |
| **Traffic light** | `OrderStatus` state machine | `OrderStatus.java` |
| **Polite slip** | RFC 9457 Problem Details | `ProblemDetailsExceptionHandler.java` |

---

## 🗺️ The Master Story Map — The Kitchen Counter Flow (Upgraded, Super-Memorable Mermaid)

This is your mental picture. Every file in this document is one of these boxes.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph CUSTOMER["👦 The Customer"]
        C1["Sends POST /v1/orders<br/>with Idempotency-Key + body"]
    end

    subgraph COUNTER["🧑‍🍳 The Counter (order-service)"]
        K1["Controller<br/>OrderController"]
        K2["Service<br/>OrderService"]
        K3["Repository<br/>JdbcOrderRepository"]
        K4["Domain<br/>Order + OrderLine + OrderStatus"]
        K5["Outbox factory<br/>OrderEventFactory"]
        K6["Problem handler<br/>ProblemDetailsExceptionHandler"]
        K7["Correlation filter<br/>CorrelationIdFilter"]
    end

    subgraph LEDGER["📖 The Ledger (PostgreSQL 'orders' database)"]
        L1["orders table<br/>(the main ledger)"]
        L2["order_lines table<br/>(the itemized page)"]
        L3["outbox table<br/>(the carbon-copy out-tray)"]
    end

    subgraph LATER["⏳ Future work (NOT in this slice)"]
        F1["Outbox relay<br/>(the messenger)"]
        F2["Kafka topic<br/>ecom.orders.v1"]
        F3["inventory-service<br/>payment-service"]
    end

    C1 --> K7
    K7 --> K1
    K1 --> K2
    K2 --> K4
    K2 --> K3
    K2 --> K5
    K3 --> L1
    K3 --> L2
    K3 --> L3
    K1 -.->|"on error"| K6
    L3 -.->|"picked up later"| F1
    F1 -.->|"publishes to"| F2
    F2 -.->|"consumed by"| F3

    classDef customer fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    classDef counter fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef ledger fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef later fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C,stroke-dasharray: 5 5;

    class C1 customer;
    class K1,K2,K3,K4,K5,K6,K7 counter;
    class L1,L2,L3 ledger;
    class F1,F2,F3 later;
```

 **🧠 Memory hook:** *"Customer → Counter → Ledger → Messenger."* Four layers. Every request you'll ever send flows through these in order.

---

## 🎫 The Dedicated "Carbon-Copy Out-Tray" Diagram (the star concept)

Because the transactional outbox is the **single most important concept** in this document, here is a **dedicated** picture just for it.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
sequenceDiagram
    autonumber
    participant Cust as 👦 Customer
    participant Svc as 🧑‍🍳 OrderService
    participant DB as 📖 PostgreSQL

    rect rgb(227, 242, 253)
    Note over Svc,DB: ONE single transaction ("one pen stroke")
    Cust->>Svc: POST /v1/orders<br/>Idempotency-Key: "abc"
    Svc->>DB: BEGIN TRANSACTION
    Svc->>DB: INSERT INTO orders ...
    Svc->>DB: INSERT INTO order_lines ... (for each line)
    Svc->>DB: INSERT INTO outbox ... (carbon-copy note)
    DB-->>Svc: COMMIT ✅ (all three together)
    end

    Svc-->>Cust: 201 Created<br/>(with orderId + echo correlationId)

    rect rgb(232, 245, 233)
    Note over DB: Later, in a SEPARATE future slice
    Note right of DB: outbox row sits safely<br/>published_at = NULL
    end

    rect rgb(255, 243, 224)
    Note over Cust,Svc: If anything failed BEFORE COMMIT...
    Cust->>Svc: Same POST again (network retry)
    Svc->>DB: BEGIN TRANSACTION
    Svc->>DB: SELECT ... WHERE customer_ref AND idempotency_key = "abc"
    DB-->>Svc: Found existing order! ✅
    Svc-->>Cust: 201 Created<br/>(SAME orderId — no double charge)
    end
```

 **🧒 Kid explanation of the diagram:** "Look at the green box — that's the **one pen stroke**. The order AND the carbon-copy note go down **together**. If the pen breaks halfway through, **neither** is written. That's why nothing is ever lost. And look at the orange box — if the customer calls back saying the same receipt number, we hand back **the same order**, not a new one."

---

## 🍕 Real-Life Analogy Mapped to Technical Concepts (with Kid Additions)

**Analogy in plain words:** At the toy-shop counter, every order gets a printed receipt number (idempotency key) and is written in the order book with its line items. A carbon-copy note goes into an out-tray; it is not mailed yet, but the note is guaranteed to exist if the order exists.

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Order book with numbered receipts | **orders table + Idempotency-Key** | Store order/lines atomically; same key returns same order instead of double-charging. | Duplicate orders on retry or partial writes. |
| Order status traffic light | **OrderStatus state machine** | Only allowed transitions (PENDING_PAYMENT to CONFIRMED/FAILED/CANCELLED) are permitted. | Orders jump to impossible states. |
| Carbon-copy out-tray | **outbox table written in same transaction** | Outbox row is committed atomically with order data so events can be relayed later. | Lost events whenever a crash happens between DB and Kafka. |
| Polite error slip | **RFC 9457 Problem Details + correlation ID** | Consistent error format hides internals and helps support trace a request. | Leaky error formats and impossible debugging. |

### 🧸 Kid-friendly explanation of each row (read this aloud to a 5-year-old)

**Row 1 — "Order book with numbered receipts" → `orders` table + `Idempotency-Key`**
 *"At the pizza counter, you write the order in a big book. You also give the customer a **sticky note with a number** on it. If they come back with the same number, you look in the book and **find their order again** — you don't make a new pizza."*

**Row 2 — "Order status traffic light" → `OrderStatus` state machine**
 *"Your order is like a little car driving through a traffic light. Green means 'payment pending,' then yellow means 'confirmed,' then... but wait — sometimes the light is red and says 'STOP, you cannot go from here to there!' A finished order (green 'COMPLETED') cannot suddenly become 'CANCELLED.' The traffic light says 'no.'"*

**Row 3 — "Carbon-copy out-tray" → `outbox` table**
 *"When you write in the book, you press hard with your pen, so a **second copy** appears on a special paper. You put that copy in an **out-tray** on the corner of the counter. A messenger will pick it up later. Even if you fall asleep before the messenger comes — the note is **still in the tray**."*

**Row 4 — "Polite error slip" → RFC 9457 Problem Details**
 *"When something goes wrong, instead of yelling 'ERROR 500!' you hand over a neat little slip that says: 'Sorry, this order was not found. Code: ORDER_NOT_FOUND. Reference number: 550e8400-...' It's polite, it's the same shape every time, and it lets support help you."*

---

## 📋 Detailed Steps — What to Do, Why, and How to Verify (with Kid Translations Added)

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply full order-service files, Flyway V1 migration and shared catalog update. | Creates order domain, persistence and transaction boundary. | Build succeeds; migration creates orders/order_lines/outbox. |
| 2 | Run order integration tests with real PostgreSQL 18.7 container. | Proves idempotent create, persistence rollback and outbox atomicity. | Order tests PASSED; duplicate key returns same order. |
| 3 | Run manual local PostgreSQL + bootRun smoke requests. | Shows real HTTP behavior for success, validation and cancel transitions. | 201 PENDING_PAYMENT; cancel allowed state 200; invalid state 409. |
| 4 | Run root scripts/test-all.sh. | Confirms new service does not break other services/build conventions. | All services build/test successfully. |

### 🧒 Kid translation of the 4 steps

1. **Step 1 — "Put all the kitchen furniture in place."** Like last time, you copy the new `order-service` folder, update the shared parts list (`libs.versions.toml`), and add the SQL migration. The "migration" is a **note to the database** saying: *"Please build these three tables: `orders`, `order_lines`, `outbox`."*
2. **Step 2 — "Plug in a REAL database (not a toy one) and run the inspectors."** Testcontainers starts a **real PostgreSQL 18.7** inside Docker, runs Flyway V1, and runs the tests against it. Not a fake in-memory DB — the real thing. Why? Because "works on H2" (the toy DB) often means "breaks on PostgreSQL" (the real DB).
3. **Step 3 — "Open the shop and press the doorbells."** Start a local PostgreSQL, run `./gradlew bootRun`, and `curl` the endpoints. This proves **the real HTTP behavior** — create returns 201, cancel returns 200, invalid state returns 409.
4. **Step 4 — "Walk the whole family and make sure everyone still works."** Run `./scripts/test-all.sh` at the root. This proves adding `order-service` didn't break `catalog-service`.

---

## ✅ Verification and Validation Checklist (with Kid-Friendly Reading)

**What must pass / expected checkpoints:**

```bash
cd services/order-service && ./gradlew --no-daemon --console=plain --write-locks clean build
cd ../.. && ./scripts/test-all.sh
```

 **🧒 Kid version:** "Two magic spells to prove it works: (1) 'Does the new shop build and pass its inspectors?' — `./gradlew ... build`. (2) 'Does the whole family still work?' — `./scripts/test-all.sh`."

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing "Validation commands and actual evidence" section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.

### Mermaid visual map (numbered steps, high-contrast theme, short labels)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. POST /v1/orders with Idempotency-Key"]:::step
    S2["2. Validate request and compute server-side total"]:::data
    S3["3. Insert order + lines + outbox in one DB transaction"]:::data
    S4["4. Query/cancel through allowed state transitions"]:::security
    S5["5. Verify tests, Problem Details and outbox rows"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

---

## 🚦 The Order Status Traffic Light Diagram (State Machine)

This is a **state diagram** — it shows the possible statuses and the allowed arrows between them. The `OrderStatus.canTransitionTo(...)` method enforces exactly this picture.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":60,"rankSpacing":70,"padding":15}} }%%
stateDiagram-v2
    [*] --> PENDING_PAYMENT: createOrder()

    PENDING_PAYMENT --> CONFIRMED: payment succeeded
    PENDING_PAYMENT --> CANCELLED: cancelOrder() ✅
    PENDING_PAYMENT --> FAILED: payment failed

    CONFIRMED --> FULFILLING: inventory reserved
    CONFIRMED --> CANCELLED: cancelOrder() ✅
    CONFIRMED --> FAILED: fulfillment error

    FULFILLING --> COMPLETED: delivered
    FULFILLING --> FAILED: fulfillment error

    COMPLETED --> [*]: terminal 🔒
    FAILED --> [*]: terminal 🔒
    CANCELLED --> [*]: terminal 🔒
```

 **🧒 How to read this:** "The little dot at the top is where every order starts. Arrows show the **only legal moves**. If someone tries to jump from `COMPLETED` straight to `CANCELLED`, there's **no arrow** — the code throws `OrderStateConflictException` and returns 409 Conflict."

 **🧠 Forever memory hook:** *"Once you're `COMPLETED`, `FAILED`, or `CANCELLED`, you're **stuck** (terminal)."* Three terminal states. No going back.

---

## 📁 File Status and Purpose Index (Complete Mapping) — with "Why Each File Exists" Added

Status legend: `NEW` created by this reference; `UPDATED` existing file modified by this reference; `COPIED` binary/script copied; `GENERATED` produced by Gradle; `REFERENCE CHECK` unchanged.

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/order-service/settings.gradle` | NEW | Independent service Gradle settings; includes shared build-logic and loads the root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/order-service/build.gradle` | NEW | Service dependencies and shared convention plugin application (Java 21, Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 wrapper distribution URL and SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/order-service/Dockerfile` | NEW | Multi-stage root-context container build; runs the Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/order-service/README.md` | NEW | Repository/service README documenting rules, topology, commands and usage. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application.yml` | NEW | Base datasource/Flyway/Actuator/health configuration with environment-variable overrides. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/resources/db/migration/V1__create_orders_schema.sql` | NEW | Flyway migration creating/updating schema, constraints, indexes and (where needed) synthetic seed data. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/OrderServiceApplication.java` | NEW | Spring Boot application entry point. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/CancelOrderRequest.java` | NEW | Validated request DTO for the corresponding API command. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/CreateOrderRequest.java` | NEW | Validated request DTO for the corresponding API command. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java` | NEW | REST controller exposing POST /v1/orders, GET /v1/orders/{id} and cancel endpoints. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderLineResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper with stable error codes, validation errors and correlation ID. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/config/ClockConfig.java` | NEW | Injectable UTC Clock bean for deterministic timestamps. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/IdempotencyConflictException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/Order.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderLine.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderNotFoundException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStateConflictException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStatus.java` | NEW | Domain lifecycle status enum with transition/validation helpers. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java` | NEW | Builds orders.order.placed/cancelled outbox envelope and JSON payloads. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OutboxEvent.java` | NEW | Transactional outbox event record persisted atomically with the aggregate change. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java` | NEW | JDBC repository for orders, order_lines and outbox with FOR UPDATE locking and optimistic version update. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java` | NEW | Persistence port for the bounded context aggregate/queries. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java` | NEW | Ordering use cases: create/get/cancel, idempotency request hash, state transitions and transactional outbox rows. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/web/CorrelationIdFilter.java` | NEW | Filter propagating/validating X-Correlation-Id via MDC and response header. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/main/java/com/example/ecommerce/order/web/PlatformHealthController.java` | NEW | Health controller for live and ready probes. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java` | NEW | Spring Boot integration tests with real PostgreSQL 18.7 Testcontainers for create/get/cancel, idempotency, validation, outbox rows and health. |
| `04_APPLICATION/ecommerce-platform/services/order-service/src/test/java/com/example/ecommerce/order/OrderStatusTest.java` | NEW | Unit test for order lifecycle transitions. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradlew` | COPIED | Gradle wrapper Unix script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar (binary, not pasted in markdown). |
| `04_APPLICATION/ecommerce-platform/services/order-service/gradle.lockfile` | GENERATED | Gradle dependency lock file produced by `--write-locks` and committed. |
| `04_APPLICATION/ecommerce-platform/services/order-service/settings-gradle.lockfile` | GENERATED | Gradle settings/buildscript lock file produced by `--write-locks` and committed. |

All service files in this first-slice reference are `NEW`; this reference is immutable once applied/validated. Any future change must be a new numbered reference `.md`.

---

This document is the complete implementation reference for the next approved service after the `catalog-service` bootstrap: **`order-service`**.

It follows the accepted architecture decisions:

- ADR-0001: Ordering is the second service in the first vertical slice (`catalog-service` → `order-service` → inventory → payment → audit).
- ADR-0002: `order-service` owns PostgreSQL database `orders`; Flyway owns schema migrations.
- ADR-0004: transactional outbox is written in the same database transaction as the order change.
- API inventory: REST `/v1/orders`, `Idempotency-Key` on unsafe commands, RFC 9457 Problem Details, `X-Correlation-Id` propagation, UTC timestamps, money in integer minor units + ISO-4217 currency.
- ADR-0014: independent service Gradle build with the shared `build-logic/` and `gradle/libs.versions.toml`.

 **🧒 Kid explanation of the bullet list:**
 - **"ADR-0001"** — "The first family decision: order-service comes second (after catalog-service)." ADR = "Architecture Decision Record" = **the family's written promises**.
 - **"ADR-0002"** — "Order-service owns its own database (`orders`). No other shop writes in it. And **Flyway** (the librarian) is the only one who changes its shape."
 - **"ADR-0004"** — "The carbon-copy out-tray is written **in the same pen stroke** as the order." (That's the whole outbox promise.)
 - **"API inventory"** — "Here's the menu of HTTP endpoints and rules."
 - **"ADR-0014"** — "Each shop is its own independent build, using the shared rulebook and parts list (from guide 01)."

The complete code was validated in a temporary copy of the repository with:

- Eclipse Temurin `21.0.13.1+2`
- Gradle `9.9.4` wrapper with verified SHA-256
- Spring Boot `4.2.0`
- PostgreSQL `18.7` via Testcontainers `2.0.5` (`testcontainers-postgresql`)
- PostgreSQL JDBC `42.7.15`
- Flyway `13.14.0` (`flyway-core` + `flyway-database-postgresql`)
- Docker Phase A stack (Engine `28.3.3` / Compose `2.39.2`)

 **🧒 Kid explanation of each item:**
 - **"Eclipse Temurin 21.0.13.1+2"** — "The exact brand + version of Java."
 - **"Gradle 9.9.4 wrapper with verified SHA-256"** — "The exact golden key (from guide 01), fingerprint verified."
 - **"Spring Boot 4.2.0"** — "The exact version of the 'shop kit'."
 - **"PostgreSQL 18.7 via Testcontainers 2.0.5"** — "The real database, started inside Docker for tests. Testcontainers = the 'magic box' that starts a real DB on demand."
 - **"PostgreSQL JDBC 42.7.15"** — "The driver that lets Java talk to PostgreSQL."
 - **"Flyway 13.14.0 (flyway-core + flyway-database-postgresql)"** — "The librarian (core) + its PostgreSQL-aware brain."
 - **"Docker Phase A stack (Engine 28.3.3 / Compose 2.39.2)"** — "The version of the shipping truck + its manager."

Validation result:

```text
BUILD SUCCESSFUL in 13s
14 actionable tasks: 10 executed, 4 up-to-date

OrderServiceIntegrationTests > getOrderAndCancelOrderWriteOutboxEventAndRespectState() PASSED
OrderServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
OrderServiceIntegrationTests > createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() PASSED
OrderStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED
```

Also validated at repository root:

```text
./scripts/verify-wrappers.sh   -> OK for catalog-service and order-service
./scripts/build-all.sh         -> BUILD SUCCESSFUL for both services
```

 **🧒 Kid explanation of the 4 tests:**
 - **`getOrderAndCancelOrderWriteOutboxEventAndRespectState`** — "We create an order, fetch it, cancel it (the right way), then try to cancel again (should give 409). We also check that **two** outbox rows exist (placed + cancelled)."
 - **`validationNotFoundAndHealthContractsWork`** — "We try invalid inputs (missing header → 400, bad currency → 400), fetch a missing order (→ 404), and hit `/health/live`, `/health/ready`, `/actuator/info`."
 - **`createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent`** — "**The star test.** We create an order, then create it again with the **same** Idempotency-Key → we get the **same orderId** (not a duplicate). Then we send the same key with **different** body → 409. We also verify the outbox row exists with `JSONB_TYPEOF(payload)` and correct `event_type`."
 - **`lifecycleAllowsOnlyDefinedTransitions`** — "Pure unit test on the traffic light: `PENDING_PAYMENT → CONFIRMED` ✅, `CANCELLED → CONFIRMED` ❌, `COMPLETED → CANCELLED` ❌, `COMPLETED.isTerminal()` ✅."

---

## 🚨 Important Lessons From Validation (Already Fixed in This Reference)

 **🧒 Kid version of this section:** "After the family built the kitchen, they tested it and found **six little surprises**. The family wrote them down so nobody has to suffer them again. **This section is the 'do not make these mistakes' scroll.**"

1. **Spring Boot 4 modular Flyway starter is required.** Adding only `flyway-core`, `flyway-database-postgresql` and `postgresql` does NOT auto-configure Flyway migrations in Spring Boot 4.2.0. The service must also use `spring-boot-starter-flyway`. Without it the integration tests failed with `relation "orders" does not exist`. This reference includes `spring-boot-starter-flyway`.
   > **🧒 What happened:** "The family added the Flyway **librarian** and the **driver**, but they forgot the **starter** — the thing that actually tells Spring Boot 'run the librarian at startup.' The kitchen tables were never built, so tests exploded with 'relation orders does not exist.' The fix: also add `spring-boot-starter-flyway`."

2. **Flyway version override works through Gradle conflict resolution.** Spring Boot 4.2.0 BOM manages Flyway `12.11.0`, while this project selects verified Flyway `13.14.0`. The resolved runtime version is `13.14.0`; the generated lockfile records it.
   > **🧒 What happened:** "Spring Boot's **BOM** (the 'everything fits together' book) recommends Flyway 12.11.0. We want 13.14.0 (newer, verified). Gradle picks the **newest version** when there's a conflict — which is 13.14.0. The lockfile takes a photo showing 13.14.0, so future builds stay consistent."

3. **`-Xlint:all -Werror` is enabled by shared conventions.** Custom exception classes extending `RuntimeException` need `private static final long serialVersionUID = 1L;`.
   > **🧒 What happened:** "The rulebook (guide 01) says 'treat warnings as errors.' Java warns when you write a custom exception class without `serialVersionUID` — a special number that says 'this class is safe to send over a wire.' So we added `private static final long serialVersionUID = 1L;` to every exception class. Without it, the build **fails on a warning.**"

4. **Use `./gradlew bootRun`, not `./gradlew run`.**
   > **🧒 What happened:** "Spring Boot's doorbell is called `bootRun`, not `run`. `run` is for a different kind of project. Saying `./gradlew run` gives 'task not found' — and the family learned to always type `bootRun`."

5. **Testcontainers tests require Docker running.** Tests start `postgres:18.7`, run Flyway `V1`, and remove the container after the test class finishes.
   > **🧒 What happened:** "Testcontainers starts a **real PostgreSQL** in Docker. If Docker isn't running, the tests can't start their database — and they fail with a 'cannot connect to Docker' error. So **before running tests, start Docker Desktop / Engine.**"

6. **Do not create order-service tests under `src/main/test`.** Correct path: `services/order-service/src/test/java/...`.
   > **🧒 What happened:** "Same trap as guide 01: tests belong in `src/test/java`, **not** `src/main/test/java`. Gradle only looks in `src/test/java`. Wrong drawer = tests never run."

---

## 🔍 Scope of This First Order Slice

 **🧒 Kid version:** "Here's **what the kitchen can do now**, and **what it can't do yet**. We are 100% honest about both."

Implemented:

- `POST /v1/orders` — create order in `PENDING_PAYMENT`, server-computed total, `Idempotency-Key`, request-hash idempotency conflict detection, correlation ID, Flyway-persisted order/lines, transactional outbox row `orders.order.placed.v1`.
- `GET /v1/orders/{orderId}` — fetch order with lines; 404 Problem Details if absent.
- `POST /v1/orders/{orderId}/cancel` — allowed state transitions only (`PENDING_PAYMENT` or `CONFIRMED` → `CANCELLED`), row lock + optimistic version, idempotent replay by cancel idempotency key, transactional outbox row `orders.order.cancelled.v1`.
- PostgreSQL schema: `orders`, `order_lines`, `outbox`, indexes and constraints.
- RFC 9457 Problem Details error responses with `code`, `correlationId` and validation `errors[]`.
- `/health/live`, DB-backed `/health/ready`, `/actuator/info`.
- Integration tests with real PostgreSQL 18.7 Testcontainer, real Flyway migration, real outbox JSONB rows, real HTTP requests.
- Dockerfile, service README, wrapper verification and root build scripts compatibility.

 **🧒 Kid translation:** "The kitchen can: take orders (with a receipt number), look up orders, cancel orders (the legal way), say 'I'm alive' (`/health/live`), say 'I'm ready, my database is up' (`/health/ready`), say 'here's my info' (`/actuator/info`), and hand out polite error slips. Everything is tested against a **real** PostgreSQL."

Deliberately deferred to later bounded slices (do not pretend these exist yet):

- OAuth2 resource-server/JWT security and scope/ownership checks (every service must validate JWT and deny by default in the security slice; this slice uses `customerRef` in the request body as a synthetic local placeholder).
- Synchronous calls to inventory-service and payment-service / checkout saga orchestration.
- Outbox Kafka relay and publishing to `ecom.orders.v1`; current slice persists the durable outbox row atomically, which is the prerequisite for the relay.
- `orders.order.confirmed.v1`, `orders.order.failed.v1`, order history, list/cursor pagination.
- Docker image build verification and digest pinning.
- Cloud resources/deployment; no cloud account is used.

 **🧒 Kid translation:** "The kitchen **cannot yet**: check who you are (no JWT yet — anyone can pretend to be any customer via `customerRef`), call the inventory shop or payment shop, actually **deliver** the out-tray notes to the messenger (the outbox **writes** notes but nobody **picks them up yet**), send confirmation/failure events, list all orders, paginate. And it doesn't ship as a verified Docker image yet. **These all come in later chapters.** We are honest about what's missing."

 **🧠 Forever memory hook:** *"The out-tray is written, but no messenger yet."* The `outbox` row exists (published_at = NULL), but the relay that reads it and phones Kafka is deferred. **This is deliberate — you don't want to build Kafka before you prove the outbox itself works.**

---

## 🏠 Absolute Base Path

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"
```

All relative paths below are under that exact `APP_ROOT`.

 **🧒 Kid explanation:** "Same front door as guide 01. Every path in this document is like 'front door → kitchen → top drawer.' If you set `APP_ROOT` once, every relative path below opens the right drawer."

---

## 🌳 File Tree (New Files for This Slice) — Each Branch Explained Like a Bedroom

```text
04_APPLICATION/ecommerce-platform/
├── gradle/
│   └── libs.versions.toml                         # UPDATE existing shared catalog
└── services/
    └── order-service/
        ├── Dockerfile
        ├── README.md
        ├── build.gradle
        ├── gradle/
        │   └── wrapper/
        │       ├── gradle-wrapper.jar             # copy from catalog-service / proof
        │       └── gradle-wrapper.properties
        ├── gradlew                                # copy from catalog-service / proof
        ├── gradlew.bat                            # copy from catalog-service / proof
        ├── settings.gradle
        ├── src/
        │   ├── main/
        │   │   ├── java/com/example/ecommerce/order/
        │   │   │   ├── OrderServiceApplication.java
        │   │   │   ├── api/
        │   │   │   │   ├── CancelOrderRequest.java
        │   │   │   │   ├── CreateOrderRequest.java
        │   │   │   │   ├── OrderController.java
        │   │   │   │   ├── OrderLineResponse.java
        │   │   │   │   ├── OrderResponse.java
        │   │   │   │   └── ProblemDetailsExceptionHandler.java
        │   │   │   ├── config/
        │   │   │   │   └── ClockConfig.java
        │   │   │   ├── domain/
        │   │   │   │   ├── IdempotencyConflictException.java
        │   │   │   │   ├── Order.java
        │   │   │   │   ├── OrderLine.java
        │   │   │   │   ├── OrderNotFoundException.java
        │   │   │   │   ├── OrderStateConflictException.java
        │   │   │   │   └── OrderStatus.java
        │   │   │   ├── outbox/
        │   │   │   │   ├── OrderEventFactory.java
        │   │   │   │   └── OutboxEvent.java
        │   │   │   ├── repository/
        │   │   │   │   ├── JdbcOrderRepository.java
        │   │   │   │   └── OrderRepository.java
        │   │   │   ├── service/
        │   │   │   │   └── OrderService.java
        │   │   │   └── web/
        │   │   │       ├── CorrelationIdFilter.java
        │   │   │       └── PlatformHealthController.java
        │   │   ├── resources/
        │   │   │   ├── application-local.yml
        │   │   │   ├── application.yml
        │   │   │   └── db/migration/V1__create_orders_schema.sql
        │   │   └── ... (no test files under src/main/test)
        │   └── test/
        │       └── java/com/example/ecommerce/order/
        │           ├── OrderServiceIntegrationTests.java
        │           └── OrderStatusTest.java
        ├── gradle.lockfile                       # generated by --write-locks
        └── settings-gradle.lockfile              # generated by --write-locks
```

### 🧒 "The kitchen tour" — each package and why it exists

 **`api/`** — **"the counter and the menu."** Everything a customer sees. `OrderController` takes orders, `CreateOrderRequest` is what the customer fills out, `OrderResponse` is what they get back, `ProblemDetailsExceptionHandler` hands out polite error slips.

 **`config/`** — **"the settings."** `ClockConfig` gives the shop a clock (so timestamps are testable — you can swap it for a frozen clock during tests).

 **`domain/`** — **"the shop's brain."** `Order`, `OrderLine`, `OrderStatus` (the traffic light), and the three exception types (`OrderNotFoundException`, `OrderStateConflictException`, `IdempotencyConflictException`). This is where the **business rules** live — pure logic, no database.

 **`outbox/`** — **"the carbon-copy machine."** `OrderEventFactory` builds the JSON envelope for `orders.order.placed.v1` and `orders.order.cancelled.v1`. `OutboxEvent` is the **record** that gets inserted into the outbox table.

 **`repository/`** — **"the librarian."** `OrderRepository` is the **interface** (the "what"), `JdbcOrderRepository` is the **implementation** (the "how"), using `JdbcTemplate` to read/write PostgreSQL.

 **`service/`** — **"the shop manager."** `OrderService` orchestrates everything: validate → compute hash → check idempotency → save order + lines + outbox in one transaction → return. **This is where the transactional outbox is written** (inside `@Transactional`).

 **`web/`** — **"the doorbell and the parcel tagger."** `CorrelationIdFilter` (same as catalog-service), `PlatformHealthController` (same as catalog-service, but `/health/ready` now checks the database with `SELECT 1`).

 **`resources/db/migration/`** — **"the librarian's instruction sheet."** `V1__create_orders_schema.sql` creates the three tables. Flyway runs it once per database and remembers it (in its own `flyway_schema_history` table).

 **🧠 Forever memory hook:** *"api = the counter. domain = the brain. repository = the librarian. service = the manager. outbox = the carbon-copy machine. web = the doorbell. config = the settings. migration = the librarian's sheet."* Eight rooms. Say them left to right.

---

# 1. Update the Shared Version Catalog — 📦 Adding New Parts to the Family's List

Full path: `$APP_ROOT/gradle/libs.versions.toml`

Replace with this complete content (it keeps the catalog-service entries and adds PostgreSQL, Flyway, Validation, JDBC/Flyway starter and Testcontainers):

```toml
[versions]
java = "21"
springBoot = "4.2.0"
checkstyle = "14.5.0"
jacoco = "0.8.16"
postgresql = "42.7.15"
flyway = "13.14.0"
testcontainers = "2.0.5"

[libraries]
spring-boot-dependencies = { module = "org.springframework.boot:spring-boot-dependencies", version.ref = "springBoot" }
spring-boot-starter-webmvc = { module = "org.springframework.boot:spring-boot-starter-webmvc" }
spring-boot-starter-actuator = { module = "org.springframework.boot:spring-boot-starter-actuator" }
spring-boot-starter-test = { module = "org.springframework.boot:spring-boot-starter-test" }
spring-boot-starter-validation = { module = "org.springframework.boot:spring-boot-starter-validation" }
spring-boot-starter-jdbc = { module = "org.springframework.boot:spring-boot-starter-jdbc" }
spring-boot-starter-flyway = { module = "org.springframework.boot:spring-boot-starter-flyway" }
postgresql-jdbc = { module = "org.postgresql:postgresql", version.ref = "postgresql" }
flyway-core = { module = "org.flywaydb:flyway-core", version.ref = "flyway" }
flyway-database-postgresql = { module = "org.flywaydb:flyway-database-postgresql", version.ref = "flyway" }
testcontainers-bom = { module = "org.testcontainers:testcontainers-bom", version.ref = "testcontainers" }
testcontainers-postgresql = { module = "org.testcontainers:testcontainers-postgresql" }

[plugins]
springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }
```

`build-logic/` and `config/checkstyle/checkstyle.xml` do **not** need changes for order-service.

### 🧒 What changed and why (the "new parts on the family list")

 **The family's parts list (from guide 01) had Java, Spring Boot, Checkstyle, JaCoCo. Now the family is opening a **kitchen** that needs **pots and pans** (PostgreSQL driver, Flyway, validation, Testcontainers). So we **add** those parts to the list. We do **not** remove the old ones — the toy-shop (catalog-service) still needs them.**

### 🧒 Line-by-line explanation of the NEW lines

| Line | What it means | Kid explanation |
|---|---|---|
| `postgresql = "42.7.15"` | PostgreSQL JDBC driver version. | "The version of the PostgreSQL driver (the Java-Postgres translator)." |
| `flyway = "13.14.0"` | Flyway version. | "The version of the librarian." |
| `testcontainers = "2.0.5"` | Testcontainers version. | "The version of the magic box that starts databases for tests." |
| `spring-boot-starter-validation = ...` | Spring Boot's validation starter (Bean Validation). | "The 'check the customer's form' kit — `@NotBlank`, `@Min`, `@Pattern`." |
| `spring-boot-starter-jdbc = ...` | Spring Boot's JDBC starter. | "The 'talk to a database' kit — `JdbcTemplate`." |
| `spring-boot-starter-flyway = ...` | Spring Boot's Flyway starter (**the missing piece from the lesson!**). | "The 'actually run the librarian at startup' kit. **Without this, Flyway does nothing.**" |
| `postgresql-jdbc = ...` | The actual PostgreSQL driver. | "The translator that turns Java calls into PostgreSQL commands." |
| `flyway-core = ...` | Flyway core library. | "The librarian's brain." |
| `flyway-database-postgresql = ...` | Flyway's PostgreSQL-aware add-on. | "The librarian's PostgreSQL language pack — Flyway 13 needs this separately for each DB." |
| `testcontainers-bom = ...` | Testcontainers BOM (Bill of Materials). | "The 'all Testcontainers pieces fit together' book." |
| `testcontainers-postgresql = ...` | Testcontainers PostgreSQL module. | "The magic box that starts a real PostgreSQL in Docker." |

 **🧠 Forever memory hook:** *"New kitchen, new parts: PostgreSQL + Flyway + Validation + Testcontainers."* Four new categories. Old toy-shop parts stay.

---

# 2. Order-Service Build and Runtime Files

---

## 📄 File: `services/order-service/settings.gradle`

Full path: `$APP_ROOT/services/order-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'order-service'

includeBuild('../../build-logic')

dependencyResolutionManagement {
    versionCatalogs {
        create('libs') {
            from(files('../../gradle/libs.versions.toml'))
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The kitchen's cover page — same recipe as the toy-shop's cover page, just a different name."**

 Compare with `catalog-service/settings.gradle` (guide 01): the **only** change is `rootProject.name = 'order-service'`. Everything else is **identical** — plugins, `includeBuild('../../build-logic')`, and the `libs` version catalog.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `pluginManagement { ... }` | Where to find Gradle plugins. | "Where do we shop for plugins?" |
| `rootProject.name = 'order-service'` | This shop's name. | "My name is `order-service`." (The **only** difference from catalog-service!) |
| `includeBuild('../../build-logic')` | Link the shared rulebook. | "Link the family rulebook." |
| `dependencyResolutionManagement { versionCatalogs { create('libs') { ... } } }` | Load the shared parts list. | "Load the family parts list as `libs`." |

 **🧠 Forever memory hook:** *"Same cover page, one word different."* If you've seen `catalog-service/settings.gradle`, this is the same file with a different `rootProject.name`.

---

## 📄 File: `services/order-service/build.gradle`

Full path: `$APP_ROOT/services/order-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Ordering bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

### 🧒 What is this file? (Analogy)

 **"The kitchen's to-do card."**

 - Applies the same three plugins as `catalog-service`: the Java rulebook, the Spring Boot plugin, the Spring Boot rulebook.
 - Adds **five** new runtime dependencies: validation, Flyway starter, PostgreSQL driver, Flyway core, Flyway PostgreSQL.
 - Adds **two** test dependencies: Testcontainers BOM + Testcontainers PostgreSQL.

 **The list is short because the rulebook (guide 01) already gave us web, actuator, and test starter.**

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `plugins { ... }` | Same three plugins as catalog-service. | "Same rulebook, same Spring Boot." |
| `group = 'com.example.ecommerce'` | Group ID. | "Family name." |
| `version = '0.1.0-SNAPSHOT'` | Version. | "Version 0.1.0-SNAPSHOT." |
| `description = 'Ordering bounded context service'` | Description. | "I am the ordering shop." |
| `dependencies {` | Start dependencies. | "What does the kitchen need?" |
| `implementation libs.spring.boot.starter.validation` | Add Bean Validation (`@NotBlank`, `@Min`, `@Pattern`). | "The 'check the customer's form' kit." |
| `implementation libs.spring.boot.starter.flyway` | **The star fix** — makes Flyway actually run at startup. | "The 'actually run the librarian' kit. **Without this, Flyway does nothing.**" |
| `implementation libs.postgresql.jdbc` | PostgreSQL driver. | "The translator." |
| `implementation libs.flyway.core` | Flyway core. | "The librarian's brain." |
| `implementation libs.flyway.database.postgresql` | Flyway PostgreSQL add-on. | "The librarian's PostgreSQL language pack." |
| `testImplementation platform(libs.testcontainers.bom)` | Import Testcontainers BOM as a platform. | "Tell Gradle: use the Testcontainers 'fit together' book." |
| `testImplementation libs.testcontainers.postgresql` | Testcontainers PostgreSQL module. | "The magic box that starts PostgreSQL for tests." |

 **🧠 Forever memory hook:** *"Validation + Flyway starter + Postgres driver + Flyway core + Flyway PG = 5 runtime. Testcontainers BOM + Postgres = 2 test. Total 7 new lines."*

 **⚠️ The lesson remembered:** If you forget `spring-boot-starter-flyway`, Flyway won't run, `orders` table never gets created, and tests fail with `relation "orders" does not exist`. **This one line is the fix from Lesson 1.**

---

## 📄 File: `services/order-service/gradle/wrapper/gradle-wrapper.properties`

Full path: `$APP_ROOT/services/order-service/gradle/wrapper/gradle-wrapper.properties`

```properties
distributionBase=GRADLE_USER_HOME
distributionPath=wrapper/dists
distributionUrl=https\://services.gradle.org/distributions/gradle-9.9.4-bin.zip
networkTimeout=10000
retries=0
retryBackOffMs=500
validateDistributionUrl=true
zipStoreBase=GRADLE_USER_HOME
zipStorePath=wrapper/dists
distributionSha256Sum=b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

### 🧒 What is this file? (Analogy)

 **"The kitchen's golden key instruction card — identical to the toy-shop's."**

 Same Gradle 9.9.4, same SHA-256 fingerprint `b2e948...`. Why? Because **both shops use the same Gradle** (the family promise). If they used different Gradle versions, the rulebook couldn't be shared.

### 🧒 Line-by-line explanation

Same as guide 01's `catalog-service/gradle/wrapper/gradle-wrapper.properties`. The only purpose here is: **pin Gradle 9.9.4 and verify its SHA-256**.

 **🧠 Forever memory hook:** *"Same golden key, same fingerprint."* Both services use identical `gradle-wrapper.properties`. That's not lazy — that's the **one-key-set** promise.

---

## 📄 File: `services/order-service/Dockerfile`

Full path: `$APP_ROOT/services/order-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/order-service/Dockerfile -t ecom-order-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/order-service services/order-service
RUN chmod +x services/order-service/gradlew \
    && cd services/order-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/order-service/build/libs/order-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

### 🧒 What is this file? (Analogy)

 **"The kitchen's shipping box recipe — same as the toy-shop's, only the copied folder is `order-service`."**

 Two stages:
 1. **Build** — start with a big JDK, copy the parts, run `bootJar`, get `order-service.jar`.
 2. **Run** — start with a small JRE, create user 10001, copy the jar from stage 1, become user 10001, expose 8080, start the jar.

### 🧒 Line-by-line explanation (differences from guide 01)

| Line | What it means | Kid explanation |
|---|---|---|
| `COPY services/order-service services/order-service` | Copy the **order-service** folder. | "Copy the kitchen, not the toy-shop." |
| `COPY --from=build .../order-service/build/libs/order-service.jar ...` | Copy the order-service jar. | "Bring in the kitchen's jar." |

Everything else is **byte-identical to guide 01's Dockerfile**. The build context is still the **repository root**, so the `-f` flag is required.

 **🧠 Forever memory hook:** *"Same box recipe, different folder."* The `order-service/Dockerfile` differs from `catalog-service/Dockerfile` only in **three lines**: the `COPY` of the service folder, the jar path, and the image name in the comment.

 **⚠️ Note from original:** `eclipse-temurin:21-jdk` / `eclipse-temurin:21-jre` tags are not digest-pinned. Verify and pin digests before treating Docker build as course evidence.

---

## 📄 File: `services/order-service/README.md`

Full path: `$APP_ROOT/services/order-service/README.md`


# order-service — Ordering bounded context

First bounded implementation slice for the Ordering service:

- `POST /v1/orders` — creates a `PENDING_PAYMENT` order with `Idempotency-Key`
- `GET /v1/orders/{orderId}` — returns the order and lines
- `POST /v1/orders/{orderId}/cancel` — cancels an allowed state with `Idempotency-Key`
- PostgreSQL persistence via Flyway migration
- transactional outbox row written atomically with the order mutation
- RFC 9457 Problem Details error responses with correlation ID
- `/health/live`, `/health/ready` and `/actuator/info`

Out of scope for this slice: OAuth2 resource-server/JWT security, synchronous calls to inventory
and payment, outbox Kafka relay, order history endpoint, list/pagination endpoint, DynamoDB,
deployment manifests and cloud resources.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-order-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=orders \
  -e POSTGRES_USER=orders \
  -e POSTGRES_PASSWORD=orders \
  postgres:18.7
```

## Run

```bash
cd services/order-service
./gradlew --no-daemon bootRun
```

## Smoke requests

```bash
curl -i -X POST http://localhost:8080/v1/orders \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-order-001' \
  -H 'X-Correlation-Id: local-demo-1' \
  -d '{"customerRef":"cust_synthetic_001","currency":"USD","lines":[{"sku":"SKU-001","quantity":2,"unitPriceMinor":1299}]}'
```
```

### 🧒 What is this file? (Analogy)

 **"The kitchen's welcome mat."**

 Tells a visitor:
 1. **What the kitchen does** (three endpoints + storage + outbox + errors + health).
 2. **What it does NOT do yet** (the "Out of scope" line).
 3. **How to start a local PostgreSQL** (the `docker run` command).
 4. **How to run the shop** (`./gradlew bootRun`).
 5. **A ready-made curl** to try the `POST /v1/orders` endpoint.

### 🧒 Section-by-section explanation

| Section | What it covers | Kid explanation |
|---|---|---|
| **Intro** | "First bounded implementation slice" — what this is. | "This is the first real slice of the ordering shop." |
| **Bullet list** | The exact behaviors implemented. | "Here's what it can do." |
| **Out of scope** | What's deferred (JWT, Kafka relay, etc.). | "Here's what it **cannot** do yet — no secrets, honest list." |
| **Local PostgreSQL** | The `docker run` command to start Postgres 18.7 on port 5432 with db/user/password = `orders`. | "The one-liner to start your local database." |
| **Run** | `./gradlew bootRun`. | "How to open the shop." |
| **Smoke requests** | A complete curl command. | "Here's a ready-made request — copy, paste, watch it work." |

 **🧠 Forever memory hook:** *"Welcome mat says: what it does, what it doesn't, how to start, how to try."* Four things every README should have.

---

## 📄 File: `services/order-service/src/main/resources/application.yml`

Full path: `$APP_ROOT/services/order-service/src/main/resources/application.yml`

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

### 🧒 What is this file? (Analogy)

 **"The kitchen's settings board — same shape as the toy-shop's, plus a big new 'database' section."**

 Everything from guide 01's `application.yml` is preserved. **New**:
 - `spring.datasource.*` — **where is the database?** Default: `jdbc:postgresql://localhost:5432/orders`, user `orders`, password `orders`. **All overridable via env vars** (`DB_URL`, `DB_USERNAME`, `DB_PASSWORD`).
 - `spring.datasource.hikari.maximum-pool-size: 10` — how many DB connections the shop keeps open.
 - `spring.datasource.hikari.connection-timeout: 3000` — how long to wait for a free connection (3 seconds).
 - `spring.flyway.*` — **turn on the librarian.** `locations: classpath:db/migration` says "look in `src/main/resources/db/migration/` for `V*.sql` files." `baseline-on-migrate: false` says "don't pretend an old database is already migrated — fail loudly if history is missing."

### 🧒 Line-by-line explanation (focus on the new datasource + flyway blocks)

| Line | What it means | Kid explanation |
|---|---|---|
| `spring.datasource.url` | `${DB_URL:jdbc:postgresql://localhost:5432/orders}` — "use env `DB_URL` if set, else this default." | "Where's the database? Env var if present, else localhost/orders." |
| `spring.datasource.username` | `${DB_USERNAME:orders}` — env override or `orders`. | "DB user." |
| `spring.datasource.password` | `${DB_PASSWORD:orders}` — env override or `orders`. | "DB password." |
| `hikari.maximum-pool-size: 10` | Max 10 simultaneous DB connections. | "Keep 10 phone lines open to the DB — no more." |
| `hikari.connection-timeout: 3000` | 3s to get a free connection, else fail. | "Wait 3 seconds for a line, then give up." |
| `spring.flyway.enabled: true` | Turn Flyway on. | "Run the librarian at startup." |
| `spring.flyway.locations: classpath:db/migration` | Where to find `V*.sql` files. | "Look in `db/migration` for the librarian's sheets." |
| `spring.flyway.baseline-on-migrate: false` | Don't silently baseline. | "If history is missing, shout — don't pretend." |

 **🧠 Forever memory hook:** *"DB_URL, DB_USERNAME, DB_PASSWORD — three env vars that override the defaults."* This is how you point the app at a different database in a different environment without editing code.

 **🎯 Why env overrides?** Because in a Docker/Kubernetes environment, you pass `DB_URL=...` as an env var; you never bake secrets into the image. **This is a security best practice.**

---

## 📄 File: `services/order-service/src/main/resources/application-local.yml`

Full path: `$APP_ROOT/services/order-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

### 🧒 What is this file? (Analogy)

 **"The kitchen's 'local mode' settings — identical to guide 01's."**

 Same content as `catalog-service/src/main/resources/application-local.yml`. Root at INFO, our package at DEBUG. Why identical? Because the family promises consistency.

 **🧠 Forever memory hook:** *"Local profile: quiet everywhere, loud in our package."*

---

## 📄 File: `services/order-service/src/main/resources/db/migration/V1__create_orders_schema.sql`

Full path: `$APP_ROOT/services/order-service/src/main/resources/db/migration/V1__create_orders_schema.sql`

```sql
CREATE TABLE orders (
    id VARCHAR(64) PRIMARY KEY,
    customer_ref VARCHAR(128) NOT NULL,
    status VARCHAR(32) NOT NULL,
    total_amount_minor BIGINT NOT NULL CHECK (total_amount_minor >= 0),
    currency CHAR(3) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    cancel_idempotency_key VARCHAR(128),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT uq_orders_customer_idempotency UNIQUE (customer_ref, idempotency_key),
    CONSTRAINT ck_orders_status CHECK (
        status IN ('PENDING_PAYMENT', 'CONFIRMED', 'FULFILLING', 'COMPLETED', 'FAILED', 'CANCELLED')
    ),
    CONSTRAINT ck_orders_currency CHECK (currency ~ '^[A-Z]{3}$')
);

CREATE TABLE order_lines (
    id BIGSERIAL PRIMARY KEY,
    order_id VARCHAR(64) NOT NULL REFERENCES orders (id) ON DELETE CASCADE,
    sku VARCHAR(128) NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price_minor BIGINT NOT NULL CHECK (unit_price_minor >= 0),
    currency CHAR(3) NOT NULL,
    line_total_minor BIGINT NOT NULL CHECK (line_total_minor = quantity * unit_price_minor),
    created_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT uq_order_lines_order_sku UNIQUE (order_id, sku)
);

CREATE INDEX idx_order_lines_order_id ON order_lines (order_id);
CREATE INDEX idx_orders_customer_created ON orders (customer_ref, created_at DESC);

CREATE TABLE outbox (
    id UUID PRIMARY KEY,
    event_id UUID NOT NULL UNIQUE,
    event_type TEXT NOT NULL,
    aggregate_id TEXT NOT NULL,
    payload JSONB NOT NULL,
    headers JSONB NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    published_at TIMESTAMPTZ NULL,
    attempts INTEGER NOT NULL DEFAULT 0,
    last_error TEXT NULL
);

CREATE INDEX idx_outbox_unpublished ON outbox (created_at) WHERE published_at IS NULL;
```

### 🧒 What is this file? (Analogy)

 **"The librarian's first instruction sheet."**

 This file builds **three tables** the moment the app first starts (Flyway runs it **once**, then records "V1 done" in a hidden `flyway_schema_history` table):

 1. **`orders`** — the main ledger. **13 columns**, with **three safety checks** (unique key, status whitelist, currency format).
 2. **`order_lines`** — the itemized page. **8 columns**, one row per SKU, with a check that `line_total = quantity × unit_price`.
 3. **`outbox`** — the carbon-copy out-tray. **10 columns**, one row per event.

 Plus **three indexes** to make queries fast.

### 🧒 Table 1: `orders` — the main ledger, column by column

| Column | Type | What it stores | Kid explanation |
|---|---|---|---|
| `id` | `VARCHAR(64) PRIMARY KEY` | The order ID, e.g., `ord_a1b2c3d4...`. | "The order's unique name." |
| `customer_ref` | `VARCHAR(128) NOT NULL` | Who placed the order. | "The customer's name." |
| `status` | `VARCHAR(32) NOT NULL` | Current status (`PENDING_PAYMENT`, etc.). | "The traffic light's current colour." |
| `total_amount_minor` | `BIGINT NOT NULL CHECK >= 0` | Total in minor units (cents). | "How much money, in cents." |
| `currency` | `CHAR(3) NOT NULL` | `USD`, `EUR`, etc. | "Which money." |
| `idempotency_key` | `VARCHAR(128) NOT NULL` | The receipt number. | "The receipt number." |
| `request_hash` | `VARCHAR(64) NOT NULL` | SHA-256 of the request body — proves "same key + same body". | "A fingerprint of the request, so we know if the retry really is the same." |
| `correlation_id` | `VARCHAR(128) NOT NULL` | The `X-Correlation-Id` from the create request. | "The request's tag — so we can trace it later." |
| `cancel_idempotency_key` | `VARCHAR(128)` (nullable) | The receipt number of the cancel request (null until cancelled). | "The cancel receipt number (empty until cancelled)." |
| `created_at` | `TIMESTAMPTZ NOT NULL` | When created (UTC). | "When placed." |
| `updated_at` | `TIMESTAMPTZ NOT NULL` | When last updated. | "When last touched." |
| `version` | `BIGINT NOT NULL DEFAULT 0` | Optimistic lock — increments on every update. | "A counter that catches two people editing at once." |

### 🧒 The three `CONSTRAINT` checks

| Constraint | What it enforces | Kid explanation |
|---|---|---|
| `uq_orders_customer_idempotency UNIQUE (customer_ref, idempotency_key)` | No two orders for the **same customer** with the **same receipt number**. | "One customer, one receipt number = one order. No duplicates." |
| `ck_orders_status CHECK (status IN (...))` | Status must be one of the six allowed values. | "The traffic light only has six colours." |
| `ck_orders_currency CHECK (currency ~ '^[A-Z]{3}$')` | Currency must be exactly 3 uppercase letters. | "Currency must look like `USD` or `EUR`, not `usd` or `US Dollars`." |

### 🧒 Table 2: `order_lines` — the itemized page

| Column | Type | What it stores | Kid explanation |
|---|---|---|---|
| `id` | `BIGSERIAL PRIMARY KEY` | Auto-increment row ID. | "A number just for this line." |
| `order_id` | `VARCHAR(64) NOT NULL REFERENCES orders(id) ON DELETE CASCADE` | Which order. | "Which order this line belongs to." |
| `sku` | `VARCHAR(128) NOT NULL` | The product's SKU. | "Which product." |
| `quantity` | `INTEGER NOT NULL CHECK > 0` | How many. | "How many." |
| `unit_price_minor` | `BIGINT NOT NULL CHECK >= 0` | Price per unit in minor units. | "Price each, in cents." |
| `currency` | `CHAR(3) NOT NULL` | Currency. | "Which money." |
| `line_total_minor` | `BIGINT NOT NULL CHECK = quantity * unit_price_minor` | Line total. | "Quantity × price. The DB checks it equals!" |
| `created_at` | `TIMESTAMPTZ NOT NULL` | When added. | "When added." |

Plus `UNIQUE (order_id, sku)` — **one line per SKU per order** (no duplicate SKUs).

### 🧒 Table 3: `outbox` — the carbon-copy out-tray

| Column | Type | What it stores | Kid explanation |
|---|---|---|---|
| `id` | `UUID PRIMARY KEY` | Row's own ID. | "The note's own ID." |
| `event_id` | `UUID NOT NULL UNIQUE` | The event's ID (shared with the messenger later). | "The event's ID for Kafka later." |
| `event_type` | `TEXT NOT NULL` | `orders.order.placed.v1` or `.cancelled.v1`. | "Which kind of note." |
| `aggregate_id` | `TEXT NOT NULL` | Which order it belongs to. | "Which order it's about." |
| `payload` | `JSONB NOT NULL` | The full event envelope as JSONB. | "The note's content (JSON)." |
| `headers` | `JSONB NOT NULL` | Kafka-style headers (eventType, correlationId, schemaSubject). | "Extra labels for Kafka later." |
| `created_at` | `TIMESTAMPTZ NOT NULL` | When written. | "When written." |
| `published_at` | `TIMESTAMPTZ NULL` | When the messenger delivered it (NULL = still in out-tray). | "Empty until the messenger picks it up." |
| `attempts` | `INTEGER NOT NULL DEFAULT 0` | How many delivery attempts. | "How many tries the messenger made." |
| `last_error` | `TEXT NULL` | Last failure reason. | "What went wrong last time." |

Plus the index:
```sql
CREATE INDEX idx_outbox_unpublished ON outbox (created_at) WHERE published_at IS NULL;
```
 **🧒 Why this index?** "The messenger will constantly ask 'give me all unpublished notes, oldest first.' This **partial index** answers that query in microseconds, and only stores rows where `published_at IS NULL` — the out-tray, not the whole archive."

### 🧒 The three indexes

| Index | Purpose | Kid explanation |
|---|---|---|
| `idx_order_lines_order_id` | Fast lookup of lines by `order_id`. | "Fast phone-book to find an order's lines." |
| `idx_orders_customer_created` | Fast lookup of a customer's orders, newest first. | "Fast 'show me this customer's recent orders'." |
| `idx_outbox_unpublished` | Fast lookup of unpublished outbox rows. | "Fast 'show me the notes still in the out-tray'." |

 **🧠 Forever memory hook:** *"Three tables: orders (ledger), order_lines (items), outbox (out-tray). Three checks: unique key, status whitelist, currency format. Three indexes: lines-by-order, orders-by-customer, unpublished-outbox."*

 **🎯 Why `request_hash` and `cancel_idempotency_key`?** Because we need to distinguish **"same retry"** from **"same key, different body"** — the former returns 201 with the same order, the latter returns 409. Without `request_hash`, we couldn't tell them apart. And `cancel_idempotency_key` proves that a **cancel retry** returns 200 with the same cancelled order instead of a conflict.

---

# 3. Main Java Source Files

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/OrderServiceApplication.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/OrderServiceApplication.java`

```java
package com.example.ecommerce.order;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class OrderServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(OrderServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The kitchen's front door — identical to guide 01's `CatalogServiceApplication` with just the class name changed."**

### 🧒 Line-by-line explanation

Same as guide 01. The **only** change: class is `OrderServiceApplication` and package is `...order`.

 **🧠 Forever memory hook:** *"Front door = `@SpringBootApplication` + `SpringApplication.run(...)`."*

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/api/CancelOrderRequest.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/CancelOrderRequest.java`

```java
package com.example.ecommerce.order.api;

import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;

public record CancelOrderRequest(@NotBlank @Size(max = 64) String reason) {
}
```

### 🧒 What is this file? (Analogy)

 **"The cancel form."**

 When someone says "cancel this order," they fill out a tiny slip saying **why** (`reason`). This record holds that slip. Validation says: **reason must not be blank** and **at most 64 characters**.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `package ...api;` | Package. | "Counter folder." |
| `import ...NotBlank;` | Import the "not blank" annotation. | "Borrow 'must not be empty' rule." |
| `import ...Size;` | Import the "size" annotation. | "Borrow 'max length' rule." |
| `public record CancelOrderRequest(@NotBlank @Size(max = 64) String reason) { }` | A record with one field `reason`. | "The slip has one line: why are you cancelling? Must be non-empty, max 64 chars." |

 **🧠 Forever memory hook:** *"Cancel = one field: reason."*

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/api/CreateOrderRequest.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/CreateOrderRequest.java`

```java
package com.example.ecommerce.order.api;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

import java.util.List;

public record CreateOrderRequest(
        @NotBlank @Size(max = 128) String customerRef,
        @NotBlank @Pattern(regexp = "^[A-Z]{3}$") String currency,
        @NotEmpty @Size(max = 100) List<@Valid OrderLineRequest> lines) {

    public record OrderLineRequest(
            @NotBlank @Size(max = 128) String sku,
            @NotNull @Min(1) @Max(100_000) Integer quantity,
            @NotNull @Min(0) Long unitPriceMinor) {
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The order form — with a 'sanity check' on every field."**

 The customer fills out: **customerRef** (who), **currency** (which money), **lines** (what they're buying). Every field has a rule:
 - `customerRef`: not blank, max 128 chars.
 - `currency`: exactly 3 uppercase letters (`^[A-Z]{3}$` — regex!).
 - `lines`: at least 1 line, at most 100 lines.
 - Each line: `sku` not blank max 128; `quantity` between 1 and 100,000; `unitPriceMinor` >= 0.

 **`List<@Valid OrderLineRequest>`** means: "for each line, run the validation rules on that line too."

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@NotBlank @Size(max = 128) String customerRef` | Must not be blank, max 128 chars. | "Who? Not empty, not too long." |
| `@NotBlank @Pattern(regexp = "^[A-Z]{3}$") String currency` | Must not be blank, exactly 3 uppercase letters. | "Money? Three capital letters like USD." |
| `@NotEmpty @Size(max = 100) List<@Valid OrderLineRequest> lines` | At least 1, at most 100 lines; validate each line. | "At least one item, at most 100, each item checked too." |
| `public record OrderLineRequest(` | Nested record for a single line. | "One item on the order." |
| `@NotBlank @Size(max = 128) String sku` | SKU must not be blank, max 128. | "Which product? Not empty." |
| `@NotNull @Min(1) @Max(100_000) Integer quantity` | Quantity must be present, 1..100000. | "How many? At least 1, at most 100,000." |
| `@NotNull @Min(0) Long unitPriceMinor` | Unit price must be present, >= 0. | "Price each? Not null, not negative." |

 **🧠 Forever memory hook:** *"Create = 3 fields (who, money, items) + line = 3 fields (sku, qty, price). Each has a rule."*

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderController.java`

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.service.OrderService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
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

    public OrderController(OrderService orderService) {
        this.orderService = orderService;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public OrderResponse createOrder(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateOrderRequest request) {
        Order order = orderService.createOrder(request, idempotencyKey);
        return OrderResponse.from(order);
    }

    @GetMapping("/{orderId}")
    public OrderResponse getOrder(@PathVariable("orderId") String orderId) {
        return OrderResponse.from(orderService.getOrder(orderId));
    }

    @PostMapping("/{orderId}/cancel")
    public OrderResponse cancelOrder(
            @PathVariable("orderId") String orderId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CancelOrderRequest request) {
        Order order = orderService.cancelOrder(orderId, idempotencyKey, request);
        return OrderResponse.from(order);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The counter with three doors."**

 - **Door 1 — `POST /v1/orders`** — "I want to order." Needs `Idempotency-Key` header, JSON body. Returns 201 CREATED with the order.
 - **Door 2 — `GET /v1/orders/{orderId}`** — "Show me order X." Returns 200 with the order.
 - **Door 3 — `POST /v1/orders/{orderId}/cancel`** — "Cancel order X, reason Y." Needs `Idempotency-Key` header, JSON body. Returns 200 with the cancelled order.

 **The counter does not contain business logic** — it just translates HTTP to Java and hands off to `OrderService`. This is the **thin controller** pattern.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@RestController` | "Return JSON." | "I'm a JSON counter." |
| `@RequestMapping("/v1/orders")` | Base path. | "My address starts at `/v1/orders`." |
| `private final OrderService orderService;` | Dependency. | "I need the shop manager to do the real work." |
| `public OrderController(OrderService orderService)` | Constructor injection. | "Spring, please give me a shop manager." |
| `@PostMapping` | Handle POST at base path. | "When someone POSTs to `/v1/orders`..." |
| `@ResponseStatus(HttpStatus.CREATED)` | Return 201 on success. | "...return 201 CREATED." |
| `@RequestHeader("Idempotency-Key") String idempotencyKey` | Read the `Idempotency-Key` header. | "Read the receipt number from the header." |
| `@Valid @RequestBody CreateOrderRequest request` | Parse and validate the body. | "Read and validate the order form." |
| `orderService.createOrder(request, idempotencyKey)` | Delegate to the service. | "Hand it to the shop manager." |
| `return OrderResponse.from(order)` | Convert domain object to response DTO. | "Wrap the shop's answer in a response envelope." |
| `@GetMapping("/{orderId}")` | Handle GET with a path variable. | "When someone GETs `/v1/orders/X`..." |
| `@PathVariable("orderId") String orderId` | Extract `X` from path. | "...grab X." |
| `orderService.getOrder(orderId)` | Delegate. | "Ask the shop manager." |
| `@PostMapping("/{orderId}/cancel")` | Handle POST to `/v1/orders/X/cancel`. | "When someone POSTs to `/v1/orders/X/cancel`..." |
| `orderService.cancelOrder(orderId, idempotencyKey, request)` | Delegate. | "Ask the shop manager to cancel." |

 **🧠 Forever memory hook:** *"Controller = translate HTTP ↔ Java. Service = business logic."* **Never put business logic in the controller.**

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderLineResponse.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderLineResponse.java`

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.OrderLine;

public record OrderLineResponse(String sku, int quantity, long unitPriceMinor, long lineTotalMinor) {
    public static OrderLineResponse from(OrderLine line) {
        return new OrderLineResponse(line.sku(), line.quantity(), line.unitPriceMinor(), line.lineTotalMinor());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The shape of a line in the response."**

 When we return an order, each line looks like `{"sku":"SKU-001","quantity":2,"unitPriceMinor":1299,"lineTotalMinor":2598}`. This record is that shape. The static `from(OrderLine)` converts the domain object to the response DTO.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public record OrderLineResponse(...)` | 4 fields: sku, quantity, unit price, line total. | "A line in the response." |
| `public static OrderLineResponse from(OrderLine line)` | Static factory. | "Make a response from a domain line." |
| `return new OrderLineResponse(line.sku(), ...)` | Copy the four fields. | "Copy the four values." |

 **🎯 Why a separate DTO?** Because the **domain** (`OrderLine`) is a business object (it validates rules); the **response** (`OrderLineResponse`) is a **wire format**. Keeping them separate means the API can evolve independently of the domain — the API contract is decoupled from internal representation.

 **🧠 Forever memory hook:** *"Response DTO = what the customer sees. Domain = what the shop believes."*

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/api/OrderResponse.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/OrderResponse.java`

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.Order;

import java.time.Instant;
import java.util.List;

public record OrderResponse(
        String orderId,
        String customerRef,
        String status,
        long totalAmountMinor,
        String currency,
        List<OrderLineResponse> lines,
        String correlationId,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public static OrderResponse from(Order order) {
        return new OrderResponse(
                order.id(),
                order.customerRef(),
                order.status().name(),
                order.totalAmountMinor(),
                order.currency(),
                order.lines().stream().map(OrderLineResponse::from).toList(),
                order.correlationId(),
                order.createdAt(),
                order.updatedAt(),
                order.version());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The shape of the order response."**

 When we return an order, it's a **10-field JSON object**: `orderId`, `customerRef`, `status`, `totalAmountMinor`, `currency`, `lines` (array), `correlationId`, `createdAt`, `updatedAt`, `version`. The `from(Order)` method converts a domain `Order` to this DTO.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public record OrderResponse(...)` | 10 fields. | "The full order, as the customer sees it." |
| `String orderId` | Order ID. | "The order's name." |
| `String customerRef` | Customer. | "Who ordered." |
| `String status` | `PENDING_PAYMENT`, etc. | "Traffic light colour." |
| `long totalAmountMinor` | Total in cents. | "Total in cents." |
| `String currency` | `USD`, etc. | "Which money." |
| `List<OrderLineResponse> lines` | The items. | "The items." |
| `String correlationId` | Request tag. | "The tag from the create request." |
| `Instant createdAt` | Timestamp. | "When created." |
| `Instant updatedAt` | Timestamp. | "When last updated." |
| `long version` | Optimistic lock. | "Version counter." |
| `order.status().name()` | Convert enum to string. | "Traffic light colour as text." |
| `order.lines().stream().map(OrderLineResponse::from).toList()` | Map each line. | "Turn each domain line into a response line." |

 **🧠 Forever memory hook:** *"OrderResponse = 10 fields. Three IDs, three money fields, one status, one lines array, two timestamps, one version."* (10 total.)

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.order.api;

import com.example.ecommerce.order.domain.IdempotencyConflictException;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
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

### 🧒 What is this file? (Analogy)

 **"The polite error slip writer."**

 Whenever **any** of these exceptions is thrown by **any** controller, this `@RestControllerAdvice` catches it and turns it into an **RFC 9457 Problem Details JSON**. Seven exception types handled:

 | Exception | HTTP status | Error code |
 |---|---|---|
 | `OrderNotFoundException` | 404 | `ORDER_NOT_FOUND` |
 | `IdempotencyConflictException` | 409 | `IDEMPOTENCY_KEY_REUSED` |
 | `OrderStateConflictException` | 409 | `ORDER_STATE_CONFLICT` |
 | `MethodArgumentNotValidException` | 400 | `VALIDATION_ERROR` (with `errors[]`) |
 | `MissingRequestHeaderException` | 400 | `MISSING_HEADER` |
 | `HttpMessageNotReadableException` | 400 | `INVALID_REQUEST_BODY` |
 | `IllegalArgumentException` | 400 | `INVALID_REQUEST` |

 **Every slip has the same shape:** `title`, `detail`, `instance` (request URI), `code`, `correlationId`. The validation slip adds `errors[]` — an array of `{field, reason}`.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@RestControllerAdvice` | "Catch exceptions from all controllers." | "I'm the slip-writer for the whole shop." |
| `@ExceptionHandler(OrderNotFoundException.class)` | "When this exception is thrown..." | "When someone asks for a missing order..." |
| `return problem(HttpStatus.NOT_FOUND, ...)` | "...return this slip." | "...write a 404 slip with `ORDER_NOT_FOUND`." |
| `@ExceptionHandler(IdempotencyConflictException.class)` | Same for idempotency. | "Same key, different body = 409." |
| `@ExceptionHandler(OrderStateConflictException.class)` | Same for state conflict. | "Illegal traffic-light move = 409." |
| `@ExceptionHandler(MethodArgumentNotValidException.class)` | Validation error. | "Bad form = 400." |
| `List<Map<String, String>> errors = ...` | Collect each field error. | "List every bad field." |
| `detail.setProperty("errors", errors)` | Add `errors[]` to the slip. | "Attach the list." |
| `@ExceptionHandler(MissingRequestHeaderException.class)` | Missing required header. | "Forgot the header = 400." |
| `@ExceptionHandler(HttpMessageNotReadableException.class)` | Can't parse body. | "Broken JSON = 400." |
| `@ExceptionHandler(IllegalArgumentException.class)` | Generic bad input. | "Any other bad input = 400." |
| `private static ProblemDetail problem(...)` | Common helper. | "The slip writer's common template." |
| `ProblemDetail.forStatusAndDetail(status, detail)` | Create RFC 9457 slip. | "Make a standard slip." |
| `problemDetail.setTitle(title)` | Set title. | "The headline." |
| `problemDetail.setInstance(URI.create(request.getRequestURI()))` | Set instance = request path. | "Which path was being requested?" |
| `problemDetail.setProperty("code", code)` | Set our custom code. | "Our stable error code." |
| `problemDetail.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId())` | Set correlation ID from MDC. | "The request's tag — for support." |

 **🧠 Forever memory hook:** *"Seven handlers: 1 not-found, 2 conflicts, 4 bad-input."* And **every slip has 5 properties**: `title`, `detail`, `instance`, `code`, `correlationId`.

 **🎯 Why RFC 9457?** Because it's the **industry standard** for error responses. Tools like OpenAPI, Postman, and every API client understand it. It has a **stable shape** across all services — so clients can parse errors uniformly.

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/config/ClockConfig.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/config/ClockConfig.java`

```java
package com.example.ecommerce.order.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.time.Clock;

@Configuration
public class ClockConfig {
    @Bean
    Clock clock() {
        return Clock.systemUTC();
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The shop's clock."**

 A `Clock` bean that returns **UTC time**. Why a bean instead of just calling `Instant.now()`? Because during tests, we can swap the clock for a **frozen** clock — every `Instant.now()` returns the same value, making timestamps deterministic.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Configuration` | "This class provides beans." | "This file builds things the shop needs." |
| `@Bean` | "This method returns a Spring bean." | "Here's a thing the shop can borrow." |
| `Clock clock()` | Method name is the bean name. | "A clock." |
| `return Clock.systemUTC();` | Return a UTC clock. | "Use UTC — one time zone everywhere." |

 **🧠 Forever memory hook:** *"Clock is a bean, not a static call."* That way tests can freeze time.

 **🎯 Why UTC?** Because **microservices live in many time zones** — if one uses UTC and another uses local time, timestamps become a nightmare. **Store UTC always.** Display in local time only at the UI.

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/IdempotencyConflictException.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/IdempotencyConflictException.java`

```java
package com.example.ecommerce.order.domain;

public class IdempotencyConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public IdempotencyConflictException(String message) {
        super(message);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'same receipt number, different order' exception."**

 Thrown when a customer sends the **same `Idempotency-Key`** twice with **different bodies**. The `ProblemDetailsExceptionHandler` turns this into a **409 Conflict** with code `IDEMPOTENCY_KEY_REUSED`.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `extends RuntimeException` | Unchecked exception. | "A 'surprise' error — controllers don't have to catch it." |
| `private static final long serialVersionUID = 1L;` | Required because of `-Werror` + `-Xlint:all`. | "A number so Java is happy to ship this exception over a wire. Without it, the build fails on a warning." |
| `public IdempotencyConflictException(String message)` | Constructor. | "Build it with a message." |
| `super(message)` | Pass message to `RuntimeException`. | "Give the message to the parent." |

 **🧠 Forever memory hook:** *"Every custom exception needs `serialVersionUID = 1L`."* Otherwise `-Werror` fails the build.

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/Order.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/Order.java`

```java
package com.example.ecommerce.order.domain;

import java.time.Instant;
import java.util.List;

public record Order(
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
        long version,
        List<OrderLine> lines) {

    public Order {
        lines = List.copyOf(lines);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The order — the shop's brain's main data type."**

 A record with **13 fields**: id, customerRef, status (the traffic light), totalAmountMinor, currency, idempotencyKey, requestHash, correlationId, cancelIdempotencyKey, createdAt, updatedAt, version, lines (a list of `OrderLine`).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public record Order(...)` | 13 fields. | "The order." |
| `OrderStatus status` | Enum. | "Traffic light colour." |
| `String cancelIdempotencyKey` | Nullable. | "The cancel receipt number (empty until cancelled)." |
| `List<OrderLine> lines` | The items. | "The items." |
| `public Order {` | Compact constructor. | "A tiny extra rule when creating an Order." |
| `lines = List.copyOf(lines);` | Make the list immutable. | "Freeze the list — no one can add/remove items later." |

 **🧠 Forever memory hook:** *"Order = 13 fields. Four IDs + status + 2 money + 2 timestamps + version + lines."*

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderLine.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderLine.java`

```java
package com.example.ecommerce.order.domain;

public record OrderLine(String sku, int quantity, long unitPriceMinor, long lineTotalMinor) {
    public OrderLine {
        if (sku == null || sku.isBlank()) {
            throw new IllegalArgumentException("SKU must not be blank");
        }
        if (quantity < 1) {
            throw new IllegalArgumentException("Quantity must be at least 1");
        }
        if (unitPriceMinor < 0) {
            throw new IllegalArgumentException("Unit price must not be negative");
        }
        if (lineTotalMinor != Math.multiplyExact((long) quantity, unitPriceMinor)) {
            throw new IllegalArgumentException("Line total does not equal quantity * unit price");
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"A single line item — with 4 built-in safety checks."**

 When an `OrderLine` is created, it **immediately** checks:
 1. SKU not blank.
 2. Quantity >= 1.
 3. Unit price >= 0.
 4. `lineTotal == quantity × unitPrice` (using `Math.multiplyExact` — throws if overflow).

 If any check fails, `IllegalArgumentException` — which `ProblemDetailsExceptionHandler` turns into 400.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public record OrderLine(String sku, int quantity, long unitPriceMinor, long lineTotalMinor)` | 4 fields. | "A line item." |
| `if (sku == null \|\| sku.isBlank()) throw ...` | SKU must exist. | "Product must be named." |
| `if (quantity < 1) throw ...` | Quantity >= 1. | "At least 1 item." |
| `if (unitPriceMinor < 0) throw ...` | Price >= 0. | "Price can't be negative." |
| `if (lineTotalMinor != Math.multiplyExact((long) quantity, unitPriceMinor)) throw ...` | Math must add up. | "Total must equal qty × price. And no overflow." |

 **🧠 Forever memory hook:** *"A line has 4 checks: name, qty, price, math."*

 **🎯 Why `Math.multiplyExact`?** Because `int × int` can overflow and wrap around to a **negative** number — silently creating a huge order with a negative total. `multiplyExact` throws `ArithmeticException` on overflow instead. **Defense against silent corruption.**

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderNotFoundException.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderNotFoundException.java`

```java
package com.example.ecommerce.order.domain;

public class OrderNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public OrderNotFoundException(String orderId) {
        super("Order not found: " + orderId);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'no such order' exception."** Thrown when `GET /v1/orders/{id}` or `POST .../cancel` looks up an order that doesn't exist. `ProblemDetailsExceptionHandler` → **404** with code `ORDER_NOT_FOUND`.

 **🧠 Forever memory hook:** *"Not found = 404 with `ORDER_NOT_FOUND`."*

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStateConflictException.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStateConflictException.java`

```java
package com.example.ecommerce.order.domain;

public class OrderStateConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public OrderStateConflictException(String message) {
        super(message);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'you can't do that from this state' exception."** Thrown when someone tries an illegal traffic-light move (e.g., cancel a `COMPLETED` order). `ProblemDetailsExceptionHandler` → **409** with code `ORDER_STATE_CONFLICT`.

 **🧠 Forever memory hook:** *"Bad traffic-light jump = 409 with `ORDER_STATE_CONFLICT`."*

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStatus.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/domain/OrderStatus.java`

```java
package com.example.ecommerce.order.domain;

public enum OrderStatus {
    PENDING_PAYMENT,
    CONFIRMED,
    FULFILLING,
    COMPLETED,
    FAILED,
    CANCELLED;

    public boolean canTransitionTo(OrderStatus target) {
        return switch (this) {
            case PENDING_PAYMENT -> target == CONFIRMED || target == FAILED || target == CANCELLED;
            case CONFIRMED -> target == FULFILLING || target == CANCELLED;
            case FULFILLING -> target == COMPLETED;
            case COMPLETED, FAILED, CANCELLED -> false;
        };
    }

    public boolean isTerminal() {
        return this == COMPLETED || this == FAILED || this == CANCELLED;
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The traffic light — 6 states and the allowed moves."**

 | From | Allowed to |
 |---|---|
 | `PENDING_PAYMENT` | `CONFIRMED`, `FAILED`, `CANCELLED` |
 | `CONFIRMED` | `FULFILLING`, `CANCELLED` |
 | `FULFILLING` | `COMPLETED` |
 | `COMPLETED`, `FAILED`, `CANCELLED` | *nothing* (terminal) |

 **Any move not in this table → `false` → `OrderStateConflictException` → 409.**

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public enum OrderStatus` | Enum with 6 values. | "The traffic light has six colours." |
| `PENDING_PAYMENT, CONFIRMED, FULFILLING, COMPLETED, FAILED, CANCELLED` | The 6 states. | "Six colours." |
| `public boolean canTransitionTo(OrderStatus target)` | Returns true if move is legal. | "Can I go from here to there?" |
| `switch (this) {` | Switch on current state. | "Look at where I am now." |
| `case PENDING_PAYMENT -> target == CONFIRMED \|\| target == FAILED \|\| target == CANCELLED;` | From `PENDING_PAYMENT`, three moves allowed. | "From 'pending payment': confirm, fail, or cancel." |
| `case CONFIRMED -> target == FULFILLING \|\| target == CANCELLED;` | From `CONFIRMED`, two moves allowed. | "From 'confirmed': fulfilling, or cancel." |
| `case FULFILLING -> target == COMPLETED;` | From `FULFILLING`, one move. | "From 'fulfilling': complete." |
| `case COMPLETED, FAILED, CANCELLED -> false;` | Terminal: no moves. | "Three dead-ends." |
| `public boolean isTerminal()` | True for terminal states. | "Are we stuck?" |
| `return this == COMPLETED \|\| this == FAILED \|\| this == CANCELLED;` | Check terminal. | "Three terminal states." |

 **🧠 Forever memory hook:** *"6 states, 3 terminal. Pending → 3 moves. Confirmed → 2. Fulfilling → 1."* Count the arrows: 3 + 2 + 1 = **6 possible moves**.

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OrderEventFactory.java`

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

### 🧒 What is this file? (Analogy)

 **"The carbon-copy note factory."**

 Two public methods:
 - **`orderPlaced(order)`** — builds the note for `orders.order.placed.v1`.
 - **`orderCancelled(order, reason)`** — builds the note for `orders.order.cancelled.v1` (adds `reason` + `cancelledAt`).

 Both build a **12-field envelope**: `eventId`, `eventType`, `eventVersion`, `occurredAt`, `producer`, `aggregateType`, `aggregateId`, `correlationId`, `causationId`, `traceparent`, `schemaSubject`, `payload`. And **3 headers**: `eventType`, `correlationId`, `schemaSubject`.

 The `payload` includes: `orderId`, `customerRef`, `status`, `lines[]`, `total{amountMinor, currency}`, `currency`, plus event-specific fields (`placedAt` or `reason`+`cancelledAt`).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Component` | Spring bean. | "The factory the shop can borrow." |
| `ObjectMapper objectMapper` | Jackson JSON serializer (Jackson 3's `tools.jackson`). | "The JSON writer." |
| `Clock clock` | UTC clock from `ClockConfig`. | "The shop's clock." |
| `public OutboxEvent orderPlaced(Order order)` | Build the "placed" note. | "Make the 'order placed' note." |
| `Map<String, Object> payload = basePayload(order);` | Start with the common part. | "Start with the shared fields." |
| `payload.put("placedAt", ...)` | Add placedAt. | "When placed." |
| `return build(order, "orders.order.placed.v1", "ecom.orders.v1-orders.order.placed.v1-value", payload);` | Wrap in envelope + headers. | "Wrap it in the envelope, give it a type + schema subject." |
| `public OutboxEvent orderCancelled(Order order, String reason)` | Build the "cancelled" note. | "Make the 'order cancelled' note." |
| `basePayload(order)` | Same common part. | "Same shared fields." |
| `payload.put("reason", reason);` | Add reason. | "Why cancelled." |
| `payload.put("cancelledAt", ...)` | Add cancelledAt. | "When cancelled." |
| `build(order, "orders.order.cancelled.v1", ..., payload)` | Wrap. | "Wrap with a different type." |
| `private Map<String, Object> basePayload(Order order)` | The common payload. | "The shared payload helper." |
| `for (OrderLine line : order.lines())` | Loop lines. | "For each item..." |
| `lineMap.put("sku", ...)` etc. | Copy 4 fields. | "...copy 4 fields." |
| `payload.put("orderId", ...)` etc. | Copy order header fields. | "...copy header fields." |
| `payload.put("total", Map.of("amountMinor", ..., "currency", ...))` | Nested total object. | "The money, as a nested object." |
| `private OutboxEvent build(...)` | The envelope + serialization helper. | "The envelope builder." |
| `UUID eventId = UUID.randomUUID();` | New event ID. | "A fresh UUID." |
| `Instant now = clock.instant();` | Current time (injectable). | "Now, from the clock." |
| `Map<String, Object> envelope = new LinkedHashMap<>();` | The envelope. | "The note envelope." |
| `envelope.put(...)` (12 times) | Put all 12 fields. | "Twelve header fields." |
| `objectMapper.writeValueAsString(envelope)` | Serialize to JSON. | "Turn it into a JSON string." |
| `Map<String, String> headers = new LinkedHashMap<>();` | Headers for Kafka. | "Three headers for Kafka." |
| `headers.put(...)` (3 times) | eventType, correlationId, schemaSubject. | "Three header fields." |
| `return new OutboxEvent(UUID.randomUUID(), eventId, eventType, ...)` | Build the `OutboxEvent`. | "Build the outbox record." |
| `catch (RuntimeException ex)` | Wrap failures. | "If serialization fails, throw." |

 **🧠 Forever memory hook:** *"Two events: `placed` and `cancelled`. Both have a 12-field envelope + 3 headers + common payload + event-specific fields."*

 **🎯 Why the 12-field envelope?** Because **Kafka consumers need**: `eventId` (deduplication), `eventType` (routing), `eventVersion` (schema evolution), `occurredAt` (ordering), `producer` (debugging), `aggregateType`/`aggregateId` (aggregation), `correlationId` (tracing), `causationId`/`traceparent` (distributed tracing), `schemaSubject` (schema registry), `payload` (the data). It's the **industry-standard envelope** for event-driven microservices.

 **🎯 Why `schemaSubject`?** Because in a **schema registry** (like Confluent Schema Registry), each event has a subject that identifies its schema — `ecom.orders.v1-orders.order.placed.v1-value`. Consumers look up the schema by subject. **This decouples producers and consumers** — as long as the schema is compatible, both evolve independently.

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/outbox/OutboxEvent.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/outbox/OutboxEvent.java`

```java
package com.example.ecommerce.order.outbox;

import java.time.Instant;
import java.util.UUID;

public record OutboxEvent(
        UUID id,
        UUID eventId,
        String eventType,
        String aggregateId,
        String payloadJson,
        String headersJson,
        Instant createdAt) {
}
```

### 🧒 What is this file? (Analogy)

 **"The record that represents one row of the outbox table."**

 7 fields matching the `outbox` table: `id`, `eventId`, `eventType`, `aggregateId`, `payloadJson`, `headersJson`, `createdAt`. `JdbcOrderRepository.insertOutbox(event)` inserts this.

 **🧠 Forever memory hook:** *"OutboxEvent = 7 fields, matching the outbox table."*

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/repository/JdbcOrderRepository.java`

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

### 🧒 What is this file? (Analogy)

 **"The librarian — the one who actually touches the database."**

 Five public methods matching the `OrderRepository` interface:
 1. **`findById(orderId)`** — plain SELECT.
 2. **`findByIdForUpdate(orderId)`** — SELECT ... `FOR UPDATE` (row lock — prevents concurrent updates).
 3. **`findByCustomerRefAndIdempotencyKey(customerRef, key)`** — the idempotency check.
 4. **`insert(order, event)`** — INSERT order + lines + outbox **all in one call** (transaction ensures atomicity).
 5. **`updateCancellation(order, event)`** — UPDATE with **optimistic lock** (`WHERE id = ? AND version = ?`), then INSERT outbox.

### 🧒 The two key patterns here

**Pattern A — `FOR UPDATE` (pessimistic lock)**
```sql
SELECT ... FROM orders WHERE id = ? FOR UPDATE
```
 **🧒 Kid explanation:** "When I read this row, **lock it** so nobody else can change it until I finish. Like putting a 'RESERVED' sign on a library book."

**Pattern B — Optimistic lock via `version`**
```sql
UPDATE orders SET ... version = ? WHERE id = ? AND version = ?
```
 **🧒 Kid explanation:** "Update the row **only if the version still matches** the one I read. If someone else changed it in the meantime, `updated != 1` and we throw. **No silent overwrites.**"

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `ORDER_COLUMNS` | A constant for the 12 column names. | "A shortcut for the long list of column names." |
| `private final JdbcTemplate jdbcTemplate;` | The JDBC helper. | "The librarian's hands." |
| `findById` | SELECT by ID. | "Get the order by ID." |
| `findByIdForUpdate` | Same but with `FOR UPDATE`. | "Get the order AND lock it." |
| `findByCustomerRefAndIdempotencyKey` | SELECT for idempotency check. | "Did we already see this customer + receipt number?" |
| `insert(order, event)` | INSERT order + lines + outbox. | "Write the ledger, all items, and the out-tray note." |
| `jdbcTemplate.update("INSERT INTO orders ...", 12 args)` | INSERT order. | "Write the order." |
| `for (OrderLine line : order.lines())` | Loop lines. | "For each item..." |
| `jdbcTemplate.update("INSERT INTO order_lines ...", 7 args)` | INSERT line. | "...write the item." |
| `insertOutbox(event);` | INSERT outbox. | "Write the out-tray note." |
| `updateCancellation` | UPDATE with optimistic lock. | "Update status, add cancel key, bump version — only if version matches." |
| `if (updated != 1) throw ...` | Optimistic lock failure. | "Someone else changed it — throw." |
| `insertOutbox(event);` | Also insert outbox. | "Also write the cancel out-tray note." |
| `findOne(sql, args)` | Common SELECT-then-lines helper. | "Read header, read lines, assemble order." |
| `mapHeader(rs)` | Map ResultSet row to `OrderHeader`. | "Turn a DB row into a Java object." |
| `insertOutbox(event)` | INSERT outbox row. | "Write one outbox row." |
| `?::jsonb` | Cast the JSON string to PostgreSQL `jsonb`. | "Tell PostgreSQL: treat this string as JSONB." |
| `toOffsetDateTime(instant)` | Convert `Instant` → `OffsetDateTime` (UTC). | "Java → Postgres timestamp." |
| `toInstant(odt)` | Null-safe reverse. | "Postgres → Java timestamp." |
| `OrderHeader` record | The 12 order columns (everything except lines). | "The order without items." |
| `toOrder(lines)` | Combine header + lines → `Order`. | "Glue header + items together." |

 **🧠 Forever memory hook:** *"Two locks: pessimistic (`FOR UPDATE`) for cancel, optimistic (`version`) for updates."*

 **🎯 Why both?** `FOR UPDATE` is used in `cancelOrder` because we read, then decide, then write — a classic read-modify-write. The `version` check adds **another layer** of safety even if two transactions race. **Belt and suspenders.**

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/repository/OrderRepository.java`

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
}
```

### 🧒 What is this file? (Analogy)

 **"The librarian's job description — the interface, not the implementation."**

 This is a **port** (in hexagonal architecture). The `OrderService` depends on this **interface**, not on `JdbcOrderRepository` directly. Why? Because later, if we switch to DynamoDB or add caching, we only swap the implementation — the service code doesn't change.

 **🧠 Forever memory hook:** *"Interface = what, implementation = how."* `OrderRepository` says WHAT; `JdbcOrderRepository` says HOW.

 **🎯 Why?** **Testability** (we can mock the repository in unit tests), **flexibility** (we can swap implementations), and **clarity** (the service doesn't know about JDBC).

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/service/OrderService.java`

```java
package com.example.ecommerce.order.service;

import com.example.ecommerce.order.api.CancelOrderRequest;
import com.example.ecommerce.order.api.CreateOrderRequest;
import com.example.ecommerce.order.domain.IdempotencyConflictException;
import com.example.ecommerce.order.domain.Order;
import com.example.ecommerce.order.domain.OrderLine;
import com.example.ecommerce.order.domain.OrderNotFoundException;
import com.example.ecommerce.order.domain.OrderStateConflictException;
import com.example.ecommerce.order.domain.OrderStatus;
import com.example.ecommerce.order.outbox.OrderEventFactory;
import com.example.ecommerce.order.outbox.OutboxEvent;
import com.example.ecommerce.order.repository.OrderRepository;
import com.example.ecommerce.order.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;

@Service
public class OrderService {
    private final OrderRepository repository;
    private final OrderEventFactory eventFactory;
    private final Clock clock;

    public OrderService(OrderRepository repository, OrderEventFactory eventFactory, Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.clock = clock;
    }

    @Transactional
    public Order createOrder(CreateOrderRequest request, String idempotencyKey) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String customerRef = request.customerRef().trim();
        String currency = request.currency().trim();
        List<OrderLine> lines = buildLines(request.lines());
        long totalAmountMinor = total(lines);
        String requestHash = requestHash(customerRef, currency, lines);

        Optional<Order> existing = repository.findByCustomerRefAndIdempotencyKey(customerRef, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different request payload");
            }
            return existing.get();
        }

        Instant now = clock.instant();
        Order order = new Order(
                "ord_" + UUID.randomUUID().toString().replace("-", ""),
                customerRef,
                OrderStatus.PENDING_PAYMENT,
                totalAmountMinor,
                currency,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                null,
                now,
                now,
                0,
                lines);
        OutboxEvent event = eventFactory.orderPlaced(order);
        repository.insert(order, event);
        return order;
    }

    @Transactional(readOnly = true)
    public Order getOrder(String orderId) {
        return repository.findById(orderId).orElseThrow(() -> new OrderNotFoundException(orderId));
    }

    @Transactional
    public Order cancelOrder(String orderId, String idempotencyKey, CancelOrderRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        Order current = repository.findByIdForUpdate(orderId)
                .orElseThrow(() -> new OrderNotFoundException(orderId));
        if (current.status() == OrderStatus.CANCELLED && key.equals(current.cancelIdempotencyKey())) {
            return current;
        }
        if (!current.status().canTransitionTo(OrderStatus.CANCELLED)) {
            throw new OrderStateConflictException(
                    "Order " + orderId + " cannot be cancelled from state " + current.status());
        }
        Instant now = clock.instant();
        Order cancelled = new Order(
                current.id(),
                current.customerRef(),
                OrderStatus.CANCELLED,
                current.totalAmountMinor(),
                current.currency(),
                current.idempotencyKey(),
                current.requestHash(),
                current.correlationId(),
                key,
                current.createdAt(),
                now,
                current.version() + 1,
                current.lines());
        OutboxEvent event = eventFactory.orderCancelled(cancelled, request.reason().trim());
        repository.updateCancellation(cancelled, event);
        return cancelled;
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static List<OrderLine> buildLines(List<CreateOrderRequest.OrderLineRequest> requestLines) {
        List<OrderLine> lines = new ArrayList<>();
        Set<String> skus = new HashSet<>();
        for (CreateOrderRequest.OrderLineRequest requestLine : requestLines) {
            String sku = requestLine.sku().trim();
            if (!skus.add(sku)) {
                throw new IllegalArgumentException("Duplicate SKU in order: " + sku);
            }
            long lineTotal;
            try {
                lineTotal = Math.multiplyExact((long) requestLine.quantity(), requestLine.unitPriceMinor());
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Line total overflow for SKU " + sku, ex);
            }
            lines.add(new OrderLine(sku, requestLine.quantity(), requestLine.unitPriceMinor(), lineTotal));
        }
        return lines;
    }

    private static long total(List<OrderLine> lines) {
        long total = 0;
        for (OrderLine line : lines) {
            try {
                total = Math.addExact(total, line.lineTotalMinor());
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Order total overflow", ex);
            }
        }
        return total;
    }

    private static String requestHash(String customerRef, String currency, List<OrderLine> lines) {
        StringBuilder canonical = new StringBuilder(customerRef).append('|').append(currency);
        for (OrderLine line : lines) {
            canonical.append('|')
                    .append(line.sku())
                    .append(':')
                    .append(line.quantity())
                    .append(':')
                    .append(line.unitPriceMinor());
        }
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(canonical.toString().getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The shop manager — where the business rules live."**

 Three public methods:
 - **`createOrder(request, idempotencyKey)`** — validate → compute hash → check idempotency → build order → build outbox → `repository.insert(order, event)` — **all in one `@Transactional`**.
 - **`getOrder(orderId)`** — find or 404.
 - **`cancelOrder(orderId, idempotencyKey, request)`** — lock row → check idempotency of cancel → check traffic light → build cancelled order → build outbox → `repository.updateCancellation(...)` — **all in one `@Transactional`**.

### 🧒 The `@Transactional` magic

 **🧒 Kid explanation:** "The manager has a magic word: `@Transactional`. When the magic word is on a method, **everything that method does to the database happens as one pen stroke**. If anything fails halfway (say, outbox insert throws), **the whole thing rolls back** — no partial orders, no orphan outbox notes. This is how the **transactional outbox** promise is kept."

### 🧒 `createOrder` — step by step

1. **`requireNonBlank(idempotencyKey, "Idempotency-Key")`** — receipt number must not be blank.
2. **`request.customerRef().trim()`, `currency.trim()`** — clean up whitespace.
3. **`buildLines(request.lines())`** — turn DTOs into domain `OrderLine`s (checking for duplicate SKUs and overflow).
4. **`total(lines)`** — compute total with overflow check.
5. **`requestHash(customerRef, currency, lines)`** — SHA-256 of canonical form.
6. **`findByCustomerRefAndIdempotencyKey(customerRef, key)`** — look up existing.
7. **If exists**: same hash → return existing (**idempotent replay**); different hash → throw `IdempotencyConflictException` (**409**).
8. **Build the order** with `ord_` + UUID (no dashes), status `PENDING_PAYMENT`, version `0`, correlation ID from MDC.
9. **`eventFactory.orderPlaced(order)`** — build the outbox event.
10. **`repository.insert(order, event)`** — one call → inserts order + lines + outbox.
11. **Return the order.**

### 🧒 `cancelOrder` — step by step

1. **`requireNonBlank(idempotencyKey, ...)`** — cancel receipt number must not be blank.
2. **`findByIdForUpdate(orderId)`** — fetch + **lock the row** (pessimistic lock).
3. **If not found** → `OrderNotFoundException` (404).
4. **If already `CANCELLED` AND same `cancelIdempotencyKey`** → return current (**idempotent replay** of cancel).
5. **If `!canTransitionTo(CANCELLED)`** → `OrderStateConflictException` (**409**).
6. **Build cancelled order** with `version + 1`, `cancelIdempotencyKey = key`, `updatedAt = now`.
7. **`eventFactory.orderCancelled(cancelled, reason)`** — build outbox event.
8. **`repository.updateCancellation(cancelled, event)`** — UPDATE (with optimistic lock) + INSERT outbox.
9. **Return the cancelled order.**

### 🧒 Line-by-line explanation of key lines

| Line | What it means | Kid explanation |
|---|---|---|
| `@Service` | Spring bean. | "The shop manager." |
| `@Transactional` | Wrap in a transaction. | "One pen stroke." |
| `@Transactional(readOnly = true)` | Read-only transaction (faster). | "Only reading, no writing." |
| `requireNonBlank(idempotencyKey, "Idempotency-Key")` | Check receipt number. | "No receipt number = error." |
| `findByCustomerRefAndIdempotencyKey(customerRef, key)` | Idempotency check. | "Have we seen this customer + key before?" |
| `if (!existing.get().requestHash().equals(requestHash))` | Same key, different body. | "Same receipt, different order = conflict." |
| `throw new IdempotencyConflictException(...)` | Raise conflict. | "Shout 409." |
| `"ord_" + UUID.randomUUID().toString().replace("-", "")` | Order ID format. | "Order IDs start with `ord_`, then 32 hex chars." |
| `OrderStatus.PENDING_PAYMENT` | New orders start pending. | "Traffic light starts at 'pending payment'." |
| `CorrelationIdFilter.currentCorrelationId()` | Read correlation ID from MDC. | "Grab the request's tag." |
| `repository.findByIdForUpdate(orderId)` | Fetch + lock. | "Read and reserve the row." |
| `if (current.status() == OrderStatus.CANCELLED && key.equals(current.cancelIdempotencyKey()))` | Cancel replay check. | "Already cancelled with this receipt? Return it." |
| `if (!current.status().canTransitionTo(OrderStatus.CANCELLED))` | Traffic light check. | "Is this move legal?" |
| `throw new OrderStateConflictException(...)` | Illegal move. | "Shout 409." |
| `current.version() + 1` | Bump version. | "Bump the counter." |
| `Math.multiplyExact((long) requestLine.quantity(), requestLine.unitPriceMinor())` | Overflow-safe multiply. | "No silent wrap-around." |
| `Math.addExact(total, line.lineTotalMinor())` | Overflow-safe add. | "Same for the total." |
| `StringBuilder canonical = new StringBuilder(customerRef).append('\|').append(currency);` | Canonical string for hashing. | "Build the fingerprint input." |
| `MessageDigest.getInstance("SHA-256")` | SHA-256 hash. | "The fingerprint machine." |
| `hex.append(String.format("%02x", value))` | Byte → 2 hex chars. | "Turn bytes into hex digits." |

 **🧠 Forever memory hook:** *"`createOrder`: 11 steps. `cancelOrder`: 9 steps. Both are `@Transactional`."*

 **🎯 Why the canonical hash?** Because `{"sku":"A","quantity":1}` and `{"sku": "A", "quantity": 1}` (extra spaces) should produce the **same** hash. We **canonicalize** (trim, fixed order, join with `|`) before hashing. That way, whitespace differences don't cause false conflicts.

 **🎯 Why `Math.multiplyExact` everywhere?** Because `Long.MAX_VALUE + 1` wraps to `Long.MIN_VALUE` — silently producing a **negative total**. That's a **security bug**. `exact` methods throw instead.

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/web/CorrelationIdFilter.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.order.web;

import jakarta.servlet.FilterChain;
import jakarta.servlet.ServletException;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.slf4j.MDC;
import org.springframework.core.Ordered;
import org.springframework.core.annotation.Order;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;
import org.springframework.web.filter.OncePerRequestFilter;

import java.io.IOException;
import java.util.UUID;
import java.util.regex.Pattern;

@Component
@Order(Ordered.HIGHEST_PRECEDENCE)
public class CorrelationIdFilter extends OncePerRequestFilter {
    public static final String CORRELATION_ID_HEADER = "X-Correlation-Id";
    public static final String MDC_KEY = "correlationId";
    private static final Pattern SAFE_CORRELATION_ID = Pattern.compile("^[A-Za-z0-9._-]{1,128}$");

    public static String currentCorrelationId() {
        String current = MDC.get(MDC_KEY);
        return current != null ? current : UUID.randomUUID().toString();
    }

    @Override
    protected void doFilterInternal(HttpServletRequest request, HttpServletResponse response, FilterChain filterChain)
            throws ServletException, IOException {
        String incoming = request.getHeader(CORRELATION_ID_HEADER);
        String correlationId = StringUtils.hasText(incoming) && SAFE_CORRELATION_ID.matcher(incoming).matches()
                ? incoming
                : UUID.randomUUID().toString();
        MDC.put(MDC_KEY, correlationId);
        response.setHeader(CORRELATION_ID_HEADER, correlationId);
        try {
            filterChain.doFilter(request, response);
        } finally {
            MDC.remove(MDC_KEY);
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The parcel tagger — identical to guide 01's, plus one new static method `currentCorrelationId()`."**

 The new method is used by `OrderService` (to store the correlation ID in the `orders` row) and `ProblemDetailsExceptionHandler` (to include it in error slips).

### 🧒 Line-by-line explanation of the new method

| Line | What it means | Kid explanation |
|---|---|---|
| `public static String currentCorrelationId()` | Read from MDC. | "What's the current request's tag?" |
| `String current = MDC.get(MDC_KEY);` | Try to read. | "Look in the log context." |
| `return current != null ? current : UUID.randomUUID().toString();` | Return it or generate one. | "If none, make one up (rare)." |

 **🧠 Forever memory hook:** *"Same filter, one new method."*

---

## 📄 File: `services/order-service/src/main/java/com/example/ecommerce/order/web/PlatformHealthController.java`

Full path: `$APP_ROOT/services/order-service/src/main/java/com/example/ecommerce/order/web/PlatformHealthController.java`

```java
package com.example.ecommerce.order.web;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import java.util.Map;

@RestController
@RequestMapping("/health")
public class PlatformHealthController {
    private static final Logger LOGGER = LoggerFactory.getLogger(PlatformHealthController.class);

    private final JdbcTemplate jdbcTemplate;

    public PlatformHealthController(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @GetMapping("/live")
    public Map<String, String> live() {
        return Map.of("status", "UP");
    }

    @GetMapping("/ready")
    public ResponseEntity<Map<String, String>> ready() {
        try {
            jdbcTemplate.queryForObject("SELECT 1", Integer.class);
            return ResponseEntity.ok(Map.of("status", "UP"));
        } catch (RuntimeException ex) {
            LOGGER.warn("Readiness check failed: {}", ex.getClass().getSimpleName());
            return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).body(Map.of("status", "DOWN"));
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The heartbeat lamp (live) and the readiness lamp (ready) — now with a real database check."**

 In guide 01, `/health/ready` just said "UP" without checking anything. **Now** it runs `SELECT 1` against PostgreSQL:
 - If the query succeeds → 200 `{"status":"UP"}`.
 - If the query fails → 503 `{"status":"DOWN"}`.

 **Why the change?** Because the order-service **needs** its database to be useful. A "ready" service that can't reach PostgreSQL is **lying** to the load balancer — it will route traffic to a broken shop. `SELECT 1` proves the DB is alive.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `JdbcTemplate jdbcTemplate` | Inject JDBC helper. | "The librarian's hands." |
| `@GetMapping("/live")` | Liveness. | "Am I alive?" |
| `return Map.of("status", "UP");` | Always UP. | "If I'm responding, I'm alive." |
| `@GetMapping("/ready")` | Readiness. | "Am I ready for customers?" |
| `jdbcTemplate.queryForObject("SELECT 1", Integer.class);` | Ping the DB. | "Ask the database: are you there?" |
| `return ResponseEntity.ok(Map.of("status", "UP"));` | 200. | "Yes — I'm ready." |
| `catch (RuntimeException ex)` | DB failure. | "If DB fails..." |
| `LOGGER.warn(...)` | Log a warning. | "...log it (without leaking details)." |
| `return ResponseEntity.status(HttpStatus.SERVICE_UNAVAILABLE).body(Map.of("status", "DOWN"));` | 503. | "...return 503 'DOWN'." |

 **🧠 Forever memory hook:** *"`/live` = process alive. `/ready` = DB reachable."* Two different questions. Two different answers.

 **🎯 Why 503 and not 500?** Because **503 Service Unavailable** tells load balancers and orchestrators: "don't send traffic, try another instance." **500 Internal Server Error** says "bug in my code." **503 is the right answer for dependency failure.**

---

# 4. Test Source Files — 🔍 The Quality Inspector's Checklist

---

## 📄 File: `services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

Full path: `$APP_ROOT/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java`

```java
package com.example.ecommerce.order;

import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class OrderServiceIntegrationTests {
    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

    static {
        POSTGRES.start();
    }

    @DynamicPropertySource
    static void datasourceProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
    }

    @AfterAll
    static void stopPostgres() {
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
                  "customerRef": "cust_idem_001",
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
                "SELECT count(*) FROM orders WHERE customer_ref = 'cust_idem_001'", Integer.class));

        HttpResponse<String> conflict = post("/v1/orders", "idem-create-1", "corr-conflict-1", """
                {
                  "customerRef": "cust_idem_001",
                  "currency": "USD",
                  "lines": [{"sku": "SKU-999", "quantity": 1, "unitPriceMinor": 1}]
                }
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void getOrderAndCancelOrderWriteOutboxEventAndRespectState() throws Exception {
        HttpResponse<String> created = post("/v1/orders", "idem-cancel-1", "corr-cancel-1", """
                {
                  "customerRef": "cust_cancel_001",
                  "currency": "EUR",
                  "lines": [{"sku": "SKU-003", "quantity": 1, "unitPriceMinor": 1500}]
                }
                """);
        assertEquals(201, created.statusCode(), created.body());
        String orderId = JsonPath.read(created.body(), "$.orderId");

        HttpResponse<String> fetched = get("/v1/orders/" + orderId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals(orderId, JsonPath.read(fetched.body(), "$.orderId"));
        assertEquals("PENDING_PAYMENT", JsonPath.read(fetched.body(), "$.status"));

        HttpResponse<String> cancelled = cancel(orderId, "idem-cancel-action-1", "CUSTOMER_REQUEST");
        assertEquals(200, cancelled.statusCode(), cancelled.body());
        assertEquals("CANCELLED", JsonPath.read(cancelled.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(cancelled.body(), "$.version")).longValue());

        HttpResponse<String> replay = cancel(orderId, "idem-cancel-action-1", "CUSTOMER_REQUEST");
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

        HttpResponse<String> conflict = cancel(orderId, "idem-cancel-action-2", "OTHER");
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("ORDER_STATE_CONFLICT", JsonPath.read(conflict.body(), "$.code"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/orders"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"customerRef":"c","currency":"USD","lines":[{"sku":"S","quantity":1,"unitPriceMinor":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));
        assertNotNull(JsonPath.read(missingHeader.body(), "$.correlationId"));

        HttpResponse<String> invalid = post("/v1/orders", "idem-validation-1", "corr-validation-1", """
                {"customerRef":"c","currency":"usd","lines":[]}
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

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        return send(builder.build());
    }

    private HttpResponse<String> cancel(String orderId, String idempotencyKey, String reason) throws Exception {
        return post("/v1/orders/" + orderId + "/cancel", idempotencyKey, "corr-cancel-action",
                "{\"reason\":\"" + reason + "\"}");
    }

    private HttpResponse<String> get(String path) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The inspector's big three-question checklist — with a REAL PostgreSQL started by Testcontainers."**

 Three test methods:
 1. **`createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent`** — the **star test**. Creates an order, checks DB rows, checks outbox row, checks JSONB type, **replays** with same key → same orderId, **conflicts** with same key different body → 409.
 2. **`getOrderAndCancelOrderWriteOutboxEventAndRespectState`** — creates → gets → cancels → replays cancel → checks 2 outbox rows (placed + cancelled) → tries to cancel again with different key → 409.
 3. **`validationNotFoundAndHealthContractsWork`** — tests 400 (missing header), 400 (validation), 404 (not found), 200 (live/ready), 200 (actuator/info).

### 🧒 How Testcontainers is set up

 **🧒 Kid explanation:** "The `static final PostgreSQLContainer POSTGRES` is a **magic box**. The `static { POSTGRES.start(); }` block turns it on **once**, before any test runs. `@DynamicPropertySource` tells Spring Boot: 'use this magic box's URL, username, password instead of the defaults.' `@AfterAll` closes the box when the test class finishes. **One box, one Flyway migration, all three tests share it.**"

### 🧒 Line-by-line explanation of the setup

| Line | What it means | Kid explanation |
|---|---|---|
| `static final PostgreSQLContainer POSTGRES = new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));` | The magic box, configured for `postgres:18.7`. | "The box that starts PostgreSQL 18.7." |
| `static { POSTGRES.start(); }` | Start it once, before tests. | "Turn the box on at the start." |
| `@DynamicPropertySource` | Wire the box's URL/user/password into Spring. | "Tell Spring the box's address." |
| `registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);` | URL. | "The box's URL." |
| `registry.add("spring.datasource.username", POSTGRES::getUsername);` | Username. | "The box's username." |
| `registry.add("spring.datasource.password", POSTGRES::getPassword);` | Password. | "The box's password." |
| `@AfterAll static void stopPostgres() { POSTGRES.close(); }` | Close the box after tests. | "Turn the box off at the end." |
| `@Value("${local.server.port}") private int port;` | Inject the random port. | "Which door did Spring open?" |
| `@Autowired private JdbcTemplate jdbcTemplate;` | Inject JDBC helper for assertions. | "The inspector's own DB hands (for verifying rows)." |

### 🧒 Line-by-line explanation of Test 1 (the star test)

| Line | What it means | Kid explanation |
|---|---|---|
| `HttpResponse<String> first = post("/v1/orders", "idem-create-1", "corr-create-1", payload);` | POST with key `idem-create-1` and tag `corr-create-1`. | "Send the order with receipt #1 and tag 'corr-create-1'." |
| `assertEquals(201, first.statusCode(), first.body());` | Expect 201. | "Got 201. Good." |
| `assertEquals("corr-create-1", first.headers().firstValue("X-Correlation-Id").orElse(null));` | Tag echoed. | "Tag came back unchanged." |
| `String orderId = JsonPath.read(first.body(), "$.orderId");` | Extract order ID. | "Grab the order name." |
| `assertTrue(orderId.startsWith("ord_"));` | Prefix check. | "Starts with `ord_`." |
| `assertEquals("PENDING_PAYMENT", JsonPath.read(first.body(), "$.status"));` | Status check. | "Traffic light is 'pending payment'." |
| `assertEquals(3098, ((Number) JsonPath.read(first.body(), "$.totalAmountMinor")).intValue());` | Total check (2×1299 + 1×500 = 3098). | "Total = 3098 cents." |
| `assertEquals("USD", JsonPath.read(first.body(), "$.currency"));` | Currency check. | "USD." |
| `assertEquals(1, jdbcTemplate.queryForObject("SELECT count(*) FROM orders WHERE id = ?", ...));` | One order row. | "One row in orders." |
| `assertEquals(2, jdbcTemplate.queryForObject("SELECT count(*) FROM order_lines WHERE order_id = ?", ...));` | Two line rows. | "Two rows in order_lines." |
| `assertEquals(1, jdbcTemplate.queryForObject("SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'orders.order.placed.v1'", ...));` | One outbox row. | "One carbon-copy note in out-tray." |
| `assertTrue(outboxPayload.contains("orders.order.placed.v1"));` | Payload contains event type. | "Note's content includes the event type." |
| `assertTrue(outboxPayload.contains(orderId));` | Payload contains order ID. | "Note's content includes the order name." |
| `assertNotNull(jdbcTemplate.queryForObject("SELECT JSONB_TYPEOF(payload) FROM outbox WHERE aggregate_id = ?", ...));` | Payload is real JSONB. | "The column is genuinely JSONB." |
| `HttpResponse<String> replay = post(...same payload...);` | Replay with same key. | "Send the same order again with the same receipt." |
| `assertEquals(orderId, JsonPath.read(replay.body(), "$.orderId"));` | Same order ID. | "Got the same order — no duplicate!" |
| `assertEquals(1, jdbcTemplate.queryForObject("SELECT count(*) FROM orders WHERE customer_ref = 'cust_idem_001'", ...));` | Still one order row. | "Still only one order row." |
| `HttpResponse<String> conflict = post(...different payload...);` | Same key, different body. | "Send a different order with the same receipt." |
| `assertEquals(409, conflict.statusCode(), conflict.body());` | 409. | "Conflict!" |
| `assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));` | Error code. | "Polite slip says 'IDEMPOTENCY_KEY_REUSED'." |

### 🧒 Test 2 highlights

- Creates order → gets it → **cancels** → **replays cancel** → checks **2 outbox rows** (placed + cancelled) → tries cancel with **different key** → 409 `ORDER_STATE_CONFLICT`.
- **Key insight:** the cancel replay (same key) returns 200 with the same cancelled order, but a **different** cancel key returns 409. That's the **idempotency of cancel**.

### 🧒 Test 3 highlights

- Missing `Idempotency-Key` header → 400 `MISSING_HEADER` + non-null `correlationId`.
- Bad currency `"usd"` + empty lines → 400 `VALIDATION_ERROR`.
- Missing order → 404 `ORDER_NOT_FOUND`.
- `/health/live` → 200 `UP`.
- `/health/ready` → 200 `UP` (**requires Docker because the DB must be reachable**).
- `/actuator/info` → 200, body contains `order-service`.

 **🧠 Forever memory hook:** *"Three tests: idempotency (star), cancel lifecycle, error + health contracts."*

 **🎯 Why a REAL PostgreSQL and not H2?** Because H2 (an in-memory DB) doesn't behave the same as PostgreSQL — **JSONB, `FOR UPDATE`, `TIMESTAMPTZ`, `CHECK` constraints, `BIGSERIAL` all differ**. A test that passes on H2 can **fail in production**. Testcontainers runs the **exact same PostgreSQL 18.7** you'll use in production.

---

## 📄 File: `services/order-service/src/test/java/com/example/ecommerce/order/OrderStatusTest.java`

Full path: `$APP_ROOT/services/order-service/src/test/java/com/example/ecommerce/order/OrderStatusTest.java`

```java
package com.example.ecommerce.order;

import com.example.ecommerce.order.domain.OrderStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class OrderStatusTest {
    @Test
    void lifecycleAllowsOnlyDefinedTransitions() {
        assertTrue(OrderStatus.PENDING_PAYMENT.canTransitionTo(OrderStatus.CONFIRMED));
        assertTrue(OrderStatus.PENDING_PAYMENT.canTransitionTo(OrderStatus.CANCELLED));
        assertTrue(OrderStatus.CONFIRMED.canTransitionTo(OrderStatus.CANCELLED));
        assertFalse(OrderStatus.CANCELLED.canTransitionTo(OrderStatus.CONFIRMED));
        assertFalse(OrderStatus.COMPLETED.canTransitionTo(OrderStatus.CANCELLED));
        assertTrue(OrderStatus.COMPLETED.isTerminal());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The unit test for the traffic light — no database, no HTTP, just pure logic. Tests 6 assertions: 3 allowed, 2 forbidden, 1 terminal check."**

 Allowed: `PENDING_PAYMENT → CONFIRMED` ✅, `PENDING_PAYMENT → CANCELLED` ✅, `CONFIRMED → CANCELLED` ✅.

 Forbidden: `CANCELLED → CONFIRMED` ❌, `COMPLETED → CANCELLED` ❌.

 Terminal: `COMPLETED.isTerminal() == true` ✅.

 **🧠 Forever memory hook:** *"3 allowed, 2 forbidden, 1 terminal."* Six assertions. Fast (no Docker). **The pure-logic unit test.**

 **🎯 Why a separate unit test?** Because `OrderStatus` is **pure logic** — it should be tested **fast** (milliseconds, no Docker). If it had a bug, the integration tests would catch it, but slowly. A unit test catches it **instantly**, and it's **readable** as documentation ("here are the exact allowed moves").

---

# 5. Wrapper Files and Generated Lock Files — 🔑 The Golden Key, Again

Copy wrapper files from the already verified `catalog-service` (or from the COMP-01 proof):

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

mkdir -p "$APP_ROOT/services/order-service/gradle/wrapper"
cp "$APP_ROOT/services/catalog-service/gradlew" "$APP_ROOT/services/order-service/gradlew"
cp "$APP_ROOT/services/catalog-service/gradlew.bat" "$APP_ROOT/services/order-service/gradlew.bat"
cp "$APP_ROOT/services/catalog-service/gradle/wrapper/gradle-wrapper.jar"    "$APP_ROOT/services/order-service/gradle/wrapper/gradle-wrapper.jar"
chmod +x "$APP_ROOT/services/order-service/gradlew"
```

### 🧒 What are these commands? (Analogy)

 **"The 'copy the golden key from the toy-shop to the kitchen' commands."**

 Same as guide 01. The `gradlew`, `gradlew.bat`, and `gradle-wrapper.jar` are **binary/script files** (can't be pasted as text). Copy them from `catalog-service` (already verified). Then `chmod +x` gives the Unix script **permission to run**.

The wrapper properties file shown above pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

### 🧒 Same golden key, same fingerprint

 **"Both shops use Gradle 9.9.4 and check its fingerprint `b2e948...`. That's the family promise — no drift."**

Generate and commit the lock files by running the first build with `--write-locks`:

```text
services/order-service/gradle.lockfile
services/order-service/settings-gradle.lockfile
```

### 🧒 The lockfile photos

 **"Photos of every dependency version. Committed to Git. Next time, Gradle uses the exact same versions — no surprises."**

---

# 6. Pre-Build Sanity Checks — 🚦 The Pre-Flight Checklist

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/services/order-service/settings.gradle"
test -s "$APP_ROOT/services/order-service/build.gradle"
test -s "$APP_ROOT/services/order-service/src/main/resources/db/migration/V1__create_orders_schema.sql"
test -s "$APP_ROOT/services/order-service/src/test/java/com/example/ecommerce/order/OrderServiceIntegrationTests.java"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/order-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/order-service/settings.gradle"
grep -q "spring-boot-starter-flyway" "$APP_ROOT/gradle/libs.versions.toml"
```

If any `settings.gradle` is empty, Gradle will not load the version catalog or build-logic. All `settings.gradle` files must be non-empty and use the exact content above.

### 🧒 What each check proves

| Check | What it proves | Kid explanation |
|---|---|---|
| `test -s order-service/settings.gradle` | File exists and is non-empty. | "The kitchen cover page has stuff in it." |
| `test -s order-service/build.gradle` | Same. | "The to-do card has stuff." |
| `test -s .../V1__...sql` | Migration file exists. | "The librarian's sheet is there." |
| `test -s .../OrderServiceIntegrationTests.java` | Test file exists in the **right** path. | "The inspector's checklist is in the right drawer." |
| `grep -q includeBuild('../../build-logic')` | `settings.gradle` links the rulebook. | "The cover page links the rulebook." |
| `grep -q create('libs')` | `settings.gradle` creates the `libs` catalog. | "The cover page creates the parts list." |
| `grep -q spring-boot-starter-flyway` | The catalog has the Flyway starter (**Lesson 1 fix**). | "The parts list has the 'run the librarian' piece." |

 **🧠 Forever memory hook:** *"Four files must be non-empty, two links must exist, one fix must be present."*

---

# 7. Complete Validation Commands — 🎬 The Grand Performance

Set Temurin 21 and run from the order-service directory:

```bash
WORKSPACE="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/order-service"

java -version
./gradlew --no-daemon --console=plain --version
./gradlew --no-daemon --console=plain --write-locks clean build
```

Ensure Docker is running before the test task because Testcontainers starts `postgres:18.7`.

 **🧒 Kid explanation of the commands:**
 - **`export JAVA_HOME=...`** — "Use this Java."
 - **`cd .../order-service`** — "Go into the kitchen."
 - **`java -version`** — "Confirm Java 21."
 - **`./gradlew --version`** — "Confirm Gradle 9.9.4."
 - **`./gradlew --write-locks clean build`** — "Turn the golden key, take the photos, clean the room, build everything."
 - **"Ensure Docker is running"** — "Turn on the magic box host. Testcontainers needs Docker to start PostgreSQL."

Expected successful build output includes:

```text
 Task :compileJava
 Task :processResources
 Task :bootJar
 Task :jar SKIPPED
 Task :compileTestJava
 Task :checkstyleMain
 Task :checkstyleTest
 Task :test

OrderServiceIntegrationTests > getOrderAndCancelOrderWriteOutboxEventAndRespectState() PASSED
OrderServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
OrderServiceIntegrationTests > createOrderPersistsLinesAndOutboxAtomicallyAndIsIdempotent() PASSED
OrderStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED

 Task :check
 Task :build
 Task :jacocoTestReport

BUILD SUCCESSFUL
```

 **🧒 Read it like a story:**
 - `:compileJava` — "Compiled the main code."
 - `:processResources` — "Copied resources (including the migration)."
 - `:bootJar` — "Built the executable jar."
 - `:jar SKIPPED` — "Plain jar skipped (by design)."
 - `:compileTestJava` — "Compiled the tests."
 - `:checkstyleMain` / `:checkstyleTest` — "Inspector checked both source sets."
 - `:test` — "Ran all tests."
 - Four `... PASSED` lines — "All four tests passed."
 - `:check` — "All quality gates passed."
 - `:build` — "Whole build done."
 - `:jacocoTestReport` — "Coverage report generated."
 - `BUILD SUCCESSFUL` — "🎉 Done."

Run the repository root automation as well:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: both `catalog-service` and `order-service` build and test successfully.

 **🧒 Kid translation:** "Walk to the front door. Check both golden keys. Build both shops. Test both shops. **Everyone must be green.**"

## Manual local run and smoke test

Start PostgreSQL 18.7 locally:

```bash
docker run --rm -d --name ecom-order-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=orders \
  -e POSTGRES_USER=orders \
  -e POSTGRES_PASSWORD=orders \
  postgres:18.7
```

Run the service (terminal 1):

```bash
cd "$APP_ROOT/services/order-service"
./gradlew --no-daemon bootRun
```

Smoke test (terminal 2):

```bash
curl -i http://localhost:8080/health/live
curl -i http://localhost:8080/health/ready

curl -i -X POST http://localhost:8080/v1/orders \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-order-001' \
  -H 'X-Correlation-Id: local-demo-1' \
  -d '{"customerRef":"cust_synthetic_001","currency":"USD","lines":[{"sku":"SKU-001","quantity":2,"unitPriceMinor":1299}]}'
```

Expected: HTTP `201`, `orderId` starting `ord_`, `status` `PENDING_PAYMENT`, `totalAmountMinor` `2598`, response header `X-Correlation-Id: local-demo-1`.

Use the returned order ID for read and cancel:

```bash
curl -i http://localhost:8080/v1/orders/<ORDER_ID>

curl -i -X POST http://localhost:8080/v1/orders/<ORDER_ID>/cancel \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-cancel-001' \
  -H 'X-Correlation-Id: local-demo-2' \
  -d '{"reason":"CUSTOMER_REQUEST"}'
```

Verify outbox row in PostgreSQL:

```bash
docker exec -i ecom-order-postgres psql -U orders -d orders -c \
  "select event_type, aggregate_id, published_at from outbox order by created_at;"
```

Cleanup:

```bash
docker rm -f ecom-order-postgres
```

### 🧒 Kid explanation of the smoke test

 **🧒 Step-by-step:**
 1. **"Turn on a local database."** The `docker run` starts PostgreSQL 18.7 on port 5432 with db/user/password = `orders`.
 2. **"Open the shop."** `bootRun` starts the service; Flyway runs `V1` and creates the tables.
 3. **"Ring the doorbells."** `curl /health/live` and `/health/ready` should both say UP.
 4. **"Place an order."** The `curl -X POST /v1/orders` with `Idempotency-Key: demo-order-001` should return 201 with an `ord_...` order ID and total 2598 (2 × 1299).
 5. **"Read the order."** `curl /v1/orders/<ORDER_ID>` shows the order.
 6. **"Cancel the order."** `curl -X POST .../cancel` returns 200 with status `CANCELLED`.
 7. **"Peek in the out-tray."** `psql -c "select event_type, aggregate_id, published_at from outbox"` shows **two rows**: `orders.order.placed.v1` and `orders.order.cancelled.v1`, both with `published_at = NULL` (**still in the out-tray, not yet picked up**).

 **🧠 Forever memory hook:** *"Live → Ready → Create → Get → Cancel → Peek in out-tray."* Seven steps. The last one proves the **outbox** is really writing.

## Optional Docker build (from repository root)

```bash
cd "$APP_ROOT"
docker build -f services/order-service/Dockerfile -t ecom-order-service:dev .
```

The `eclipse-temurin:21-jdk` / `eclipse-temurin:21-jre` tags are not yet digest-pinned; verify and record image digests before treating Docker build as course evidence.

 **🧒 Kid explanation:** "Build the shipping box. **Not yet trusted** until we pin the base image digests (the fingerprints of the JDK and JRE images)."

---

# 8. Reusable Pattern for the Remaining Services — 🧰 The Family's Recipe Book

These are the remaining approved services and their ownership from the architecture documents. Do not copy business logic between services; copy only build/config/health/error/test plumbing.

| Service | Store / migration | Package root | Key events / scope |
|---|---|---|---|
| `catalog-service` | DynamoDB table `ecom-catalog-<env>`; IaC + versioned data scripts, **no Flyway** | `com.example.ecommerce.catalog` | Next slice: Product API, DynamoDB conditional SKU uniqueness, outbox, product events `catalog.product.created/updated/archived.v1` |
| `inventory-service` | PostgreSQL `inventory`, Flyway | `com.example.ecommerce.inventory` | StockItem/Reservation; `inventory.stock.reserved/released/adjusted.v1`; row locks and idempotent commit/release |
| `payment-service` | PostgreSQL `payments`, Flyway | `com.example.ecommerce.payment` | Payment transaction ACL; `payments.payment.authorized/captured/failed/refunded.v1`; no card data |
| `invoice-service` | PostgreSQL `invoices` + S3-compatible object storage, Flyway | `com.example.ecommerce.invoice` | `invoices.invoice.upload_requested/processed/failed.v1`; presigned upload/download; no document bytes in DB |
| `audit-service` | PostgreSQL `audit` monthly partitions, Flyway | `com.example.ecommerce.audit` | Append-only `audit_records`; consumes all business topics; no write API |
| `notification-service` | PostgreSQL `notifications`, Flyway | `com.example.ecommerce.notification` | Delivery attempts/retries; `notifications.notification.sent/failed.v1`; synthetic contact table |
| `analytics-service` | PostgreSQL read models, Flyway | `com.example.ecommerce.analytics` | Read-only query API; Flink owns projections; no direct consumer in Flink profile |

### 🧒 Kid translation of the table

 **🧒 The family has 7 shops total. Here's the plan:**
 - **catalog-service** (guide 01, done) — toy catalogue. Uses **DynamoDB** (the "cloud notebook"), no Flyway.
 - **order-service** (this guide, done) — ordering. Uses **PostgreSQL + Flyway**.
 - **inventory-service** (next) — warehouse stock. PostgreSQL + Flyway. Will have `reserved`/`released`/`adjusted` events.
 - **payment-service** — money. PostgreSQL + Flyway. **No real card data** (use a synthetic provider).
 - **invoice-service** — PDF receipts. PostgreSQL + **S3-compatible object storage** (for the PDFs, not in the DB).
 - **audit-service** — an append-only diary. Consumes **all** business events, never writes its own.
 - **notification-service** — emails/SMS (synthetic contacts). PostgreSQL + Flyway.
 - **analytics-service** — read-only reports. PostgreSQL + Flyway. **Flink** (a stream processor) owns the projections.

## Step-by-Step Recipe for Each New Service

1. **Check dependencies first.** If a new library is needed, add its exact version/library alias to root `gradle/libs.versions.toml`. Do not hardcode versions in service `build.gradle`. Use tested versions from COMP-01 evidence; keep `candidate` rows honest until proven.
2. **Create service directory:** `services/<service-name>/src/main/java/com/example/ecommerce/<package>/` and `services/<service-name>/src/test/java/com/example/ecommerce/<package>/`.
3. **Copy wrapper files** (`gradlew`, `gradlew.bat`, `gradle/wrapper/gradle-wrapper.jar`, `gradle/wrapper/gradle-wrapper.properties`) from `catalog-service` or `order-service`.
4. **Copy `settings.gradle` pattern** and change only `rootProject.name`:
   ```groovy
   pluginManagement {
       repositories {
           gradlePluginPortal()
           mavenCentral()
       }
   }

   rootProject.name = '<service-name>'

   includeBuild('../../build-logic')

   dependencyResolutionManagement {
       versionCatalogs {
           create('libs') {
               from(files('../../gradle/libs.versions.toml'))
           }
       }
   }
   ```
5. **Copy `build.gradle` pattern** and keep the shared plugins:
   ```groovy
   plugins {
       id 'ecom.java-conventions'
       alias(libs.plugins.springBoot)
       id 'ecom.spring-boot-conventions'
   }

   group = 'com.example.ecommerce'
   version = '0.1.0-SNAPSHOT'
   description = '<Bounded context> bounded context service'

   dependencies {
       // add only service-specific dependencies from root gradle/libs.versions.toml
   }
   ```
   `ecom.spring-boot-conventions` already adds Spring WebMVC, Actuator, test starter, dependency locking, bootJar naming and disables the plain jar. `ecom.java-conventions` already adds Java 21 toolchain, Checkstyle, JaCoCo, `-parameters`, `-Xlint:all -Werror`, and JUnit Platform.
6. **Reuse the service plumbing verbatim, changing package names only:**
   - `@SpringBootApplication` main class named `<Domain>ServiceApplication`
   - `CorrelationIdFilter` (accept valid `X-Correlation-Id`, generate UUID otherwise, put in MDC, echo response header)
   - `PlatformHealthController` (`/health/live`; `/health/ready` checks the service's real dependency — `SELECT 1` for PostgreSQL, DynamoDB/object-store check when added)
   - `ProblemDetailsExceptionHandler` with stable `code`, `correlationId`, validation `errors[]`
   - `ClockConfig` for injectable UTC timestamps
   - `application.yml` + `application-local.yml` with environment-variable overrides for connections/secrets; never commit real secrets
7. **PostgreSQL services:** include `spring-boot-starter-flyway`, `postgresql-jdbc`, `flyway-core`, `flyway-database-postgresql`; create `V1__...sql` under `src/main/resources/db/migration`; never share schemas/databases between services; always write outbox rows in the same transaction as the aggregate change.
8. **Tests:** use a real `postgres:18.7` Testcontainer (`testcontainers-postgresql` 2.0.5) with `@DynamicPropertySource`; test happy path, idempotency, validation/error Problem Details, state conflicts, outbox rows (`payload::jsonb`), health endpoints, then stop the container in `@AfterAll`. Do not place tests under `src/main/test`.
9. **Dockerfile:** copy the root `gradle`, `build-logic`, `config`, and only the new service directory; build `bootJar`; run as non-root UID `10001`; expose `8080`.
10. **Documentation:** add `services/<service-name>/README.md` with scope, manual local run, smoke commands and deferred items. Update root `README.md` / `docs/REPOSITORY_STRUCTURE.md` when new services are added (scripts auto-discover `services/*/gradlew`).
11. **Validation gate:** run `--write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh`; verify residual containers/volumes/networks are removed after Testcontainers; save evidence in workspace `07_TEST_EVIDENCE/` and update governance/lecture notes.
12. **Keep deferred items explicit.** Security (OAuth2 resource server, scopes, object-level authorization), event relay to Kafka/Confluent, cross-service saga calls, UI, cloud deployment and Docker digest pinning must be labelled as not implemented until their own bounded slices.

### 🧒 Kid translation of the 12-step recipe

 **🧒 "How to build the next shop — the family's 12-step recipe":**
 1. **"Check the parts list."** Need a new part? Add it to `libs.versions.toml` first. Never hardcode versions in a shop.
 2. **"Make the folder."** Create `services/<name>/src/main/java/...` and `.../src/test/java/...`.
 3. **"Copy the golden key."** Same Gradle wrapper files as before.
 4. **"Copy the cover page."** Same `settings.gradle`, change `rootProject.name`.
 5. **"Copy the to-do card."** Same three plugins, add service-specific dependencies.
 6. **"Reuse the plumbing."** Same 6 files: main class, `CorrelationIdFilter`, `PlatformHealthController`, `ProblemDetailsExceptionHandler`, `ClockConfig`, `application*.yml`. **Change package names.**
 7. **"PostgreSQL shops:"** Add Flyway starter (the fix!), PostgreSQL driver, Flyway core + PG. Create `V1__...sql`. Never share schemas. **Always write outbox in the same transaction.**
 8. **"Tests:"** Real `postgres:18.7` Testcontainer. Test happy path + idempotency + validation + errors + outbox + health. Tests in `src/test/java`.
 9. **"Dockerfile:"** Same two-stage recipe. Non-root user 10001. Port 8080.
 10. **"Documentation:"** Add a `README.md` in the service. Update root `README.md` and `docs/REPOSITORY_STRUCTURE.md`.
 11. **"Validation gate:"** Run the 4 root checks. Save evidence.
 12. **"Be honest about what's missing."** Security, Kafka relay, saga, UI, cloud, Docker digests — all labelled as **not implemented** until their own slices.

 **🧠 Forever memory hook:** *"12 steps: parts → folder → key → cover → card → plumbing → Postgres → tests → Docker → docs → validate → honesty."* Twelve fingers... okay, two hands plus a foot.

---

## Generic PostgreSQL Service Build Dependencies Template

Replace only the service-specific dependency list; keep shared plugins and versions:

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = '<Bounded context> bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

 **🧒 Kid explanation:** "Copy this to every new PostgreSQL shop. Only change the `description` line. **Do not remove the Flyway starter** — that's the Lesson 1 fix."

## Generic PostgreSQL Migration Template

```sql
-- <service> owns this schema; never join or write another service's tables.
CREATE TABLE <aggregate_table> (
    id VARCHAR(64) PRIMARY KEY,
    -- aggregate fields and CHECK constraints here
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0
);

-- Add indexes/constraints matching the service access patterns.
```

 **🧒 Kid explanation:** "The shape every migration should have: an ID, timestamps, a version counter, and a comment saying **'this shop owns this table — nobody else writes here.'**"

## Generic Testcontainers PostgreSQL Setup Pattern

```java
static final PostgreSQLContainer POSTGRES =
        new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));

static {
    POSTGRES.start();
}

@DynamicPropertySource
static void datasourceProperties(DynamicPropertyRegistry registry) {
    registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
    registry.add("spring.datasource.username", POSTGRES::getUsername);
    registry.add("spring.datasource.password", POSTGRES::getPassword);
}

@AfterAll
static void stopPostgres() {
    POSTGRES.stop();
}
```

 **🧒 Kid explanation:** "Copy this into every new service's integration test class. It starts a real PostgreSQL 18.7, tells Spring to use it, then stops it after tests."

## Next Recommended Order After This Slice

1. `order-service` security slice: OAuth2 resource server/JWT validation, scopes, ownership checks.
2. `order-service` outbox Kafka relay + schema compatibility test with Kafka `4.4.0` / Spring Kafka `4.2.0`.
3. `inventory-service` reservation aggregate with PostgreSQL row locks and idempotent commit/release.
4. `payment-service` provider anti-corruption layer (synthetic sandbox only, no card data).
5. `audit-service` append-only consumer; then `invoice-service`, `notification-service`, `analytics-service`.
6. `catalog-service` product API with DynamoDB local/real access-pattern tests and outbox.

### 🧒 Kid translation of "what's next"

 **🧒 "What's next in the family plan":**
 1. **"Add a security guard to the kitchen."** (JWT validation, scopes, ownership checks.)
 2. **"Hire the messenger!"** (Outbox Kafka relay — actually **deliver** the notes from the out-tray.)
 3. **"Open the warehouse."** (`inventory-service` — row locks + idempotent reserve/release.)
 4. **"Add the money counter."** (`payment-service` — synthetic provider, **no real card data**.)
 5. **"Hire the diary keeper."** (`audit-service` — append-only, no writes.)
 6. **"Finish the toy catalogue."** (`catalog-service` product API — DynamoDB.)

---

## 🎬 Final Mermaid — The Whole Order-Service Story in One Memorable Picture

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph STORY["📖 THE STORY OF ORDER-SERVICE"]
        A["👦 Customer sends POST<br/>with Idempotency-Key"]
        B["🧑‍🍳 Validate request<br/>(@NotBlank, @Min, @Pattern)"]
        C["🔐 Compute request hash<br/>(SHA-256 of canonical body)"]
        D{"Idempotency-Key<br/>already seen?"}
        E["✋ 409 Conflict<br/>(different body)"]
        F["📖 INSERT order<br/>📖 INSERT order_lines<br/>🎫 INSERT outbox"]
        G["🎉 201 Created<br/>(with orderId + correlationId)"]
        H["🚦 Later: cancel order<br/>(only allowed transitions)"]
        I["✅ 409 Conflict<br/>(illegal move)"]
        J["🎫 INSERT outbox<br/>cancelled.v1"]
        K["⏳ Outbox relay<br/>(future slice)"]
        L["🎫 Kafka: ecom.orders.v1"]

        A --> B --> C --> D
        D -->|"yes, same hash"| F
        D -->|"yes, diff hash"| E
        D -->|"no"| F
        F --> G
        G --> H
        H -->|"illegal"| I
        H -->|"legal"| J
        J -.->|"messenger picks up"| K
        K -.->|"publishes"| L
    end

    subgraph LESSONS["⚠️ THE 6 LESSONS"]
        L1["1. spring-boot-starter-flyway<br/>IS REQUIRED"]
        L2["2. Flyway 13.14.0 overrides<br/>BOM 12.11.0 (Gradle picks max)"]
        L3["3. serialVersionUID = 1L<br/>on every custom exception"]
        L4["4. Use bootRun, not run"]
        L5["5. Docker must be running<br/>for Testcontainers"]
        L6["6. Tests go in src/test/java<br/>NOT src/main/test"]
    end

    G -.->|"avoid"| LESSONS

    classDef story fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef good fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef bad fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef future fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C,stroke-dasharray: 5 5;

    class A,B,C,F,G,H,J story;
    class E,I bad;
    class K,L future;
    class L1,L2,L3,L4,L5,L6 bad;
```

---

## 🎓 The Five Forever Lessons From This Guide

 **If you remember only five things from this entire document, remember these:**

 1. **🧾 The receipt number (Idempotency-Key).** Same key + same body = same order (201, no duplicate). Same key + different body = 409 `IDEMPOTENCY_KEY_REUSED`.
 2. **🎫 The carbon-copy out-tray (transactional outbox).** Order + lines + outbox row are written **in one transaction**. Either all succeed or none do. **No events are ever lost.**
 3. **🚦 The traffic light (`OrderStatus`).** Only allowed moves: `PENDING_PAYMENT → CONFIRMED|FAILED|CANCELLED`, `CONFIRMED → FULFILLING|CANCELLED`, `FULFILLING → COMPLETED`. Terminal: `COMPLETED`, `FAILED`, `CANCELLED`. Illegal move = 409.
 4. **🗒️ The polite slip (RFC 9457 Problem Details).** Every error has `title`, `detail`, `instance`, `code`, `correlationId`. Validation adds `errors[]`.
 5. **🚨 The Lesson 1 fix: `spring-boot-starter-flyway` is REQUIRED.** Without it, Flyway doesn't run, tables don't exist, and tests fail with `relation "orders" does not exist`.

 **🧠 The sentence to tattoo on your brain:**
 *"Receipt number. Ledger. Out-tray. Traffic light. Polite slip. And don't forget the Flyway starter."*

---

## 🏁 The End of the Guide — What You Have Built

You have now:
- ✅ **Extended the family's parts list** with PostgreSQL, Flyway, Validation, Testcontainers (guide 01's parts preserved).
- ✅ **Opened the second shop** (`order-service`) with all 8 rooms: `api/`, `config/`, `domain/`, `outbox/`, `repository/`, `service/`, `web/`, `resources/db/migration/`.
- ✅ **Written the first Flyway migration** (`V1__create_orders_schema.sql`) with 3 tables, 3 constraints, 3 indexes.
- ✅ **Implemented the transactional outbox** — order + lines + outbox row in one `@Transactional` method.
- ✅ **Implemented Idempotency-Key** with canonical SHA-256 request hashing and 409 on conflict.
- ✅ **Implemented the OrderStatus state machine** with `canTransitionTo(...)` and `isTerminal()`.
- ✅ **Implemented RFC 9457 Problem Details** with 7 exception handlers.
- ✅ **Upgraded `/health/ready`** to check the real PostgreSQL with `SELECT 1`.
- ✅ **Wrote 3 integration tests + 1 unit test** against a **real PostgreSQL 18.7** Testcontainer.
- ✅ **Wrote a two-stage Dockerfile** and a service README.
- ✅ **Documented 6 lessons** learned from validation.
- ✅ **Prepared the 12-step recipe** for the next 5 PostgreSQL services.

**You are now ready to open the next shop — and the family recipe guarantees it will look, feel, build, and test exactly like `order-service`.** 🎉

 **🧒 The final kid summary:** "You have written **the receipt book**, **the ledger**, and **the carbon-copy out-tray** in code. You have taught the kitchen **the traffic light**, **the polite slip**, and **the fingerprint**. And you have proven it all works against a **real PostgreSQL in Docker** — not a toy database. **The kitchen is open!** 🍕"