# 📬 Catalog Service DynamoDB Outbox Relay to Kafka — The Catalog Desk, the Carbon-Copy Tray, and the Mailroom Clerk (Kid-Friendly Zero-Knowledge Master Guide)

 **Reference order:** 20 of creation log
 **Document file:** `04_APPLICATION/ecommerce-platform/docs/20-CATALOG-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md`
 **Service/scope:** catalog-service DynamoDB outbox relay/publisher -> `ecom.catalog.v1`
 **Slice:** Catalog-service transactional outbox relay that publishes existing DynamoDB outbox items written atomically with product mutations by reference `09` to Kafka topic `ecom.catalog.v1`. Uses the event envelope/schema subjects frozen in reference `19`.
 **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
 **Applied in actual repository:** YES — actual repository contains all files below and final validation passed on 2026-12-16
 **Predecessor references:** `19` contracts foundation; for later slices the immediately preceding numbered outbox/consumer slice
 **Successor in follow-up queue:** `21-ORDER-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md` then `22`–`65` in exact order.
 **Immutability rule:** this document and all earlier numbered `.md` files are immutable after apply. Any later contract/behavior change must be a new numbered reference and a new map log entry.

---

## 🌟 READ THIS FIRST — The Story of the Catalog Desk, the Carbon-Copy Tray, and the Mailroom Clerk (for kids and grown-ups who are brand new)

Once upon a time, the family opened **a catalog desk** — this is `catalog-service`. In guide 04 and 09, we gave the catalog desk a **special trick**: whenever a new toy arrives (or a toy is updated or archived), the desk **writes** the toy in its **big blue notebook** (DynamoDB) **AND** writes a **carbon-copy note** in a **special tray** — **in the same pen stroke**. That tray is the **outbox**.

**Why does the desk keep a tray?** Because the **mailroom** (Kafka) is a different building. If the desk tried to phone the mailroom directly after writing in the notebook, **what if the phone was busy?** The toy would be in the notebook but the mailroom would never hear about it. **Lost event.** The tray **solves this** — the note is always written **with** the toy, so the note **always exists** if the toy exists.

**But here's the problem:** The tray is **sitting there full of notes**. Nobody has **picked them up** yet. The mailroom has **never heard** about any of those toys. **Other shops** (the ordering shop, the inventory shop, the warehouse) — they're **waiting** for the news. **They can't know a toy exists until somebody tells them.**

**So we hire the MAILROOM CLERK.** That's this slice.

### 📬 The Four Things We Build in This Slice

**1. 🚶 The Mailroom Clerk (`CatalogOutboxRelay` — the poller)**

 **🧒 Imagine:** A friendly clerk walks back and forth between the **tray** and the **mailroom**, every **2 seconds** (the poll interval). On each round trip, the clerk:
 - **Walks to the tray** ("relay cycle").
 - **Picks up up to 50 notes** (the batch size).
 - **For each note:**
   1. **Takes it to the mailroom** (publishes to Kafka).
   2. **Waits for the mailroom to say "I got it!"** (synchronous send — blocks until broker ack).
   3. **Stamps the note "SENT"** (updates the outbox row: `PUBLISHED_AT`, `STATUS = PUBLISHED`).
 - **Walks back and waits** 2 more seconds.

 **The clerk is patient** — if the mailroom is **closed** (Kafka down), the clerk **waits** (up to 10 seconds — `send-timeout-ms`) and then says **"OK, I'll try again next cycle."** The note **stays in the tray** with `ATTEMPTS` bumped by 1 and `LAST_ERROR` set to what went wrong. **No panic. No lost notes.**

**2. 🎫 The Delivery Stamp (`PUBLISHED_AT` / `STATUS = PUBLISHED`)**

 **🧒 Imagine:** The mailroom has a **special stamp** the clerk only uses **after** the mailroom says "I got it!" **Never before.** That way, **no note is ever marked sent when it wasn't.**

 **The condition:** Only stamp if the note is **not already stamped** (`attribute_not_exists(PUBLISHED_AT)`). **Why?** Because if two clerks tried to send the same note at once, only the **first** stamp would "stick." **The second would fail silently.** **Idempotent.**

**3. 📮 The Envelope With Headers (`eventId`, `eventType`, `schemaSubject`, `correlationId`)**

 **🧒 Imagine:** Every note gets a **special envelope** with **four stamps on it**:
 - **`eventId`** — a **unique ID** for this note (so downstream can say "I've already seen this one" — dedupe).
 - **`eventType`** — what kind of note this is (`catalog.product.created.v1`).
 - **`schemaSubject`** — which schema shape it follows (`ecom.catalog.v1-catalog.product.created.v1-value`).
 - **`correlationId`** — the request that caused it (`corr-relay-1`).

 **The envelope headers travel WITH the note to Kafka.** Downstream services can read them **without parsing the JSON**. **Fast, reliable, traceable.**

**4. 🚫 The Topic Allow-List (`KafkaTopicResolver`)**

 **🧒 Imagine:** The mailroom has a **fixed list of mailboxes** (topics):
 - `catalog.` events → `ecom.catalog.v1` mailbox
 - `orders.` events → `ecom.orders.v1` mailbox
 - `inventory.` events → `ecom.inventory.v1` mailbox
 - `payments.` events → `ecom.payments.v1` mailbox
 - `invoices.` events → `ecom.invoices.v1` mailbox
 - `notifications.` events → `ecom.notifications.v1` mailbox
 - `analytics.` events → `ecom.analytics.v1` mailbox

 **If a note's event type doesn't match ANY of these prefixes**, the clerk **refuses** to make up a new mailbox (`IllegalArgumentException: No Kafka topic mapping for event type`). **The note fails.** It goes back to the tray with `ATTEMPTS++` and `LAST_ERROR = "No Kafka topic mapping..."`. After `maxAttempts` (10) tries, the note **stays in the tray forever** — an operator must investigate. **No silent mailboxes. No accidental topics. No mailbox sprawl.**

### 🎯 The Story of One Note — End to End

 **🧒 Follow ONE note from the moment the toy is created to the moment the ordering shop hears about it:**

 1. **Product created** in `catalog-service` (guide 09). In the **same DynamoDB transaction**, the desk writes **both** the toy row **and** the outbox note. **One pen stroke.**
 2. **Mailroom Clerk** (`CatalogOutboxRelay.scheduledRelay()`) wakes up at t+2s. Scans the tray. **Finds the note.**
 3. **Publisher** (`OutboxEventPublisher.publish(message)`):
    - Looks up the topic via `KafkaTopicResolver.topicFor("catalog.product.created.v1")` → `ecom.catalog.v1`.
    - Builds a Kafka `ProducerRecord`: **key = productId** (the aggregate ID), **value = payload JSON**, **headers = {eventId, eventType, schemaSubject, correlationId}`.
    - **Blocks** on `producer.send(record).get(10000, MILLISECONDS)` — waits for broker ack.
 4. **Broker acks.** Kafka says "I've got it, stored on partition 0, offset 42."
 5. **Publisher logs** `Published event <eventId> type=catalog.product.created.v1 topic=ecom.catalog.v1 partition=0 offset=42`.
 6. **Repository** (`CatalogOutboxRepository.markPublished(eventId, now)`) runs `UPDATE ... SET PUBLISHED_AT = :now, STATUS = 'PUBLISHED' REMOVE LAST_ERROR WHERE ... AND attribute_not_exists(PUBLISHED_AT)`. **Stamps it sent.**
 7. **Cycle ends.** Clerk sleeps 2 seconds. Next cycle: the note is **no longer due** (has `PUBLISHED_AT`), so it's **skipped**.
 8. **Downstream** (future `order-service` consumer in book 26/27) **polls** `ecom.catalog.v1`, reads the record, **sees the toy exists**, and knows what to do.

 **That's the entire story.** A note → clerk → envelope → mailroom → stamped. Simple.

### 🚨 The Story of a FAILED Note — End to End

 **🧒 Now follow a note that FAILS (unknown event type, or Kafka is down):**

 1. **A bad note** arrives in the tray (say, `eventType = "bogus.event.v1"`).
 2. **Clerk** picks it up on cycle 1. **Publisher** calls `KafkaTopicResolver.topicFor("bogus.event.v1")` → **throws** `IllegalArgumentException: No Kafka topic mapping for event type: bogus.event.v1`.
 3. **Relay catches** the `RuntimeException`. Calls `repository.markFailed(eventId, "No Kafka topic mapping...")`. This does: `SET ATTEMPTS = if_not_exists(ATTEMPTS, 0) + 1, LAST_ERROR = '...', STATUS = 'RETRY_PENDING'`.
 4. **Cycle 1** ends. `ATTEMPTS` = 1. `STATUS` = `RETRY_PENDING`. **Note still in tray.** (Because `PUBLISHED_AT` is not set.)
 5. **Cycle 2:** The note is still due (no `PUBLISHED_AT`, attempts 1 < maxAttempts 2). Clerk picks it up. **Publisher fails** again. `markFailed` runs. `ATTEMPTS` = 2. `STATUS` = `RETRY_PENDING`.
 6. **Cycle 3:** Note's `ATTEMPTS` = 2, which is **not < maxAttempts (2)**. **Note is no longer due.** Clerk **skips** it. **The note stays in the tray forever.**
 7. **Operator** (a human) opens the tray, sees the note with `ATTEMPTS = 2, LAST_ERROR = "No Kafka topic mapping..."`, **investigates**, **fixes** the code (adds the missing topic mapping), and **manually resets** `ATTEMPTS` to 0. **Note becomes due again, gets sent.**

 **🧠 This is the "dead-letter queue" pattern — done manually via the tray.** Notes that fail maxAttempts times are **visible** (in the tray), **not lost** (they're in DynamoDB), and **auditable** (`LAST_ERROR` tells you what happened). **An operator can find them, fix the underlying problem, and replay.**

### 🧠 The Forever Memory Hook — Say it out loud

 **"Carbon-copy tray. Mailroom clerk. Delivery stamp. Allow-list topics."**

 Four things. Four fingers. If you remember those four, you remember this entire slice.

| Kid phrase | Technical thing | Where it lives |
|---|---|---|
| **Carbon-copy tray** | DynamoDB outbox item (from guide 09) | `catalog-service` DynamoDB table (`PK = OUTBOX#<eventId>`, `SK = EVENT`) |
| **Mailroom clerk** | `CatalogOutboxRelay` — polls + publishes + marks | `CatalogOutboxRelay.java` |
| **Delivery stamp** | `PUBLISHED_AT` / `STATUS = PUBLISHED` | `CatalogOutboxRepository.markPublished(...)` |
| **Allow-list topics** | `KafkaTopicResolver` — eventType prefix → approved topic | `KafkaTopicResolver.java` |

---

## 🗺️ The Master Story Map — The Whole Outbox Relay Flow (Upgraded, Super-Memorable Mermaid)

This is your mental picture. Every file in this document is one of these boxes.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph WRITERS["✍️ WRITERS (from guide 09 — already exists)"]
        W1["ProductService<br/>create/update/archive"]
    end

    subgraph TRAY["📥 THE CARBON-COPY TRAY (DynamoDB)"]
        T1["outbox item<br/>PK = OUTBOX#&lt;eventId&gt;<br/>STATUS, ATTEMPTS, LAST_ERROR<br/>PUBLISHED_AT (starts null)"]
    end

    subgraph CLERK["🚶 THE MAILROOM CLERK (this slice)"]
        C1["CatalogOutboxRelay<br/>@Scheduled every 2s"]
        C2["CatalogOutboxRepository<br/>findDue() — filtered Scan"]
        C3["OutboxEventPublisher<br/>synchronous send"]
        C4["KafkaTopicResolver<br/>allow-list lookup"]
    end

    subgraph MAILROOM["📮 THE MAILROOM (Kafka)"]
        K1["topic: ecom.catalog.v1<br/>(partitioned by productId)"]
    end

    subgraph DOWNSTREAM["⏳ FUTURE (books 26/27)"]
        D1["order-service consumer<br/>(idempotent by eventId)"]
    end

    W1 -->|"same transaction<br/>(guide 09)"| T1
    C1 --> C2
    C2 --> T1
    C1 --> C3
    C3 --> C4
    C4 -->|"topic"| K1
    C3 -->|"after broker ack"| T1
    K1 -.->|"consumer polls"| D1

    classDef writer fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    classDef tray fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef clerk fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef mail fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef future fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,stroke-dasharray: 5 5;

    class W1 writer;
    class T1 tray;
    class C1,C2,C3,C4 clerk;
    class K1 mail;
    class D1 future;
```

 **🧠 Memory hook:** *"Writer → Tray → Clerk → Mailroom → Future consumer."* Five layers. **This slice builds the middle three.** Writer is from guide 09, future consumer is from books 26/27.

---

## 🎬 The Dedicated "One Relay Cycle" Sequence Diagram (the star concept)

Because **one relay cycle** is the **heart of this slice**, here is a **dedicated** sequence diagram.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"}} }%%
sequenceDiagram
    autonumber
    participant Sched as ⏰ Scheduler
    participant Relay as 🚶 CatalogOutboxRelay
    participant Repo as 📥 CatalogOutboxRepository
    participant Pub as 📤 OutboxEventPublisher
    participant Res as 🎫 KafkaTopicResolver
    participant Kafka as 📮 Kafka Broker

    rect rgb(227, 242, 253)
    Note over Sched,Kafka: ONE RELAY CYCLE (every 2 seconds)
    Sched->>Relay: scheduledRelay() fires
    Relay->>Relay: relayDueEvents()
    end

    rect rgb(232, 245, 233)
    Note over Relay,Repo: STEP 1 — Find due notes
    Relay->>Repo: findDue(batchSize=50, maxAttempts=10)
    Repo->>Repo: Scan: begins_with(PK, "OUTBOX#35;")<br/>AND NOT attribute_exists(PUBLISHED_AT)<br/>AND ATTEMPTS #lt; maxAttempts
    Repo-->>Relay: List#lt;OutboxMessage#gt; (say, 3 notes)
    end

    loop For each due note
        Relay->>Pub: publish(message)
        Pub->>Res: topicFor("catalog.product.created.v1")
        Res-->>Pub: "ecom.catalog.v1"

        rect rgb(255, 243, 224)
        Note over Pub,Kafka: STEP 2 — Blocking send
        Pub->>Pub: Build ProducerRecord<br/>key = productId<br/>value = payload JSON<br/>headers = {eventId, eventType,<br/>schemaSubject, correlationId}
        Pub->>Kafka: producer.send(record).get(10s)
        Kafka-->>Pub: metadata (partition=0, offset=42) ✅
        end

        rect rgb(227, 242, 253)
        Note over Relay,Repo: STEP 3 — Mark published
        Pub-->>Relay: success
        Relay->>Repo: markPublished(eventId, now)
        Repo->>Repo: UPDATE ... SET<br/>PUBLISHED_AT = now,<br/>STATUS = "PUBLISHED"<br/>WHERE ... AND NOT attribute_exists(PUBLISHED_AT)
        Repo-->>Relay: 1 row updated
        end
    end

    Relay-->>Sched: RelayResult(processed=3, published=3, failed=0)

    rect rgb(243, 229, 245)
    Note over Sched: STEP 4 — Log and sleep
    Sched->>Sched: log.info("processed=3 published=3 failed=0")
    Sched->>Sched: Wait 2 seconds (fixedDelay)
    end
```

 **🧒 Kid explanation of the diagram:** "**Read top-to-bottom.** Every **2 seconds**, the scheduler wakes up the clerk. The clerk:

 1. **Scans the tray** for notes that are: (a) outbox items, (b) **not yet published** (`NOT attribute_exists(PUBLISHED_AT)`), (c) **attempts below the limit** (`ATTEMPTS < 10`). Gets back a list (say, 3 notes).
 2. **For each note**, calls the publisher. The publisher **asks the topic resolver** "what mailbox?" → gets `ecom.catalog.v1`. **Builds the envelope** with 4 headers. **Blocks** on `producer.send(record).get(10s)` — **waits for Kafka to say 'got it'.** Kafka says "partition 0, offset 42" ✅.
 3. **Stamps the note sent** — updates DynamoDB: `PUBLISHED_AT = now, STATUS = PUBLISHED`.
 4. **Logs** the result. **Sleeps 2 seconds.** Repeat.

 **The blocking `.get(10s)` is crucial** — it makes the publish **synchronous**. If Kafka is slow, the clerk waits (up to 10s). **The stamp only happens AFTER Kafka confirms.** **No lost notes.**"

 **🧠 Forever memory hook:** *"Scan → Send → Stamp → Log → Sleep."* Five steps. **`send.get()` blocks — no silent loss.**

---

## 🚨 The Dedicated "Failed Note / Dead-Letter" Diagram (the safety net)

Because **failure handling** is what makes the outbox reliable, here is a **dedicated** diagram for a failing note.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":60,"rankSpacing":70,"padding":15}} }%%
flowchart TD
    START["📥 Note in tray:<br/>eventType = 'bogus.event.v1'<br/>ATTEMPTS = unset"] --> C1["Cycle 1"]

    C1 --> R1["findDue(50, 10)<br/>→ includes this note<br/>(ATTEMPTS missing → treated as 0)"]
    R1 --> P1["publish(note)<br/>→ topicFor('bogus.event.v1')<br/>→ ❌ THROWS"]
    P1 --> F1["catch: markFailed(eventId, msg)<br/>SET ATTEMPTS = 0+1 = 1<br/>LAST_ERROR = 'No Kafka topic mapping...'<br/>STATUS = 'RETRY_PENDING'"]
    F1 --> C2["Cycle 2 (after 2s sleep)"]

    C2 --> R2["findDue(50, 10)<br/>→ includes this note<br/>(ATTEMPTS=1 < 10)"]
    R2 --> P2["publish(note)<br/>→ topicFor('bogus.event.v1')<br/>→ ❌ THROWS"]
    P2 --> F2["markFailed<br/>SET ATTEMPTS = 1+1 = 2<br/>LAST_ERROR = 'No Kafka topic mapping...'<br/>STATUS = 'RETRY_PENDING'"]

    F2 --> C3["Cycle 3 (after 2s sleep)"]
    C3 --> R3["findDue(50, 10)<br/>→ does NOT include this note<br/>(ATTEMPTS=2, maxAttempts=2 → 2 < 2 false)"]
    R3 --> STUCK["🛑 Note STUCK in tray<br/>Not retried automatically<br/>Operator must investigate<br/>and reset ATTEMPTS=0"]

    STUCK --> OP["👷 Operator sees:<br/>STATUS=RETRY_PENDING<br/>ATTEMPTS=2<br/>LAST_ERROR='No Kafka topic mapping...'"]
    OP --> FIX["Fix code<br/>(add missing topic mapping)"]
    FIX --> RESET["Manually reset ATTEMPTS=0<br/>(via AWS Console / script)"]
    RESET --> RECOVER["Note becomes due again<br/>→ next cycle sends it"]

    classDef start fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    classDef cycle fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef fail fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef stuck fill:#FFEBEE,stroke:#C62828,stroke-width:3px,color:#8E0000,font-weight:bold;
    classDef recover fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;

    class START start;
    class C1,C2,C3,R1,R2,R3 cycle;
    class P1,P2,F1,F2 fail;
    class STUCK stuck;
    class OP,FIX,RESET,RECOVER recover;
```

 **🧒 Kid explanation of the diagram:** "**Follow the bad note.** It has an event type that isn't in the allow-list. **Cycle 1:** the clerk finds it, tries to publish, **the publisher throws** (no topic mapping). The clerk catches the error and calls `markFailed` — `ATTEMPTS` becomes **1**, `LAST_ERROR` says what went wrong. **Cycle 2:** same story, `ATTEMPTS` becomes **2**. **Cycle 3:** `findDue` skips the note because **`ATTEMPTS = 2` is not less than `maxAttempts = 2`**. The note is **stuck** in the tray. **No more automatic retries.** An **operator** sees the note in `RETRY_PENDING` state with `LAST_ERROR`. They **fix** the code (add the missing topic mapping), **reset** `ATTEMPTS = 0`, and the note **recovers** — next cycle sends it. **This is the dead-letter pattern, done via the tray.** **Nothing is lost — a human just has to look.**"

 **🧠 Forever memory hook:** *"Attempt 1 → attempt 2 → attempts hit max → STUCK → operator fixes → reset → recover."*

---

## 📮 The Dedicated "Envelope Headers" Diagram (what's in the Kafka record)

Because **headers** are what make the message self-describing, here is a **dedicated** picture.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart LR
    subgraph RECORD["📮 One Kafka ProducerRecord"]
        direction TB
        K1["🔑 KEY<br/>productId<br/>(aggregate ID)"]
        V1["📄 VALUE<br/>payload JSON<br/>(full envelope)"]
        subgraph HDR["🏷️ HEADERS (4 stamps)"]
            H1["eventId<br/>= '550e8400-...'"]
            H2["eventType<br/>= 'catalog.product.created.v1'"]
            H3["schemaSubject<br/>= 'ecom.catalog.v1-...-value'"]
            H4["correlationId<br/>= 'corr-relay-1'"]
        end
    end

    subgraph VALUE["📄 VALUE (parsed by consumer)"]
        direction TB
        V2["eventId, eventType, eventVersion=1<br/>occurredAt, producer='catalog-service'<br/>aggregateType='Product', aggregateId<br/>correlationId, causationId, traceparent<br/>schemaSubject<br/>payload: {productId, sku, title, ...}"]
    end

    subgraph CONSUMER["🧑‍💻 Consumer (future)"]
        C1["Read headers for routing/dedup<br/>(fast, no JSON parse)"]
        C2["Read value for payload<br/>(full envelope)"]
        C3["Dedupe by eventId<br/>(if already seen, skip)"]
    end

    HDR --> C1
    VALUE --> C2
    H1 -.-> C3

    classDef record fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef header fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef value fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef consumer fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;

    class K1,V1 record;
    class H1,H2,H3,H4 header;
    class V2 value;
    class C1,C2,C3 consumer;
```

 **🧒 Kid explanation of the diagram:** "**Every Kafka record has three parts:**
 - **Key** = the **productId** (the aggregate ID). **Why?** So all events for the same product land on the **same partition**, preserving order per product. **Same product = same partition = order preserved.**
 - **Value** = the **full payload JSON** (the envelope with all 12 fields). **Why?** So consumers have the complete event data.
 - **Headers** = **four stamps** (`eventId`, `eventType`, `schemaSubject`, `correlationId`). **Why?** So consumers can **route, dedupe, and trace without parsing the JSON**.

 **The `eventId` header is the dedupe key.** Consumers keep a **"seen events" table**. If they see the same `eventId` twice (crash before mark → duplicate delivery), they **skip the second**. **At-least-once delivery + idempotent consumers = effectively exactly-once**."

 **🧠 Forever memory hook:** *"Key = productId. Value = full JSON. Headers = 4 stamps. Consumer reads headers fast, value full, dedupes by eventId."*

---

## 📖 Real-Life Analogy Mapped to Technical Concepts (with Kid Additions)

**Analogy in plain words:** The catalog desk keeps a carbon-copy new-product tray. A mailroom clerk checks the tray, publishes each note to Kafka, and stamps it sent only after the mailroom confirms receipt.

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Carbon-copy tray | **Outbox table/item written atomically with business mutation** | Guarantees event note exists iff business change commits. | Lost events on crash between DB and Kafka. |
| Mailroom clerk | **Outbox relay poller (SKIP LOCKED/lock-safe)** | Moves notes from local DB tray to shared Kafka mailroom reliably. | Events never reach other services. |
| Delivery stamp | **published_at/published flag updated only after broker ack** | Prevents marking unsent notes as sent; retries failed sends with attempts/backoff. | Silent event loss or duplicate unsafe retries. |
| Envelope/header stamps | **eventId/eventType/schemaSubject/correlation/traceparent headers + JSON envelope** | Consumers can dedupe, schema-check and trace each event. | Breaking contracts/duplicate processing. |

### 🧸 Kid-friendly explanation of each row (read this aloud to a 5-year-old)

**Row 1 — "Carbon-copy tray" → Outbox item written atomically**
 *"Imagine you write in your **big blue notebook** ('today I added a red toy car'). **You press hard with your pen** so a **copy** appears on a special paper. You **drop that copy in a tray**. Even if you **fall asleep** before anyone picks it up — the note is **still in the tray**. **The note exists because the notebook entry exists.** **No note = no toy. Note = toy. They're always together.**"*

**Row 2 — "Mailroom clerk" → Outbox relay poller**
 *"A friendly clerk walks to the tray **every 2 seconds**. They **pick up the notes**, **walk them to the mailroom**, **hand them over**, and **wait for a receipt**. **If the mailroom is closed** (Kafka down), the clerk **waits 10 seconds** and **puts the note back in the tray** with a sticker saying **'I tried, failed.'** **Next cycle, they try again.** **The clerk never loses a note.**"*

**Row 3 — "Delivery stamp" → `PUBLISHED_AT` set after broker ack**
 *"The clerk has a **special SENT stamp**. They **only use it after the mailroom says 'I got it!'** **Never before.** That way, no note is ever marked sent when it wasn't. **And the stamp only works ONCE** — if two clerks tried to stamp the same note at once, only the **first** would stick. **The second would fail silently. No double stamps.**"*

**Row 4 — "Envelope/header stamps" → eventId, eventType, schemaSubject, correlationId**
 *"Every note goes in a **special envelope** with **four rubber stamps** on the outside: 'this note's ID' (eventId), 'what kind of note' (eventType), 'what shape it has' (schemaSubject), 'who asked for it' (correlationId). **The mailroom (Kafka) carries these stamps with the note.** Downstream shops (like the ordering shop) can read the stamps **without opening the envelope** — **fast**. They use 'this note's ID' to **check 'did I already read this note?'** — **no double work.**"*

---

## 📋 Detailed Steps — What to Do, Why, and How to Verify (with Kid Translations Added)

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply relay configuration/publisher/repository changes and tests. | Connects catalog-service transactional outbox to Kafka. | Build passes; relay test compiles. |
| 2 | Run real integration test with Kafka 4.4.0 and DynamoDB Local. | Proves real publish, contract envelope, headers, published mark, attempts. | Relay integration test PASSED. |
| 3 | Check DB outbox state for published rows vs unpublished/failed attempts. | Confirms no lost/duplicate event state. | Published timestamp exists; bad event hits max attempts/last_error. |
| 4 | Run root build. | Ensures relay changes do not regress other services. | All services succeed. |

### 🧒 Kid translation of the 4 steps

1. **Step 1 — "Install the mailroom clerk's desk."** You add **8 new Java files** to `catalog-service/src/main/java/.../outbox/` (relay, repository, publisher, config, properties, resolver, message record, plus the scheduling config) and update `build.gradle` and `application.yml`. **The clerk now has a desk, a rulebook, a mailbox directory, and a batch of sticky notes.**
2. **Step 2 — "Bring in a REAL mailroom (Kafka) and a REAL tray (DynamoDB Local)."** The test starts **two** Docker containers: **DynamoDB Local** (the tray) and **Apache Kafka 4.4.0** (the mailroom). It creates a product through the real repository (which writes the outbox note), runs **one relay cycle**, and asserts:
   - The Kafka record exists with the right key/headers/payload.
   - The payload matches the **contract schema** (`contracts/schemas/events/catalog.product.created.v1.schema.json`).
   - The outbox row is now `PUBLISHED`.
   - A bad event type gets **attempts incremented**, `LAST_ERROR` set, and after `maxAttempts` is **skipped**.
   - **A successful note is NOT republished.**
3. **Step 3 — "Peek in the tray."** After the tests, you can inspect the DynamoDB outbox rows. `PUBLISHED_AT` is set for good rows. `ATTEMPTS` and `LAST_ERROR` for bad rows. **The state tells you exactly what happened.**
4. **Step 4 — "Walk the whole family."** Run `./scripts/build-all.sh` at the root. **All 8 services must still build and test.** **No regressions from the new Kafka client dependency.**

---

## ✅ Verification and Validation Checklist (with Kid-Friendly Reading)

**What must pass / expected checkpoints:**

```bash
cd services/catalog-service && ./gradlew --no-daemon --console=plain --write-locks clean build
```

 **🧒 Kid version:** "One magic spell: 'Does the catalog shop build and pass its inspectors?' — `./gradlew ... build`. **Docker must be running** — the relay test starts **DynamoDB Local + Kafka 4.4.0**. **Kafka takes 30-60s to start** — the tests wait for the listener to be ready. **Be patient.**"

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
    S1["1. Business mutation writes outbox row in same DB transaction"]:::step
    S2["2. Relay polls due unpublished rows with lock"]:::data
    S3["3. Publisher sends Kafka record with envelope + headers"]:::step
    S4["4. Mark row published after broker ack; retry/backoff on failure"]:::verify
    S5["5. Integration test asserts Kafka record + DB published state"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

---

## 🔍 Clear Classification (Required Distinction)

- **IMPLEMENTED IN THIS SLICE:** 
  - Added DynamoDB outbox due-item scan repository, relay scheduler and manual cycle result.
  - Added synchronous idempotent Kafka producer with `acks=all`, headers, allow-list topic resolver and bounded send timeout.
  - Added env-driven configuration and test scheduling disable flag.
  - Added real DynamoDB Local + real Kafka 4.4.0 integration test including contract schema assertion and dead-letter/attempt behavior.
  - No HTTP API behavior, product persistence transaction, or security configuration changed.
- **OPTIONAL COMPARISON LAB:** none added in this slice. AWS MSK/EventBridge/SQS/KMS/IAM/CloudWatch/Terraform and Confluent Cloud options remain future planned slices `44`–`65`; do not deploy them from this slice.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** OpenShift runtime, HashiCorp Nomad/Consul/Boundary, alternate databases, non-approved event brokers, and any cloud resource created outside Terraform/CI with budget/approval. No cloud deploy or credential was used here.
- **Removed files in this slice:** None

 **🧒 Kid translation of the classification:**
 - **"IMPLEMENTED IN THIS SLICE"** = "**What we actually built and tested.**" 8 new files, 2 updated files (build.gradle + application.yml), 3 test files (1 new + 2 updated with scheduling disable flag).
 - **"OPTIONAL COMPARISON LAB: none"** = "**We did NOT build any cloud labs.** AWS MSK (Managed Kafka), EventBridge, SQS, KMS, IAM, CloudWatch, Terraform — all **future** books (44-65). **Do NOT deploy cloud things from this slice.**"
 - **"NOT IN PRODUCTION PATH"** = "**Don't deploy these without a new ADR.**" OpenShift, Nomad, Consul, Boundary, other databases, non-approved brokers, random cloud resources — **all no-go.**
 - **"Removed files: None"** = "**Nothing was deleted.** Everything from prior slices stays. This slice only **adds** and **updates**. **No regressions.**"

---

## 🎯 Slice Purpose and Implemented Scope

Catalog-service transactional outbox relay that publishes existing DynamoDB outbox items written atomically with product mutations by reference `09` to Kafka topic `ecom.catalog.v1`. Uses the event envelope/schema subjects frozen in reference `19`.

Implemented:
- Added DynamoDB outbox due-item scan repository, relay scheduler and manual cycle result.
- Added synchronous idempotent Kafka producer with `acks=all`, headers, allow-list topic resolver and bounded send timeout.
- Added env-driven configuration and test scheduling disable flag.
- Added real DynamoDB Local + real Kafka 4.4.0 integration test including contract schema assertion and dead-letter/attempt behavior.
- No HTTP API behavior, product persistence transaction, or security configuration changed.

Deferred / not in this slice:
- No cloud MSK/IAM/SASL/TLS wiring or Terraform (future `44`–`65`).
- No Schema Registry wire serializer/magic-byte encoding in service producer; registry compatibility gate is reference `19` and contract envelope assertions run in tests.
- No DynamoDB Streams; local slice uses filtered Scan. High-volume production should move to dedicated outbox GSI/Streams or lease-based claim before horizontal relay scaling.
- No observability dashboard/alerts (future observability slice); structured logs and result counters exist.
- No retry backoff/jitter beyond next scheduled poll; attempts increment each failed cycle up to maxAttempts.

### 🧒 Kid translation of implemented scope

 **🧒 "What the mailroom clerk can do NOW:**
 - **Poll the tray** every 2 seconds (`findDue`).
 - **Publish notes** to Kafka (`publish`).
 - **Stamp them sent** after Kafka ack (`markPublished`).
 - **Handle failures** — increment attempts, record error (`markFailed`).
 - **Map event types** to approved topics (`KafkaTopicResolver`).
 - **Respect scheduling disable** — tests can turn off the background clerk.
 - **Test end-to-end** against **real Kafka + real DynamoDB Local** in Docker.
 - **All with zero mocks.**"

### 🧒 Kid translation of deferred items

 **🧒 "What the mailroom clerk **cannot** do YET:**
 - **Cloud Kafka** (AWS MSK) with IAM/SASL/TLS — future books 44-65.
 - **Schema Registry** wire serialization — currently we send **JSON** on the wire; the schema registry sends **magic-byte encoded Avro/Protobuf** — that's deferred. The contract validation happens **in tests** instead.
 - **DynamoDB Streams** (a "notify me when a row changes" feature) — currently we use a **filtered Scan** to find due notes. That's fine for **small volumes** but **doesn't scale horizontally** — a production system would use **Streams** or a **GSI (Global Secondary Index)** or a **lease-based claim**. **Future optimization.**
 - **Metrics/alerts dashboards** — currently we **log** cycle results. **Future observability slice.**
 - **Retry backoff/jitter** — currently a failed note waits **2 seconds** (the poll interval) between tries. **No exponential backoff yet.** **Future.**

 **🧠 The clerk does the essential job — moves notes reliably. The scale-out and operational polish come later.**"

---

## 🏠 Absolute Base Path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All relative paths below are from `$APP_ROOT` unless explicitly prefixed with `04_APPLICATION/ecommerce-platform/`.

 **🧒 Kid explanation:** "Same front door as all prior guides. **Note the two paths:** the workspace root (whole family house) and the app root (just the ecommerce-platform app). **The headings show both** so you never get lost."

---

## 🌳 File Tree for This Slice (Status-Marked)

Status legend: `NEW` created by this slice; `UPDATED` existing applied file changed by this slice; `COPIED` unchanged copy; `GENERATED` dependency lock/build metadata regenerated by Gradle — never hand-edit; `REFERENCE CHECK` inspected and unchanged.

```text
04_APPLICATION/ecommerce-platform/
├── gradle/                                                     # REFERENCE CHECK (unchanged folder structure)
│   └── libs.versions.toml                                      # UPDATED: adds Kafka 4.4.0 clients library
└── services/catalog-service/
    ├── build.gradle                                            # UPDATED: adds libs.kafka.clients
    ├── gradle.lockfile                                         # GENERATED: --write-locks
    └── src/
        ├── main/resources/application.yml                      # UPDATED: ecommerce.outbox.kafka settings
        ├── main/java/com/example/ecommerce/catalog/outbox/
        │   ├── CatalogOutboxRelay.java                         # NEW
        │   ├── CatalogOutboxRepository.java                    # NEW
        │   ├── KafkaOutboxMessagingConfig.java                 # NEW
        │   ├── KafkaOutboxProperties.java                      # NEW
        │   ├── KafkaOutboxSchedulingConfig.java                # NEW
        │   ├── KafkaTopicResolver.java                         # NEW
        │   ├── OutboxEventPublisher.java                       # NEW
        │   └── OutboxMessage.java                              # NEW
        └── test/java/com/example/ecommerce/catalog/
            ├── CatalogOutboxRelayIntegrationTests.java         # NEW
            ├── CatalogServiceApplicationTests.java             # UPDATED: scheduling disabled property
            └── ProductServiceIntegrationTests.java             # UPDATED: scheduling disabled property
```

Removed files: None.

### 🧒 "The mailroom tour" — each package and why it exists

 **`outbox/` (main)** — **"the mailroom desk."** Eight files:
 - **`CatalogOutboxRelay`** — the clerk (polls + publishes + marks).
 - **`CatalogOutboxRepository`** — the tray reader/stamper (DynamoDB queries).
 - **`OutboxEventPublisher`** — the envelope builder and sender (Kafka producer calls).
 - **`KafkaOutboxMessagingConfig`** — the Kafka producer bean (acks=all, idempotence).
 - **`KafkaOutboxProperties`** — typed config (bootstrap, timeouts, batch size, max attempts).
 - **`KafkaOutboxSchedulingConfig`** — conditional scheduling (`@Scheduled` can be disabled).
 - **`KafkaTopicResolver`** — the allow-list (eventType → topic).
 - **`OutboxMessage`** — the internal record for one outbox row.

 **`outbox/` (test)** — **"the inspector's checklist."** Two files:
 - **`CatalogOutboxRelayIntegrationTests`** — the new relay test (real Kafka + DynamoDB Local).
 - (No new test helper files — the helper methods are inside the test class.)

 **🧠 Forever memory hook:** *"8 main files + 1 new test + 2 updated tests. **The 8 main files are: relay, repo, publisher, config, properties, scheduling, resolver, message.**"*

---

## 📁 Complete File-Purpose Table (Every File in This Slice)

| Full relative path from workspace root | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | UPDATED | Adds pinned Kafka clients version `4.4.0` and `kafka-clients` library alias used by every outbox/consumer slice; all other pins unchanged. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle` | UPDATED | Adds `implementation libs.kafka.clients` while preserving validation/OAuth2/AWS DynamoDB dependencies. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.outbox.kafka` env-overridable settings (bootstrap, client id, poll/initial delay, max attempts, batch size, send timeout). |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRelay.java` | NEW | Relay orchestrator for catalog: reads due unpublished outbox rows, publishes synchronously to Kafka, marks published or increments attempt/error; scheduled cycle can be disabled in tests. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRepository.java` | NEW | DynamoDB conditional outbox access/polling. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxMessagingConfig.java` | NEW | Builds idempotent acks=all KafkaProducer bean with bounded timeouts; no Spring Kafka abstraction hides producer settings. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxProperties.java` | NEW | Typed `ecommerce.outbox.kafka` configuration properties with inline comments explaining each operational setting. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxSchedulingConfig.java` | NEW | Conditionally enables Spring scheduling for the relay (`ecommerce.outbox.kafka.scheduling-enabled`) so non-relay tests stay quiet. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaTopicResolver.java` | NEW | Allow-list mapping from eventType prefix to approved Kafka topic; unknown event types fail into outbox retry/DLQ state rather than creating arbitrary topics. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxEventPublisher.java` | NEW | Synchronous producer send with eventId/eventType/correlationId/schemaSubject headers and blocking broker acknowledgement; full payload JSON unchanged. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxMessage.java` | NEW | Internal relay projection record containing outbox row id, eventId, eventType, aggregateId, payload JSON, headers JSON, createdAt and attempts. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogOutboxRelayIntegrationTests.java` | NEW | Real DynamoDB Local + Kafka 4.4.0 integration test: publishes valid catalog event, verifies Kafka key/headers/payload and contract schema, verifies PUBLISHED attribute, verifies unknown event retries to max attempts/dead-letter, verifies no republish. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java` | UPDATED | Adds `ecommerce.outbox.kafka.scheduling-enabled=false` to keep background relay disabled in bootstrap health tests; no assertions changed. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java` | UPDATED | Adds `ecommerce.outbox.kafka.scheduling-enabled=false` to keep background relay disabled in product/security tests; no business/security assertion changed. |
| `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle.lockfile` | GENERATED | Gradle dependency lock regenerated by `--write-locks` for Kafka clients and transitive dependencies; never edit manually. |

 **🧒 Kid translation of the file count:** "**15 items touched** — 8 new main files, 1 new test file, 3 updated tests + config + build.gradle, 1 generated lockfile, 1 updated catalog. **The 8 new main files are the clerk's desk.** Everything else is wiring."

---

## 📄 Complete File Contents (Copy-Paste Full Files)

Every new/updated source file is reproduced completely. `GENERATED` lockfiles are reproduced for exact reproducibility evidence; regenerate them with the Gradle command in the validation section rather than editing by hand. Existing unchanged service source files are `REFERENCE CHECK` and are not altered by this slice.

---

### File 20.1: `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full application-repository-relative path: `gradle/libs.versions.toml`

Status: `UPDATED` — Adds pinned Kafka clients version `4.4.0` and `kafka-clients` library alias used by every outbox/consumer slice; all other pins unchanged.

```toml
[versions]
java = "21"
springBoot = "4.2.0"
checkstyle = "14.5.0"
jacoco = "0.8.16"
postgresql = "42.7.15"
flyway = "13.14.0"
testcontainers = "2.0.5"
awsSdk = "2.61.0"
kafka = "4.4.0"

[libraries]
spring-boot-dependencies = { module = "org.springframework.boot:spring-boot-dependencies", version.ref = "springBoot" }
spring-boot-starter-webmvc = { module = "org.springframework.boot:spring-boot-starter-webmvc" }
spring-boot-starter-actuator = { module = "org.springframework.boot:spring-boot-starter-actuator" }
spring-security-oauth2-resource-server = { module = "org.springframework.boot:spring-boot-starter-security-oauth2-resource-server" }
spring-boot-starter-test = { module = "org.springframework.boot:spring-boot-starter-test" }
spring-boot-starter-validation = { module = "org.springframework.boot:spring-boot-starter-validation" }
spring-boot-starter-jdbc = { module = "org.springframework.boot:spring-boot-starter-jdbc" }
spring-boot-starter-flyway = { module = "org.springframework.boot:spring-boot-starter-flyway" }
postgresql-jdbc = { module = "org.postgresql:postgresql", version.ref = "postgresql" }
flyway-core = { module = "org.flywaydb:flyway-core", version.ref = "flyway" }
flyway-database-postgresql = { module = "org.flywaydb:flyway-database-postgresql", version.ref = "flyway" }
testcontainers-bom = { module = "org.testcontainers:testcontainers-bom", version.ref = "testcontainers" }
testcontainers-core = { module = "org.testcontainers:testcontainers" }
testcontainers-postgresql = { module = "org.testcontainers:testcontainers-postgresql" }
aws-sdk-bom = { module = "software.amazon.awssdk:bom", version.ref = "awsSdk" }
aws-sdk-s3 = { module = "software.amazon.awssdk:s3" }
aws-sdk-dynamodb = { module = "software.amazon.awssdk:dynamodb" }
kafka-clients = { module = "org.apache.kafka:kafka-clients", version.ref = "kafka" }

[plugins]
springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }
```

### 🧒 What is this file? (Analogy)

 **"The family's parts list — same as before, plus ONE new version number and ONE new library."**

 **New:**
 - `kafka = "4.4.0"` — **the version of Kafka clients** we use.
 - `kafka-clients = { module = "org.apache.kafka:kafka-clients", version.ref = "kafka" }` — **the Kafka producer/consumer library** — the "walkie-talkie" that talks to the mailroom.

 **Everything else is preserved** — all prior versions and library aliases.

### 🧒 Line-by-line explanation of the NEW lines

| Line | What it means | Kid explanation |
|---|---|---|
| `kafka = "4.4.0"` | Kafka clients version. | "The version of the Kafka walkie-talkie." |
| `kafka-clients = { module = "org.apache.kafka:kafka-clients", version.ref = "kafka" }` | The Kafka client library. | "**The walkie-talkie** — the library that sends/receives Kafka records." |

 **🧠 Forever memory hook:** *"One new version number: `kafka = 4.4.0`. One new library: `kafka-clients`."*

 **🎯 Why `kafka-clients` and not `spring-kafka`?** Because **`spring-kafka` is a Spring abstraction** (with `@KafkaListener`, `KafkaTemplate`, etc.) that **hides the producer settings** (acks, idempotence, timeouts) inside Spring's auto-configuration. **This slice wants FULL CONTROL** over the producer settings — we **explicitly** set `acks=all`, `enable.idempotence=true`, timeouts, etc. in `KafkaOutboxMessagingConfig`. **`kafka-clients` gives us that control** (raw producer API). **`spring-kafka` would obscure it.** **This is a deliberate choice — control over convenience.** The test also doesn't need Spring Kafka — it uses the raw `KafkaProducer`/`KafkaConsumer` API directly.

 **🎯 Why version `4.4.0`?** Because **Kafka 4.x is the latest major version** — it dropped ZooKeeper (KRaft only), has better performance, and matches the **Apache Kafka 4.4.0 broker image** we test against (`apache/kafka@sha256:833b867a...`). **Client version matches broker version — recommended by Apache.** **Compatibility guaranteed.**

---

### File 20.2: `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/build.gradle`

Full application-repository-relative path: `services/catalog-service/build.gradle`

Status: `UPDATED` — Adds `implementation libs.kafka.clients` while preserving validation/OAuth2/AWS DynamoDB dependencies.

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Catalogue bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.security.oauth2.resource.server
    implementation platform(libs.aws.sdk.bom)
    implementation libs.aws.sdk.dynamodb
    implementation libs.kafka.clients

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.core
}
```

### 🧒 What is this file? (Analogy)

 **"The catalog shop's to-do card — same as before, plus ONE new line: `libs.kafka.clients`."**

 **New line:** `implementation libs.kafka.clients` — **adds the Kafka walkie-talkie** to the catalog-service. Now the mailroom clerk can talk to Kafka.

 **Preserved:** validation, OAuth2 resource server (from guide 13), AWS SDK BOM, AWS SDK DynamoDB (from guide 09), Testcontainers BOM, Testcontainers core.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `plugins { ... }` | Same three plugins as before. | "Same rulebook, same Spring Boot." |
| `description = 'Catalogue bounded context service'` | Description. | "I am the catalog shop." (Unchanged.) |
| `implementation libs.spring.boot.starter.validation` | Bean Validation. | "The 'check the form' kit." (Unchanged.) |
| `implementation libs.spring.security.oauth2.resource.server` | OAuth2 resource server (from guide 13). | "The bouncer and wristband checker." (Unchanged.) |
| `implementation platform(libs.aws.sdk.bom)` | AWS SDK BOM (from guide 09). | "The 'all AWS parts fit together' book." (Unchanged.) |
| `implementation libs.aws.sdk.dynamodb` | AWS SDK DynamoDB (from guide 09). | "The DynamoDB driver." (Unchanged.) |
| **`implementation libs.kafka.clients`** | **NEW: Kafka client.** | "**The Kafka walkie-talkie.**" |
| `testImplementation platform(libs.testcontainers.bom)` | Testcontainers BOM. | "The 'all Testcontainers fit together' book." (Unchanged.) |
| `testImplementation libs.testcontainers.core` | Testcontainers core. | "The generic container box (for DynamoDB Local and Kafka)." (Unchanged — from guide 09.) |

 **🧠 Forever memory hook:** *"One new line: `libs.kafka.clients`. Everything else is preserved."*

 **🎯 Why `testImplementation libs.testcontainers.core` and not `testcontainers-kafka`?** Because **Testcontainers doesn't have an official Kafka module** (or at least, this guide uses the **generic `GenericContainer`** — same approach as guide 05's MinIO container). The test class **extends `GenericContainer<KafkaContainer>`** and **manually configures** the Kafka image, ports, env vars, and wait strategy. **More work, but works for any version — including Kafka 4.4.0 which needs the KRaft config.** **No magic — full control.**

---

### File 20.3: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/resources/application.yml`

Full application-repository-relative path: `services/catalog-service/src/main/resources/application.yml`

Status: `UPDATED` — Adds `ecommerce.outbox.kafka` env-overridable settings (bootstrap, client id, poll/initial delay, max attempts, batch size, send timeout).

```yaml
spring:
  application:
    name: catalog-service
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
    name: catalog-service
    description: Catalogue bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/catalog-proof}
    audience: ${OAUTH_AUDIENCE:catalog-service}
  catalog:
    endpoint: ${CATALOG_DYNAMODB_ENDPOINT:http://127.0.0.1:18000}
    region: ${CATALOG_DYNAMODB_REGION:us-east-1}
    access-key: ${CATALOG_DYNAMODB_ACCESS_KEY:local}
    secret-key: ${CATALOG_DYNAMODB_SECRET_KEY:local}
    table-name: ${CATALOG_TABLE_NAME:ecom-catalog-local}
    auto-create-table: ${CATALOG_AUTO_CREATE_TABLE:false}
  outbox:
    kafka:
      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}
      client-id: ${KAFKA_OUTBOX_CLIENT_ID:catalog-service-outbox-relay}
      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}
      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}
      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}
      batch-size: ${OUTBOX_BATCH_SIZE:50}
      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}
```

### 🧒 What is this file? (Analogy)

 **"The catalog shop's settings board — same as before, plus a new `ecommerce.outbox.kafka` block."**

 **New block** with **seven settings**:
 - `bootstrap-servers` — where's the Kafka mailroom?
 - `client-id` — what's the clerk's name?
 - `poll-interval-ms` — how often does the clerk walk to the tray? (default 2s)
 - `initial-delay-ms` — how long to wait before the first walk? (default 2s)
 - `max-attempts` — how many failures before giving up? (default 10)
 - `batch-size` — how many notes per trip? (default 50)
 - `send-timeout-ms` — how long to wait for the mailroom receipt? (default 10s)

### 🧒 Line-by-line explanation of the new outbox block

| Line | What it means | Kid explanation |
|---|---|---|
| `ecommerce:` | Top-level config. | "The 'ecommerce' family settings." |
| `  outbox:` | Outbox section. | "The outbox settings." |
| `    kafka:` | Kafka section. | "The Kafka mailroom settings." |
| `      bootstrap-servers: ${KAFKA_BOOTSTRAP_SERVERS:127.0.0.1:19092}` | Kafka address. | "**Where's the mailroom?** Default: local Kafka on port 19092 (the pinned compose from book 19)." |
| `      client-id: ${KAFKA_OUTBOX_CLIENT_ID:catalog-service-outbox-relay}` | Client name. | "**The clerk's name** — visible in Kafka logs." |
| `      poll-interval-ms: ${OUTBOX_POLL_INTERVAL_MS:2000}` | Poll frequency. | "**Walk to the tray every 2 seconds.**" |
| `      initial-delay-ms: ${OUTBOX_INITIAL_DELAY_MS:2000}` | First walk delay. | "**Wait 2 seconds before the first walk.**" |
| `      max-attempts: ${OUTBOX_MAX_ATTEMPTS:10}` | Max retries. | "**After 10 failed tries, give up on this note.**" |
| `      batch-size: ${OUTBOX_BATCH_SIZE:50}` | Notes per trip. | "**Take up to 50 notes per trip.**" |
| `      send-timeout-ms: ${OUTBOX_SEND_TIMEOUT_MS:10000}` | Send timeout. | "**Wait up to 10 seconds for mailroom receipt.**" |

 **🧠 Forever memory hook:** *"Seven outbox settings: bootstrap-servers, client-id, poll-interval-ms, initial-delay-ms, max-attempts, batch-size, send-timeout-ms."*

 **🎯 Why `127.0.0.1:19092` and not `localhost:9092`?** Because **the pinned Kafka compose (from book 19) uses port 19092** — a non-standard port to avoid colliding with anything the developer might already be running on 9092. **Same convention as guide 05's MinIO (19000/19001) and guide 13's Keycloak (18080).** **Off-by-one-thousand ports = "these are the course's local ports, not your production ports."** If you deploy to production, override `KAFKA_BOOTSTRAP_SERVERS` to point at your real Kafka (or MSK).

 **🎯 Why `poll-interval-ms: 2000` (2 seconds)?** Because **2 seconds is a good tradeoff** — **fast enough** that new products reach downstream within seconds; **slow enough** that the tray isn't hammered (a scan every 2 seconds, not every 100ms). **Tunable** — if you want faster, lower it; if you have thousands of notes, raise it and increase `batch-size`. **Configurable, not hardcoded.**

 **🎯 Why `initial-delay-ms: 2000` (2 seconds)?** Because **at startup, the mailroom (Kafka) may not be ready yet**. Waiting 2 seconds gives Kafka a moment. **If you started polling immediately at boot, you'd get "connection refused" errors** on the first cycle. **The initial delay avoids that.** **Same value as poll interval for simplicity** — but they're separate settings so you can tune independently.

 **🎯 Why `batch-size: 50`?** Because **you want to bound the cycle duration**. If the tray has 10,000 notes and you try to process all in one cycle, **the cycle takes minutes** — and while it runs, no other scheduling happens (it's single-threaded `@Scheduled`). **Batch of 50** = each cycle is ~50 × (send time) = a few seconds max. **Fast cycles = quick recovery from crashes, quick adaptation to load.** **Tunable.**

 **🎯 Why `send-timeout-ms: 10000` (10 seconds)?** Because **the `.get(10s)` on `producer.send(record)`** caps how long the clerk waits for the mailroom receipt. **If Kafka is unreachable or slow**, the clerk **fails after 10 seconds** (not forever). **This prevents the scheduler thread from stalling.** **`kafka-clients` has its own internal retries** — `send-timeout-ms` is the **outer** limit; the broker's own timeouts are shorter. **Tunable.** If your Kafka is slow, raise it. If you want faster failure, lower it.

---

### File 20.4: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRelay.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRelay.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRelay.java`

Status: `NEW` — Relay orchestrator for catalog: reads due unpublished outbox rows, publishes synchronously to Kafka, marks published or increments attempt/error; scheduled cycle can be disabled in tests.

```java
package com.example.ecommerce.catalog.outbox;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.scheduling.annotation.Scheduled;
import org.springframework.stereotype.Component;

import java.time.Clock;
import java.util.List;

@Component
public class CatalogOutboxRelay {
    private static final Logger log = LoggerFactory.getLogger(CatalogOutboxRelay.class);

    private final CatalogOutboxRepository repository;
    private final OutboxEventPublisher publisher;
    private final KafkaOutboxProperties properties;
    private final Clock clock;

    public CatalogOutboxRelay(
            CatalogOutboxRepository repository,
            OutboxEventPublisher publisher,
            KafkaOutboxProperties properties,
            Clock clock) {
        this.repository = repository;
        this.publisher = publisher;
        this.properties = properties;
        this.clock = clock;
    }

    @Scheduled(
            fixedDelayString = "${ecommerce.outbox.kafka.poll-interval-ms:2000}",
            initialDelayString = "${ecommerce.outbox.kafka.initial-delay-ms:2000}")
    public void scheduledRelay() {
        try {
            RelayResult result = relayDueEvents();
            if (result.processed() > 0) {
                log.info("Catalog outbox relay cycle processed={} published={} failed={}",
                        result.processed(), result.published(), result.failed());
            }
        } catch (RuntimeException ex) {
            log.error("Catalog outbox relay cycle failed", ex);
        }
    }

    // Each due row is published then conditionally marked; failure increments attempts for bounded retry/DLQ visibility.
    public RelayResult relayDueEvents() {
        List<OutboxMessage> due = repository.findDue(properties.getBatchSize(), properties.getMaxAttempts());
        int published = 0;
        int failed = 0;
        for (OutboxMessage message : due) {
            try {
                publisher.publish(message);
                repository.markPublished(message.eventId(), clock.instant());
                published++;
            } catch (RuntimeException ex) {
                repository.markFailed(message.eventId(), ex.getMessage());
                failed++;
                log.warn("Catalog outbox event {} publish attempt failed", message.eventId(), ex);
            }
        }
        return new RelayResult(due.size(), published, failed);
    }

    public record RelayResult(int processed, int published, int failed) {
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The mailroom clerk — the one who walks back and forth."**

 One **public method** (`relayDueEvents`) + one **scheduled wrapper** (`scheduledRelay`). The scheduled method runs **every 2 seconds** (configurable). It:
 1. **Finds due notes** (`repository.findDue(batchSize, maxAttempts)`).
 2. **For each note:**
    - **Try** `publisher.publish(message)` — sends to Kafka.
    - **If success:** `repository.markPublished(eventId, now)` — stamps it sent.
    - **If failure:** `repository.markFailed(eventId, errorMessage)` — increments attempts, records error.
 3. **Logs** the result (only if something happened).
 4. **Returns** a `RelayResult(processed, published, failed)`.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `package ...outbox;` | Package. | "Outbox folder." |
| `import ...` (7 lines) | SLF4J logger, `@Scheduled`, `@Component`, `Clock`, `List`. | "Borrow tools." |
| `@Component` | Spring bean. | "The clerk." |
| `private static final Logger log = LoggerFactory.getLogger(...)` | Logger. | "The clerk's diary." |
| `private final CatalogOutboxRepository repository;` | The tray accessor. | "The clerk's hands (to read/stamp the tray)." |
| `private final OutboxEventPublisher publisher;` | The sender. | "The clerk's envelope sender." |
| `private final KafkaOutboxProperties properties;` | The settings. | "The clerk's rulebook (batch size, max attempts)." |
| `private final Clock clock;` | UTC clock. | "The clerk's watch (for timestamps)." |
| `public CatalogOutboxRelay(...)` | Constructor. | "Spring, give me all these things." |
| `@Scheduled(fixedDelayString = "${...poll-interval-ms:2000}", initialDelayString = "${...initial-delay-ms:2000}")` | **Scheduled every 2 seconds, first delay 2 seconds.** | "**Run this method every 2 seconds, starting 2 seconds after boot.**" |
| `public void scheduledRelay() {` | The scheduled wrapper. | "The clerk's walk around." |
| `try {` | Start try. | "Try..." |
| `RelayResult result = relayDueEvents();` | Do the actual work. | "...do the relay cycle." |
| `if (result.processed() > 0) {` | Only log if something happened. | "...if there was work..." |
| `log.info("Catalog outbox relay cycle processed={} published={} failed={}", ...);` | Log result. | "...log the result." |
| `}` | End if. | "Done." |
| `} catch (RuntimeException ex) {` | Catch any uncaught error. | "If something exploded..." |
| `log.error("Catalog outbox relay cycle failed", ex);` | Log error. | "...log it and keep going (don't crash the scheduler)." |
| `}` | End catch. | "Done." |
| `}` | End method. | "Done." |
| `// Each due row is published then conditionally marked; failure increments attempts for bounded retry/DLQ visibility.` | Comment. | "**Read this comment.** It explains the retry model." |
| `public RelayResult relayDueEvents() {` | The actual relay cycle. | "**The real relay method** — callable directly for tests." |
| `List<OutboxMessage> due = repository.findDue(properties.getBatchSize(), properties.getMaxAttempts());` | **Find due notes.** | "**Ask the tray: 'give me up to 50 notes that aren't published yet and haven't hit max attempts.'**" |
| `int published = 0;` | Counter. | "How many published." |
| `int failed = 0;` | Counter. | "How many failed." |
| `for (OutboxMessage message : due) {` | For each note. | "For each note..." |
| `try {` | Try to publish. | "Try..." |
| `publisher.publish(message);` | **Send to Kafka.** | "**Take the note to the mailroom (blocking).**" |
| `repository.markPublished(message.eventId(), clock.instant());` | **Stamp it sent.** | "**Only if send succeeded, stamp the note.**" |
| `published++;` | Increment counter. | "Count it as published." |
| `} catch (RuntimeException ex) {` | If send failed. | "If mailroom refused..." |
| `repository.markFailed(message.eventId(), ex.getMessage());` | **Record the failure.** | "**Put the note back with ATTEMPTS+1 and LAST_ERROR.**" |
| `failed++;` | Increment counter. | "Count it as failed." |
| `log.warn("Catalog outbox event {} publish attempt failed", message.eventId(), ex);` | Log warning. | "Log the failure (warn, not error — will retry)." |
| `}` | End catch. | "Done." |
| `}` | End for. | "Done with all notes." |
| `return new RelayResult(due.size(), published, failed);` | Return summary. | "Return how many we processed/published/failed." |
| `}` | End method. | "Done." |
| `public record RelayResult(int processed, int published, int failed) {}` | Result record. | "A little summary card." |

 **🧠 Forever memory hook:** *"One scheduled method (`scheduledRelay`), one worker (`relayDueEvents`). **`relayDueEvents` is public so tests can call it directly without waiting for the schedule.**"*

 **🎯 Why `@Scheduled(fixedDelayString = ...)` and not `fixedRateString = ...`?** Because **`fixedDelay` waits N ms AFTER the previous cycle finishes**. `fixedRate` tries to start every N ms regardless of whether the previous cycle is still running. **For a scheduler that does I/O (Kafka sends), `fixedDelay` is correct** — if a cycle takes 3 seconds, the next cycle starts 2 seconds **after** it ends (at t=5s). **`fixedRate` would pile up cycles if they ran long.** **Choose `fixedDelay` for I/O work.**

 **🎯 Why `initialDelayString`?** Because **Kafka may not be ready at boot**. Wait 2 seconds before the first scan. **Avoids "connection refused" on first cycle.** **Tunable.**

 **🎯 Why `RelayResult` a `record`?** Because **it's an immutable data holder** — just 3 ints. Records are **perfect for this** — no boilerplate (no equals/hashCode/toString to write), **concise**. **The test asserts on `result.processed()`, `result.published()`, `result.failed()`.** **No magic — clear intent.**

 **🎯 Why `try/catch` inside `relayDueEvents` AND `try/catch` in `scheduledRelay`?** Because **they handle different things:**
 - **Inner `try/catch` (in the loop):** handles **per-note failures** — if one note fails, we still process the others. **One bad note doesn't poison the whole batch.**
 - **Outer `try/catch` (in `scheduledRelay`):** handles **cycle-level failures** — if `findDue` throws (e.g., DynamoDB unreachable), we catch it and **don't crash the scheduler thread** (which would stop all future cycles). **Resilient.**

 **Two layers of resilience.** **A single failure never kills the clerk.**

 **🎯 Why `log.warn(...)` for failed notes and `log.error(...)` for cycle failures?** Because **a failed note is expected and recoverable** — the note will retry next cycle. **WARN level** (not ERROR) signals "something went wrong but it's not critical." **A cycle failure is unexpected** — something more fundamental broke (DynamoDB down). **ERROR level** signals "needs immediate attention." **Log levels communicate severity.** **Correct levels help operators prioritize.**

 **🎯 Why only `log.info(...)` the result if `result.processed() > 0`?** Because **empty cycles would spam the logs**. If nothing was due (common case), we **don't log** — quiet logs. **If something happened**, log it. **Log noise control.** **You only see logs when there's actual work.**

---

### File 20.5: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRepository.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRepository.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/CatalogOutboxRepository.java`

Status: `NEW` — DynamoDB conditional outbox access/polling.

```java
package com.example.ecommerce.catalog.outbox;

import com.example.ecommerce.catalog.config.CatalogDynamoDbProperties;
import org.springframework.stereotype.Repository;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.PutItemRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanResponse;
import software.amazon.awssdk.services.dynamodb.model.UpdateItemRequest;

import java.time.Instant;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.UUID;

@Repository
public class CatalogOutboxRepository {
    private static final String OUTBOX_PK_PREFIX = "OUTBOX#";

    private final DynamoDbClient dynamoDbClient;
    private final String tableName;

    public CatalogOutboxRepository(DynamoDbClient dynamoDbClient, CatalogDynamoDbProperties properties) {
        this.dynamoDbClient = dynamoDbClient;
        this.tableName = properties.getTableName();
    }

    // Local slice uses a filtered Scan; for high-volume production prefer a dedicated outbox GSI/Streams or lease-based claim.
    // The PUBLISHED_AT condition makes markPublished idempotent under a duplicate relay attempt.
    public List<OutboxMessage> findDue(int limit, int maxAttempts) {
        List<OutboxMessage> messages = new ArrayList<>();
        Map<String, AttributeValue> exclusiveStartKey = null;
        while (messages.size() < limit) {
            ScanRequest.Builder builder = ScanRequest.builder()
                    .tableName(tableName)
                    .filterExpression("begins_with(PK, :prefix) AND attribute_not_exists(PUBLISHED_AT) "
                            + "AND (attribute_not_exists(ATTEMPTS) OR ATTEMPTS < :maxAttempts)")
                    .expressionAttributeValues(Map.of(
                            ":prefix", string(OUTBOX_PK_PREFIX),
                            ":maxAttempts", number(maxAttempts)))
                    .limit(limit);
            if (exclusiveStartKey != null) {
                builder.exclusiveStartKey(exclusiveStartKey);
            }
            ScanResponse response = dynamoDbClient.scan(builder.build());
            for (Map<String, AttributeValue> item : response.items()) {
                messages.add(mapMessage(item));
                if (messages.size() >= limit) {
                    break;
                }
            }
            if (!response.hasLastEvaluatedKey() || response.lastEvaluatedKey().isEmpty()) {
                break;
            }
            exclusiveStartKey = response.lastEvaluatedKey();
        }
        return messages;
    }

    public void markPublished(UUID eventId, Instant publishedAt) {
        Map<String, AttributeValue> key = outboxKey(eventId);
        dynamoDbClient.updateItem(UpdateItemRequest.builder()
                .tableName(tableName)
                .key(key)
                .updateExpression("SET PUBLISHED_AT = :publishedAt, #status = :status REMOVE LAST_ERROR")
                .conditionExpression("attribute_exists(PK) AND attribute_not_exists(PUBLISHED_AT)")
                .expressionAttributeNames(Map.of("#status", "STATUS"))
                .expressionAttributeValues(Map.of(
                        ":publishedAt", string(publishedAt.toString()),
                        ":status", string("PUBLISHED")))
                .build());
    }

    public void markFailed(UUID eventId, String error) {
        Map<String, AttributeValue> key = outboxKey(eventId);
        dynamoDbClient.updateItem(UpdateItemRequest.builder()
                .tableName(tableName)
                .key(key)
                .updateExpression("SET ATTEMPTS = if_not_exists(ATTEMPTS, :zero) + :one, "
                        + "LAST_ERROR = :error, #status = :status")
                .conditionExpression("attribute_exists(PK) AND attribute_not_exists(PUBLISHED_AT)")
                .expressionAttributeNames(Map.of("#status", "STATUS"))
                .expressionAttributeValues(Map.of(
                        ":zero", number(0),
                        ":one", number(1),
                        ":error", string(truncate(error)),
                        ":status", string("RETRY_PENDING")))
                .build());
    }

    public void putOutboxItem(OutboxRecord outbox) {
        Map<String, AttributeValue> item = new HashMap<>();
        item.put("PK", string(OUTBOX_PK_PREFIX + outbox.eventId()));
        item.put("SK", string("EVENT"));
        item.put("EVENT_ID", string(outbox.eventId().toString()));
        item.put("EVENT_TYPE", string(outbox.eventType()));
        item.put("AGGREGATE_ID", string(outbox.aggregateId()));
        item.put("PAYLOAD", string(outbox.payloadJson()));
        item.put("HEADERS", string(outbox.headersJson()));
        item.put("CREATED_AT", string(outbox.createdAt().toString()));
        dynamoDbClient.putItem(PutItemRequest.builder().tableName(tableName).item(item).build());
    }

    public Map<String, AttributeValue> getOutboxItem(UUID eventId) {
        return dynamoDbClient.getItem(software.amazon.awssdk.services.dynamodb.model.GetItemRequest.builder()
                        .tableName(tableName)
                        .key(outboxKey(eventId))
                        .build())
                .item();
    }

    private OutboxMessage mapMessage(Map<String, AttributeValue> item) {
        UUID eventId = UUID.fromString(item.get("EVENT_ID").s());
        return new OutboxMessage(
                UUID.fromString(item.get("PK").s().substring(OUTBOX_PK_PREFIX.length())),
                eventId,
                item.get("EVENT_TYPE").s(),
                item.get("AGGREGATE_ID").s(),
                item.get("PAYLOAD").s(),
                item.containsKey("HEADERS") ? item.get("HEADERS").s() : "{}",
                Instant.parse(item.get("CREATED_AT").s()),
                attributeInt(item.get("ATTEMPTS")));
    }

    private static Map<String, AttributeValue> outboxKey(UUID eventId) {
        return Map.of("PK", string(OUTBOX_PK_PREFIX + eventId), "SK", string("EVENT"));
    }

    private static int attributeInt(AttributeValue value) {
        return value == null || value.n() == null ? 0 : Integer.parseInt(value.n());
    }

    private static String truncate(String value) {
        if (value == null) {
            return "unknown error";
        }
        return value.length() <= 1000 ? value : value.substring(0, 1000);
    }

    private static AttributeValue string(String value) {
        return AttributeValue.builder().s(value).build();
    }

    private static AttributeValue number(long value) {
        return AttributeValue.builder().n(Long.toString(value)).build();
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The tray reader and stamper — the librarian's hands for the outbox."**

 Five public methods:
 1. **`findDue(limit, maxAttempts)`** — **the tray scan.** Finds up to `limit` notes that are (a) `OUTBOX#` items, (b) **not yet published** (`NOT attribute_exists(PUBLISHED_AT)`), (c) **not yet at max attempts** (`ATTEMPTS < maxAttempts`). **Handles pagination** (loops until `limit` items collected or no more pages).
 2. **`markPublished(eventId, publishedAt)`** — **the SENT stamp.** `SET PUBLISHED_AT = ..., STATUS = 'PUBLISHED' REMOVE LAST_ERROR WHERE ... AND attribute_not_exists(PUBLISHED_AT)`. **Idempotent** — if the note is already published, the condition fails and **nothing happens** (no overwrite).
 3. **`markFailed(eventId, error)`** — **the RETRY stamp.** `SET ATTEMPTS = if_not_exists(ATTEMPTS, 0) + 1, LAST_ERROR = ..., STATUS = 'RETRY_PENDING' WHERE ... AND attribute_not_exists(PUBLISHED_AT)`. **Increments attempts, records error.**
 4. **`putOutboxItem(outbox)`** — **the "write note" method** (from guide 09; kept here so this file is self-contained).
 5. **`getOutboxItem(eventId)`** — **the "read one note" method** (for tests).

### 🧒 The critical DynamoDB expressions — explained

**`findDue` filter:**
```sql
begins_with(PK, :prefix)
AND attribute_not_exists(PUBLISHED_AT)
AND (attribute_not_exists(ATTEMPTS) OR ATTEMPTS < :maxAttempts)
```

 **🧒 Kid explanation:** "**Give me notes that are:**
 1. **outbox items** (`PK` starts with `OUTBOX#`).
 2. **not yet published** (`PUBLISHED_AT` doesn't exist).
 3. **attempts below the limit** (`ATTEMPTS` doesn't exist OR it's less than `maxAttempts`).

 **Three conditions, AND'd together.** **Only notes meeting all three are returned.** **The filter prevents re-processing published notes AND prevents retrying dead notes.**"

**`markPublished` update:**
```sql
SET PUBLISHED_AT = :publishedAt, #status = :status REMOVE LAST_ERROR
WHERE ... AND attribute_not_exists(PUBLISHED_AT)
```

 **🧒 Kid explanation:** "**Stamp the note sent — but ONLY if it's not already sent.** The `attribute_not_exists(PUBLISHED_AT)` condition ensures **idempotency**. If the note is already sent (e.g., a race between two clerks), the update **fails silently** — no overwrite. **Also removes `LAST_ERROR`** — the note is now clean. **Sets `STATUS = 'PUBLISHED'`.** **One atomic update — no partial states.**"

**`markFailed` update:**
```sql
SET ATTEMPTS = if_not_exists(ATTEMPTS, :zero) + :one,
    LAST_ERROR = :error,
    #status = :status
WHERE ... AND attribute_not_exists(PUBLISHED_AT)
```

 **🧒 Kid explanation:** "**Bump the attempts counter, record the error, mark RETRY_PENDING.** The `if_not_exists(ATTEMPTS, :zero) + :one` is a **safe increment** — if `ATTEMPTS` doesn't exist yet, start at 0 then add 1. **Result: 1.** If `ATTEMPTS` is 3, **result: 4.** The condition `attribute_not_exists(PUBLISHED_AT)` ensures **we don't touch already-published notes**. **One atomic update.**"

### 🧒 Line-by-line explanation (highlights)

| Line | What it means | Kid explanation |
|---|---|---|
| `@Repository` | Spring bean. | "The tray reader." |
| `OUTBOX_PK_PREFIX = "OUTBOX#"` | Prefix constant. | "**Every outbox item's PK starts with `OUTBOX#`.**" |
| `findDue(limit, maxAttempts)` | The tray scan. | "**Give me up to `limit` due notes, ignoring those with `attempts >= maxAttempts`.**" |
| `while (messages.size() < limit)` | Pagination loop. | "**Keep scanning until we have `limit` notes OR no more pages.**" |
| `ScanRequest.builder()...` | Build the scan. | "**Ask DynamoDB for these notes.**" |
| `.filterExpression(...)` | The filter. | "**Only outbox items, not published, attempts < maxAttempts.**" |
| `.limit(limit)` | Page size. | "**Ask for up to `limit` items per page.**" |
| `if (exclusiveStartKey != null) builder.exclusiveStartKey(...)` | Continue from last page. | "**Start where the last page ended.**" |
| `ScanResponse response = dynamoDbClient.scan(...)` | Run the scan. | "**Execute the scan.**" |
| `for (Map<String, AttributeValue> item : response.items())` | For each returned row. | "**For each note...**" |
| `messages.add(mapMessage(item))` | Map to `OutboxMessage`. | "**...wrap it in our record.**" |
| `if (messages.size() >= limit) break` | Stop at limit. | "**Stop at `limit` notes.**" |
| `if (!response.hasLastEvaluatedKey() \|\| ...isEmpty())` | No more pages? | "**Last page? Stop.**" |
| `exclusiveStartKey = response.lastEvaluatedKey()` | Continue. | "**Grab the next-page token.**" |
| `markPublished(eventId, publishedAt)` | Stamp sent. | "**Mark it published — but only if not already published.**" |
| `.updateExpression("SET ... REMOVE ...")` | The update. | "**Set PUBLISHED_AT + STATUS, remove LAST_ERROR.**" |
| `.conditionExpression("attribute_exists(PK) AND attribute_not_exists(PUBLISHED_AT)")` | The condition. | "**Only if the row exists AND isn't already published.**" |
| `markFailed(eventId, error)` | Stamp failed. | "**Mark it failed — attempts++, LAST_ERROR, STATUS=RETRY_PENDING.**" |
| `.updateExpression("SET ATTEMPTS = if_not_exists(ATTEMPTS, :zero) + :one, ...")` | Atomic increment. | "**Increment attempts, safely.**" |
| `truncate(error)` | Cap error message. | "**Truncate to 1000 chars** — DynamoDB has limits." |
| `putOutboxItem(outbox)` | Write one note. | "**Put a note in the tray.**" (From guide 09.) |
| `getOutboxItem(eventId)` | Read one note. | "**Read one note** (for tests)." |
| `attributeInt(...)` | Null-safe int. | "**If `ATTEMPTS` is missing, return 0.**" |
| `string(...)` / `number(...)` | DynamoDB helpers. | "**Wrap Java string/number in `AttributeValue`.**" |

 **🧠 Forever memory hook:** *"Five public methods: `findDue`, `markPublished`, `markFailed`, `putOutboxItem`, `getOutboxItem`. **`findDue` filter has 3 conditions: `OUTBOX#` prefix, `NOT PUBLISHED_AT`, `ATTEMPTS < maxAttempts`.** **`markPublished` condition is `NOT attribute_exists(PUBLISHED_AT)`** — idempotent."*

 **🎯 Why filtered `Scan` and not `Query`?** Because **DynamoDB `Query` requires an index** (a GSI or LSI) — you can only query on an indexed key. **The `OUTBOX#` prefix is part of the PK** — but **we don't have a GSI on `PUBLISHED_AT`** or `ATTEMPTS`. **To query efficiently, you'd need a GSI.** **The local slice uses a `Scan` with a `FilterExpression`** — **the filter is applied AFTER the scan reads all items**. **This is inefficient for large tables** (reads all items then filters). **For a small table (catalog-service local), it's fine.** **The comment explicitly says: "for high-volume production prefer a dedicated outbox GSI/Streams or lease-based claim."** **Honest about the tradeoff.**

 **🎯 Why `attribute_not_exists(PUBLISHED_AT)` in `markPublished`?** Because **two relay instances could try to publish the same note simultaneously** (if you scale out horizontally — not supported yet, but defensive). **The condition makes the mark idempotent** — only the **first** succeeds. **The second** silently no-ops (DynamoDB throws `ConditionalCheckFailedException` — but the code doesn't catch it, so it would bubble up). **Wait — that's actually a problem for horizontal scaling.** **The comment in `findDue` says "high-volume production should move to... lease-based claim before horizontal relay scaling."** **Honest about the limitation.** **For a single relay instance (the current setup), the condition is defensive belt-and-suspenders.** **For horizontal scaling, you'd need a lease.** **Deferred to future slice.**

 **🎯 Why `findDue` pagination loop?** Because **DynamoDB Scan returns at most 1 MB per response** (or `limit` items, whichever is smaller). **If there are 50 notes total but the response only contains 10** (due to 1 MB limit or DynamoDB's internal batching), **you need to loop with `exclusiveStartKey`** to get more. **The loop continues until `limit` notes collected OR no more pages.** **Correct pagination.** **Handles DynamoDB's real behavior.**

 **🎯 Why `truncate(error)` to 1000 chars?** Because **DynamoDB has item size limits** — each `AttributeValue` can be up to 400 KB, but there's also a **4 KB limit per item** for some tables. **Error messages can be long** (stack traces, HTTP responses). **Truncating to 1000 chars** keeps the item small while preserving the essential error info. **If `error` is `null`**, returns `"unknown error"` — **never null, always a string.** **Robust.**

---

### File 20.6: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxMessagingConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxMessagingConfig.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxMessagingConfig.java`

Status: `NEW` — Builds idempotent acks=all KafkaProducer bean with bounded timeouts; no Spring Kafka abstraction hides producer settings.

```java
package com.example.ecommerce.catalog.outbox;

import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerConfig;
import org.apache.kafka.common.serialization.StringSerializer;
import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

import java.util.Properties;

@Configuration
@EnableConfigurationProperties(KafkaOutboxProperties.class)
public class KafkaOutboxMessagingConfig {
    @Bean(destroyMethod = "close")
    KafkaProducer<String, String> outboxKafkaProducer(KafkaOutboxProperties properties) {
        Properties config = new Properties();
        config.put(ProducerConfig.BOOTSTRAP_SERVERS_CONFIG, properties.getBootstrapServers());
        config.put(ProducerConfig.CLIENT_ID_CONFIG, properties.getClientId());
        config.put(ProducerConfig.ACKS_CONFIG, "all");
        config.put(ProducerConfig.ENABLE_IDEMPOTENCE_CONFIG, "true");
        config.put(ProducerConfig.MAX_IN_FLIGHT_REQUESTS_PER_CONNECTION, "5");
        config.put(ProducerConfig.RETRIES_CONFIG, Integer.toString(Integer.MAX_VALUE));
        config.put(ProducerConfig.DELIVERY_TIMEOUT_MS_CONFIG, "120000");
        config.put(ProducerConfig.REQUEST_TIMEOUT_MS_CONFIG, "30000");
        config.put(ProducerConfig.KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        config.put(ProducerConfig.VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName());
        return new KafkaProducer<>(config);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The Kafka walkie-talkie builder — sets up the `KafkaProducer` with the RIGHT safety settings."**

 One bean: **`KafkaProducer<String, String>`** — the walkie-talkie that sends to Kafka. **Configured with:**
 - `bootstrap.servers` — where's the mailroom?
 - `client.id` — the clerk's name.
 - `acks = "all"` — **wait for ALL replicas to confirm** (strongest durability).
 - `enable.idempotence = true` — **no duplicate sends even if retries happen** (within a session).
 - `max.in.flight.requests.per.connection = 5` — **up to 5 in-flight requests** (idempotence requires <= 5).
 - `retries = Integer.MAX_VALUE` — **retry forever** (within the delivery timeout).
 - `delivery.timeout.ms = 120000` — **total time for a send** (2 minutes).
 - `request.timeout.ms = 30000` — **time per individual request** (30 seconds).
 - `key.serializer = StringSerializer` — keys are strings.
 - `value.serializer = StringSerializer` — values are strings (JSON).
 - **`destroyMethod = "close"`** — when Spring shuts down, **close the producer** (flush buffers, release resources).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Configuration` | Spring config class. | "This file builds the walkie-talkie." |
| `@EnableConfigurationProperties(KafkaOutboxProperties.class)` | Enable the properties class. | "Turn on the outbox settings box." |
| `@Bean(destroyMethod = "close")` | "Create a bean, close it on shutdown." | "**Build one walkie-talkie, close it when Spring shuts down.**" |
| `KafkaProducer<String, String> outboxKafkaProducer(...)` | The factory method. | "The walkie-talkie builder." |
| `Properties config = new Properties();` | Config map. | "Start a settings map." |
| `config.put(BOOTSTRAP_SERVERS_CONFIG, ...)` | Where's Kafka. | "Where's the mailroom?" |
| `config.put(CLIENT_ID_CONFIG, ...)` | Client name. | "The walkie-talkie's name." |
| `config.put(ACKS_CONFIG, "all")` | **Wait for all replicas.** | "**Wait for ALL mailroom copies to confirm.**" |
| `config.put(ENABLE_IDEMPOTENCE_CONFIG, "true")` | **No duplicate sends within session.** | "**Don't accidentally send twice if you retry.**" |
| `config.put(MAX_IN_FLIGHT_REQUESTS_PER_CONNECTION, "5")` | Max 5 in-flight. | "**Up to 5 walking messages.** (Idempotence requires ≤5.)" |
| `config.put(RETRIES_CONFIG, Integer.MAX_VALUE)` | Retry forever. | "**Retry indefinitely** (bounded by delivery timeout)." |
| `config.put(DELIVERY_TIMEOUT_MS_CONFIG, "120000")` | 2 min total timeout. | "**Total send timeout — 2 minutes.**" |
| `config.put(REQUEST_TIMEOUT_MS_CONFIG, "30000")` | 30s per request. | "**Each individual request — 30 seconds.**" |
| `config.put(KEY_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName())` | Key serializer. | "**Keys are strings.**" |
| `config.put(VALUE_SERIALIZER_CLASS_CONFIG, StringSerializer.class.getName())` | Value serializer. | "**Values are strings (JSON).**" |
| `return new KafkaProducer<>(config);` | Build the producer. | "Create the walkie-talkie." |

 **🧠 Forever memory hook:** *"10 producer settings: bootstrap, client-id, acks=all, idempotence=true, max-in-flight=5, retries=MAX, delivery-timeout=120s, request-timeout=30s, key-serializer=String, value-serializer=String."*

 **🎯 Why `acks = "all"`?** Because **`acks=all` is the strongest durability guarantee** — the producer waits for **ALL in-sync replicas** to confirm the write before considering it successful. **If one replica fails**, the write still succeeds on others (assuming they have the data). **`acks=1`** (only leader) is **weaker** — if the leader crashes after ack but before replication, the message is lost. **`acks=0`** (fire and forget) is **unsafe** — no confirmation at all. **For outbox events, we want strong durability.** **`acks=all`.**

 **🎯 Why `enable.idempotence = true`?** Because **it prevents duplicate records within a producer session** — if the producer sends record X, gets a network timeout, retries, and the broker **actually got it the first time**, **idempotence prevents the second send from creating a duplicate**. The broker tracks a **producer ID + sequence number** and deduplicates within that session. **Note the limitation:** idempotence is **per producer session** — if the producer restarts, the producer ID changes, and dedupe doesn't apply. **But combined with consumer dedupe by `eventId`**, we get effectively exactly-once. **Belt and suspenders.**

 **🎯 Why `max.in.flight.requests.per.connection = 5`?** Because **idempotence requires ≤ 5** in-flight requests (Kafka's constraint). **Kafka preserves ordering per partition** even with 5 in-flight — the broker re-sequences them. **If you set > 5**, the producer **disables idempotence** (or refuses to start). **5 is the max for idempotence.** **Keeping the max gives you throughput while preserving order.**

 **🎯 Why `retries = Integer.MAX_VALUE`?** Because **idempotence makes retries safe** — duplicates are prevented. **Retrying forever (within the delivery timeout)** maximizes the chance the record gets through. **If the delivery timeout (120s) elapses without success, the producer gives up** — throws a `TimeoutException`. **But within that 2 minutes, it retries as much as needed.** **Maximum effort, bounded time.**

 **🎯 Why `delivery.timeout.ms = 120000` (2 min)?** Because **this is the total time from `send()` call to the final success or failure**. **It covers all retries**. **2 minutes is generous** — plenty of time for transient broker hiccups. **But bounded** — if Kafka is truly down, the producer fails after 2 minutes instead of hanging forever. **The clerk's `send-timeout-ms: 10000` (10s) is shorter** — so the clerk **gives up at 10s** (its own timeout), while the producer is still retrying internally. **The clerk's timeout wins** — the relay **fails the note** and moves on. **The producer's internal retries continue in the background** (until 2 min), but their results are **not awaited** by the clerk. **The note is already marked failed.** **Hmm — this could lead to "phantom" successes after failure!** **Wait — no.** Let's trace: the clerk calls `producer.send(record).get(10s)`. If the producer **succeeds within 10s**, `get(10s)` returns the metadata. **Good.** If the producer **doesn't succeed within 10s**, `get(10s)` throws `TimeoutException`. The clerk catches it, **marks the note failed**. **Meanwhile, the producer is still retrying** — if it eventually succeeds (at t=30s), **the record IS in Kafka, but the note was already marked failed**. **Next cycle, the clerk retries the note** — **sends it AGAIN**. **Now there are TWO copies of the record in Kafka** — one from the phantom success, one from the retry. **Consumers dedupe by `eventId`** — the second copy is ignored. **At-least-once delivery, with idempotent consumers = effectively exactly-once.** **This is the standard Kafka pattern.** **Honest: duplicates happen, but consumers handle them.** **The `eventId` header is essential.**

 **🎯 Why `StringSerializer` for both key and value?** Because **we're sending strings** — the key is the aggregate ID (string), the value is the JSON payload (string). **`StringSerializer` is the simplest.** **No custom serialization logic.** **The JSON is built upstream** (in `OutboxEventPublisher`, from the outbox row's `PAYLOAD` column, which was serialized in guide 09). **The producer just sends bytes.** **Simple.**

 **🎯 Why `destroyMethod = "close"`?** Because **`KafkaProducer` holds network connections and buffers** — it needs to be **closed** on shutdown. **The `@Bean(destroyMethod = "close")` annotation tells Spring: "when the application context shuts down, call `producer.close()`."** **Without this, the producer might not flush pending sends or release resources.** **Clean shutdown.** **No resource leaks.**

---

### File 20.7: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxProperties.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxProperties.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxProperties.java`

Status: `NEW` — Typed `ecommerce.outbox.kafka` configuration properties with inline comments explaining each operational setting.

```java
package com.example.ecommerce.catalog.outbox;

import org.springframework.boot.context.properties.ConfigurationProperties;

@ConfigurationProperties(prefix = "ecommerce.outbox.kafka")
public class KafkaOutboxProperties {
    // Local Kafka bootstrap by default; production overrides via KAFKA_BOOTSTRAP_SERVERS with TLS/SASL.
    private String bootstrapServers = "127.0.0.1:19092";
    private String clientId = "catalog-service-outbox-relay";
    // Scheduled poll delay; small enough for low latency, large enough not to hammer the outbox table.
    private long pollIntervalMs = 2000L;
    private long initialDelayMs = 2000L;
    // After maxAttempts a row remains unpublished with attempts >= maxAttempts: operator-visible DLQ state.
    private int maxAttempts = 10;
    // Caps rows per relay cycle to bound transaction/lock duration and memory.
    private int batchSize = 50;
    // Bounds blocking Kafka send so a broker outage cannot stall the scheduler forever.
    private long sendTimeoutMs = 10000L;

    public String getBootstrapServers() {
        return bootstrapServers;
    }

    public void setBootstrapServers(String bootstrapServers) {
        this.bootstrapServers = bootstrapServers;
    }

    public String getClientId() {
        return clientId;
    }

    public void setClientId(String clientId) {
        this.clientId = clientId;
    }

    public long getPollIntervalMs() {
        return pollIntervalMs;
    }

    public void setPollIntervalMs(long pollIntervalMs) {
        this.pollIntervalMs = pollIntervalMs;
    }

    public long getInitialDelayMs() {
        return initialDelayMs;
    }

    public void setInitialDelayMs(long initialDelayMs) {
        this.initialDelayMs = initialDelayMs;
    }

    public int getMaxAttempts() {
        return maxAttempts;
    }

    public void setMaxAttempts(int maxAttempts) {
        this.maxAttempts = maxAttempts;
    }

    public int getBatchSize() {
        return batchSize;
    }

    public void setBatchSize(int batchSize) {
        this.batchSize = batchSize;
    }

    public long getSendTimeoutMs() {
        return sendTimeoutMs;
    }

    public void setSendTimeoutMs(long sendTimeoutMs) {
        this.sendTimeoutMs = sendTimeoutMs;
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The clerk's rulebook — a typed Java class that reads the `ecommerce.outbox.kafka` section of `application.yml`."**

 Seven fields, each with a **default value** and a **getter/setter pair**:
 - `bootstrapServers` — default `127.0.0.1:19092`
 - `clientId` — default `catalog-service-outbox-relay`
 - `pollIntervalMs` — default `2000L` (2s)
 - `initialDelayMs` — default `2000L` (2s)
 - `maxAttempts` — default `10`
 - `batchSize` — default `50`
 - `sendTimeoutMs` — default `10000L` (10s)

 **`@ConfigurationProperties(prefix = "ecommerce.outbox.kafka")`** tells Spring: "map the YAML values under `ecommerce.outbox.kafka` to these fields." **Type-safe config.**

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@ConfigurationProperties(prefix = "ecommerce.outbox.kafka")` | "Map YAML under this prefix to this class." | "Read the outbox Kafka settings from the YAML." |
| `private String bootstrapServers = "127.0.0.1:19092";` + getter/setter | Kafka bootstrap. | "**Where's the mailroom?**" |
| `private String clientId = "catalog-service-outbox-relay";` + getter/setter | Client name. | "**The clerk's name.**" |
| `private long pollIntervalMs = 2000L;` + getter/setter | Poll interval. | "**Walk every 2 seconds.**" |
| `private long initialDelayMs = 2000L;` + getter/setter | First walk delay. | "**Wait 2 seconds before first walk.**" |
| `private int maxAttempts = 10;` + getter/setter | Max retries. | "**Give up after 10 tries.**" |
| `private int batchSize = 50;` + getter/setter | Batch size. | "**Up to 50 notes per trip.**" |
| `private long sendTimeoutMs = 10000L;` + getter/setter | Send timeout. | "**Wait 10s for mailroom receipt.**" |

 **🧠 Forever memory hook:** *"Seven fields, seven getter/setter pairs. One prefix: `ecommerce.outbox.kafka`. All with defaults."*

 **🎯 Why all defaults, no required fields?** Because **this slice works out of the box** — if you don't set any env vars, **the defaults kick in** and connect to local Kafka (`127.0.0.1:19092`) with reasonable timings. **The service starts and runs.** **For production**, you **override** via env vars (`KAFKA_BOOTSTRAP_SERVERS`, `OUTBOX_MAX_ATTEMPTS`, etc.) or via `application.yml` in prod profile. **Defaults for local, overrides for prod.** **Convenient.**

 **🎯 Why separate `pollIntervalMs` and `initialDelayMs`?** Because **they serve different purposes.** `pollIntervalMs` = **how often after startup** to poll. `initialDelayMs` = **how long to wait before the first poll**. **You might want the first poll sooner** (e.g., `initialDelayMs = 500` for faster startup), but **subsequent polls slower** (`pollIntervalMs = 5000` for lower load). **Or vice versa** — wait longer at boot (Kafka may not be ready), then poll faster. **Separate settings = flexibility.** **Same value (2000) in the default for simplicity, but they're tunable independently.**

---

### File 20.8: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxSchedulingConfig.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxSchedulingConfig.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaOutboxSchedulingConfig.java`

Status: `NEW` — Conditionally enables Spring scheduling for the relay (`ecommerce.outbox.kafka.scheduling-enabled`) so non-relay tests stay quiet.

```java
package com.example.ecommerce.catalog.outbox;

import org.springframework.boot.autoconfigure.condition.ConditionalOnProperty;
import org.springframework.context.annotation.Configuration;
import org.springframework.scheduling.annotation.EnableScheduling;

// Scheduling is disabled in tests that do not exercise the relay to avoid background Kafka traffic.
@Configuration
@EnableScheduling
@ConditionalOnProperty(name = "ecommerce.outbox.kafka.scheduling-enabled", havingValue = "true", matchIfMissing = true)
public class KafkaOutboxSchedulingConfig {
}
```

### 🧒 What is this file? (Analogy)

 **"The 'on/off switch' for the clerk's walking."**

 This tiny config class has **`@EnableScheduling`** — **turns on Spring's scheduling** (so `@Scheduled` methods actually run). **But** it has **`@ConditionalOnProperty(...)`** — **only turns on if `ecommerce.outbox.kafka.scheduling-enabled` is `true` (or not set — `matchIfMissing = true`).**

 **Why?** Because **when tests run, the background clerk keeps walking every 2 seconds**, **constantly polling Kafka and DynamoDB**, **noise in the logs**, **contention with test assertions**, **sometimes the test's own Kafka container might not be ready yet**. **Tests that don't specifically test the relay** (health tests, product tests) **don't want the background traffic**. **So they set `scheduling-enabled = false`** → `@EnableScheduling` is **not applied** → **`@Scheduled` methods don't fire**.

 **Only the relay test** (which wants to test the relay) **leaves `scheduling-enabled = true`** (default) — **but actually, it also sets it false and calls `relay.relayDueEvents()` manually!** **Wait — let me check.** Yes — `CatalogOutboxRelayIntegrationTests` has `properties = "ecommerce.outbox.kafka.scheduling-enabled=false"` too. **It calls `relay.relayDueEvents()` directly**, not via the scheduler. **So NO test relies on the scheduler being on.** **Tests are deterministic** — they call `relayDueEvents()` explicitly, asserting on the returned result. **No background noise.**

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Configuration` | "This class provides configuration." | "This file configures scheduling." |
| `@EnableScheduling` | "Turn on Spring scheduling." | "**Enable `@Scheduled` methods to run.**" |
| `@ConditionalOnProperty(name = "ecommerce.outbox.kafka.scheduling-enabled", havingValue = "true", matchIfMissing = true)` | **Only if this property is true (or missing).** | "**Only enable if `scheduling-enabled` is `true` or not set. If it's `false`, don't enable.**" |

 **🧠 Forever memory hook:** *"One config class, one property: `scheduling-enabled`. Default = on (production). Tests set it to `false`."*

 **🎯 Why `matchIfMissing = true`?** Because **in production, you don't want to explicitly set `scheduling-enabled=true`** — **the scheduler should be ON by default**. **If the property is missing, `matchIfMissing = true` makes it default to true.** **If a test sets it to `false`**, the config is **not applied** → **scheduler off**. **Production default = on. Test override = off.** **Convenient.**

 **🎯 Why does the relay test ALSO set `scheduling-enabled=false`?** Because **the relay test calls `relay.relayDueEvents()` directly** — it **doesn't want the background clerk firing too**. **The test controls exactly when the relay runs** — **deterministic**. **Background scheduler = flaky tests.** **Setting it false = reliable tests.** **Even for the relay test itself.**

 **🎯 Why a separate `KafkaOutboxSchedulingConfig` class and not `@EnableScheduling` on the `CatalogOutboxRelay` class?** Because **`@EnableScheduling` on the relay class wouldn't be conditionally applied** — you'd have to remove it to disable. **With a separate config class**, the whole `@EnableScheduling` bean is **conditional**. **Clean separation of concerns** — **relay logic vs. scheduling setup**. **Testable, toggleable.**

 **🎯 Why not use `@ConditionalOnProperty` on the `@Scheduled` method itself?** Because **`@Scheduled` doesn't support `@ConditionalOnProperty`** (that annotation works on beans, not methods). **The way to conditionally disable scheduling is to conditionally disable `@EnableScheduling`** — which is done at the config class level. **The pattern in this slice.**

---

### File 20.9: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaTopicResolver.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaTopicResolver.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/KafkaTopicResolver.java`

Status: `NEW` — Allow-list mapping from eventType prefix to approved Kafka topic; unknown event types fail into outbox retry/DLQ state rather than creating arbitrary topics.

```java
package com.example.ecommerce.catalog.outbox;

import org.springframework.stereotype.Component;

import java.util.Map;

// Explicit allow-list mapping prevents a malformed outbox eventType from creating arbitrary Kafka topics.
@Component
public class KafkaTopicResolver {
    private static final Map<String, String> PREFIX_TO_TOPIC = Map.of(
            "catalog.", "ecom.catalog.v1",
            "orders.", "ecom.orders.v1",
            "inventory.", "ecom.inventory.v1",
            "payments.", "ecom.payments.v1",
            "invoices.", "ecom.invoices.v1",
            "notifications.", "ecom.notifications.v1",
            "analytics.", "ecom.analytics.v1");

    public String topicFor(String eventType) {
        for (Map.Entry<String, String> entry : PREFIX_TO_TOPIC.entrySet()) {
            if (eventType.startsWith(entry.getKey())) {
                return entry.getValue();
            }
        }
        throw new IllegalArgumentException("No Kafka topic mapping for event type: " + eventType);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The mailbox directory — a fixed list of approved topics."**

 **A `Map<String, String>`** of **eventType prefix → topic name**:

 | Prefix | Topic |
 |---|---|
 | `catalog.` | `ecom.catalog.v1` |
 | `orders.` | `ecom.orders.v1` |
 | `inventory.` | `ecom.inventory.v1` |
 | `payments.` | `ecom.payments.v1` |
 | `invoices.` | `ecom.invoices.v1` |
 | `notifications.` | `ecom.notifications.v1` |
 | `analytics.` | `ecom.analytics.v1` |

 **`topicFor(eventType)`** — **walks the map**, returns the topic for the **first matching prefix**. **If nothing matches** → **throws `IllegalArgumentException`**. **That exception becomes the `LAST_ERROR`** for the outbox row. **The note fails.** **No arbitrary topics created.** **No mailbox sprawl.**

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Component` | Spring bean. | "The mailbox directory." |
| `private static final Map<String, String> PREFIX_TO_TOPIC = Map.of(...)` | **The fixed list.** | "**Seven approved prefixes → topics.**" |
| `"catalog.", "ecom.catalog.v1"` | Catalog prefix. | "Events starting with `catalog.` go to `ecom.catalog.v1`." |
| `"orders.", "ecom.orders.v1"` | Orders prefix. | "Events starting with `orders.` go to `ecom.orders.v1`." |
| `"inventory.", "ecom.inventory.v1"` | Inventory prefix. | "Events starting with `inventory.` go to `ecom.inventory.v1`." |
| `"payments.", "ecom.payments.v1"` | Payments prefix. | "Events starting with `payments.` go to `ecom.payments.v1`." |
| `"invoices.", "ecom.invoices.v1"` | Invoices prefix. | "Events starting with `invoices.` go to `ecom.invoices.v1`." |
| `"notifications.", "ecom.notifications.v1"` | Notifications prefix. | "Events starting with `notifications.` go to `ecom.notifications.v1`." |
| `"analytics.", "ecom.analytics.v1"` | Analytics prefix. | "Events starting with `analytics.` go to `ecom.analytics.v1`." |
| `public String topicFor(String eventType) {` | Look up the topic. | "**What topic for this event type?**" |
| `for (Map.Entry<String, String> entry : PREFIX_TO_TOPIC.entrySet()) {` | Loop through prefixes. | "For each approved prefix..." |
| `if (eventType.startsWith(entry.getKey())) {` | Does eventType start with this prefix? | "...does the event type start with it?" |
| `return entry.getValue();` | Yes → return the topic. | "...return the topic." |
| `}` | End if. | "Done." |
| `}` | End for. | "Done." |
| `throw new IllegalArgumentException("No Kafka topic mapping for event type: " + eventType);` | No match → throw. | "**No mailbox found → shout loudly.**" |

 **🧠 Forever memory hook:** *"Seven prefixes → seven topics. Unknown prefix = throw. **No arbitrary topics. No mailbox sprawl.**"*

 **🎯 Why an allow-list and not "derive topic from eventType"?** Because **if you derived the topic** (e.g., `eventType.split("\\.")[0]` → topic), **a malformed eventType could create a NEW topic in Kafka** (Kafka auto-creates topics by default). **If an attacker or bug produces `eventType = "aaaaaaaaaaa.catalog.v1"`** (some injection), you'd get a **new topic `aaaaaaaaaaa`** with **garbage**. **Allow-list prevents this** — only **7 approved topics** exist, period. **No sprawl, no injection.** **This is the same principle as "deny by default"** in security (guide 13) — **fail closed, not open.** **Safety.**

 **🎯 Why the list includes `orders.`, `inventory.`, etc., even though this is `catalog-service`?** Because **the same `KafkaTopicResolver` pattern will be copied** to the outbox/consumer slices for `order-service` (book 21), `inventory-service` (22), etc. **The list is a **shared standard** — the family's "approved topics." **Each service uses the same list.** **No drift.** **And it's a good reference for future readers** — they can see all the approved topics in one place.

 **🎯 Why `IllegalArgumentException` and not a custom exception?** Because **`IllegalArgumentException` is a standard Java exception** — well-known, no custom class needed. **The `CatalogOutboxRelay` catches `RuntimeException`** (which `IllegalArgumentException` extends) — so it **handles it uniformly with any other publish error**. **No special-case code needed.** **Simple.**

 **🎯 Why throw instead of returning a default topic?** Because **a missing mapping is a genuine error** — it means **an event type exists that we didn't plan for**. **Throwing makes it visible** (in `LAST_ERROR`), **so an operator can investigate and add the mapping**. **Silently sending to a default topic would hide the problem** — the event would sit in a wrong topic, never processed, **invisible**. **Throw = visible. Silent = lost.** **Fail loud.**

---

### File 20.10: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxEventPublisher.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxEventPublisher.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxEventPublisher.java`

Status: `NEW` — Synchronous producer send with eventId/eventType/correlationId/schemaSubject headers and blocking broker acknowledgement; full payload JSON unchanged.

```java
package com.example.ecommerce.catalog.outbox;

import org.apache.kafka.clients.producer.KafkaProducer;
import org.apache.kafka.clients.producer.ProducerRecord;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Component;
import tools.jackson.core.type.TypeReference;
import tools.jackson.databind.ObjectMapper;

import java.nio.charset.StandardCharsets;
import java.util.Map;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.TimeoutException;

@Component
public class OutboxEventPublisher {
    private static final Logger log = LoggerFactory.getLogger(OutboxEventPublisher.class);
    private static final TypeReference<Map<String, String>> HEADER_MAP = new TypeReference<>() { };

    private final KafkaProducer<String, String> producer;
    private final KafkaTopicResolver topicResolver;
    private final KafkaOutboxProperties properties;
    private final ObjectMapper objectMapper;

    public OutboxEventPublisher(
            KafkaProducer<String, String> producer,
            KafkaTopicResolver topicResolver,
            KafkaOutboxProperties properties,
            ObjectMapper objectMapper) {
        this.producer = producer;
        this.topicResolver = topicResolver;
        this.properties = properties;
        this.objectMapper = objectMapper;
    }

    // Publish is synchronous so the relay only marks an outbox row published after broker acknowledgement.
    // At-least-once delivery is possible across a crash after broker ack and before DB mark; consumers dedupe by eventId.
    public void publish(OutboxMessage message) {
        String topic = topicResolver.topicFor(message.eventType());
        ProducerRecord<String, String> record = new ProducerRecord<>(
                topic, message.aggregateId(), message.payloadJson());
        // eventId enables consumer idempotency; correlationId/schemaSubject support tracing and contract checks.
        Map<String, String> headers = parseHeaders(message.headersJson());
        record.headers().add("eventId", message.eventId().toString().getBytes(StandardCharsets.UTF_8));
        record.headers().add("eventType", message.eventType().getBytes(StandardCharsets.UTF_8));
        for (Map.Entry<String, String> entry : headers.entrySet()) {
            record.headers().add(entry.getKey(), entry.getValue().getBytes(StandardCharsets.UTF_8));
        }
        try {
            var metadata = producer.send(record).get(properties.getSendTimeoutMs(), TimeUnit.MILLISECONDS);
            log.info("Published event {} type={} topic={} partition={} offset={}",
                    message.eventId(), message.eventType(), topic, metadata.partition(), metadata.offset());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException("Interrupted while publishing outbox event " + message.eventId(), ex);
        } catch (ExecutionException | TimeoutException ex) {
            throw new IllegalStateException("Failed to publish outbox event " + message.eventId()
                    + " to topic " + topic + ": " + rootMessage(ex), ex);
        }
    }

    private Map<String, String> parseHeaders(String headersJson) {
        if (headersJson == null || headersJson.isBlank()) {
            return Map.of();
        }
        try {
            Map<String, String> parsed = objectMapper.readValue(headersJson, HEADER_MAP);
            return parsed == null ? Map.of() : parsed;
        } catch (RuntimeException ex) {
            throw new IllegalStateException("Outbox headers are not valid JSON", ex);
        }
    }

    private static String rootMessage(Throwable error) {
        Throwable current = error;
        while (current.getCause() != null) {
            current = current.getCause();
        }
        return current.getMessage() == null ? current.getClass().getSimpleName() : current.getMessage();
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The envelope maker and sender — takes a note, wraps it in an envelope with 4 stamps, and hands it to the mailroom."**

 One **public method**: **`publish(message)`**. It:
 1. **Asks the topic resolver** → `ecom.catalog.v1`.
 2. **Builds a `ProducerRecord`**: **key = aggregateId**, **value = payloadJson**.
 3. **Adds 4 headers**: `eventId`, `eventType`, **plus any headers from `message.headersJson()`** (which typically includes `schemaSubject` and `correlationId` — written by guide 09's `CatalogEventFactory`).
 4. **Calls `producer.send(record).get(sendTimeoutMs, MILLISECONDS)`** — **BLOCKING**. Waits up to `sendTimeoutMs` (10s) for the mailroom receipt.
 5. **Logs success** with partition + offset.
 6. **On failure** (interrupted, timeout, execution error) → **throws `IllegalStateException`** with the root cause message. **The relay catches this** and calls `markFailed`.

### 🧒 The critical `producer.send(record).get(...)` line — explained

```java
var metadata = producer.send(record).get(properties.getSendTimeoutMs(), TimeUnit.MILLISECONDS);
```

 **🧒 Kid explanation:** "**This ONE line does the blocking send.**
 - `producer.send(record)` — **returns a `Future<RecordMetadata>`**. **The send is started, but not yet complete.** The future completes when the broker acks.
 - `.get(10_000, MILLISECONDS)` — **blocks the current thread** (the clerk's thread) **until the future completes or 10 seconds elapse**. **Returns `RecordMetadata`** (partition, offset, timestamp) on success. **Throws `TimeoutException`** if not acked in 10s. **Throws `ExecutionException`** if the send failed (broker error). **Throws `InterruptedException`** if the thread was interrupted.
 - `var metadata = ...` — **captures the result**. We log the partition and offset — **useful for debugging** (you can find the record in Kafka by offset).

 **The blocking `.get()` is why the relay is synchronous.** It **waits for the mailroom to confirm** before proceeding to mark the note published. **No fire-and-forget. No silent loss.**"

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Component` | Spring bean. | "The envelope maker." |
| `HEADER_MAP = new TypeReference<Map<String, String>>() {}` | Type reference for JSON deserialization. | "**Tells Jackson: parse this JSON into a `Map<String, String>`.**" |
| `private final KafkaProducer<String, String> producer;` | The walkie-talkie. | "The Kafka sender." |
| `private final KafkaTopicResolver topicResolver;` | The mailbox directory. | "The topic lookup." |
| `private final KafkaOutboxProperties properties;` | The settings. | "The timeouts." |
| `private final ObjectMapper objectMapper;` | JSON parser. | "The JSON reader (for headers)." |
| `public void publish(OutboxMessage message) {` | The publish method. | "**Send this note to Kafka.**" |
| `String topic = topicResolver.topicFor(message.eventType());` | Look up topic. | "**Which mailbox?**" |
| `ProducerRecord<String, String> record = new ProducerRecord<>(topic, message.aggregateId(), message.payloadJson());` | Build the record. | "**Envelope: topic + key + value.**" |
| `Map<String, String> headers = parseHeaders(message.headersJson());` | Parse headers. | "**Read extra headers from the note.**" |
| `record.headers().add("eventId", ...);` | Add `eventId` header. | "**Stamp 'this note's ID'.**" |
| `record.headers().add("eventType", ...);` | Add `eventType` header. | "**Stamp 'what kind of note'.**" |
| `for (Map.Entry<String, String> entry : headers.entrySet()) { ... }` | Add the parsed headers. | "**Add the note's own headers (schemaSubject, correlationId, etc.).**" |
| `var metadata = producer.send(record).get(properties.getSendTimeoutMs(), TimeUnit.MILLISECONDS);` | **Blocking send.** | "**Send and wait for receipt (up to 10s).**" |
| `log.info("Published event ...", ...);` | Log success. | "**Diary: 'sent this note to partition X, offset Y.'**" |
| `catch (InterruptedException ex) { Thread.currentThread().interrupt(); throw ... }` | Handle interruption. | "**If someone interrupted us, restore the flag and throw.**" |
| `catch (ExecutionException \| TimeoutException ex) { throw new IllegalStateException(...); }` | Handle send failures. | "**If broker error or timeout, throw with root cause.**" |
| `private Map<String, String> parseHeaders(String headersJson)` | Parse JSON to map. | "**Turn `headersJson` string into a map.**" |
| `if (headersJson == null \|\| headersJson.isBlank()) return Map.of();` | Empty → empty map. | "**No headers? Return empty.**" |
| `objectMapper.readValue(headersJson, HEADER_MAP)` | Deserialize. | "**Parse the JSON.**" |
| `catch (RuntimeException ex) { throw ... }` | Invalid JSON. | "**Not valid JSON? Throw.**" |
| `private static String rootMessage(Throwable error)` | Get root cause message. | "**Dig to the bottom of the exception chain.**" |
| `while (current.getCause() != null) current = current.getCause();` | Walk to root cause. | "**Keep unwrapping causes.**" |
| `return current.getMessage() == null ? current.getClass().getSimpleName() : current.getMessage();` | Return message or class name. | "**Return the message, or the class name if no message.**" |

 **🧠 Forever memory hook:** *"One public method: `publish`. Builds record: topic + key + value + 4 headers. **Blocking `.get(10s)`.** Logs on success. Throws `IllegalStateException` on failure."*

 **🎯 Why `.get(timeout, MILLISECONDS)` and not `.get()` without timeout?** Because **`.get()` without timeout would block FOREVER** if the broker never acks. **The clerk would hang.** **With timeout**, the clerk **fails after 10 seconds** and moves on. **No infinite hang.** **This is critical for the scheduler** — the scheduler is **single-threaded** (default), so one hang would stop all future cycles. **Timeout = bounded.** **Resilient.**

 **🎯 Why `properties.getSendTimeoutMs()` (10s) and not the producer's own `delivery.timeout.ms` (120s)?** Because **the producer's internal retries continue for up to 120s**, but **the clerk's `.get(10s)` gives up earlier**. **The clerk doesn't wait 2 minutes for a dead broker** — **10 seconds is enough** to know "this is failing, retry next cycle." **The producer's internal retries continue in the background** — if the record eventually gets through, consumers **dedupe** (same `eventId`). **The clerk's timeout is the **outer** bound; the producer's is the **inner** bound.** **Belt and suspenders.** **Honest: this can lead to "phantom successes"** — the clerk gives up, but the producer succeeds in the background. **Next cycle, the note is retried and republished** — **duplicates.** **Consumers dedupe by `eventId`.** **At-least-once delivery.** **Standard Kafka pattern.**

 **🎯 Why `Thread.currentThread().interrupt()` after catching `InterruptedException`?** Because **catching `InterruptedException` clears the interrupt flag** (a Java convention). **If we don't re-set it**, the calling code loses the signal that the thread was interrupted. **Re-setting the flag = "I received the interrupt, now I'm passing it on."** **Standard Java best practice** — **don't swallow interrupts.** **Checkstyle and static analyzers flag missing interrupts.** **This code is clean.**

 **🎯 Why `rootMessage(ex)` and not just `ex.getMessage()`?** Because **`.get()` wraps the real cause** in an `ExecutionException`. **`ex.getMessage()` might be null or generic** (e.g., `"org.apache.kafka.common.errors.TimeoutException"`). **`rootMessage` walks to the actual cause** — the real error message. **Better error messages** in `LAST_ERROR`. **Operators see the useful message.**

 **🎯 Why add `eventId` and `eventType` headers explicitly, then loop through parsed headers?** Because **`eventId` and `eventType` are ALWAYS present** (from the note itself) — **they're not in `headersJson`**. **The `headersJson` contains `schemaSubject` and `correlationId`** (written by guide 09's `CatalogEventFactory`). **We add the guaranteed headers first, then the optional ones.** **The result: 4 headers on the record — `eventId`, `eventType`, `schemaSubject`, `correlationId`.** **The test asserts all 4 are present.** **Clean.**

---

### File 20.11: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxMessage.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxMessage.java`

Full application-repository-relative path: `services/catalog-service/src/main/java/com/example/ecommerce/catalog/outbox/OutboxMessage.java`

Status: `NEW` — Internal relay projection record containing outbox row id, eventId, eventType, aggregateId, payload JSON, headers JSON, createdAt and attempts.

```java
package com.example.ecommerce.catalog.outbox;

import java.time.Instant;
import java.util.UUID;

// Internal relay projection only; never exposed through HTTP APIs.
public record OutboxMessage(
        UUID id,
        UUID eventId,
        String eventType,
        String aggregateId,
        String payloadJson,
        String headersJson,
        Instant createdAt,
        int attempts) {
}
```

### 🧒 What is this file? (Analogy)

 **"One note from the tray — wrapped in a Java record."**

 **8 fields**: `id` (outbox row ID), `eventId` (event ID), `eventType`, `aggregateId` (product ID), `payloadJson`, `headersJson`, `createdAt`, `attempts`. **The relay reads these from DynamoDB and passes them to the publisher.** **The publisher reads `eventId` (headers), `eventType` (topic), `aggregateId` (key), `payloadJson` (value), `headersJson` (extra headers).**

 **🧠 Forever memory hook:** *"OutboxMessage = 8 fields, all strings + UUIDs + Instant + int. **Internal — never exposed via API.**"*

 **🎯 Why `id` AND `eventId`?** Because **they're different:**
 - **`id`** = the **outbox row's PK** (derived from `PK = OUTBOX#<eventId>`). It's **the same as eventId** in this slice. **Could be different in the future** (if the schema changes). **Keep both for flexibility.**
 - **`eventId`** = **the event's ID** — the **dedupe key**. **This is what consumers use**. **This is what `markPublished`/`markFailed` use as the DynamoDB key.** **The important one.**

 **In guide 09's outbox row, `PK = "OUTBOX#" + eventId` and `EVENT_ID = eventId`.** **So `id` and `eventId` end up being the same value.** **Redundant but harmless.** **Future-proof.**

---

### File 20.12: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogOutboxRelayIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogOutboxRelayIntegrationTests.java`

Full application-repository-relative path: `services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogOutboxRelayIntegrationTests.java`

Status: `NEW` — Real DynamoDB Local + Kafka 4.4.0 integration test: publishes valid catalog event, verifies Kafka key/headers/payload and contract schema, verifies PUBLISHED attribute, verifies unknown event retries to max attempts/dead-letter, verifies no republish.

```java
package com.example.ecommerce.catalog;

import com.example.ecommerce.catalog.domain.IdempotencyItem;
import com.example.ecommerce.catalog.domain.Product;
import com.example.ecommerce.catalog.domain.ProductStatus;
import com.example.ecommerce.catalog.outbox.CatalogEventFactory;
import com.example.ecommerce.catalog.outbox.CatalogOutboxRelay;
import com.example.ecommerce.catalog.outbox.CatalogOutboxRepository;
import com.example.ecommerce.catalog.outbox.OutboxRecord;
import com.example.ecommerce.catalog.repository.ProductRepository;
import tools.jackson.databind.JsonNode;
import tools.jackson.databind.ObjectMapper;
import com.github.dockerjava.api.model.ExposedPort;
import com.github.dockerjava.api.model.PortBinding;
import com.github.dockerjava.api.model.Ports;
import org.apache.kafka.clients.consumer.ConsumerConfig;
import org.apache.kafka.clients.consumer.ConsumerRecord;
import org.apache.kafka.clients.consumer.ConsumerRecords;
import org.apache.kafka.clients.consumer.KafkaConsumer;
import org.apache.kafka.common.serialization.StringDeserializer;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.ScanRequest;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.time.Duration;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.Properties;
import java.util.UUID;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.NONE,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
class CatalogOutboxRelayIntegrationTests {
    private static final String DYNAMODB_IMAGE =
            "amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86";
    private static final String KAFKA_IMAGE =
            "apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f";
    private static final String TABLE_NAME = "ecom-catalog-outbox-test";
    private static final int KAFKA_PORT = 19092;

    private static final class DynamoDbLocalContainer extends GenericContainer<DynamoDbLocalContainer> {
        DynamoDbLocalContainer() {
            super(DockerImageName.parse(DYNAMODB_IMAGE));
            addExposedPort(8000);
            setCommand("-jar", "DynamoDBLocal.jar", "-inMemory", "-sharedDb");
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

    private static final class KafkaContainer extends GenericContainer<KafkaContainer> {
        KafkaContainer() {
            super(DockerImageName.parse(KAFKA_IMAGE));
            addExposedPort(9092);
            withEnv(Map.ofEntries(
                    Map.entry("KAFKA_NODE_ID", "1"),
                    Map.entry("KAFKA_PROCESS_ROLES", "broker,controller"),
                    Map.entry("KAFKA_CONTROLLER_QUORUM_VOTERS", "1@localhost:9093"),
                    Map.entry("KAFKA_LISTENERS", "PLAINTEXT://:9092,CONTROLLER://:9093"),
                    Map.entry("KAFKA_ADVERTISED_LISTENERS", "PLAINTEXT://localhost:" + KAFKA_PORT),
                    Map.entry("KAFKA_CONTROLLER_LISTENER_NAMES", "CONTROLLER"),
                    Map.entry("KAFKA_INTER_BROKER_LISTENER_NAME", "PLAINTEXT"),
                    Map.entry("KAFKA_LISTENER_SECURITY_PROTOCOL_MAP", "CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT"),
                    Map.entry("KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR", "1"),
                    Map.entry("KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR", "1"),
                    Map.entry("KAFKA_TRANSACTION_STATE_LOG_MIN_ISR", "1"),
                    Map.entry("KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS", "0"),
                    Map.entry("KAFKA_AUTO_CREATE_TOPICS_ENABLE", "true")));
            withCreateContainerCmdModifier(cmd -> cmd.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIpAndPort("127.0.0.1", KAFKA_PORT),
                            ExposedPort.tcp(9092))));
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(90)));
        }
    }

    static final DynamoDbLocalContainer DYNAMODB = new DynamoDbLocalContainer();
    static final KafkaContainer KAFKA = new KafkaContainer();

    static {
        DYNAMODB.start();
        KAFKA.start();
    }

    @DynamicPropertySource
    static void properties(DynamicPropertyRegistry registry) {
        registry.add("ecommerce.catalog.endpoint",
                () -> "http://127.0.0.1:" + DYNAMODB.getMappedPort(8000));
        registry.add("ecommerce.catalog.region", () -> "us-east-1");
        registry.add("ecommerce.catalog.access-key", () -> "local");
        registry.add("ecommerce.catalog.secret-key", () -> "local");
        registry.add("ecommerce.catalog.table-name", () -> TABLE_NAME);
        registry.add("ecommerce.catalog.auto-create-table", () -> "true");
        registry.add("ecommerce.outbox.kafka.bootstrap-servers", () -> "127.0.0.1:" + KAFKA_PORT);
        registry.add("ecommerce.outbox.kafka.poll-interval-ms", () -> "3600000");
        registry.add("ecommerce.outbox.kafka.initial-delay-ms", () -> "3600000");
        registry.add("ecommerce.outbox.kafka.max-attempts", () -> "2");
        registry.add("ecommerce.outbox.kafka.batch-size", () -> "20");
        registry.add("ecommerce.outbox.kafka.send-timeout-ms", () -> "10000");
    }

    @AfterAll
    static void stopContainers() {
        KAFKA.close();
        DYNAMODB.close();
    }

    @Autowired
    ProductRepository productRepository;

    @Autowired
    CatalogOutboxRepository outboxRepository;

    @Autowired
    CatalogOutboxRelay relay;

    @Autowired
    CatalogEventFactory eventFactory;

    @Autowired
    DynamoDbClient dynamoDbClient;

    @Autowired
    ObjectMapper objectMapper;

    @Test
    void relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() throws Exception {
        Instant now = Instant.parse("2026-12-16T10:00:00Z");
        Product product = new Product("prd_relay_1", "SKU-RELAY-1", "Relay Product",
                2599L, "USD", "books", ProductStatus.ACTIVE, 0L, now, now);
        OutboxRecord created = eventFactory.created(product, "corr-relay-1");
        productRepository.create(product,
                new IdempotencyItem("idem-relay-1", "hash-relay-1", product.productId(), now), created);

        UUID failingEventId = UUID.randomUUID();
        Product failingProduct = new Product("prd_relay_2", "SKU-RELAY-2", "Relay Product Two",
                999L, "USD", "books", ProductStatus.ACTIVE, 0L, now, now);
        OutboxRecord failing = new OutboxRecord(failingEventId, "bogus.event.v1",
                failingProduct.productId(), "{}", "{}", now);
        productRepository.create(failingProduct,
                new IdempotencyItem("idem-relay-2", "hash-relay-2", failingProduct.productId(), now), failing);

        CatalogOutboxRelay.RelayResult first = relay.relayDueEvents();
        assertEquals(2, first.processed());
        assertEquals(1, first.published());
        assertEquals(1, first.failed());

        ConsumerRecord<String, String> record = awaitRecord("ecom.catalog.v1", product.productId());
        assertEquals(product.productId(), record.key());
        assertNotNull(record.headers().lastHeader("eventId"));
        assertNotNull(record.headers().lastHeader("eventType"));
        assertNotNull(record.headers().lastHeader("schemaSubject"));
        assertNotNull(record.headers().lastHeader("correlationId"));
        assertEquals(created.eventId().toString(),
                new String(record.headers().lastHeader("eventId").value(), StandardCharsets.UTF_8));
        assertContractEnvelope(objectMapper, record.value(), "catalog.product.created.v1",
                "ecom.catalog.v1-catalog.product.created.v1-value");

        Map<String, AttributeValue> publishedItem = outboxRepository.getOutboxItem(created.eventId());
        assertEquals("PUBLISHED", publishedItem.get("STATUS").s());
        assertNotNull(publishedItem.get("PUBLISHED_AT"));
        assertFalse(publishedItem.containsKey("LAST_ERROR"));

        Map<String, AttributeValue> failedItem = outboxRepository.getOutboxItem(failingEventId);
        assertEquals("1", failedItem.get("ATTEMPTS").n());
        assertTrue(failedItem.get("LAST_ERROR").s().contains("No Kafka topic mapping"));

        CatalogOutboxRelay.RelayResult second = relay.relayDueEvents();
        assertEquals(1, second.processed());
        assertEquals(0, second.published());
        assertEquals(1, second.failed());
        Map<String, AttributeValue> deadLettered = outboxRepository.getOutboxItem(failingEventId);
        assertEquals("2", deadLettered.get("ATTEMPTS").n());
        assertTrue(deadLettered.get("LAST_ERROR").s().contains("No Kafka topic mapping"));

        CatalogOutboxRelay.RelayResult third = relay.relayDueEvents();
        assertEquals(0, third.processed());
        assertEquals(0, third.published());
        assertEquals(0, third.failed());

        List<String> remaining = new ArrayList<>();
        dynamoDbClient.scan(ScanRequest.builder().tableName(TABLE_NAME).build()).items().forEach(item -> {
            if (item.containsKey("PUBLISHED_AT") && item.get("EVENT_ID").s().equals(created.eventId().toString())) {
                remaining.add(item.get("STATUS").s());
            }
        });
        assertEquals(List.of("PUBLISHED"), remaining);
    }

    private static ConsumerRecord<String, String> awaitRecord(String topic, String key) {
        Properties config = new Properties();
        config.put(ConsumerConfig.BOOTSTRAP_SERVERS_CONFIG, "127.0.0.1:" + KAFKA_PORT);
        config.put(ConsumerConfig.GROUP_ID_CONFIG, "catalog-relay-test-" + UUID.randomUUID());
        config.put(ConsumerConfig.AUTO_OFFSET_RESET_CONFIG, "earliest");
        config.put(ConsumerConfig.ENABLE_AUTO_COMMIT_CONFIG, "false");
        config.put(ConsumerConfig.KEY_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        config.put(ConsumerConfig.VALUE_DESERIALIZER_CLASS_CONFIG, StringDeserializer.class.getName());
        try (KafkaConsumer<String, String> consumer = new KafkaConsumer<>(config)) {
            consumer.subscribe(List.of(topic));
            long deadline = System.nanoTime() + Duration.ofSeconds(30).toNanos();
            while (System.nanoTime() < deadline) {
                ConsumerRecords<String, String> records = consumer.poll(Duration.ofMillis(500));
                for (ConsumerRecord<String, String> record : records) {
                    if (key.equals(record.key())) {
                        return record;
                    }
                }
            }
        }
        throw new AssertionError("No Kafka record found for key " + key + " on topic " + topic);
    }

    private static void assertContractEnvelope(
            ObjectMapper mapper, String json, String eventType, String subject) throws Exception {
        JsonNode envelope = mapper.readTree(json);
        Path schemaPath = Path.of("../../contracts/schemas/events/" + eventType + ".schema.json");
        assertTrue(Files.isRegularFile(schemaPath), "Missing contract schema " + schemaPath.toAbsolutePath());
        JsonNode schema = mapper.readTree(Files.readString(schemaPath));
        for (JsonNode required : schema.get("required")) {
            assertTrue(envelope.has(required.asString()), "Missing envelope field " + required.asString());
        }
        assertEquals(eventType, envelope.get("eventType").asString());
        assertEquals(subject, envelope.get("schemaSubject").asString());
        assertEquals(1, envelope.get("eventVersion").asInt());
        assertEquals("catalog-service", envelope.get("producer").asString());
        JsonNode payload = envelope.get("payload");
        for (JsonNode required : schema.get("properties").get("payload").get("required")) {
            assertTrue(payload.has(required.asString()), "Missing payload field " + required.asString());
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The inspector's relay checklist — with a REAL DynamoDB Local AND a REAL Kafka 4.4.0 started by Testcontainers."**

 **One test method** (`relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts`) that proves **everything** about the relay:

 1. **Creates two outbox notes** through the real repository:
    - **Good note** — valid `catalog.product.created.v1` event.
    - **Bad note** — `bogus.event.v1` (no topic mapping).
 2. **Runs relay cycle 1** — expects **2 processed, 1 published, 1 failed**.
    - **Good note** → **published to Kafka** and **marked PUBLISHED**.
    - **Bad note** → **failed**, `ATTEMPTS = 1`, `LAST_ERROR` contains "No Kafka topic mapping".
 3. **Consumes the Kafka record** — asserts:
    - **Key = productId**.
    - **4 headers present**: `eventId`, `eventType`, `schemaSubject`, `correlationId`.
    - **`eventId` header matches** the `created.eventId()`.
    - **Payload matches contract schema** (`contracts/schemas/events/catalog.product.created.v1.schema.json`) — all required envelope fields present, eventType/subject/producer/version correct.
 4. **Checks the good note's outbox row**: `STATUS = PUBLISHED`, `PUBLISHED_AT` set, `LAST_ERROR` removed.
 5. **Checks the bad note's outbox row**: `ATTEMPTS = 1`, `LAST_ERROR` set.
 6. **Runs relay cycle 2** — expects **1 processed, 0 published, 1 failed**.
    - Good note is **skipped** (already published).
    - Bad note is **retried** (still due — `ATTEMPTS=1 < maxAttempts=2`). `ATTEMPTS = 2` now.
 7. **Runs relay cycle 3** — expects **0 processed, 0 published, 0 failed**.
    - Bad note is **skipped** (`ATTEMPTS=2`, not < `maxAttempts=2`). **Dead-lettered.**
 8. **Final scan** — the good note's row shows `STATUS = PUBLISHED` — **no republish**.

### 🧒 The Kafka 4.4.0 container config — explained

```java
withEnv(Map.ofEntries(
    Map.entry("KAFKA_NODE_ID", "1"),
    Map.entry("KAFKA_PROCESS_ROLES", "broker,controller"),
    ...
));
```

 **🧒 Kid explanation of the Kafka KRaft config:**
 - **`KAFKA_NODE_ID = 1`** — "This is node #1."
 - **`KAFKA_PROCESS_ROLES = broker,controller`** — "**This node is BOTH a broker AND the controller** (single-node KRaft mode)." **Kafka 4.x uses KRaft (no ZooKeeper)**. **Single-node = simple.**
 - **`KAFKA_CONTROLLER_QUORUM_VOTERS = 1@localhost:9093`** — "The controller quorum has 1 voter at localhost:9093."
 - **`KAFKA_LISTENERS = PLAINTEXT://:9092,CONTROLLER://:9093`** — "Listen on 9092 (broker) and 9093 (controller)."
 - **`KAFKA_ADVERTISED_LISTENERS = PLAINTEXT://localhost:19092`** — "**Advertise myself as `localhost:19092`** — this is what clients get back in metadata responses. **Since the host port 19092 is bound to container port 9092**, clients connect to `localhost:19092`."
 - **`KAFKA_CONTROLLER_LISTENER_NAMES = CONTROLLER`** — "Use the CONTROLLER listener for controller traffic."
 - **`KAFKA_INTER_BROKER_LISTENER_NAME = PLAINTEXT`** — "Use PLAINTEXT for inter-broker."
 - **`KAFKA_LISTENER_SECURITY_PROTOCOL_MAP = CONTROLLER:PLAINTEXT,PLAINTEXT:PLAINTEXT`** — "Both listeners use PLAINTEXT (no auth) — **local proof, no TLS/SASL**."
 - **`KAFKA_OFFSETS_TOPIC_REPLICATION_FACTOR = 1`** — "Offsets topic has 1 replica (single node)."
 - **`KAFKA_TRANSACTION_STATE_LOG_REPLICATION_FACTOR = 1`** — "Transaction state topic has 1 replica."
 - **`KAFKA_TRANSACTION_STATE_LOG_MIN_ISR = 1`** — "Min in-sync replicas for transaction state = 1."
 - **`KAFKA_GROUP_INITIAL_REBALANCE_DELAY_MS = 0`** — "No initial rebalance delay (fast startup for tests)."
 - **`KAFKA_AUTO_CREATE_TOPICS_ENABLE = true`** — "**Auto-create topics** — so `ecom.catalog.v1` gets created on first publish. **For local tests — no manual topic creation needed.**"

 **🎯 Why KRaft mode (no ZooKeeper)?** Because **Kafka 4.x removed ZooKeeper completely** — **KRaft is the only mode**. **Single-node KRaft** = simple, self-contained, no external ZooKeeper dependency. **Perfect for tests.**

 **🎯 Why `KAFKA_ADVERTISED_LISTENERS = PLAINTEXT://localhost:19092`?** Because **Kafka returns its advertised address to clients** — the client connects to that. If you advertise `localhost:19092` (the **host** port), the client (running on the host) connects successfully. **If you advertised `kafka:9092`** (the container's internal address), the client couldn't reach it (that's only reachable from inside the Docker network). **Correct advertising = client connectivity.**

 **🎯 Why port 19092 and not 9092?** Because **the test host might already have something on 9092** (e.g., a local Kafka from another project). **19092 is a "test port"** — less likely to collide. **Same convention as the compose file from book 19.** **The Kafka client config points at `127.0.0.1:19092`.** **Consistent.**

### 🧒 The `assertContractEnvelope` helper — explained

```java
Path schemaPath = Path.of("../../contracts/schemas/events/" + eventType + ".schema.json");
```

 **🧒 Kid explanation:** "**Reads the contract schema from disk** — `contracts/schemas/events/catalog.product.created.v1.schema.json` (from book 19). **Then asserts:**
 - All **`required`** fields are in the envelope (e.g., `eventId`, `eventType`, `eventVersion`, `occurredAt`, `producer`, `aggregateType`, `aggregateId`, `correlationId`, `causationId`, `traceparent`, `schemaSubject`, `payload`).
 - `eventType` == `"catalog.product.created.v1"`.
 - `schemaSubject` == `"ecom.catalog.v1-catalog.product.created.v1-value"`.
 - `eventVersion` == 1.
 - `producer` == `"catalog-service"`.
 - All `required` fields in **`payload`** are present (from the schema).

 **This proves the actual Kafka record matches the contract.** **If the schema changes, the test fails** — **forcing the code to update.** **Contract enforcement at the integration level.**"

 **🧠 Forever memory hook:** *"One test, 8 assertions: cycle 1 (2 processed/1 pub/1 fail), Kafka record (key + 4 headers + schema), published row (STATUS/PUBLISHED_AT/no LAST_ERROR), failed row (ATTEMPTS=1/LAST_ERROR), cycle 2 (retry), cycle 3 (dead-letter), final scan (published)."*

---

### File 20.13: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java`

Full application-repository-relative path: `services/catalog-service/src/test/java/com/example/ecommerce/catalog/CatalogServiceApplicationTests.java`

Status: `UPDATED` — Adds `ecommerce.outbox.kafka.scheduling-enabled=false` to keep background relay disabled in bootstrap health tests; no assertions changed.

```java
package com.example.ecommerce.catalog;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.boot.test.context.SpringBootTest;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
class CatalogServiceApplicationTests {
    @Value("${local.server.port}")
    private int port;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void healthLiveReturnsUpAndEchoesSafeCorrelationId() throws Exception {
        HttpResponse<String> response = send("/health/live", "test-correlation-123");
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("\"status\":\"UP\""));
        assertEquals("test-correlation-123",
                response.headers().firstValue("X-Correlation-Id").orElse(null));
    }

    @Test
    void healthReadyGeneratesCorrelationIdWhenMissing() throws Exception {
        HttpResponse<String> response = send("/health/ready", null);
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("\"status\":\"UP\""));
        String correlationId = response.headers().firstValue("X-Correlation-Id").orElse(null);
        assertNotNull(correlationId);
        assertTrue(correlationId.matches("^[0-9a-f-]{36}$"));
    }

    @Test
    void actuatorInfoIsExposedWithoutSecrets() throws Exception {
        HttpResponse<String> response = send("/actuator/info", null);
        assertEquals(200, response.statusCode());
        assertTrue(response.body().contains("catalog-service"));
    }

    private HttpResponse<String> send(String path, String correlationId) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET();
        if (correlationId != null) {
            builder.header("X-Correlation-Id", correlationId);
        }
        return client.send(builder.build(), HttpResponse.BodyHandlers.ofString());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The bootstrap health test — same as guide 01, plus one property to turn off scheduling."**

 **One line added** to the `@SpringBootTest` annotation: `properties = "ecommerce.outbox.kafka.scheduling-enabled=false"`. **Why?** Because **without it, the background clerk fires every 2 seconds** during the test — **polling Kafka/DynamoDB**. **The test doesn't have Kafka/DynamoDB containers** (it's a pure health test). **The background clerk would fail with "connection refused"** and spam logs. **With `scheduling-enabled=false`, no background clerk** — the test is **quiet and deterministic**. **The 3 test methods are UNCHANGED** — health live, health ready, actuator info. **Zero assertion changes.** **Only the test property changes.**

 **🧠 Forever memory hook:** *"Same 3 tests. One new property: `scheduling-enabled=false`. Health tests stay green."*

---

### File 20.14: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

Full application-repository-relative path: `services/catalog-service/src/test/java/com/example/ecommerce/catalog/ProductServiceIntegrationTests.java`

Status: `UPDATED` — Adds `ecommerce.outbox.kafka.scheduling-enabled=false` to keep background relay disabled in product/security tests; no business/security assertion changed.

```java
package com.example.ecommerce.catalog;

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
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.utility.DockerImageName;
import software.amazon.awssdk.services.dynamodb.DynamoDbClient;
import software.amazon.awssdk.services.dynamodb.model.AttributeValue;
import software.amazon.awssdk.services.dynamodb.model.ScanRequest;
import software.amazon.awssdk.services.dynamodb.model.ScanResponse;

import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.URLEncoder;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT,
        properties = "ecommerce.outbox.kafka.scheduling-enabled=false")
class ProductServiceIntegrationTests {
    private static final String DYNAMODB_IMAGE =
            "amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86";
    private static final String TABLE_NAME = "ecom-catalog-test";
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "catalog-proof";
    private static final String AUDIENCE = "catalog-service";
    private static final String ADMIN_USER = "admin-user";
    private static final String ADMIN_PASSWORD = "admin-pass";
    private static final String READER_USER = "reader-user";
    private static final String READER_PASSWORD = "reader-pass";
    private static final String WRITER_USER = "writer-user";
    private static final String WRITER_PASSWORD = "writer-pass";

    private static final class DynamoDbLocalContainer extends GenericContainer<DynamoDbLocalContainer> {
        DynamoDbLocalContainer() {
            super(DockerImageName.parse(DYNAMODB_IMAGE));
            addExposedPort(8000);
            setCommand("-jar", "DynamoDBLocal.jar", "-inMemory", "-sharedDb");
            setWaitStrategy(Wait.forListeningPort().withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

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

    static final DynamoDbLocalContainer DYNAMODB = new DynamoDbLocalContainer();
    static KeycloakContainer KEYCLOAK = new KeycloakContainer();
    static String adminToken;
    static String readerToken;
    static String writerToken;
    static String wrongAudienceToken;

    static {
        KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
            command.getHostConfig().withPortBindings(
                    new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
        });
        DYNAMODB.start();
        KEYCLOAK.start();
    }

    @BeforeAll
    static void configureKeycloak() throws Exception {
        String adminAccessToken = masterAdminToken();
        createRealm(adminAccessToken);
        createClientScope(adminAccessToken, "catalog.read");
        createClientScope(adminAccessToken, "catalog.write");
        createClient(adminAccessToken, AUDIENCE, true,
                List.of("catalog.read", "catalog.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, ADMIN_USER, ADMIN_PASSWORD);
        createUser(adminAccessToken, READER_USER, READER_PASSWORD);
        createUser(adminAccessToken, WRITER_USER, WRITER_PASSWORD);
        adminToken = passwordToken(AUDIENCE, ADMIN_USER, ADMIN_PASSWORD,
                "openid catalog.read catalog.write");
        readerToken = passwordToken(AUDIENCE, READER_USER, READER_PASSWORD, "openid catalog.read");
        writerToken = passwordToken(AUDIENCE, WRITER_USER, WRITER_PASSWORD, "openid catalog.write");
        wrongAudienceToken = passwordToken("other-client", ADMIN_USER, ADMIN_PASSWORD, "openid");
    }

    @DynamicPropertySource
    static void dynamoProperties(DynamicPropertyRegistry registry) {
        registry.add("ecommerce.catalog.endpoint",
                () -> "http://127.0.0.1:" + DYNAMODB.getMappedPort(8000));
        registry.add("ecommerce.catalog.region", () -> "us-east-1");
        registry.add("ecommerce.catalog.access-key", () -> "local");
        registry.add("ecommerce.catalog.secret-key", () -> "local");
        registry.add("ecommerce.catalog.table-name", () -> TABLE_NAME);
        registry.add("ecommerce.catalog.auto-create-table", () -> "true");
        registry.add("ecommerce.security.issuer-uri", () -> keycloakBase() + "/realms/" + REALM);
        registry.add("ecommerce.security.audience", () -> AUDIENCE);
    }

    @AfterAll
    static void stopContainers() {
        KEYCLOAK.close();
        DYNAMODB.close();
    }

    @Value("${local.server.port}")
    private int port;

    @Autowired
    private DynamoDbClient dynamoDbClient;

    private final HttpClient client = HttpClient.newBuilder()
            .connectTimeout(Duration.ofSeconds(5))
            .build();

    @Test
    void createProductIsIdempotentEnforcesSkuUniquenessAndWritesOutbox() throws Exception {
        String body = productBody("SKU-CREATE-1", "Test Product One", 1299, "USD", "books");
        HttpResponse<String> created = post("/v1/products", "create-idem-1", "corr-create-1", body);
        assertEquals(201, created.statusCode(), created.body());
        String productId = JsonPath.read(created.body(), "$.productId");
        assertTrue(productId.startsWith("prd_"));
        assertEquals("SKU-CREATE-1", JsonPath.read(created.body(), "$.sku"));
        assertEquals("ACTIVE", JsonPath.read(created.body(), "$.status"));
        assertEquals(0L, ((Number) JsonPath.read(created.body(), "$.version")).longValue());
        assertEquals("corr-create-1", created.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> fetched = get("/v1/products/" + productId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("Test Product One", JsonPath.read(fetched.body(), "$.title"));
        HttpResponse<String> bySku = get("/v1/products/by-sku/SKU-CREATE-1");
        assertEquals(200, bySku.statusCode(), bySku.body());
        assertEquals(productId, JsonPath.read(bySku.body(), "$.productId"));

        HttpResponse<String> replay = post("/v1/products", "create-idem-1", "corr-create-2", body);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(productId, JsonPath.read(replay.body(), "$.productId"));
        assertEquals(1, countProductItems("SKU#SKU-CREATE-1"));

        HttpResponse<String> idemConflict = post("/v1/products", "create-idem-1", "corr-create-3",
                productBody("SKU-CREATE-1", "Different Title", 1299, "USD", "books"));
        assertEquals(409, idemConflict.statusCode(), idemConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(idemConflict.body(), "$.code"));

        HttpResponse<String> duplicateSku = post("/v1/products", "create-idem-2", "corr-create-4",
                productBody("SKU-CREATE-1", "Another Product", 500, "USD", "books"));
        assertEquals(409, duplicateSku.statusCode(), duplicateSku.body());
        assertEquals("SKU_ALREADY_EXISTS", JsonPath.read(duplicateSku.body(), "$.code"));

        List<Map<String, AttributeValue>> outbox = outboxItems(productId);
        assertEquals(1, outbox.size());
        assertEquals("catalog.product.created.v1", outbox.get(0).get("EVENT_TYPE").s());
        assertTrue(outbox.get(0).get("PAYLOAD").s().contains(productId));
        assertTrue(outbox.get(0).get("PAYLOAD").s().contains("SKU-CREATE-1"));
    }

    @Test
    void updatePatchVersionConflictsAndArchiveFlowWork() throws Exception {
        HttpResponse<String> created = post("/v1/products", "update-idem-1", "corr-update-1",
                productBody("SKU-UPD-1", "Initial Product", 1000, "USD", "books"));
        assertEquals(201, created.statusCode(), created.body());
        String productId = JsonPath.read(created.body(), "$.productId");

        HttpResponse<String> put = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-1", "Updated Product", 1500, "USD", "books", "ACTIVE", 0));
        assertEquals(200, put.statusCode(), put.body());
        assertEquals("Updated Product", JsonPath.read(put.body(), "$.title"));
        assertEquals(1L, ((Number) JsonPath.read(put.body(), "$.version")).longValue());

        HttpResponse<String> stalePut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-1", "Stale Update", 1600, "USD", "books", "ACTIVE", 0));
        assertEquals(409, stalePut.statusCode(), stalePut.body());
        assertEquals("PRODUCT_VERSION_CONFLICT", JsonPath.read(stalePut.body(), "$.code"));

        HttpResponse<String> patch = patch("/v1/products/" + productId, """
                {"title":"Patched Product","category":"electronics","version":1}
                """);
        assertEquals(200, patch.statusCode(), patch.body());
        assertEquals("Patched Product", JsonPath.read(patch.body(), "$.title"));
        assertEquals("electronics", JsonPath.read(patch.body(), "$.category"));
        assertEquals(2L, ((Number) JsonPath.read(patch.body(), "$.version")).longValue());

        HttpResponse<String> stalePatch = patch("/v1/products/" + productId, """
                {"title":"Stale Patch","version":1}
                """);
        assertEquals(409, stalePatch.statusCode(), stalePatch.body());
        assertEquals("PRODUCT_VERSION_CONFLICT", JsonPath.read(stalePatch.body(), "$.code"));

        HttpResponse<String> other = post("/v1/products", "update-idem-2", "corr-update-2",
                productBody("SKU-UPD-EXISTING", "Existing SKU", 700, "USD", "toys"));
        assertEquals(201, other.statusCode(), other.body());
        HttpResponse<String> skuConflictPut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-EXISTING", "Patched Product", 1500, "USD", "electronics", "ACTIVE", 2));
        assertEquals(409, skuConflictPut.statusCode(), skuConflictPut.body());
        assertEquals("SKU_ALREADY_EXISTS", JsonPath.read(skuConflictPut.body(), "$.code"));

        HttpResponse<String> skuChangePut = put("/v1/products/" + productId, updateBody(
                "SKU-UPD-NEW", "Patched Product", 1500, "USD", "electronics", "ACTIVE", 2));
        assertEquals(200, skuChangePut.statusCode(), skuChangePut.body());
        assertEquals("SKU-UPD-NEW", JsonPath.read(skuChangePut.body(), "$.sku"));
        assertEquals(404, get("/v1/products/by-sku/SKU-UPD-1").statusCode());
        assertEquals(200, get("/v1/products/by-sku/SKU-UPD-NEW").statusCode());

        HttpResponse<String> archive = delete("/v1/products/" + productId + "?reason=OBSOLETE", "3");
        assertEquals(200, archive.statusCode(), archive.body());
        assertEquals("ARCHIVED", JsonPath.read(archive.body(), "$.status"));
        assertEquals(4L, ((Number) JsonPath.read(archive.body(), "$.version")).longValue());

        HttpResponse<String> archiveReplay = delete("/v1/products/" + productId + "?reason=OBSOLETE", "3");
        assertEquals(200, archiveReplay.statusCode(), archiveReplay.body());
        assertEquals("ARCHIVED", JsonPath.read(archiveReplay.body(), "$.status"));

        List<String> eventTypes = outboxItems(productId).stream()
                .map(item -> item.get("EVENT_TYPE").s())
                .toList();
        assertEquals(1, eventTypes.stream().filter("catalog.product.created.v1"::equals).count());
        assertEquals(3, eventTypes.stream().filter("catalog.product.updated.v1"::equals).count());
        assertEquals(1, eventTypes.stream().filter("catalog.product.archived.v1"::equals).count());
    }

    @Test
    void listFilteringCursorPaginationValidationAndHealthContractsWork() throws Exception {
        for (int i = 1; i <= 3; i++) {
            HttpResponse<String> created = post("/v1/products", "list-idem-" + i, "corr-list-" + i,
                    productBody("SKU-LIST-" + i, "List Product " + i, 100L * i, "USD", "garden"));
            assertEquals(201, created.statusCode(), created.body());
        }
        HttpResponse<String> firstPage = get("/v1/products?status=ACTIVE&category=garden&limit=2");
        assertEquals(200, firstPage.statusCode(), firstPage.body());
        assertEquals(2, ((List<?>) JsonPath.read(firstPage.body(), "$.products")).size());
        String cursor = JsonPath.read(firstPage.body(), "$.nextCursor");
        assertNotNull(cursor);
        HttpResponse<String> secondPage = get(
                "/v1/products?status=ACTIVE&category=garden&limit=2&cursor=" + cursor);
        assertEquals(200, secondPage.statusCode(), secondPage.body());
        assertEquals(1, ((List<?>) JsonPath.read(secondPage.body(), "$.products")).size());
        assertNull(JsonPath.read(secondPage.body(), "$.nextCursor"));

        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?status=UNKNOWN").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?limit=0").body(), "$.code"));
        assertEquals("INVALID_REQUEST", JsonPath.read(
                get("/v1/products?cursor=bm90LWEtY3Vyc29y").body(), "$.code"));
        assertEquals(404, get("/v1/products/prd_missing").statusCode());
        assertEquals(404, get("/v1/products/by-sku/NO-SUCH-SKU").statusCode());
        assertEquals(400, post("/v1/products", "bad-validation", "corr-validation",
                "{\"sku\":\"\",\"title\":\"\",\"priceAmountMinor\":-1,\"currency\":\"usd\",\"category\":\"\"}")
                .statusCode());
        assertEquals(400, postNoHeader("/v1/products", """
                {"sku":"SKU-NO-HEADER","title":"No Header","priceAmountMinor":1,"currency":"USD","category":"books"}
                """).statusCode());
        HttpResponse<String> archiveNoHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/products/prd_missing"))
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .DELETE()
                .build());
        assertEquals(400, archiveNoHeader.statusCode(), archiveNoHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(archiveNoHeader.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("catalog-service"));
    }

    @Test
    void concurrentCreatesWithSameSkuProduceExactlyOneSuccess() throws Exception {
        CountDownLatch ready = new CountDownLatch(2);
        CountDownLatch start = new CountDownLatch(1);
        try (ExecutorService executor = Executors.newFixedThreadPool(2)) {
            List<Future<Integer>> futures = new ArrayList<>();
            for (int i = 0; i < 2; i++) {
                int index = i;
                futures.add(executor.submit(() -> {
                    ready.countDown();
                    start.await();
                    return post("/v1/products", "concurrent-idem-" + index, "corr-concurrent-" + index,
                            productBody("SKU-CONCURRENT-1", "Concurrent Product " + index, 250, "USD", "toys"))
                            .statusCode();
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
        assertEquals(1, countProductItems("SKU#SKU-CONCURRENT-1"));
    }

    private List<Map<String, AttributeValue>> outboxItems(String aggregateId) {
        ScanResponse response = dynamoDbClient.scan(ScanRequest.builder()
                .tableName(TABLE_NAME)
                .filterExpression("begins_with(PK, :prefix) AND AGGREGATE_ID = :aggregateId")
                .expressionAttributeValues(Map.of(
                        ":prefix", AttributeValue.builder().s("OUTBOX#").build(),
                        ":aggregateId", AttributeValue.builder().s(aggregateId).build()))
                .build());
        return response.items();
    }

    private int countProductItems(String pk) {
        ScanResponse response = dynamoDbClient.scan(ScanRequest.builder()
                .tableName(TABLE_NAME)
                .filterExpression("PK = :pk")
                .expressionAttributeValues(Map.of(
                        ":pk", AttributeValue.builder().s(pk).build()))
                .build());
        return response.count() == null ? response.items().size() : response.count();
    }

    private static String productBody(
            String sku, String title, long priceAmountMinor, String currency, String category) {
        return """
                {"sku":"%s","title":"%s","priceAmountMinor":%d,"currency":"%s","category":"%s"}
                """.formatted(sku, title, priceAmountMinor, currency, category);
    }

    private static String updateBody(
            String sku, String title, long priceAmountMinor, String currency,
            String category, String status, long version) {
        return """
                {"sku":"%s","title":"%s","priceAmountMinor":%d,"currency":"%s","category":"%s","status":"%s","version":%d}
                """.formatted(sku, title, priceAmountMinor, currency, category, status, version);
    }

    private HttpResponse<String> post(String path, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> postNoHeader(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> put(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .PUT(HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> patch(String path, String body) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(10))
                .method("PATCH", HttpRequest.BodyPublishers.ofString(body))
                .build());
    }

    private HttpResponse<String> delete(String path, String ifMatch) throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Authorization", "Bearer " + adminToken)
                .header("If-Match", ifMatch)
                .timeout(Duration.ofSeconds(10))
                .DELETE()
                .build());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, adminToken);
    }

    private HttpResponse<String> getWithToken(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(5))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postWithToken(
            String path, String idempotencyKey, String token, String body) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }
    @Test
    void securityEnforcesJwtAudienceAndScopesWithProblemDetails() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/products"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/products", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/products", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> readerGet = getWithToken("/v1/products?limit=5", readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        HttpResponse<String> readerPost = postWithToken("/v1/products", "security-idem-reader",
                readerToken, productBody("SKU-SEC-READER", "Reader Forbidden", 100, "USD", "books"));
        assertEquals(403, readerPost.statusCode(), readerPost.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerPost.body(), "$.code"));

        HttpResponse<String> writerGet = getWithToken("/v1/products?limit=5", writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));
        HttpResponse<String> writerPost = postWithToken("/v1/products", "security-idem-writer",
                writerToken, productBody("SKU-SEC-WRITER", "Writer Allowed", 200, "USD", "books"));
        assertEquals(201, writerPost.statusCode(), writerPost.body());
        assertEquals("SKU-SEC-WRITER", JsonPath.read(writerPost.body(), "$.sku"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private static String keycloakBase() {
        return "http://127.0.0.1:" + KEYCLOAK.getMappedPort(8080);
    }

    private static HttpResponse<String> sendStatic(HttpRequest request) throws Exception {
        try (HttpClient staticClient = HttpClient.newHttpClient()) {
            return staticClient.send(request, HttpResponse.BodyHandlers.ofString());
        }
    }

    private static String masterAdminToken() throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/master/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "grant_type=password&client_id=admin-cli&username=admin&password=admin"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static void createRealm(String token) throws Exception {
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(
                        "{\"realm\":\"" + REALM + "\",\"enabled\":true}"))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClientScope(String token, String scopeName) throws Exception {
        String body = """
                {"name":"%s","description":"Catalog API scope %s","protocol":"openid-connect",
                 "attributes":{"include.in.token.scope":"true","display.on.consent.screen":"false"}}
                """.formatted(scopeName, scopeName);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/client-scopes"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createClient(
            String token, String clientId, boolean withAudience, List<String> optionalScopes)
            throws Exception {
        String scopesJson = optionalScopes.stream()
                .map(scope -> "\"" + scope + "\"")
                .collect(java.util.stream.Collectors.joining(","));
        String mapper = withAudience
                ? """
                  "protocolMappers":[{"name":"catalog-audience","protocol":"openid-connect",
                   "protocolMapper":"oidc-audience-mapper",
                   "config":{"included.client.audience":"%s","access.token.claim":"true",
                   "id.token.claim":"false"}}],
                  """.formatted(AUDIENCE)
                : "";
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":true,
                 "directAccessGrantsEnabled":true,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 %s
                 "fullScopeAllowed":true}
                """.formatted(clientId, scopesJson, mapper);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/clients"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static void createUser(String token, String username, String password) throws Exception {
        String body = """
                {"username":"%s","enabled":true,"email":"%s@example.invalid",
                 "firstName":"Synthetic","lastName":"User","emailVerified":true,
                 "credentials":[{"type":"password","value":"%s","temporary":false}]}
                """.formatted(username, username, password);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/admin/realms/" + REALM + "/users"))
                .header("Authorization", "Bearer " + token)
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertTrue(response.statusCode() == 201 || response.statusCode() == 409,
                response.statusCode() + " " + response.body());
    }

    private static String passwordToken(
            String clientId, String username, String password, String scope) throws Exception {
        String form = "grant_type=password&client_id=" + encode(clientId)
                + "&username=" + encode(username)
                + "&password=" + encode(password)
                + "&scope=" + encode(scope);
        HttpRequest request = HttpRequest.newBuilder()
                .uri(URI.create(keycloakBase() + "/realms/" + REALM + "/protocol/openid-connect/token"))
                .header("Content-Type", "application/x-www-form-urlencoded")
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(form))
                .build();
        HttpResponse<String> response = sendStatic(request);
        assertEquals(200, response.statusCode(), response.body());
        return JsonPath.read(response.body(), "$.access_token");
    }

    private static String encode(String value) {
        return URLEncoder.encode(value, StandardCharsets.UTF_8);
    }

}
```

### 🧒 What is this file? (Analogy)

 **"The product/security test — same as guide 09 + guide 13, plus one property to turn off scheduling."**

 **One line added** to the `@SpringBootTest` annotation: `properties = "ecommerce.outbox.kafka.scheduling-enabled=false"`. **Same reason as the health test**: **without it, the background clerk fires every 2 seconds** — polling Kafka/DynamoDB during the product/security tests. **Those tests don't have a Kafka container** (they only start DynamoDB Local + Keycloak from guides 09 and 13). **The background clerk would fail with "connection refused"** and spam logs. **With `scheduling-enabled=false`, no background clerk** — the tests are **quiet and deterministic**. **All 5 test methods are UNCHANGED** — create product, update/patch/archive, list/filter/paginate, concurrent SKU, security. **Zero assertion changes.** **Only the test property changes.**

 **🧠 Forever memory hook:** *"Same 5 tests from guides 09 and 13. One new property: `scheduling-enabled=false`. Product + security tests stay green."*

---

### File 20.15: `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle.lockfile`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/services/catalog-service/gradle.lockfile`

Full application-repository-relative path: `services/catalog-service/gradle.lockfile`

Status: `GENERATED` — Gradle dependency lock regenerated by `--write-locks` for Kafka clients and transitive dependencies; never edit manually.

```text
# This is a Gradle generated file for dependency locking.
# Manual edits can break the build and are not advised.
# This file is expected to be part of source control.
# To regenerate this file, run: ./gradlew :dependencies --write-locks
at.yawk.lz4:lz4-java:1.11.2=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
biz.aQute.bnd:biz.aQute.bnd.annotation:7.1.0=compileClasspath,testCompileClasspath
ch.qos.logback:logback-classic:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
ch.qos.logback:logback-core:1.6.6=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml.jackson.core:jackson-annotations:2.21=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.fasterxml:classmate:1.8.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-api:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport-zerodep:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.docker-java:docker-java-transport:3.7.1=testCompileClasspath,testRuntimeClasspath
com.github.luben:zstd-jni:1.5.7-17=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
com.google.code.findbugs:jsr305:3.0.2=checkstyle
com.google.errorprone:error_prone_annotations:2.38.0=compileClasspath,testCompileClasspath
com.google.errorprone:error_prone_annotations:2.52.0=checkstyle
com.google.guava:failureaccess:1.0.3=checkstyle
com.google.guava:guava:33.8.0-jre=checkstyle
com.google.guava:listenablefuture:9999.0-empty-to-avoid-conflict-with-guava=checkstyle
com.google.j2objc:j2objc-annotations:3.1=checkstyle
com.jayway.jsonpath:json-path:3.0.0=testCompileClasspath,testRuntimeClasspath
com.nimbusds:nimbus-jose-jwt:10.9.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
com.puppycrawl.tools:checkstyle:14.5.0=checkstyle
com.vaadin.external.google:android-json:0.0.20131108.vaadin1=testCompileClasspath,testRuntimeClasspath
commons-beanutils:commons-beanutils:1.11.0=checkstyle
commons-codec:commons-codec:1.22.1=testCompileClasspath,testRuntimeClasspath
commons-collections:commons-collections:3.2.2=checkstyle
commons-io:commons-io:2.20.0=testCompileClasspath,testRuntimeClasspath
commons-logging:commons-logging:1.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
info.picocli:picocli:4.7.7=checkstyle
io.micrometer:micrometer-commons:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-core:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-jakarta9:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.micrometer:micrometer-observation:1.18.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
io.netty:netty-buffer:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-base:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-compression:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-http2:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-http:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-marshalling:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec-protobuf:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-codec:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-common:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-handler:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-resolver:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-transport-classes-epoll:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-transport-native-unix-common:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
io.netty:netty-transport:4.2.20.Final=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
jakarta.activation:jakarta.activation-api:2.1.4=testCompileClasspath,testRuntimeClasspath
jakarta.annotation:jakarta.annotation-api:3.0.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.validation:jakarta.validation-api:3.1.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
jakarta.xml.bind:jakarta.xml.bind-api:4.0.5=testCompileClasspath,testRuntimeClasspath
net.bytebuddy:byte-buddy-agent:1.18.17=testCompileClasspath,testRuntimeClasspath
net.bytebuddy:byte-buddy:1.18.17=testCompileClasspath,testRuntimeClasspath
net.java.dev.jna:jna:5.18.1=testCompileClasspath,testRuntimeClasspath
net.minidev:accessors-smart:2.6.1=testCompileClasspath,testRuntimeClasspath
net.minidev:json-smart:2.6.1=testCompileClasspath,testRuntimeClasspath
net.sf.saxon:Saxon-HE:13.1=checkstyle
org.antlr:antlr4-runtime:4.13.2=checkstyle
org.apache.commons:commons-compress:1.28.0=testCompileClasspath,testRuntimeClasspath
org.apache.commons:commons-lang3:3.21.0=testCompileClasspath,testRuntimeClasspath
org.apache.httpcomponents.client5:httpclient5:5.6.5=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.apache.httpcomponents.core5:httpcore5-h2:5.4.4=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.apache.httpcomponents.core5:httpcore5:5.4.4=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.apache.kafka:kafka-clients:4.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-api:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.logging.log4j:log4j-to-slf4j:2.26.1=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-core:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-el:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apache.tomcat.embed:tomcat-embed-websocket:11.0.27=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.apiguardian:apiguardian-api:1.1.2=testCompileClasspath
org.assertj:assertj-core:3.27.7=testCompileClasspath,testRuntimeClasspath
org.awaitility:awaitility:4.3.0=testCompileClasspath,testRuntimeClasspath
org.hamcrest:hamcrest:3.0=testCompileClasspath,testRuntimeClasspath
org.hdrhistogram:HdrHistogram:2.2.2=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.hibernate.validator:hibernate-validator:9.1.6.Final=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.jacoco:org.jacoco.agent:0.8.16=jacocoAgent,jacocoAnt
org.jacoco:org.jacoco.ant:0.8.16=jacocoAnt
org.jacoco:org.jacoco.core:0.8.16=jacocoAnt
org.jacoco:org.jacoco.report:0.8.16=jacocoAnt
org.javassist:javassist:3.28.0-GA=checkstyle
org.jboss.logging:jboss-logging:3.6.3.Final=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.jetbrains:annotations:17.0.0=testCompileClasspath,testRuntimeClasspath
org.jspecify:jspecify:1.0.1=checkstyle,compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter-api:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter-engine:6.1.3=testRuntimeClasspath
org.junit.jupiter:junit-jupiter-params:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.jupiter:junit-jupiter:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.platform:junit-platform-commons:6.1.3=testCompileClasspath,testRuntimeClasspath
org.junit.platform:junit-platform-engine:6.1.3=testRuntimeClasspath
org.junit.platform:junit-platform-launcher:6.1.3=testRuntimeClasspath
org.junit:junit-bom:6.1.3=testCompileClasspath,testRuntimeClasspath
org.mockito:mockito-core:5.24.0=testCompileClasspath,testRuntimeClasspath
org.mockito:mockito-junit-jupiter:5.24.0=testCompileClasspath,testRuntimeClasspath
org.objenesis:objenesis:3.3=testRuntimeClasspath
org.opentest4j:opentest4j:1.3.0=testCompileClasspath,testRuntimeClasspath
org.osgi:org.osgi.annotation.bundle:2.0.0=compileClasspath,testCompileClasspath
org.osgi:org.osgi.annotation.versioning:1.1.2=compileClasspath,testCompileClasspath
org.osgi:org.osgi.resource:1.0.0=compileClasspath,testCompileClasspath
org.osgi:org.osgi.service.serviceloader:1.0.0=compileClasspath,testCompileClasspath
org.ow2.asm:asm-commons:9.11.1=jacocoAnt
org.ow2.asm:asm-tree:9.11.1=jacocoAnt
org.ow2.asm:asm:9.11.1=jacocoAnt,testCompileClasspath,testRuntimeClasspath
org.reactivestreams:reactive-streams:1.0.4=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.reflections:reflections:0.10.2=checkstyle
org.rnorth.duct-tape:duct-tape:1.0.8=testCompileClasspath,testRuntimeClasspath
org.skyscreamer:jsonassert:1.5.3=testCompileClasspath,testRuntimeClasspath
org.slf4j:jul-to-slf4j:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-api:2.0.20=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.slf4j:slf4j-simple:2.0.20=checkstyle
org.springframework.boot:spring-boot-actuator-autoconfigure:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-autoconfigure:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-dependencies:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-health:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-http-converter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-micrometer-observation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-security-oauth2-resource-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-security:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-servlet:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-actuator:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-jackson:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-logging:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-micrometer-metrics:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-security-oauth2-resource-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-security:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-test:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-tomcat-runtime:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-tomcat:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-validation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter-webmvc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-starter:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-test-autoconfigure:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-test:4.2.0=testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-tomcat:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-validation:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-web-server:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot-webmvc:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.boot:spring-boot:4.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-config:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-core:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-crypto:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-core:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-jose:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-oauth2-resource-server:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework.security:spring-security-web:7.2.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-aop:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-beans:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-context:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-core:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-expression:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-test:7.1.0=testCompileClasspath,testRuntimeClasspath
org.springframework:spring-web:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.springframework:spring-webmvc:7.1.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers-bom:2.0.5=testCompileClasspath,testRuntimeClasspath
org.testcontainers:testcontainers:2.0.5=testCompileClasspath,testRuntimeClasspath
org.xerial.snappy:snappy-java:1.1.10.7=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
org.xmlresolver:xmlresolver:6.1.0=checkstyle
org.xmlunit:xmlunit-core:2.14.0=testCompileClasspath,testRuntimeClasspath
org.yaml:snakeyaml:2.7=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:annotations:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:apache5-client:2.61.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
software.amazon.awssdk:auth:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:aws-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:aws-json-protocol:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:bom:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:checksums-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:checksums:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:dynamodb:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:endpoints-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:eventstream:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth-aws-eventstream:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth-aws:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-auth:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:http-client-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:identity-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:json-utils:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:metrics-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:netty-nio-client:2.61.0=productionRuntimeClasspath,runtimeClasspath,testRuntimeClasspath
software.amazon.awssdk:profiles:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:protocol-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:regions:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:retries-spi:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:retries:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:sdk-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:third-party-jackson-core:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:utils-lite:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
software.amazon.awssdk:utils:2.61.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-core:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson.core:jackson-databind:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
tools.jackson:jackson-bom:3.1.8=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
empty=annotationProcessor,developmentOnly,testAndDevelopmentOnly,testAnnotationProcessor
```

### 🧒 What is this file? (Analogy)

 **"The catalog shop's dependency lockfile — a photo of every dependency version, including the NEW Kafka clients and its transitives."**

 **Why is this file shown?** Because **it's evidence of reproducibility** — every dependency version is frozen. **The key line for this slice:**

 ```text
 org.apache.kafka:kafka-clients:4.4.0=compileClasspath,productionRuntimeClasspath,runtimeClasspath,testCompileClasspath,testRuntimeClasspath
 ```

 **That's the Kafka clients at 4.4.0.** **And its transitive dependencies:**
 - `com.github.luben:zstd-jni` — Zstd compression
 - `at.yawk.lz4:lz4-java` — LZ4 compression
 - `org.xerial.snappy:snappy-java` — Snappy compression
 - `org.apache.logging.log4j:log4j-api` / `log4j-to-slf4j` — logging
 - `io.netty:netty-*` — Netty for networking (AWS SDK also uses it)

 **All pinned. All reproducible. No surprise upgrades.**

 **🧠 Forever memory hook:** *"One new dependency: `kafka-clients:4.4.0`. Plus its transitives (compression libs, logging, Netty). Everything else from prior slices."*

 **🎯 Why is the lockfile shown in full?** Because **the reference document is meant for exact reproducibility**. If someone **applies this slice** and their lockfile **differs** from this one, **it's a signal** — a dependency changed. **They can compare and understand what.** **Reproducible builds = trust.** **The lockfile is the evidence.**

 **🎯 Why `--write-locks` and not hand-edit?** Because **hand-editing lockfiles breaks things** — the format is complex, transitive resolution is subtle, order matters. **`./gradlew --write-locks` regenerates it from the actual dependency graph.** **Correct, always.** **The header comment says: "To regenerate this file, run: ./gradlew :dependencies --write-locks".** **Follow the command.**

---

## 📊 Production Impact, Situation-Based Choices, Pros/Cons and Warnings

| Choice | Situation | Pros | Cons / production impact |
|---|---|---|---|
| DynamoDB outbox poll + conditional update | Course/local DynamoDB table already has atomic product+outbox transact write | No table schema migration or Streams infra; works with DynamoDB Local | Filtered Scan cost grows with table size; not horizontally safe without claim/lease; production should use GSI/Streams or leader election |
| Synchronous Kafka send then DB mark | Need no acknowledged loss and honest published state | Only marks PUBLISHED after broker ack; failure leaves retryable state | Crash between ack and mark yields duplicate delivery (at-least-once); consumers must dedupe by eventId |
| Idempotent producer acks=all | Broker/network retries must not silently lose records | Strong durability and producer retry safety within a session | Does not dedupe across producer sessions; client-id/env must be unique per instance in production |
| Allow-list topic resolver | Malformed/internal eventType must not create arbitrary topics | Prevents topic injection/sprawl; failure visible in outbox LAST_ERROR | Unknown events never publish; operators must fix and replay |
| Scheduling disable property | Existing integration tests use same Spring context | Prevents background Kafka traffic/port contention in tests | Tests that exercise scheduling must not accidentally set false; production defaults true |
| No card/raw PII in catalog events | Public catalog data only | Schema validation and event payload safe | Never add supplier secrets/private pricing to catalog event payload |

 **🧒 Kid translation of the table:**

 - **Filtered Scan vs Streams:** "We **scan the whole tray** looking for notes. That's fine for **small tables**. For **huge tables** (millions of products), you'd scan too much. **Production should use Streams** (a real-time change feed) or a **GSI** (a special index on 'unpublished notes')."
 - **Synchronous send + DB mark:** "The clerk **waits for Kafka's ack** before stamping the note. **This prevents silent loss.** The trade-off: **if the process crashes between Kafka ack and DB mark**, the note is **republished next cycle** — **duplicate delivery**. **Consumers dedupe by `eventId`.** **At-least-once, not exactly-once.**"
 - **Idempotent producer acks=all:** "**Strong durability** — the producer waits for all replicas. **Within a producer session**, retries don't duplicate. **Across sessions** (producer restart), duplicates are possible. **Consumers still dedupe.**"
 - **Allow-list topics:** "**Only 7 approved topics.** Unknown event type → throw → `LAST_ERROR`. **No topic sprawl, no injection.** Operators must fix + replay."
 - **Scheduling disable:** "**Tests set `scheduling-enabled=false`** — no background clerk. **Production leaves it default (true).** **Do not accidentally disable in production.**"
 - **No card/PII:** "**Catalog events only contain public product data** — title, price, SKU. **Never add supplier secrets or private pricing.**"

### ⚠️ Warnings — What NOT to Implement Wrongly

1. Do **not** publish directly from `ProductService`/controller after DB commit; that recreates the dual-write bug reference `09` avoided. Keep outbox write in the same DynamoDB transaction.
2. Do **not** change `KafkaTopicResolver` to derive arbitrary topics from untrusted event strings; keep allow-list mapping.
3. Do **not** mark the outbox row PUBLISHED before broker acknowledgement or on exception; that loses events permanently.
4. Do **not** assume exactly-once end-to-end. Duplicate delivery after a crash is expected; consumers (`26`/`27`) must remain idempotent by eventId.
5. Do **not** turn off Kafka producer `acks=all` or idempotence to "improve speed" without a new ADR and measured durability tradeoff.
6. Do **not** use the DynamoDB filtered Scan pattern at large scale without adding the production claim/lease/GSI/Streams design from the roadmap; note it as a known scaling limitation.
7. Do **not** put AWS credentials or Schema Registry URLs into source; production uses IAM/SASL/TLS env/secret injection, never local defaults.
8. Do **not** bypass `contracts/schemas/events/catalog.product.*.v1.schema.json` shape; contract changes require a new numbered contract reference and compatibility/dual-publish plan.

 **🧒 Kid translation of the warnings:**

 1. **"Don't publish directly after the DB commit."** That's the **dual-write bug** — if the DB commit succeeds but Kafka send fails, **the event is lost**. **The outbox pattern exists specifically to prevent this.** **Keep the note in the same transaction.**
 2. **"Don't auto-create topics from event types."** **Allow-list only.** Malformed event types → fail, don't create topics.
 3. **"Don't stamp sent before Kafka says so."** That's **silent event loss** — the note is marked sent but never actually reached Kafka. **Lost forever.**
 4. **"Don't assume exactly-once."** **Duplicates happen.** **Consumers MUST dedupe by `eventId`.** **This is by design.**
 5. **"Don't weaken `acks=all` or idempotence for speed."** That trades durability for throughput. **Wrong tradeoff for outbox events.** **If you must, add an ADR.**
 6. **"Don't use filtered Scan at scale."** **It reads the whole table.** **Fine for local, not for 1M products.** **Move to Streams/GSI/lease in production.**
 7. **"Don't commit secrets."** **AWS credentials and Schema Registry URLs come from env/secret manager. Never from source.**
 8. **"Don't bypass the contract schema."** **Schema changes require a new contract reference + compatibility plan.** **No silent breaking changes.**

---

## 🎬 Validation Commands, Tests and Actual Evidence

### 🧒 Environment/Tooling

- JDK: OpenJDK 21.0.13.1 (`$(/usr/libexec/java_home -v 21)`), Gradle wrapper 9.9.4, Spring Boot 4.2.0.
- No mocks: real Apache Kafka 4.4.0 pinned image `apache/kafka@sha256:833b867a9585a141da455dc2b57431c65cbccb27f11c91f694444cca9f777e0f`; real PostgreSQL 18.7; real DynamoDB Local pinned `amazon/dynamodb-local@sha256:6ada631ec7aa5fc83446855eb17233e3dad184fec47477e8140c6c569cfe0c86` where applicable; real MinIO pinned where applicable. Keycloak 26.8.2 is used by pre-existing security integration tests.
- Contracts source of truth: `contracts/schemas/events/*.schema.json` from reference `19`; relay/consumer tests read and assert those contract schemas and real Kafka topic keys/headers/values.

 **🧒 Kid explanation of the tooling:** "**All real, no fakes.**
 - **JDK 21** (from guide 01).
 - **Gradle 9.9.4** (from guide 01).
 - **Spring Boot 4.2.0** (from guide 01).
 - **Apache Kafka 4.4.0** — **pinned by digest** (`@sha256:833b867a...`) — same exact image every run.
 - **DynamoDB Local** — **pinned by digest** (`@sha256:6ada631e...`).
 - **PostgreSQL 18.7** — for prior services' tests (unchanged).
 - **Keycloak 26.8.2** — for prior security tests (unchanged).
 - **MinIO** — for invoice-service tests (unchanged).
 - **Contract schemas** (from book 19) — **the tests read and assert them**. **Contract enforcement at the integration level.**"

### 🧒 Per-Service Build/Test Command Actually Run

```bash
cd "$APP_ROOT"
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
cd services/catalog-service
./gradlew --no-daemon --console=plain --write-locks clean build
```

Test executed by the service build (real DynamoDB Local + real Kafka 4.4.0, pinned images):
- `CatalogOutboxRelayIntegrationTests > relayPublishesRealKafkaEventMarksOutboxAndDeadLettersAfterMaxAttempts() PASSED`
- Existing `CatalogServiceApplicationTests` 3 health bootstrap tests PASSED.
- Existing `ProductServiceIntegrationTests` 5 product/security tests PASSED.

What the relay test actually proves:
1. Product+outbox item created through the real repository against DynamoDB Local.
2. `relayDueEvents()` publishes a real Kafka record to `ecom.catalog.v1` keyed by aggregate/product id.
3. Kafka headers include `eventId`, `eventType`, `schemaSubject`, `correlationId`.
4. Consumed value matches `contracts/schemas/events/catalog.product.created.v1.schema.json` required envelope/payload fields, const eventType/subject, producer and version.
5. DynamoDB outbox item becomes `STATUS=PUBLISHED`, has `PUBLISHED_AT`, no `LAST_ERROR`.
6. An outbox row with unknown eventType fails topic resolution, increments `ATTEMPTS`, records `LAST_ERROR`, reaches maxAttempts=2 and is not retried on the third cycle.
7. No successful row is republished.

 **🧒 Kid explanation of the "what the test proves":**

 1. "**A product is created** — the note is in the tray."
 2. "**The relay publishes the note** — a real Kafka record appears on `ecom.catalog.v1`, keyed by product ID."
 3. "**4 headers are present** — `eventId`, `eventType`, `schemaSubject`, `correlationId`."
 4. "**The payload matches the contract schema** — all required fields present."
 5. "**The note is stamped PUBLISHED** — `STATUS = PUBLISHED`, `PUBLISHED_AT` set, no `LAST_ERROR`."
 6. "**A bad note fails** — unknown event type → `ATTEMPTS` increments, `LAST_ERROR` recorded, eventually dead-lettered after 2 attempts (maxAttempts=2 in test)."
 7. "**A successful note is NOT republished** — the final scan shows only 1 record, `STATUS = PUBLISHED`."

 **🧠 Forever memory hook:** *"7 things proven by the relay test. **Real DynamoDB Local. Real Kafka 4.4.0. Real contract schema.** No mocks."*

### 🧒 Actual Final Test Result (Root `./scripts/build-all.sh` Run on 2026-12-16)

```text
Final root build: `./scripts/build-all.sh` passed all 8 services (`catalog-service` 9 tests passed, BUILD SUCCESSFUL). ECJ `-warn:+resource,+unused` 0 warnings/0 errors for catalog and all other changed services. Contracts + wrappers gates passed.
BUILD SUCCESSFUL for all 8 services (ROOT_RC=0)
```

 **🧒 Kid explanation:** "**The root build passed for all 8 services.** `catalog-service` **9 tests passed** — the relay test (1) + health tests (3) + product tests (5). **ECJ `-warn:+resource,+unused` = 0 warnings, 0 errors** — no resource leaks, no unused imports. **Contracts gate passed** — schemas valid. **Wrappers gate passed** — SHA-256 checksums match. **All green.**"

### 🧒 Explicit ECJ Resource/Unused Audit Actually Run

```bash
ECJ='/Users/debajitraha/.vscode/extensions/redhat.java-1.59.0-darwin-arm64/server/plugins/org.eclipse.jdt.core.compiler.batch_3.47.100.v20261201-0841.jar'
# For each changed service, test runtime classpath was printed with a temporary Gradle init script,
# then main+test sources were compiled with:
java -jar "$ECJ" -21 -proc:none -cp <test-runtime-classpath> -d <temp-out> \
  -warn:+resource,+unused $(find src/main/java src/test/java -name '*.java' | sort)
```

Actual result for changed services `catalog`, `order`, `inventory`, `payment`, `invoice`, `audit`, `notification`:

```text
ECJ_RC_catalog=0
ECJ_RC_order=0
ECJ_RC_inventory=0
ECJ_RC_payment=0
ECJ_RC_invoice=0
ECJ_RC_audit=0
ECJ_RC_notification=0
warnings=0 errors=0
```

No `@SuppressWarnings("resource")` or other warning suppression was added. Gradle compiles with `-Xlint:all -Werror` and Checkstyle `maxWarnings=0`.

 **🧒 Kid explanation of the ECJ audit:**

 "**ECJ (Eclipse Compiler for Java) is a strict compiler that checks for two extra things:**
 - **`+resource`** — **are you leaking resources?** (e.g., unclosed streams, connections)
 - **`+unused`** — **are you leaving unused imports/variables?**

 **All 7 changed services compile with 0 warnings and 0 errors.** **No resource leaks, no unused imports.** **And no `@SuppressWarnings` escape hatches** — the code is genuinely clean. **Gradle also uses `-Xlint:all -Werror` (warnings = errors) and Checkstyle `maxWarnings=0` — three layers of strictness.** **This is the quality bar.**"

### 🧒 Contracts and Wrapper Gates Actually Run

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/verify-contracts.sh
```

Actual result:

```text
OK for all 8 Gradle wrapper properties checksums
OK: 8 OpenAPI 3.1 contracts, 20 JSON schemas, 7 AsyncAPI channels/subjects validated
```

 **🧒 Kid explanation:**
 - **Wrappers gate:** "All 8 services' Gradle wrapper SHA-256 checksums match." **No tampering.**
 - **Contracts gate:** "**8 OpenAPI 3.1 contracts + 20 JSON schemas + 7 AsyncAPI channels/subjects validated.**" **These are from book 19.** **The relay test's contract assertions run against these schemas.** **Every event must match its schema.** **Contract enforcement at the build level.**"

### 🧒 Honest Validation History / Corrections Made During Implementation

- First implementation attempt failed at test compile because Kafka container port binding mapped host `19092` to container `19092` while Kafka listens on `9092`. Fixed to bind host `19092 -> container 9092` and wait for listening port; then passed. This is documented honestly rather than hiding the failure.
- Existing catalog tests initially triggered the background relay producer/scheduler in their Spring contexts. Added typed `ecommerce.outbox.kafka.scheduling-enabled=false` test property only; no production behavior suppressed.
- Checkstyle initially flagged one unused import and Jackson 3 `asText()` deprecation under `-Werror`; fixed to `asString()` and removed unused import. Final build and ECJ clean.
- No test mocks or cloud calls were used.

 **🧒 Kid explanation of the honest history:**

 "**The guide is honest about what went wrong.**

 - **First failure:** the Kafka container was mapped `host 19092 -> container 19092`, but **Kafka listens on 9092**. **Connection refused.** Fixed: `host 19092 -> container 9092`. **Test passed.** **Documented, not hidden.**
 - **Second issue:** existing tests (health, product) started the background clerk, which **spammed logs** with Kafka connection errors (no Kafka container in those tests). Fixed: added `scheduling-enabled=false` property to those tests. **No production change.** **Only test isolation.**
 - **Third issue:** Checkstyle flagged **one unused import** and **a Jackson 3 deprecation** (`asText()` — deprecated). Fixed: removed unused import, changed to `asString()`. **Clean build.**
 - **No mocks, no cloud calls.** **Everything local and real.**"

 **🧠 Forever memory hook:** *"3 issues found during implementation: port mapping (19092→9092), scheduling-enabled=false for existing tests, unused import + Jackson deprecation. All fixed. Documented. **Honest.**"*

### 🧒 Cleanup / Residual Local Resources

```bash
docker ps -a --format '{{.Names}} {{.Image}}' | grep -E 'ecom-contracts|kafka|postgres|minio' || true
docker compose -f "$APP_ROOT/contracts/compose.yaml" down -v --remove-orphans
```

Testcontainers containers are closed by `@AfterAll`/Ryuk; no `ecom-contracts` compose containers remain after reference `19` validation. No cloud resource, AWS account, credential, or billing change was made. Container images/volumes may remain in local Docker cache; remove manually only if you want to reclaim local disk.

 **🧒 Kid explanation:** "**Check for leftover containers.** `docker ps -a` lists all containers (running or stopped). `grep` filters for Kafka/Postgres/MinIO/ecom-contracts. **Testcontainers should have cleaned up** (Ryuk reaper). **If any remain**, `docker compose down -v --remove-orphans` removes them. **No cloud resources touched.** **Local Docker cache may hold images** — remove manually to free disk."

---

## 🚀 Manual Local Operation (No Cloud)

1. Start Kafka locally only (pinned compose from `19` provides Kafka + Schema Registry; services default to `127.0.0.1:19092`):
   ```bash
   cd "$APP_ROOT"
   docker compose -f contracts/compose.yaml up -d kafka
   ```
2. Run the service with required environment overrides for PostgreSQL/DynamoDB/MinIO/Keycloak per earlier references. For this slice the new relay/consumer uses:
   - `KAFKA_BOOTSTRAP_SERVERS` (default `127.0.0.1:19092`)
   - outbox: `KAFKA_OUTBOX_CLIENT_ID`, `OUTBOX_POLL_INTERVAL_MS`, `OUTBOX_INITIAL_DELAY_MS`, `OUTBOX_MAX_ATTEMPTS`, `OUTBOX_BATCH_SIZE`, `OUTBOX_SEND_TIMEOUT_MS`
   - consumer (`26`/`27`): `KAFKA_CONSUMER_CLIENT_ID`, `KAFKA_CONSUMER_GROUP_ID`, `CONSUMER_TOPICS`, `CONSUMER_POLL_INTERVAL_MS`, `CONSUMER_INITIAL_DELAY_MS`, `CONSUMER_MAX_POLL_RECORDS`, `CONSUMER_DLQ_TOPIC`, `CONSUMER_SEND_TIMEOUT_MS`
3. Stop local stack:
   ```bash
   docker compose -f contracts/compose.yaml down -v --remove-orphans
   ```

 **🧒 Kid explanation of the manual steps:**

 "**1. Start Kafka.** The compose file from book 19 has Kafka + Schema Registry. `up -d kafka` **starts only the Kafka service** (not the whole stack). **Kafka is now listening on `127.0.0.1:19092`.**

 **2. Run the catalog service with env vars.** The **outbox settings** have defaults (bootstrap `127.0.0.1:19092`, poll every 2s, etc.) — **you can just run it** and it works. **Override env vars if you want different settings.**

 **3. Stop the stack.** `down -v --remove-orphans` — **removes containers AND volumes AND orphans.** **Clean.**

 **Note about consumer env vars:** these are for future books 26/27 (consumer slices) — **not used in this slice**. **Documented here for the next slice's authors.**"

---

## 🔮 Next Flow

This slice is `20`. Next reference-creation/apply flow is: **`21-ORDER-SERVICE_OUTBOX_RELAY_KAFKA_SLICE_FULL_REFERENCE.md` then `22`–`65` in exact order.**. Continue in strict numbered order; do not skip dependencies and do not modify applied references in place. Deployment remains blocked until all mandatory gates pass and a deployment report shows PASS for every required category; no cloud deployment is approved by this document.

 **🧒 Kid translation of the queue:** "**What's next:** apply the same outbox relay pattern to **`order-service`** (book 21), then **`inventory-service`** (book 22), **`payment-service`** (book 23), **`invoice-service`** (book 24), etc. **After all outbox slices** (books 26–27), you get to **consumer slices** (services consuming the events). **Then books 28-43** for other features. **Then 44-65** for cloud labs. **Never overwrite an applied book** — always create a new numbered one. **No cloud deployment** until all mandatory gates pass."

 **🎯 Why strict numbered order?** Because **each slice depends on the prior**. **Book 21 (order-service outbox) depends on book 20's pattern** (the Kafka producer config, the topic resolver, the relay structure). **Book 22 depends on 21**. **You can't skip** — **you'd be missing the foundation.** **The queue is the map. Follow it.**

---

## 🎬 Final Mermaid — The Whole Catalog Outbox Relay Story in One Memorable Picture

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph STORY["📖 THE STORY OF CATALOG OUTBOX RELAY"]
        A["✍️ Product mutation<br/>(guide 09)<br/>writes product + outbox atomically"]
        B["⏰ Every 2 seconds:<br/>CatalogOutboxRelay fires"]
        C["📥 findDue(batch=50, max=10)<br/>Filtered Scan: OUTBOX#<br/>+ NOT PUBLISHED_AT<br/>+ ATTEMPTS < 10"]
        D{"For each due note"}
        E["🎫 TopicResolver<br/>eventType → topic<br/>(allow-list)"]
        F["📮 OutboxEventPublisher<br/>builds ProducerRecord<br/>key=aggregateId<br/>value=payloadJson<br/>headers={eventId, eventType,<br/>schemaSubject, correlationId}"]
        G["📤 producer.send(record).get(10s)<br/>BLOCKING — wait for broker ack"]
        H{"Send succeeded?"}
        I["✅ markPublished<br/>SET PUBLISHED_AT, STATUS=PUBLISHED<br/>REMOVE LAST_ERROR"]
        J["❌ markFailed<br/>ATTEMPTS += 1<br/>LAST_ERROR = msg<br/>STATUS = RETRY_PENDING"]
        K["🎉 Note sent to Kafka<br/>ecom.catalog.v1<br/>+ stamped PUBLISHED"]
        L["🛑 After maxAttempts:<br/>note skipped<br/>operator investigates"]
        M["⏳ Future (books 26/27)<br/>Consumer reads from Kafka<br/>dedupes by eventId"]
        N["⏳ Future (44-65)<br/>Cloud MSK + Schema Registry<br/>Terraform + IAM + KMS"]

        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G --> H
        H -->|"yes"| I
        H -->|"no"| J
        I --> K
        J --> L
        K --> M
        K -.-> N
    end

    subgraph LESSONS["⚠️ THE 8 WARNINGS"]
        W1["1. Never publish directly<br/>(dual-write bug)"]
        W2["2. Allow-list topics only<br/>(no arbitrary topics)"]
        W3["3. Mark PUBLISHED only after ack<br/>(no silent loss)"]
        W4["4. At-least-once, not exactly-once<br/>(consumers dedupe)"]
        W5["5. Don't weaken acks=all/idempotence<br/>for speed"]
        W6["6. Filtered Scan doesn't scale<br/>(use Streams/GSI)"]
        W7["7. No secrets in source<br/>(use env/secret manager)"]
        W8["8. Contract schemas are the law<br/>(new reference for changes)"]
    end

    K -.->|"avoid"| LESSONS

    classDef story fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef good fill:#E8F5E9,stroke:#2E7D32,stroke-width:3px,color:#1B5E20,font-weight:bold;
    classDef bad fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef future fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C,stroke-dasharray: 5 5;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000;

    class A,B,C,D,E,F,G,H,I,J story;
    class K good;
    class L bad;
    class M,N future;
    class W1,W2,W3,W4,W5,W6,W7,W8 warn;
```

---

## 🎓 The Five Forever Lessons From This Guide

 **If you remember only five things from this entire document, remember these:**

 1. **📥 The carbon-copy tray (`outbox`).** Already exists from guide 09. **Every product mutation writes both the product AND the outbox note in the same DynamoDB transaction.** **One pen stroke. No lost events.**
 2. **🚶 The mailroom clerk (`CatalogOutboxRelay`).** Wakes every 2 seconds. Scans the tray for due notes (`NOT PUBLISHED_AT`, `ATTEMPTS < maxAttempts`). Publishes each note **synchronously** (`send().get(10s)` — blocks for broker ack). Stamps `PUBLISHED_AT` **only after ack**. On failure, increments `ATTEMPTS` + records `LAST_ERROR`.
 3. **🎫 The allow-list topics (`KafkaTopicResolver`).** **Fixed list** of 7 prefixes → topics. **Unknown event type → throw → note fails.** **No topic sprawl. No injection.** **Fail loud, not silent.**
 4. **📮 The envelope headers (4 stamps).** `eventId` (dedupe key), `eventType` (what kind), `schemaSubject` (shape), `correlationId` (trace). **Travel with the Kafka record.** **Consumers can route/dedupe/trace without parsing JSON.**
 5. **⚠️ The three critical rules.**
    - **Never publish directly** (dual-write bug).
    - **Never mark PUBLISHED before ack** (silent loss).
    - **Assume at-least-once, not exactly-once** (consumers dedupe by `eventId`).

 **🧠 The sentence to tattoo on your brain:**
 *"Carbon-copy tray. Mailroom clerk. Delivery stamp. Allow-list topics. 4 envelope headers. Blocking send. No silent loss. At-least-once delivery. Consumers dedupe by eventId."*

---

## 🏁 The End of the Guide — What You Have Built

You have now:
- ✅ **Added `kafka = "4.4.0"` version and `kafka-clients` alias** to `libs.versions.toml` — the family's parts list gains Kafka.
- ✅ **Added `libs.kafka.clients` dependency** to `catalog-service/build.gradle`.
- ✅ **Added 7 outbox Kafka settings** to `application.yml` (`bootstrap-servers`, `client-id`, `poll-interval-ms`, `initial-delay-ms`, `max-attempts`, `batch-size`, `send-timeout-ms`), all env-overridable.
- ✅ **Created 8 new Java files** in `com.example.ecommerce.catalog.outbox`:
  - `CatalogOutboxRelay` — the clerk (polls + publishes + marks).
  - `CatalogOutboxRepository` — the tray reader/stamper (DynamoDB queries with `findDue`/`markPublished`/`markFailed`).
  - `KafkaOutboxMessagingConfig` — the Kafka producer bean (**acks=all, idempotence=true, retries=MAX, delivery.timeout=120s, request.timeout=30s**).
  - `KafkaOutboxProperties` — typed config (7 fields, all with defaults).
  - `KafkaOutboxSchedulingConfig` — conditional `@EnableScheduling` (disabled in tests via `scheduling-enabled=false`).
  - `KafkaTopicResolver` — allow-list (7 prefixes → topics; unknown → throw).
  - `OutboxEventPublisher` — envelope builder + blocking send (**`.get(10s)`**) + 4 headers.
  - `OutboxMessage` — the 8-field record for one outbox row.
- ✅ **Added 1 new integration test** (`CatalogOutboxRelayIntegrationTests`) with **real DynamoDB Local + real Kafka 4.4.0** — proves the whole relay cycle, contract schema compliance, dead-letter behavior, no republish.
- ✅ **Updated 2 existing tests** (`CatalogServiceApplicationTests`, `ProductServiceIntegrationTests`) with `scheduling-enabled=false` — **no assertion changes**, only test isolation.
- ✅ **Regenerated `gradle.lockfile`** — Kafka clients + transitives pinned.
- ✅ **Documented 8 critical warnings** — no direct publish, allow-list only, mark after ack, at-least-once not exactly-once, don't weaken durability, Scan doesn't scale, no secrets, contract is law.
- ✅ **Honest validation history** — 3 issues found (port mapping, scheduling, unused import), all fixed, all documented.
- ✅ **Prepared the queue** — book 21 (order-service outbox), book 22 (inventory-service outbox), etc.

**The mailroom clerk is hired. The tray is being drained. Events flow from DynamoDB outbox to Kafka. Downstream services will soon know when a toy exists.** 🎉

 **🧒 The final kid summary:** "You have built **the mailroom clerk** who walks between **the tray** (DynamoDB outbox) and **the mailroom** (Kafka) every 2 seconds. **He picks up notes, stamps them SENT only after Kafka confirms, retries failures up to 10 times, and stops retrying after that.** **Unknown event types fail loudly** (no made-up mailboxes). **Every note has 4 stamps on the envelope** so downstream shops can **dedupe, route, and trace**. **You tested it against REAL Kafka 4.4.0 + REAL DynamoDB Local — not mocks.** **The tray is being drained. The mailroom is receiving. Other shops can now hear about new toys.** 🏭📬"