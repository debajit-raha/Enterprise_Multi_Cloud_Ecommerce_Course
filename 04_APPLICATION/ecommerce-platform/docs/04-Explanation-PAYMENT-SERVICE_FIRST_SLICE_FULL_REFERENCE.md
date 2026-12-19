# 🏭 Inventory-Service — The Warehouse Stock Card, the HELD Sticker, and the Oversell Dragon (Kid-Friendly Zero-Knowledge Master Guide)

 **Reference order:** 03 of 08 (first-slice service references)
 **Document file:** `04_APPLICATION/ecommerce-platform/docs/03-INVENTORY-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
 **Service:** `inventory-service`
 **Slice:** First slice — stock items, HELD reservations, commit/release, adjustments, outbox
 **Document status:** REFERENCE CREATED — validated in temporary copy
 **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed)
 **Predecessor:** `02-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
 **Successor:** `04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
 **Purpose of this document:** Complete first bounded slice for Inventory: PostgreSQL/Flyway stock_items + reservations + reservation_lines + stock_adjustments + outbox, row-locked concurrency/oversell prevention, reservation lifecycle commit/release idempotency, admin adjustments, Problem Details, health endpoints, real PostgreSQL 18.7 Testcontainers tests and validation commands.
 **File status marking used by this reference:** All `services/inventory-service/` files are NEW for this slice. `gradle/libs.versions.toml` is REFERENCE CHECK (uses entries added by order-service reference). Wrapper scripts/jar are COPIED; wrapper properties NEW; lock files GENERATED.
 **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.

---

## 🌟 READ THIS FIRST — The Story of the Warehouse Stock Card (for kids and grown-ups who are brand new)

Once upon a time, the family opened a **warehouse** (this is `inventory-service` — the "storage" shop of our toy-shop family). It comes **third**, after the toy catalogue (`catalog-service`), and the ordering shop (`order-service`).

Every product in the warehouse has a **stock card** pinned to a shelf. This is the entire document in one story. If you remember this story, you remember everything.

### 🏷️ The Stock Card — Three Numbers on Every Shelf

 Imagine a bookshelf. A sticker on the front says:

 - **On Hand = 10** — "I have 10 boxes physically on the shelf."
 - **Reserved = 3** — "I've promised 3 of those to customers who are still paying."
 - **Available = 7** — "I can still give out 7 more without lying to anyone."

 **The magic formula: `Available = On Hand − Reserved`.**

 Whenever something changes, one of the two hidden numbers (`On Hand` or `Reserved`) moves — and `Available` is recalculated on the spot. **This is the whole warehouse in one equation.**

### 🟡 The Three Magic Actions at the Counter

**1. 🔖 The HELD Sticker (`reserve`)**

 A customer says: *"I want to buy 2 of SKU-001. Hold them for me!"*

 You take a **yellow sticky note** and stick it on **2 boxes**: `HELD`. You **also** write a **deadline**: `expires_at = now + 15 minutes`. Why a deadline? Because if the customer disappears, **you** want to know when to take the sticker off. (The "expire the stickers" job isn't built yet — but the deadline is stored.)

 On the stock card, `Reserved` goes from 3 → 5. `Available` goes from 7 → 5. `On Hand` stays at 10.

 **That's a reservation.** It's a **promise** to keep items for someone. Nothing has been **sold** yet.

**2. ✅ The COMMIT (payment succeeded — keep it!)**

 The customer's payment went through. *"Great! These 2 are really sold now."*

 You take the yellow sticky note off the 2 boxes. You **also** cross 2 boxes off the shelf count. Both numbers go down:
 - `On Hand`: 10 → 8
 - `Reserved`: 5 → 3

 Wait — why did `Reserved` also go down? Because **those 2 items are no longer promised — they're gone.** So the reservation is **done**. `Available = 8 − 3 = 5`, **unchanged** — because those 2 were never available to begin with (they were HELD).

 **That's a commit.** It's a **final sale**. The items leave the warehouse.

**3. ↩️ The RELEASE (customer changed their mind — give it back!)**

 The customer says: *"Actually, I don't want them."*

 You take the yellow sticky note off the 2 boxes. You do **NOT** change `On Hand` (the boxes are still physically on the shelf!). You only change `Reserved`:
 - `On Hand`: 10 → 10 (**unchanged**)
 - `Reserved`: 5 → 3
 - `Available`: 5 → 7 (**those 2 items are available again**)

 **That's a release.** It's a **"never mind."** The items go back to the Available pool.

**4. 🔧 The ADJUSTMENT (admin moves the number)**

 The truck arrived with 20 more boxes. Admin says: *"Add 20 to SKU-001."*

 `On Hand`: 10 → 30. `Reserved` stays the same. `Available` goes up by 20.

 OR: 3 boxes were damaged. Admin says: *"Remove 3 from SKU-001."*

 `On Hand`: 10 → 7. But wait — we can't go below `Reserved` (5). 7 ≥ 5, so ✅ allowed. `On Hand = 7, Reserved = 5, Available = 2`.

 But if the admin tried *"Remove 8"* (from 10 → 2, but `Reserved` is 5), **NO** — you'd be selling items you don't have. **The database CHECK constraint `reserved_quantity <= on_hand_quantity` blocks this.** The service returns `409 INSUFFICIENT_STOCK`.

 **That's an adjustment.** It's an **admin override** — used for stock arrivals, damage, audits, and initial setup.

### 🚦 The Traffic Light (`ReservationStatus`)

 Each reservation is a **little car** at a traffic light. Three colors:

 - 🟢 **HELD** — "Items are on hold, waiting for payment."
 - 🎉 **COMMITTED** — "Payment succeeded. Items are sold." (**terminal** — cannot go anywhere from here)
 - ↩️ **RELEASED** — "Customer didn't pay or cancelled. Items are free again." (**terminal** — cannot go anywhere from here)

 **The only legal moves:** `HELD → COMMITTED`, `HELD → RELEASED`.

 **The illegal moves:** `COMMITTED → RELEASED`, `RELEASED → COMMITTED`, `COMMITTED → HELD`, anything else.

 If someone tries an illegal move → `409 RESERVATION_STATE_CONFLICT`.

 **Same shape as order-service's traffic light, but with only 3 states instead of 6.**

### 🐉 The Oversell Dragon (the most important idea in this document)

 **The scenario:** The shelf has **1 unit** of `SKU-CONC-1`. Two customers, Alice and Bob, click "Buy" at the **exact same millisecond**. Both want 1 unit. What happens?

 **The naive way:** Both read the stock card → both see "Available = 1" → both think "great, 1 unit for me!" → both create reservations → **now `Reserved = 2`, `On Hand = 1`** → **impossible!** Alice got the last box AND Bob got the last box. **The Oversell Dragon wins.**

 **The clever way (what we do):**

 1. **Row lock (`FOR UPDATE`)** — before Alice reads the stock card, she **locks** it with `SELECT ... FOR UPDATE`. Bob's query **waits** because the row is locked.
 2. Alice sees `Available = 1`. She creates her reservation, updates `Reserved = 1`, and **commits**. The lock is released.
 3. **Now** Bob's query runs. He sees `Available = 0`. → `409 INSUFFICIENT_STOCK`. **Bob gets a polite refusal.**

 **Belt AND suspenders:** On top of the row lock, we **also** add a **database CHECK constraint**: `reserved_quantity <= on_hand_quantity`. Even if the code has a bug, the DB **physically refuses** to let `Reserved` exceed `On Hand`. The database is the **last line of defense.**

 **The test proves it:** The `concurrentReservationsDoNotOversell` test fires two simultaneous HTTP requests for the last unit. **Exactly one returns 201, one returns 409.** Never two 201s. Never two 409s. Always one of each.

 **That's the Oversell Dragon, slayed.** 🐉

### 🧾 The Receipt Number (`Idempotency-Key`) and 🎫 The Carbon-Copy Out-Tray (`outbox`)

Same ideas from guide 02 (order-service). The `inventory-service` **reuses them**:

- **Receipt number:** Each `POST /v1/inventory/reservations` and `POST /v1/inventory/adjustments` needs an `Idempotency-Key`. Same key + same body = same response (**no double reserve**). Same key + different body = `409 IDEMPOTENCY_KEY_REUSED`.
- **Out-tray:** Every reservation, release, and adjustment writes an outbox row **in the same transaction** as the stock change. **No events are ever lost.**

The three event types:
- `inventory.stock.reserved.v1` — one per reservation line
- `inventory.stock.released.v1` — one per reservation line (with reason)
- `inventory.stock.adjusted.v1` — one per adjustment

 ⚠️ **No `inventory.stock.committed.v1` event in v1.** Why? Because "commit" doesn't say anything to downstream services that "reserve + release" don't already say. The commit is a **silent internal transition**. This is honest — we list exactly what we emit.

---

### 🧠 The Forever Memory Hook — Say it out loud

 **"Stock card. HELD sticker. Commit or release. Adjustment. Oversell dragon."**

 Five things. Five fingers. If you remember those five, you remember this entire document.

| Kid phrase | Technical thing | Where it lives |
|---|---|---|
| **Stock card** | `stock_items` table (`on_hand`, `reserved`, `available` formula) | `V1__create_inventory_schema.sql`, `StockItem.java` |
| **HELD sticker** | `Reservations` with `status = HELD` + `expires_at` | `Reservation.java`, `ReservationStatus.HELD` |
| **Commit or release** | Reservation state transitions | `InventoryService.commit(...)`, `InventoryService.release(...)` |
| **Adjustment** | Admin stock change via `POST /v1/inventory/adjustments` | `InventoryService.adjust(...)` |
| **Oversell dragon** | `FOR UPDATE` row lock + CHECK constraint | `JdbcInventoryRepository.findStockItemForUpdate(...)`, `ck_stock_reserved_le_on_hand` |

---

## 🗺️ The Master Story Map — The Warehouse Flow (Upgraded, Super-Memorable Mermaid)

This is your mental picture. Every file in this document is one of these boxes.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph ADMIN["👷 The Admin"]
        A1["POST /v1/inventory/adjustments<br/>+10 or -3 stock"]
    end

    subgraph ORDERER["🧑‍💼 The Order Service (future caller)"]
        O1["POST /v1/inventory/reservations<br/>orderId + lines + Idempotency-Key"]
        O2["POST .../commit<br/>payment succeeded"]
        O3["DELETE ...?reason=...<br/>payment failed"]
    end

    subgraph WAREHOUSE["🏭 The Warehouse (inventory-service)"]
        K1["Controller<br/>InventoryController"]
        K2["Service<br/>InventoryService"]
        K3["Repository<br/>JdbcInventoryRepository"]
        K4["Domain<br/>StockItem + Reservation + Status"]
        K5["Outbox factory<br/>InventoryEventFactory"]
        K6["Problem handler<br/>ProblemDetailsExceptionHandler"]
    end

    subgraph SHELF["📖 The Shelf (PostgreSQL 'inventory' DB)"]
        L1["stock_items<br/>(one row per SKU)"]
        L2["reservations<br/>(one row per reservation)"]
        L3["reservation_lines<br/>(one row per SKU in reservation)"]
        L4["stock_adjustments<br/>(audit log of admin changes)"]
        L5["outbox<br/>(carbon-copy out-tray)"]
    end

    subgraph LATER["⏳ Future work (NOT in this slice)"]
        F1["Expiry worker<br/>(auto-release HELD after TTL)"]
        F2["Outbox relay<br/>→ Kafka ecom.inventory.v1"]
        F3["Security / JWT<br/>(who are you?)"]
    end

    A1 --> K1
    O1 --> K1
    O2 --> K1
    O3 --> K1
    K1 --> K2
    K2 --> K4
    K2 --> K3
    K2 --> K5
    K3 --> L1
    K3 --> L2
    K3 --> L3
    K3 --> L4
    K3 --> L5
    K1 -.->|"on error"| K6
    L2 -.->|"expires_at stored"| F1
    L5 -.->|"picked up later"| F2
    K1 -.->|"no JWT yet"| F3

    classDef admin fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef orderer fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    classDef warehouse fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef shelf fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef later fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C,stroke-dasharray: 5 5;

    class A1 admin;
    class O1,O2,O3 orderer;
    class K1,K2,K3,K4,K5,K6 warehouse;
    class L1,L2,L3,L4,L5 shelf;
    class F1,F2,F3 later;
```

 **🧠 Memory hook:** *"Admin → Warehouse → Shelf → Future."* Four layers. Every request flows through these in order.

---

## 🐉 The Dedicated "Oversell Dragon" Diagram (the star concept)

Because oversell prevention is the **single most important concept** in this document, here is a **dedicated** picture just for it. This is a **sequence diagram** — it shows **time moving down** and **which actor does what**.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
sequenceDiagram
    autonumber
    participant Alice as 🧑 Alice
    participant Bob as 🧑‍🦰 Bob
    participant Svc as 🏭 InventoryService
    participant DB as 📖 PostgreSQL

    rect rgb(232, 245, 233)
    Note over DB: Shelf: SKU-CONC-1<br/>On Hand = 1, Reserved = 0, Available = 1
    end

    par Alice clicks at t=0
        Alice->>Svc: POST /reservations {qty:1}
        Svc->>DB: BEGIN TRANSACTION
        Svc->>DB: SELECT ... FOR UPDATE<br/>🔒 row LOCKED (Alice owns it)
        DB-->>Svc: on_hand=1, reserved=0
    and Bob clicks at t=0
        Bob->>Svc: POST /reservations {qty:1}
        Svc->>DB: BEGIN TRANSACTION
        Svc->>DB: SELECT ... FOR UPDATE<br/>⏳ BLOCKS (waiting for Alice)
    end

    rect rgb(227, 242, 253)
    Note over Svc,DB: Alice sees Available=1 ≥ 1 ✅
    Svc->>DB: UPDATE stock_items<br/>SET reserved = 1, version = 1
    Svc->>DB: INSERT reservations + reservation_lines
    Svc->>DB: INSERT outbox (stock.reserved.v1)
    DB-->>Svc: COMMIT ✅
    Svc-->>Alice: 201 Created<br/>reservationId = res_...abc
    end

    rect rgb(255, 235, 238)
    Note over Svc,DB: 🔓 Lock released. Bob's query runs NOW.
    DB-->>Svc: on_hand=1, reserved=1 → available=0
    Svc-->>Bob: 409 Conflict<br/>code = INSUFFICIENT_STOCK
    end

    rect rgb(232, 245, 233)
    Note over DB: Shelf: SKU-CONC-1<br/>On Hand = 1, Reserved = 1, Available = 0<br/>🎉 Oversell dragon DEFEATED
    end
```

 **🧒 Kid explanation of the diagram:** "Look at the parallel bars — **Alice and Bob click at the exact same moment**. Alice gets there **first** and puts a **LOCK** 🔒 on the shelf. Bob's request **waits** at the lock (see the ⏳). Alice reserves the last item, **commits**, and the lock is **released** 🔓. Now Bob's request finally runs — and he sees 'Available = 0'. He gets a **polite refusal** (`409 INSUFFICIENT_STOCK`). **Alice wins, Bob doesn't lose anything wrong, and the shelf is consistent.** The Oversell Dragon is defeated!"

 **🧠 Forever memory hook:** *"Lock → Check → Reserve → Commit → Unlock."* Five words. This is the **only** correct order.

---

## 🚦 The Reservation Traffic Light Diagram (State Machine)

This is a **state diagram** — it shows the possible statuses and the allowed arrows between them. `ReservationStatus.canCommit()` and `canRelease()` enforce exactly this picture.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":60,"rankSpacing":70,"padding":15}} }%%
stateDiagram-v2
    [*] --> HELD: reserve()<br/>stock_items.reserved += qty

    HELD --> COMMITTED: commit()<br/>on_hand -= qty<br/>reserved -= qty
    HELD --> RELEASED: release(reason)<br/>reserved -= qty<br/>(on_hand UNCHANGED)

    COMMITTED --> [*]: terminal 🔒<br/>no more moves
    RELEASED --> [*]: terminal 🔒<br/>no more moves
```

 **🧒 How to read this:** "The little dot at the top-left is where every reservation starts. **HELD** is the middle traffic light color. From HELD, you can go **up to COMMITTED** (payment succeeded) **or down to RELEASED** (customer cancelled). Once you're in COMMITTED or RELEASED, you're **stuck** 🔒 — there's no arrow out. If someone tries to commit a RELEASED reservation, the code throws `ReservationStateConflictException` → **409 Conflict**."

 **🧠 Forever memory hook:** *"3 states, 2 terminal. HELD → COMMITTED or HELD → RELEASED. That's it."*

---

## 📖 Real-Life Analogy Mapped to Technical Concepts (with Kid Additions)

**Analogy in plain words:** The warehouse keeps one stock card per SKU. Reserving stock puts a temporary HELD sticker on items; commit makes it permanent; release puts items back. A receipt number stops retries from reserving twice.

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Stock card per SKU | **stock_items table + atomic SQL updates** | Track on-hand/reserved/available with version and DB constraints. | Overselling or negative stock. |
| Temporary HELD sticker | **reservation HELD with expires_at** | Reserve now, commit/release later; expiry stored for future worker. | Unclear stock ownership; stuck holds. |
| Concurrent counter lock | **transaction + row locks/optimistic checks** | Two customers cannot both take the last unit. | Race conditions oversell stock. |
| Receipt number for reserve/release/commit | **Idempotency-Key + operation records** | Retries return same reservation and do not double-adjust. | Duplicate reservations or double releases. |

### 🧸 Kid-friendly explanation of each row (read this aloud to a 5-year-old)

**Row 1 — "Stock card per SKU" → `stock_items` table**
 *"Every item in the warehouse has a **little card** pinned to its shelf. The card says: how many **boxes** are here (On Hand), how many are **promised** to customers (Reserved), and how many are **still free** (Available). When anything changes, we **erase** the old number and **write** the new one — but we also keep a **version number** that goes up by 1 every time. If someone else tries to write the wrong version, we stop them!"*

**Row 2 — "Temporary HELD sticker" → reservation with `expires_at`**
 *"Imagine putting a **yellow sticky note** on 2 boxes that says '**HELD for Alice**'. And under that, you write **'expires at 3:45 PM'** — so if Alice never comes back, someone **knows** when to take the sticker off. The sticker doesn't mean 'sold' — it means **'promised'**. That's the difference between a HELD reservation and a COMMITTED sale."*

**Row 3 — "Concurrent counter lock" → `FOR UPDATE` + CHECK constraint**
 *"Imagine two kids both grab the **last cookie** at the exact same time. Without a rule, **both** get the cookie — impossible! With a rule, one kid **locks the cookie jar** 🔒, takes the cookie, unlocks the jar 🔓. Now the second kid sees an **empty jar** and gets a **polite 'sorry, sold out!'** The database **also** has a rule ('Reserved can never be more than On Hand') so even if the code has a bug, the database **physically refuses** to make a mistake. That's two locks: one in the code, one in the database."*

**Row 4 — "Receipt number" → `Idempotency-Key`**
 *"Same as the pizza counter (guide 02). When you say 'reserve 2 items,' you also hand over a **receipt number**. If your phone dies and you send the same request again, the warehouse looks at the receipt number and says '**I already have this one — here's your reservation**' instead of making a second reservation."*

---

## 📋 Detailed Steps — What to Do, Why, and How to Verify (with Kid Translations Added)

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply inventory files/migration and verify catalog has testcontainers-postgresql. | Creates stock/reservation tables and service API. | Build passes; Flyway creates tables. |
| 2 | Run InventoryServiceIntegrationTests using real postgres:18.7. | Proves adjust/reserve/commit/release lifecycle, idempotency and no-oversell concurrency. | 5 inventory tests PASSED including concurrentReservationsDoNotOversell. |
| 3 | Exercise manual smoke flow: adjust, reserve, commit/release. | Confirms HTTP responses and stock math outside JUnit. | availableQuantity changes correctly; duplicate key same response. |
| 4 | Run root build/test. | Ensures shared conventions remain green. | All services succeed. |

### 🧒 Kid translation of the 4 steps

1. **Step 1 — "Put the warehouse furniture in place."** You copy the new `inventory-service` folder and add the SQL migration `V1__create_inventory_schema.sql`. The migration builds **five** tables: `stock_items`, `reservations`, `reservation_lines`, `stock_adjustments`, `outbox`. Why five? Because **every** piece of the story (stock card, held stickers, line items, admin log, out-tray) has its own table. **No table, no story.**
2. **Step 2 — "Plug in a REAL database and let the inspector run."** Testcontainers starts a **real PostgreSQL 18.7** inside Docker, runs Flyway V1, and runs **5 tests** — including the **star test** `concurrentReservationsDoNotOversell`, which fires two simultaneous HTTP requests for the last unit. **The test proves the Oversell Dragon is dead.**
3. **Step 3 — "Open the warehouse and press the buttons."** Start a local PostgreSQL, run `./gradlew bootRun`, and `curl` the endpoints. This proves **the real HTTP behavior**: adjustment returns 200, reservation returns 201, stock check returns the correct math, duplicate key returns the same response.
4. **Step 4 — "Walk the whole family and make sure everyone still works."** Run `./scripts/test-all.sh` at the root. This proves adding `inventory-service` didn't break `catalog-service` or `order-service`.

---

## ✅ Verification and Validation Checklist (with Kid-Friendly Reading)

**What must pass / expected checkpoints:**

```bash
cd services/inventory-service && ./gradlew --no-daemon --console=plain --write-locks clean build
cd ../.. && ./scripts/test-all.sh
```

 **🧒 Kid version:** "Two magic spells to prove it works: (1) 'Does the new warehouse build and pass its inspectors?' — `./gradlew ... build`. (2) 'Does the whole family still work?' — `./scripts/test-all.sh`. **Make sure Docker is running** before you say the spells, because Testcontainers needs it to start PostgreSQL."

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
    S1["1. POST adjustment creates/updates stock item"]:::step
    S2["2. POST reservation with Idempotency-Key holds stock"]:::data
    S3["3. Commit/release with state transition checks"]:::security
    S4["4. Concurrent tests prove no oversell"]:::verify
    S5["5. Inspect stock levels and outbox rows"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

---

## 📁 File Status and Purpose Index (Complete Mapping) — with "Why Each File Exists" Added

Status legend: `NEW` created by this reference; `UPDATED` existing file modified by this reference; `COPIED` binary/script copied; `GENERATED` produced by Gradle; `REFERENCE CHECK` unchanged.

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/inventory-service/settings.gradle` | NEW | Independent service Gradle settings; includes shared build-logic and loads the root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/build.gradle` | NEW | Service dependencies and shared convention plugin application (Java 21, Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 wrapper distribution URL and SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/Dockerfile` | NEW | Multi-stage root-context container build; runs the Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/README.md` | NEW | Repository/service README documenting rules, topology, commands and usage. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application.yml` | NEW | Base datasource/Flyway/Actuator/health configuration with environment-variable overrides. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/resources/db/migration/V1__create_inventory_schema.sql` | NEW | Flyway migration creating/updating schema, constraints, indexes and (where needed) synthetic seed data. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/InventoryServiceApplication.java` | NEW | Spring Boot application entry point. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/AdjustStockRequest.java` | NEW | Validated request DTO for the corresponding API command. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/CreateReservationRequest.java` | NEW | Validated request DTO for the corresponding API command. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/InventoryController.java` | NEW | REST controller exposing stock GET, reservation create/commit/release and adjustments endpoints. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper with stable error codes, validation errors and correlation ID. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationLineResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/StockLevelResponse.java` | NEW | Response DTO for the corresponding API read/write result. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ClockConfig.java` | NEW | Injectable UTC Clock bean for deterministic timestamps. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/IdempotencyConflictException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/InsufficientStockException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/Reservation.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationLine.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationNotFoundException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStateConflictException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStatus.java` | NEW | Domain lifecycle status enum with transition/validation helpers. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockAdjustment.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItem.java` | NEW | Service source file implementing the named bounded-context responsibility. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItemNotFoundException.java` | NEW | Domain exception with serialVersionUID mapped to an HTTP Problem Details error code. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/InventoryEventFactory.java` | NEW | Builds inventory.stock.reserved/released/adjusted outbox envelopes and payloads. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxEvent.java` | NEW | Transactional outbox event record persisted atomically with the aggregate change. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/InventoryRepository.java` | NEW | Persistence port for the bounded context aggregate/queries. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/JdbcInventoryRepository.java` | NEW | JDBC repository for stock_items, reservations, reservation_lines, stock_adjustments and outbox. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/InventoryService.java` | NEW | Inventory use cases: adjust/reserve/commit/release, sorted row locks, idempotency, state rules and outbox events. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/CorrelationIdFilter.java` | NEW | Filter propagating/validating X-Correlation-Id via MDC and response header. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/PlatformHealthController.java` | NEW | Health controller for live and ready probes. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java` | NEW | Spring Boot integration tests with real PostgreSQL 18.7 Testcontainers for stock lifecycle, failures, idempotency, outbox and concurrent oversell prevention. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/src/test/java/com/example/ecommerce/inventory/ReservationStatusTest.java` | NEW | Unit test for reservation lifecycle transitions. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradlew` | COPIED | Gradle wrapper Unix script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from a verified service/wrapper generation. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar (binary, not pasted in markdown). |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/gradle.lockfile` | GENERATED | Gradle dependency lock file produced by `--write-locks` and committed. |
| `04_APPLICATION/ecommerce-platform/services/inventory-service/settings-gradle.lockfile` | GENERATED | Gradle settings/buildscript lock file produced by `--write-locks` and committed. |

All service files in this first-slice reference are `NEW`; this reference is immutable once applied/validated. Any future change must be a new numbered reference `.md`.

---

This document is the complete implementation reference for the next approved service after `order-service`: **`inventory-service`**.

It follows the accepted architecture decisions:

- ADR-0001: Inventory is the next service in the first vertical slice after catalogue and ordering.
- ADR-0002: `inventory-service` owns PostgreSQL database `inventory`; Flyway owns schema migrations.
- ADR-0004: transactional outbox rows are written in the same database transaction as stock changes.
- API inventory: stock levels, reservation creation, commit/release, admin adjustments, `Idempotency-Key` on unsafe commands, RFC 9457 Problem Details, correlation ID propagation, UTC timestamps, synthetic data only.
- ADR-0014: independent service Gradle build using shared `build-logic/` and `gradle/libs.versions.toml`.

 **🧒 Kid explanation of the bullet list:**
 - **"ADR-0001"** — "The first family decision: inventory comes third (after catalog and order)." ADR = "Architecture Decision Record" = **the family's written promises**.
 - **"ADR-0002"** — "Inventory-service owns its own database (`inventory`). No other shop writes in it. And **Flyway** (the librarian) is the only one who changes its shape."
 - **"ADR-0004"** — "The carbon-copy out-tray (outbox) is written **in the same pen stroke** as the stock change."
 - **"API inventory"** — "Here's the menu of HTTP endpoints and rules."
 - **"ADR-0014"** — "Each shop is its own independent build, using the shared rulebook and parts list (from guide 01)."

The complete code was validated in a temporary copy of the repository containing `catalog-service`, `order-service` and the new `inventory-service`:

- Eclipse Temurin `21.0.13.1+2`
- Gradle `9.9.4` wrapper with verified SHA-256
- Spring Boot `4.2.0`
- PostgreSQL `18.7` via Testcontainers `2.0.5` (`testcontainers-postgresql`)
- PostgreSQL JDBC `42.7.15`
- Flyway `13.14.0` (`spring-boot-starter-flyway`, `flyway-core`, `flyway-database-postgresql`)
- Docker Phase A stack (Engine `28.3.3`)

 **🧒 Kid explanation of each item:**
 - **"Eclipse Temurin 21.0.13.1+2"** — "The exact brand + version of Java."
 - **"Gradle 9.9.4 wrapper with verified SHA-256"** — "The exact golden key (from guide 01), fingerprint verified."
 - **"Spring Boot 4.2.0"** — "The exact version of the 'shop kit'."
 - **"PostgreSQL 18.7 via Testcontainers 2.0.5"** — "The real database, started inside Docker for tests. Testcontainers = the 'magic box' that starts a real DB on demand."
 - **"PostgreSQL JDBC 42.7.15"** — "The driver that lets Java talk to PostgreSQL."
 - **"Flyway 13.14.0 (spring-boot-starter-flyway + flyway-core + flyway-database-postgresql)"** — "The librarian (core) + its PostgreSQL-aware brain + the **starter that actually runs it** (the Lesson 1 fix from guide 02)."
 - **"Docker Phase A stack (Engine 28.3.3)"** — "The version of the shipping truck."

Validation result:

```text
BUILD SUCCESSFUL in 12s
14 actionable tasks: 14 executed

InventoryServiceIntegrationTests > validationUnknownStockInsufficientStockAndHealthContractsWork() PASSED
InventoryServiceIntegrationTests > concurrentReservationsDoNotOversell() PASSED
InventoryServiceIntegrationTests > releaseRestoresAvailabilityAndIsIdempotent() PASSED
InventoryServiceIntegrationTests > adjustmentReservationCommitLifecycleAndIdempotencyWork() PASSED
ReservationStatusTest > lifecycleAllowsOnlyHeldToTerminalTransition() PASSED
```

Also validated at repository root for all three services:

```text
./scripts/verify-wrappers.sh   -> OK for catalog-service, order-service, inventory-service
./scripts/build-all.sh         -> BUILD SUCCESSFUL for all three services
```

 **🧒 Kid explanation of the 5 tests:**
 - **`validationUnknownStockInsufficientStockAndHealthContractsWork`** — "Try to do bad things: missing header, empty body, reserve an unknown SKU, reserve more than we have, adjust stock to go negative. Each should give a polite error slip. Also hit `/health/live`, `/health/ready`, `/actuator/info`."
 - **`concurrentReservationsDoNotOversell`** — **"The star test.** Two threads fire two HTTP requests at the exact same moment for the last unit. **Exactly one 201, one 409.** No double-reserve. The Oversell Dragon is dead."
 - **`releaseRestoresAvailabilityAndIsIdempotent`** — "Reserve 2, release them → Available goes back up. Then release **again** (same key) → still 200, no double-release. Check the outbox row has the reason."
 - **`adjustmentReservationCommitLifecycleAndIdempotencyWork`** — "**The long test.** Adjust (add 10 stock) → replay (same key, same answer) → conflict (same key, different body → 409) → reserve 3 → replay reserve (same res_id) → conflict reserve (409) → commit (sold!) → replay commit (200) → release committed (409 conflict). Check outbox rows for adjusted + reserved events."
 - **`lifecycleAllowsOnlyHeldToTerminalTransition`** — "Pure unit test on the traffic light: `HELD.canCommit()` ✅, `HELD.canRelease()` ✅, `COMMITTED.canCommit()` ❌, `RELEASED.canRelease()` ❌, `COMMITTED.isTerminal()` ✅, `RELEASED.isTerminal()` ✅."

---

## 🚨 Important Implementation Notes (Validated)

 **🧒 Kid version of this section:** "After the family built the warehouse, they tested it and found **eight little truths**. The family wrote them down so nobody has to suffer them again. **This section is the 'do not make these mistakes' scroll.**"

1. **No new shared version catalog entries are needed** if the `order-service` reference was applied. Inventory uses the same PostgreSQL JDBC, Flyway starter, Validation, JDBC and Testcontainers aliases. The complete catalog is shown below as a reference check.
   > **🧒 What this means:** "The order-service (guide 02) already added PostgreSQL + Flyway + Validation + Testcontainers to the family parts list. **You don't need to add anything new for inventory** — same parts, new shop."

2. **Flyway requires `spring-boot-starter-flyway` in Spring Boot 4.2.0.** Just adding `flyway-core` and `flyway-database-postgresql` does not run migrations automatically.
   > **🧒 What this means:** "Same Lesson 1 from guide 02. Adding the librarian + its PostgreSQL brain is not enough — you also need the **starter** that tells Spring Boot 'run the librarian at startup.' **Without `spring-boot-starter-flyway`, the tables never get created.**"

3. **Concurrency safety:** reservation locks `stock_items` rows with `SELECT ... FOR UPDATE` in sorted SKU order, rejects insufficient available stock with `409 INSUFFICIENT_STOCK`, and the database CHECK constraint enforces `reserved_quantity <= on_hand_quantity`. The concurrent test proves two simultaneous reservations for the last unit produce exactly one `201` and one `409`.
   > **🧒 What this means:** "**The Oversell Dragon is dead.** Three layers of defense: (1) **lock the row** with `FOR UPDATE` before reading, (2) **sort SKUs** so every request locks in the same order (**deadlock avoidance** — two requests can't lock the same two rows in opposite order), (3) **CHECK constraint** in the database as a final safety net. The test proves it works."

4. **Commit/release state rules:** `HELD → COMMITTED` and `HELD → RELEASED` only. Repeat commit or release is idempotent; release after commit returns `409 RESERVATION_STATE_CONFLICT`. Commit reduces both `on_hand_quantity` and `reserved_quantity`; release reduces only `reserved_quantity`. No commit event exists in the v1 event catalogue; release writes `inventory.stock.released.v1`.
   > **🧒 What this means:** "**The traffic light.** Three states: HELD, COMMITTED, RELEASED. Two legal moves out of HELD. Two terminal states. **Commit = sold (both numbers down). Release = 'never mind' (only reserved down).** And **no commit event** in v1 — the commit is silent. If a downstream service needs to know, it can look at the reservation state, not at a Kafka event."

5. **Idempotency:** reservations are unique by `(order_id, idempotency_key)` plus request hash; adjustments are unique by `idempotency_key` plus request hash. Reusing a key with a different payload returns `409 IDEMPOTENCY_KEY_REUSED`.
   > **🧒 What this means:** "**The receipt number.** For reservations, the key is `(order_id, idempotency_key)` — so different orders can reuse the same receipt number. For adjustments, it's just `idempotency_key`. **Same key + same body = same response. Same key + different body = 409.**"

6. **Reservation TTL** is stored as `expires_at` (default `PT15M` via `ecommerce.inventory.reservation-ttl`). The background expiry job is deliberately deferred to a later slice; do not claim automatic expiry yet.
   > **🧒 What this means:** "**The HELD sticker has a deadline written on it.** 15 minutes from now by default. **But nobody actually enforces the deadline yet** — the expiry worker comes in a later slice. This is **honest**: 'we store the deadline, we don't yet act on it.'"

7. **Use `./gradlew bootRun`, not `./gradlew run`.** Testcontainers tests require Docker running.
   > **🧒 What this means:** "Same as guides 01 and 02. **`bootRun` = open the shop. Docker must be running** for tests."

8. **`-Xlint:all -Werror` is active:** custom exceptions include `serialVersionUID = 1L`.
   > **🧒 What this means:** "Same as guide 02. **Every custom exception needs `private static final long serialVersionUID = 1L;`.** Without it, `-Werror` fails the build on a warning."

---

## 🔍 Scope of This First Inventory Slice

 **🧒 Kid version:** "Here's **what the warehouse can do now**, and **what it can't do yet**. We are 100% honest about both."

Implemented:

- `GET /v1/inventory/{sku}` — returns `sku`, `onHandQuantity`, `reservedQuantity`, `availableQuantity`, `updatedAt`, `version`; 404 if missing.
- `POST /v1/inventory/reservations` — creates a `HELD` reservation with `Idempotency-Key`, `orderId`, lines of `{sku, quantity}`; server calculates no total (inventory has no prices); writes one `inventory.stock.reserved.v1` outbox row per reservation line.
- `POST /v1/inventory/reservations/{reservationId}/commit` — `HELD → COMMITTED`, requires `Idempotency-Key`; idempotent on COMMITTED; conflict on RELEASED.
- `DELETE /v1/inventory/reservations/{reservationId}?reason=...` — `HELD → RELEASED`, requires `Idempotency-Key`; idempotent on RELEASED; writes one `inventory.stock.released.v1` outbox row per reservation line with reason.
- `POST /v1/inventory/adjustments` — admin adjustment `{sku, delta, reason, actorRef}` with `Idempotency-Key`; creates stock item on positive delta if absent; rejects negative adjustment that would make `on_hand < reserved`; writes `inventory.stock.adjusted.v1` outbox row.
- PostgreSQL schema: `stock_items`, `reservations`, `reservation_lines`, `stock_adjustments`, `outbox`, constraints and indexes.
- RFC 9457 Problem Details with stable codes and correlation ID; `/health/live`, DB-backed `/health/ready`, `/actuator/info`.
- Integration tests using real `postgres:18.7` Testcontainer, Flyway V1 migration, real HTTP and real outbox rows, including a concurrency/oversell test.
- Dockerfile, service README, wrapper checksum and root build scripts compatibility.

 **🧒 Kid translation:** "The warehouse can: **get a stock card** (`GET /v1/inventory/{sku}`), **place a HELD sticker** (`POST .../reservations`), **commit a hold** (payment succeeded), **release a hold** (customer cancelled), **admin-adjust stock** (+20 arrived, -3 damaged). It writes carbon-copy notes to the out-tray for reserved/released/adjusted. It uses RFC 9457 polite error slips. It checks `/health/live` and `/health/ready` (which pings the DB). **Everything is tested against a real PostgreSQL in Docker — including the Oversell Dragon.**

Deliberately deferred to later bounded slices (do not pretend these exist yet):

- OAuth2 resource-server/JWT security, scopes and object-level authorization.
- Automatic reservation expiry scheduler/worker (TTL is stored as `expires_at`).
- Outbox Kafka relay to `ecom.inventory.v1`.
- Order-service checkout orchestration and saga compensation calls.
- Pagination/list endpoints, inventory history, cloud deployment and Docker image digest pinning.

 **🧒 Kid translation:** "The warehouse **cannot yet**: check who you are (no JWT yet), **automatically expire** old HELD stickers (the deadline is stored, no worker runs it), **deliver** the out-tray notes to Kafka (no relay), **talk to order-service** to orchestrate checkout (that comes with the saga), **list** all inventory or page through history. And it doesn't ship as a verified Docker image yet. **These all come in later chapters.** We are honest about what's missing."

 **🧠 Forever memory hook:** *"The out-tray is written, but no messenger yet. The deadline is stored, but no clock-check yet."* The outbox has rows (published_at = NULL), the reservation has expires_at, but the workers that act on them are deferred. **This is deliberate — you don't build the relay/worker before the core invariant is proven.**

---

## 🏠 Absolute Base Path

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"
```

All relative paths below are under that exact `APP_ROOT`.

 **🧒 Kid explanation:** "Same front door as guides 01 and 02. Every path in this document is like 'front door → warehouse → top shelf.' Set `APP_ROOT` once and every relative path opens the right drawer."

---

## 🌳 File Tree (New Files for This Slice) — Each Branch Explained Like a Bedroom

```text
04_APPLICATION/ecommerce-platform/
├── gradle/
│   └── libs.versions.toml                         # verify unchanged catalog entries
└── services/
    └── inventory-service/
        ├── Dockerfile
        ├── README.md
        ├── build.gradle
        ├── gradle/
        │   └── wrapper/
        │       ├── gradle-wrapper.jar             # copy from order/catalog-service
        │       └── gradle-wrapper.properties
        ├── gradlew                                # copy from order/catalog-service
        ├── gradlew.bat                            # copy from order/catalog-service
        ├── settings.gradle
        ├── src/
        │   ├── main/
        │   │   ├── java/com/example/ecommerce/inventory/
        │   │   │   ├── InventoryServiceApplication.java
        │   │   │   ├── api/
        │   │   │   │   ├── AdjustStockRequest.java
        │   │   │   │   ├── CreateReservationRequest.java
        │   │   │   │   ├── InventoryController.java
        │   │   │   │   ├── ProblemDetailsExceptionHandler.java
        │   │   │   │   ├── ReservationLineResponse.java
        │   │   │   │   ├── ReservationResponse.java
        │   │   │   │   └── StockLevelResponse.java
        │   │   │   ├── config/
        │   │   │   │   └── ClockConfig.java
        │   │   │   ├── domain/
        │   │   │   │   ├── IdempotencyConflictException.java
        │   │   │   │   ├── InsufficientStockException.java
        │   │   │   │   ├── Reservation.java
        │   │   │   │   ├── ReservationLine.java
        │   │   │   │   ├── ReservationNotFoundException.java
        │   │   │   │   ├── ReservationStateConflictException.java
        │   │   │   │   ├── ReservationStatus.java
        │   │   │   │   ├── StockAdjustment.java
        │   │   │   │   ├── StockItem.java
        │   │   │   │   └── StockItemNotFoundException.java
        │   │   │   ├── outbox/
        │   │   │   │   ├── InventoryEventFactory.java
        │   │   │   │   └── OutboxEvent.java
        │   │   │   ├── repository/
        │   │   │   │   ├── InventoryRepository.java
        │   │   │   │   └── JdbcInventoryRepository.java
        │   │   │   ├── service/
        │   │   │   │   └── InventoryService.java
        │   │   │   └── web/
        │   │   │       ├── CorrelationIdFilter.java
        │   │   │       └── PlatformHealthController.java
        │   │   └── resources/
        │   │       ├── application-local.yml
        │   │       ├── application.yml
        │   │       └── db/migration/V1__create_inventory_schema.sql
        │   └── test/
        │       └── java/com/example/ecommerce/inventory/
        │           ├── InventoryServiceIntegrationTests.java
        │           └── ReservationStatusTest.java
        ├── gradle.lockfile                       # generated by --write-locks
        └── settings-gradle.lockfile              # generated by --write-locks
```

### 🧒 "The warehouse tour" — each package and why it exists

 **`api/`** — **"the warehouse counter and the forms."** `InventoryController` handles the HTTP endpoints. `AdjustStockRequest` and `CreateReservationRequest` are the forms. `StockLevelResponse`, `ReservationResponse`, `ReservationLineResponse` are the answers. `ProblemDetailsExceptionHandler` writes the polite error slips.

 **`config/`** — **"the settings."** `ClockConfig` gives the warehouse a clock (injectable for tests).

 **`domain/`** — **"the warehouse's brain."** `StockItem` (the stock card), `Reservation` (the held sticker), `ReservationLine` (one item on the sticker), `ReservationStatus` (the traffic light), `StockAdjustment` (the admin log entry), plus **5 exception types** (`IdempotencyConflictException`, `InsufficientStockException`, `ReservationNotFoundException`, `ReservationStateConflictException`, `StockItemNotFoundException`). **This is where the business rules live** — pure logic, no database, no HTTP.

 **`outbox/`** — **"the carbon-copy machine."** `InventoryEventFactory` builds three event types: `inventory.stock.reserved.v1` (one per line), `inventory.stock.released.v1` (one per line with reason), `inventory.stock.adjusted.v1` (one per adjustment). `OutboxEvent` is the **record** that gets inserted into the outbox table.

 **`repository/`** — **"the librarian."** `InventoryRepository` is the **interface** (the "what"). `JdbcInventoryRepository` is the **implementation** (the "how") using `JdbcTemplate`. **This is where `FOR UPDATE` locks live.**

 **`service/`** — **"the warehouse manager."** `InventoryService` orchestrates everything: validate → compute hash → check idempotency → lock rows **in sorted SKU order** → check available stock → update → insert outbox → return. **This is where the Oversell Dragon is slain.** Every method is `@Transactional`.

 **`web/`** — **"the doorbell and the parcel tagger."** Same as order-service: `CorrelationIdFilter`, `PlatformHealthController` (ready checks DB with `SELECT 1`).

 **`resources/db/migration/`** — **"the librarian's first sheet."** `V1__create_inventory_schema.sql` builds 5 tables + constraints + indexes.

 **🧠 Forever memory hook:** *"api = counter. domain = brain. outbox = carbon-copy. repository = librarian (with locks!). service = manager (slays the dragon!). web = doorbell. config = settings. migration = librarian's sheet."* Eight rooms. Say them left to right.

---

# 1. Verify the Shared Version Catalog — 📦 Check the Family Parts List

Full path: `$APP_ROOT/gradle/libs.versions.toml`

If `order-service` was applied, this should already match. If not, replace with this complete content (no inventory-specific dependencies beyond these are required):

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
`build-logic/`, `config/checkstyle/checkstyle.xml` and the service `gradlew` wrapper scripts do **not** need code changes; copy the wrapper files from `order-service` or `catalog-service`.

### 🧒 What is this file? (Analogy)

 **"The family's parts list — unchanged from guide 02."**

 The order-service (guide 02) already added: **PostgreSQL driver**, **Flyway starter + core + PG brain**, **Validation**, **Testcontainers BOM + PG box**. Inventory needs **exactly the same parts** — no new ones. So if you applied guide 02, **you don't touch this file at all**. Just **verify** it looks like this.

### 🧒 Line-by-line explanation (the 7 version entries)

| Line | What it means | Kid explanation |
|---|---|---|
| `java = "21"` | Java version. | "Java 21." |
| `springBoot = "4.2.0"` | Spring Boot version. | "Spring Boot 4.2.0." |
| `checkstyle = "14.5.0"` | Checkstyle version. | "The inspector's version." |
| `jacoco = "0.8.16"` | JaCoCo version. | "The coverage measurer's version." |
| `postgresql = "42.7.15"` | PostgreSQL JDBC driver version. | "The PostgreSQL driver version — same as order-service." |
| `flyway = "13.14.0"` | Flyway version. | "The librarian's version — same as order-service." |
| `testcontainers = "2.0.5"` | Testcontainers version. | "The magic box's version — same as order-service." |

 **🧠 Forever memory hook:** *"Same parts list as order-service. Seven versions. No new entries."*

 **🎯 Why "verify unchanged" instead of "update"?** Because **reusing the same version catalog** is the **whole point of the family parts list** (guide 01). Inventory needs the same PostgreSQL, Flyway, Validation, Testcontainers versions as order-service — so the parts list **already has them**. No new entries, no new versions, no drift.

---

# 2. Inventory-Service Build and Runtime Files

---

## 📄 File: `services/inventory-service/settings.gradle`

Full path: `$APP_ROOT/services/inventory-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'inventory-service'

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

 **"The warehouse's cover page — same recipe as order-service's, just a different name."**

 Compare with `order-service/settings.gradle` (guide 02): the **only** change is `rootProject.name = 'inventory-service'`. Everything else is **identical** — plugins, `includeBuild('../../build-logic')`, and the `libs` version catalog.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `pluginManagement { ... }` | Where to find Gradle plugins. | "Where do we shop for plugins?" |
| `rootProject.name = 'inventory-service'` | This shop's name. | "My name is `inventory-service`." (The **only** difference from order-service!) |
| `includeBuild('../../build-logic')` | Link the shared rulebook. | "Link the family rulebook." |
| `dependencyResolutionManagement { versionCatalogs { create('libs') { ... } } }` | Load the shared parts list. | "Load the family parts list as `libs`." |

 **🧠 Forever memory hook:** *"Same cover page, one word different."* If you've seen `order-service/settings.gradle`, this is the same file with a different `rootProject.name`.

 **⚠️ Critical warning:** **Never leave this file empty.** An empty `settings.gradle` hides the entire `libs` catalog and `build-logic`, causing the "libs is not a valid version catalog" error from guides 01 and 02.

---

## 📄 File: `services/inventory-service/build.gradle`

Full path: `$APP_ROOT/services/inventory-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Inventory bounded context service'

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

 **"The warehouse's to-do card — same shape as order-service's, just a different `description`."**

 - Applies the same three plugins: the Java rulebook, the Spring Boot plugin, the Spring Boot rulebook.
 - Adds **five** runtime dependencies: validation, Flyway starter, PostgreSQL driver, Flyway core, Flyway PostgreSQL. **Same as order-service.**
 - Adds **two** test dependencies: Testcontainers BOM + Testcontainers PostgreSQL. **Same as order-service.**

### 🧒 Line-by-line explanation (differences from guide 02)

| Line | What it means | Kid explanation |
|---|---|---|
| `description = 'Inventory bounded context service'` | Description. | "I am the warehouse." (The **only** difference from order-service!) |
| Everything else | **Identical** to order-service's `build.gradle`. | "Same plugins, same dependencies, same test deps." |

 **🧠 Forever memory hook:** *"Same to-do card, one word different: `description`."* Inventory reuses **every dependency** from order-service. **This is intentional** — it proves the family recipe works.

 **⚠️ The Lesson 1 reminder:** `spring-boot-starter-flyway` is **required** (guide 02 Lesson 1). Without it, Flyway doesn't run, tables never get created, and tests fail with `relation "stock_items" does not exist`.

---

## 📄 File: `services/inventory-service/gradle/wrapper/gradle-wrapper.properties`

Full path: `$APP_ROOT/services/inventory-service/gradle/wrapper/gradle-wrapper.properties`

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

 **"The warehouse's golden key instruction card — identical to order-service's and catalog-service's."**

 Same Gradle 9.9.4, same SHA-256 fingerprint `b2e948...`. Why identical? Because **all three shops use the same Gradle** (the family promise). If any shop used a different version, the shared rulebook couldn't be shared.

 **🧠 Forever memory hook:** *"Same golden key, same fingerprint, three shops."*

---

## 📄 File: `services/inventory-service/Dockerfile`

Full path: `$APP_ROOT/services/inventory-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/inventory-service/Dockerfile -t ecom-inventory-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/inventory-service services/inventory-service
RUN chmod +x services/inventory-service/gradlew \
    && cd services/inventory-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/inventory-service/build/libs/inventory-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

### 🧒 What is this file? (Analogy)

 **"The warehouse's shipping box recipe — same as order-service's, only the copied folder is `inventory-service`."**

 Two stages:
 1. **Build** — start with a big JDK, copy the parts, run `bootJar`, get `inventory-service.jar`.
 2. **Run** — start with a small JRE, create user 10001, copy the jar from stage 1, become user 10001, expose 8080, start the jar.

### 🧒 Line-by-line explanation (differences from guide 02)

| Line | What it means | Kid explanation |
|---|---|---|
| `COPY services/inventory-service services/inventory-service` | Copy the **inventory-service** folder. | "Copy the warehouse, not the kitchen." |
| `COPY --from=build .../inventory-service/build/libs/inventory-service.jar ...` | Copy the inventory-service jar. | "Bring in the warehouse's jar." |

Everything else is **byte-identical to order-service's Dockerfile**. The build context is still the **repository root**, so the `-f` flag is required.

 **🧠 Forever memory hook:** *"Same box recipe, different folder."* The `inventory-service/Dockerfile` differs from `order-service/Dockerfile` only in **three lines**: the `COPY` of the service folder, the jar path, and the image name in the comment.

 **⚠️ Note from original:** `eclipse-temurin:21-jdk` / `eclipse-temurin:21-jre` tags are not digest-pinned. Verify and pin digests before treating Docker build as course evidence.

---

## 📄 File: `services/inventory-service/README.md`

Full path: `$APP_ROOT/services/inventory-service/README.md`


# inventory-service — Inventory bounded context

First bounded implementation slice for Inventory:

- `GET /v1/inventory/{sku}` — stock levels (`onHand`, `reserved`, `available`)
- `POST /v1/inventory/reservations` — create HELD reservation with `Idempotency-Key`
- `POST /v1/inventory/reservations/{reservationId}/commit` — HELD → COMMITTED
- `DELETE /v1/inventory/reservations/{reservationId}?reason=...` — HELD → RELEASED, idempotent
- `POST /v1/inventory/adjustments` — admin stock adjustment with `Idempotency-Key`
- PostgreSQL persistence via Flyway, transactional outbox rows for reserved/released/adjusted events
- RFC 9457 Problem Details with correlation ID, `/health/live`, DB-backed `/health/ready`

Out of scope for this slice: OAuth2/JWT security, automatic reservation expiry scheduler, outbox
Kafka relay, synchronous order-service callers, list/pagination, Docker image digest pinning and
cloud deployment.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-inventory-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=inventory \
  -e POSTGRES_USER=inventory \
  -e POSTGRES_PASSWORD=inventory \
  postgres:18.7
```

Start PostgreSQL 18.7, then:

```bash
cd services/inventory-service
DB_URL=jdbc:postgresql://localhost:5432/inventory \
DB_USERNAME=inventory \
DB_PASSWORD=inventory \
./gradlew --no-daemon bootRun
```

Add stock first:

```bash
curl -i -X POST http://localhost:8080/v1/inventory/adjustments \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-adjust-001' \
  -H 'X-Correlation-Id: local-inventory-1' \
  -d '{"sku":"SKU-001","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}'

curl -i -X POST http://localhost:8080/v1/inventory/reservations \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-res-001' \
  -H 'X-Correlation-Id: local-inventory-2' \
  -d '{"orderId":"ord_demo_001","lines":[{"sku":"SKU-001","quantity":2}]}'
```


### 🧒 What is this file? (Analogy)

 **"The warehouse's welcome mat."**

 Tells a visitor:
 1. **What the warehouse does** (5 endpoints + stock + outbox + errors + health).
 2. **What it does NOT do yet** (the "Out of scope" line — **honest**).
 3. **How to start a local PostgreSQL** (`docker run` for `postgres:18.7`).
 4. **How to run the warehouse** with explicit `DB_URL`/`DB_USERNAME`/`DB_PASSWORD` (matching the local Postgres).
 5. **A ready-made curl sequence**: first **adjust stock** (add 10), then **reserve** (2 units).

### 🧒 Section-by-section explanation

| Section | What it covers | Kid explanation |
|---|---|---|
| **Intro** | What this is. | "This is the first warehouse slice." |
| **Bullet list** | The 5 endpoints + storage + outbox + errors + health. | "Here's what it can do." |
| **Out of scope** | What's deferred (JWT, expiry worker, Kafka relay, etc.). | "Here's what it **cannot** do yet — honest list." |
| **Local PostgreSQL** | `docker run` for `postgres:18.7` with db/user/password = `inventory`. | "The one-liner to start your local database." |
| **Run** | `./gradlew bootRun` **with `DB_URL` env vars**. | "How to open the warehouse, pointed at your local DB." |
| **Add stock first** | `curl` to adjust + `curl` to reserve. | "Here's a ready-made request — add 10 to SKU-001 first, then reserve 2." |

 **🧠 Forever memory hook:** *"Welcome mat says: what it does, what it doesn't, how to start DB, how to run, how to add stock, how to reserve."* Six things.

 **🎯 Why "Add stock first"?** Because **you can't reserve stock that doesn't exist** — the adjustment creates the stock item if it's absent. The README's example order (**adjust → reserve**) is the **correct** first-use flow.

---

## 📄 File: `services/inventory-service/src/main/resources/application.yml`

Full path: `$APP_ROOT/services/inventory-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: inventory-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/inventory}
    username: ${DB_USERNAME:inventory}
    password: ${DB_PASSWORD:inventory}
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
    name: inventory-service
    description: Inventory bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  inventory:
    reservation-ttl: PT15M
```

### 🧒 What is this file? (Analogy)

 **"The warehouse's settings board — same shape as order-service's, plus one new 'reservation-ttl' line."**

 Everything from order-service's `application.yml` is preserved (**only the DB default changes** from `orders` to `inventory`). **New**:
 - `ecommerce.inventory.reservation-ttl: PT15M` — **how long a HELD sticker lasts.** `PT15M` = ISO-8601 for "15 minutes." `InventoryService` reads this via `@Value("${ecommerce.inventory.reservation-ttl:PT15M}")`.

### 🧒 The new line — explained like a 5-year-old

| Line | What it means | Kid explanation |
|---|---|---|
| `ecommerce.inventory.reservation-ttl: PT15M` | Default reservation TTL. | "A HELD sticker lasts 15 minutes. **PT15M** is the ISO-8601 way of saying '15 minutes' (P = period, T = time, 15M = 15 minutes)." |

### 🧒 The changed DB default (from order-service)

| Line | What it means | Kid explanation |
|---|---|---|
| `url: ${DB_URL:jdbc:postgresql://localhost:5432/inventory}` | Default DB URL. | "Database is called `inventory` (was `orders` in guide 02)." |
| `username: ${DB_USERNAME:inventory}` | Default DB user. | "User is `inventory`." |
| `password: ${DB_PASSWORD:inventory}` | Default DB password. | "Password is `inventory`." |

 **🧠 Forever memory hook:** *"Same settings board, DB renamed to `inventory`, plus one TTL line: PT15M."*

 **🎯 Why `PT15M` (ISO-8601) and not `15m` or `900s`?** Because Spring Boot's `Duration` parsing **understands ISO-8601 natively** — `PT15M`, `PT1H`, `P1D` all work. It's **standard** across Java, and it's **unambiguous** (no "is 15m seconds or minutes?" confusion).

---

## 📄 File: `services/inventory-service/src/main/resources/application-local.yml`

Full path: `$APP_ROOT/services/inventory-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

### 🧒 What is this file? (Analogy)

 **"The warehouse's 'local mode' settings — identical to order-service's and catalog-service's."**

 Same content: root at INFO, our package at DEBUG. Why identical? Because the family promises consistency across all three shops.

 **🧠 Forever memory hook:** *"Local profile: quiet everywhere, loud in our package."*

---

## 📄 File: `services/inventory-service/src/main/resources/db/migration/V1__create_inventory_schema.sql`

Full path: `$APP_ROOT/services/inventory-service/src/main/resources/db/migration/V1__create_inventory_schema.sql`

```sql
CREATE TABLE stock_items (
    sku VARCHAR(128) PRIMARY KEY,
    on_hand_quantity INTEGER NOT NULL CHECK (on_hand_quantity >= 0),
    reserved_quantity INTEGER NOT NULL DEFAULT 0 CHECK (reserved_quantity >= 0),
    version BIGINT NOT NULL DEFAULT 0,
    updated_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT ck_stock_reserved_le_on_hand CHECK (reserved_quantity <= on_hand_quantity)
);

CREATE TABLE reservations (
    id VARCHAR(64) PRIMARY KEY,
    order_id VARCHAR(128) NOT NULL,
    status VARCHAR(32) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    expires_at TIMESTAMPTZ NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT uq_reservations_order_idem UNIQUE (order_id, idempotency_key),
    CONSTRAINT ck_reservations_status CHECK (status IN ('HELD', 'COMMITTED', 'RELEASED'))
);

CREATE TABLE reservation_lines (
    id BIGSERIAL PRIMARY KEY,
    reservation_id VARCHAR(64) NOT NULL REFERENCES reservations (id) ON DELETE CASCADE,
    sku VARCHAR(128) NOT NULL REFERENCES stock_items (sku),
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    created_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT uq_reservation_lines_res_sku UNIQUE (reservation_id, sku)
);

CREATE INDEX idx_reservation_lines_reservation_id ON reservation_lines (reservation_id);
CREATE INDEX idx_reservations_status_expires ON reservations (status, expires_at);
CREATE INDEX idx_reservations_order_id ON reservations (order_id);

CREATE TABLE stock_adjustments (
    id UUID PRIMARY KEY,
    sku VARCHAR(128) NOT NULL REFERENCES stock_items (sku),
    delta INTEGER NOT NULL CHECK (delta <> 0),
    reason VARCHAR(64) NOT NULL,
    actor_ref VARCHAR(128) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL UNIQUE,
    request_hash VARCHAR(64) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL
);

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

 **"The librarian's first sheet — five tables, three safety constraints, four indexes."**

 This file builds **five tables** the moment the app first starts (Flyway runs it **once**, then records "V1 done" in `flyway_schema_history`):

 1. **`stock_items`** — the stock card, one row per SKU.
 2. **`reservations`** — the HELD stickers, one row per reservation.
 3. **`reservation_lines`** — the items on each sticker.
 4. **`stock_adjustments`** — the admin log (audit trail of stock changes).
 5. **`outbox`** — the carbon-copy out-tray.

 Plus **4 indexes** to make queries fast.

### 🧒 Table 1: `stock_items` — the stock card, column by column

| Column | Type | What it stores | Kid explanation |
|---|---|---|---|
| `sku` | `VARCHAR(128) PRIMARY KEY` | The product SKU. | "Which product (the shelf label)." |
| `on_hand_quantity` | `INTEGER NOT NULL CHECK (on_hand_quantity >= 0)` | Physical boxes on shelf. | "How many boxes physically here. **Can't be negative.**" |
| `reserved_quantity` | `INTEGER NOT NULL DEFAULT 0 CHECK (reserved_quantity >= 0)` | Promised boxes. | "How many are promised to customers. **Can't be negative.**" |
| `version` | `BIGINT NOT NULL DEFAULT 0` | Optimistic lock counter. | "A counter that goes up every change. Catches concurrent writes." |
| `updated_at` | `TIMESTAMPTZ NOT NULL` | When last changed. | "When the card was last updated." |

### 🧒 The ONE critical CHECK constraint (`ck_stock_reserved_le_on_hand`)

```sql
CONSTRAINT ck_stock_reserved_le_on_hand CHECK (reserved_quantity <= on_hand_quantity)
```
 **🧒 Kid explanation:** "**The Oversell Dragon's worst enemy.** This one line in the database says: 'You can **never** promise more boxes than you have.' Even if the code has a bug, even if two threads race, **PostgreSQL itself refuses to allow `reserved > on_hand`.** The database is the last line of defense."

### 🧒 Table 2: `reservations` — the HELD stickers, column by column

| Column | Type | What it stores | Kid explanation |
|---|---|---|---|
| `id` | `VARCHAR(64) PRIMARY KEY` | Reservation ID (`res_...`). | "The sticker's own name." |
| `order_id` | `VARCHAR(128) NOT NULL` | Which order this is for. | "Which customer order this belongs to." |
| `status` | `VARCHAR(32) NOT NULL` | `HELD`, `COMMITTED`, or `RELEASED`. | "Traffic light colour." |
| `idempotency_key` | `VARCHAR(128) NOT NULL` | The receipt number. | "The receipt number for this reservation." |
| `request_hash` | `VARCHAR(64) NOT NULL` | SHA-256 of the request. | "A fingerprint of the request — proves same retry vs different body." |
| `correlation_id` | `VARCHAR(128) NOT NULL` | The `X-Correlation-Id` from the reserve request. | "The request's tag — for tracing." |
| `expires_at` | `TIMESTAMPTZ NOT NULL` | When the HELD sticker expires. | "The deadline on the sticky note. **Nobody enforces it yet** — that's the future expiry worker." |
| `created_at` | `TIMESTAMPTZ NOT NULL` | When created. | "When placed." |
| `updated_at` | `TIMESTAMPTZ NOT NULL` | When last changed. | "When last touched." |
| `version` | `BIGINT NOT NULL DEFAULT 0` | Optimistic lock. | "Version counter." |

### 🧒 The two key constraints

| Constraint | What it enforces | Kid explanation |
|---|---|---|
| `uq_reservations_order_idem UNIQUE (order_id, idempotency_key)` | One reservation per **(order, receipt number)**. | "Same order + same receipt = same reservation. **No duplicate holds.**" |
| `ck_reservations_status CHECK (status IN ('HELD', 'COMMITTED', 'RELEASED'))` | Status must be one of the three. | "The traffic light only has three colours." |

### 🧒 Table 3: `reservation_lines` — the items on each sticker

| Column | Type | What it stores | Kid explanation |
|---|---|---|---|
| `id` | `BIGSERIAL PRIMARY KEY` | Row ID. | "A number just for this line." |
| `reservation_id` | `VARCHAR(64) NOT NULL REFERENCES reservations(id) ON DELETE CASCADE` | Which reservation. | "Which sticker." |
| `sku` | `VARCHAR(128) NOT NULL REFERENCES stock_items(sku)` | Which product. | "Which product (must exist in `stock_items`)." |
| `quantity` | `INTEGER NOT NULL CHECK (quantity > 0)` | How many. | "How many." |
| `created_at` | `TIMESTAMPTZ NOT NULL` | When added. | "When added." |

Plus `UNIQUE (reservation_id, sku)` — one line per SKU per reservation.

### 🧒 Table 4: `stock_adjustments` — the admin log

| Column | Type | What it stores | Kid explanation |
|---|---|---|---|
| `id` | `UUID PRIMARY KEY` | Adjustment ID. | "The adjustment's own ID." |
| `sku` | `VARCHAR(128) NOT NULL REFERENCES stock_items(sku)` | Which product. | "Which product was adjusted." |
| `delta` | `INTEGER NOT NULL CHECK (delta <> 0)` | Change amount (positive or negative). | "How much changed (+20 or -3). **Cannot be zero.**" |
| `reason` | `VARCHAR(64) NOT NULL` | `INITIAL_STOCK`, `DAMAGE`, `RETURN`, etc. | "Why changed." |
| `actor_ref` | `VARCHAR(128) NOT NULL` | Who did the adjustment. | "Who adjusted." |
| `idempotency_key` | `VARCHAR(128) NOT NULL UNIQUE` | Receipt number. | "Receipt number for this adjustment." |
| `request_hash` | `VARCHAR(64) NOT NULL` | SHA-256 of request. | "Fingerprint." |
| `correlation_id` | `VARCHAR(128) NOT NULL` | Request tag. | "Tag." |
| `created_at` | `TIMESTAMPTZ NOT NULL` | When. | "When." |

### 🧒 Table 5: `outbox` — the carbon-copy out-tray

Same shape as order-service's `outbox` table (guide 02). **10 columns**: `id`, `event_id`, `event_type`, `aggregate_id`, `payload` (JSONB), `headers` (JSONB), `created_at`, `published_at` (NULL = still in tray), `attempts`, `last_error`.

### 🧒 The four indexes

| Index | Purpose | Kid explanation |
|---|---|---|
| `idx_reservation_lines_reservation_id` | Fast lookup of lines by reservation. | "Fast phone-book: 'give me all items on this sticker.'" |
| `idx_reservations_status_expires` | **Fast lookup of HELD reservations by expiry.** | "Fast lookup for the **future expiry worker** — 'give me HELD stickers about to expire.' This index is **ready** for the worker that isn't built yet." |
| `idx_reservations_order_id` | Fast lookup by order. | "Fast 'show me reservations for this order.'" |
| `idx_outbox_unpublished` | Partial index for unpublished outbox rows. | "Fast 'show me notes still in the out-tray.'" |

 **🧠 Forever memory hook:** *"5 tables: stock_items, reservations, reservation_lines, stock_adjustments, outbox. 3 safety constraints: reserved ≤ on_hand, status whitelist, unique key. 4 indexes: lines-by-reservation, reserved-by-expiry, reservations-by-order, unpublished-outbox."*

 **🎯 Why `ON DELETE CASCADE` on `reservation_lines.reservation_id`?** Because if a reservation is deleted (admin cleanup, tests), all its lines go with it. **No orphan lines.** The FK to `stock_items(sku)` ensures **you can't reserve a SKU that doesn't exist**.

 **🎯 Why `idx_reservations_status_expires`?** Because the **future expiry worker** will constantly ask: `SELECT * FROM reservations WHERE status = 'HELD' AND expires_at < now()`. This **covering index** makes that query instant, and it's **already designed in** so the future worker doesn't require a schema migration. **Forward-looking design.**

---

# 3. Main Java Source Files

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/InventoryServiceApplication.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/InventoryServiceApplication.java`

```java
package com.example.ecommerce.inventory;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class InventoryServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(InventoryServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The warehouse's front door — identical to order-service's `OrderServiceApplication` with just the class name and package changed."**

### 🧒 Line-by-line explanation

Same as guide 02. The **only** change: class is `InventoryServiceApplication` and package is `...inventory`.

 **🧠 Forever memory hook:** *"Front door = `@SpringBootApplication` + `SpringApplication.run(...)`."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/AdjustStockRequest.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/AdjustStockRequest.java`

```java
package com.example.ecommerce.inventory.api;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

public record AdjustStockRequest(
        @NotBlank @Size(max = 128) String sku,
        @NotNull @Min(-1_000_000) @Max(1_000_000) Integer delta,
        @NotBlank @Size(max = 64) String reason,
        @NotBlank @Size(max = 128) String actorRef) {
}
```

### 🧒 What is this file? (Analogy)

 **"The admin adjustment form."**

 Admin fills out four fields: **sku** (which product), **delta** (how much change), **reason** (why), **actorRef** (who). Every field has a rule:
 - `sku`: not blank, max 128.
 - `delta`: not null, between -1,000,000 and +1,000,000 (negative allowed!).
 - `reason`: not blank, max 64.
 - `actorRef`: not blank, max 128.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@NotBlank @Size(max = 128) String sku` | SKU not blank, max 128. | "Which product — not empty." |
| `@NotNull @Min(-1_000_000) @Max(1_000_000) Integer delta` | Delta between -1M and +1M. | "How much change — **negative allowed** for damage, positive for arrivals, capped at ±1M." |
| `@NotBlank @Size(max = 64) String reason` | Reason not blank, max 64. | "Why — not empty." |
| `@NotBlank @Size(max = 128) String actorRef` | Actor not blank, max 128. | "Who — not empty." |

 **🧠 Forever memory hook:** *"Adjust = 4 fields: sku, delta, reason, actorRef."*

 **🎯 Why allow negative `delta`?** Because **damage, audits, and corrections go negative**. But **`reason` is required** so there's an **audit trail** — you can't silently reduce stock without a why. And `@Min(-1_000_000)` prevents catastrophic typos (like `-9999999999`).

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/CreateReservationRequest.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/CreateReservationRequest.java`

```java
package com.example.ecommerce.inventory.api;

import jakarta.validation.Valid;
import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotEmpty;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;

import java.util.List;

public record CreateReservationRequest(
        @NotBlank @Size(max = 128) String orderId,
        @NotEmpty @Size(max = 100) List<@Valid ReservationLineRequest> lines) {

    public record ReservationLineRequest(
            @NotBlank @Size(max = 128) String sku,
            @NotNull @Min(1) @Max(100_000) Integer quantity) {
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The reserve form — same shape as order-service's `CreateOrderRequest`, but simpler (no prices!)."**

 - **orderId** (which order this is for) — not blank, max 128.
 - **lines** — at least 1, at most 100.
 - Each line: **sku** (not blank max 128) + **quantity** (1..100,000).

 **No prices.** Inventory doesn't care about money — that's order-service's job.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@NotBlank @Size(max = 128) String orderId` | Which order. | "Which customer order is this for?" |
| `@NotEmpty @Size(max = 100) List<@Valid ReservationLineRequest> lines` | 1..100 lines, validate each. | "At least 1 item, at most 100." |
| `@NotBlank @Size(max = 128) String sku` | SKU not blank. | "Which product." |
| `@NotNull @Min(1) @Max(100_000) Integer quantity` | Quantity 1..100000. | "How many — at least 1, at most 100,000." |

 **🧠 Forever memory hook:** *"Reserve = 2 fields: orderId, lines. Line = 2 fields: sku, quantity. **No prices.**"*

 **🎯 Why no prices?** Because **inventory has no money in it.** The warehouse cares about **quantity** — price is a separate concern in order-service. **Separation of concerns** (single responsibility).

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/InventoryController.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/InventoryController.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.service.InventoryService;
import jakarta.validation.Valid;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/v1/inventory")
public class InventoryController {
    private final InventoryService inventoryService;

    public InventoryController(InventoryService inventoryService) {
        this.inventoryService = inventoryService;
    }

    @GetMapping("/{sku}")
    public StockLevelResponse getStock(@PathVariable("sku") String sku) {
        return StockLevelResponse.from(inventoryService.getStock(sku));
    }

    @PostMapping("/reservations")
    @ResponseStatus(HttpStatus.CREATED)
    public ReservationResponse reserve(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody CreateReservationRequest request) {
        Reservation reservation = inventoryService.reserve(idempotencyKey, request);
        return ReservationResponse.from(reservation);
    }

    @PostMapping("/reservations/{reservationId}/commit")
    public ReservationResponse commit(
            @PathVariable("reservationId") String reservationId,
            @RequestHeader("Idempotency-Key") String idempotencyKey) {
        return ReservationResponse.from(inventoryService.commit(reservationId, idempotencyKey));
    }

    @DeleteMapping("/reservations/{reservationId}")
    public ReservationResponse release(
            @PathVariable("reservationId") String reservationId,
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @RequestParam(value = "reason", defaultValue = "RELEASED") String reason) {
        return ReservationResponse.from(inventoryService.release(reservationId, idempotencyKey, reason));
    }

    @PostMapping("/adjustments")
    public StockLevelResponse adjust(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody AdjustStockRequest request) {
        StockItem item = inventoryService.adjust(idempotencyKey, request);
        return StockLevelResponse.from(item);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The warehouse counter with five doors."**

 - **Door 1 — `GET /v1/inventory/{sku}`** — "Show me the stock card." Returns 200 with `StockLevelResponse`.
 - **Door 2 — `POST /v1/inventory/reservations`** — "Place a HELD sticker." Needs `Idempotency-Key` header, JSON body. Returns **201 CREATED** with `ReservationResponse`.
 - **Door 3 — `POST /v1/inventory/reservations/{reservationId}/commit`** — "Payment succeeded, keep the items!" Needs `Idempotency-Key`. Returns 200 with `ReservationResponse` (now `COMMITTED`).
 - **Door 4 — `DELETE /v1/inventory/reservations/{reservationId}?reason=...`** — "Customer changed their mind, give items back!" Needs `Idempotency-Key` and optional `reason` query param (default `RELEASED`). Returns 200 with `ReservationResponse` (now `RELEASED`).
 - **Door 5 — `POST /v1/inventory/adjustments`** — "Admin adjusts stock." Needs `Idempotency-Key` header, JSON body. Returns 200 with `StockLevelResponse`.

 **The counter does not contain business logic** — it just translates HTTP to Java and hands off to `InventoryService`.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@RestController` | "Return JSON." | "I'm a JSON counter." |
| `@RequestMapping("/v1/inventory")` | Base path. | "My address starts at `/v1/inventory`." |
| `private final InventoryService inventoryService;` | Dependency. | "I need the warehouse manager." |
| `public InventoryController(InventoryService inventoryService)` | Constructor injection. | "Spring, please give me a warehouse manager." |
| `@GetMapping("/{sku}")` | Handle GET `/v1/inventory/X`. | "Show me stock for X." |
| `@PathVariable("sku") String sku` | Extract `X` from path. | "Grab X." |
| `inventoryService.getStock(sku)` | Delegate. | "Ask the warehouse manager." |
| `StockLevelResponse.from(...)` | Convert domain to response DTO. | "Wrap the answer." |
| `@PostMapping("/reservations")` | Handle POST to `/v1/inventory/reservations`. | "Place a HELD sticker." |
| `@ResponseStatus(HttpStatus.CREATED)` | Return 201. | "Say 'created.'" |
| `@RequestHeader("Idempotency-Key") String idempotencyKey` | Read the receipt number. | "Read the receipt number from the header." |
| `@Valid @RequestBody CreateReservationRequest request` | Parse and validate the body. | "Read and validate the form." |
| `inventoryService.reserve(idempotencyKey, request)` | Delegate. | "Hand it to the warehouse manager." |
| `@PostMapping("/reservations/{reservationId}/commit")` | Handle POST to `/v1/inventory/reservations/X/commit`. | "Commit the reservation." |
| `@PathVariable("reservationId") String reservationId` | Extract X. | "Grab the reservation name." |
| `@RequestHeader("Idempotency-Key") String idempotencyKey` | Read receipt number. | "Read the receipt number." |
| `inventoryService.commit(reservationId, idempotencyKey)` | Delegate. | "Ask the warehouse manager to commit." |
| `@DeleteMapping("/reservations/{reservationId}")` | Handle DELETE. | "Release the reservation." |
| `@RequestParam(value = "reason", defaultValue = "RELEASED") String reason` | Read optional reason (default `RELEASED`). | "Read the reason (default 'RELEASED')." |
| `inventoryService.release(reservationId, idempotencyKey, reason)` | Delegate. | "Ask the warehouse manager to release." |
| `@PostMapping("/adjustments")` | Handle POST to `/v1/inventory/adjustments`. | "Admin adjust." |
| `inventoryService.adjust(idempotencyKey, request)` | Delegate. | "Ask the warehouse manager to adjust." |

 **🧠 Forever memory hook:** *"Controller = translate HTTP ↔ Java. Service = business logic. **Never put business logic in the controller.**"*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ProblemDetailsExceptionHandler.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.IdempotencyConflictException;
import com.example.ecommerce.inventory.domain.InsufficientStockException;
import com.example.ecommerce.inventory.domain.ReservationNotFoundException;
import com.example.ecommerce.inventory.domain.ReservationStateConflictException;
import com.example.ecommerce.inventory.domain.StockItemNotFoundException;
import com.example.ecommerce.inventory.web.CorrelationIdFilter;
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
    @ExceptionHandler(StockItemNotFoundException.class)
    ProblemDetail handleStockNotFound(StockItemNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Stock item not found", "STOCK_ITEM_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(ReservationNotFoundException.class)
    ProblemDetail handleReservationNotFound(ReservationNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Reservation not found", "RESERVATION_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InsufficientStockException.class)
    ProblemDetail handleInsufficientStock(InsufficientStockException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Insufficient stock", "INSUFFICIENT_STOCK",
                ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
                ex.getMessage(), request);
    }

    @ExceptionHandler(ReservationStateConflictException.class)
    ProblemDetail handleStateConflict(ReservationStateConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Reservation state conflict", "RESERVATION_STATE_CONFLICT",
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

 **"The polite error slip writer — same shape as order-service's, plus two new exception types and one renamed."**

 Handles **8 exception types**:

 | Exception | HTTP status | Error code |
 |---|---|---|
 | `StockItemNotFoundException` | 404 | `STOCK_ITEM_NOT_FOUND` |
 | `ReservationNotFoundException` | 404 | `RESERVATION_NOT_FOUND` |
 | `InsufficientStockException` | 409 | `INSUFFICIENT_STOCK` |
 | `IdempotencyConflictException` | 409 | `IDEMPOTENCY_KEY_REUSED` |
 | `ReservationStateConflictException` | 409 | `RESERVATION_STATE_CONFLICT` |
 | `MethodArgumentNotValidException` | 400 | `VALIDATION_ERROR` (with `errors[]`) |
 | `MissingRequestHeaderException` | 400 | `MISSING_HEADER` |
 | `HttpMessageNotReadableException` | 400 | `INVALID_REQUEST_BODY` |
 | `IllegalArgumentException` | 400 | `INVALID_REQUEST` |

 **Every slip has the same shape:** `title`, `detail`, `instance`, `code`, `correlationId`.

### 🧒 Line-by-line explanation

Same shape as guide 02's `ProblemDetailsExceptionHandler`. **Differences:**

| New/Changed | What it means | Kid explanation |
|---|---|---|
| `StockItemNotFoundException` → `STOCK_ITEM_NOT_FOUND` (404) | Stock card missing. | "You asked for SKU-999, we don't have it." |
| `ReservationNotFoundException` → `RESERVATION_NOT_FOUND` (404) | Reservation missing. | "You asked for reservation res_xxx, we don't have it." |
| `InsufficientStockException` → `INSUFFICIENT_STOCK` (409) | Not enough available stock. | "**The Oversell Dragon's refusal.** You wanted 4, only 3 available." |
| `ReservationStateConflictException` → `RESERVATION_STATE_CONFLICT` (409) | Illegal traffic-light move. | "You tried to commit a RELEASED reservation. Not allowed." |

 **🧠 Forever memory hook:** *"9 handlers: 2 not-found, 3 conflicts, 4 bad-input."* Note: **3 conflicts** (insufficient stock, idempotency, state) — one more than order-service, because **oversell protection needs its own code**.

 **🎯 Why `INSUFFICIENT_STOCK` is 409 (Conflict) and not 400 (Bad Request)?** Because **the request was valid** — you asked for 4 items, the request format was fine. **But the current state** (`reserved=1, on_hand=1, available=0`) conflicts with your request. **409 is the right code for state conflicts.** 400 would suggest the request itself was malformed.

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationLineResponse.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationLineResponse.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.ReservationLine;

public record ReservationLineResponse(String sku, int quantity) {
    public static ReservationLineResponse from(ReservationLine line) {
        return new ReservationLineResponse(line.sku(), line.quantity());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The shape of a line in the reservation response."**

 `{"sku":"SKU-001","quantity":2}`. **Only 2 fields** — no prices (inventory has no money). The static `from(ReservationLine)` converts domain to response DTO.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public record ReservationLineResponse(String sku, int quantity)` | 2 fields. | "A line in the reservation response." |
| `public static ReservationLineResponse from(ReservationLine line)` | Static factory. | "Make a response line from a domain line." |
| `return new ReservationLineResponse(line.sku(), line.quantity())` | Copy 2 fields. | "Copy the 2 values." |

 **🧠 Forever memory hook:** *"Reservation line = 2 fields: sku, quantity. **No prices.**"*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationResponse.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/ReservationResponse.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.Reservation;

import java.time.Instant;
import java.util.List;

public record ReservationResponse(
        String reservationId,
        String orderId,
        String status,
        Instant expiresAt,
        Instant createdAt,
        Instant updatedAt,
        long version,
        List<ReservationLineResponse> lines) {

    public static ReservationResponse from(Reservation reservation) {
        return new ReservationResponse(
                reservation.id(),
                reservation.orderId(),
                reservation.status().name(),
                reservation.expiresAt(),
                reservation.createdAt(),
                reservation.updatedAt(),
                reservation.version(),
                reservation.lines().stream().map(ReservationLineResponse::from).toList());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The shape of the reservation response."**

 **8 fields**: `reservationId`, `orderId`, `status` (the traffic light), `expiresAt` (the deadline), `createdAt`, `updatedAt`, `version` (optimistic lock), `lines` (array). The `from(Reservation)` method converts a domain `Reservation` to this DTO.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `String reservationId` | Reservation ID (`res_...`). | "The sticker's name." |
| `String orderId` | Which order. | "Which order." |
| `String status` | `HELD`, `COMMITTED`, `RELEASED`. | "Traffic light colour." |
| `Instant expiresAt` | When the HELD sticker expires. | "The deadline." |
| `Instant createdAt` | When created. | "When created." |
| `Instant updatedAt` | When last changed. | "When last touched." |
| `long version` | Optimistic lock counter. | "Version counter." |
| `List<ReservationLineResponse> lines` | The items. | "The items on this sticker." |
| `reservation.status().name()` | Enum to string. | "Traffic light colour as text." |
| `reservation.lines().stream().map(ReservationLineResponse::from).toList()` | Map each line. | "Turn each domain line into a response line." |

 **🧠 Forever memory hook:** *"ReservationResponse = 8 fields. Two IDs, one status, three timestamps, one version, one lines array."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/StockLevelResponse.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/api/StockLevelResponse.java`

```java
package com.example.ecommerce.inventory.api;

import com.example.ecommerce.inventory.domain.StockItem;

import java.time.Instant;

public record StockLevelResponse(
        String sku,
        int onHandQuantity,
        int reservedQuantity,
        int availableQuantity,
        Instant updatedAt,
        long version) {

    public static StockLevelResponse from(StockItem item) {
        return new StockLevelResponse(
                item.sku(),
                item.onHandQuantity(),
                item.reservedQuantity(),
                item.availableQuantity(),
                item.updatedAt(),
                item.version());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The shape of the stock card response."**

 **6 fields**: `sku`, `onHandQuantity`, `reservedQuantity`, `availableQuantity`, `updatedAt`, `version`. `availableQuantity` is **computed** (on hand − reserved) — the caller doesn't need to subtract.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `String sku` | Product SKU. | "Which product." |
| `int onHandQuantity` | Physical boxes. | "How many boxes on shelf." |
| `int reservedQuantity` | Promised boxes. | "How many promised to customers." |
| `int availableQuantity` | Free to sell. | "How many still free (on_hand − reserved)." |
| `Instant updatedAt` | When last changed. | "When last touched." |
| `long version` | Optimistic lock. | "Version counter." |
| `StockLevelResponse.from(StockItem item)` | Static factory. | "Make a response from a domain stock card." |
| `item.availableQuantity()` | Computed getter. | "Call the StockItem's availableQuantity() method — it does the subtraction." |

 **🧠 Forever memory hook:** *"StockLevelResponse = 6 fields. 1 sku, 3 quantities, 1 timestamp, 1 version."*

 **🎯 Why include `availableQuantity` in the response when it's derivable?** Because **callers shouldn't have to remember the formula** (`on_hand − reserved`). Including it makes the API **self-documenting**. And if the formula ever changes (e.g., "also subtract damaged"), callers automatically get the new value.

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ClockConfig.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/config/ClockConfig.java`

```java
package com.example.ecommerce.inventory.config;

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

 **"The warehouse's clock — identical to order-service's."**

 A `Clock` bean that returns UTC time. `InventoryService` injects this and uses it for `createdAt`, `updatedAt`, and `expiresAt` (= now + TTL). Tests can swap the clock for a frozen one.

 **🧠 Forever memory hook:** *"Clock is a bean, not a static call."* UTC everywhere.

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/IdempotencyConflictException.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/IdempotencyConflictException.java`

```java
package com.example.ecommerce.inventory.domain;

public class IdempotencyConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public IdempotencyConflictException(String message) {
        super(message);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'same receipt number, different request' exception."**

 Thrown when the **same `Idempotency-Key`** is used twice with **different bodies**. → `409 IDEMPOTENCY_KEY_REUSED`.

 **🧠 Forever memory hook:** *"Same key, different body = 409 with `IDEMPOTENCY_KEY_REUSED`."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/InsufficientStockException.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/InsufficientStockException.java`

```java
package com.example.ecommerce.inventory.domain;

public class InsufficientStockException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InsufficientStockException(String sku, int requested, int available) {
        super("Insufficient stock for SKU " + sku + ": requested " + requested + ", available " + available);
    }

    public InsufficientStockException(String sku, int requested, int available, Throwable cause) {
        super("Insufficient stock for SKU " + sku + ": requested " + requested + ", available " + available, cause);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The Oversell Dragon's refusal — 'not enough stock!'"**

 Two constructors:
 - 3-arg: just say how much was requested and how much was available.
 - 4-arg: same, but with a `cause` (e.g., `ArithmeticException` from overflow).

 The message includes `sku`, `requested`, `available` — **so the error slip explains exactly why it failed**.

 **🧠 Forever memory hook:** *"Insufficient = 409 with `INSUFFICIENT_STOCK`. Message shows: SKU, requested, available."*

 **🎯 Why two constructors?** Because **overflow** (`Math.addExact` throwing `ArithmeticException`) should be wrapped as insufficient stock — but the **cause should be preserved** for debugging. The 4-arg constructor allows that.

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/Reservation.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/Reservation.java`

```java
package com.example.ecommerce.inventory.domain;

import java.time.Instant;
import java.util.List;

public record Reservation(
        String id,
        String orderId,
        ReservationStatus status,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        Instant expiresAt,
        Instant createdAt,
        Instant updatedAt,
        long version,
        List<ReservationLine> lines) {

    public Reservation {
        lines = List.copyOf(lines);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The HELD sticker — the warehouse's main data type for reservations."**

 **11 fields**: id, orderId, status (traffic light), idempotencyKey, requestHash, correlationId, expiresAt, createdAt, updatedAt, version, lines. The compact constructor freezes `lines` (immutable).

 **🧠 Forever memory hook:** *"Reservation = 11 fields. 3 IDs (res_id, order_id, correlation), status, 2 idem (key+hash), expires, 2 timestamps, version, lines."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationLine.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationLine.java`

```java
package com.example.ecommerce.inventory.domain;

public record ReservationLine(String sku, int quantity) {
    public ReservationLine {
        if (sku == null || sku.isBlank()) {
            throw new IllegalArgumentException("SKU must not be blank");
        }
        if (quantity < 1) {
            throw new IllegalArgumentException("Quantity must be at least 1");
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"One line on the sticker — with 2 built-in safety checks."**

 - SKU not blank.
 - Quantity ≥ 1.

 If either check fails → `IllegalArgumentException` → **400**.

 **🧠 Forever memory hook:** *"Line = 2 fields, 2 checks."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationNotFoundException.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationNotFoundException.java`

```java
package com.example.ecommerce.inventory.domain;

public class ReservationNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public ReservationNotFoundException(String reservationId) {
        super("Reservation not found: " + reservationId);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'no such reservation' exception."** Thrown when `commit` or `release` looks up a reservation that doesn't exist. → `404 RESERVATION_NOT_FOUND`.

 **🧠 Forever memory hook:** *"Reservation not found = 404."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStateConflictException.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStateConflictException.java`

```java
package com.example.ecommerce.inventory.domain;

public class ReservationStateConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public ReservationStateConflictException(String message) {
        super(message);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'you can't do that from this state' exception."** Thrown on illegal traffic-light move (e.g., release after commit). → `409 RESERVATION_STATE_CONFLICT`.

 **🧠 Forever memory hook:** *"Bad traffic-light jump = 409 with `RESERVATION_STATE_CONFLICT`."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStatus.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/ReservationStatus.java`

```java
package com.example.ecommerce.inventory.domain;

public enum ReservationStatus {
    HELD,
    COMMITTED,
    RELEASED;

    public boolean canCommit() {
        return this == HELD;
    }

    public boolean canRelease() {
        return this == HELD;
    }

    public boolean isTerminal() {
        return this == COMMITTED || this == RELEASED;
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The traffic light — 3 states and 2 legal moves."**

 | From | Allowed to |
 |---|---|
 | `HELD` | `COMMITTED` or `RELEASED` |
 | `COMMITTED` | *nothing* (terminal) |
 | `RELEASED` | *nothing* (terminal) |

 **`canCommit()`**: true only if `HELD`. **`canRelease()`**: true only if `HELD`. **`isTerminal()`**: true if `COMMITTED` or `RELEASED`.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public enum ReservationStatus` | Enum with 3 values. | "The traffic light has three colours." |
| `HELD, COMMITTED, RELEASED` | The 3 states. | "Three colours." |
| `public boolean canCommit()` | Can we commit from here? | "Can I go to COMMITTED?" |
| `return this == HELD;` | Only from HELD. | "Only if I'm HELD." |
| `public boolean canRelease()` | Can we release from here? | "Can I go to RELEASED?" |
| `return this == HELD;` | Only from HELD. | "Only if I'm HELD." |
| `public boolean isTerminal()` | Are we stuck? | "Am I a terminal state?" |
| `return this == COMMITTED \|\| this == RELEASED;` | True for both terminal states. | "Yes for COMMITTED and RELEASED." |

 **🧠 Forever memory hook:** *"3 states, 2 terminal. HELD → COMMITTED or HELD → RELEASED. That's it."*

 **🎯 Why 3 states instead of 6 (like order-service)?** Because **reservations are simpler than orders**. A reservation is either **held**, **committed** (sold), or **released** (returned). It doesn't have "fulfilling," "confirmed," "completed" — those are **order** states, not **inventory** states. **Each bounded context has its own vocabulary.**

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockAdjustment.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockAdjustment.java`

```java
package com.example.ecommerce.inventory.domain;

import java.time.Instant;
import java.util.UUID;

public record StockAdjustment(
        UUID id,
        String sku,
        int delta,
        String reason,
        String actorRef,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        Instant createdAt) {
}
```

### 🧒 What is this file? (Analogy)

 **"The admin log entry — one row per adjustment."**

 **9 fields**: id, sku, delta, reason, actorRef, idempotencyKey, requestHash, correlationId, createdAt. `JdbcInventoryRepository.insertAdjustment(adjustment, event)` inserts this **and** the outbox event **in the same call**.

 **🧠 Forever memory hook:** *"StockAdjustment = 9 fields, matching the `stock_adjustments` table."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItem.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItem.java`

```java
package com.example.ecommerce.inventory.domain;

import java.time.Instant;

public record StockItem(
        String sku,
        int onHandQuantity,
        int reservedQuantity,
        long version,
        Instant updatedAt) {

    public int availableQuantity() {
        return onHandQuantity - reservedQuantity;
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The stock card — 5 fields + 1 computed method."**

 Fields: `sku`, `onHandQuantity`, `reservedQuantity`, `version`, `updatedAt`.

 **`availableQuantity()`** — the magic formula: `onHandQuantity - reservedQuantity`. **One line. The whole warehouse in one line.**

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public record StockItem(...)` | 5 fields. | "The stock card." |
| `String sku` | Product SKU. | "Shelf label." |
| `int onHandQuantity` | Physical boxes. | "Boxes on shelf." |
| `int reservedQuantity` | Promised boxes. | "Boxes promised." |
| `long version` | Optimistic lock. | "Version counter." |
| `Instant updatedAt` | When last changed. | "When last touched." |
| `public int availableQuantity()` | **The formula**. | "Available = On Hand − Reserved." |
| `return onHandQuantity - reservedQuantity;` | The subtraction. | "Subtract. That's it." |

 **🧠 Forever memory hook:** *"StockItem = 5 fields + 1 formula. **available = on_hand − reserved.**"*

 **🎯 Why `availableQuantity()` as a method instead of a field?** Because **it's derived**. Storing it as a column would require keeping it in sync (a bug waiting to happen). Computing it from the source of truth (**on hand − reserved**) guarantees it's **always correct**.

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItemNotFoundException.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/domain/StockItemNotFoundException.java`

```java
package com.example.ecommerce.inventory.domain;

public class StockItemNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public StockItemNotFoundException(String sku) {
        super("Stock item not found: " + sku);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'no such SKU' exception."** Thrown when `GET /v1/inventory/{sku}` or `reserve` looks up a SKU that doesn't exist. → `404 STOCK_ITEM_NOT_FOUND`.

 **🧠 Forever memory hook:** *"No SKU = 404 `STOCK_ITEM_NOT_FOUND`."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/InventoryEventFactory.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/InventoryEventFactory.java`

```java
package com.example.ecommerce.inventory.outbox;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.ReservationLine;
import com.example.ecommerce.inventory.domain.StockItem;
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
public class InventoryEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public InventoryEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public List<OutboxEvent> stockReserved(Reservation reservation) {
        List<OutboxEvent> events = new ArrayList<>();
        for (ReservationLine line : reservation.lines()) {
            Map<String, Object> payload = new LinkedHashMap<>();
            payload.put("reservationId", reservation.id());
            payload.put("orderId", reservation.orderId());
            payload.put("sku", line.sku());
            payload.put("quantity", line.quantity());
            payload.put("status", reservation.status().name());
            events.add(build(reservation.id(), reservation.correlationId(),
                    "inventory.stock.reserved.v1",
                    "ecom.inventory.v1-inventory.stock.reserved.v1-value", payload));
        }
        return events;
    }

    public List<OutboxEvent> stockReleased(Reservation reservation, String reason) {
        List<OutboxEvent> events = new ArrayList<>();
        for (ReservationLine line : reservation.lines()) {
            Map<String, Object> payload = new LinkedHashMap<>();
            payload.put("reservationId", reservation.id());
            payload.put("orderId", reservation.orderId());
            payload.put("sku", line.sku());
            payload.put("quantity", line.quantity());
            payload.put("reason", reason);
            events.add(build(reservation.id(), reservation.correlationId(),
                    "inventory.stock.released.v1",
                    "ecom.inventory.v1-inventory.stock.released.v1-value", payload));
        }
        return events;
    }

    public OutboxEvent stockAdjusted(
            StockItem stockItem, int delta, String reason, String actorRef, String correlationId) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("sku", stockItem.sku());
        payload.put("delta", delta);
        payload.put("reason", reason);
        payload.put("actorRef", actorRef);
        payload.put("onHandQuantity", stockItem.onHandQuantity());
        payload.put("reservedQuantity", stockItem.reservedQuantity());
        payload.put("availableQuantity", stockItem.availableQuantity());
        return build(stockItem.sku(), correlationId,
                "inventory.stock.adjusted.v1",
                "ecom.inventory.v1-inventory.stock.adjusted.v1-value", payload);
    }

    private OutboxEvent build(
            String aggregateId, String correlationId, String eventType, String schemaSubject,
            Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "inventory-service");
        envelope.put("aggregateType", "Inventory");
        envelope.put("aggregateId", aggregateId);
        envelope.put("correlationId", correlationId);
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", correlationId);
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, aggregateId,
                    payloadJson, headersJson, now);
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Failed to serialize outbox event", ex);
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The carbon-copy note factory — three note types, one per event."**

 Three public methods:
 - **`stockReserved(reservation)`** — builds **one** note per reservation line: `inventory.stock.reserved.v1`. Returns `List<OutboxEvent>`.
 - **`stockReleased(reservation, reason)`** — builds **one** note per reservation line: `inventory.stock.released.v1`. Returns `List<OutboxEvent>`.
 - **`stockAdjusted(stockItem, delta, reason, actorRef, correlationId)`** — builds **one** note: `inventory.stock.adjusted.v1`. Returns `OutboxEvent` (single, not a list — adjustments are one SKU at a time).

 **All three use the same 12-field envelope** (eventId, eventType, eventVersion, occurredAt, producer, aggregateType, aggregateId, correlationId, causationId, traceparent, schemaSubject, payload). **All three produce 3 headers** (eventType, correlationId, schemaSubject).

### 🧒 Key differences from order-service's `OrderEventFactory`

| Feature | Order-service | Inventory-service |
|---|---|---|
| Events | placed, cancelled (both single) | reserved, released (per-line lists), adjusted (single) |
| `aggregateType` | `Order` | `Inventory` |
| Per-line events | No (one event per order) | **Yes** — one event per line for reserved/released |
| `aggregateId` | order id | reservation id (for reserved/released) / sku (for adjusted) |

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Component` | Spring bean. | "The factory the shop can borrow." |
| `ObjectMapper objectMapper` | JSON serializer (Jackson 3). | "The JSON writer." |
| `Clock clock` | UTC clock. | "The shop's clock." |
| `public List<OutboxEvent> stockReserved(Reservation reservation)` | Build "reserved" notes. | "Make one 'reserved' note per line." |
| `for (ReservationLine line : reservation.lines())` | Loop lines. | "For each item..." |
| `payload.put("reservationId", ...)` etc. | Put 5 fields. | "...put reservationId, orderId, sku, quantity, status." |
| `build(reservation.id(), reservation.correlationId(), "inventory.stock.reserved.v1", "ecom.inventory.v1-inventory.stock.reserved.v1-value", payload)` | Wrap in envelope. | "Wrap with type + schema subject." |
| `public List<OutboxEvent> stockReleased(Reservation reservation, String reason)` | Same, but with reason. | "Same, but add reason." |
| `public OutboxEvent stockAdjusted(...)` | Single event. | "One 'adjusted' note." |
| `build(stockItem.sku(), correlationId, "inventory.stock.adjusted.v1", "ecom.inventory.v1-inventory.stock.adjusted.v1-value", payload)` | Wrap. | "Wrap with type + schema subject." |
| `private OutboxEvent build(...)` | The common envelope builder. | "The note builder." |
| `UUID eventId = UUID.randomUUID();` | New event ID. | "Fresh UUID." |
| `Instant now = clock.instant();` | Current time. | "Now." |
| `envelope.put(...)` (12 times) | Put 12 envelope fields. | "Twelve header fields." |
| `objectMapper.writeValueAsString(envelope)` | Serialize to JSON. | "Turn into JSON string." |
| `headers.put(...)` (3 times) | 3 Kafka headers. | "Three header fields." |
| `return new OutboxEvent(UUID.randomUUID(), eventId, eventType, aggregateId, payloadJson, headersJson, now);` | Build record. | "Build the outbox record." |
| `catch (RuntimeException ex)` | Wrap serialization failure. | "If JSON fails, throw." |

 **🧠 Forever memory hook:** *"Three methods: reserved (list), released (list), adjusted (single). 12-field envelope, 3 headers. **12 + 3 = 15**."*

 **🎯 Why one event per line for reserved/released?** Because **each SKU is independent**. A downstream service (like `audit-service`) that wants to know "what happened to SKU-001?" can query the topic for `sku = SKU-001` and find all its events. **Per-line events are more granular, more queryable, more useful.** Adjustments are already per-SKU, so one event per adjustment is natural.

 **🎯 Why no `inventory.stock.committed.v1`?** Because **commit doesn't say anything new**. The outbox already has a `reserved.v1` for the items. A downstream service that wants to know "did the reservation commit?" can look at the reservation state (or wait for a future `reservation.committed.v1` if needed). **This is honest — v1 event catalogue is small, not everything is emitted.**

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxEvent.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/outbox/OutboxEvent.java`

```java
package com.example.ecommerce.inventory.outbox;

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

 **"The record that represents one row of the outbox table — identical to order-service's."**

 **7 fields** matching the `outbox` table: `id`, `eventId`, `eventType`, `aggregateId`, `payloadJson`, `headersJson`, `createdAt`.

 **🧠 Forever memory hook:** *"OutboxEvent = 7 fields, same as order-service."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/InventoryRepository.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/InventoryRepository.java`

```java
package com.example.ecommerce.inventory.repository;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.outbox.OutboxEvent;

import java.util.List;
import java.util.Optional;

public interface InventoryRepository {
    Optional<StockItem> findStockItem(String sku);

    Optional<StockItem> findStockItemForUpdate(String sku);

    void insertStockItem(StockItem item);

    void updateStockItem(StockItem updated, long expectedVersion);

    Optional<Reservation> findReservationByIdempotencyKey(String orderId, String idempotencyKey);

    Optional<Reservation> findReservationForUpdate(String reservationId);

    void insertReservation(Reservation reservation, List<OutboxEvent> events);

    void updateReservation(Reservation reservation, List<OutboxEvent> events);

    Optional<StockAdjustment> findAdjustmentByIdempotencyKey(String idempotencyKey);

    void insertAdjustment(StockAdjustment adjustment, OutboxEvent event);
}
```

### 🧒 What is this file? (Analogy)

 **"The librarian's job description — 10 methods."**

 The **interface** (what) — the `InventoryService` depends on this, not on `JdbcInventoryRepository`. **Two methods with `ForUpdate`** — these are the **lock-aware** variants that prevent the Oversell Dragon. **Two methods with `List<OutboxEvent>`** — these write **multiple outbox rows** (one per line) in the same call.

### 🧒 The 10 methods and their purpose

| Method | Purpose | Kid explanation |
|---|---|---|
| `findStockItem(sku)` | Plain read. | "Read the stock card (no lock)." |
| `findStockItemForUpdate(sku)` | **Read + lock.** | "**Read the stock card AND lock it** 🔒 — the dragon-slayer." |
| `insertStockItem(item)` | Create new stock card. | "Add a brand-new stock card (for adjust on new SKU)." |
| `updateStockItem(updated, expectedVersion)` | Update with optimistic lock. | "Update the card **only if version matches**." |
| `findReservationByIdempotencyKey(orderId, key)` | Idempotency check. | "Did we already see this order + receipt?" |
| `findReservationForUpdate(reservationId)` | **Read + lock reservation.** | "**Read the reservation AND lock it** 🔒 — for commit/release." |
| `insertReservation(reservation, events)` | Insert reservation + lines + **multiple outbox events**. | "Write the sticker + its items + all out-tray notes in one call." |
| `updateReservation(reservation, events)` | Update reservation + **multiple outbox events**. | "Update the sticker + write out-tray notes." |
| `findAdjustmentByIdempotencyKey(key)` | Adjustment idempotency. | "Did we already see this adjustment?" |
| `insertAdjustment(adjustment, event)` | Insert adjustment + **one outbox event**. | "Write the admin log + one out-tray note." |

 **🧠 Forever memory hook:** *"10 methods. 2 stock-card reads (with/without lock). 2 stock-card writes (insert/update). 2 reservation reads (with/without lock). 2 reservation writes (with outbox lists). 2 adjustment ops (find/insert)."* Count: 2+2+2+2+2 = 10.

 **🎯 Why `forUpdate` variants?** Because **the Oversell Dragon requires locking before reading**. You can't lock with a separate method after reading (the value would be stale by then). The lock must happen **in the read query itself** (`SELECT ... FOR UPDATE`). **Two methods → two query shapes.**

 **🎯 Why `insertReservation(reservation, List<OutboxEvent>)` and not `insertReservation(reservation)` + separate `insertOutbox(...)`?** Because **the transactional outbox promise requires them to happen in the same transaction**. Bundling them in the same method call **makes it impossible to forget the outbox**. **The API enforces the invariant.**

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/JdbcInventoryRepository.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/repository/JdbcInventoryRepository.java`

```java
package com.example.ecommerce.inventory.repository;

import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.ReservationLine;
import com.example.ecommerce.inventory.domain.ReservationStatus;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.outbox.OutboxEvent;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.stereotype.Repository;

import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.time.OffsetDateTime;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Optional;
import java.util.UUID;

@Repository
public class JdbcInventoryRepository implements InventoryRepository {
    private final JdbcTemplate jdbcTemplate;

    public JdbcInventoryRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<StockItem> findStockItem(String sku) {
        return queryStockItem("SELECT sku, on_hand_quantity, reserved_quantity, version, updated_at"
                + " FROM stock_items WHERE sku = ?", sku);
    }

    @Override
    public Optional<StockItem> findStockItemForUpdate(String sku) {
        return queryStockItem("SELECT sku, on_hand_quantity, reserved_quantity, version, updated_at"
                + " FROM stock_items WHERE sku = ? FOR UPDATE", sku);
    }

    @Override
    public void insertStockItem(StockItem item) {
        jdbcTemplate.update("""
                        INSERT INTO stock_items (
                            sku, on_hand_quantity, reserved_quantity, version, updated_at
                        ) VALUES (?, ?, ?, ?, ?)
                        """,
                item.sku(), item.onHandQuantity(), item.reservedQuantity(), item.version(),
                toOffsetDateTime(item.updatedAt()));
    }

    @Override
    public void updateStockItem(StockItem updated, long expectedVersion) {
        int rows = jdbcTemplate.update("""
                        UPDATE stock_items
                        SET on_hand_quantity = ?, reserved_quantity = ?, version = ?, updated_at = ?
                        WHERE sku = ? AND version = ?
                        """,
                updated.onHandQuantity(), updated.reservedQuantity(), updated.version(),
                toOffsetDateTime(updated.updatedAt()), updated.sku(), expectedVersion);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for stock item " + updated.sku());
        }
    }

    @Override
    public Optional<Reservation> findReservationByIdempotencyKey(String orderId, String idempotencyKey) {
        return queryReservation("""
                SELECT id, order_id, status, idempotency_key, request_hash, correlation_id,
                       expires_at, created_at, updated_at, version
                FROM reservations
                WHERE order_id = ? AND idempotency_key = ?
                """, orderId, idempotencyKey);
    }

    @Override
    public Optional<Reservation> findReservationForUpdate(String reservationId) {
        return queryReservation("""
                SELECT id, order_id, status, idempotency_key, request_hash, correlation_id,
                       expires_at, created_at, updated_at, version
                FROM reservations
                WHERE id = ?
                FOR UPDATE
                """, reservationId);
    }

    @Override
    public void insertReservation(Reservation reservation, List<OutboxEvent> events) {
        OffsetDateTime now = toOffsetDateTime(reservation.createdAt());
        jdbcTemplate.update("""
                        INSERT INTO reservations (
                            id, order_id, status, idempotency_key, request_hash, correlation_id,
                            expires_at, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                reservation.id(), reservation.orderId(), reservation.status().name(),
                reservation.idempotencyKey(), reservation.requestHash(), reservation.correlationId(),
                toOffsetDateTime(reservation.expiresAt()), now, toOffsetDateTime(reservation.updatedAt()),
                reservation.version());
        for (ReservationLine line : reservation.lines()) {
            jdbcTemplate.update("""
                            INSERT INTO reservation_lines (reservation_id, sku, quantity, created_at)
                            VALUES (?, ?, ?, ?)
                            """,
                    reservation.id(), line.sku(), line.quantity(), now);
        }
        insertOutboxEvents(events);
    }

    @Override
    public void updateReservation(Reservation reservation, List<OutboxEvent> events) {
        int rows = jdbcTemplate.update("""
                        UPDATE reservations
                        SET status = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                reservation.status().name(), toOffsetDateTime(reservation.updatedAt()),
                reservation.version(), reservation.id(), reservation.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for reservation " + reservation.id());
        }
        insertOutboxEvents(events);
    }

    @Override
    public Optional<StockAdjustment> findAdjustmentByIdempotencyKey(String idempotencyKey) {
        List<StockAdjustment> adjustments = jdbcTemplate.query("""
                        SELECT id, sku, delta, reason, actor_ref, idempotency_key, request_hash,
                               correlation_id, created_at
                        FROM stock_adjustments
                        WHERE idempotency_key = ?
                        """,
                (rs, rowNum) -> mapAdjustment(rs), idempotencyKey);
        return adjustments.stream().findFirst();
    }

    @Override
    public void insertAdjustment(StockAdjustment adjustment, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO stock_adjustments (
                            id, sku, delta, reason, actor_ref, idempotency_key, request_hash,
                            correlation_id, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                adjustment.id(), adjustment.sku(), adjustment.delta(), adjustment.reason(),
                adjustment.actorRef(), adjustment.idempotencyKey(), adjustment.requestHash(),
                adjustment.correlationId(), toOffsetDateTime(adjustment.createdAt()));
        insertOutboxEvents(List.of(event));
    }

    private Optional<StockItem> queryStockItem(String sql, String sku) {
        List<StockItem> items = jdbcTemplate.query(sql,
                (rs, rowNum) -> new StockItem(
                        rs.getString("sku"),
                        rs.getInt("on_hand_quantity"),
                        rs.getInt("reserved_quantity"),
                        rs.getLong("version"),
                        toInstant(rs.getObject("updated_at", OffsetDateTime.class))),
                sku);
        return items.stream().findFirst();
    }

    private Optional<Reservation> queryReservation(String sql, Object... args) {
        List<ReservationHeader> headers = jdbcTemplate.query(sql,
                (rs, rowNum) -> mapReservationHeader(rs), args);
        if (headers.isEmpty()) {
            return Optional.empty();
        }
        ReservationHeader header = headers.getFirst();
        List<ReservationLine> lines = jdbcTemplate.query("""
                        SELECT sku, quantity FROM reservation_lines
                        WHERE reservation_id = ? ORDER BY sku
                        """,
                (rs, rowNum) -> new ReservationLine(rs.getString("sku"), rs.getInt("quantity")),
                header.id());
        return Optional.of(header.toReservation(lines));
    }

    private static ReservationHeader mapReservationHeader(ResultSet rs) throws SQLException {
        return new ReservationHeader(
                rs.getString("id"),
                rs.getString("order_id"),
                ReservationStatus.valueOf(rs.getString("status")),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("expires_at", OffsetDateTime.class)),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)),
                toInstant(rs.getObject("updated_at", OffsetDateTime.class)),
                rs.getLong("version"));
    }

    private static StockAdjustment mapAdjustment(ResultSet rs) throws SQLException {
        return new StockAdjustment(
                rs.getObject("id", UUID.class),
                rs.getString("sku"),
                rs.getInt("delta"),
                rs.getString("reason"),
                rs.getString("actor_ref"),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                toInstant(rs.getObject("created_at", OffsetDateTime.class)));
    }

    private void insertOutboxEvents(List<OutboxEvent> events) {
        for (OutboxEvent event : events) {
            jdbcTemplate.update("""
                            INSERT INTO outbox (
                                id, event_id, event_type, aggregate_id, payload, headers, created_at
                            ) VALUES (?, ?, ?, ?, ?::jsonb, ?::jsonb, ?)
                            """,
                    event.id(), event.eventId(), event.eventType(), event.aggregateId(),
                    event.payloadJson(), event.headersJson(), toOffsetDateTime(event.createdAt()));
        }
    }

    private static OffsetDateTime toOffsetDateTime(Instant instant) {
        return OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }

    private record ReservationHeader(
            String id,
            String orderId,
            ReservationStatus status,
            String idempotencyKey,
            String requestHash,
            String correlationId,
            Instant expiresAt,
            Instant createdAt,
            Instant updatedAt,
            long version) {

        Reservation toReservation(List<ReservationLine> lines) {
            return new Reservation(id, orderId, status, idempotencyKey, requestHash, correlationId,
                    expiresAt, createdAt, updatedAt, version, lines);
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The librarian — where the Oversell Dragon is actually slain."**

 **The critical `FOR UPDATE` lines are here.**

 - **`findStockItemForUpdate(sku)`**: `SELECT ... FROM stock_items WHERE sku = ? FOR UPDATE` — **locks the stock card row** 🔒.
 - **`findReservationForUpdate(reservationId)`**: `SELECT ... FROM reservations WHERE id = ? FOR UPDATE` — **locks the reservation row** 🔒 (for commit/release).
 - **`updateStockItem(updated, expectedVersion)`**: `WHERE sku = ? AND version = ?` — **optimistic lock** (only updates if version matches).
 - **`updateReservation(reservation, events)`**: `WHERE id = ? AND version = ?` — **optimistic lock** (note: uses `reservation.version() - 1` as expected, because the version was already bumped by the caller).

### 🧒 The two locking patterns

**Pattern A — Pessimistic lock (`FOR UPDATE`)**
```sql
SELECT ... FROM stock_items WHERE sku = ? FOR UPDATE
```
 **🧒 Kid explanation:** "**Put a 'RESERVED' sign on the card.** Nobody else can read it until you're done. **This is the dragon-slayer.**"

**Pattern B — Optimistic lock (`version`)**
```sql
UPDATE stock_items SET ... version = ? WHERE sku = ? AND version = ?
```
 **🧒 Kid explanation:** "**Update only if the version still matches.** If someone else changed it in the meantime, `rows != 1` → throw. **No silent overwrites.**"

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `findStockItem(sku)` | Plain SELECT. | "Read the card (no lock)." |
| `findStockItemForUpdate(sku)` | SELECT ... `FOR UPDATE`. | "**Read AND lock the card** 🔒." |
| `insertStockItem(item)` | INSERT. | "Create new card." |
| `updateStockItem(updated, expectedVersion)` | UPDATE with version check. | "Update card (optimistic)." |
| `if (rows != 1) throw new IllegalStateException(...)` | Optimistic lock failure. | "Someone else changed it — throw." |
| `findReservationByIdempotencyKey(orderId, key)` | SELECT. | "Did we see this order + receipt?" |
| `findReservationForUpdate(reservationId)` | SELECT ... `FOR UPDATE`. | "**Read AND lock the reservation** 🔒." |
| `insertReservation(reservation, events)` | INSERT reservation + lines + outbox. | "Write sticker + items + notes." |
| `for (ReservationLine line : reservation.lines())` | Loop lines. | "For each item..." |
| `insertOutboxEvents(events)` | Loop outbox events. | "...write all out-tray notes." |
| `updateReservation(reservation, events)` | UPDATE reservation + outbox. | "Update sticker + write notes." |
| `WHERE id = ? AND version = ?` | Optimistic lock. | "Only if version matches." |
| `reservation.version() - 1` | The expected version (before bump). | "The version BEFORE we bumped it." |
| `findAdjustmentByIdempotencyKey(key)` | SELECT. | "Did we see this adjustment?" |
| `insertAdjustment(adjustment, event)` | INSERT adjustment + outbox. | "Write admin log + one note." |
| `queryStockItem(sql, sku)` | Common SELECT helper. | "Read one stock card." |
| `queryReservation(sql, args)` | Common SELECT + lines helper. | "Read reservation header + lines." |
| `mapReservationHeader(rs)` | Map row to record. | "Turn row into `ReservationHeader`." |
| `mapAdjustment(rs)` | Map row to record. | "Turn row into `StockAdjustment`." |
| `insertOutboxEvents(events)` | Loop INSERT. | "Write all out-tray notes." |
| `?::jsonb` | Cast JSON string to PostgreSQL jsonb. | "Tell Postgres: this string is JSONB." |
| `toOffsetDateTime(instant)` | Java → Postgres. | "Java time → DB time." |
| `toInstant(odt)` | Null-safe reverse. | "DB time → Java time." |
| `ReservationHeader` record | 10 columns (all except lines). | "Reservation without items." |
| `toReservation(lines)` | Combine header + lines → `Reservation`. | "Glue header + items." |

 **🧠 Forever memory hook:** *"Two `FOR UPDATE` methods: `findStockItemForUpdate` and `findReservationForUpdate`. Two optimistic-lock UPDATEs: `updateStockItem` and `updateReservation`. **Four locks, all in this file.**"*

 **🎯 Why `reservation.version() - 1` in `updateReservation`?** Because the caller **already built the new reservation with `version + 1`**. So the "expected version" (what it was when we read it) is `version - 1`. **This is a convention** — the caller passes the "new" version; the DB checks against the "old" version. If you get this wrong, you'd match the wrong row or fail. **Careful arithmetic.**

 **🎯 Why `FOR UPDATE` in `findReservationForUpdate` but only version check in `updateReservation`?** Because `findReservationForUpdate` is used in `commit`/`release` — we **read, decide, write** (a read-modify-write). The `FOR UPDATE` lock prevents two concurrent commits/releases from both proceeding. The version check adds **a second defense** if two transactions race. **Belt and suspenders.** For `updateStockItem`, the version check is the only lock — but the `FOR UPDATE` was already done in `findStockItemForUpdate` earlier in the same transaction.

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/InventoryService.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/service/InventoryService.java`

```java
package com.example.ecommerce.inventory.service;

import com.example.ecommerce.inventory.api.AdjustStockRequest;
import com.example.ecommerce.inventory.api.CreateReservationRequest;
import com.example.ecommerce.inventory.domain.IdempotencyConflictException;
import com.example.ecommerce.inventory.domain.InsufficientStockException;
import com.example.ecommerce.inventory.domain.Reservation;
import com.example.ecommerce.inventory.domain.ReservationLine;
import com.example.ecommerce.inventory.domain.ReservationNotFoundException;
import com.example.ecommerce.inventory.domain.ReservationStateConflictException;
import com.example.ecommerce.inventory.domain.ReservationStatus;
import com.example.ecommerce.inventory.domain.StockAdjustment;
import com.example.ecommerce.inventory.domain.StockItem;
import com.example.ecommerce.inventory.domain.StockItemNotFoundException;
import com.example.ecommerce.inventory.outbox.InventoryEventFactory;
import com.example.ecommerce.inventory.outbox.OutboxEvent;
import com.example.ecommerce.inventory.repository.InventoryRepository;
import com.example.ecommerce.inventory.web.CorrelationIdFilter;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.HashSet;
import java.util.List;
import java.util.Optional;
import java.util.Set;
import java.util.UUID;
import java.util.regex.Pattern;

@Service
public class InventoryService {
    private static final Pattern REASON_PATTERN = Pattern.compile("^[A-Z0-9_]{1,64}$");

    private final InventoryRepository repository;
    private final InventoryEventFactory eventFactory;
    private final Clock clock;
    private final Duration reservationTtl;

    public InventoryService(
            InventoryRepository repository,
            InventoryEventFactory eventFactory,
            Clock clock,
            @Value("${ecommerce.inventory.reservation-ttl:PT15M}") Duration reservationTtl) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.clock = clock;
        this.reservationTtl = reservationTtl;
    }

    @Transactional(readOnly = true)
    public StockItem getStock(String sku) {
        return repository.findStockItem(sku)
                .orElseThrow(() -> new StockItemNotFoundException(sku));
    }

    @Transactional
    public Reservation reserve(String idempotencyKey, CreateReservationRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String orderId = requireNonBlank(request.orderId(), "orderId");
        List<ReservationLine> lines = buildLines(request.lines());
        String requestHash = reservationHash(orderId, lines);

        Optional<Reservation> existing = repository.findReservationByIdempotencyKey(orderId, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different reservation request");
            }
            return existing.get();
        }

        for (ReservationLine line : lines) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            if (item.availableQuantity() < line.quantity()) {
                throw new InsufficientStockException(line.sku(), line.quantity(), item.availableQuantity());
            }
        }

        Instant now = clock.instant();
        String reservationId = "res_" + UUID.randomUUID().toString().replace("-", "");
        Reservation reservation = new Reservation(
                reservationId,
                orderId,
                ReservationStatus.HELD,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                now.plus(reservationTtl),
                now,
                now,
                0,
                lines);
        for (ReservationLine line : lines) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            int newReserved;
            try {
                newReserved = Math.addExact(item.reservedQuantity(), line.quantity());
            } catch (ArithmeticException ex) {
                throw new InsufficientStockException(line.sku(), line.quantity(), item.availableQuantity(), ex);
            }
            StockItem updated = new StockItem(
                    item.sku(), item.onHandQuantity(), newReserved, item.version() + 1, now);
            repository.updateStockItem(updated, item.version());
        }
        List<OutboxEvent> events = eventFactory.stockReserved(reservation);
        repository.insertReservation(reservation, events);
        return reservation;
    }

    @Transactional
    public Reservation commit(String reservationId, String idempotencyKey) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        Reservation current = repository.findReservationForUpdate(reservationId)
                .orElseThrow(() -> new ReservationNotFoundException(reservationId));
        if (current.status() == ReservationStatus.COMMITTED) {
            return current;
        }
        if (!current.status().canCommit()) {
            throw new ReservationStateConflictException(
                    "Reservation " + reservationId + " cannot be committed from state " + current.status());
        }
        Instant now = clock.instant();
        for (ReservationLine line : current.lines()) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            int newOnHand = item.onHandQuantity() - line.quantity();
            int newReserved = item.reservedQuantity() - line.quantity();
            if (newOnHand < 0 || newReserved < 0) {
                throw new IllegalStateException("Inconsistent stock state for SKU " + line.sku());
            }
            StockItem updated = new StockItem(
                    item.sku(), newOnHand, newReserved, item.version() + 1, now);
            repository.updateStockItem(updated, item.version());
        }
        Reservation committed = new Reservation(
                current.id(), current.orderId(), ReservationStatus.COMMITTED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.expiresAt(), current.createdAt(), now, current.version() + 1, current.lines());
        repository.updateReservation(committed, List.of());
        return committed;
    }

    @Transactional
    public Reservation release(String reservationId, String idempotencyKey, String reason) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        String normalizedReason = normalizeReason(reason);
        Reservation current = repository.findReservationForUpdate(reservationId)
                .orElseThrow(() -> new ReservationNotFoundException(reservationId));
        if (current.status() == ReservationStatus.RELEASED) {
            return current;
        }
        if (!current.status().canRelease()) {
            throw new ReservationStateConflictException(
                    "Reservation " + reservationId + " cannot be released from state " + current.status());
        }
        Instant now = clock.instant();
        for (ReservationLine line : current.lines()) {
            StockItem item = repository.findStockItemForUpdate(line.sku())
                    .orElseThrow(() -> new StockItemNotFoundException(line.sku()));
            int newReserved = item.reservedQuantity() - line.quantity();
            if (newReserved < 0) {
                throw new IllegalStateException("Inconsistent stock state for SKU " + line.sku());
            }
            StockItem updated = new StockItem(
                    item.sku(), item.onHandQuantity(), newReserved, item.version() + 1, now);
            repository.updateStockItem(updated, item.version());
        }
        Reservation released = new Reservation(
                current.id(), current.orderId(), ReservationStatus.RELEASED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.expiresAt(), current.createdAt(), now, current.version() + 1, current.lines());
        List<OutboxEvent> events = eventFactory.stockReleased(released, normalizedReason);
        repository.updateReservation(released, events);
        return released;
    }

    @Transactional
    public StockItem adjust(String idempotencyKey, AdjustStockRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String sku = requireNonBlank(request.sku(), "sku");
        int delta = request.delta();
        if (delta == 0) {
            throw new IllegalArgumentException("delta must not be zero");
        }
        String reason = normalizeReason(request.reason());
        String actorRef = requireNonBlank(request.actorRef(), "actorRef");
        String requestHash = adjustmentHash(sku, delta, reason, actorRef);

        Optional<StockAdjustment> existing = repository.findAdjustmentByIdempotencyKey(key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different adjustment request");
            }
            return repository.findStockItem(sku)
                    .orElseThrow(() -> new StockItemNotFoundException(sku));
        }

        Instant now = clock.instant();
        Optional<StockItem> locked = repository.findStockItemForUpdate(sku);
        StockItem updated;
        if (locked.isEmpty()) {
            if (delta < 0) {
                throw new StockItemNotFoundException(sku);
            }
            updated = new StockItem(sku, delta, 0, 0, now);
            repository.insertStockItem(updated);
        } else {
            StockItem current = locked.get();
            int newOnHand;
            try {
                newOnHand = Math.addExact(current.onHandQuantity(), delta);
            } catch (ArithmeticException ex) {
                throw new IllegalArgumentException("Stock adjustment overflow for SKU " + sku, ex);
            }
            if (newOnHand < current.reservedQuantity()) {
                throw new InsufficientStockException(sku, Math.abs(delta), current.availableQuantity());
            }
            updated = new StockItem(sku, newOnHand, current.reservedQuantity(),
                    current.version() + 1, now);
            repository.updateStockItem(updated, current.version());
        }

        String correlationId = CorrelationIdFilter.currentCorrelationId();
        StockAdjustment adjustment = new StockAdjustment(
                UUID.randomUUID(), sku, delta, reason, actorRef, key, requestHash, correlationId, now);
        OutboxEvent event = eventFactory.stockAdjusted(updated, delta, reason, actorRef, correlationId);
        repository.insertAdjustment(adjustment, event);
        return updated;
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String normalizeReason(String reason) {
        String trimmed = requireNonBlank(reason, "reason");
        if (!REASON_PATTERN.matcher(trimmed).matches()) {
            throw new IllegalArgumentException("reason must match ^[A-Z0-9_]{1,64}$");
        }
        return trimmed;
    }

    private static List<ReservationLine> buildLines(List<CreateReservationRequest.ReservationLineRequest> requestLines) {
        List<ReservationLine> lines = new ArrayList<>();
        Set<String> skus = new HashSet<>();
        for (CreateReservationRequest.ReservationLineRequest line : requestLines) {
            String sku = line.sku().trim();
            if (!skus.add(sku)) {
                throw new IllegalArgumentException("Duplicate SKU in reservation: " + sku);
            }
            lines.add(new ReservationLine(sku, line.quantity()));
        }
        lines.sort(Comparator.comparing(ReservationLine::sku));
        return lines;
    }

    private static String reservationHash(String orderId, List<ReservationLine> lines) {
        StringBuilder canonical = new StringBuilder(orderId);
        for (ReservationLine line : lines) {
            canonical.append('|').append(line.sku()).append(':').append(line.quantity());
        }
        return sha256(canonical.toString());
    }

    private static String adjustmentHash(String sku, int delta, String reason, String actorRef) {
        return sha256(sku + "|" + delta + "|" + reason + "|" + actorRef);
    }

    private static String sha256(String value) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest(value.getBytes(StandardCharsets.UTF_8));
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte b : digest) {
                hex.append(String.format("%02x", b));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The warehouse manager — where the Oversell Dragon is truly defeated."**

 Four public methods:
 - **`getStock(sku)`** — find or 404.
 - **`reserve(key, request)`** — validate → compute hash → check idempotency → **lock all SKUs (sorted!) → check available → update reserved → insert reservation + lines + outbox** — all in one `@Transactional`.
 - **`commit(reservationId, key)`** — lock reservation → check idempotency → check traffic light → **lock each SKU → reduce on_hand AND reserved → update reservation (no outbox!)** — all in one `@Transactional`.
 - **`release(reservationId, key, reason)`** — lock reservation → check idempotency → check traffic light → **lock each SKU → reduce ONLY reserved → update reservation + outbox (released event)** — all in one `@Transactional`.
 - **`adjust(key, request)`** — validate → compute hash → check idempotency → **lock SKU (or insert new) → check `new_on_hand >= reserved` → update → insert adjustment + outbox** — all in one `@Transactional`.

### 🧒 The three critical `@Transactional` invariants

**1. `reserve` — the dragon-slayer**
- **Locks SKUs in sorted order** (via `buildLines` sorting + `findStockItemForUpdate` per line).
- **Checks available for each line** before any updates.
- **Then updates each line's reserved**.
- **Then inserts reservation + lines + outbox**.

**2. `commit` — the silent transition**
- **Checks `current.status() == COMMITTED`** → return early (**idempotent**).
- **Checks `canCommit()`** → if HELD, ok; else throw `RESERVATION_STATE_CONFLICT`.
- **For each line**: **lock stock item**, reduce `on_hand` AND `reserved`.
- **Updates reservation** with `status = COMMITTED`.
- **No outbox events** (v1 has no committed event — silent).

**3. `release` — the return**
- **Checks `current.status() == RELEASED`** → return early (**idempotent**).
- **Checks `canRelease()`** → if HELD, ok; else throw.
- **For each line**: **lock stock item**, reduce ONLY `reserved` (on_hand unchanged).
- **Updates reservation** with `status = RELEASED`.
- **Writes outbox events** (one per line, with reason).

### 🧒 The two-`findStockItemForUpdate` pattern in `reserve`

 **🧒 Why is `findStockItemForUpdate` called TWICE for the same lines in `reserve`?**

 Look at the code carefully:

 **Loop 1** (validation): for each line, `findStockItemForUpdate(line.sku())` → check `availableQuantity() >= line.quantity()`. If not, throw `InsufficientStockException`.

 **Loop 2** (update): for each line, `findStockItemForUpdate(line.sku())` → add `line.quantity()` to `reserved` → `updateStockItem(...)`.

 **Why not one loop?** Because **if we throw on line 3, we don't want lines 1 and 2 to have already been updated**. Two loops → **validate all first, then update all**. **Atomicity within the transaction** — if any line fails validation, **none** of the updates happen (the transaction rolls back). **This is intentional.**

### 🧒 The sorted-SKU pattern (deadlock avoidance)

```java
lines.sort(Comparator.comparing(ReservationLine::sku));
```
 **🧒 Kid explanation:** "Imagine two reservations, both for SKU-A and SKU-B. If Alice locks A then B, and Bob locks B then A — **deadlock!** Both wait for each other forever. **The fix: sort SKUs alphabetically.** Now both lock A first, then B. **No deadlock.** This is the **classic database trick**."

### 🧒 Line-by-line explanation of the key methods

**`reserve` method:**

| Line | What it means | Kid explanation |
|---|---|---|
| `@Transactional` | One pen stroke. | "All or nothing." |
| `requireNonBlank(idempotencyKey, "Idempotency-Key")` | Receipt number required. | "No receipt = error." |
| `requireNonBlank(request.orderId(), "orderId")` | Order ID required. | "No order = error." |
| `buildLines(request.lines())` | Turn DTOs into domain lines. | "Clean up the items." |
| `reservationHash(orderId, lines)` | Compute SHA-256. | "Fingerprint." |
| `findReservationByIdempotencyKey(orderId, key)` | Idempotency check. | "Seen this order + receipt before?" |
| `if (existing.isPresent())` | Already seen? | "If yes..." |
| `if (!existing.get().requestHash().equals(requestHash))` | Same key, different body? | "...check fingerprint." |
| `throw new IdempotencyConflictException(...)` | 409. | "...if different, conflict." |
| `return existing.get();` | Same body — return it. | "...if same, return it." |
| `for (ReservationLine line : lines)` (loop 1) | Validate. | "Check each item." |
| `findStockItemForUpdate(line.sku())` | **Lock the stock card.** | "Read AND lock 🔒." |
| `if (item.availableQuantity() < line.quantity())` | Not enough? | "Available < requested?" |
| `throw new InsufficientStockException(...)` | 409. | "**Dragon!** Insufficient." |
| `Instant now = clock.instant();` | Current time. | "Now." |
| `"res_" + UUID.randomUUID().toString().replace("-", "")` | Reservation ID. | "Reservation ID starts with `res_`." |
| `new Reservation(...)` | Build reservation with `HELD` status, `expiresAt = now + TTL`. | "Create the sticker with a deadline." |
| `for (ReservationLine line : lines)` (loop 2) | Update reserved. | "For each item..." |
| `findStockItemForUpdate(line.sku())` | **Re-lock (same tx, same row).** | "Re-lock the card (already locked in tx)." |
| `newReserved = Math.addExact(...)` | Overflow-safe add. | "Add to reserved (no overflow)." |
| `updateStockItem(updated, item.version())` | Update card. | "Write the new card." |
| `eventFactory.stockReserved(reservation)` | Build outbox events. | "Make the out-tray notes." |
| `repository.insertReservation(reservation, events)` | Insert reservation + lines + outbox. | "Write sticker + items + notes." |

**`commit` method — the silent transition:**

| Line | What it means | Kid explanation |
|---|---|---|
| `findReservationForUpdate(reservationId)` | **Lock reservation.** | "Read AND lock 🔒." |
| `if (current.status() == COMMITTED)` | Already committed? | "Idempotent replay." |
| `return current;` | Return same. | "Return it." |
| `if (!current.status().canCommit())` | Not HELD? | "Traffic light check." |
| `throw new ReservationStateConflictException(...)` | 409. | "Wrong state." |
| `for (ReservationLine line : current.lines())` | For each line. | "For each item..." |
| `findStockItemForUpdate(line.sku())` | **Lock stock.** | "Read AND lock 🔒." |
| `newOnHand = item.onHandQuantity() - line.quantity()` | Reduce on hand. | "Sold — reduce on hand." |
| `newReserved = item.reservedQuantity() - line.quantity()` | Reduce reserved. | "No longer promised — reduce reserved." |
| `if (newOnHand < 0 \|\| newReserved < 0)` | Sanity. | "Should not happen — throw if it does." |
| `updateStockItem(updated, item.version())` | Update card. | "Write card." |
| `new Reservation(... COMMITTED ... version + 1 ...)` | Build committed reservation. | "New reservation with COMMITTED." |
| `repository.updateReservation(committed, List.of())` | **Update reservation with EMPTY outbox list.** | "**No out-tray notes for commit.** Silent transition." |

**`release` method:**

Same structure as `commit`, but:
- `current.status() == RELEASED` → return early.
- `if (!current.status().canRelease())` → throw.
- `newReserved = item.reservedQuantity() - line.quantity()` — **only reserved goes down.**
- **`onHandQuantity` unchanged** — the boxes stay on shelf.
- `eventFactory.stockReleased(released, normalizedReason)` — **build outbox events (with reason).**
- `repository.updateReservation(released, events)` — **update reservation + write out-tray notes.**

**`adjust` method:**

| Line | What it means | Kid explanation |
|---|---|---|
| `if (delta == 0)` | Zero delta not allowed. | "Zero change = error." |
| `normalizeReason(request.reason())` | Uppercase + validate pattern. | "Reason must match `^[A-Z0-9_]{1,64}$`." |
| `adjustmentHash(sku, delta, reason, actorRef)` | Compute hash. | "Fingerprint." |
| `findAdjustmentByIdempotencyKey(key)` | Idempotency. | "Seen this receipt?" |
| `if (existing.isPresent())` | Already seen? | "If yes..." |
| `if (!existing.get().requestHash().equals(requestHash))` | Different body? | "...check fingerprint." |
| `throw new IdempotencyConflictException(...)` | 409. | "...if different, conflict." |
| `return repository.findStockItem(sku)...` | Same body — return current stock. | "...if same, return current stock." |
| `findStockItemForUpdate(sku)` | **Lock OR discover missing.** | "Read AND lock 🔒 (or find none)." |
| `if (locked.isEmpty())` | New SKU? | "SKU doesn't exist?" |
| `if (delta < 0)` | Negative adjustment on new SKU? | "Can't reduce stock we never had." |
| `throw new StockItemNotFoundException(sku)` | 404. | "Tell them." |
| `updated = new StockItem(sku, delta, 0, 0, now)` | **Create new card.** | "Create card with `on_hand = delta`." |
| `repository.insertStockItem(updated)` | Insert. | "Write it." |
| `else` (existing SKU): | | |
| `newOnHand = Math.addExact(current.onHandQuantity(), delta)` | Overflow-safe add. | "Add delta to on hand." |
| `if (newOnHand < current.reservedQuantity())` | Would break constraint? | "Would on_hand < reserved?" |
| `throw new InsufficientStockException(...)` | 409. | "**Dragon!** Would violate reserved ≤ on_hand." |
| `updated = new StockItem(sku, newOnHand, current.reservedQuantity(), current.version() + 1, now)` | Update card. | "New card with updated on_hand." |
| `repository.updateStockItem(updated, current.version())` | Update. | "Write it." |
| `eventFactory.stockAdjusted(updated, delta, reason, actorRef, correlationId)` | Build outbox. | "Make the out-tray note." |
| `repository.insertAdjustment(adjustment, event)` | Insert adjustment + outbox. | "Write admin log + note." |

 **🧠 Forever memory hook:** *"4 methods: `getStock`, `reserve` (2 loops), `commit` (silent), `release` (outbox), `adjust` (2 branches). **2 loops in reserve** — validate all, then update all."*

 **🎯 Why `adjust` returns the updated `StockItem` instead of the `StockAdjustment`?** Because the caller wants to know **"what's the stock now?"** — not "what adjustment was recorded?" The adjustment is an **audit trail** (for history), the stock card is the **current state** (for decisions). The response is the state.

 **🎯 Why `reserve` re-locks in loop 2?** Because `findStockItemForUpdate` returns a **fresh** `StockItem` with the current version. Loop 1 only **validated**; it didn't update. Loop 2 needs the **current** version to do `updateStockItem(updated, item.version())`. **Same transaction, same lock, same row — so it's safe.** But the version has to be current.

 **🎯 Why `reserve` sorts lines by SKU?** Deadlock avoidance. Two concurrent reservations for `{A, B}` and `{B, A}` — without sorting, they'd lock A then B and B then A, and **deadlock**. With sorting, both lock A first, then B. **No deadlock.**

 **🎯 Why `commit` has an empty `List.of()` for outbox events?** Because **commit doesn't emit an event** (v1 catalogue). The `updateReservation` method still works with an empty list. **Honest: v1 doesn't have a `committed` event.**

 **🎯 Why `release` writes outbox events but `commit` doesn't?** Because **release is a "return to available"** — downstream services (like `catalog-service` for stock availability) may want to know "SKU-001 is available again." **Commit is a "gone"** — the item is sold, downstream services already know (they saw the reserve). **No need for a second event.**

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/CorrelationIdFilter.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.inventory.web;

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

 **"The parcel tagger — identical to order-service's and catalog-service's."**

 The `currentCorrelationId()` static method is used by `InventoryService` (to store the correlation ID in the reservation and adjustment rows) and `ProblemDetailsExceptionHandler` (to include it in error slips).

 **🧠 Forever memory hook:** *"Same filter, same method, three services."*

---

## 📄 File: `services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/PlatformHealthController.java`

Full path: `$APP_ROOT/services/inventory-service/src/main/java/com/example/ecommerce/inventory/web/PlatformHealthController.java`

```java
package com.example.ecommerce.inventory.web;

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

 **"The heartbeat lamp (live) and the readiness lamp (ready) — identical to order-service's."**

 `/health/live` → always `UP` (if responding, alive).
 `/health/ready` → `SELECT 1` against PostgreSQL → `UP` (200) if DB responds, `DOWN` (503) if not.

 **🧠 Forever memory hook:** *"`/live` = process alive. `/ready` = DB reachable. Same as order-service."*

---

# 4. Test Source Files — 🔍 The Quality Inspector's Checklist

---

## 📄 File: `services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

Full path: `$APP_ROOT/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java`

```java
package com.example.ecommerce.inventory;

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
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class InventoryServiceIntegrationTests {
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
    void adjustmentReservationCommitLifecycleAndIdempotencyWork() throws Exception {
        HttpResponse<String> adjust = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-1", """
                {"sku":"SKU-LIFE-1","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(200, adjust.statusCode(), adjust.body());
        assertEquals("SKU-LIFE-1", JsonPath.read(adjust.body(), "$.sku"));
        assertEquals(10, ((Number) JsonPath.read(adjust.body(), "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(adjust.body(), "$.reservedQuantity")).intValue());
        assertEquals(10, ((Number) JsonPath.read(adjust.body(), "$.availableQuantity")).intValue());
        assertEquals("corr-adj-1", adjust.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> adjustReplay = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-2", """
                {"sku":"SKU-LIFE-1","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(200, adjustReplay.statusCode(), adjustReplay.body());
        assertEquals(10, ((Number) JsonPath.read(adjustReplay.body(), "$.onHandQuantity")).intValue());

        HttpResponse<String> adjustConflict = post("/v1/inventory/adjustments", "adj-life-1", "corr-adj-3", """
                {"sku":"SKU-LIFE-1","delta":99,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """);
        assertEquals(409, adjustConflict.statusCode(), adjustConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(adjustConflict.body(), "$.code"));

        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-life-1", "corr-res-1", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":3}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        String reservationId = JsonPath.read(reserve.body(), "$.reservationId");
        assertTrue(reservationId.startsWith("res_"));
        assertEquals("HELD", JsonPath.read(reserve.body(), "$.status"));
        assertNotNull(JsonPath.read(reserve.body(), "$.expiresAt"));

        HttpResponse<String> stockAfterReserve = get("/v1/inventory/SKU-LIFE-1");
        assertEquals(200, stockAfterReserve.statusCode(), stockAfterReserve.body());
        assertEquals(10, ((Number) JsonPath.read(stockAfterReserve.body(), "$.onHandQuantity")).intValue());
        assertEquals(3, ((Number) JsonPath.read(stockAfterReserve.body(), "$.reservedQuantity")).intValue());
        assertEquals(7, ((Number) JsonPath.read(stockAfterReserve.body(), "$.availableQuantity")).intValue());

        HttpResponse<String> reserveReplay = post("/v1/inventory/reservations", "res-life-1", "corr-res-2", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":3}]}
                """);
        assertEquals(201, reserveReplay.statusCode(), reserveReplay.body());
        assertEquals(reservationId, JsonPath.read(reserveReplay.body(), "$.reservationId"));
        assertEquals(3, ((Number) JsonPath.read(get("/v1/inventory/SKU-LIFE-1").body(),
                "$.reservedQuantity")).intValue());

        HttpResponse<String> reserveConflict = post("/v1/inventory/reservations", "res-life-1", "corr-res-3", """
                {"orderId":"ord_life_1","lines":[{"sku":"SKU-LIFE-1","quantity":4}]}
                """);
        assertEquals(409, reserveConflict.statusCode(), reserveConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(reserveConflict.body(), "$.code"));

        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.adjusted.v1' AND aggregate_id = 'SKU-LIFE-1'
                """, Integer.class));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.reserved.v1' AND aggregate_id = ?
                """, Integer.class, reservationId));
        String reservedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox WHERE aggregate_id = ? AND event_type = 'inventory.stock.reserved.v1'
                """, String.class, reservationId);
        assertTrue(reservedPayload.contains("SKU-LIFE-1"));
        assertTrue(reservedPayload.contains("ord_life_1"));

        HttpResponse<String> commit = postNoBody("/v1/inventory/reservations/" + reservationId + "/commit",
                "commit-life-1", "corr-commit-1");
        assertEquals(200, commit.statusCode(), commit.body());
        assertEquals("COMMITTED", JsonPath.read(commit.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(commit.body(), "$.version")).longValue());
        HttpResponse<String> stockAfterCommit = get("/v1/inventory/SKU-LIFE-1");
        assertEquals(7, ((Number) JsonPath.read(stockAfterCommit.body(), "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(stockAfterCommit.body(), "$.reservedQuantity")).intValue());
        assertEquals(7, ((Number) JsonPath.read(stockAfterCommit.body(), "$.availableQuantity")).intValue());

        HttpResponse<String> commitReplay = postNoBody("/v1/inventory/reservations/" + reservationId + "/commit",
                "commit-life-2", "corr-commit-2");
        assertEquals(200, commitReplay.statusCode(), commitReplay.body());
        assertEquals("COMMITTED", JsonPath.read(commitReplay.body(), "$.status"));

        HttpResponse<String> releaseCommitted = delete("/v1/inventory/reservations/" + reservationId + "?reason=CUSTOMER_CANCELLED",
                "release-life-1", "corr-release-1");
        assertEquals(409, releaseCommitted.statusCode(), releaseCommitted.body());
        assertEquals("RESERVATION_STATE_CONFLICT", JsonPath.read(releaseCommitted.body(), "$.code"));
    }

    @Test
    void releaseRestoresAvailabilityAndIsIdempotent() throws Exception {
        assertEquals(200, post("/v1/inventory/adjustments", "adj-release-1", "corr-adj-release-1", """
                {"sku":"SKU-REL-1","delta":5,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());
        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-release-1", "corr-res-release-1", """
                {"orderId":"ord_release_1","lines":[{"sku":"SKU-REL-1","quantity":2}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        String reservationId = JsonPath.read(reserve.body(), "$.reservationId");

        HttpResponse<String> release = delete("/v1/inventory/reservations/" + reservationId
                + "?reason=CUSTOMER_CANCELLED", "release-action-1", "corr-release-action-1");
        assertEquals(200, release.statusCode(), release.body());
        assertEquals("RELEASED", JsonPath.read(release.body(), "$.status"));
        assertEquals(5, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.onHandQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.reservedQuantity")).intValue());

        HttpResponse<String> replay = delete("/v1/inventory/reservations/" + reservationId
                + "?reason=CUSTOMER_CANCELLED", "release-action-2", "corr-release-action-2");
        assertEquals(200, replay.statusCode(), replay.body());
        assertEquals("RELEASED", JsonPath.read(replay.body(), "$.status"));
        assertEquals(0, ((Number) JsonPath.read(get("/v1/inventory/SKU-REL-1").body(),
                "$.reservedQuantity")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox
                WHERE event_type = 'inventory.stock.released.v1' AND aggregate_id = ?
                """, Integer.class, reservationId));
        String releasedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE event_type = 'inventory.stock.released.v1' AND aggregate_id = ?
                """, String.class, reservationId);
        assertTrue(releasedPayload.contains("CUSTOMER_CANCELLED"));
    }

    @Test
    void validationUnknownStockInsufficientStockAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/inventory/reservations"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"orderId":"ord_x","lines":[{"sku":"SKU-X","quantity":1}]}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = post("/v1/inventory/reservations", "res-invalid-1", "corr-invalid-1", """
                {"orderId":"","lines":[]}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unknown = post("/v1/inventory/reservations", "res-unknown-1", "corr-unknown-1", """
                {"orderId":"ord_unknown_1","lines":[{"sku":"SKU-MISSING","quantity":1}]}
                """);
        assertEquals(404, unknown.statusCode(), unknown.body());
        assertEquals("STOCK_ITEM_NOT_FOUND", JsonPath.read(unknown.body(), "$.code"));

        assertEquals(200, post("/v1/inventory/adjustments", "adj-ins-1", "corr-adj-ins-1", """
                {"sku":"SKU-INS-1","delta":3,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());
        HttpResponse<String> tooMuch = post("/v1/inventory/reservations", "res-ins-1", "corr-res-ins-1", """
                {"orderId":"ord_ins_1","lines":[{"sku":"SKU-INS-1","quantity":4}]}
                """);
        assertEquals(409, tooMuch.statusCode(), tooMuch.body());
        assertEquals("INSUFFICIENT_STOCK", JsonPath.read(tooMuch.body(), "$.code"));

        HttpResponse<String> reserve = post("/v1/inventory/reservations", "res-ins-2", "corr-res-ins-2", """
                {"orderId":"ord_ins_2","lines":[{"sku":"SKU-INS-1","quantity":2}]}
                """);
        assertEquals(201, reserve.statusCode(), reserve.body());
        HttpResponse<String> badAdjust = post("/v1/inventory/adjustments", "adj-ins-2", "corr-adj-ins-2", """
                {"sku":"SKU-INS-1","delta":-2,"reason":"DAMAGE","actorRef":"admin_synthetic"}
                """);
        assertEquals(409, badAdjust.statusCode(), badAdjust.body());
        assertEquals("INSUFFICIENT_STOCK", JsonPath.read(badAdjust.body(), "$.code"));

        HttpResponse<String> notFoundStock = get("/v1/inventory/SKU-MISSING");
        assertEquals(404, notFoundStock.statusCode(), notFoundStock.body());
        assertEquals("STOCK_ITEM_NOT_FOUND", JsonPath.read(notFoundStock.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("inventory-service"));
    }

    @Test
    void concurrentReservationsDoNotOversell() throws Exception {
        assertEquals(200, post("/v1/inventory/adjustments", "adj-conc-1", "corr-adj-conc-1", """
                {"sku":"SKU-CONC-1","delta":1,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}
                """).statusCode());

        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        try (ExecutorService executor = Executors.newFixedThreadPool(2)) {
            List<Future<Integer>> futures = new ArrayList<>();
            for (int i = 0; i < 2; i++) {
                int index = i;
                futures.add(executor.submit(() -> {
                    ready.countDown();
                    start.await();
                    HttpResponse<String> response = post("/v1/inventory/reservations",
                            "res-conc-" + index, "corr-conc-" + index, """
                                    {"orderId":"ord_conc_%d","lines":[{"sku":"SKU-CONC-1","quantity":1}]}
                                    """.formatted(index));
                    return response.statusCode();
                }));
            }
            ready.await();
            start.countDown();
            int created = 0;
            int conflicts = 0;
            for (Future<Integer> future : futures) {
                int status = future.get();
                if (status == 201) {
                    created++;
                } else if (status == 409) {
                    conflicts++;
                }
            }
            assertEquals(1, created);
            assertEquals(1, conflicts);
        }
        HttpResponse<String> stock = get("/v1/inventory/SKU-CONC-1");
        assertEquals(1, ((Number) JsonPath.read(stock.body(), "$.onHandQuantity")).intValue());
        assertEquals(1, ((Number) JsonPath.read(stock.body(), "$.reservedQuantity")).intValue());
        assertEquals(0, ((Number) JsonPath.read(stock.body(), "$.availableQuantity")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM reservation_lines WHERE sku = 'SKU-CONC-1'
                """, Integer.class));
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.noBody())
                .build());
    }

    private HttpResponse<String> delete(String path, String idempotencyKey, String correlationId) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .DELETE()
                .build());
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

 **"The inspector's big four-question checklist — with a REAL PostgreSQL started by Testcontainers."**

 Four test methods:
 1. **`adjustmentReservationCommitLifecycleAndIdempotencyWork`** — **The long test.** Adjust (add 10 stock) → replay (same key) → conflict (different body) → reserve 3 → replay reserve (same res_id) → conflict reserve → check outbox rows (adjusted + reserved) → commit → replay commit → try release committed (should 409).
 2. **`releaseRestoresAvailabilityAndIsIdempotent`** — Adjust (add 5) → reserve 2 → release (200, status RELEASED, available back to 5) → replay release (200, still RELEASED, no double release) → check outbox released event.
 3. **`validationUnknownStockInsufficientStockAndHealthContractsWork`** — Missing header (400) → empty body (400) → unknown SKU (404) → reserve more than available (409 INSUFFICIENT_STOCK) → adjust that would go negative (409 INSUFFICIENT_STOCK) → GET missing SKU (404) → live/ready/info (200).
 4. **`concurrentReservationsDoNotOversell`** — **The star test.** Two threads fire two HTTP requests at the exact same moment for the last unit. **Exactly one 201, one 409.** Check final stock: on_hand=1, reserved=1, available=0. Check DB: 1 reservation_line.

### 🧒 How Testcontainers is set up

Same as order-service (guide 02). **One magic box** (`postgres:18.7`), started **once** before tests, wired into Spring via `@DynamicPropertySource`, closed **after** all tests. **One box, one Flyway migration, four tests share it.**

### 🧒 The star test — `concurrentReservationsDoNotOversell`

 **🧒 Kid explanation of the concurrency pattern:**

 1. **Adjust stock**: SKU-CONC-1 gets **1 unit**.
 2. **Create a `CountDownLatch ready = new CountDownLatch(2)`** — a gate that says "wait until 2 threads are ready."
 3. **Create a `CountDownLatch start = new CountDownLatch(1)`** — a gate that says "wait until I say GO."
 4. **Start 2 threads** (via `ExecutorService`). Each thread: **wait for both to be ready** (countdown ready) → **wait for GO** (await start) → **fire POST /reservations** → **return the HTTP status code**.
 5. **Main thread**: **wait for ready** (both threads at the gate) → **countDown start** (say GO!).
 6. **Now both threads fire simultaneously** — the exact race we want to test.
 7. **Collect futures**: count how many got 201 and how many got 409.
 8. **Assert**: exactly **1** created, exactly **1** conflict. **NEVER two 201s. NEVER two 409s.**
 9. **Check final stock**: `on_hand=1, reserved=1, available=0`. **Consistent.** If two 201s had happened, `reserved` would be 2 — but `on_hand` is 1, **the CHECK constraint would have blocked it**. So the DB **physically cannot** let two 201s succeed.
 10. **Check DB**: 1 reservation_line. **Not 2.**

 **🧠 Forever memory hook:** *"Latch `ready` says 'we're both at the gate.' Latch `start` says 'GO!'"* Then **assert 1 created + 1 conflict**. This is the **classic concurrency test pattern**.

### 🧒 Line-by-line explanation of Test 1 (the long test — highlights)

| Line | What it means | Kid explanation |
|---|---|---|
| `post("/v1/inventory/adjustments", "adj-life-1", ...)` | Adjust +10. | "Add 10 to SKU-LIFE-1." |
| `assertEquals(200, adjust.statusCode())` | Expect 200. | "OK." |
| `assertEquals(10, onHandQuantity)` | 10 on hand. | "Stock is 10." |
| `assertEquals(0, reservedQuantity)` | 0 reserved. | "Nothing reserved yet." |
| `assertEquals(10, availableQuantity)` | 10 available. | "All free." |
| `assertEquals("corr-adj-1", X-Correlation-Id)` | Tag echoed. | "Tag came back." |
| `adjustReplay = post(...same...)` | Same key, same body. | "Retry adjust." |
| `assertEquals(10, onHandQuantity)` | Still 10. | "No double-add." |
| `adjustConflict = post(...delta:99...)` | Same key, different body. | "Same key, different delta." |
| `assertEquals(409, ...)` | 409. | "Conflict." |
| `assertEquals("IDEMPOTENCY_KEY_REUSED", ...)` | Error code. | "Correct code." |
| `reserve = post(..., qty:3)` | Reserve 3. | "Hold 3 for order 1." |
| `assertEquals(201, ...)` | 201. | "Created." |
| `reservationId.startsWith("res_")` | Prefix. | "Starts with `res_`." |
| `assertEquals("HELD", ...)` | Status HELD. | "Traffic light = HELD." |
| `assertNotNull(expiresAt)` | Deadline set. | "Deadline is set." |
| `stockAfterReserve = get(...)` | Check stock. | "What's the stock now?" |
| `onHand=10, reserved=3, available=7` | Math correct. | "10 on hand, 3 reserved, 7 free." |
| `reserveReplay = post(...same...)` | Same key, same body. | "Retry reserve." |
| `assertEquals(reservationId, ...)` | Same reservation ID. | "Same reservation — no double-reserve." |
| `reservedQuantity == 3` | Still 3 reserved. | "Not 6! Idempotency works." |
| `reserveConflict = post(...qty:4...)` | Same key, different qty. | "Same key, different quantity." |
| `assertEquals(409, ...)` | 409. | "Conflict." |
| `assertEquals("IDEMPOTENCY_KEY_REUSED", ...)` | Error code. | "Correct code." |
| `assertTrue(reservedPayload.contains("SKU-LIFE-1"))` | Payload has SKU. | "Outbox note has SKU." |
| `assertTrue(reservedPayload.contains("ord_life_1"))` | Payload has order. | "Outbox note has order." |
| `commit = postNoBody(.../commit)` | Commit. | "Payment succeeded." |
| `assertEquals(200, ...)` | 200. | "OK." |
| `assertEquals("COMMITTED", ...)` | Status COMMITTED. | "Traffic light = COMMITTED." |
| `stockAfterCommit.onHand == 7` | On hand reduced. | "7 on shelf (was 10, sold 3)." |
| `stockAfterCommit.reserved == 0` | Reserved reduced. | "0 reserved (was 3, sold 3)." |
| `stockAfterCommit.available == 7` | Available = 7. | "7 free (still same — the 3 were never free)." |
| `commitReplay = postNoBody(...)` | Retry commit. | "Retry commit." |
| `assertEquals("COMMITTED", ...)` | Still COMMITTED. | "Idempotent." |
| `releaseCommitted = delete(...)` | Try release committed. | "Try to un-sell." |
| `assertEquals(409, ...)` | 409. | "Illegal traffic light move." |
| `assertEquals("RESERVATION_STATE_CONFLICT", ...)` | Error code. | "Correct code." |

### 🧒 Test 2 highlights — `releaseRestoresAvailabilityAndIsIdempotent`

- Adjust +5 → reserve 2 → release (200, `RELEASED`) → **check stock: on_hand=5, reserved=0** → replay release (200, still `RELEASED`) → **check stock: reserved still 0** → **check outbox: 1 released event** → check reason `CUSTOMER_CANCELLED`.

### 🧒 Test 3 highlights — `validationUnknownStockInsufficientStockAndHealthContractsWork`

- Missing header → 400 `MISSING_HEADER`.
- Empty body → 400 `VALIDATION_ERROR`.
- Unknown SKU → 404 `STOCK_ITEM_NOT_FOUND`.
- Reserve 4 with 3 available → 409 `INSUFFICIENT_STOCK`.
- Reserve 2 (works) → adjust -2 on stock with reserved=2 → 409 `INSUFFICIENT_STOCK` (would go negative).
- GET missing SKU → 404.
- `/health/live` → 200 UP.
- `/health/ready` → 200 UP (DB reachable).
- `/actuator/info` → 200, contains `inventory-service`.

### 🧒 Test 4 — the star test — `concurrentReservationsDoNotOversell`

Already explained in detail above. **The Oversell Dragon is dead.** 🐉

 **🧠 Forever memory hook:** *"4 tests: long (lifecycle), release (restore), validation (errors), concurrency (dragon)."*

 **🎯 Why a REAL PostgreSQL and not H2?** Because **`FOR UPDATE` semantics, CHECK constraints, `TIMESTAMPTZ`, `JSONB`, `BIGSERIAL`, and — most importantly — row lock behavior under concurrency** are all **PostgreSQL-specific**. An H2 test would pass **without actually testing the lock**. Testcontainers runs the **exact same PostgreSQL 18.7** you'll use in production. **The concurrency test only means something against real PostgreSQL.**

---

## 📄 File: `services/inventory-service/src/test/java/com/example/ecommerce/inventory/ReservationStatusTest.java`

Full path: `$APP_ROOT/services/inventory-service/src/test/java/com/example/ecommerce/inventory/ReservationStatusTest.java`

```java
package com.example.ecommerce.inventory;

import com.example.ecommerce.inventory.domain.ReservationStatus;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class ReservationStatusTest {
    @Test
    void lifecycleAllowsOnlyHeldToTerminalTransition() {
        assertTrue(ReservationStatus.HELD.canCommit());
        assertTrue(ReservationStatus.HELD.canRelease());
        assertFalse(ReservationStatus.COMMITTED.canCommit());
        assertFalse(ReservationStatus.RELEASED.canRelease());
        assertTrue(ReservationStatus.COMMITTED.isTerminal());
        assertTrue(ReservationStatus.RELEASED.isTerminal());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The unit test for the traffic light — no database, no HTTP, just pure logic. 6 assertions: 2 allowed, 2 forbidden, 2 terminal checks."**

 Allowed: `HELD.canCommit()` ✅, `HELD.canRelease()` ✅.
 Forbidden: `COMMITTED.canCommit()` ❌, `RELEASED.canRelease()` ❌.
 Terminal: `COMMITTED.isTerminal()` ✅, `RELEASED.isTerminal()` ✅.

 **🧠 Forever memory hook:** *"2 allowed, 2 forbidden, 2 terminal."* Six assertions. Fast (no Docker). **The pure-logic unit test.**

---

# 5. Wrapper Files and Generated Lock Files — 🔑 The Golden Key, Again

Copy wrapper files from the verified `order-service` (or `catalog-service`):

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

mkdir -p "$APP_ROOT/services/inventory-service/gradle/wrapper"
cp "$APP_ROOT/services/order-service/gradlew" "$APP_ROOT/services/inventory-service/gradlew"
cp "$APP_ROOT/services/order-service/gradlew.bat" "$APP_ROOT/services/inventory-service/gradlew.bat"
cp "$APP_ROOT/services/order-service/gradle/wrapper/gradle-wrapper.jar" \
   "$APP_ROOT/services/inventory-service/gradle/wrapper/gradle-wrapper.jar"
chmod +x "$APP_ROOT/services/inventory-service/gradlew"
```

### 🧒 What are these commands? (Analogy)

 **"The 'copy the golden key from the kitchen to the warehouse' commands."**

 Same as guide 02. `gradlew`, `gradlew.bat`, `gradle-wrapper.jar` are **binary/script files** (can't be pasted as text). Copy them from `order-service` (already verified). `chmod +x` gives the Unix script **permission to run**.

The wrapper properties file shown above pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

### 🧒 Same golden key, same fingerprint

 **"All three shops use Gradle 9.9.4 and check its fingerprint `b2e948...`. The family promise — no drift."**

Generate and commit the lock files by running the first build with `--write-locks`:

```text
services/inventory-service/gradle.lockfile
services/inventory-service/settings-gradle.lockfile
```

### 🧒 The lockfile photos

 **"Photos of every dependency version. Committed to Git. Next time, Gradle uses the exact same versions — no surprises."**

---

# 6. Pre-Build Sanity Checks — 🚦 The Pre-Flight Checklist

```bash
APP_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/services/inventory-service/settings.gradle"
test -s "$APP_ROOT/services/inventory-service/build.gradle"
test -s "$APP_ROOT/services/inventory-service/src/main/resources/db/migration/V1__create_inventory_schema.sql"
test -s "$APP_ROOT/services/inventory-service/src/test/java/com/example/ecommerce/inventory/InventoryServiceIntegrationTests.java"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/inventory-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/inventory-service/settings.gradle"
grep -q "spring-boot-starter-flyway" "$APP_ROOT/gradle/libs.versions.toml"
```

All `settings.gradle` files must be non-empty. Do not create tests under `src/main/test`.

### 🧒 What each check proves

| Check | What it proves | Kid explanation |
|---|---|---|
| `test -s settings.gradle` | Exists, non-empty. | "The warehouse cover page has stuff." |
| `test -s build.gradle` | Same. | "The to-do card has stuff." |
| `test -s V1__...sql` | Migration file exists. | "The librarian's sheet is there." |
| `test -s ...Tests.java` | Test file exists in **right** path. | "The inspector's checklist is in the right drawer." |
| `grep -q includeBuild(...)` | Links the rulebook. | "Cover page links the rulebook." |
| `grep -q create('libs')` | Creates the `libs` catalog. | "Cover page creates the parts list." |
| `grep -q spring-boot-starter-flyway` | Flyway starter present (the Lesson 1 fix from guide 02). | "Parts list has the 'run the librarian' piece." |

 **🧠 Forever memory hook:** *"Four files must be non-empty, two links must exist, one fix must be present."*

---

# 7. Complete Validation Commands — 🎬 The Grand Performance

Set Temurin 21 and run from the inventory-service directory:

```bash
WORKSPACE="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/inventory-service"

java -version
./gradlew --no-daemon --console=plain --version
./gradlew --no-daemon --console=plain --write-locks clean build
```

Docker must be running because Testcontainers starts `postgres:18.7`.

 **🧒 Kid explanation of the commands:**
 - **`export JAVA_HOME=...`** — "Use this Java."
 - **`cd .../inventory-service`** — "Go into the warehouse."
 - **`java -version`** — "Confirm Java 21."
 - **`./gradlew --version`** — "Confirm Gradle 9.9.4."
 - **`./gradlew --write-locks clean build`** — "Turn the golden key, take the photos, clean the room, build everything."
 - **"Docker must be running"** — "Turn on the magic box host."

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

InventoryServiceIntegrationTests > validationUnknownStockInsufficientStockAndHealthContractsWork() PASSED
InventoryServiceIntegrationTests > concurrentReservationsDoNotOversell() PASSED
InventoryServiceIntegrationTests > releaseRestoresAvailabilityAndIsIdempotent() PASSED
InventoryServiceIntegrationTests > adjustmentReservationCommitLifecycleAndIdempotencyWork() PASSED
ReservationStatusTest > lifecycleAllowsOnlyHeldToTerminalTransition() PASSED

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
 - Five `... PASSED` lines — "All five tests passed."
 - `:check` — "All quality gates passed."
 - `:build` — "Whole build done."
 - `:jacocoTestReport` — "Coverage report generated."
 - `BUILD SUCCESSFUL` — "🎉 Done."

Run repository root automation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all three services (`catalog-service`, `order-service`, `inventory-service`) build and test successfully.

 **🧒 Kid translation:** "Walk to the front door. Check all three golden keys. Build all three shops. Test all three shops. **Everyone must be green.**"

## Manual local run and smoke test

Start PostgreSQL 18.7 for inventory:

```bash
docker run --rm -d --name ecom-inventory-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=inventory \
  -e POSTGRES_USER=inventory \
  -e POSTGRES_PASSWORD=inventory \
  postgres:18.7
```

Run the service (terminal 1):

```bash
cd "$APP_ROOT/services/inventory-service"
DB_URL=jdbc:postgresql://localhost:5432/inventory \
DB_USERNAME=inventory \
DB_PASSWORD=inventory \
./gradlew --no-daemon bootRun
```

Smoke test (terminal 2) — create stock, check stock, reserve, commit, release another reservation:

```bash
curl -i http://localhost:8080/health/live
curl -i http://localhost:8080/health/ready

curl -i -X POST http://localhost:8080/v1/inventory/adjustments \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-adjust-001' \
  -H 'X-Correlation-Id: local-inventory-1' \
  -d '{"sku":"SKU-001","delta":10,"reason":"INITIAL_STOCK","actorRef":"admin_synthetic"}'

curl -i http://localhost:8080/v1/inventory/SKU-001

curl -i -X POST http://localhost:8080/v1/inventory/reservations \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-res-001' \
  -H 'X-Correlation-Id: local-inventory-2' \
  -d '{"orderId":"ord_demo_001","lines":[{"sku":"SKU-001","quantity":2}]}'
```

Expected:

- adjustment returns `200`, `onHandQuantity: 10`, `reservedQuantity: 0`, `availableQuantity: 10`
- reservation returns `201`, `reservationId` starting `res_`, `status: HELD`
- stock GET returns `onHandQuantity: 10`, `reservedQuantity: 2`, `availableQuantity: 8`

Commit and release examples:

```bash
curl -i -X POST http://localhost:8080/v1/inventory/reservations/<RESERVATION_ID>/commit \
  -H 'Idempotency-Key: demo-commit-001' \
  -H 'X-Correlation-Id: local-inventory-3'

curl -i -X DELETE 'http://localhost:8080/v1/inventory/reservations/<OTHER_RESERVATION_ID>?reason=CUSTOMER_CANCELLED' \
  -H 'Idempotency-Key: demo-release-001' \
  -H 'X-Correlation-Id: local-inventory-4'
```

Verify outbox rows:

```bash
docker exec -i ecom-inventory-postgres psql -U inventory -d inventory -c \
  "select event_type, aggregate_id, published_at from outbox order by created_at;"
```

Cleanup:

```bash
docker rm -f ecom-inventory-postgres
```

### 🧒 Kid explanation of the smoke test

 **🧒 Step-by-step:**
 1. **"Turn on a local database."** The `docker run` starts PostgreSQL 18.7 on port 5432 with db/user/password = `inventory`.
 2. **"Open the warehouse."** `bootRun` with `DB_URL/DB_USERNAME/DB_PASSWORD` env vars. Flyway runs `V1` and creates all 5 tables.
 3. **"Ring the doorbells."** `/health/live` and `/health/ready` should both say UP.
 4. **"Add stock first."** `curl -X POST /v1/inventory/adjustments` with `delta: 10` → adds 10 boxes to SKU-001.
 5. **"Check the stock."** `curl /v1/inventory/SKU-001` → `onHandQuantity: 10, reservedQuantity: 0, availableQuantity: 10`.
 6. **"Reserve 2."** `curl -X POST /v1/inventory/reservations` with `Idempotency-Key: demo-res-001` → returns `res_...`, `HELD`, `expiresAt`.
 7. **"Check the stock again."** Should be `onHand: 10, reserved: 2, available: 8`.
 8. **"Commit or release."** Use the returned `reservationId` in `.../commit` OR in `DELETE ...?reason=CUSTOMER_CANCELLED`.
 9. **"Peek in the out-tray."** `psql -c "select event_type, aggregate_id, published_at from outbox"` → shows `stock.adjusted.v1`, `stock.reserved.v1`, and (if released) `stock.released.v1`.

 **🧠 Forever memory hook:** *"Live → Ready → Adjust → Check → Reserve → Commit/Release → Peek in out-tray."* Seven steps. **Add stock FIRST** — you can't reserve stock that doesn't exist.

## Optional Docker build (from repository root)

```bash
cd "$APP_ROOT"
docker build -f services/inventory-service/Dockerfile -t ecom-inventory-service:dev .
```

Temurin image tags are not yet digest-pinned; verify and record digests before treating Docker build as course evidence.

 **🧒 Kid explanation:** "Build the shipping box. **Not yet trusted** until we pin the base image digests (the fingerprints of the JDK and JRE images)."

---

# 8. Reusable Pattern for the Remaining Services — 🧰 The Family's Recipe Book

Status after this reference:

| Service | Store / migration | Package root | Key events / scope |
|---|---|---|---|
| `catalog-service` | DynamoDB table `ecom-catalog-<env>`; IaC + data scripts, **no Flyway** | `com.example.ecommerce.catalog` | Existing bootstrap skeleton. Next slice: Product API, DynamoDB conditional SKU uniqueness, outbox, `catalog.product.created/updated/archived.v1` |
| `order-service` | PostgreSQL `orders`, Flyway | `com.example.ecommerce.order` | Existing first slice in reference MD: create/get/cancel order + outbox rows |
| `inventory-service` | PostgreSQL `inventory`, Flyway | `com.example.ecommerce.inventory` | **This reference:** stock levels, HELD reservation, commit/release, adjustments, outbox rows, concurrency proof |
| `payment-service` | PostgreSQL `payments`, Flyway | `com.example.ecommerce.payment` | Payment transaction anti-corruption layer; `payments.payment.authorized/captured/failed/refunded.v1`; no card data, provider hosted/sandbox only |
| `invoice-service` | PostgreSQL `invoices` + S3-compatible object storage, Flyway | `com.example.ecommerce.invoice` | `invoices.invoice.upload_requested/processed/failed.v1`; presigned upload/download, quarantine, no document bytes in DB |
| `audit-service` | PostgreSQL `audit` monthly partitions, Flyway | `com.example.ecommerce.audit` | Append-only `audit_records`; consumes all business topics; no write API; archive deferred |
| `notification-service` | PostgreSQL `notifications`, Flyway | `com.example.ecommerce.notification` | Delivery attempts/retries; `notifications.notification.sent/failed.v1`; synthetic contact table |
| `analytics-service` | PostgreSQL read models, Flyway | `com.example.ecommerce.analytics` | Read-only query API; Flink owns projections; no direct consumer in Flink profile |

### 🧒 Kid translation of the table

 **🧒 The family has 8 shops total. Here's the plan:**
 - **catalog-service** (guide 01, done) — toy catalogue. Uses **DynamoDB**, no Flyway.
 - **order-service** (guide 02, done) — ordering. Uses **PostgreSQL + Flyway**.
 - **inventory-service** (this guide, done) — warehouse. Uses **PostgreSQL + Flyway**. Has **stock cards, HELD stickers, commit/release, adjustments, oversell proof**.
 - **payment-service** (next) — money. Uses **PostgreSQL + Flyway**. **No real card data** — use a synthetic sandbox provider.
 - **invoice-service** — PDF receipts. Uses **PostgreSQL + S3-compatible object storage** (for the PDFs, not in the DB).
 - **audit-service** — an append-only diary. Consumes **all** business events, never writes its own.
 - **notification-service** — emails/SMS (synthetic contacts). Uses **PostgreSQL + Flyway**.
 - **analytics-service** — read-only reports. Uses **PostgreSQL + Flyway**. **Flink** owns the projections.

## Step-by-Step Recipe for Each New Service

1. **Check dependencies first.** If a new library is needed, add exact version/library alias to root `gradle/libs.versions.toml`; never hardcode versions in service `build.gradle`. Keep candidate rows honest until proven.
2. **Create service directory:** `services/<service-name>/src/main/java/com/example/ecommerce/<package>/` and `services/<service-name>/src/test/java/com/example/ecommerce/<package>/`.
3. **Copy wrapper files** (`gradlew`, `gradlew.bat`, `gradle-wrapper.jar`, `gradle-wrapper.properties`) from an existing verified service. Never leave `settings.gradle` empty.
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
5. **Copy `build.gradle` pattern** with shared plugins:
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
6. **Reuse service plumbing verbatim, changing packages/names only:** main class, correlation ID filter, `/health/live` + dependency-backed `/health/ready`, RFC 9457 Problem Details handler, injectable UTC `Clock`, configuration profiles with env-var overrides, tests under `src/test`.
7. **PostgreSQL services:** depend on `spring-boot-starter-flyway`, `postgresql-jdbc`, `flyway-core`, `flyway-database-postgresql`; put `V1__...sql` in `src/main/resources/db/migration`; one schema per service; write outbox in the same transaction.
8. **Concurrency invariants:** lock rows with `SELECT ... FOR UPDATE` in deterministic order; add DB CHECK/UNIQUE constraints as a second line of defence; prove concurrent requests in tests (see inventory oversell test).
9. **Idempotency:** required `Idempotency-Key` header on unsafe commands; store key + request hash; replay returns same result; different payload with same key returns `409 IDEMPOTENCY_KEY_REUSED`.
10. **Tests:** real `postgres:18.7` Testcontainer via `@DynamicPropertySource`; test happy path, idempotency, validation, conflicts, outbox rows (`payload::jsonb`), health endpoints, concurrency where relevant; stop container in `@AfterAll`.
11. **Docs + Dockerfile:** service README with scope/smoke commands/deferred items; non-root Dockerfile built from repository root; update root README/structure docs when adding services (`scripts/*` auto-discover `services/*/gradlew`).
12. **Validation gate:** `--write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh`; verify no residual containers/volumes/networks; save evidence and update governance/course files.
13. **Keep deferred items explicit:** security/JWT/scopes/object-level authorization, outbox Kafka relay, cross-service saga calls, expiry workers, pagination/history endpoints, UI, cloud deployment and Docker digest pinning must not be claimed until implemented and tested.

### 🧒 Kid translation of the 13-step recipe

 **🧒 "How to build the next shop — the family's 13-step recipe":**
 1. **"Check the parts list."** Need a new part? Add it to `libs.versions.toml` first.
 2. **"Make the folder."** Create `services/<name>/src/main/java/...` and `.../src/test/java/...`.
 3. **"Copy the golden key."** Same Gradle wrapper files as before.
 4. **"Copy the cover page."** Same `settings.gradle`, change `rootProject.name`.
 5. **"Copy the to-do card."** Same three plugins, add service-specific dependencies.
 6. **"Reuse the plumbing."** Same 6 files: main class, `CorrelationIdFilter`, `PlatformHealthController`, `ProblemDetailsExceptionHandler`, `ClockConfig`, `application*.yml`. **Change package names.**
 7. **"PostgreSQL shops:"** Add Flyway starter (**the fix!**), PostgreSQL driver, Flyway core + PG. Create `V1__...sql`. **Never share schemas. Always write outbox in same transaction.**
 8. **"Concurrency invariants:"** `SELECT ... FOR UPDATE` + sorted SKUs + CHECK constraints. **Prove concurrent requests in tests.** (This is the new step from guide 03!)
 9. **"Idempotency:"** Required `Idempotency-Key` on unsafe commands. **Same key + same body = same response. Same key + different body = 409.**
 10. **"Tests:"** Real `postgres:18.7` Testcontainer. Happy path + idempotency + validation + errors + outbox + health + **concurrency**. `@AfterAll` stops the container.
 11. **"Docs + Dockerfile:"** Service README. Non-root Dockerfile. Update root docs.
 12. **"Validation gate:"** Run the 4 root checks. Save evidence.
 13. **"Be honest about what's missing."** Security, Kafka relay, saga, expiry worker, UI, cloud, Docker digests — all labelled as **not implemented** until their own slices.

 **🧠 Forever memory hook:** *"13 steps: parts → folder → key → cover → card → plumbing → Postgres → concurrency → idempotency → tests → docs → validate → honesty."* The **new steps** from guide 03: **(8) concurrency invariants** and **(9) idempotency as a checklist item** (they were implied in guide 02 but now explicit).

## Generic PostgreSQL Service Build Dependencies Template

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

 **🧒 Kid explanation:** "Copy this to every new PostgreSQL shop. Only change the `description` line. **Do not remove the Flyway starter** — that's the Lesson 1 fix from guide 02."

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

## Suggested Next Order

1. `order-service` security slice (OAuth2 resource server/JWT/scopes/ownership) and outbox Kafka relay + schema compatibility.
2. `inventory-service` security slice and automatic expiry worker for HELD reservations.
3. `payment-service` anti-corruption layer with synthetic sandbox only, no card data (if provider integration is unavailable, implement normalized state machine and stub boundary honestly).
4. `audit-service` append-only consumer, then `invoice-service` (object-storage presigned workflow), `notification-service`, `analytics-service`.
5. `catalog-service` product API with DynamoDB access-pattern tests and outbox.
6. Kafka/Confluent integration slice and local compose integration.

### 🧒 Kid translation of "what's next"

 **🧒 "What's next in the family plan":**
 1. **"Add a security guard to the kitchen + hire the messenger."** (Order-service JWT + Kafka relay.)
 2. **"Add a security guard to the warehouse + a clock-check for old stickers."** (Inventory-service JWT + expiry worker.)
 3. **"Open the money counter."** (`payment-service` — synthetic sandbox only, no real card data.)
 4. **"Hire the diary keeper + finish the PDF shop + send emails + build reports."** (`audit-service`, `invoice-service`, `notification-service`, `analytics-service`.)
 5. **"Finish the toy catalogue."** (`catalog-service` product API — DynamoDB access-pattern tests.)
 6. **"Bring in the real Kafka and run everything in compose."** (Kafka/Confluent integration slice.)

---

## 🎬 Final Mermaid — The Whole Inventory-Service Story in One Memorable Picture

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph STORY["📖 THE STORY OF INVENTORY-SERVICE"]
        A["👷 Admin adjusts stock<br/>(+10 or -3)"]
        B["📖 Stock card:<br/>on_hand, reserved, available"]
        C["🧑 Order service says<br/>'Reserve 2 for order X'"]
        D["🔒 Lock stock rows<br/>(sorted SKU order)"]
        E{"available >= qty?"}
        F["✅ 201 Created<br/>HELD sticker + expires_at"]
        G["🐉 409 INSUFFICIENT_STOCK<br/>Oversell dragon wins?<br/>NO — dragon DEFEATED"]
        H["🎉 Payment succeeded<br/>→ commit"]
        I["↩️ Customer cancelled<br/>→ release"]
        J["📖 on_hand -= qty<br/>reserved -= qty"]
        K["📖 on_hand unchanged<br/>reserved -= qty<br/>available += qty"]
        L["🎫 Outbox:<br/>stock.adjusted/reserved/released.v1"]
        M["⏳ Future: expiry worker<br/>(reads expires_at)"]
        N["⏳ Future: Kafka relay<br/>(delivers outbox)"]"f"

        A --> B
        C --> D
        D --> E
        E -->|"yes"| F
        E -->|"no"| G
        F --> H
        F --> I
        H --> J
        I --> K
        F --> L
        A --> L
        I --> L
        F -.-> M
        L -.-> N
    end

    subgraph LESSONS["⚠️ THE 8 TRUTHS"]
        T1["1. No new parts needed<br/>(order-service added them)"]
        T2["2. spring-boot-starter-flyway<br/>IS REQUIRED"]
        T3["3. FOR UPDATE + sorted SKUs<br/>+ CHECK constraint<br/>= dragon dead"]
        T4["4. HELD → COMMITTED or RELEASED<br/>2 terminal states"]
        T5["5. Idempotency-Key<br/>on reserve + adjust"]
        T6["6. expires_at stored,<br/>no expiry worker yet"]
        T7["7. Use bootRun, not run<br/>Docker for tests"]
        T8["8. serialVersionUID = 1L<br/>on every exception"]
    end

    F -.->|"avoid"| LESSONS

    classDef story fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef good fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef bad fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef future fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C,stroke-dasharray: 5 5;

    class A,B,C,D,E,F,H,I,J,K story;
    class G bad;
    class L,M,N future;
    class T1,T2,T3,T4,T5,T6,T7,T8 bad;
```

---

## 🎓 The Five Forever Lessons From This Guide

 **If you remember only five things from this entire document, remember these:**

 1. **🃏 The stock card (`stock_items`).** Three numbers per SKU: `onHand`, `reserved`, `available = onHand - reserved`. **The whole warehouse in one equation.**
 2. **🟡 The HELD sticker (`reservations`).** Temporary promise + deadline (`expiresAt = now + 15 min`). Commit = sold. Release = "never mind." **Two terminal states, two legal moves out of HELD.**
 3. **🐉 The Oversell Dragon's death (`FOR UPDATE` + sorted SKUs + CHECK).** Lock the row before reading; sort SKUs alphabetically to avoid deadlock; the DB CHECK constraint (`reserved <= on_hand`) is the last line of defense. **Proven by the concurrency test (1 × 201 + 1 × 409).**
 4. **🧾 The receipt number (`Idempotency-Key`).** Same key + same body = same response. Same key + different body = `409 IDEMPOTENCY_KEY_REUSED`. **Applies to reserve and adjust.**
 5. **🎫 The carbon-copy out-tray (`outbox`).** Written in the **same `@Transactional` method** as the stock change. Three events: `stock.reserved.v1` (per line), `stock.released.v1` (per line), `stock.adjusted.v1` (single). **No `stock.committed.v1` — silent transition, honest.**

 **🧠 The sentence to tattoo on your brain:**
 *"Stock card. HELD sticker. Commit or release. Adjustment. Oversell dragon. Lock, sorted SKU, CHECK. Three events: reserved, released, adjusted. Receipt number. Carbon-copy out-tray."*

---

## 🏁 The End of the Guide — What You Have Built

You have now:
- ✅ **Opened the third shop** (`inventory-service`) with all 8 rooms: `api/`, `config/`, `domain/`, `outbox/`, `repository/`, `service/`, `web/`, `resources/db/migration/`.
- ✅ **Written the first inventory Flyway migration** (`V1__create_inventory_schema.sql`) with **5 tables** (`stock_items`, `reservations`, `reservation_lines`, `stock_adjustments`, `outbox`), **4 indexes**, and **the critical CHECK constraint** (`reserved_quantity <= on_hand_quantity`).
- ✅ **Implemented stock card** — `StockItem` with `availableQuantity() = onHandQuantity - reservedQuantity`.
- ✅ **Implemented HELD reservations** — with `expires_at = now + TTL` (default 15 min from config).
- ✅ **Implemented commit** — silent transition (on_hand AND reserved both reduce; no outbox).
- ✅ **Implemented release** — returns to available (only reserved reduces; writes outbox released event with reason).
- ✅ **Implemented adjustments** — admin adds/subtracts stock; validates `new_on_hand >= reserved`; creates stock card on first positive adjustment; writes outbox adjusted event.
- ✅ **Slayed the Oversell Dragon** — `FOR UPDATE` row locks + sorted SKU order (deadlock avoidance) + DB CHECK constraint. **Proven by the concurrency test: exactly one 201 + one 409.**
- ✅ **Implemented the ReservationStatus traffic light** — HELD → COMMITTED or RELEASED; two terminal states.
- ✅ **Implemented Idempotency-Key** — for reservations (by `(order_id, idempotency_key)` + request hash) and adjustments (by `idempotency_key` + request hash).
- ✅ **Upgraded `/health/ready`** to check the real PostgreSQL with `SELECT 1`.
- ✅ **Wrote 4 integration tests + 1 unit test** against a **real PostgreSQL 18.7** Testcontainer, **including the concurrency/oversell test**.
- ✅ **Wrote a two-stage Dockerfile** and a service README.
- ✅ **Documented 8 validated implementation truths** (no new parts needed, Flyway starter required, concurrency safety, state rules, idempotency, TTL stored/worker deferred, `bootRun` not `run`, `serialVersionUID = 1L`).
- ✅ **Prepared the 13-step recipe** for the next 5 PostgreSQL services.

**You are now ready to open the next shop — and the family recipe guarantees it will look, feel, build, and test exactly like `inventory-service`.** 🎉

 **🧒 The final kid summary:** "You have built **the stock card**, **the HELD sticker**, **the commit and release**, **the admin adjustment**, and **the dragon-slayer** (row lock + CHECK constraint). You have proven all of it against a **real PostgreSQL in Docker**, including **two simultaneous customers fighting for the last unit** — and the dragon lost. 🐉⚔️ **The warehouse is open!** 🏭"