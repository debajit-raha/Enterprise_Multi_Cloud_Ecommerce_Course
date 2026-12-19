# 📮 Invoice-Service — The One-Time Drop-Box Ticket, the Sealed Parcel Checks, and the Quarantine Room (Kid-Friendly Zero-Knowledge Master Guide)

 **Reference order:** 05 of 08 (first-slice service references)
 **Document file:** `04_APPLICATION/ecommerce-platform/docs/05-INVOICE-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
 **Service:** `invoice-service`
 **Slice:** First slice — presigned upload, validation/quarantine, documents metadata, download URL, outbox
 **Document status:** REFERENCE CREATED — validated in temporary copy
 **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build`, root `verify-wrappers.sh`, `build-all.sh`, `test-all.sh` all passed)
 **Predecessor:** `04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
 **Successor:** `06-AUDIT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
 **Purpose of this document:** Complete first bounded slice for Invoicing: PostgreSQL/Flyway invoices + documents metadata + outbox, real S3-compatible MinIO storage via AWS SDK v2, presigned PUT upload/GET download URLs, size/content-type/SHA-256/magic-byte validation, real quarantine copy/delete, Problem Details, health endpoints, tests and validation commands.
 **File status marking used by this reference:** All `services/invoice-service/` files are NEW for this slice. `gradle/libs.versions.toml` is UPDATED (adds AWS SDK BOM 2.61.0, S3 module, Testcontainers core alias). Wrapper scripts/jar are COPIED; wrapper properties NEW; lock files GENERATED. Per-file purpose table is in section 1 of this document.
 **Immutability rule:** Once this slice is applied and validated in the actual repository, do not edit its existing service files for later slices. Create a new numbered reference document for the next slice and record it in `SERVICE_REFERENCE_MAP.md`.

---

## 🌟 READ THIS FIRST — The Story of the Invoicing Clerk and the Drop-Box (for kids and grown-ups who are brand new)

Once upon a time, the family opened an **invoicing office** (this is `invoice-service` — the "receipts and paperwork" shop of our toy-shop family). It comes **fifth** in the first slice: catalogue → ordering → inventory → payment → **invoicing** → (later) audit → notification → analytics.

The invoicing office has a **weird, wonderful rule**: **you NEVER hand a paper to the clerk directly**. Instead, the clerk gives you a **one-time drop-box ticket** and you put your parcel in a **magic drop-box** outside the office. The clerk **inspects** the parcel later — and if it's suspicious, it goes into a **quarantine room**, not on the records shelf.

This is the entire document in one story. If you remember this story, you remember everything.

### 📮 The Four Magic Ideas at the Invoicing Counter

**1. 🎫 The One-Time Drop-Box Ticket (Presigned PUT URL)**

 You come to the clerk and say: *"I have an invoice PDF to submit for order #42."*

 The clerk does **NOT** say "hand it to me." Instead, the clerk writes a **sticky note** with:
 - **"Deposit box #A-15"** (the `objectKey` — where the parcel will live)
 - **"Use this secret code to open box #A-15"** (the presigned `uploadUrl`)
 - **"This ticket expires in 10 minutes"** (the TTL)

 You take the ticket, walk to the **magic drop-box wall** (MinIO/S3 — the "storage"), drop your parcel in box #A-15, and **the ticket **never** goes through the clerk's office**. **Your file bytes NEVER touch the clerk's desk** — they go **straight** to storage.

 **That's a presigned PUT URL.** It's a **security trick**: the client uploads directly to storage without ever seeing the storage credentials. The clerk's server just **signs a temporary permission** and hands it over. After 10 minutes, the ticket expires. **No credential leakage, no file bytes through service memory.**

**2. 📦 The Sealed Parcel Checks (Validation: size + SHA-256 + magic bytes + content type)**

 Later, the clerk picks up your parcel from box #A-15 and inspects it. **Four checks, in order:**

 1. **📏 Size check (`SIZE_MISMATCH`)** — *"You said it would be 512 bytes. It's actually 498 bytes. Something's wrong."*
 2. **🏷️ Content-type check (`CONTENT_TYPE_MISMATCH`)** — *"You said it's `application/pdf`. The storage says it's `text/plain`. Lie!"*
 3. **🔐 Fingerprint check (`CHECKSUM_MISMATCH`)** — *"You said the SHA-256 fingerprint is `abc123...`. The actual fingerprint is `def456...`. **The parcel was tampered with or corrupted.**"*
 4. **👁️ Magic-bytes check (`MAGIC_BYTES_MISMATCH`)** — *"You said it's a PDF. But look at the first 5 bytes — they say `text/plain`, not `%PDF-`. **It's a fake PDF** — someone renamed a text file."*

 **All four must pass** → the parcel goes on the **records shelf** (`PROCESSED`).
 **Any one fails** → the parcel goes to the **quarantine room** (`QUARANTINED`).

**3. 🚪 The Quarantine Room (`QUARANTINED` status)**

 Not a metaphor — a real branch in the code. When any check fails:
 1. **Copy** the parcel to `quarantine/uploads/...` (a special room in storage).
 2. **Delete** the original from `uploads/...` (so nobody accidentally downloads it).
 3. **Update the invoice** to `QUARANTINED` with the `failureReason` (e.g., `MAGIC_BYTES_MISMATCH`).
 4. **Write an outbox event** `invoices.invoice.failed.v1` with the reason + quarantine reference.
 5. **No `documents` row is created** — the parcel is NOT on the records shelf.
 6. **`download-url` returns `409 INVOICE_NOT_READY`** — you cannot download a quarantined file.

 **That's the quarantine room.** Suspicious parcels are isolated, not accepted, and everyone downstream knows (via the outbox `failed` event).

**4. 🖼️ The Records Shelf (`documents` table) vs. The Big Storage Room (object storage)**

 **The Big Storage Room** (MinIO/S3 — the "storage") holds the **actual file bytes** (PDFs, images). It's **cheap, scalable, and not a database**.

 **The Records Shelf** (`documents` table in PostgreSQL) holds the **metadata**: `{id, invoice_id, object_key, file_name, content_type, actual_size_bytes, actual_sha256, created_at}`. **No bytes.** Just the **card catalogue** entry pointing to the storage room.

 **Why split them?** Because **databases are terrible at storing large binary files** (slow, expensive, bloats backups) and **object stores are terrible at ACID transactions** (no `SELECT ... FOR UPDATE`). **Each does what it's good at.** The `documents` table records *what* exists and *where*, the storage holds *the bytes*. **This is the fundamental pattern for file-handling services.**

### 🚦 The Invoice Traffic Light (`InvoiceStatus`)

 Three colors:
 - 🟢 **UPLOAD_REQUESTED** — *"Ticket handed out, waiting for you to drop the parcel."* (**not terminal** — you can still upload + complete)
 - 🎉 **PROCESSED** — *"Parcel checked and on the shelf."* (**terminal** — nobody can change this)
 - 🚪 **QUARANTINED** — *"Parcel was suspicious. Isolated."* (**terminal** — nobody can change this)

 **The two terminal states are final.** Once a parcel is `PROCESSED` or `QUARANTINED`, no further `complete` call can change it (idempotent — returns the current state without re-processing).

### 🎫 The Carbon-Copy Out-Tray (`outbox`)

Same idea as guides 02, 03, 04. Three event types here:
- **`invoices.invoice.upload_requested.v1`** — written when the ticket is handed out.
- **`invoices.invoice.processed.v1`** — written when the parcel is accepted (with `documentId`).
- **`invoices.invoice.failed.v1`** — written when the parcel is quarantined (with `reasonCode` + `quarantineReference`).

**All three written in the same `@Transactional` method** as the invoice state change. **No events are ever lost.**

---

### 🧠 The Forever Memory Hook — Say it out loud

 **"Drop-box ticket. Sealed parcel checks. Quarantine room. Records shelf."**

 Four things. Four fingers. If you remember those four, you remember this entire document.

| Kid phrase | Technical thing | Where it lives |
|---|---|---|
| **Drop-box ticket** | Presigned PUT/GET URL (AWS SDK v2 `S3Presigner`) | `S3InvoiceStorage.createUploadUrl(...)`, `createDownloadUrl(...)` |
| **Sealed parcel checks** | Size + content type + SHA-256 + magic bytes validation | `InvoiceService.validateUploadedObject(...)`, `FileValidation.java` |
| **Quarantine room** | `QUARANTINED` status + `quarantine/...` object key + `invoices.invoice.failed.v1` | `InvoiceService.complete(...)`, `S3InvoiceStorage.quarantine(...)` |
| **Records shelf vs. Big Storage** | `documents` table (metadata) vs. MinIO/S3 (bytes) | `V1__create_invoices_schema.sql`, `S3InvoiceStorage.java` |

---

## 🗺️ The Master Story Map — The Whole Invoice Flow (Upgraded, Super-Memorable Mermaid)

This is your mental picture. Every file in this document is one of these boxes.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph CLIENT["👦 The Client (e.g., order-service later)"]
        C1["1. POST /v1/invoices/upload-requests<br/>{orderId, fileName, contentType,<br/>sizeBytes, sha256}"]
        C2["2. PUT file bytes<br/>directly to presigned URL<br/>(NO server memory!)"]
        C3["3. POST /v1/invoices/{id}/complete<br/>(client confirms upload)"]
        C4["4. GET /v1/invoices/{id}/download-url<br/>(only when PROCESSED)"]
    end

    subgraph OFFICE["🏢 The Invoicing Office (invoice-service)"]
        K1["Controller<br/>InvoiceController"]
        K2["Service<br/>InvoiceService"]
        K3["Repository<br/>JdbcInvoiceRepository"]
        K4["Storage<br/>S3InvoiceStorage"]
        K5["Validation<br/>FileValidation"]
        K6["Outbox<br/>InvoiceEventFactory"]
        K7["Problem handler<br/>ProblemDetailsExceptionHandler"]
    end

    subgraph DB["📖 The Database (PostgreSQL 'invoices')"]
        L1["invoices table<br/>(metadata + status)"]
        L2["documents table<br/>(validated doc metadata)"]
        L3["outbox table<br/>(carbon-copy notes)"]
    end

    subgraph STORAGE["🗄️ The Big Storage Room (MinIO/S3)"]
        S1["uploads/<br/>invoiceId/fileName<br/>(waiting to be validated)"]
        S2["quarantine/<br/>uploads/invoiceId/fileName<br/>(suspicious parcels)"]
    end

    subgraph LATER["⏳ Future work (NOT in this slice)"]
        F1["OAuth2/JWT<br/>(who are you?)"]
        F2["Outbox relay<br/>→ Kafka ecom.invoices.v1"]
        F3["Malware scanner<br/>(extension point only)"]
        F4["List/pagination API"]
    end

    C1 --> K1
    C2 -.->|"direct to storage<br/>(no service hop)"| S1
    C3 --> K1
    C4 --> K1
    K1 --> K2
    K2 --> K3
    K2 --> K4
    K2 --> K5
    K2 --> K6
    K3 --> L1
    K3 --> L2
    K3 --> L3
    K4 --> S1
    K4 -.->|"on validation fail"| S2
    K1 -.->|"on error"| K7
    L3 -.->|"picked up later"| F2
    K1 -.->|"no JWT yet"| F1
    K5 -.->|"scanner hook deferred"| F3
    L1 -.->|"list endpoint deferred"| F4

    classDef client fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    classDef office fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef db fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef storage fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef later fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,stroke-dasharray: 5 5;

    class C1,C2,C3,C4 client;
    class K1,K2,K3,K4,K5,K6,K7 office;
    class L1,L2,L3 db;
    class S1,S2 storage;
    class F1,F2,F3,F4 later;
```

 **🧠 Memory hook:** *"Client → Office → Database + Storage → Future."* Four layers. **The client uploads DIRECTLY to storage** — the service never sees the file bytes!

---

## 🎫 The Dedicated "Presigned URL" Diagram (the star concept)

Because **presigned URLs** are the **single most important security trick** in this document, here is a **dedicated** picture just for it. This is a **sequence diagram** — time moves down, actors sit left-to-right.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
sequenceDiagram
    autonumber
    participant Client as 👦 Client
    participant Svc as 🏢 InvoiceService
    participant DB as 📖 PostgreSQL
    participant S3 as 🗄️ MinIO/S3<br/>(Big Storage Room)

    rect rgb(227, 242, 253)
    Note over Client,S3: STEP 1 — Hand out the drop-box ticket
    Client->>Svc: POST /upload-requests<br/>{orderId, fileName, contentType, size, sha256}
    Svc->>DB: INSERT invoices (UPLOAD_REQUESTED)
    Svc->>DB: INSERT outbox (upload_requested.v1)
    DB-->>Svc: COMMIT ✅
    Svc->>Svc: Sign a temporary PUT URL<br/>(TTL = 10 min)
    Svc-->>Client: 201 { invoiceId, objectKey,<br/>uploadUrl (presigned PUT), expiresAt }
    end

    rect rgb(232, 245, 233)
    Note over Client,S3: STEP 2 — Client uploads DIRECTLY to storage<br/>🔑 Server NEVER sees the bytes!
    Client->>S3: PUT <presigned URL><br/>Content-Type: application/pdf<br/><binary bytes>
    S3-->>Client: 200 OK (bytes stored at uploads/inv_.../file.pdf)
    end

    rect rgb(255, 243, 224)
    Note over Client,S3: STEP 3 — Client confirms upload; server validates
    Client->>Svc: POST /{id}/complete
    Svc->>S3: HEAD uploads/inv_.../file.pdf<br/>(read size + content type)
    S3-->>Svc: 200 { size, contentType }
    Svc->>Svc: Check size ✓ content-type ✓
    Svc->>S3: GET bytes
    S3-->>Svc: <bytes>
    Svc->>Svc: Check SHA-256 ✓ magic bytes ✓
    alt All 4 checks pass
        Svc->>DB: UPDATE invoices → PROCESSED
        Svc->>DB: INSERT documents (metadata)
        Svc->>DB: INSERT outbox (processed.v1)
        DB-->>Svc: COMMIT ✅
        Svc-->>Client: 200 { status: PROCESSED, processedAt }
    else Any check fails
        Svc->>S3: COPY uploads/... → quarantine/uploads/...
        Svc->>S3: DELETE uploads/...
        Svc->>DB: UPDATE invoices → QUARANTINED<br/>(failureReason, new objectKey)
        Svc->>DB: INSERT outbox (failed.v1 + quarantineReference)
        DB-->>Svc: COMMIT ✅
        Svc-->>Client: 200 { status: QUARANTINED,<br/>failureReason: MAGIC_BYTES_MISMATCH }
    end
    end

    rect rgb(243, 229, 245)
    Note over Client,S3: STEP 4 — Download URL (only for PROCESSED)
    Client->>Svc: GET /{id}/download-url
    Svc->>DB: SELECT status
    DB-->>Svc: PROCESSED ✅
    Svc->>Svc: Sign temporary GET URL (TTL = 10 min)
    Svc-->>Client: 200 { downloadUrl (presigned GET), expiresAt }
    Client->>S3: GET <presigned URL>
    S3-->>Client: 200 <bytes> (SHA-256 matches original!)
    end
```

 **🧒 Kid explanation of the diagram:** "Look at the **green box** — that's the magic trick. The client sends bytes **directly** to the drop-box (MinIO), **not** through the office. The office **never** holds the bytes. That's why the service stays fast and light, and why storage credentials never leak.

 Look at the **orange box** — the office **inspects** the parcel with **four checks**. If all pass, **green path** → `PROCESSED`. If any fails, **red path** → `QUARANTINED`, and the parcel is **moved** to the quarantine room.

 Look at the **purple box** — the download URL is only handed out **after** the parcel is on the records shelf. **No download for quarantined files.**"

 **🧠 Forever memory hook:** *"Request ticket → PUT direct → Complete validates → Download only if processed."* Four steps.

---

## 🚦 The Invoice Traffic Light Diagram (State Machine)

This is a **state diagram** — possible statuses and the allowed arrows.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":60,"rankSpacing":70,"padding":15}} }%%
stateDiagram-v2
    [*] --> UPLOAD_REQUESTED: createUploadRequest()<br/>returns presigned PUT URL

    UPLOAD_REQUESTED --> PROCESSED: complete()<br/>all 4 checks pass<br/>documents row + processed.v1 outbox
    UPLOAD_REQUESTED --> QUARANTINED: complete()<br/>any check fails<br/>quarantine copy+delete + failed.v1 outbox

    PROCESSED --> [*]: terminal 🔒<br/>download-url works
    QUARANTINED --> [*]: terminal 🔒<br/>download-url returns 409
```

 **🧒 How to read this:** "The little dot at the top-left is where every invoice starts. **UPLOAD_REQUESTED** is the middle state — waiting for the parcel. From here, `complete()` takes you to **PROCESSED** (parcel accepted) **OR** to **QUARANTINED** (parcel suspicious). **Both are terminal** 🔒 — no more moves. Calling `complete` again returns the current state (**idempotent**)."

 **🧠 Forever memory hook:** *"3 states, 2 terminal. UPLOAD_REQUESTED → PROCESSED or QUARANTINED. That's it."*

---

## 🔍 The Dedicated "Four Parcel Checks" Diagram (the validation flow)

Because **validation** is where the quarantine decision happens, here is a **dedicated** flowchart showing the exact order of checks.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":60,"rankSpacing":70,"padding":15}} }%%
flowchart TD
    START["🧑‍🍳 Client calls /complete"] --> LOCK["🔒 SELECT invoices ... FOR UPDATE"]
    LOCK --> TERMINAL{"status already<br/>PROCESSED or<br/>QUARANTINED?"}
    TERMINAL -->|"yes"| RETURN["↩️ Return current (idempotent)<br/>no re-processing"]
    TERMINAL -->|"no"| HEAD["📏 HEAD object from storage<br/>(get size + content-type)"]
    HEAD --> EXISTS{"object exists?"}
    EXISTS -->|"no"| NOTREADY["❌ 409 INVOICE_UPLOAD_NOT_READY"]
    EXISTS -->|"yes"| C1{"1️⃣ size matches?<br/>stored.size == expected.size"}
    C1 -->|"no"| Q1["🚪 QUARANTINED<br/>reason = SIZE_MISMATCH"]
    C1 -->|"yes"| C2{"2️⃣ content-type matches?<br/>stored.type startsWith expected"}
    C2 -->|"no"| Q2["🚪 QUARANTINED<br/>reason = CONTENT_TYPE_MISMATCH"]
    C2 -->|"yes"| GET["📥 GET object bytes"]
    GET --> C3{"3️⃣ SHA-256 matches?<br/>sha256(bytes) == expected.sha256"}
    C3 -->|"no"| Q3["🚪 QUARANTINED<br/>reason = CHECKSUM_MISMATCH"]
    C3 -->|"yes"| C4{"4️⃣ magic bytes match?<br/>PDF=%PDF-, PNG=0x89..., JPEG=0xFFD8FF"}
    C4 -->|"no"| Q4["🚪 QUARANTINED<br/>reason = MAGIC_BYTES_MISMATCH"]
    C4 -->|"yes"| OK["✅ PROCESSED<br/>INSERT documents<br/>INSERT outbox processed.v1"]

    Q1 --> COPY["📦 COPY → quarantine/...<br/>🗑️ DELETE uploads/...<br/>UPDATE status=QUARANTINED<br/>INSERT outbox failed.v1"]
    Q2 --> COPY
    Q3 --> COPY
    Q4 --> COPY

    classDef start fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    classDef lock fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef check fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef fail fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef ok fill:#E8F5E9,stroke:#2E7D32,stroke-width:3px,color:#1B5E20,font-weight:bold;

    class START start;
    class LOCK,HEAD,GET lock;
    class C1,C2,C3,C4 check;
    class NOTREADY,Q1,Q2,Q3,Q4 fail;
    class OK ok;
```

 **🧒 Kid explanation of the diagram:** "**Read it top-to-bottom.** First the office **locks** the invoice (so two concurrent completes don't clash). Then it asks: 'already terminal?' If yes, **return it** (idempotent). Otherwise, **check the parcel in order**:

 1. Does it exist? → No → `409 INVOICE_UPLOAD_NOT_READY`.
 2. Does size match? → No → **quarantine** with `SIZE_MISMATCH`.
 3. Does content type match? → No → **quarantine** with `CONTENT_TYPE_MISMATCH`.
 4. Does SHA-256 match? → No → **quarantine** with `CHECKSUM_MISMATCH`.
 5. Do magic bytes match? → No → **quarantine** with `MAGIC_BYTES_MISMATCH`.
 6. All pass → **PROCESSED** ✅.

 **The quarantine branch always does the same five things:** copy to `quarantine/...`, delete from `uploads/...`, update invoice to `QUARANTINED` with reason, insert outbox `failed.v1` with quarantine reference, no `documents` row."

 **🧠 Forever memory hook:** *"Existence → Size → Type → Checksum → Magic → (Processed or Quarantine)."* Six steps. **Order matters** — you check cheap things (HEAD) before expensive (GET bytes). And **quarantine is one shared outcome** with different `failureReason` codes.

---

## 📖 Real-Life Analogy Mapped to Technical Concepts (with Kid Additions)

**Analogy in plain words:** For an invoice upload, the clerk hands you a one-time drop-box ticket (presigned URL). You put a sealed parcel (file) in the box; the clerk checks size, SHA-256 fingerprint, magic bytes and scans it; suspicious parcels go to the quarantine room instead of the records shelf.

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| One-time drop-box ticket | **S3 presigned PUT/GET URL with TTL** | Client uploads/downloads directly to object storage without sharing storage credentials. | Large files through service memory or leaked object-store keys. |
| Sealed parcel checks | **size + SHA-256 + magic bytes + content type validation** | Files must match declared metadata and real file format before processing. | Corrupt/malicious disguised uploads accepted. |
| Quarantine room | **QUARANTINED status + quarantine object key** | Suspicious/failed files are moved away from processed documents. | Bad files mixed with valid invoices. |
| Upload request, metadata and ticket state | **invoice tables + idempotency key + ownership metadata** | Track invoice lifecycle and prevent duplicate upload tickets. | Duplicate/lost invoice records. |

### 🧸 Kid-friendly explanation of each row (read this aloud to a 5-year-old)

**Row 1 — "One-time drop-box ticket" → Presigned URL with TTL**
 *"Imagine a **special door** that only opens for **10 minutes**. The clerk writes the door's **secret code** on a sticky note (the ticket). You walk to the door, type the code, drop your parcel inside, and leave. **The clerk never even sees your parcel!** After 10 minutes, the code stops working. **That's a presigned URL** — a temporary, single-purpose key to a secure storage room. Nobody ever learns the storage's real password."*

**Row 2 — "Sealed parcel checks" → 4 validations**
 *"When the clerk inspects the parcel, they check **four things**: Is it the right **size** you said? Is it the right **type** (like "is this a real PDF, not a renamed text file")? Does its **fingerprint** (SHA-256) match? And do the **first few bytes** tell the truth about what it is (**magic bytes**)? All four must pass — like four little guards at the door. **If any one guard says 'no', the parcel goes to the quarantine room.**"*

**Row 3 — "Quarantine room" → `QUARANTINED` + quarantine object key**
 *"If something looks suspicious, the clerk doesn't just throw the parcel away. They **move it** to a special **quarantine room** (the `quarantine/` folder in storage) so it's kept safe but **nobody can use it**. They **write down why** (like "wrong fingerprint" or "it's not a real PDF"), and they **tell everyone** (via the outbox `failed` event). **The parcel is isolated, not lost.** That's what quarantine means."*

**Row 4 — "Upload request, metadata, and ticket state" → invoice tables + idempotency**
 *"Before you get the ticket, the clerk **writes down** what you're uploading: which order, the file's name, the size you said, the fingerprint you said. That's the **invoice record**. If you ask for **another ticket for the same order with the same receipt number**, the clerk says: 'I already have this one — here's the same ticket again' (that's idempotency). If you send the **same receipt number** with a **different** parcel description, the clerk says: 'No! That receipt number is taken' (that's a 409 conflict)."*

---

## 📋 Detailed Steps — What to Do, Why, and How to Verify (with Kid Translations Added)

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply invoice files, migration, MinIO config and tests. | Creates upload-ticket workflow and object storage adapter. | Build passes; MinIO bucket ensure works in tests. |
| 2 | Run InvoiceServiceIntegrationTests with real MinIO digest + PostgreSQL 18.7. | Proves upload/complete/download/quarantine/idempotency. | Invoice tests PASSED (FileValidationTest + 3 integration tests). |
| 3 | Start local MinIO + PostgreSQL and run upload smoke flow. | Confirms presigned URL works outside JUnit. | Upload request 201; PUT 200; complete PROCESSED. |
| 4 | Try invalid magic/checksum upload and observe quarantine. | Demonstrates validation/quarantine branch. | Invoice status QUARANTINED with failure reason. |

### 🧒 Kid translation of the 4 steps

1. **Step 1 — "Put all the office furniture in place."** You copy the new `invoice-service` folder, update the shared parts list (`libs.versions.toml`) with AWS SDK + Testcontainers core, and add the SQL migration `V1__create_invoices_schema.sql`. The migration builds **three** tables: `invoices`, `documents`, `outbox`. **Three tables, one outbox.**
2. **Step 2 — "Plug in a REAL PostgreSQL and a REAL MinIO and let the inspector run."** Testcontainers starts **two** containers: PostgreSQL 18.7 AND the pinned MinIO image. The inspector runs **4 tests** against **real** storage + **real** database. The tests actually use the presigned URLs — they PUT bytes directly to MinIO, then call `complete`, then download via presigned GET. **No fakes.**
3. **Step 3 — "Open the office and press the buttons."** Start local MinIO + PostgreSQL, run `./gradlew bootRun`, and `curl` the endpoints. This proves the real HTTP behavior — upload request returns 201 with presigned URL, PUT returns 200, complete returns 200 with `PROCESSED`.
4. **Step 4 — "Try to break it and watch quarantine work."** Upload a **fake PDF** (a text file renamed `.pdf`). The magic bytes check **fails** → the invoice transitions to `QUARANTINED` with `MAGIC_BYTES_MISMATCH`. The **quarantine room** does its job.

---

## ✅ Verification and Validation Checklist (with Kid-Friendly Reading)

**What must pass / expected checkpoints:**

```bash
cd services/invoice-service && ./gradlew --no-daemon --console=plain --write-locks clean build
cd ../.. && ./scripts/test-all.sh
```

 **🧒 Kid version:** "Two magic spells: (1) 'Does the new office build and pass its inspectors?' — `./gradlew ... build`. (2) 'Does the whole family still work?' — `./scripts/test-all.sh`. **Docker must be running** — Testcontainers starts PostgreSQL 18.7 AND MinIO. **MinIO needs `cgr.dev` reachable** if the image isn't already on your machine."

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
    S1["1. POST /v1/invoices/upload-requests returns invoice + presigned URL"]:::step
    S2["2. Client PUTs file directly to MinIO/S3"]:::data
    S3["3. POST /{id}/complete validates size/hash/magic"]:::security
    S4["4. Process document or move to quarantine"]:::warn
    S5["5. Download URL/list metadata verified"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

---

## 🚨 Important Implementation Notes (Validated)

 **🧒 Kid version of this section:** "After the family built the office, they tested it and found **twelve little truths**. The family wrote them down so nobody has to suffer them again. **This section is the 'do not make these mistakes' scroll.**"

1. **Shared catalog additions for invoice-service:** `awsSdk = "2.61.0"`, `aws-sdk-bom`, `aws-sdk-s3`, and `testcontainers-core` (needed for `GenericContainer` with MinIO). All other libraries were already in the catalog after the order/inventory/payment references.
   > **🧒 What this means:** "Invoice needs **three new parts**: AWS SDK BOM (the 'all AWS parts fit together' book), the S3 module (the 'talk to storage' driver), and Testcontainers core (the 'start any Docker container for tests' box). Plus a new version number: `awsSdk = "2.61.0"`. **Everything else is reused from prior guides.**

2. **Real object storage in tests:** integration tests start PostgreSQL `18.7` and the pinned MinIO image, create the bucket automatically, upload through a presigned PUT URL, download through a presigned GET URL, and verify the SHA-256 of downloaded bytes.
   > **🧒 What this means:** "The tests don't fake storage. They start a **real MinIO** in Docker. They use **real presigned URLs** — an actual HTTP PUT to MinIO, an actual HTTP GET. **SHA-256 is verified end-to-end.** If the tests pass, the real thing works."

3. **No document bytes in PostgreSQL:** `invoices` stores metadata/status/object key; `documents` stores validated metadata and checksum; file bytes live only in object storage.
   > **🧒 What this means:** "**This is the fundamental rule.** Databases store **metadata** (small, fast, ACID). Object storage stores **bytes** (large, cheap, scalable). **Never mix them.** If you put PDFs in PostgreSQL, your DB becomes slow and bloated. If you put metadata-only in object storage, you can't query or transact. **Each does what it's good at.**"

4. **Validation rules on `complete`:** object must exist (`INVOICE_UPLOAD_NOT_READY` otherwise), size must equal expected size (`SIZE_MISMATCH`), content type must match (`CONTENT_TYPE_MISMATCH`), SHA-256 must equal expected SHA-256 (`CHECKSUM_MISMATCH`), and magic bytes must match the declared content type (`MAGIC_BYTES_MISMATCH`; PDF `%PDF-`, PNG signature, JPEG SOI).
   > **🧒 What this means:** "**The four parcel checks.** In order: size → content type → SHA-256 → magic bytes. Each has its own failure code. **Size check first** (cheap HEAD), **magic bytes last** (needs full bytes). The quarantine reason is **one of five strings** — downstream services can act on them."

5. **Quarantine is real:** validation failure copies the object to `quarantine/<original-key>`, deletes the original upload key, updates invoice status to `QUARANTINED`, records failure reason and writes `invoices.invoice.failed.v1` outbox row with `quarantineReference`. No `documents` row is created; `download-url` returns `409 INVOICE_NOT_READY`.
   > **🧒 What this means:** "**The quarantine branch is not a stub.** It really **copies** the bytes to a `quarantine/` prefix in storage, **deletes** the original from `uploads/`, **updates** the invoice status, **writes** an outbox failure event. **No fake, no half-measure.** And **no `documents` row** — the parcel is not on the records shelf. If someone tries `download-url` on a quarantined invoice, they get `409 INVOICE_NOT_READY`."

6. **Idempotency:** upload requests are unique by `(order_id, idempotency_key)` plus request hash; replay returns same invoice/object key and a fresh presigned URL; same key with different payload returns `409 IDEMPOTENCY_KEY_REUSED`. `complete` is idempotent by invoice terminal state (`PROCESSED`/`QUARANTINED` returns existing state without duplicate documents/events).
   > **🧒 What this means:** "**Two idempotency contracts.** Upload request: `(order_id, idempotency_key)` is unique — replay with same body returns **same invoice + fresh presigned URL**. Replay with same key but **different body** → `409`. `complete`: if already terminal, **returns current state** without re-processing — **no duplicate documents, no duplicate events**."

7. **Presigned URLs:** upload request returns short-lived presigned PUT URL; `download-url` only returns a presigned GET URL when invoice status is `PROCESSED`, otherwise `409 INVOICE_NOT_READY`.
   > **🧒 What this means:** "**Two presigned URL types.** PUT (upload request) — handed out immediately. GET (download) — only after `PROCESSED`. **Quarantined invoice? No download.** `UPLOAD_REQUESTED` invoice? No download. **The `status` field is the gate.**"

8. **Supported content types and max size** are configuration-driven under `ecommerce.invoices.storage.allowed-content-types` and `max-size-bytes` (default 10 MiB).
   > **🧒 What this means:** "**Not hardcoded.** The allowed types (`application/pdf`, `image/png`, `image/jpeg`) and max size (10 MiB) come from `application.yml`. **Change them in one place, not in code.** Future-proof: if you want to add `application/vnd.openxmlformats` (Word docs), just add it to the config list."

9. **MinIO image licensing:** Chainguard MinIO image is AGPLv3; used only as a local proof service, pinned by digest; do not redistribute the image. A future platform decision may replace the local adapter; the `InvoiceStorage` port isolates that change.
   > **🧒 What this means:** "**The MinIO image is AGPLv3** — a special open-source license. We use it **only for local proof** (tests and local dev). **We don't redistribute it.** We pin it by digest (the `@sha256:...` suffix) so the exact version is frozen. **And the `InvoiceStorage` interface isolates our code from MinIO** — if the family later switches to S3 or GCS, only `S3InvoiceStorage` changes; the `InvoiceService` stays the same."

10. **Use `./gradlew bootRun`, not `./gradlew run`.** Testcontainers tests require Docker running.
    > **🧒 What this means:** "Same as guides 01-04. **`bootRun` = open the office. Docker must be running** for tests."

11. **`-Xlint:all -Werror` and Checkstyle are active:** custom exceptions include `serialVersionUID = 1L`; tests have no unused imports.
    > **🧒 What this means:** "Same as guides 02-04. **Every custom exception needs `serialVersionUID = 1L`.** And **no unused imports** — Checkstyle fails the build on them."

12. **Do not create tests under `src/main/test`.** Correct source set is `src/test/java`.
    > **🧒 What this means:** "Same trap as guides 01-04. Tests go in `src/test/java`, not `src/main/test/java`."

---

## 🔍 Scope of This First Invoice Slice

 **🧒 Kid version:** "Here's **what the office can do now**, and **what it can't do yet**. We are 100% honest about both."

Implemented:

- `POST /v1/invoices/upload-requests` — validates contentType/size/fileName/sha256, creates invoice metadata in `UPLOAD_REQUESTED`, writes `invoices.invoice.upload_requested.v1` outbox row, returns presigned PUT URL/objectKey/expiry; requires `Idempotency-Key`.
- `POST /v1/invoices/{invoiceId}/complete` — verifies uploaded object metadata/bytes, transitions to `PROCESSED` with `documents` row + `invoices.invoice.processed.v1` outbox row, or quarantines to `QUARANTINED` + `invoices.invoice.failed.v1`; requires `Idempotency-Key`.
- `GET /v1/invoices/{invoiceId}` — returns metadata/status/failure reason.
- `GET /v1/invoices/{invoiceId}/download-url` — returns presigned GET URL for `PROCESSED` invoices only.
- PostgreSQL schema: `invoices`, `documents`, `outbox`, constraints and indexes.
- S3-compatible storage adapter (`S3InvoiceStorage`) using AWS SDK v2 S3Client/S3Presigner with path-style access for local MinIO.
- RFC 9457 Problem Details with stable codes and correlation ID; `/health/live`, DB-backed `/health/ready`, `/actuator/info`.
- Integration tests with real PostgreSQL 18.7 + MinIO Testcontainers, real presigned PUT/GET, real quarantine copy/delete, real outbox rows and checksum/magic-byte validation.
- Dockerfile, service README, wrapper checksum and root build scripts compatibility.

 **🧒 Kid translation:** "The office can: **open an upload ticket** (`upload-requests`), **validate the parcel** (`complete`), **fetch invoice status** (`GET`), **hand out a download ticket** (`download-url`). It stores metadata in PostgreSQL, bytes in MinIO/S3, writes outbox events for upload_requested/processed/failed. It uses RFC 9457 polite error slips. It checks `/health/live` and `/health/ready`. **Everything is tested against a real PostgreSQL + real MinIO in Docker — including presigned PUT/GET and quarantine.**

Deliberately deferred to later bounded slices (do not claim these exist yet):

- OAuth2 resource-server/JWT security, `invoices.write` / `invoices.read.own` / `invoices.read.all` scopes and ownership checks.
- Automatic object-storage event notifications/queue consumer; this slice uses explicit `complete` confirmation. Architecture target remains storage-event authoritative.
- Malware scanning engine (extension point only in v1).
- List endpoint with cursor pagination (`GET /v1/invoices` filtering by orderId/status).
- Outbox Kafka relay to `ecom.invoices.v1` and schema compatibility proof.
- Object lifecycle/retention IaC, archive, cloud deployment and Docker image digest pinning.
- Order-service synchronous order-reference validation call (`GET /internal/v1/orders/{id}/reference`).

 **🧒 Kid translation:** "The office **cannot yet**: check who you are (no JWT yet), **automatically detect** uploads via storage event notifications (this slice uses **explicit `complete`**), **scan for malware** (extension point only), **list all invoices with pagination** (`GET /v1/invoices` list endpoint), **deliver** outbox events to Kafka (no relay), **auto-delete** old objects (no lifecycle policy), **call order-service** to verify the order exists (`order-reference`). And it doesn't ship as a verified Docker image yet. **These all come in later chapters.** We are honest about what's missing."

 **🧠 Forever memory hook:** *"The out-tray is written, but no messenger yet. The upload is explicit, not event-driven yet. The scanner is a hook, not a brain yet."* The outbox has rows, the `complete` endpoint is manual, and `FileValidation` has a magic-bytes hook — but the relay, the storage-event listener, and the malware scanner come in later slices. **This is deliberate — you don't build the relay before the core promise is proven.**

---

## 🏠 Absolute Base Path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All files below are under `$APP_ROOT`. Every file heading shows both the full relative path from the workspace root and the path relative to the application repository root.

 **🧒 Kid explanation:** "Same front door as guides 01-04. **Note the two paths:** the workspace root (the whole family house) and the app root (just the ecommerce-platform app). Some paths are shown from the workspace root (like `04_APPLICATION/ecommerce-platform/...`), some from the app root (like `gradle/libs.versions.toml`). **The headings show both** so you can never get confused."

---

## 🌳 File Tree (New/Updated Files for This Slice)

```text
04_APPLICATION/ecommerce-platform/
├── gradle/
│   └── libs.versions.toml                         # UPDATE: add AWS SDK BOM/S3 + Testcontainers core
└── services/
    └── invoice-service/
        ├── Dockerfile
        ├── README.md
        ├── build.gradle
        ├── gradle/
        │   └── wrapper/
        │       ├── gradle-wrapper.jar             # copy from existing verified service
        │       └── gradle-wrapper.properties
        ├── gradlew                                # copy from existing verified service
        ├── gradlew.bat                            # copy from existing verified service
        ├── settings.gradle
        ├── src/
        │   ├── main/
        │   │   ├── java/com/example/ecommerce/invoice/
        │   │   │   ├── InvoiceServiceApplication.java
        │   │   │   ├── api/
        │   │   │   │   ├── DownloadUrlResponse.java
        │   │   │   │   ├── InvoiceController.java
        │   │   │   │   ├── InvoiceResponse.java
        │   │   │   │   ├── ProblemDetailsExceptionHandler.java
        │   │   │   │   ├── UploadRequest.java
        │   │   │   │   └── UploadRequestResponse.java
        │   │   │   ├── config/
        │   │   │   │   ├── ClockConfig.java
        │   │   │   │   ├── InvoiceStorageProperties.java
        │   │   │   │   └── ObjectStorageConfig.java
        │   │   │   ├── domain/
        │   │   │   │   ├── Document.java
        │   │   │   │   ├── IdempotencyConflictException.java
        │   │   │   │   ├── Invoice.java
        │   │   │   │   ├── InvoiceNotFoundException.java
        │   │   │   │   ├── InvoiceNotReadyException.java
        │   │   │   │   ├── InvoiceStatus.java
        │   │   │   │   └── InvoiceUploadNotReadyException.java
        │   │   │   ├── outbox/
        │   │   │   │   ├── InvoiceEventFactory.java
        │   │   │   │   └── OutboxEvent.java
        │   │   │   ├── repository/
        │   │   │   │   ├── InvoiceRepository.java
        │   │   │   │   └── JdbcInvoiceRepository.java
        │   │   │   ├── service/
        │   │   │   │   ├── FileValidation.java
        │   │   │   │   ├── InvoiceService.java
        │   │   │   │   └── UploadRequestResult.java
        │   │   │   ├── storage/
        │   │   │   │   ├── InvoiceStorage.java
        │   │   │   │   ├── S3InvoiceStorage.java
        │   │   │   │   └── StoredObject.java
        │   │   │   └── web/
        │   │   │       ├── CorrelationIdFilter.java
        │   │   │       └── PlatformHealthController.java
        │   │   └── resources/
        │   │       ├── application-local.yml
        │   │       ├── application.yml
        │   │       └── db/migration/V1__create_invoices_schema.sql
        │   └── test/
        │       └── java/com/example/ecommerce/invoice/
        │           ├── FileValidationTest.java
        │           └── InvoiceServiceIntegrationTests.java
        ├── gradle.lockfile                       # generated by --write-locks
        └── settings-gradle.lockfile              # generated by --write-locks
```

### 🧒 "The office tour" — each package and why it exists

 **`api/`** — **"the counter and the forms."** `InvoiceController` handles the HTTP endpoints. `UploadRequest` is the upload form. `UploadRequestResponse`, `InvoiceResponse`, `DownloadUrlResponse` are the answers. `ProblemDetailsExceptionHandler` writes the polite error slips.

 **`config/`** — **"the settings and the wiring."** `ClockConfig` (injectable clock), `InvoiceStorageProperties` (typed config for MinIO/S3 — endpoint, bucket, TTL, size limits, allowed types), `ObjectStorageConfig` (creates `S3Client` and `S3Presigner` beans with **path-style access** for local MinIO).

 **`domain/`** — **"the office's brain."** `Invoice` (main aggregate), `Document` (validated metadata), `InvoiceStatus` (the traffic light), plus **5 exception types** (`InvoiceNotFoundException`, `InvoiceNotReadyException`, `InvoiceUploadNotReadyException`, `IdempotencyConflictException`, and the implicit `IllegalArgumentException` for validation). **Pure logic, no database, no HTTP.**

 **`outbox/`** — **"the carbon-copy machine."** `InvoiceEventFactory` builds three event types: `upload_requested.v1`, `processed.v1`, `failed.v1`. `OutboxEvent` is the record inserted into the outbox table.

 **`repository/`** — **"the librarian."** `InvoiceRepository` (interface) + `JdbcInvoiceRepository` (implementation) using `JdbcTemplate`. **This is where `FOR UPDATE` locks live** (for `complete`).

 **`service/`** — **"the office manager."** `InvoiceService` orchestrates: `createUploadRequest`, `complete`, `getInvoice`, `createDownloadUrl`. **This is where the transactional outbox and quarantine happen.** `FileValidation` is a **pure static helper** for SHA-256 + magic bytes. `UploadRequestResult` pairs invoice + uploadUrl.

 **`storage/`** — **"the drop-box and storage adapter."** `InvoiceStorage` (interface — the **port**), `S3InvoiceStorage` (AWS SDK v2 implementation using `S3Client` + `S3Presigner`), `StoredObject` (HEAD metadata record).

 **`web/`** — **"the doorbell and parcel tagger."** Same as prior guides: `CorrelationIdFilter` + `PlatformHealthController` (ready checks DB with `SELECT 1`).

 **`resources/db/migration/`** — **"the librarian's first sheet."** `V1__create_invoices_schema.sql` builds 3 tables + constraints + indexes.

 **🧠 Forever memory hook:** *"api = counter. domain = brain. outbox = carbon-copy. repository = librarian. service = manager (with quarantine!). storage = drop-box adapter. web = doorbell. config = settings. migration = librarian's sheet."* **Nine rooms.** Say them left to right.

 **🎯 The big new thing in this guide: the `storage/` package.** In guides 01-04, there was no `storage/` package — everything lived in PostgreSQL. **Here**, a **second dependency** (object storage) is introduced, and it gets its own package with a **port** (`InvoiceStorage`) + **adapter** (`S3InvoiceStorage`). **This is hexagonal architecture in action** — the `InvoiceService` depends on the **interface**, not on AWS SDK types directly.

---

# 1. File Purposes (Complete Mapping)

| Full relative path from workspace root | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml` | UPDATED | Shared version catalog; adds AWS SDK BOM 2.61.0, S3 module and Testcontainers core alias used by invoice-service. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/settings.gradle` | NEW | Independent service build settings; includes shared build-logic and loads the root libs version catalog. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/build.gradle` | NEW | Service dependencies and shared convention plugin application (Java 21, Spring Boot 4.2, Checkstyle, JaCoCo, locking, bootJar). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle/wrapper/gradle-wrapper.properties` | NEW | Pins Gradle 9.9.4 distribution URL and verified SHA-256 checksum. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/Dockerfile` | NEW | Multi-stage root-context container build; runs the Spring Boot jar as non-root UID 10001. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/README.md` | NEW | Service scope, deferred items, local MinIO/PostgreSQL commands and usage notes. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application.yml` | NEW | Base configuration: datasource env overrides, Flyway, Actuator, storage endpoint/bucket/limits/content types. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application-local.yml` | NEW | Local profile logging levels. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/db/migration/V1__create_invoices_schema.sql` | NEW | Flyway schema for invoices, documents metadata, outbox and constraints/indexes. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/InvoiceServiceApplication.java` | NEW | Spring Boot application entry point. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ClockConfig.java` | NEW | Injectable UTC Clock bean for deterministic timestamps. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/InvoiceStorageProperties.java` | NEW | Typed binding for ecommerce.invoices.storage configuration (endpoint, credentials, bucket, TTL, size/type limits). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java` | NEW | Creates path-style S3Client and S3Presigner beans for MinIO/S3-compatible local storage. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/CorrelationIdFilter.java` | NEW | Accepts/validates X-Correlation-Id or generates UUID; propagates MDC and echoes response header. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/PlatformHealthController.java` | NEW | Exposes /health/live and DB-backed /health/ready endpoints. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceStatus.java` | NEW | Invoice lifecycle enum UPLOAD_REQUESTED, PROCESSED, QUARANTINED with terminal check. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Invoice.java` | NEW | Invoice aggregate record including metadata, object key, expiry, timestamps, failure reason and version. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Document.java` | NEW | Validated document metadata record stored in PostgreSQL documents table. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotFoundException.java` | NEW | Domain exception mapped to 404 INVOICE_NOT_FOUND. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceUploadNotReadyException.java` | NEW | Domain exception mapped to 409 INVOICE_UPLOAD_NOT_READY when complete is called before object upload. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotReadyException.java` | NEW | Domain exception mapped to 409 INVOICE_NOT_READY for download-url before PROCESSED. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/IdempotencyConflictException.java` | NEW | Domain exception mapped to 409 IDEMPOTENCY_KEY_REUSED for reused upload key with different payload. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/OutboxEvent.java` | NEW | Transactional outbox event record written in the same DB transaction as invoice mutations. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/InvoiceEventFactory.java` | NEW | Builds envelope + headers/payload JSON for upload_requested, processed and failed invoice events. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/StoredObject.java` | NEW | Value record for object HEAD metadata (size, content type). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/InvoiceStorage.java` | NEW | Storage port: presigned PUT/GET URLs, HEAD, byte download and quarantine move. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/S3InvoiceStorage.java` | NEW | S3-compatible adapter using AWS SDK v2 S3Client/S3Presigner; ensures bucket, presigns, reads, copies to quarantine and deletes upload key. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequest.java` | NEW | Validated upload-request JSON DTO (orderId, safe fileName, contentType, sizeBytes, sha256). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequestResponse.java` | NEW | Response DTO returning invoiceId, objectKey, presigned uploadUrl, expiry and metadata. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceResponse.java` | NEW | Invoice metadata/status response DTO. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/DownloadUrlResponse.java` | NEW | Response DTO for short-lived presigned download URL. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java` | NEW | REST controller exposing upload-requests, complete, get invoice and download-url endpoints. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java` | NEW | RFC 9457 Problem Details mapper with stable codes, correlation ID and validation errors. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/FileValidation.java` | NEW | Pure helper for SHA-256 hex and PDF/PNG/JPEG magic-byte validation. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/UploadRequestResult.java` | NEW | Application result pairing created/replayed invoice with a freshly presigned upload URL. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java` | NEW | Use cases: idempotent upload request, complete validation/quarantine/processed flow, read, download URL; transactions and outbox emission. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java` | NEW | Persistence port for invoices, documents and outbox writes. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java` | NEW | JDBC implementation with row mapping, optimistic version updates, document/outbox inserts and FOR UPDATE lookup. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/FileValidationTest.java` | NEW | Unit test for magic bytes and SHA-256 helper. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java` | NEW | Spring Boot integration tests with real PostgreSQL 18.7 + MinIO Testcontainers, presigned upload/download, quarantine, idempotency, validation and health contracts. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradlew` | COPIED | Gradle wrapper Unix script copied from an existing verified service (copy command below). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradlew.bat` | COPIED | Gradle wrapper Windows script copied from an existing verified service (copy command below). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar copied from an existing verified service (binary, not pasted). |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle.lockfile` | GENERATED | Generated and committed dependency lock file produced by --write-locks. |
| `04_APPLICATION/ecommerce-platform/services/invoice-service/settings-gradle.lockfile` | GENERATED | Generated and committed settings/buildscript lock file produced by --write-locks. |

`build-logic/` plugins, `config/checkstyle/checkstyle.xml` and root scripts do **not** need code changes for this slice; scripts auto-discover `services/*/gradlew`.

 **🧒 Kid translation of the file count:** "This guide adds **44 new files** (32 source files + 2 test files + 6 config files + 4 wrapper files — 3 of which are copied) and **updates 1 shared file** (`libs.versions.toml`). **44 + 1 = 45 touched items.** Big guide, but every file has a job."

---

# 2. Shared Version Catalog Update

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/gradle/libs.versions.toml`

Full path from application repository root:
`gradle/libs.versions.toml`

Replace with this complete content (adds AWS SDK BOM 2.61.0, S3 module and Testcontainers core):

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
testcontainers-core = { module = "org.testcontainers:testcontainers" }
testcontainers-postgresql = { module = "org.testcontainers:testcontainers-postgresql" }
aws-sdk-bom = { module = "software.amazon.awssdk:bom", version.ref = "awsSdk" }
aws-sdk-s3 = { module = "software.amazon.awssdk:s3" }

[plugins]
springBoot = { id = "org.springframework.boot", version.ref = "springBoot" }
```

### 🧒 What changed and why (the "new parts on the family list")

 **The family's parts list (from guides 01-04) had Java, Spring Boot, Checkstyle, JaCoCo, PostgreSQL, Flyway, Validation, Testcontainers BOM + PG. Now the family is opening an **invoicing office** that needs **AWS SDK** (to talk to MinIO/S3) and **Testcontainers core** (to start the MinIO container in tests). So we **add four new items**: `awsSdk` version, `aws-sdk-bom`, `aws-sdk-s3`, `testcontainers-core`. **We do NOT remove anything** — the prior shops still need their parts.**

### 🧒 Line-by-line explanation of the NEW lines

| Line | What it means | Kid explanation |
|---|---|---|
| `awsSdk = "2.61.0"` | AWS SDK version. | "The version of the AWS toolkit (for talking to storage)." |
| `testcontainers-core = { module = "org.testcontainers:testcontainers" }` | Testcontainers core (needed for `GenericContainer`). | "The 'start ANY Docker container for tests' box — MinIO isn't a specialised testcontainers module, so we use the generic one." |
| `aws-sdk-bom = { module = "software.amazon.awssdk:bom", version.ref = "awsSdk" }` | AWS SDK BOM. | "The 'all AWS parts fit together' book." |
| `aws-sdk-s3 = { module = "software.amazon.awssdk:s3" }` | AWS SDK S3 module. | "The 'talk to S3-compatible storage' driver." |

 **🧠 Forever memory hook:** *"New office, new parts: AWS SDK BOM + S3 + Testcontainers core + awsSdk version."* Four new entries. Old parts stay.

 **🎯 Why `testcontainers-core` and not a MinIO-specific module?** Because **Testcontainers doesn't have an official MinIO module**. Instead, you use the **generic `GenericContainer`** from `testcontainers-core` and configure it manually (image, env, command, wait strategy, port). **More work, but works for any image.** The MinIO image is **pinned by digest** (`@sha256:...`) so we know exactly which version we're testing against.

---

# 3. Invoice-Service Build and Runtime Files

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/settings.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/settings.gradle`

Full path from application repository root:
`services/invoice-service/settings.gradle`

```groovy
pluginManagement {
    repositories {
        gradlePluginPortal()
        mavenCentral()
    }
}

rootProject.name = 'invoice-service'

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

 **"The office's cover page — same recipe as the prior services, just a different name."**

 Compare with `payment-service/settings.gradle` (guide 04): the **only** change is `rootProject.name = 'invoice-service'`. Everything else is **identical** — plugins, `includeBuild('../../build-logic')`, and the `libs` version catalog.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `pluginManagement { ... }` | Where to find Gradle plugins. | "Where do we shop for plugins?" |
| `rootProject.name = 'invoice-service'` | This shop's name. | "My name is `invoice-service`." (The **only** difference from payment-service!) |
| `includeBuild('../../build-logic')` | Link the shared rulebook. | "Link the family rulebook." |
| `dependencyResolutionManagement { versionCatalogs { create('libs') { ... } } }` | Load the shared parts list. | "Load the family parts list as `libs`." |

 **🧠 Forever memory hook:** *"Same cover page, one word different."* If you've seen any prior service's `settings.gradle`, this is the same file with a different `rootProject.name`.

 **⚠️ Critical warning:** **Never leave this file empty.** An empty `settings.gradle` hides the entire `libs` catalog and `build-logic`, causing the "libs is not a valid version catalog" error from guides 01-04.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/build.gradle`

Full path from application repository root:
`services/invoice-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Invoicing bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql
    implementation platform(libs.aws.sdk.bom)
    implementation libs.aws.sdk.s3

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.core
    testImplementation libs.testcontainers.postgresql
}
```

### 🧒 What is this file? (Analogy)

 **"The office's to-do card — same shape as payment-service's, plus AWS SDK and Testcontainers core."**

 - Applies the same three plugins: the Java rulebook, the Spring Boot plugin, the Spring Boot rulebook.
 - Adds **seven** runtime dependencies: validation, Flyway starter, PostgreSQL driver, Flyway core, Flyway PG, **AWS SDK BOM, AWS SDK S3**.
 - Adds **three** test dependencies: Testcontainers BOM, **Testcontainers core**, Testcontainers PostgreSQL.

### 🧒 Line-by-line explanation (differences from guide 04)

| Line | What it means | Kid explanation |
|---|---|---|
| `description = 'Invoicing bounded context service'` | Description. | "I am the invoicing office." |
| `implementation platform(libs.aws.sdk.bom)` | Import AWS SDK BOM as platform. | "Tell Gradle: use the AWS SDK 'fit together' book." |
| `implementation libs.aws.sdk.s3` | Add AWS SDK S3 module. | "The 'talk to storage' driver." |
| `testImplementation libs.testcontainers.core` | Add Testcontainers core. | "The 'start ANY Docker container for tests' box." |
| Everything else | **Identical** to payment-service's `build.gradle`. | "Same plugins, same DB/Flyway deps, same Testcontainers BOM." |

 **🧠 Forever memory hook:** *"Same to-do card + AWS SDK BOM + S3 + Testcontainers core = 3 new lines."*

 **🎯 Why `platform(libs.aws.sdk.bom)`?** Because **AWS SDK has many modules** (S3, SQS, SNS, DynamoDB...) and they **must all use the same version**. The BOM (Bill of Materials) declares that version in one place. `implementation platform(...)` says "use this BOM to pick compatible versions for all AWS SDK modules I add." **Then `implementation libs.aws.sdk.s3` adds the S3 module — its version is resolved by the BOM.** Without the BOM, you'd have to specify `aws-sdk-s3:2.61.0` explicitly in every dependency, and version drift would happen.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/gradle/wrapper/gradle-wrapper.properties`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/gradle/wrapper/gradle-wrapper.properties`

Full path from application repository root:
`services/invoice-service/gradle/wrapper/gradle-wrapper.properties`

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

 **"The office's golden key instruction card — identical to all prior services."**

 Same Gradle 9.9.4, same SHA-256 fingerprint `b2e948...`. **The family promise holds:** all shops use the same Gradle.

 **🧠 Forever memory hook:** *"Same golden key, same fingerprint, five shops (catalog, order, inventory, payment, invoice)."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/Dockerfile`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/Dockerfile`

Full path from application repository root:
`services/invoice-service/Dockerfile`

```dockerfile
# Build from the repository root:
#   docker build -f services/invoice-service/Dockerfile -t ecom-invoice-service:dev .
FROM eclipse-temurin:21-jdk AS build
WORKDIR /workspace
COPY gradle gradle
COPY build-logic build-logic
COPY config config
COPY services/invoice-service services/invoice-service
RUN chmod +x services/invoice-service/gradlew \
    && cd services/invoice-service \
    && ./gradlew --no-daemon --console=plain bootJar

FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 --create-home app
WORKDIR /app
COPY --from=build /workspace/services/invoice-service/build/libs/invoice-service.jar /app/app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "/app/app.jar"]
```

### 🧒 What is this file? (Analogy)

 **"The office's shipping box recipe — same as payment-service's, only the copied folder is `invoice-service`."**

 Two stages: build (big JDK), then run (small JRE), non-root user 10001, port 8080.

### 🧒 Line-by-line explanation (differences from guide 04)

| Line | What it means | Kid explanation |
|---|---|---|
| `COPY services/invoice-service services/invoice-service` | Copy the **invoice-service** folder. | "Copy the office, not the money counter." |
| `COPY --from=build .../invoice-service/build/libs/invoice-service.jar ...` | Copy the invoice-service jar. | "Bring in the office's jar." |

Everything else is **byte-identical to payment-service's Dockerfile**.

 **🧠 Forever memory hook:** *"Same box recipe, different folder."* Three lines differ from payment-service's Dockerfile.

 **⚠️ Note from original:** Temurin image tags are not digest-pinned. Verify and pin digests before treating Docker build as course evidence.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/README.md`

Full path from application repository root:
`services/invoice-service/README.md`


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

```bash
docker run --rm -d --name ecom-invoice-minio \
  -p 127.0.0.1:19000:9000 -p 127.0.0.1:19001:9001 \
  -e MINIO_ROOT_USER=minioadmin -e MINIO_ROOT_PASSWORD=minioadmin \
  cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a \
  server /tmp/data --address ":9000" --console-address ":9001"

docker run --rm -d --name ecom-invoice-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=invoices -e POSTGRES_USER=invoices -e POSTGRES_PASSWORD=invoices \
  postgres:18.7
```

Run:

```bash
cd services/invoice-service
DB_URL=jdbc:postgresql://localhost:5432/invoices \
DB_USERNAME=invoices \
DB_PASSWORD=invoices \
INVOICE_STORAGE_ENDPOINT=http://127.0.0.1:19000 \
INVOICE_STORAGE_BUCKET=invoice-documents \
INVOICE_STORAGE_ACCESS_KEY=minioadmin \
INVOICE_STORAGE_SECRET_KEY=minioadmin \
./gradlew --no-daemon bootRun
```

The Chainguard MinIO image is AGPLv3; local proof only, not redistributed by this repository.


### 🧒 What is this file? (Analogy)

 **"The office's welcome mat."**

 Tells a visitor:
 1. **What the office does** (4 endpoints + presigned URLs + quarantine + outbox).
 2. **What it does NOT do yet** (the "Boundary and deferred items" section — **honest**).
 3. **How to start local MinIO + PostgreSQL** (two `docker run` commands).
 4. **How to run the office** with **six** env vars (`DB_URL`, `DB_USERNAME`, `DB_PASSWORD`, `INVOICE_STORAGE_ENDPOINT`, `INVOICE_STORAGE_BUCKET`, `INVOICE_STORAGE_ACCESS_KEY`, `INVOICE_STORAGE_SECRET_KEY`).

### 🧒 Section-by-section explanation

| Section | What it covers | Kid explanation |
|---|---|---|
| **Intro** | What this is + 4 endpoints + "no bytes in PostgreSQL". | "Here's what the office does — and where bytes live." |
| **Boundary and deferred** | The honest "not yet" list. | "Here's what it **cannot** do — JWT, list endpoint, malware scanner, etc." |
| **Local MinIO + PostgreSQL** | Two `docker run` commands — start MinIO (ports 19000/19001) + Postgres (port 5432). | "Start the two boxes you need — storage + database." |
| **Run** | `./gradlew bootRun` with **seven** env vars. | "How to open the office, pointed at your local storage + DB." |

 **🧠 Forever memory hook:** *"Welcome mat says: what it does, what it doesn't, how to start DB + storage, how to run with env vars."* Four things.

 **🎯 Why ports 19000/19001 for MinIO?** Because **MinIO's default ports (9000/9001) are often used by other tools**. Using 19000/19001 avoids conflicts. **The application's `INVOICE_STORAGE_ENDPOINT` points to `http://127.0.0.1:19000`** — the S3 API port (not the console). **You never need the console port for the API.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application.yml`

Full path from application repository root:
`services/invoice-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: invoice-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/invoices}
    username: ${DB_USERNAME:invoices}
    password: ${DB_PASSWORD:invoices}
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
    name: invoice-service
    description: Invoicing bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  invoices:
    storage:
      endpoint: ${INVOICE_STORAGE_ENDPOINT:http://127.0.0.1:19000}
      region: ${INVOICE_STORAGE_REGION:us-east-1}
      access-key: ${INVOICE_STORAGE_ACCESS_KEY:minioadmin}
      secret-key: ${INVOICE_STORAGE_SECRET_KEY:minioadmin}
      bucket: ${INVOICE_STORAGE_BUCKET:invoice-documents}
      presign-ttl: ${INVOICE_PRESIGN_TTL:PT10M}
      max-size-bytes: ${INVOICE_MAX_SIZE_BYTES:10485760}
      allowed-content-types:
        - application/pdf
        - image/png
        - image/jpeg
```

### 🧒 What is this file? (Analogy)

 **"The office's settings board — same shape as payment-service's, plus a big new 'storage' section."**

 Everything from payment-service's `application.yml` is preserved (DB renamed to `invoices`). **New:** an `ecommerce.invoices.storage` block with **eight** settings:
 - `endpoint` — MinIO/S3 URL
 - `region` — AWS region (MinIO ignores it, but AWS SDK requires it)
 - `access-key` / `secret-key` — credentials (for local MinIO: `minioadmin`/`minioadmin`)
 - `bucket` — the storage bucket name (`invoice-documents`)
 - `presign-ttl` — how long a presigned URL lasts (10 minutes)
 - `max-size-bytes` — max file size (10 MiB)
 - `allowed-content-types` — the list of allowed MIME types

### 🧒 Line-by-line explanation of the storage block

| Line | What it means | Kid explanation |
|---|---|---|
| `endpoint: ${INVOICE_STORAGE_ENDPOINT:http://127.0.0.1:19000}` | Storage URL. | "Where is the storage room? Default: local MinIO on port 19000." |
| `region: ${INVOICE_STORAGE_REGION:us-east-1}` | AWS region. | "Which AWS region? MinIO ignores this, but the AWS SDK requires it — `us-east-1` is a safe default." |
| `access-key: ${INVOICE_STORAGE_ACCESS_KEY:minioadmin}` | Access key. | "Storage username." |
| `secret-key: ${INVOICE_STORAGE_SECRET_KEY:minioadmin}` | Secret key. | "Storage password." |
| `bucket: ${INVOICE_STORAGE_BUCKET:invoice-documents}` | Bucket name. | "Which bucket (storage folder)?" |
| `presign-ttl: ${INVOICE_PRESIGN_TTL:PT10M}` | Presigned URL TTL. | "How long does the drop-box ticket last? 10 minutes." |
| `max-size-bytes: ${INVOICE_MAX_SIZE_BYTES:10485760}` | Max file size. | "10 MiB = 10485760 bytes. Bigger → 400." |
| `allowed-content-types:` | List of MIME types. | "Which file types allowed? PDF, PNG, JPEG." |
| `- application/pdf` | PDF. | "PDF allowed." |
| `- image/png` | PNG. | "PNG allowed." |
| `- image/jpeg` | JPEG. | "JPEG allowed." |

 **🧠 Forever memory hook:** *"Eight storage settings: endpoint, region, access-key, secret-key, bucket, presign-ttl, max-size-bytes, allowed-content-types."*

 **🎯 Why `region: us-east-1` even for MinIO?** Because **the AWS SDK v2 requires a region** — it's a mandatory field. MinIO ignores it (it's not real AWS), but the SDK will throw if it's missing. **`us-east-1` is the conventional default.**

 **🎯 Why `presign-ttl: PT10M` (ISO-8601)?** Same reason as guide 03 (inventory TTL). Spring Boot's `Duration` parsing **understands ISO-8601 natively**. `PT10M` = "Period, Time, 10 Minutes."

 **🎯 Why `INVOICE_MAX_SIZE_BYTES` env override?** Because **in different environments (local, staging, prod) you want different limits**. Local: 10 MiB. Production: maybe 50 MiB. **The env var lets you tune without changing code.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application-local.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/application-local.yml`

Full path from application repository root:
`services/invoice-service/src/main/resources/application-local.yml`

```yaml
logging:
  level:
    root: INFO
    "[com.example.ecommerce]": DEBUG
```

### 🧒 What is this file? (Analogy)

 **"The office's 'local mode' settings — identical to all prior services."**

 Root at INFO, our package at DEBUG. **One file, same content across all five services.**

 **🧠 Forever memory hook:** *"Local profile: quiet everywhere, loud in our package."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/db/migration/V1__create_invoices_schema.sql`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/resources/db/migration/V1__create_invoices_schema.sql`

Full path from application repository root:
`services/invoice-service/src/main/resources/db/migration/V1__create_invoices_schema.sql`

```sql
CREATE TABLE invoices (
    id VARCHAR(64) PRIMARY KEY,
    order_id VARCHAR(128) NOT NULL,
    status VARCHAR(32) NOT NULL,
    idempotency_key VARCHAR(128) NOT NULL,
    request_hash VARCHAR(64) NOT NULL,
    correlation_id VARCHAR(128) NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    content_type VARCHAR(128) NOT NULL,
    expected_size_bytes BIGINT NOT NULL CHECK (expected_size_bytes > 0),
    expected_sha256 CHAR(64) NOT NULL,
    object_key VARCHAR(512) NOT NULL,
    upload_expires_at TIMESTAMPTZ NOT NULL,
    uploaded_at TIMESTAMPTZ NULL,
    processed_at TIMESTAMPTZ NULL,
    failure_reason VARCHAR(64),
    created_at TIMESTAMPTZ NOT NULL,
    updated_at TIMESTAMPTZ NOT NULL,
    version BIGINT NOT NULL DEFAULT 0,
    CONSTRAINT uq_invoices_order_idem UNIQUE (order_id, idempotency_key),
    CONSTRAINT ck_invoices_status CHECK (status IN ('UPLOAD_REQUESTED', 'PROCESSED', 'QUARANTINED')),
    CONSTRAINT ck_invoices_sha256 CHECK (expected_sha256 ~ '^[a-f0-9]{64}$')
);

CREATE INDEX idx_invoices_order_id ON invoices (order_id);
CREATE INDEX idx_invoices_status ON invoices (status);
CREATE INDEX idx_invoices_created_at ON invoices (created_at DESC);

CREATE TABLE documents (
    id VARCHAR(64) PRIMARY KEY,
    invoice_id VARCHAR(64) NOT NULL UNIQUE REFERENCES invoices (id) ON DELETE CASCADE,
    object_key VARCHAR(512) NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    content_type VARCHAR(128) NOT NULL,
    actual_size_bytes BIGINT NOT NULL CHECK (actual_size_bytes > 0),
    actual_sha256 CHAR(64) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL,
    CONSTRAINT ck_documents_sha256 CHECK (actual_sha256 ~ '^[a-f0-9]{64}$')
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

 **"The librarian's first sheet — three tables, several safety constraints, four indexes."**

 This file builds **three tables** the moment the app first starts (Flyway runs it **once**):

 1. **`invoices`** — the upload ticket + invoice lifecycle (18 columns).
 2. **`documents`** — validated document metadata (8 columns).
 3. **`outbox`** — the carbon-copy out-tray (10 columns).

 Plus **4 indexes** to make queries fast.

### 🧒 Table 1: `invoices` — the upload ticket + lifecycle, column by column

| Column | Type | What it stores | Kid explanation |
|---|---|---|---|
| `id` | `VARCHAR(64) PRIMARY KEY` | Invoice ID (`inv_...`). | "The invoice's name." |
| `order_id` | `VARCHAR(128) NOT NULL` | Which order this invoice is for. | "Which customer order." |
| `status` | `VARCHAR(32) NOT NULL` | `UPLOAD_REQUESTED`, `PROCESSED`, `QUARANTINED`. | "Traffic light colour." |
| `idempotency_key` | `VARCHAR(128) NOT NULL` | Receipt number. | "The receipt number." |
| `request_hash` | `VARCHAR(64) NOT NULL` | SHA-256 of the upload request body. | "Fingerprint of the request." |
| `correlation_id` | `VARCHAR(128) NOT NULL` | The `X-Correlation-Id` from upload request. | "The request's tag." |
| `file_name` | `VARCHAR(255) NOT NULL` | Declared file name (`invoice.pdf`). | "The file's name." |
| `content_type` | `VARCHAR(128) NOT NULL` | Declared MIME type (`application/pdf`). | "The file's type." |
| `expected_size_bytes` | `BIGINT NOT NULL CHECK > 0` | Declared size. | "How big you said the file is." |
| `expected_sha256` | `CHAR(64) NOT NULL` | Declared SHA-256 hex. | "The fingerprint you said." |
| `object_key` | `VARCHAR(512) NOT NULL` | Storage key (starts `uploads/`; changes to `quarantine/` if quarantined). | "Where in the storage room the parcel lives." |
| `upload_expires_at` | `TIMESTAMPTZ NOT NULL` | When the presigned URL expires. | "When the drop-box ticket expires." |
| `uploaded_at` | `TIMESTAMPTZ NULL` | When `complete` ran (success OR quarantine). | "When the clerk inspected the parcel." |
| `processed_at` | `TIMESTAMPTZ NULL` | When the parcel was accepted (only for PROCESSED). | "When the parcel got a green checkmark." |
| `failure_reason` | `VARCHAR(64)` | Quarantine reason (e.g., `MAGIC_BYTES_MISMATCH`). Null if not quarantined. | "Why the parcel was quarantined (empty if not)." |
| `created_at` | `TIMESTAMPTZ NOT NULL` | When the ticket was handed out. | "When the ticket was issued." |
| `updated_at` | `TIMESTAMPTZ NOT NULL` | When last changed. | "When last touched." |
| `version` | `BIGINT NOT NULL DEFAULT 0` | Optimistic lock counter. | "Version counter." |

### 🧒 The three `CONSTRAINT` checks

| Constraint | What it enforces | Kid explanation |
|---|---|---|
| `uq_invoices_order_idem UNIQUE (order_id, idempotency_key)` | One invoice per **(order, receipt number)**. | "Same order + same receipt = same invoice. **No duplicate tickets.**" |
| `ck_invoices_status CHECK (status IN (...))` | Status must be one of the three. | "The traffic light only has three colours." |
| `ck_invoices_sha256 CHECK (expected_sha256 ~ '^[a-f0-9]{64}$')` | SHA-256 must be **64 lowercase hex chars**. | "The fingerprint must look like 64 hex digits — no spaces, no uppercase." |

### 🧒 Table 2: `documents` — validated document metadata

| Column | Type | What it stores | Kid explanation |
|---|---|---|---|
| `id` | `VARCHAR(64) PRIMARY KEY` | Document ID (`doc_...`). | "The document's name." |
| `invoice_id` | `VARCHAR(64) NOT NULL UNIQUE REFERENCES invoices(id) ON DELETE CASCADE` | Which invoice. **UNIQUE** — one document per invoice. | "Which invoice this document belongs to. **Only one document per invoice.**" |
| `object_key` | `VARCHAR(512) NOT NULL` | Storage key (unchanged `uploads/...` for PROCESSED). | "Where the bytes live." |
| `file_name` | `VARCHAR(255) NOT NULL` | Original file name. | "The file's name." |
| `content_type` | `VARCHAR(128) NOT NULL` | MIME type. | "The file's type." |
| `actual_size_bytes` | `BIGINT NOT NULL CHECK > 0` | **Actual** size (verified!). | "How big the file **really** is." |
| `actual_sha256` | `CHAR(64) NOT NULL` | **Actual** SHA-256 (verified!). | "The **real** fingerprint." |
| `created_at` | `TIMESTAMPTZ NOT NULL` | When the document was accepted. | "When the parcel was placed on the shelf." |

### 🧒 Table 3: `outbox` — the carbon-copy out-tray

Same 10-column shape as prior guides (order, inventory, payment). `id`, `event_id`, `event_type`, `aggregate_id`, `payload` (JSONB), `headers` (JSONB), `created_at`, `published_at` (NULL = still in tray), `attempts`, `last_error`.

### 🧒 The four indexes

| Index | Purpose | Kid explanation |
|---|---|---|
| `idx_invoices_order_id` | Fast lookup by order. | "Fast 'show me invoices for this order.'" |
| `idx_invoices_status` | Fast lookup by status. | "Fast 'show me all QUARANTINED invoices.'" |
| `idx_invoices_created_at` | Fast lookup by creation time. | "Fast 'show me recent invoices.'" |
| `idx_outbox_unpublished` | Partial index for unpublished outbox rows. | "Fast 'show me notes still in the out-tray.'" |

 **🧠 Forever memory hook:** *"3 tables: invoices (18 cols), documents (8 cols), outbox (10 cols). 4 checks: reserved? no — unique key, status whitelist, sha256 format, size > 0. 4 indexes: by order, by status, by created_at, unpublished outbox."*

 **🎯 Why `ON DELETE CASCADE` on `documents.invoice_id`?** Because if an invoice is deleted (admin cleanup, tests), its document metadata goes with it. **No orphan rows.** The UNIQUE constraint on `invoice_id` ensures **only one document per invoice** — you can't accidentally insert two.

 **🎯 Why `expected_size_bytes > 0` and `actual_size_bytes > 0`?** Because **a zero-byte file is useless** — it has no content, no magic bytes, no meaning. **Reject at the DB layer** (defense in depth).

 **🎯 Why `ck_invoices_sha256` with lowercase-only regex?** Because **SHA-256 hex is case-insensitive, but we normalize to lowercase** in the service (`request.sha256().trim().toLowerCase()`). The DB constraint **enforces** lowercase, so future code can't accidentally store uppercase. **One convention, enforced twice.**

---

# 4. Main Java Source Files

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/InvoiceServiceApplication.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/InvoiceServiceApplication.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/InvoiceServiceApplication.java`

```java
package com.example.ecommerce.invoice;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.context.ConfigurableApplicationContext;

@SpringBootApplication
public class InvoiceServiceApplication {
    private static ConfigurableApplicationContext applicationContext;

    public static void main(String[] args) {
        applicationContext = SpringApplication.run(InvoiceServiceApplication.class, args);
        if (applicationContext == null) {
            throw new IllegalStateException("Application context was not created");
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The office's front door — identical to all prior services' main classes with just the class name and package changed."**

### 🧒 Line-by-line explanation

Same as guide 04. The **only** changes: class is `InvoiceServiceApplication`, package is `...invoice`.

 **🧠 Forever memory hook:** *"Front door = `@SpringBootApplication` + `SpringApplication.run(...)`."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/DownloadUrlResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/DownloadUrlResponse.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/DownloadUrlResponse.java`

```java
package com.example.ecommerce.invoice.api;

import java.time.Instant;

public record DownloadUrlResponse(String invoiceId, String downloadUrl, Instant expiresAt) {
}
```

### 🧒 What is this file? (Analogy)

 **"The download ticket envelope — 3 fields."**

 When the client asks for `download-url`, this is what comes back:
 - `invoiceId` — which invoice.
 - `downloadUrl` — the presigned GET URL (the "pickup ticket").
 - `expiresAt` — when the ticket stops working (10 minutes).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public record DownloadUrlResponse(...)` | 3 fields. | "The download ticket envelope." |
| `String invoiceId` | Which invoice. | "Which invoice." |
| `String downloadUrl` | Presigned GET URL. | "The pickup ticket." |
| `Instant expiresAt` | Ticket expiry. | "When the pickup ticket stops working." |

 **🧠 Forever memory hook:** *"DownloadUrlResponse = 3 fields: invoiceId, downloadUrl, expiresAt."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceController.java`

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.service.InvoiceService;
import com.example.ecommerce.invoice.service.UploadRequestResult;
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
@RequestMapping("/v1/invoices")
public class InvoiceController {
    private final InvoiceService invoiceService;

    public InvoiceController(InvoiceService invoiceService) {
        this.invoiceService = invoiceService;
    }

    @PostMapping("/upload-requests")
    @ResponseStatus(HttpStatus.CREATED)
    public UploadRequestResponse createUploadRequest(
            @RequestHeader("Idempotency-Key") String idempotencyKey,
            @Valid @RequestBody UploadRequest request) {
        UploadRequestResult result = invoiceService.createUploadRequest(idempotencyKey, request);
        return UploadRequestResponse.from(result.invoice(), result.uploadUrl());
    }

    @PostMapping("/{invoiceId}/complete")
    public InvoiceResponse complete(
            @PathVariable("invoiceId") String invoiceId,
            @RequestHeader("Idempotency-Key") String idempotencyKey) {
        Invoice invoice = invoiceService.complete(invoiceId, idempotencyKey);
        return InvoiceResponse.from(invoice);
    }

    @GetMapping("/{invoiceId}")
    public InvoiceResponse getInvoice(@PathVariable("invoiceId") String invoiceId) {
        return InvoiceResponse.from(invoiceService.getInvoice(invoiceId));
    }

    @GetMapping("/{invoiceId}/download-url")
    public DownloadUrlResponse getDownloadUrl(@PathVariable("invoiceId") String invoiceId) {
        return invoiceService.createDownloadUrl(invoiceId);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The office counter with four doors."**

 - **Door 1 — `POST /v1/invoices/upload-requests`** — *"I want a drop-box ticket."* Needs `Idempotency-Key` header, JSON body. Returns **201 CREATED** with `UploadRequestResponse` (including `uploadUrl`).
 - **Door 2 — `POST /v1/invoices/{invoiceId}/complete`** — *"I dropped the parcel, please inspect."* Needs `Idempotency-Key` header, **no body**. Returns 200 with `InvoiceResponse` (either `PROCESSED` or `QUARANTINED`).
 - **Door 3 — `GET /v1/invoices/{invoiceId}`** — *"Show me the invoice."* Returns 200 with `InvoiceResponse`.
 - **Door 4 — `GET /v1/invoices/{invoiceId}/download-url`** — *"Give me a pickup ticket."* Returns 200 with `DownloadUrlResponse` (only if `PROCESSED`).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@RestController` | "Return JSON." | "I'm a JSON counter." |
| `@RequestMapping("/v1/invoices")` | Base path. | "My address starts at `/v1/invoices`." |
| `private final InvoiceService invoiceService;` | Dependency. | "I need the office manager." |
| `public InvoiceController(InvoiceService invoiceService)` | Constructor injection. | "Spring, please give me an office manager." |
| `@PostMapping("/upload-requests")` | Handle POST to `/v1/invoices/upload-requests`. | "Hand out a drop-box ticket." |
| `@ResponseStatus(HttpStatus.CREATED)` | Return 201. | "Say 'created.'" |
| `@RequestHeader("Idempotency-Key") String idempotencyKey` | Read the receipt number. | "Read the receipt number from the header." |
| `@Valid @RequestBody UploadRequest request` | Parse + validate body. | "Read and validate the form." |
| `UploadRequestResult result = invoiceService.createUploadRequest(...)` | Delegate. | "Ask the office manager for a ticket." |
| `return UploadRequestResponse.from(result.invoice(), result.uploadUrl())` | Convert to response. | "Wrap the ticket in an envelope." |
| `@PostMapping("/{invoiceId}/complete")` | Handle POST to `/v1/invoices/X/complete`. | "Inspect the parcel." |
| `@PathVariable("invoiceId") String invoiceId` | Extract `X` from path. | "Grab the invoice name." |
| `@RequestHeader("Idempotency-Key") String idempotencyKey` | Read the receipt number. | "Read the receipt number." |
| `invoiceService.complete(invoiceId, idempotencyKey)` | Delegate. | "Ask the office manager to inspect." |
| `@GetMapping("/{invoiceId}")` | Handle GET. | "Show me the invoice." |
| `@GetMapping("/{invoiceId}/download-url")` | Handle GET. | "Give me a pickup ticket." |
| `invoiceService.createDownloadUrl(invoiceId)` | Delegate. | "Ask the office manager for a pickup ticket." |

 **🧠 Forever memory hook:** *"Controller = translate HTTP ↔ Java. Four doors: upload-requests, complete, get, download-url. **Never put business logic in the controller.**"*

 **🎯 Why no body on `complete`?** Because **everything needed is already in the invoice** (the `expectedSizeBytes`, `expectedSha256`, `objectKey`). The `complete` call is just a **trigger**. The `Idempotency-Key` is required — but note: the service doesn't actually use it for dedup (the invoice terminal state is the dedup mechanism). **The header is required for API contract consistency**, even if not used. **Honest: it's a convention, not a functional dedup here.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceResponse.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/InvoiceResponse.java`

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;

import java.time.Instant;

public record InvoiceResponse(
        String invoiceId,
        String orderId,
        String status,
        String fileName,
        String contentType,
        long sizeBytes,
        String sha256,
        String objectKey,
        Instant uploadExpiresAt,
        Instant uploadedAt,
        Instant processedAt,
        String failureReason,
        String correlationId,
        Instant createdAt,
        Instant updatedAt,
        long version) {

    public static InvoiceResponse from(Invoice invoice) {
        return new InvoiceResponse(
                invoice.id(),
                invoice.orderId(),
                invoice.status().name(),
                invoice.fileName(),
                invoice.contentType(),
                invoice.expectedSizeBytes(),
                invoice.expectedSha256(),
                invoice.objectKey(),
                invoice.uploadExpiresAt(),
                invoice.uploadedAt(),
                invoice.processedAt(),
                invoice.failureReason(),
                invoice.correlationId(),
                invoice.createdAt(),
                invoice.updatedAt(),
                invoice.version());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The invoice response envelope — 16 fields."**

 When you fetch an invoice (`GET /v1/invoices/{id}`) or complete one, this is what comes back. All the metadata: IDs, status, file info, timestamps, failure reason, correlation ID, version.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public record InvoiceResponse(...)` | 16 fields. | "The full invoice, as the client sees it." |
| `String invoiceId` | Invoice ID. | "Invoice's name." |
| `String orderId` | Which order. | "Which order." |
| `String status` | Traffic light colour. | "UPLOAD_REQUESTED / PROCESSED / QUARANTINED." |
| `String fileName` | Original file name. | "File's name." |
| `String contentType` | MIME type. | "File's type." |
| `long sizeBytes` | Expected size. | "How big the file should be." |
| `String sha256` | Expected SHA-256. | "Expected fingerprint." |
| `String objectKey` | Storage key (may be `quarantine/...`). | "Where in storage." |
| `Instant uploadExpiresAt` | When the upload URL expires. | "When the ticket expires." |
| `Instant uploadedAt` | When complete ran. | "When the clerk inspected." |
| `Instant processedAt` | When accepted. | "When green checkmark." |
| `String failureReason` | Quarantine reason. | "Why quarantined." |
| `String correlationId` | Request tag. | "The request's tag." |
| `Instant createdAt` | When created. | "When created." |
| `Instant updatedAt` | When last updated. | "When last touched." |
| `long version` | Optimistic lock. | "Version counter." |
| `invoice.status().name()` | Enum → string. | "Traffic light colour as text." |

 **🧠 Forever memory hook:** *"InvoiceResponse = 16 fields. 5 IDs (invoiceId, orderId, correlationId, objectKey, sha256) + 2 statuses + 4 timestamps + 3 file fields + 2 version/processedAt."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/ProblemDetailsExceptionHandler.java`

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.IdempotencyConflictException;
import com.example.ecommerce.invoice.domain.InvoiceNotFoundException;
import com.example.ecommerce.invoice.domain.InvoiceNotReadyException;
import com.example.ecommerce.invoice.domain.InvoiceUploadNotReadyException;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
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
    @ExceptionHandler(InvoiceNotFoundException.class)
    ProblemDetail handleNotFound(InvoiceNotFoundException ex, HttpServletRequest request) {
        return problem(HttpStatus.NOT_FOUND, "Invoice not found", "INVOICE_NOT_FOUND",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvoiceUploadNotReadyException.class)
    ProblemDetail handleUploadNotReady(InvoiceUploadNotReadyException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Upload not found", "INVOICE_UPLOAD_NOT_READY",
                ex.getMessage(), request);
    }

    @ExceptionHandler(InvoiceNotReadyException.class)
    ProblemDetail handleNotReady(InvoiceNotReadyException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Invoice not ready", "INVOICE_NOT_READY",
                ex.getMessage(), request);
    }

    @ExceptionHandler(IdempotencyConflictException.class)
    ProblemDetail handleIdempotencyConflict(IdempotencyConflictException ex, HttpServletRequest request) {
        return problem(HttpStatus.CONFLICT, "Idempotency conflict", "IDEMPOTENCY_KEY_REUSED",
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

 **"The polite error slip writer — same shape as prior guides, plus two new 'not ready' codes and one new 'upload not ready' code."**

 Handles **8 exception types**:

 | Exception | HTTP status | Error code |
 |---|---|---|
 | `InvoiceNotFoundException` | 404 | `INVOICE_NOT_FOUND` |
 | `InvoiceUploadNotReadyException` | 409 | `INVOICE_UPLOAD_NOT_READY` |
 | `InvoiceNotReadyException` | 409 | `INVOICE_NOT_READY` |
 | `IdempotencyConflictException` | 409 | `IDEMPOTENCY_KEY_REUSED` |
 | `MethodArgumentNotValidException` | 400 | `VALIDATION_ERROR` (with `errors[]`) |
 | `MissingRequestHeaderException` | 400 | `MISSING_HEADER` |
 | `HttpMessageNotReadableException` | 400 | `INVALID_REQUEST_BODY` |
 | `IllegalArgumentException` | 400 | `INVALID_REQUEST` |

 **Every slip has the same shape:** `title`, `detail`, `instance`, `code`, `correlationId`.

### 🧒 Line-by-line explanation

Same shape as guide 04's handler. **Differences:**

| New/Changed | What it means | Kid explanation |
|---|---|---|
| `InvoiceUploadNotReadyException` → `INVOICE_UPLOAD_NOT_READY` (409) | No object in storage yet. | "You called `/complete` but there's no parcel in the drop-box." |
| `InvoiceNotReadyException` → `INVOICE_NOT_READY` (409) | Invoice not PROCESSED. | "You asked for a download ticket, but the invoice is not PROCESSED (still UPLOAD_REQUESTED or QUARANTINED)." |

 **🧠 Forever memory hook:** *"8 handlers: 1 not-found, 3 conflicts (upload-not-ready, not-ready, idempotency), 4 bad-input."* **Two new conflict codes** (the two "not ready" ones) compared to payment-service.

 **🎯 Why two separate "not ready" codes?** Because **`INVOICE_UPLOAD_NOT_READY`** means *"no object exists in storage yet"* (the client hasn't uploaded), and **`INVOICE_NOT_READY`** means *"the invoice exists but its status isn't PROCESSED"* (maybe quarantined, maybe never completed). **Different root causes, different client actions** — retry upload vs. wait for completion vs. investigate quarantine.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequest.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequest.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequest.java`

```java
package com.example.ecommerce.invoice.api;

import jakarta.validation.constraints.Max;
import jakarta.validation.constraints.Min;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;

public record UploadRequest(
        @NotBlank @Size(max = 128) String orderId,
        @NotBlank @Pattern(regexp = "^[A-Za-z0-9._-]{1,128}$") String fileName,
        @NotBlank @Size(max = 128) String contentType,
        @NotNull @Min(1) @Max(1_000_000_000L) Long sizeBytes,
        @NotBlank @Pattern(regexp = "^[a-f0-9]{64}$") String sha256) {
}
```

### 🧒 What is this file? (Analogy)

 **"The upload-request form — five fields, each with a rule."**

 | Field | Rule | Kid explanation |
 |---|---|---|
 | `orderId` | not blank, max 128 | "Which order — not empty." |
 | `fileName` | not blank, `^[A-Za-z0-9._-]{1,128}$` | "File name — **safe characters only** (letters, digits, dot, underscore, dash). **No slashes!** Prevents path traversal." |
 | `contentType` | not blank, max 128 | "MIME type." |
 | `sizeBytes` | not null, 1..1,000,000,000 | "Size — 1 byte to ~1 GB." |
 | `sha256` | not blank, `^[a-f0-9]{64}$` | "SHA-256 fingerprint — **64 lowercase hex chars**." |

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@NotBlank @Size(max = 128) String orderId` | Order ID. | "Which order." |
| `@NotBlank @Pattern(regexp = "^[A-Za-z0-9._-]{1,128}$") String fileName` | Safe file name. | "**No `/` or `\`** — safe file name only." |
| `@NotBlank @Size(max = 128) String contentType` | MIME type. | "File type." |
| `@NotNull @Min(1) @Max(1_000_000_000L) Long sizeBytes` | Size 1..1GB. | "How big — at least 1 byte, at most ~1 GB." |
| `@NotBlank @Pattern(regexp = "^[a-f0-9]{64}$") String sha256` | 64 hex chars. | "Fingerprint — exactly 64 lowercase hex digits." |

 **🧠 Forever memory hook:** *"Upload = 5 fields: orderId, fileName, contentType, sizeBytes, sha256. **Two regex rules:** fileName safe-characters, sha256 lowercase-hex."*

 **🎯 Why `^[A-Za-z0-9._-]{1,128}$` for `fileName`?** Because **the file name goes into the object key** (`uploads/<invoiceId>/<fileName>`). If it contained `/` or `..`, the object key could traverse out of the intended folder — **a path traversal attack**. **The regex allows only safe characters.** Also: no spaces, no special chars. **Belt and suspenders** — the object key is built from this safe name.

 **🎯 Why `^[a-f0-9]{64}$` for `sha256`?** Because **SHA-256 hex is always 64 lowercase hex chars**. The regex rejects uppercase, whitespace, and wrong length. **The DB CHECK constraint enforces the same thing** — **defense in depth**: validation at the API, and again at the DB.

 **🎯 Why `@Min(1)` and `@Max(1_000_000_000L)`?** Because **a zero-byte file is useless** (no magic bytes, no content), and **files over 1 GB are unreasonable** for invoices. The application's `max-size-bytes` config (10 MiB default) **further** restricts — this is the **absolute ceiling**, the config value is the **operational limit**.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequestResponse.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequestResponse.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/api/UploadRequestResponse.java`

```java
package com.example.ecommerce.invoice.api;

import com.example.ecommerce.invoice.domain.Invoice;

import java.time.Instant;

public record UploadRequestResponse(
        String invoiceId,
        String orderId,
        String status,
        String objectKey,
        String uploadUrl,
        String contentType,
        long sizeBytes,
        String sha256,
        Instant expiresAt,
        Instant createdAt) {

    public static UploadRequestResponse from(Invoice invoice, String uploadUrl) {
        return new UploadRequestResponse(
                invoice.id(),
                invoice.orderId(),
                invoice.status().name(),
                invoice.objectKey(),
                uploadUrl,
                invoice.contentType(),
                invoice.expectedSizeBytes(),
                invoice.expectedSha256(),
                invoice.uploadExpiresAt(),
                invoice.createdAt());
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The drop-box ticket envelope — 10 fields."**

 When you `POST /v1/invoices/upload-requests`, this is what comes back. **The key field is `uploadUrl`** — the presigned PUT URL you'll use to upload the file bytes directly to storage.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `String invoiceId` | Invoice ID. | "Invoice's name." |
| `String orderId` | Which order. | "Which order." |
| `String status` | `UPLOAD_REQUESTED`. | "Traffic light colour — starts UPLOAD_REQUESTED." |
| `String objectKey` | Storage key (e.g., `uploads/inv_.../invoice.pdf`). | "Where in storage the parcel will live." |
| `String uploadUrl` | **Presigned PUT URL.** | "**The drop-box ticket** — PUT your bytes here." |
| `String contentType` | MIME type. | "File's type." |
| `long sizeBytes` | Expected size. | "How big the file should be." |
| `String sha256` | Expected SHA-256. | "Expected fingerprint." |
| `Instant expiresAt` | When upload URL expires. | "When the ticket expires." |
| `Instant createdAt` | When created. | "When the ticket was issued." |
| `UploadRequestResponse.from(invoice, uploadUrl)` | Static factory. | "Build a response from an invoice + uploadUrl." |

 **🧠 Forever memory hook:** *"UploadRequestResponse = 10 fields. **The `uploadUrl` is the whole point** — everything else is context."*

 **🎯 Why is `uploadUrl` NOT stored in the DB?** Because **presigned URLs are ephemeral** — they expire in 10 minutes. **Storing an expiring URL in the DB is useless.** Instead, we **re-sign** the URL on every response (see `InvoiceService.createUploadRequest` — it calls `storage.createUploadUrl(...)` on both create and replay). **The invoice record stores the `objectKey` + `uploadExpiresAt`; the URL itself is generated fresh each time.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ClockConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ClockConfig.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ClockConfig.java`

```java
package com.example.ecommerce.invoice.config;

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

 **"The office's clock — identical to all prior services."**

 A `Clock` bean returning UTC time. Used for `createdAt`, `updatedAt`, `uploadExpiresAt`, `processedAt`.

 **🧠 Forever memory hook:** *"Clock is a bean, not a static call."* UTC everywhere.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/InvoiceStorageProperties.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/InvoiceStorageProperties.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/InvoiceStorageProperties.java`

```java
package com.example.ecommerce.invoice.config;

import org.springframework.boot.context.properties.ConfigurationProperties;

import java.time.Duration;
import java.util.ArrayList;
import java.util.List;

@ConfigurationProperties(prefix = "ecommerce.invoices.storage")
public class InvoiceStorageProperties {
    private String endpoint;
    private String region;
    private String accessKey;
    private String secretKey;
    private String bucket;
    private Duration presignTtl = Duration.ofMinutes(10);
    private long maxSizeBytes = 10L * 1024L * 1024L;
    private List<String> allowedContentTypes = new ArrayList<>(List.of("application/pdf", "image/png", "image/jpeg"));

    public String getEndpoint() {
        return endpoint;
    }

    public void setEndpoint(String endpoint) {
        this.endpoint = endpoint;
    }

    public String getRegion() {
        return region;
    }

    public void setRegion(String region) {
        this.region = region;
    }

    public String getAccessKey() {
        return accessKey;
    }

    public void setAccessKey(String accessKey) {
        this.accessKey = accessKey;
    }

    public String getSecretKey() {
        return secretKey;
    }

    public void setSecretKey(String secretKey) {
        this.secretKey = secretKey;
    }

    public String getBucket() {
        return bucket;
    }

    public void setBucket(String bucket) {
        this.bucket = bucket;
    }

    public Duration getPresignTtl() {
        return presignTtl;
    }

    public void setPresignTtl(Duration presignTtl) {
        this.presignTtl = presignTtl;
    }

    public long getMaxSizeBytes() {
        return maxSizeBytes;
    }

    public void setMaxSizeBytes(long maxSizeBytes) {
        this.maxSizeBytes = maxSizeBytes;
    }

    public List<String> getAllowedContentTypes() {
        return allowedContentTypes;
    }

    public void setAllowedContentTypes(List<String> allowedContentTypes) {
        this.allowedContentTypes = allowedContentTypes;
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The storage settings box — a typed Java class that reads the `ecommerce.invoices.storage` section of `application.yml`."**

 Spring Boot's `@ConfigurationProperties` binds the YAML config to this Java object **automatically**. The `prefix = "ecommerce.invoices.storage"` tells Spring: "read the YAML values under `ecommerce.invoices.storage` and map them to these fields." **Type-safe config** — no string parsing, no `@Value` annotations repeated everywhere.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@ConfigurationProperties(prefix = "ecommerce.invoices.storage")` | "Map YAML under this prefix to this class." | "Read the storage settings from the YAML." |
| `private String endpoint;` + getter/setter | The endpoint URL. | "Storage URL." |
| `private String region;` + getter/setter | AWS region. | "Which region." |
| `private String accessKey;` + getter/setter | Access key. | "Storage username." |
| `private String secretKey;` + getter/setter | Secret key. | "Storage password." |
| `private String bucket;` + getter/setter | Bucket name. | "Which bucket." |
| `private Duration presignTtl = Duration.ofMinutes(10);` + getter/setter | Presigned URL TTL, default 10 min. | "How long the ticket lasts." |
| `private long maxSizeBytes = 10L * 1024L * 1024L;` + getter/setter | Max size, default 10 MiB. | "How big a file can be." |
| `private List<String> allowedContentTypes = new ArrayList<>(List.of("application/pdf", "image/png", "image/jpeg"));` + getter/setter | Allowed types, default PDF/PNG/JPEG. | "Which file types allowed." |

 **🧠 Forever memory hook:** *"8 fields, 8 getter/setter pairs, one prefix: `ecommerce.invoices.storage`."*

 **🎯 Why `@ConfigurationProperties` and not 8 `@Value` annotations?** Because **8 `@Value` annotations would be 8 lines of string-based config** — hard to read, no type safety, no IDE autocomplete. **One `@ConfigurationProperties` class** gives you: (1) type safety (Spring converts YAML strings to `Duration`, `long`, `List<String>` automatically), (2) IDE autocomplete in `application.yml`, (3) easy testing (construct with defaults). **This is the modern Spring Boot pattern.**

 **🎯 Why defaults on `presignTtl`, `maxSizeBytes`, `allowedContentTypes`?** Because **if the YAML is missing a value, the defaults kick in**. So the service **works out of the box** with local defaults. **Only `endpoint`, `region`, `accessKey`, `secretKey`, `bucket` have no defaults** — because they **must** be provided (no sensible default for "where is your storage"). If they're missing, the service fails fast at startup.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/config/ObjectStorageConfig.java`

```java
package com.example.ecommerce.invoice.config;

import org.springframework.boot.context.properties.EnableConfigurationProperties;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import software.amazon.awssdk.auth.credentials.AwsBasicCredentials;
import software.amazon.awssdk.auth.credentials.StaticCredentialsProvider;
import software.amazon.awssdk.regions.Region;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.S3Configuration;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;

import java.net.URI;

@Configuration
@EnableConfigurationProperties(InvoiceStorageProperties.class)
public class ObjectStorageConfig {
    @Bean
    S3Client s3Client(InvoiceStorageProperties properties) {
        return S3Client.builder()
                .endpointOverride(URI.create(properties.getEndpoint()))
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(credentials(properties))
                .serviceConfiguration(S3Configuration.builder().pathStyleAccessEnabled(true).build())
                .build();
    }

    @Bean
    S3Presigner s3Presigner(InvoiceStorageProperties properties) {
        return S3Presigner.builder()
                .endpointOverride(URI.create(properties.getEndpoint()))
                .region(Region.of(properties.getRegion()))
                .credentialsProvider(credentials(properties))
                .serviceConfiguration(S3Configuration.builder().pathStyleAccessEnabled(true).build())
                .build();
    }

    private static StaticCredentialsProvider credentials(InvoiceStorageProperties properties) {
        return StaticCredentialsProvider.create(
                AwsBasicCredentials.create(properties.getAccessKey(), properties.getSecretKey()));
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The AWS SDK wiring — creates two beans: `S3Client` (for HEAD/GET/PUT/COPY/DELETE) and `S3Presigner` (for signing presigned URLs)."**

 - **`S3Client`** — the **doer** — makes actual API calls (head bucket, get object, copy object, delete object).
 - **`S3Presigner`** — the **signer** — creates temporary URLs without making API calls. **This is what makes presigned URLs possible.**

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Configuration` | "This class provides beans." | "This file builds things the office needs." |
| `@EnableConfigurationProperties(InvoiceStorageProperties.class)` | "Enable the storage properties class." | "Turn on the storage settings box." |
| `@Bean S3Client s3Client(InvoiceStorageProperties properties)` | Create an S3Client bean. | "Give the office an S3 doer." |
| `.endpointOverride(URI.create(properties.getEndpoint()))` | Point to MinIO instead of AWS. | "Tell the SDK: use MinIO at this URL, not real AWS." |
| `.region(Region.of(properties.getRegion()))` | Set the region. | "Tell the SDK: use this region (MinIO ignores it)." |
| `.credentialsProvider(credentials(properties))` | Set credentials. | "Tell the SDK: use these credentials." |
| `.serviceConfiguration(S3Configuration.builder().pathStyleAccessEnabled(true).build())` | **Path-style access.** | "**Critical for MinIO:** use `http://endpoint/bucket/key` (path-style), not `http://bucket.endpoint/key` (virtual-host-style). MinIO needs path-style." |
| `.build()` | Build the client. | "Create the doer." |
| `@Bean S3Presigner s3Presigner(...)` | Same but for the presigner. | "Give the office a URL signer." |
| `private static StaticCredentialsProvider credentials(...)` | Helper to build credentials. | "Turn access-key + secret-key into an AWS credentials object." |
| `AwsBasicCredentials.create(...)` | Create basic credentials. | "Make an 'access key + secret key' credentials object." |
| `StaticCredentialsProvider.create(...)` | Wrap in a provider. | "Wrap it in the 'credentials provider' interface." |

 **🧠 Forever memory hook:** *"Two beans: S3Client (doer), S3Presigner (signer). Both use path-style access, both use the same credentials provider."*

 **🎯 Why `pathStyleAccessEnabled(true)`?** Because **MinIO doesn't support virtual-host-style URLs by default**. In real AWS S3, you can use `https://mybucket.s3.amazonaws.com/key` (virtual-host style — the bucket name is in the host). In MinIO, you must use `http://endpoint/mybucket/key` (path-style — the bucket name is in the path). **Both styles exist; MinIO needs path-style.** The `S3Configuration.builder().pathStyleAccessEnabled(true)` tells the SDK "always use path-style." **For real AWS, you'd set this to `false`** — but the code is written for local MinIO proof. **A future change to real AWS S3 would need this flag flipped** (that's why it's a config-driven decision, not a hidden default).

 **🎯 Why `endpointOverride`?** Because **by default, the AWS SDK v2 talks to `https://s3.amazonaws.com`** (real AWS). We're pointing it at **`http://127.0.0.1:19000`** (local MinIO). The `endpointOverride` says "use this URL instead of the default AWS endpoint." **Without this, the SDK would try to talk to real AWS and fail with 403 Forbidden.** For real AWS deployment, you'd **omit** `endpointOverride`.

 **🎯 Why two beans and not one?** Because **`S3Client` and `S3Presigner` are different AWS SDK classes** — one does API calls, the other signs URLs. **They share configuration** (endpoint, region, credentials) but they're **separate builders**. **This is deliberate in the AWS SDK** — the presigner is optimized for signing (no network calls), the client for API calls. **Keep them separate.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Document.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Document.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Document.java`

```java
package com.example.ecommerce.invoice.domain;

import java.time.Instant;

public record Document(
        String id,
        String invoiceId,
        String objectKey,
        String fileName,
        String contentType,
        long actualSizeBytes,
        String actualSha256,
        Instant createdAt) {
}
```

### 🧒 What is this file? (Analogy)

 **"The validated document — the metadata record that goes on the records shelf."**

 **8 fields** matching the `documents` table: `id`, `invoiceId`, `objectKey`, `fileName`, `contentType`, `actualSizeBytes`, `actualSha256`, `createdAt`. **No bytes** — just metadata.

 **🧠 Forever memory hook:** *"Document = 8 fields, all metadata. **No bytes.**"*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/IdempotencyConflictException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/IdempotencyConflictException.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/IdempotencyConflictException.java`

```java
package com.example.ecommerce.invoice.domain;

public class IdempotencyConflictException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public IdempotencyConflictException(String message) {
        super(message);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'same receipt number, different request' exception."**

 Thrown when the **same `Idempotency-Key`** is used twice with **different upload request bodies**. → `409 IDEMPOTENCY_KEY_REUSED`.

 **🧠 Forever memory hook:** *"Same key, different body = 409 with `IDEMPOTENCY_KEY_REUSED`."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Invoice.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Invoice.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/Invoice.java`

```java
package com.example.ecommerce.invoice.domain;

import java.time.Instant;

public record Invoice(
        String id,
        String orderId,
        InvoiceStatus status,
        String idempotencyKey,
        String requestHash,
        String correlationId,
        String fileName,
        String contentType,
        long expectedSizeBytes,
        String expectedSha256,
        String objectKey,
        Instant uploadExpiresAt,
        Instant uploadedAt,
        Instant processedAt,
        String failureReason,
        Instant createdAt,
        Instant updatedAt,
        long version) {
}
```

### 🧒 What is this file? (Analogy)

 **"The invoice — the office's main data type."**

 **18 fields**: id, orderId, status (traffic light), idempotencyKey, requestHash, correlationId, fileName, contentType, expectedSizeBytes, expectedSha256, objectKey, uploadExpiresAt, uploadedAt, processedAt, failureReason, createdAt, updatedAt, version. **Matches the `invoices` table 1:1.**

 **🧠 Forever memory hook:** *"Invoice = 18 fields. 5 IDs (id, orderId, idempotencyKey, correlationId, objectKey) + 2 file metadata (fileName, contentType) + 3 expected (size, sha, expiry) + 2 status timestamps (uploadedAt, processedAt) + 1 failure (failureReason) + 2 audit (createdAt, updatedAt) + version + status."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotFoundException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotFoundException.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotFoundException.java`

```java
package com.example.ecommerce.invoice.domain;

public class InvoiceNotFoundException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvoiceNotFoundException(String invoiceId) {
        super("Invoice not found: " + invoiceId);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'no such invoice' exception."** Thrown when `GET /v1/invoices/{id}` or `complete` looks up an invoice that doesn't exist. → `404 INVOICE_NOT_FOUND`.

 **🧠 Forever memory hook:** *"No invoice = 404 `INVOICE_NOT_FOUND`."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotReadyException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotReadyException.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceNotReadyException.java`

```java
package com.example.ecommerce.invoice.domain;

public class InvoiceNotReadyException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvoiceNotReadyException(String invoiceId, String status) {
        super("Invoice " + invoiceId + " is not ready for download; status=" + status);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'invoice not ready for download' exception."** Thrown when `download-url` is called but the invoice status is **not** `PROCESSED` (it's `UPLOAD_REQUESTED` or `QUARANTINED`). → `409 INVOICE_NOT_READY`. **The message includes the current status**, so the client knows why.

 **🧠 Forever memory hook:** *"Not PROCESSED → 409 `INVOICE_NOT_READY`. Message includes the status."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceStatus.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceStatus.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceStatus.java`

```java
package com.example.ecommerce.invoice.domain;

public enum InvoiceStatus {
    UPLOAD_REQUESTED,
    PROCESSED,
    QUARANTINED;

    public boolean isTerminal() {
        return this == PROCESSED || this == QUARANTINED;
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The invoice traffic light — 3 states, 2 terminal."**

 - 🟢 **UPLOAD_REQUESTED** — *"Ticket handed out, waiting for the parcel."* (Not terminal — can still become PROCESSED or QUARANTINED.)
 - 🎉 **PROCESSED** — *"Parcel checked and on the shelf."* (**Terminal** — nobody can change this.)
 - 🚪 **QUARANTINED** — *"Parcel was suspicious."* (**Terminal** — nobody can change this.)

 **`isTerminal()`** returns true for PROCESSED and QUARANTINED. **The `complete` method checks this** — if already terminal, returns current state (**idempotent**).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public enum InvoiceStatus` | Enum with 3 values. | "The traffic light has three colours." |
| `UPLOAD_REQUESTED, PROCESSED, QUARANTINED` | The 3 states. | "Three colours." |
| `public boolean isTerminal()` | Are we stuck? | "Am I a terminal state?" |
| `return this == PROCESSED \|\| this == QUARANTINED;` | True for both terminal states. | "Yes for PROCESSED and QUARANTINED." |

 **🧠 Forever memory hook:** *"3 states, 2 terminal. UPLOAD_REQUESTED is the only non-terminal. PROCESSED and QUARANTINED are stuck."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceUploadNotReadyException.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceUploadNotReadyException.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/domain/InvoiceUploadNotReadyException.java`

```java
package com.example.ecommerce.invoice.domain;

public class InvoiceUploadNotReadyException extends RuntimeException {
    private static final long serialVersionUID = 1L;

    public InvoiceUploadNotReadyException(String invoiceId) {
        super("Uploaded object not found for invoice: " + invoiceId);
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 'you haven't uploaded anything yet' exception."** Thrown when `complete` is called but **no object exists at the invoice's `objectKey`** in storage. → `409 INVOICE_UPLOAD_NOT_READY`. **Different from `InvoiceNotReadyException`** — this one is about the **object missing**, not the status.

 **🧠 Forever memory hook:** *"No object in storage = 409 `INVOICE_UPLOAD_NOT_READY`."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/InvoiceEventFactory.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/InvoiceEventFactory.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/InvoiceEventFactory.java`

```java
package com.example.ecommerce.invoice.outbox;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.time.Clock;
import java.time.Instant;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.UUID;

@Component
public class InvoiceEventFactory {
    private final ObjectMapper objectMapper;
    private final Clock clock;

    public InvoiceEventFactory(ObjectMapper objectMapper, Clock clock) {
        this.objectMapper = objectMapper;
        this.clock = clock;
    }

    public OutboxEvent uploadRequested(Invoice invoice) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("orderId", invoice.orderId());
        payload.put("objectKey", invoice.objectKey());
        payload.put("expiresAt", invoice.uploadExpiresAt().toString());
        payload.put("contentType", invoice.contentType());
        payload.put("sizeBytes", invoice.expectedSizeBytes());
        return build(invoice, "invoices.invoice.upload_requested.v1",
                "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value", payload);
    }

    public OutboxEvent processed(Invoice invoice, Document document) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("orderId", invoice.orderId());
        payload.put("documentId", document.id());
        payload.put("objectKey", document.objectKey());
        payload.put("status", invoice.status().name());
        payload.put("contentType", document.contentType());
        payload.put("sizeBytes", document.actualSizeBytes());
        payload.put("processedAt", invoice.processedAt().toString());
        return build(invoice, "invoices.invoice.processed.v1",
                "ecom.invoices.v1-invoices.invoice.processed.v1-value", payload);
    }

    public OutboxEvent failed(Invoice invoice) {
        Map<String, Object> payload = new LinkedHashMap<>();
        payload.put("invoiceId", invoice.id());
        payload.put("orderId", invoice.orderId());
        payload.put("reasonCode", invoice.failureReason());
        payload.put("quarantineReference", invoice.objectKey());
        payload.put("failedAt", invoice.uploadedAt().toString());
        return build(invoice, "invoices.invoice.failed.v1",
                "ecom.invoices.v1-invoices.invoice.failed.v1-value", payload);
    }

    private OutboxEvent build(Invoice invoice, String eventType, String schemaSubject,
                              Map<String, Object> payload) {
        UUID eventId = UUID.randomUUID();
        Instant now = clock.instant();
        Map<String, Object> envelope = new LinkedHashMap<>();
        envelope.put("eventId", eventId.toString());
        envelope.put("eventType", eventType);
        envelope.put("eventVersion", 1);
        envelope.put("occurredAt", now.toString());
        envelope.put("producer", "invoice-service");
        envelope.put("aggregateType", "Invoice");
        envelope.put("aggregateId", invoice.id());
        envelope.put("correlationId", invoice.correlationId());
        envelope.put("causationId", null);
        envelope.put("traceparent", null);
        envelope.put("schemaSubject", schemaSubject);
        envelope.put("payload", payload);
        try {
            String payloadJson = objectMapper.writeValueAsString(envelope);
            Map<String, String> headers = new LinkedHashMap<>();
            headers.put("eventType", eventType);
            headers.put("correlationId", invoice.correlationId());
            headers.put("schemaSubject", schemaSubject);
            String headersJson = objectMapper.writeValueAsString(headers);
            return new OutboxEvent(UUID.randomUUID(), eventId, eventType, invoice.id(),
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
 - **`uploadRequested(invoice)`** — builds the "ticket handed out" note: `invoices.invoice.upload_requested.v1`.
 - **`processed(invoice, document)`** — builds the "parcel accepted" note: `invoices.invoice.processed.v1`. **Includes `documentId`** (the new documents row's ID).
 - **`failed(invoice)`** — builds the "parcel quarantined" note: `invoices.invoice.failed.v1`. **Includes `reasonCode` + `quarantineReference`** (the new `quarantine/...` object key).

 **All three use the same 12-field envelope** (eventId, eventType, eventVersion, occurredAt, producer, aggregateType, aggregateId, correlationId, causationId, traceparent, schemaSubject, payload). **All three produce 3 headers** (eventType, correlationId, schemaSubject).

### 🧒 Key differences from payment-service's `PaymentEventFactory`

| Feature | Payment-service | Invoice-service |
|---|---|---|
| Events | payment.authorized, payment.captured, payment.failed, payment.refunded | invoice.upload_requested, invoice.processed, invoice.failed |
| `aggregateType` | `Payment` | `Invoice` |
| Extra fields | provider, providerReference | documentId, quarantineReference |

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Component` | Spring bean. | "The factory the office can borrow." |
| `ObjectMapper objectMapper` | JSON serializer (Jackson 3). | "The JSON writer." |
| `Clock clock` | UTC clock. | "The office's clock." |
| `public OutboxEvent uploadRequested(Invoice invoice)` | Build "upload requested" note. | "Make the 'ticket handed out' note." |
| `payload.put("invoiceId", ...)` etc. | Put 6 fields. | "invoiceId, orderId, objectKey, expiresAt, contentType, sizeBytes." |
| `build(invoice, "invoices.invoice.upload_requested.v1", "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value", payload)` | Wrap in envelope. | "Wrap with type + schema subject." |
| `public OutboxEvent processed(Invoice invoice, Document document)` | Build "processed" note. | "Make the 'parcel accepted' note." |
| `payload.put("documentId", document.id());` | **Document ID included.** | "Also include the new document's name." |
| `payload.put("processedAt", ...)` | When processed. | "When accepted." |
| `public OutboxEvent failed(Invoice invoice)` | Build "quarantined" note. | "Make the 'parcel suspicious' note." |
| `payload.put("reasonCode", ...)` | Which check failed. | "Why quarantined (e.g., MAGIC_BYTES_MISMATCH)." |
| `payload.put("quarantineReference", ...)` | Where the parcel went. | "**The quarantine object key** — so downstream can find the quarantined file." |
| `private OutboxEvent build(...)` | The common envelope builder. | "The note builder." |
| `UUID eventId = UUID.randomUUID();` | New event ID. | "Fresh UUID." |
| `Instant now = clock.instant();` | Current time. | "Now." |
| `envelope.put(...)` (12 times) | Put 12 envelope fields. | "Twelve header fields." |
| `objectMapper.writeValueAsString(envelope)` | Serialize to JSON. | "Turn into JSON string." |
| `headers.put(...)` (3 times) | 3 Kafka headers. | "Three header fields." |
| `return new OutboxEvent(...)` | Build the record. | "Build the outbox record." |

 **🧠 Forever memory hook:** *"Three methods: uploadRequested, processed, failed. 12-field envelope, 3 headers. **`quarantineReference` is unique to `failed`** — it tells downstream where the quarantined parcel went."*

 **🎯 Why does `processed` include `documentId`?** Because **downstream services (audit, notification) may want to reference the specific document**. The `invoiceId` + `documentId` pair gives **two-level tracking** — the invoice (business concern) and the document (technical artifact). **Not strictly required, but useful.**

 **🎯 Why does `failed` include `quarantineReference`?** Because **the quarantine object is at a NEW key** (`quarantine/uploads/...`). **Downstream services that want to investigate the quarantined file** need to know where it is. The `quarantineReference` gives them the exact key. **This makes the quarantine truly actionable** — the file isn't lost, it's at a known location.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/OutboxEvent.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/OutboxEvent.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/outbox/OutboxEvent.java`

```java
package com.example.ecommerce.invoice.outbox;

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

 **"The record that represents one row of the outbox table — identical to prior services."**

 **7 fields** matching the `outbox` table: `id`, `eventId`, `eventType`, `aggregateId`, `payloadJson`, `headersJson`, `createdAt`.

 **🧠 Forever memory hook:** *"OutboxEvent = 7 fields, same across all services."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/InvoiceRepository.java`

```java
package com.example.ecommerce.invoice.repository;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.outbox.OutboxEvent;

import java.util.Optional;

public interface InvoiceRepository {
    Optional<Invoice> findById(String invoiceId);

    Optional<Invoice> findByIdForUpdate(String invoiceId);

    Optional<Invoice> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey);

    void insert(Invoice invoice, OutboxEvent event);

    void markProcessed(Invoice invoice, Document document, OutboxEvent event);

    void markQuarantined(Invoice invoice, OutboxEvent event);
}
```

### 🧒 What is this file? (Analogy)

 **"The librarian's job description — 6 methods."**

 The **interface** (what) — the `InvoiceService` depends on this, not on `JdbcInvoiceRepository`. **One method with `ForUpdate`** — `findByIdForUpdate` (the lock-aware read). **Two methods with `OutboxEvent`** — `insert` and `markQuarantined` write **one** outbox event; `markProcessed` writes **both** the document row AND the outbox event.

### 🧒 The 6 methods and their purpose

| Method | Purpose | Kid explanation |
|---|---|---|
| `findById(invoiceId)` | Plain read. | "Read the invoice (no lock)." |
| `findByIdForUpdate(invoiceId)` | **Read + lock.** | "**Read AND lock the invoice** 🔒 — for `complete`." |
| `findByOrderIdAndIdempotencyKey(orderId, key)` | Idempotency check. | "Did we already see this order + receipt?" |
| `insert(invoice, event)` | Insert invoice + **outbox event**. | "Write invoice + upload_requested note." |
| `markProcessed(invoice, document, event)` | Update invoice + **insert document** + **outbox event**. | "Update invoice, insert document, write processed note — all in one call." |
| `markQuarantined(invoice, event)` | Update invoice + **outbox event**. | "Update invoice, write failed note." |

 **🧠 Forever memory hook:** *"6 methods. 2 reads (with/without lock). 1 idempotency lookup. 3 writes: insert, markProcessed, markQuarantined."*

 **🎯 Why `markProcessed(invoice, document, event)` takes a `Document`?** Because **the `processed` transition MUST insert a `documents` row** — it's part of the invariant (a PROCESSED invoice has a validated document). **Bundling the document insert into the same method call** makes it **impossible to forget the document**. The **API enforces the invariant.**

 **🎯 Why does `markQuarantined` NOT take a `Document`?** Because **quarantined parcels don't go on the records shelf** — **no `documents` row is created**. The method signature **reflects the difference**: PROCESSED → document row, QUARANTINED → no document row. **The types enforce the business rules.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/repository/JdbcInvoiceRepository.java`

```java
package com.example.ecommerce.invoice.repository;

import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.outbox.OutboxEvent;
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
public class JdbcInvoiceRepository implements InvoiceRepository {
    private static final String INVOICE_COLUMNS = """
            id, order_id, status, idempotency_key, request_hash, correlation_id, file_name,
            content_type, expected_size_bytes, expected_sha256, object_key, upload_expires_at,
            uploaded_at, processed_at, failure_reason, created_at, updated_at, version
            """;

    private final JdbcTemplate jdbcTemplate;

    public JdbcInvoiceRepository(JdbcTemplate jdbcTemplate) {
        this.jdbcTemplate = jdbcTemplate;
    }

    @Override
    public Optional<Invoice> findById(String invoiceId) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS + " FROM invoices WHERE id = ?", invoiceId);
    }

    @Override
    public Optional<Invoice> findByIdForUpdate(String invoiceId) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS
                + " FROM invoices WHERE id = ? FOR UPDATE", invoiceId);
    }

    @Override
    public Optional<Invoice> findByOrderIdAndIdempotencyKey(String orderId, String idempotencyKey) {
        return queryInvoice("SELECT " + INVOICE_COLUMNS
                + " FROM invoices WHERE order_id = ? AND idempotency_key = ?", orderId, idempotencyKey);
    }

    @Override
    public void insert(Invoice invoice, OutboxEvent event) {
        jdbcTemplate.update("""
                        INSERT INTO invoices (
                            id, order_id, status, idempotency_key, request_hash, correlation_id,
                            file_name, content_type, expected_size_bytes, expected_sha256,
                            object_key, upload_expires_at, uploaded_at, processed_at,
                            failure_reason, created_at, updated_at, version
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                invoice.id(), invoice.orderId(), invoice.status().name(), invoice.idempotencyKey(),
                invoice.requestHash(), invoice.correlationId(), invoice.fileName(), invoice.contentType(),
                invoice.expectedSizeBytes(), invoice.expectedSha256(), invoice.objectKey(),
                toOffsetDateTime(invoice.uploadExpiresAt()), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.createdAt()), toOffsetDateTime(invoice.updatedAt()),
                invoice.version());
        insertOutbox(event);
    }

    @Override
    public void markProcessed(Invoice invoice, Document document, OutboxEvent event) {
        int rows = jdbcTemplate.update("""
                        UPDATE invoices
                        SET status = ?, object_key = ?, uploaded_at = ?, processed_at = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                invoice.status().name(), invoice.objectKey(), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.updatedAt()), invoice.version(),
                invoice.id(), invoice.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for invoice " + invoice.id());
        }
        jdbcTemplate.update("""
                        INSERT INTO documents (
                            id, invoice_id, object_key, file_name, content_type,
                            actual_size_bytes, actual_sha256, created_at
                        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                        """,
                document.id(), document.invoiceId(), document.objectKey(), document.fileName(),
                document.contentType(), document.actualSizeBytes(), document.actualSha256(),
                toOffsetDateTime(document.createdAt()));
        insertOutbox(event);
    }

    @Override
    public void markQuarantined(Invoice invoice, OutboxEvent event) {
        int rows = jdbcTemplate.update("""
                        UPDATE invoices
                        SET status = ?, object_key = ?, uploaded_at = ?, processed_at = ?,
                            failure_reason = ?, updated_at = ?, version = ?
                        WHERE id = ? AND version = ?
                        """,
                invoice.status().name(), invoice.objectKey(), toOffsetDateTime(invoice.uploadedAt()),
                toOffsetDateTime(invoice.processedAt()), invoice.failureReason(),
                toOffsetDateTime(invoice.updatedAt()), invoice.version(),
                invoice.id(), invoice.version() - 1);
        if (rows != 1) {
            throw new IllegalStateException("Concurrent modification detected for invoice " + invoice.id());
        }
        insertOutbox(event);
    }

    private Optional<Invoice> queryInvoice(String sql, Object... args) {
        List<Invoice> invoices = jdbcTemplate.query(sql, (rs, rowNum) -> mapInvoice(rs), args);
        return invoices.stream().findFirst();
    }

    private static Invoice mapInvoice(ResultSet rs) throws SQLException {
        return new Invoice(
                rs.getString("id"),
                rs.getString("order_id"),
                InvoiceStatus.valueOf(rs.getString("status")),
                rs.getString("idempotency_key"),
                rs.getString("request_hash"),
                rs.getString("correlation_id"),
                rs.getString("file_name"),
                rs.getString("content_type"),
                rs.getLong("expected_size_bytes"),
                rs.getString("expected_sha256"),
                rs.getString("object_key"),
                toInstant(rs.getObject("upload_expires_at", OffsetDateTime.class)),
                toInstant(rs.getObject("uploaded_at", OffsetDateTime.class)),
                toInstant(rs.getObject("processed_at", OffsetDateTime.class)),
                rs.getString("failure_reason"),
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
        return instant == null ? null : OffsetDateTime.ofInstant(instant, ZoneOffset.UTC);
    }

    private static Instant toInstant(OffsetDateTime value) {
        return value == null ? null : value.toInstant();
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The librarian — where the DB writes happen."**

 **The critical `FOR UPDATE` line is here** — `findByIdForUpdate(invoiceId)` locks the invoice row so concurrent `complete` calls don't clash. **The optimistic lock** is `WHERE id = ? AND version = ?` in `markProcessed` and `markQuarantined`.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `INVOICE_COLUMNS` | Constant for the 18 column names. | "A shortcut for the long list of columns." |
| `findById(invoiceId)` | Plain SELECT. | "Read invoice (no lock)." |
| `findByIdForUpdate(invoiceId)` | SELECT ... `FOR UPDATE`. | "**Read AND lock the invoice** 🔒." |
| `findByOrderIdAndIdempotencyKey(orderId, key)` | SELECT for idempotency check. | "Did we see this order + receipt?" |
| `insert(invoice, event)` | INSERT invoice + outbox. | "Write invoice + upload_requested note." |
| `markProcessed(invoice, document, event)` | UPDATE invoice + **INSERT document** + INSERT outbox. | "Update invoice, insert document, write processed note." |
| `WHERE id = ? AND version = ?` | Optimistic lock. | "Only if version matches." |
| `if (rows != 1) throw ...` | Optimistic lock failure. | "Someone else changed it — throw." |
| `markQuarantined(invoice, event)` | UPDATE invoice + INSERT outbox. | "Update invoice, write failed note." |
| `queryInvoice(sql, args)` | Common SELECT helper. | "Read one invoice." |
| `mapInvoice(rs)` | Map row to record. | "Turn row into `Invoice`." |
| `insertOutbox(event)` | INSERT outbox row. | "Write one out-tray note." |
| `?::jsonb` | Cast JSON string to PostgreSQL jsonb. | "Tell Postgres: this string is JSONB." |
| `toOffsetDateTime(instant)` | Null-safe Java → Postgres. | "Java time → DB time (null-safe)." |
| `toInstant(odt)` | Null-safe reverse. | "DB time → Java time (null-safe)." |

 **🧠 Forever memory hook:** *"One `FOR UPDATE` method (`findByIdForUpdate`). Two optimistic-lock UPDATEs (`markProcessed`, `markQuarantined`). **Only `markProcessed` inserts a document row.**"*

 **🎯 Why `reservation.version() - 1` in `markProcessed` and `markQuarantined`?** Because **the caller already built the new invoice with `version + 1`**. So the "expected version" (what it was when we read it) is `version - 1`. **Same convention as guides 02-04.** The `if (rows != 1) throw ...` is the optimistic lock failure — someone else changed it between our read and our write.

 **🎯 Why does `markProcessed` insert the document row but `markQuarantined` doesn't?** Because **PROCESSED invoices have a validated document on the records shelf** (the `documents` row is the "shelf entry"). **QUARANTINED invoices have nothing on the shelf** — the parcel is in the quarantine room, **not** on the shelf. **The method signatures enforce the business rule.**

 **🎯 Why `toOffsetDateTime` is null-safe?** Because **`uploadedAt`, `processedAt`, `failureReason` can be null** (before complete). The method returns `null` if the input is null, so `jdbcTemplate.update(...)` receives `null` and inserts SQL `NULL`. **Null-safe.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/FileValidation.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/FileValidation.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/FileValidation.java`

```java
package com.example.ecommerce.invoice.service;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;

public final class FileValidation {
    private static final byte[] PDF_MAGIC = "%PDF-".getBytes(StandardCharsets.US_ASCII);
    private static final byte[] PNG_MAGIC = new byte[] {(byte) 0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A};
    private static final byte[] JPEG_MAGIC = new byte[] {(byte) 0xFF, (byte) 0xD8, (byte) 0xFF};

    private FileValidation() {
    }

    public static String sha256Hex(byte[] bytes) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256").digest(bytes);
            StringBuilder hex = new StringBuilder(digest.length * 2);
            for (byte value : digest) {
                hex.append(String.format("%02x", value));
            }
            return hex.toString();
        } catch (NoSuchAlgorithmException ex) {
            throw new IllegalStateException("SHA-256 is not available", ex);
        }
    }

    public static boolean magicBytesMatch(String contentType, byte[] bytes) {
        return switch (contentType) {
            case "application/pdf" -> startsWith(bytes, PDF_MAGIC);
            case "image/png" -> startsWith(bytes, PNG_MAGIC);
            case "image/jpeg" -> startsWith(bytes, JPEG_MAGIC);
            default -> false;
        };
    }

    private static boolean startsWith(byte[] bytes, byte[] prefix) {
        if (bytes.length < prefix.length) {
            return false;
        }
        for (int i = 0; i < prefix.length; i++) {
            if (bytes[i] != prefix[i]) {
                return false;
            }
        }
        return true;
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The forensic lab — two pure static helpers."**

 - **`sha256Hex(bytes)`** — computes the SHA-256 fingerprint of a byte array, returns 64-char lowercase hex.
 - **`magicBytesMatch(contentType, bytes)`** — checks if the bytes start with the right magic bytes for the declared content type:
   - PDF → `%PDF-` (5 bytes)
   - PNG → `0x89 0x50 0x4E 0x47 0x0D 0x0A 0x1A 0x0A` (8 bytes — the classic PNG signature)
   - JPEG → `0xFF 0xD8 0xFF` (3 bytes — the JPEG SOI marker)

 **Pure static helpers** — no state, no dependencies, no `@Component`. Used by `InvoiceService`.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `public final class FileValidation` | Final class (can't be subclassed). | "A helper box. Final = no one changes me." |
| `private FileValidation() {}` | Private constructor. | "Nobody can create instances. I'm all static helpers." |
| `PDF_MAGIC = "%PDF-".getBytes(...)` | The PDF magic bytes. | "Every PDF starts with `%PDF-`." |
| `PNG_MAGIC = new byte[] {...}` | The 8-byte PNG signature. | "Every PNG starts with `0x89 P N G \r \n 0x1A \n`." |
| `JPEG_MAGIC = new byte[] {...}` | The 3-byte JPEG SOI marker. | "Every JPEG starts with `0xFF 0xD8 0xFF`." |
| `public static String sha256Hex(byte[] bytes)` | Compute SHA-256 hex. | "The fingerprint machine." |
| `MessageDigest.getInstance("SHA-256").digest(bytes)` | Compute the digest. | "Hash the bytes." |
| `hex.append(String.format("%02x", value))` | Byte → 2 hex chars. | "Turn each byte into 2 hex digits." |
| `return hex.toString();` | Return hex string. | "Return the 64-char hex." |
| `public static boolean magicBytesMatch(String contentType, byte[] bytes)` | Check magic bytes for a content type. | "Are these bytes really the type they say?" |
| `return switch (contentType) { ... };` | Switch on content type. | "Look up the expected magic bytes." |
| `case "application/pdf" -> startsWith(bytes, PDF_MAGIC);` | PDF check. | "For PDF, check the `%PDF-` prefix." |
| `case "image/png" -> startsWith(bytes, PNG_MAGIC);` | PNG check. | "For PNG, check the 8-byte signature." |
| `case "image/jpeg" -> startsWith(bytes, JPEG_MAGIC);` | JPEG check. | "For JPEG, check the SOI marker." |
| `default -> false;` | Unknown type → false. | "Unknown type — not allowed." |
| `private static boolean startsWith(byte[] bytes, byte[] prefix)` | Helper: does `bytes` start with `prefix`? | "Prefix check." |
| `if (bytes.length < prefix.length)` | Too short? | "Bytes shorter than prefix? No." |
| `for (int i = 0; i < prefix.length; i++)` | Compare byte by byte. | "Compare each byte." |
| `if (bytes[i] != prefix[i]) return false;` | Mismatch → false. | "If any byte differs, no." |
| `return true;` | All match. | "All match — yes." |

 **🧠 Forever memory hook:** *"Two methods: `sha256Hex` (fingerprint) + `magicBytesMatch` (real type). **Three magic types: PDF (`%PDF-`), PNG (8 bytes), JPEG (3 bytes).**"*

 **🎯 Why `startsWith(bytes, prefix)` and not `Arrays.equals`?** Because **magic bytes are a PREFIX of the file, not the entire file.** A PDF is thousands of bytes; the magic is just the first 5. `Arrays.equals` would require the file to BE 5 bytes. `startsWith` checks only the prefix. **This is the correct check.**

 **🎯 Why `FileValidation` is `final` with private constructor?** Because **it's a pure utility class** — no state, no dependencies. **Final + private constructor** prevents accidental subclassing or instantiation. **It's a static-only helper.** This is the **classic Java utility class pattern**.

 **🎯 Why include a `default -> false` in the switch?** Because **if someone adds a new content type to the config but forgets to add it here**, the magic bytes check fails (returns false) → quarantine. **Failing closed** is safer than failing open. **A new content type requires a conscious code change** — you can't accidentally let through an unchecked type.

 **🎯 Why the specific magic byte values?** They are **well-known file format signatures**:
 - **PDF**: `%PDF-` (ASCII) — every PDF starts with this.
 - **PNG**: `0x89 0x50 0x4E 0x47 0x0D 0x0A 0x1A 0x0A` — the PNG spec mandates this exact 8-byte signature.
 - **JPEG**: `0xFF 0xD8 0xFF` — the SOI (Start Of Image) marker `0xFFD8` followed by the next marker's `0xFF`.

 **These are standard, enforced by the file format specs.** Not made up — every conforming file has them.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/InvoiceService.java`

```java
package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.api.DownloadUrlResponse;
import com.example.ecommerce.invoice.api.UploadRequest;
import com.example.ecommerce.invoice.config.InvoiceStorageProperties;
import com.example.ecommerce.invoice.domain.Document;
import com.example.ecommerce.invoice.domain.IdempotencyConflictException;
import com.example.ecommerce.invoice.domain.Invoice;
import com.example.ecommerce.invoice.domain.InvoiceNotFoundException;
import com.example.ecommerce.invoice.domain.InvoiceNotReadyException;
import com.example.ecommerce.invoice.domain.InvoiceStatus;
import com.example.ecommerce.invoice.domain.InvoiceUploadNotReadyException;
import com.example.ecommerce.invoice.outbox.InvoiceEventFactory;
import com.example.ecommerce.invoice.outbox.OutboxEvent;
import com.example.ecommerce.invoice.repository.InvoiceRepository;
import com.example.ecommerce.invoice.storage.InvoiceStorage;
import com.example.ecommerce.invoice.storage.StoredObject;
import com.example.ecommerce.invoice.web.CorrelationIdFilter;
import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;
import org.springframework.util.StringUtils;

import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Clock;
import java.time.Instant;
import java.util.Optional;
import java.util.UUID;

@Service
public class InvoiceService {
    private final InvoiceRepository repository;
    private final InvoiceEventFactory eventFactory;
    private final InvoiceStorage storage;
    private final InvoiceStorageProperties properties;
    private final Clock clock;

    public InvoiceService(
            InvoiceRepository repository,
            InvoiceEventFactory eventFactory,
            InvoiceStorage storage,
            InvoiceStorageProperties properties,
            Clock clock) {
        this.repository = repository;
        this.eventFactory = eventFactory;
        this.storage = storage;
        this.properties = properties;
        this.clock = clock;
    }

    @Transactional
    public UploadRequestResult createUploadRequest(String idempotencyKey, UploadRequest request) {
        String key = requireNonBlank(idempotencyKey, "Idempotency-Key");
        String orderId = requireNonBlank(request.orderId(), "orderId");
        String fileName = request.fileName().trim();
        String contentType = request.contentType().trim().toLowerCase();
        long sizeBytes = request.sizeBytes();
        String sha256 = request.sha256().trim().toLowerCase();
        if (!properties.getAllowedContentTypes().contains(contentType)) {
            throw new IllegalArgumentException("Unsupported content type: " + contentType);
        }
        if (sizeBytes > properties.getMaxSizeBytes()) {
            throw new IllegalArgumentException("File size exceeds maximum allowed bytes: "
                    + properties.getMaxSizeBytes());
        }
        String requestHash = requestHash(orderId, fileName, contentType, sizeBytes, sha256);

        Optional<Invoice> existing = repository.findByOrderIdAndIdempotencyKey(orderId, key);
        if (existing.isPresent()) {
            if (!existing.get().requestHash().equals(requestHash)) {
                throw new IdempotencyConflictException(
                        "Idempotency-Key was already used with a different upload request");
            }
            Invoice invoice = existing.get();
            String uploadUrl = storage.createUploadUrl(
                    invoice.objectKey(), invoice.contentType(), properties.getPresignTtl());
            return new UploadRequestResult(invoice, uploadUrl);
        }

        Instant now = clock.instant();
        String invoiceId = "inv_" + UUID.randomUUID().toString().replace("-", "");
        String objectKey = "uploads/" + invoiceId + "/" + fileName;
        Invoice invoice = new Invoice(
                invoiceId,
                orderId,
                InvoiceStatus.UPLOAD_REQUESTED,
                key,
                requestHash,
                CorrelationIdFilter.currentCorrelationId(),
                fileName,
                contentType,
                sizeBytes,
                sha256,
                objectKey,
                now.plus(properties.getPresignTtl()),
                null,
                null,
                null,
                now,
                now,
                0);
        OutboxEvent event = eventFactory.uploadRequested(invoice);
        repository.insert(invoice, event);
        String uploadUrl = storage.createUploadUrl(objectKey, contentType, properties.getPresignTtl());
        return new UploadRequestResult(invoice, uploadUrl);
    }

    @Transactional
    public Invoice complete(String invoiceId, String idempotencyKey) {
        requireNonBlank(idempotencyKey, "Idempotency-Key");
        Invoice current = repository.findByIdForUpdate(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        if (current.status().isTerminal()) {
            return current;
        }
        Optional<StoredObject> head = storage.headObject(current.objectKey());
        if (head.isEmpty()) {
            throw new InvoiceUploadNotReadyException(invoiceId);
        }
        Instant now = clock.instant();
        String failureReason = validateUploadedObject(current, head.get());
        if (failureReason != null) {
            String quarantineKey = "quarantine/" + current.objectKey();
            String quarantinedKey = storage.quarantine(current.objectKey(), quarantineKey);
            Invoice quarantined = new Invoice(
                    current.id(), current.orderId(), InvoiceStatus.QUARANTINED,
                    current.idempotencyKey(), current.requestHash(), current.correlationId(),
                    current.fileName(), current.contentType(), current.expectedSizeBytes(),
                    current.expectedSha256(), quarantinedKey, current.uploadExpiresAt(),
                    now, null, failureReason, current.createdAt(), now, current.version() + 1);
            repository.markQuarantined(quarantined, eventFactory.failed(quarantined));
            return quarantined;
        }
        byte[] bytes = storage.getObjectBytes(current.objectKey());
        String actualSha256 = FileValidation.sha256Hex(bytes);
        Document document = new Document(
                "doc_" + UUID.randomUUID().toString().replace("-", ""),
                current.id(),
                current.objectKey(),
                current.fileName(),
                current.contentType(),
                bytes.length,
                actualSha256,
                now);
        Invoice processed = new Invoice(
                current.id(), current.orderId(), InvoiceStatus.PROCESSED,
                current.idempotencyKey(), current.requestHash(), current.correlationId(),
                current.fileName(), current.contentType(), current.expectedSizeBytes(),
                current.expectedSha256(), current.objectKey(), current.uploadExpiresAt(),
                now, now, null, current.createdAt(), now, current.version() + 1);
        repository.markProcessed(processed, document, eventFactory.processed(processed, document));
        return processed;
    }

    @Transactional(readOnly = true)
    public Invoice getInvoice(String invoiceId) {
        return repository.findById(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
    }

    @Transactional(readOnly = true)
    public DownloadUrlResponse createDownloadUrl(String invoiceId) {
        Invoice invoice = repository.findById(invoiceId)
                .orElseThrow(() -> new InvoiceNotFoundException(invoiceId));
        if (invoice.status() != InvoiceStatus.PROCESSED) {
            throw new InvoiceNotReadyException(invoiceId, invoice.status().name());
        }
        Instant expiresAt = clock.instant().plus(properties.getPresignTtl());
        String downloadUrl = storage.createDownloadUrl(invoice.objectKey(), properties.getPresignTtl());
        return new DownloadUrlResponse(invoiceId, downloadUrl, expiresAt);
    }

    private String validateUploadedObject(Invoice invoice, StoredObject stored) {
        if (stored.sizeBytes() != invoice.expectedSizeBytes()) {
            return "SIZE_MISMATCH";
        }
        if (stored.contentType() == null
                || !stored.contentType().toLowerCase().startsWith(invoice.contentType())) {
            return "CONTENT_TYPE_MISMATCH";
        }
        byte[] bytes = storage.getObjectBytes(invoice.objectKey());
        if (bytes.length != invoice.expectedSizeBytes()) {
            return "SIZE_MISMATCH";
        }
        String actualSha256 = FileValidation.sha256Hex(bytes);
        if (!actualSha256.equals(invoice.expectedSha256())) {
            return "CHECKSUM_MISMATCH";
        }
        if (!FileValidation.magicBytesMatch(invoice.contentType(), bytes)) {
            return "MAGIC_BYTES_MISMATCH";
        }
        return null;
    }

    private static String requireNonBlank(String value, String name) {
        if (!StringUtils.hasText(value)) {
            throw new IllegalArgumentException(name + " must not be blank");
        }
        return value.trim();
    }

    private static String requestHash(
            String orderId, String fileName, String contentType, long sizeBytes, String sha256) {
        try {
            byte[] digest = MessageDigest.getInstance("SHA-256")
                    .digest((orderId + "|" + fileName + "|" + contentType + "|" + sizeBytes + "|" + sha256)
                            .getBytes(StandardCharsets.UTF_8));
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

 **"The office manager — where the story is told in code."**

 Four public methods:
 - **`createUploadRequest(key, request)`** — validate → check content type + size → compute request hash → check idempotency → build invoice → **insert invoice + outbox** → sign presigned PUT URL → return.
 - **`complete(invoiceId, key)`** — lock invoice → check terminal → HEAD object → **validate (4 checks)** → if fail: quarantine + update + outbox failed; if pass: build document + update + outbox processed → return.
 - **`getInvoice(invoiceId)`** — find or 404.
 - **`createDownloadUrl(invoiceId)`** — find → check PROCESSED → sign presigned GET URL → return.

### 🧒 The two critical `@Transactional` invariants

**1. `createUploadRequest`** — idempotency + insert invoice + outbox.
- **Idempotency check** first: same `(orderId, key)` + same hash = return existing with fresh URL. Different hash = 409.
- **Insert invoice** + **insert outbox `upload_requested.v1`** — one transaction.
- **Sign presigned URL** — after DB commit (but URL signing is stateless, so no side effect).

**2. `complete`** — lock + validate + branch (processed OR quarantined).
- **Lock invoice** (`findByIdForUpdate`).
- **Check terminal** — if already `PROCESSED` or `QUARANTINED`, **return existing** (idempotent).
- **HEAD object** — if missing → `409 INVOICE_UPLOAD_NOT_READY`.
- **Run 4 validation checks** (in `validateUploadedObject`).
- **If fail → quarantine**: copy to `quarantine/...`, delete original, update invoice (`QUARANTINED`, new objectKey, failureReason), write outbox `failed.v1`.
- **If pass → processed**: build document, update invoice (`PROCESSED`, `processedAt`), insert document, write outbox `processed.v1`.

### 🧒 The `validateUploadedObject` method — the four checks

```java
if (stored.sizeBytes() != invoice.expectedSizeBytes()) return "SIZE_MISMATCH";
if (stored.contentType() == null || !stored.contentType().toLowerCase().startsWith(invoice.contentType())) return "CONTENT_TYPE_MISMATCH";
byte[] bytes = storage.getObjectBytes(invoice.objectKey());
if (bytes.length != invoice.expectedSizeBytes()) return "SIZE_MISMATCH";  // double-check after GET
String actualSha256 = FileValidation.sha256Hex(bytes);
if (!actualSha256.equals(invoice.expectedSha256())) return "CHECKSUM_MISMATCH";
if (!FileValidation.magicBytesMatch(invoice.contentType(), bytes)) return "MAGIC_BYTES_MISMATCH";
return null;
```

 **🧒 Kid explanation:** "**Four checks, in order.** 1. **Size from HEAD** — cheap, no bytes needed. 2. **Content type from HEAD** — cheap. 3. **SHA-256 from GET bytes** — expensive (full download). 4. **Magic bytes from GET bytes** — cheap (first 5-8 bytes). **Note the double size check** — after GET, we check `bytes.length` again. **Why?** Because HEAD says 512 but GET might return 500 (if the object was modified between HEAD and GET). **Defense against races.** If any check fails, return the reason string. If all pass, return `null` (meaning no failure). **The `complete` method treats `null` as "all good" and `!null` as "quarantine with this reason".**"

### 🧒 The quarantine branch — 6 steps in `complete`

```java
if (failureReason != null) {
    String quarantineKey = "quarantine/" + current.objectKey();
    String quarantinedKey = storage.quarantine(current.objectKey(), quarantineKey);
    Invoice quarantined = new Invoice(
            current.id(), current.orderId(), InvoiceStatus.QUARANTINED,
            ..., quarantinedKey, ..., failureReason, ..., now, current.version() + 1);
    repository.markQuarantined(quarantined, eventFactory.failed(quarantined));
    return quarantined;
}
```

 **🧒 Step-by-step:**
 1. **Build the quarantine key** — `"quarantine/" + current.objectKey()`. E.g., `uploads/inv_abc/file.pdf` → `quarantine/uploads/inv_abc/file.pdf`.
 2. **Move the object** — `storage.quarantine(source, target)` — **copy** source to target, **delete** source.
 3. **Build a new Invoice** with `status = QUARANTINED`, `objectKey = quarantinedKey` (the new location!), `uploadedAt = now`, `failureReason = failureReason`, `version = current.version() + 1`.
 4. **`repository.markQuarantined(quarantined, event)`** — UPDATE invoice + INSERT outbox `failed.v1`.
 5. **Return the quarantined invoice.**

 **🧠 Forever memory hook:** *"4 public methods: createUploadRequest, complete, getInvoice, createDownloadUrl. **complete has 2 branches: processed (green) or quarantine (red).** The quarantine branch does 5 steps: build key, move object, build invoice, update+outbox, return."*

 **🎯 Why `headObject` before `validateUploadedObject` and then `getObjectBytes` inside?** Because **HEAD is cheap** (returns metadata only, no bytes) and can **catch two of the four failures before downloading bytes**. If the object doesn't exist (404), no need to download. If the size is wrong, no need to download. Only if size + content type pass, we GET the bytes for SHA-256 + magic bytes. **Optimization: fail fast on cheap checks.** This is why `validateUploadedObject` takes the `StoredObject` (from HEAD) — it uses it for the first two checks, then does its own GET.

 **🎯 Why double-check `bytes.length != invoice.expectedSizeBytes()` inside `validateUploadedObject`?** Because **between HEAD and GET, the object could change** (another client uploaded a different file to the same key — unlikely but possible if the URL was still valid). **Defense against TOCTOU** (Time-Of-Check to Time-Of-Use) race. **Belt and suspenders.**

 **🎯 Why `requestHash` for upload request?** Because **idempotency needs to detect "same key, same body" vs "same key, different body"**. The hash is computed from `(orderId, fileName, contentType, sizeBytes, sha256)` — **all five fields**. If any differ, the hash differs → 409. **Same convention as guides 02-04.**

 **🎯 Why doesn't `complete` use the `idempotencyKey` for dedup?** Because **the invoice terminal state (`PROCESSED` or `QUARANTINED`) IS the dedup mechanism**. If you call `complete` twice on a `PROCESSED` invoice, the second call returns `PROCESSED` (idempotent) — **no new document, no new outbox**. **The idempotencyKey on `complete` is checked for non-blank (required header) but otherwise unused.** **Honest: this is a bit inconsistent with the upload request's full idempotency, but it's simpler and correct** — terminal state is the natural dedup.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/UploadRequestResult.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/UploadRequestResult.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/service/UploadRequestResult.java`

```java
package com.example.ecommerce.invoice.service;

import com.example.ecommerce.invoice.domain.Invoice;

public record UploadRequestResult(Invoice invoice, String uploadUrl) {
}
```

### 🧒 What is this file? (Analogy)

 **"The upload request result — 2 fields: invoice + presigned URL."**

 The `InvoiceService.createUploadRequest` method returns this pair. The `InvoiceController` then wraps it into `UploadRequestResponse` (10 fields). **Why a separate result type?** Because the **service** returns `invoice + uploadUrl` (what the service knows), and the **controller** converts to `UploadRequestResponse` (what the API contract says). **Clean separation.**

 **🧠 Forever memory hook:** *"UploadRequestResult = 2 fields: invoice, uploadUrl."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/InvoiceStorage.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/InvoiceStorage.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/InvoiceStorage.java`

```java
package com.example.ecommerce.invoice.storage;

import java.time.Duration;
import java.util.Optional;

public interface InvoiceStorage {
    String createUploadUrl(String objectKey, String contentType, Duration expiry);

    String createDownloadUrl(String objectKey, Duration expiry);

    Optional<StoredObject> headObject(String objectKey);

    byte[] getObjectBytes(String objectKey);

    String quarantine(String sourceKey, String targetKey);
}
```

### 🧒 What is this file? (Analogy)

 **"The storage port — 5 methods the `InvoiceService` can call."**

 **This is the interface (the "what").** The `S3InvoiceStorage` is the implementation (the "how"). **The `InvoiceService` depends on this interface, not on AWS SDK classes.** If you later switch to GCS or Azure Blob, you write a new implementation — **the service stays the same.**

### 🧒 The 5 methods and their purpose

| Method | Purpose | Kid explanation |
|---|---|---|
| `createUploadUrl(objectKey, contentType, expiry)` | Sign a presigned PUT URL. | "Give me a drop-box ticket for PUT." |
| `createDownloadUrl(objectKey, expiry)` | Sign a presigned GET URL. | "Give me a pickup ticket for GET." |
| `headObject(objectKey)` | Read metadata (size, content type) without bytes. | "Tell me about the object without downloading it." |
| `getObjectBytes(objectKey)` | Read the bytes. | "Give me the actual bytes." |
| `quarantine(sourceKey, targetKey)` | Copy to quarantine + delete original. | "Move the parcel to the quarantine room." |

 **🧠 Forever memory hook:** *"5 methods: upload URL, download URL, HEAD, GET bytes, quarantine."*

 **🎯 Why is this a **port** (interface)?** Because **the `InvoiceService` should NOT depend on AWS SDK types** (`S3Client`, `S3Presigner`). If it did, switching to another storage backend would require rewriting the service. **With the port**, the service depends only on `InvoiceStorage` — a **plain Java interface**. **This is hexagonal architecture.** The `S3InvoiceStorage` is the **adapter** — the concrete implementation.

 **🎯 Why `quarantine(sourceKey, targetKey)` returns `String`?** Because **the S3 copy might rename the key slightly** (in our implementation, it returns `targetKey` unchanged). But returning the final key lets the caller use it — if the implementation later adds a suffix or a unique ID, the caller gets the final key. **Return the result of the operation, not assume it.** Good API design.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/S3InvoiceStorage.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/S3InvoiceStorage.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/S3InvoiceStorage.java`

```java
package com.example.ecommerce.invoice.storage;

import com.example.ecommerce.invoice.config.InvoiceStorageProperties;
import jakarta.annotation.PostConstruct;
import org.springframework.stereotype.Component;
import software.amazon.awssdk.services.s3.S3Client;
import software.amazon.awssdk.services.s3.model.CopyObjectRequest;
import software.amazon.awssdk.services.s3.model.CreateBucketRequest;
import software.amazon.awssdk.services.s3.model.DeleteObjectRequest;
import software.amazon.awssdk.services.s3.model.GetObjectRequest;
import software.amazon.awssdk.services.s3.model.HeadBucketRequest;
import software.amazon.awssdk.services.s3.model.HeadObjectRequest;
import software.amazon.awssdk.services.s3.model.HeadObjectResponse;
import software.amazon.awssdk.services.s3.model.PutObjectRequest;
import software.amazon.awssdk.services.s3.model.S3Exception;
import software.amazon.awssdk.services.s3.presigner.S3Presigner;
import software.amazon.awssdk.services.s3.presigner.model.GetObjectPresignRequest;
import software.amazon.awssdk.services.s3.presigner.model.PutObjectPresignRequest;

import java.time.Duration;
import java.util.Optional;

@Component
public class S3InvoiceStorage implements InvoiceStorage {
    private final S3Client s3Client;
    private final S3Presigner s3Presigner;
    private final InvoiceStorageProperties properties;

    public S3InvoiceStorage(
            S3Client s3Client, S3Presigner s3Presigner, InvoiceStorageProperties properties) {
        this.s3Client = s3Client;
        this.s3Presigner = s3Presigner;
        this.properties = properties;
    }

    @PostConstruct
    void ensureBucket() {
        try {
            s3Client.headBucket(HeadBucketRequest.builder().bucket(properties.getBucket()).build());
        } catch (S3Exception ex) {
            if (ex.statusCode() == 404) {
                s3Client.createBucket(CreateBucketRequest.builder().bucket(properties.getBucket()).build());
            } else {
                throw ex;
            }
        }
    }

    @Override
    public String createUploadUrl(String objectKey, String contentType, Duration expiry) {
        PutObjectRequest put = PutObjectRequest.builder()
                .bucket(properties.getBucket())
                .key(objectKey)
                .contentType(contentType)
                .build();
        PutObjectPresignRequest presignRequest = PutObjectPresignRequest.builder()
                .signatureDuration(expiry)
                .putObjectRequest(put)
                .build();
        return s3Presigner.presignPutObject(presignRequest).url().toString();
    }

    @Override
    public String createDownloadUrl(String objectKey, Duration expiry) {
        GetObjectRequest get = GetObjectRequest.builder()
                .bucket(properties.getBucket())
                .key(objectKey)
                .build();
        GetObjectPresignRequest presignRequest = GetObjectPresignRequest.builder()
                .signatureDuration(expiry)
                .getObjectRequest(get)
                .build();
        return s3Presigner.presignGetObject(presignRequest).url().toString();
    }

    @Override
    public Optional<StoredObject> headObject(String objectKey) {
        try {
            HeadObjectResponse response = s3Client.headObject(HeadObjectRequest.builder()
                    .bucket(properties.getBucket())
                    .key(objectKey)
                    .build());
            return Optional.of(new StoredObject(response.contentLength(), response.contentType()));
        } catch (S3Exception ex) {
            if (ex.statusCode() == 404) {
                return Optional.empty();
            }
            throw ex;
        }
    }

    @Override
    public byte[] getObjectBytes(String objectKey) {
        return s3Client.getObjectAsBytes(GetObjectRequest.builder()
                .bucket(properties.getBucket())
                .key(objectKey)
                .build()).asByteArray();
    }

    @Override
    public String quarantine(String sourceKey, String targetKey) {
        s3Client.copyObject(CopyObjectRequest.builder()
                .sourceBucket(properties.getBucket())
                .sourceKey(sourceKey)
                .destinationBucket(properties.getBucket())
                .destinationKey(targetKey)
                .build());
        s3Client.deleteObject(DeleteObjectRequest.builder()
                .bucket(properties.getBucket())
                .key(sourceKey)
                .build());
        return targetKey;
    }

}
```

### 🧒 What is this file? (Analogy)

 **"The storage adapter — the concrete implementation of `InvoiceStorage` using AWS SDK v2."**

 Six methods (5 from interface + `ensureBucket` for startup):
 - **`ensureBucket()`** — `@PostConstruct` runs at startup. Checks if bucket exists; if 404, creates it. **Auto-setup for local MinIO** — no manual bucket creation needed.
 - **`createUploadUrl(...)`** — signs a PUT URL.
 - **`createDownloadUrl(...)`** — signs a GET URL.
 - **`headObject(...)`** — reads metadata; returns `Optional.empty()` on 404.
 - **`getObjectBytes(...)`** — downloads bytes.
 - **`quarantine(source, target)`** — **copy + delete** in one method call (two S3 API calls).

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Component` | Spring bean. | "The storage adapter." |
| `private final S3Client s3Client;` | The S3 doer. | "The doer (for API calls)." |
| `private final S3Presigner s3Presigner;` | The URL signer. | "The signer (for presigned URLs)." |
| `private final InvoiceStorageProperties properties;` | Storage config. | "The storage settings." |
| `@PostConstruct void ensureBucket()` | Run at startup. | "Before anything else, make sure the bucket exists." |
| `s3Client.headBucket(...)` | Check if bucket exists. | "Ask: does the bucket exist?" |
| `catch (S3Exception ex) { if (ex.statusCode() == 404) { s3Client.createBucket(...); } else { throw ex; } }` | Create if 404, else rethrow. | "If 404, create it. Otherwise, real error." |
| `createUploadUrl(objectKey, contentType, expiry)` | Sign a PUT URL. | "Make a drop-box ticket." |
| `PutObjectRequest.builder().bucket(...).key(...).contentType(...).build()` | Build the PUT request. | "Set bucket, key, content type." |
| `PutObjectPresignRequest.builder().signatureDuration(expiry).putObjectRequest(put).build()` | Wrap in presign request. | "Sign it with this expiry." |
| `return s3Presigner.presignPutObject(...).url().toString();` | Get the URL. | "Return the presigned URL string." |
| `createDownloadUrl(...)` | Sign a GET URL. | "Make a pickup ticket." |
| `GetObjectRequest.builder()...` | Build the GET request. | "Set bucket, key." |
| `s3Presigner.presignGetObject(...).url().toString()` | Get the URL. | "Return the presigned GET URL." |
| `headObject(objectKey)` | Read metadata. | "What's the object's size + type?" |
| `s3Client.headObject(...)` | HEAD call. | "Ask the storage for metadata." |
| `return Optional.of(new StoredObject(response.contentLength(), response.contentType()));` | Return StoredObject. | "Wrap in StoredObject." |
| `catch (S3Exception ex) { if (ex.statusCode() == 404) return Optional.empty(); throw ex; }` | 404 → empty; else rethrow. | "Not found → empty. Other error → throw." |
| `getObjectBytes(objectKey)` | Download bytes. | "Give me the bytes." |
| `s3Client.getObjectAsBytes(...).asByteArray()` | Read all bytes. | "Read the whole object as a byte array." |
| `quarantine(sourceKey, targetKey)` | Copy + delete. | "Move the parcel to quarantine." |
| `s3Client.copyObject(...)` | Copy source → target. | "Copy the parcel." |
| `s3Client.deleteObject(...)` | Delete source. | "Delete the original." |
| `return targetKey;` | Return the new key. | "Return the new key (unchanged)." |

 **🧠 Forever memory hook:** *"6 methods. **`@PostConstruct ensureBucket`** runs once at startup. **Presign** makes URLs. **HEAD** reads metadata. **GET** reads bytes. **Quarantine** does copy+delete."*

 **🎯 Why `@PostConstruct ensureBucket()`?** Because **local MinIO starts empty** — no bucket. If the first test tries to upload, it would fail with "bucket does not exist." **`@PostConstruct` runs once after bean creation** — it checks for the bucket and creates it if missing. **Auto-setup.** For real AWS, the bucket would already exist (provisioned by IaC), so `headBucket` succeeds and nothing else happens. **The `ensureBucket` is a no-op in production, but critical for local MinIO dev.**

 **🎯 Why `headBucket` + `createBucket` and not just `createBucket`?** Because **`createBucket` fails if the bucket already exists** (in some S3-compatible stores). `headBucket` **checks first** — if it succeeds, skip creation. **Idempotent setup.** If you just called `createBucket` every time, you'd get "BucketAlreadyOwnedByYou" errors on subsequent startups.

 **🎯 Why `Optional<StoredObject>` returned by `headObject`?** Because **the object might not exist** — that's a legitimate state (client hasn't uploaded yet). `Optional.empty()` means "no object" (maps to `InvoiceUploadNotReadyException`). A **real error** (500 from S3, network error) would throw `S3Exception` — **not** hidden as empty. **This is the "optional vs error" distinction** — "not found" is not an error, it's a state. **Clean API.**

 **🎯 Why `quarantine` does copy-then-delete in one method?** Because **the caller wants both to happen atomically (logically)**. Splitting into `copyObject` + `deleteObject` as separate `InvoiceStorage` methods would let the caller forget the delete. **Bundled, the API enforces "move, not copy".** If you just copied, the original would still be at `uploads/` — **a subtle security hole** (someone could download the quarantined file if they had the old URL). **Delete the original is essential.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/StoredObject.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/StoredObject.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/storage/StoredObject.java`

```java
package com.example.ecommerce.invoice.storage;

public record StoredObject(long sizeBytes, String contentType) {
}
```

### 🧒 What is this file? (Analogy)

 **"The HEAD metadata record — 2 fields: size + content type."**

 When `headObject` returns metadata, it wraps it in this record. **The `InvoiceService` uses these two fields** for the first two validation checks.

 **🧠 Forever memory hook:** *"StoredObject = 2 fields: sizeBytes, contentType."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/CorrelationIdFilter.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/CorrelationIdFilter.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/CorrelationIdFilter.java`

```java
package com.example.ecommerce.invoice.web;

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

 **"The parcel tagger — identical to all prior services."**

 `currentCorrelationId()` is used by `InvoiceService` (to store the correlation ID in the invoice) and `ProblemDetailsExceptionHandler` (to include it in error slips).

 **🧠 Forever memory hook:** *"Same filter, same method, five services."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/PlatformHealthController.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/PlatformHealthController.java`

Full path from application repository root:
`services/invoice-service/src/main/java/com/example/ecommerce/invoice/web/PlatformHealthController.java`

```java
package com.example.ecommerce.invoice.web;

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

 **"The heartbeat lamp (live) and the readiness lamp (ready) — identical to all prior services."**

 `/health/live` → always `UP`. `/health/ready` → `SELECT 1` against PostgreSQL → `UP` (200) or `DOWN` (503). **Note: `/health/ready` does NOT check storage connectivity** — only the DB. **Honest: the storage check is deferred** (the storage is checked on `complete`, not on `/health/ready`).

 **🧠 Forever memory hook:** *"`/live` = process alive. `/ready` = DB reachable. **Storage check not on ready** — deferred."*

---

# 5. Test Source Files — 🔍 The Quality Inspector's Checklist

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/FileValidationTest.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/FileValidationTest.java`

Full path from application repository root:
`services/invoice-service/src/test/java/com/example/ecommerce/invoice/FileValidationTest.java`

```java
package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.service.FileValidation;
import org.junit.jupiter.api.Test;

import java.nio.charset.StandardCharsets;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertTrue;

class FileValidationTest {
    @Test
    void validatesMagicBytesAndSha256() {
        byte[] pdf = "%PDF-1.4 proof".getBytes(StandardCharsets.US_ASCII);
        byte[] png = new byte[] {(byte) 0x89, 0x50, 0x4E, 0x47, 0x0D, 0x0A, 0x1A, 0x0A, 1};
        byte[] jpeg = new byte[] {(byte) 0xFF, (byte) 0xD8, (byte) 0xFF, 1};
        byte[] text = "not-a-pdf".getBytes(StandardCharsets.US_ASCII);

        assertTrue(FileValidation.magicBytesMatch("application/pdf", pdf));
        assertTrue(FileValidation.magicBytesMatch("image/png", png));
        assertTrue(FileValidation.magicBytesMatch("image/jpeg", jpeg));
        assertFalse(FileValidation.magicBytesMatch("application/pdf", text));
        assertFalse(FileValidation.magicBytesMatch("text/plain", pdf));
        assertEquals(64, FileValidation.sha256Hex(pdf).length());
        assertEquals(FileValidation.sha256Hex(pdf), FileValidation.sha256Hex(pdf));
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The unit test for `FileValidation` — pure logic, no database, no storage, no HTTP. 7 assertions."**

 - **True checks:** PDF magic ✓, PNG magic ✓, JPEG magic ✓
 - **False checks:** text bytes declared as PDF ✗, PDF bytes declared as `text/plain` (unknown type) ✗
 - **SHA-256 checks:** length = 64, deterministic (same input → same output)

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `byte[] pdf = "%PDF-1.4 proof".getBytes(...)` | A minimal PDF. | "Fake PDF bytes — starts with `%PDF-`." |
| `byte[] png = new byte[] {...}` | A minimal PNG. | "Fake PNG bytes — starts with the 8-byte signature." |
| `byte[] jpeg = new byte[] {...}` | A minimal JPEG. | "Fake JPEG bytes — starts with `0xFF 0xD8 0xFF`." |
| `byte[] text = "not-a-pdf".getBytes(...)` | Plain text. | "Not a PDF — just text." |
| `assertTrue(magicBytesMatch("application/pdf", pdf))` | PDF passes. | "PDF bytes are a PDF." |
| `assertTrue(magicBytesMatch("image/png", png))` | PNG passes. | "PNG bytes are a PNG." |
| `assertTrue(magicBytesMatch("image/jpeg", jpeg))` | JPEG passes. | "JPEG bytes are a JPEG." |
| `assertFalse(magicBytesMatch("application/pdf", text))` | Text is not PDF. | "Text bytes are not a PDF." |
| `assertFalse(magicBytesMatch("text/plain", pdf))` | PDF declared as text → false. | "Unknown content type → always false." |
| `assertEquals(64, sha256Hex(pdf).length())` | SHA-256 = 64 chars. | "Fingerprint is 64 chars." |
| `assertEquals(sha256Hex(pdf), sha256Hex(pdf))` | Deterministic. | "Same input → same output." |

 **🧠 Forever memory hook:** *"7 assertions: 3 true (PDF/PNG/JPEG), 2 false (wrong bytes / unknown type), 2 SHA-256 (length + determinism)."*

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

Full path from application repository root:
`services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java`

```java
package com.example.ecommerce.invoice;

import com.example.ecommerce.invoice.service.FileValidation;
import com.jayway.jsonpath.JsonPath;
import org.junit.jupiter.api.AfterAll;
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
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.nio.charset.StandardCharsets;
import java.time.Duration;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
class InvoiceServiceIntegrationTests {
    static final String MINIO_IMAGE =
            "cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a";
    static final String BUCKET = "invoice-documents";

    private static final class MinioContainer extends GenericContainer<MinioContainer> {
        MinioContainer(DockerImageName image) {
            super(image);
            addEnv("MINIO_ROOT_USER", "minioadmin");
            addEnv("MINIO_ROOT_PASSWORD", "minioadmin");
            setCommand("server", "/tmp/data", "--address", ":9000", "--console-address", ":9001");
            addExposedPort(9000);
            setWaitStrategy(Wait.forHttp("/minio/health/live").forPort(9000)
                    .withStartupTimeout(Duration.ofSeconds(60)));
        }
    }

    static final PostgreSQLContainer POSTGRES =
            new PostgreSQLContainer(DockerImageName.parse("postgres:18.7"));
    static final MinioContainer MINIO = new MinioContainer(DockerImageName.parse(MINIO_IMAGE));

    static {
        POSTGRES.start();
        MINIO.start();
    }

    @DynamicPropertySource
    static void externalProperties(DynamicPropertyRegistry registry) {
        registry.add("spring.datasource.url", POSTGRES::getJdbcUrl);
        registry.add("spring.datasource.username", POSTGRES::getUsername);
        registry.add("spring.datasource.password", POSTGRES::getPassword);
        registry.add("ecommerce.invoices.storage.endpoint",
                () -> "http://127.0.0.1:" + MINIO.getMappedPort(9000));
        registry.add("ecommerce.invoices.storage.region", () -> "us-east-1");
        registry.add("ecommerce.invoices.storage.access-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.secret-key", () -> "minioadmin");
        registry.add("ecommerce.invoices.storage.bucket", () -> BUCKET);
        registry.add("ecommerce.invoices.storage.presign-ttl", () -> "PT10M");
        registry.add("ecommerce.invoices.storage.max-size-bytes", () -> "10485760");
    }

    @AfterAll
    static void stopContainers() {
        MINIO.close();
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
    void uploadRequestCompleteDownloadLifecycleAndIdempotencyWork() throws Exception {
        byte[] bytes = "%PDF-1.4 synthetic invoice proof".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        String requestBody = uploadBody("ord_inv_1", "invoice.pdf", "application/pdf", bytes.length, sha256);

        HttpResponse<String> uploadRequest = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-1", requestBody);
        assertEquals(201, uploadRequest.statusCode(), uploadRequest.body());
        String invoiceId = JsonPath.read(uploadRequest.body(), "$.invoiceId");
        String objectKey = JsonPath.read(uploadRequest.body(), "$.objectKey");
        String uploadUrl = JsonPath.read(uploadRequest.body(), "$.uploadUrl");
        assertTrue(invoiceId.startsWith("inv_"));
        assertEquals("UPLOAD_REQUESTED", JsonPath.read(uploadRequest.body(), "$.status"));
        assertTrue(objectKey.startsWith("uploads/" + invoiceId + "/"));
        assertNotNull(uploadUrl);
        assertEquals("corr-inv-1", uploadRequest.headers().firstValue("X-Correlation-Id").orElse(null));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.upload_requested.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> replay = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-2", requestBody);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(invoiceId, JsonPath.read(replay.body(), "$.invoiceId"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM invoices WHERE order_id = 'ord_inv_1'", Integer.class));

        HttpResponse<String> conflict = post("/v1/invoices/upload-requests", "up-inv-1", "corr-inv-3",
                uploadBody("ord_inv_1", "invoice.pdf", "application/pdf", bytes.length, "0".repeat(64)));
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));

        HttpResponse<String> putResponse = putPresigned(uploadUrl, bytes, "application/pdf");
        assertEquals(200, putResponse.statusCode(), putResponse.body());

        HttpResponse<String> complete = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-inv-1", "corr-inv-4");
        assertEquals(200, complete.statusCode(), complete.body());
        assertEquals("PROCESSED", JsonPath.read(complete.body(), "$.status"));
        assertNotNull(JsonPath.read(complete.body(), "$.processedAt"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, invoiceId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> completeReplay = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-inv-2", "corr-inv-5");
        assertEquals(200, completeReplay.statusCode(), completeReplay.body());
        assertEquals("PROCESSED", JsonPath.read(completeReplay.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, invoiceId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.processed.v1'
                """, Integer.class, invoiceId));

        HttpResponse<String> fetched = get("/v1/invoices/" + invoiceId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("PROCESSED", JsonPath.read(fetched.body(), "$.status"));
        assertEquals("invoice.pdf", JsonPath.read(fetched.body(), "$.fileName"));

        HttpResponse<String> download = get("/v1/invoices/" + invoiceId + "/download-url");
        assertEquals(200, download.statusCode(), download.body());
        String downloadUrl = JsonPath.read(download.body(), "$.downloadUrl");
        HttpResponse<byte[]> downloaded = client.send(
                HttpRequest.newBuilder(URI.create(downloadUrl)).timeout(Duration.ofSeconds(10)).GET().build(),
                HttpResponse.BodyHandlers.ofByteArray());
        assertEquals(200, downloaded.statusCode());
        assertEquals(sha256, FileValidation.sha256Hex(downloaded.body()));
    }

    @Test
    void invalidMagicBytesAndChecksumMoveObjectToQuarantine() throws Exception {
        byte[] notPdf = "this is not a pdf".getBytes(StandardCharsets.US_ASCII);
        String badMagicSha = FileValidation.sha256Hex(notPdf);
        HttpResponse<String> badMagicRequest = post("/v1/invoices/upload-requests", "up-quar-1", "corr-quar-1",
                uploadBody("ord_inv_quar_1", "bad.pdf", "application/pdf", notPdf.length, badMagicSha));
        assertEquals(201, badMagicRequest.statusCode(), badMagicRequest.body());
        String badMagicId = JsonPath.read(badMagicRequest.body(), "$.invoiceId");
        String badMagicUrl = JsonPath.read(badMagicRequest.body(), "$.uploadUrl");
        assertEquals(200, putPresigned(badMagicUrl, notPdf, "application/pdf").statusCode());
        HttpResponse<String> badMagicComplete = postNoBody("/v1/invoices/" + badMagicId + "/complete",
                "complete-quar-1", "corr-quar-2");
        assertEquals(200, badMagicComplete.statusCode(), badMagicComplete.body());
        assertEquals("QUARANTINED", JsonPath.read(badMagicComplete.body(), "$.status"));
        assertEquals("MAGIC_BYTES_MISMATCH", JsonPath.read(badMagicComplete.body(), "$.failureReason"));
        String quarantinedKey = JsonPath.read(badMagicComplete.body(), "$.objectKey");
        assertTrue(quarantinedKey.startsWith("quarantine/"));
        assertEquals(0, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM documents WHERE invoice_id = ?", Integer.class, badMagicId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'invoices.invoice.failed.v1'
                """, Integer.class, badMagicId));
        String failedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'invoices.invoice.failed.v1'
                """, String.class, badMagicId);
        assertTrue(failedPayload.contains("MAGIC_BYTES_MISMATCH"));
        assertTrue(failedPayload.contains("quarantine/"));

        HttpResponse<String> downloadNotReady = get("/v1/invoices/" + badMagicId + "/download-url");
        assertEquals(409, downloadNotReady.statusCode(), downloadNotReady.body());
        assertEquals("INVOICE_NOT_READY", JsonPath.read(downloadNotReady.body(), "$.code"));

        byte[] goodPdf = "%PDF-1.7 valid bytes".getBytes(StandardCharsets.US_ASCII);
        HttpResponse<String> checksumRequest = post("/v1/invoices/upload-requests", "up-quar-2", "corr-quar-3",
                uploadBody("ord_inv_quar_2", "wrong-sha.pdf", "application/pdf", goodPdf.length, "a".repeat(64)));
        assertEquals(201, checksumRequest.statusCode(), checksumRequest.body());
        String checksumId = JsonPath.read(checksumRequest.body(), "$.invoiceId");
        String checksumUrl = JsonPath.read(checksumRequest.body(), "$.uploadUrl");
        assertEquals(200, putPresigned(checksumUrl, goodPdf, "application/pdf").statusCode());
        HttpResponse<String> checksumComplete = postNoBody("/v1/invoices/" + checksumId + "/complete",
                "complete-quar-2", "corr-quar-4");
        assertEquals(200, checksumComplete.statusCode(), checksumComplete.body());
        assertEquals("QUARANTINED", JsonPath.read(checksumComplete.body(), "$.status"));
        assertEquals("CHECKSUM_MISMATCH", JsonPath.read(checksumComplete.body(), "$.failureReason"));
    }

    @Test
    void missingUploadValidationNotFoundAndHealthContractsWork() throws Exception {
        byte[] bytes = "%PDF-1.4 missing upload".getBytes(StandardCharsets.US_ASCII);
        String sha256 = FileValidation.sha256Hex(bytes);
        HttpResponse<String> uploadRequest = post("/v1/invoices/upload-requests", "up-missing-1", "corr-missing-1",
                uploadBody("ord_inv_missing_1", "missing.pdf", "application/pdf", bytes.length, sha256));
        assertEquals(201, uploadRequest.statusCode(), uploadRequest.body());
        String invoiceId = JsonPath.read(uploadRequest.body(), "$.invoiceId");
        HttpResponse<String> complete = postNoBody("/v1/invoices/" + invoiceId + "/complete",
                "complete-missing-1", "corr-missing-2");
        assertEquals(409, complete.statusCode(), complete.body());
        assertEquals("INVOICE_UPLOAD_NOT_READY", JsonPath.read(complete.body(), "$.code"));

        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/invoices/upload-requests"))
                .header("Content-Type", "application/json")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(uploadBody(
                        "ord_x", "x.pdf", "application/pdf", bytes.length, sha256)))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = post("/v1/invoices/upload-requests", "up-invalid-1", "corr-invalid-1", """
                {"orderId":"","fileName":"bad name","contentType":"text/plain","sizeBytes":0,"sha256":"short"}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unsupportedType = post("/v1/invoices/upload-requests", "up-invalid-2", "corr-invalid-2",
                uploadBody("ord_inv_x", "file.txt", "text/plain", 5, "b".repeat(64)));
        assertEquals(400, unsupportedType.statusCode(), unsupportedType.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(unsupportedType.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/invoices/inv_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("INVOICE_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("invoice-service"));
    }

    private static String uploadBody(String orderId, String fileName, String contentType, long size, String sha256) {
        return """
                {"orderId":"%s","fileName":"%s","contentType":"%s","sizeBytes":%d,"sha256":"%s"}
                """.formatted(orderId, fileName, contentType, size, sha256);
    }

    private HttpResponse<String> putPresigned(String url, byte[] bytes, String contentType) throws Exception {
        HttpRequest request = HttpRequest.newBuilder(URI.create(url))
                .header("Content-Type", contentType)
                .timeout(Duration.ofSeconds(10))
                .PUT(HttpRequest.BodyPublishers.ofByteArray(bytes))
                .build();
        return client.send(request, HttpResponse.BodyHandlers.ofString());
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

 **"The inspector's big three-question checklist — with a REAL PostgreSQL AND a REAL MinIO started by Testcontainers."**

 Three test methods:
 1. **`uploadRequestCompleteDownloadLifecycleAndIdempotencyWork`** — **The long test.** Upload request (201) → replay (same invoice) → conflict (different body → 409) → PUT to presigned URL → complete → PROCESSED → replay complete → fetch → download URL → download bytes → SHA-256 matches.
 2. **`invalidMagicBytesAndChecksumMoveObjectToQuarantine`** — **The quarantine test.** Upload fake PDF (text bytes) → PUT → complete → QUARANTINED with `MAGIC_BYTES_MISMATCH` → check quarantine object key → check no documents row → check failed outbox event → download URL returns 409. Then upload good PDF with wrong SHA-256 → PUT → complete → QUARANTINED with `CHECKSUM_MISMATCH`.
 3. **`missingUploadValidationNotFoundAndHealthContractsWork`** — Complete without upload (409) → missing header (400) → invalid body (400) → unsupported content type (400) → not found invoice (404) → live/ready/info (200).

### 🧒 How the MinIO + PostgreSQL containers are set up

 **🧒 Kid explanation:** "The `MinioContainer` class is a **custom inner class** extending `GenericContainer<MinioContainer>` — because there's **no official MinIO Testcontainers module**, so we configure it manually:
 - **Image** = the pinned Chainguard MinIO digest.
 - **Env** = `MINIO_ROOT_USER=minioadmin`, `MINIO_ROOT_PASSWORD=minioadmin`.
 - **Command** = `server /tmp/data --address ":9000" --console-address ":9001"`.
 - **Exposed port** = 9000 (the S3 API port).
 - **Wait strategy** = `Wait.forHttp("/minio/health/live").forPort(9000)` — **wait until MinIO's health endpoint responds** before tests run.

 **`static { POSTGRES.start(); MINIO.start(); }`** starts both containers **once** before any test. **`@DynamicPropertySource`** wires the container URLs + credentials into Spring. **`@AfterAll`** closes both after the test class finishes. **One PostgreSQL + one MinIO, shared by all three tests.**"

### 🧒 Line-by-line explanation of the star test 1 (highlights)

| Line | What it means | Kid explanation |
|---|---|---|
| `byte[] bytes = "%PDF-1.4 synthetic invoice proof".getBytes(US_ASCII)` | Minimal valid PDF bytes. | "Make a tiny PDF." |
| `String sha256 = FileValidation.sha256Hex(bytes)` | Compute fingerprint. | "Compute SHA-256." |
| `uploadRequest = post(..., requestBody)` | POST upload request. | "Ask for a drop-box ticket." |
| `assertEquals(201, ...)` | 201 CREATED. | "Ticket issued." |
| `invoiceId.startsWith("inv_")` | Prefix check. | "Invoice ID starts with `inv_`." |
| `status == "UPLOAD_REQUESTED"` | Initial status. | "Traffic light = UPLOAD_REQUESTED." |
| `objectKey.startsWith("uploads/" + invoiceId + "/")` | Object key shape. | "Object key starts with `uploads/inv_.../`." |
| `assertNotNull(uploadUrl)` | Presigned URL present. | "The ticket is there." |
| `assertEquals(1, count outbox upload_requested)` | One upload_requested event. | "One carbon-copy note." |
| `replay = post(...same...)` | Retry. | "Ask again." |
| `assertEquals(invoiceId, replay.invoiceId)` | Same invoice. | "Same invoice — no duplicate." |
| `conflict = post(...different sha256...)` | Same key, different body. | "Same receipt, different file." |
| `assertEquals(409, ...)` | 409. | "Conflict!" |
| `assertEquals("IDEMPOTENCY_KEY_REUSED", ...)` | Error code. | "Correct code." |
| `putResponse = putPresigned(uploadUrl, bytes, "application/pdf")` | **PUT directly to MinIO.** | "**Drop the parcel at the drop-box.**" |
| `assertEquals(200, putResponse.statusCode())` | PUT succeeded. | "Parcel dropped." |
| `complete = postNoBody(.../complete)` | Call complete. | "Ask the clerk to inspect." |
| `assertEquals("PROCESSED", ...)` | Status PROCESSED. | "Parcel accepted." |
| `assertNotNull(processedAt)` | Timestamp set. | "Accepted time set." |
| `assertEquals(1, count documents)` | One document row. | "One entry on the records shelf." |
| `assertEquals(1, count outbox processed.v1)` | One processed event. | "One processed note." |
| `completeReplay = postNoBody(...)` | Retry complete. | "Retry complete." |
| `assertEquals("PROCESSED", ...)` | Still PROCESSED. | "Idempotent." |
| `assertEquals(1, count documents)` | Still one. | "No duplicate document." |
| `fetched = get(...)` | Fetch invoice. | "Check it." |
| `download = get(.../download-url)` | Get download URL. | "Ask for a pickup ticket." |
| `downloadUrl = JsonPath.read(download.body(), "$.downloadUrl")` | Extract URL. | "Grab the URL." |
| `downloaded = client.send(GET downloadUrl, BodyHandlers.ofByteArray())` | **GET directly from MinIO.** | "**Pick up the parcel from storage.**" |
| `assertEquals(200, downloaded.statusCode())` | GET succeeded. | "Parcel picked up." |
| `assertEquals(sha256, FileValidation.sha256Hex(downloaded.body()))` | **SHA-256 matches.** | "**The parcel is the same one we dropped off.**" |

### 🧒 The quarantine test — highlights

- **Fake PDF** (text bytes): Upload request → PUT → complete → `QUARANTINED` with `MAGIC_BYTES_MISMATCH` → check `objectKey` starts with `quarantine/` → check no documents row → check failed outbox → check download returns 409.
- **Wrong checksum**: Upload request with expected sha256 = `"a".repeat(64)` (fake) → PUT **valid PDF** → complete → `QUARANTINED` with `CHECKSUM_MISMATCH`.

 **🧠 Forever memory hook:** *"3 tests: lifecycle (long, happy path), quarantine (bad magic + bad checksum), validation+health (errors). **Two containers: PostgreSQL + MinIO. Real presigned PUT/GET in every test.**"*

 **🎯 Why a REAL MinIO and not a mock?** Because **presigned URLs are hard to test with mocks** — you need the actual signing algorithm, actual HTTP PUT/GET, actual HEAD responses. **A mock would let the test pass without proving the actual signing works.** Testcontainers MinIO runs the **exact same MinIO binary** you'd use locally. **Real proof.**

 **🎯 Why pin the MinIO image by digest (`@sha256:...`)?** Because **image tags like `:latest` move over time** — today `latest` is X, tomorrow it's Y. **A digest is the exact image hash** — never changes. **Tests are reproducible** — the same MinIO version every time. **This is supply-chain security** — no surprise image swap.

 **🎯 Why `Wait.forHttp("/minio/health/live")`?** Because **MinIO takes a few seconds to start**. Without a wait strategy, the tests would run **before MinIO is ready** and fail with "connection refused." The wait strategy **polls `/minio/health/live` until 200** — then tests run. **Robust startup.**

 **🎯 Why does the test use `putPresigned(uploadUrl, bytes, "application/pdf")` instead of `post(...)` to upload bytes?** Because **the whole point of presigned URLs is that the client uploads DIRECTLY to storage** — not through the invoice-service. The test **mirrors real client behavior** — it sends bytes to MinIO, not to the invoice-service. **If you sent bytes to the invoice-service, you'd be testing the wrong architecture.**

---

# 6. Wrapper Files and Generated Lock Files — 🔑 The Golden Key, Again

Copy wrapper files from an existing verified service:

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"

mkdir -p "$APP_ROOT/services/invoice-service/gradle/wrapper"
cp "$APP_ROOT/services/payment-service/gradlew" "$APP_ROOT/services/invoice-service/gradlew"
cp "$APP_ROOT/services/payment-service/gradlew.bat" "$APP_ROOT/services/invoice-service/gradlew.bat"
cp "$APP_ROOT/services/payment-service/gradle/wrapper/gradle-wrapper.jar" \
   "$APP_ROOT/services/invoice-service/gradle/wrapper/gradle-wrapper.jar"
chmod +x "$APP_ROOT/services/invoice-service/gradlew"
```

### 🧒 What are these commands? (Analogy)

 **"The 'copy the golden key from the money counter to the office' commands."**

 Same as prior guides. Copy from `payment-service` (the most recently verified service). **`chmod +x` gives the Unix script permission to run.**

The wrapper properties file shown above pins:

```text
Gradle 9.9.4
SHA-256: b2e9488498a2495d12f499d55c9a16fc48b1961ef051d384e13276e333de9f9b
```

### 🧒 Same golden key, same fingerprint

 **"All five shops use Gradle 9.9.4 and check its fingerprint `b2e948...`. The family promise — no drift."**

Generate and commit lock files by running the first build with `--write-locks`:

```text
services/invoice-service/gradle.lockfile
services/invoice-service/settings-gradle.lockfile
```

### 🧒 The lockfile photos

 **"Photos of every dependency version. Committed to Git. Next time, Gradle uses the exact same versions — no surprises."**

---

# 7. Pre-Build Sanity Checks — 🚦 The Pre-Flight Checklist

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"

test -s "$APP_ROOT/services/invoice-service/settings.gradle"
test -s "$APP_ROOT/services/invoice-service/build.gradle"
test -s "$APP_ROOT/services/invoice-service/src/main/resources/db/migration/V1__create_invoices_schema.sql"
test -s "$APP_ROOT/services/invoice-service/src/test/java/com/example/ecommerce/invoice/InvoiceServiceIntegrationTests.java"
grep -q "includeBuild('../../build-logic')" "$APP_ROOT/services/invoice-service/settings.gradle"
grep -q "create('libs')" "$APP_ROOT/services/invoice-service/settings.gradle"
grep -q "aws-sdk-s3" "$APP_ROOT/gradle/libs.versions.toml"
grep -q "testcontainers-core" "$APP_ROOT/gradle/libs.versions.toml"
```

All `settings.gradle` files must be non-empty. Do not create tests under `src/main/test`.

### 🧒 What each check proves

| Check | What it proves | Kid explanation |
|---|---|---|
| `test -s settings.gradle` | Exists, non-empty. | "The office cover page has stuff." |
| `test -s build.gradle` | Same. | "The to-do card has stuff." |
| `test -s V1__...sql` | Migration file exists. | "The librarian's sheet is there." |
| `test -s ...Tests.java` | Test file exists in **right** path. | "The inspector's checklist is in the right drawer." |
| `grep -q includeBuild(...)` | Links the rulebook. | "Cover page links the rulebook." |
| `grep -q create('libs')` | Creates the `libs` catalog. | "Cover page creates the parts list." |
| `grep -q aws-sdk-s3` | S3 module in parts list. | "Parts list has the storage driver." |
| `grep -q testcontainers-core` | Testcontainers core in parts list. | "Parts list has the generic container box." |

 **🧠 Forever memory hook:** *"Four files must be non-empty, two links must exist, two new parts must be present."*

---

# 8. Complete Validation Commands — 🎬 The Grand Performance

Set Temurin 21 and run from the invoice-service directory:

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/invoice-service"

java -version
./gradlew --no-daemon --console=plain --version
./gradlew --no-daemon --console=plain --write-locks clean build
```

Docker must be running because Testcontainers starts PostgreSQL `18.7` and the pinned MinIO image (`cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a`). If the image is not present locally, Docker must be able to pull it from `cgr.dev`.

 **🧒 Kid explanation of the commands:**
 - **`export JAVA_HOME=...`** — "Use this Java."
 - **`cd .../invoice-service`** — "Go into the office."
 - **`java -version`** — "Confirm Java 21."
 - **`./gradlew --version`** — "Confirm Gradle 9.9.4."
 - **`./gradlew --write-locks clean build`** — "Turn the golden key, take the photos, clean the room, build everything."
 - **"Docker must be running"** — "Turn on the magic box host. Testcontainers needs Docker to start PostgreSQL + MinIO."
 - **"cgr.dev reachable"** — "The MinIO image comes from Chainguard's registry. If you don't have it locally, Docker pulls it."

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

FileValidationTest > validatesMagicBytesAndSha256() PASSED
InvoiceServiceIntegrationTests > missingUploadValidationNotFoundAndHealthContractsWork() PASSED
InvoiceServiceIntegrationTests > invalidMagicBytesAndChecksumMoveObjectToQuarantine() PASSED
InvoiceServiceIntegrationTests > uploadRequestCompleteDownloadLifecycleAndIdempotencyWork() PASSED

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

Run repository root automation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all five services build and test successfully.

 **🧒 Kid translation:** "Walk to the front door. Check all five golden keys. Build all five shops. Test all five shops. **Everyone must be green.**"

## Manual Local Run and Smoke Test

Start MinIO and PostgreSQL 18.7:

```bash
docker run --rm -d --name ecom-invoice-minio \
  -p 127.0.0.1:19000:9000 -p 127.0.0.1:19001:9001 \
  -e MINIO_ROOT_USER=minioadmin -e MINIO_ROOT_PASSWORD=minioadmin \
  cgr.dev/chainguard/minio@sha256:3d31f083d667321d205e35b7aa3cb924677b65428b52843d158a38c2a204070a \
  server /tmp/data --address ":9000" --console-address ":9001"

docker run --rm -d --name ecom-invoice-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=invoices -e POSTGRES_USER=invoices -e POSTGRES_PASSWORD=invoices \
  postgres:18.7
```

### 🧒 What each `docker run` does

 **MinIO command:**
 - `-p 127.0.0.1:19000:9000` — "Expose MinIO's internal port 9000 as **host port 19000** (the S3 API port)."
 - `-p 127.0.0.1:19001:9001` — "Expose the **console** on host port 19001 (not needed for API, but useful to browse)."
 - `-e MINIO_ROOT_USER=minioadmin` — "MinIO username."
 - `-e MINIO_ROOT_PASSWORD=minioadmin` — "MinIO password."
 - `server /tmp/data --address ":9000" --console-address ":9001"` — "Start MinIO server with data in `/tmp/data`, API on 9000, console on 9001."

 **Postgres command:**
 - `-p 127.0.0.1:5432:5432` — "Expose Postgres on host port 5432."
 - `-e POSTGRES_DB=invoices` — "Database name."
 - `-e POSTGRES_USER=invoices` — "Username."
 - `-e POSTGRES_PASSWORD=invoices` — "Password."

Run service (terminal 1):

```bash
cd "$APP_ROOT/services/invoice-service"
DB_URL=jdbc:postgresql://localhost:5432/invoices \
DB_USERNAME=invoices \
DB_PASSWORD=invoices \
INVOICE_STORAGE_ENDPOINT=http://127.0.0.1:19000 \
INVOICE_STORAGE_BUCKET=invoice-documents \
INVOICE_STORAGE_ACCESS_KEY=minioadmin \
INVOICE_STORAGE_SECRET_KEY=minioadmin \
./gradlew --no-daemon bootRun
```

### 🧒 What each env var does

| Env var | Meaning | Kid explanation |
|---|---|---|
| `DB_URL` | Database URL. | "Where's the database?" |
| `DB_USERNAME` | DB user. | "DB username." |
| `DB_PASSWORD` | DB password. | "DB password." |
| `INVOICE_STORAGE_ENDPOINT` | MinIO URL. | "Where's the storage room?" |
| `INVOICE_STORAGE_BUCKET` | Bucket name. | "Which bucket?" |
| `INVOICE_STORAGE_ACCESS_KEY` | Storage username. | "Storage username." |
| `INVOICE_STORAGE_SECRET_KEY` | Storage password. | "Storage password." |

Create a small synthetic PDF and compute checksum/size on macOS:

```bash
printf '%%PDF-1.4 synthetic invoice proof' > synthetic-invoice.pdf
SHA=$(shasum -a 256 synthetic-invoice.pdf | awk '{print $1}')
SIZE=$(wc -c < synthetic-invoice.pdf | tr -d ' ')

curl -i -X POST http://localhost:8080/v1/invoices/upload-requests \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-invoice-001' \
  -H 'X-Correlation-Id: local-invoice-1' \
  -d "{\"orderId\":\"ord_demo_001\",\"fileName\":\"synthetic-invoice.pdf\",\"contentType\":\"application/pdf\",\"sizeBytes\":$SIZE,\"sha256\":\"$SHA\"}"
```

Expected: HTTP `201`, `invoiceId` starting `inv_`, `objectKey` starting `uploads/`, `uploadUrl`.
Then PUT the file to the returned `uploadUrl` and call complete:

```bash
curl -i -X PUT '<UPLOAD_URL>' \
  -H 'Content-Type: application/pdf' \
  --data-binary @synthetic-invoice.pdf

curl -i -X POST http://localhost:8080/v1/invoices/<INVOICE_ID>/complete \
  -H 'Idempotency-Key: demo-complete-001' \
  -H 'X-Correlation-Id: local-invoice-2'

curl -i http://localhost:8080/v1/invoices/<INVOICE_ID>
curl -i http://localhost:8080/v1/invoices/<INVOICE_ID>/download-url
```

Verify outbox rows:

```bash
docker exec -i ecom-invoice-postgres psql -U invoices -d invoices -c \
  "select event_type, aggregate_id, published_at from outbox order by created_at;"
```

Cleanup:

```bash
docker rm -f ecom-invoice-postgres ecom-invoice-minio
```

### 🧒 Kid explanation of the smoke test

 **🧒 Step-by-step:**
 1. **"Turn on two boxes."** MinIO (storage) on port 19000, Postgres on port 5432.
 2. **"Open the office."** `bootRun` with **seven** env vars — the office now knows where its storage and database are.
 3. **"Make a tiny PDF."** `printf` writes a 5-byte-magic PDF. `shasum` computes SHA-256. `wc -c` gives size. **Three variables `$SHA`, `$SIZE` we plug into the JSON.**
 4. **"Ask for a drop-box ticket."** `curl -X POST /upload-requests` → returns `inv_...`, `uploads/inv_.../synthetic-invoice.pdf`, `uploadUrl`.
 5. **"Drop the parcel."** `curl -X PUT '<UPLOAD_URL>' --data-binary @synthetic-invoice.pdf` → the bytes go **directly** to MinIO (not through the service!). **200 OK.**
 6. **"Ask the clerk to inspect."** `curl -X POST /.../complete` → returns `PROCESSED` with `processedAt`.
 7. **"Check the invoice."** `curl /v1/invoices/<id>` → shows `PROCESSED`.
 8. **"Ask for a pickup ticket."** `curl /.../download-url` → returns `downloadUrl`.
 9. **"Peek in the out-tray."** `psql -c "select event_type, aggregate_id, published_at from outbox"` → shows `upload_requested.v1` + `processed.v1`. **Both `published_at = NULL`** — still in the out-tray.

 **🧠 Forever memory hook:** *"Start storage + DB → open office → make PDF → ask for ticket → drop parcel → ask to inspect → check → get pickup ticket → peek in out-tray."* Nine steps.

## Optional Docker Build (from repository root)

```bash
cd "$APP_ROOT"
docker build -f services/invoice-service/Dockerfile -t ecom-invoice-service:dev .
```

Temurin image tags are not yet digest-pinned; verify and record digests before treating Docker build as course evidence.

 **🧒 Kid explanation:** "Build the shipping box. **Not yet trusted** until we pin the base image digests (the fingerprints of the JDK and JRE images)."

---

# 9. Reusable Pattern for the Remaining Services — 🧰 The Family's Recipe Book

Status after this reference:

| Service | Store / migration | Package root | Key events / scope |
|---|---|---|---|
| `catalog-service` | DynamoDB table `ecom-catalog-<env>`; IaC + data scripts, **no Flyway** | `com.example.ecommerce.catalog` | Bootstrap skeleton done; next slice Product API, conditional SKU uniqueness, outbox, `catalog.product.created/updated/archived.v1` |
| `order-service` | PostgreSQL `orders`, Flyway | `com.example.ecommerce.order` | First slice reference done: create/get/cancel order + outbox |
| `inventory-service` | PostgreSQL `inventory`, Flyway | `com.example.ecommerce.inventory` | First slice reference done: stock, HELD reservations, commit/release, adjustments, outbox, concurrency proof |
| `payment-service` | PostgreSQL `payments`, Flyway | `com.example.ecommerce.payment` | First slice reference done: synthetic provider ACL, authorize/capture/refund, webhook verify/dedup, outbox |
| `invoice-service` | PostgreSQL `invoices` + S3-compatible object storage, Flyway | `com.example.ecommerce.invoice` | **This reference:** presigned upload, complete validation/quarantine, documents metadata, download URL, outbox |
| `audit-service` | PostgreSQL `audit` monthly partitions, Flyway | `com.example.ecommerce.audit` | **NEXT PENDING:** append-only `audit_records`, consumer of all business topics, no write API; archive deferred |
| `notification-service` | PostgreSQL `notifications`, Flyway | `com.example.ecommerce.notification` | **PENDING after audit:** delivery attempts/retries; `notifications.notification.sent/failed.v1`; synthetic contact table |
| `analytics-service` | PostgreSQL read models, Flyway | `com.example.ecommerce.analytics` | **PENDING after notification:** read-only query API; Flink owns projections; no direct consumer in Flink profile |

### 🧒 Kid translation of the table

 **🧒 The family has 8 shops total. Here's the plan:**
 - **catalog-service** (guide 01, done) — toy catalogue. Uses **DynamoDB**, no Flyway.
 - **order-service** (guide 02, done) — ordering. Uses **PostgreSQL + Flyway**.
 - **inventory-service** (guide 03, done) — warehouse. Uses **PostgreSQL + Flyway**. Has **stock cards, HELD stickers, commit/release, adjustments, oversell proof**.
 - **payment-service** (guide 04, done) — money. Uses **PostgreSQL + Flyway**. Has **synthetic provider, webhook dedup, authorize/capture/refund**.
 - **invoice-service** (**this guide**, done) — receipts and paperwork. Uses **PostgreSQL + Flyway + S3-compatible storage**. Has **presigned URLs, 4 parcel checks, quarantine room, documents metadata**.
 - **audit-service** (next, pending) — an append-only diary. Consumes **all** business events, never writes its own.
 - **notification-service** (after audit) — emails/SMS (synthetic contacts). Uses **PostgreSQL + Flyway**.
 - **analytics-service** (after notification) — read-only reports. Uses **PostgreSQL + Flyway**. **Flink** owns the projections.

## Suggested Next Order

1. **`audit-service`** (next service, reference not created yet): append-only audit record model, consumer/idempotent ingestion boundary (synthetic local ingestion or explicit event acceptance), query API for audit records with filtering; no write API; monthly partition plan and archive deferred.
2. `notification-service` (after audit): delivery attempts/retries with synthetic contact table.
3. `analytics-service` (after notification): read-only projections API.
4. `catalog-service` product API slice with DynamoDB access-pattern tests and outbox.
5. Security slice (OAuth2 resource server/JWT/scopes/object-level authorization) across services and outbox Kafka relay/schema compatibility with Kafka 4.4.0 / Spring Kafka 4.2.0 / Confluent 8.4.1.

### 🧒 Kid translation of "what's next"

 **🧒 "What's next in the family plan":**
 1. **"Open the diary shop."** (`audit-service` — append-only, consumes all events, **never writes**.)
 2. **"Open the post office."** (`notification-service` — emails/SMS with synthetic contacts.)
 3. **"Open the report card shop."** (`analytics-service` — read-only projections.)
 4. **"Finish the toy catalogue."** (`catalog-service` product API — DynamoDB access-pattern tests.)
 5. **"Add security guards everywhere + hire the messenger."** (OAuth2/JWT/scopes across all services + outbox Kafka relay with real Kafka/Confluent.)

---

## 🎬 Final Mermaid — The Whole Invoice-Service Story in One Memorable Picture

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph STORY["📖 THE STORY OF INVOICE-SERVICE"]
        A["📄 Client asks:<br/>'I want to upload an invoice'"]
        B["🎫 Office signs<br/>presigned PUT URL<br/>(10 min TTL)"]
        C["📖 Office writes invoice<br/>(UPLOAD_REQUESTED)<br/>+ upload_requested.v1 outbox"]
        D["📤 Client PUTs bytes<br/>DIRECTLY to storage<br/>(no service hop!)"]
        E["🔔 Client calls /complete"]
        F["🔒 Lock invoice<br/>+ HEAD object"]
        G{"4 parcel checks:<br/>size → type → sha256 → magic"}
        H["✅ PROCESSED:<br/>INSERT document<br/>INSERT processed.v1<br/>download-url works"]
        I["🚪 QUARANTINED:<br/>COPY → quarantine/<br/>DELETE uploads/<br/>INSERT failed.v1<br/>download-url → 409"]
        J["⏳ Future: Kafka relay<br/>(outbox → ecom.invoices.v1)"]
        K["⏳ Future: OAuth2/JWT<br/>(who are you?)"]
        L["⏳ Future: Malware scanner<br/>(extension point only)"]

        A --> B --> C
        B -.->|"client uses URL"| D
        D --> E --> F --> G
        G -->|"all pass"| H
        G -->|"any fail"| I
        H --> J
        I --> J
        H -.-> K
        I -.-> L
    end

    subgraph LESSONS["⚠️ THE 12 TRUTHS"]
        T1["1. 4 new catalog entries:<br/>awsSdk, aws-sdk-bom,<br/>aws-sdk-s3, testcontainers-core"]
        T2["2. REAL MinIO in tests<br/>(presigned PUT/GET, SHA-256 verified)"]
        T3["3. NO bytes in PostgreSQL<br/>metadata only"]
        T4["4. 4 checks: size, type,<br/>sha256, magic bytes"]
        T5["5. Quarantine is REAL:<br/>copy + delete + status + outbox"]
        T6["6. 2 idempotency contracts:<br/>upload key + terminal state"]
        T7["7. Presigned URLs:<br/>PUT on request, GET only PROCESSED"]
        T8["8. Config-driven:<br/>allowed types + max size"]
        T9["9. MinIO is AGPLv3<br/>local proof only, digest pinned"]
        T10["10. bootRun not run<br/>Docker for tests"]
        T11["11. serialVersionUID = 1L<br/>+ no unused imports"]
        T12["12. Tests in src/test/java<br/>NOT src/main/test"]
    end

    H -.->|"avoid"| LESSONS

    classDef story fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef good fill:#E8F5E9,stroke:#2E7D32,stroke-width:3px,color:#1B5E20,font-weight:bold;
    classDef bad fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef future fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C,stroke-dasharray: 5 5;

    class A,B,C,D,E,F,G story;
    class H good;
    class I bad;
    class J,K,L future;
    class T1,T2,T3,T4,T5,T6,T7,T8,T9,T10,T11,T12 bad;
```

---

## 🎓 The Five Forever Lessons From This Guide

 **If you remember only five things from this entire document, remember these:**

 1. **🎫 The one-time drop-box ticket (presigned URL).** The server **signs a temporary URL** (10 min TTL) and hands it to the client. **The client uploads bytes DIRECTLY to storage** — the service **never holds the bytes**. Storage credentials never leak. **This is the security trick.**
 2. **📦 The four parcel checks (size → content type → SHA-256 → magic bytes).** All four must pass, in order. **Size is cheap** (HEAD), **magic bytes is cheap** (first 5-8 bytes), but **SHA-256 needs full bytes** (GET). **Any one failure → quarantine** with a specific `failureReason`.
 3. **🚪 The quarantine room (`QUARANTINED`).** **Real branch.** Copy to `quarantine/...`, delete original `uploads/...`, update invoice with `failureReason`, write `invoices.invoice.failed.v1` outbox with `quarantineReference`. **No `documents` row.** `download-url` returns `409 INVOICE_NOT_READY`. **Suspicious parcels are isolated, not lost.**
 4. **🖼️ Records shelf vs. Big Storage Room.** `documents` table = **metadata** (small, queryable, ACID). MinIO/S3 = **bytes** (large, cheap, scalable). **Never mix them.** This is the fundamental pattern for file-handling services.
 5. **🧾 Two idempotency contracts.** Upload request: `(order_id, idempotency_key)` + request hash — same key + same body = same invoice + **fresh presigned URL**; different body = `409`. `complete`: **invoice terminal state** is the dedup — calling complete twice returns the current state (idempotent) **without** duplicate documents or events.

 **🧠 The sentence to tattoo on your brain:**
 *"Drop-box ticket. Four parcel checks. Quarantine room. Records shelf vs Big Storage. Two idempotency contracts. No bytes in PostgreSQL. And don't forget the Testcontainers core for MinIO."*

---

## 🏁 The End of the Guide — What You Have Built

You have now:
- ✅ **Updated the family's parts list** with **4 new entries**: `awsSdk` version, `aws-sdk-bom`, `aws-sdk-s3`, `testcontainers-core`.
- ✅ **Opened the fifth shop** (`invoice-service`) with all **9 rooms**: `api/`, `config/`, `domain/`, `outbox/`, `repository/`, `service/`, `storage/`, `web/`, `resources/db/migration/`.
- ✅ **Written the first invoice Flyway migration** (`V1__create_invoices_schema.sql`) with **3 tables** (`invoices`, `documents`, `outbox`), **4 indexes**, and **4 safety constraints** (unique key, status whitelist, sha256 format, size > 0).
- ✅ **Implemented presigned PUT/GET URLs** via AWS SDK v2 `S3Presigner` with **path-style access** for MinIO. **The client uploads/downloads directly to storage** — no bytes through the service.
- ✅ **Implemented the 4 parcel checks** (size, content type, SHA-256, magic bytes) with **specific failure codes** (`SIZE_MISMATCH`, `CONTENT_TYPE_MISMATCH`, `CHECKSUM_MISMATCH`, `MAGIC_BYTES_MISMATCH`).
- ✅ **Implemented real quarantine** — copy to `quarantine/...`, delete original, update invoice, write outbox `failed.v1`. **No `documents` row, no download.**
- ✅ **Implemented the InvoiceStatus traffic light** — `UPLOAD_REQUESTED` (non-terminal) → `PROCESSED` or `QUARANTINED` (both terminal).
- ✅ **Implemented the 3 outbox events** — `upload_requested.v1`, `processed.v1`, `failed.v1` (with `documentId` and `quarantineReference` respectively).
- ✅ **Implemented idempotency** — upload request by `(order_id, idempotency_key)` + request hash; `complete` by terminal state.
- ✅ **Implemented `InvoiceStorage` port + `S3InvoiceStorage` adapter** — hexagonal architecture in action. **The service depends on the interface, not AWS SDK types.**
- ✅ **Implemented `@PostConstruct ensureBucket`** — auto-creates the bucket on startup (local MinIO dev convenience).
- ✅ **Wrote 4 integration tests + 1 unit test** against a **real PostgreSQL 18.7 + real MinIO** Testcontainers, **including real presigned PUT/GET with SHA-256 verification**.
- ✅ **Wrote a two-stage Dockerfile** and a service README.
- ✅ **Documented 12 validated implementation truths** (4 new catalog entries, real MinIO tests, no bytes in DB, 4 checks, real quarantine, 2 idempotency contracts, presigned URLs, config-driven, AGPLv3 notice, bootRun, serialVersionUID, tests in src/test).
- ✅ **Prepared the recipe** for the next 3 services: `audit-service`, `notification-service`, `analytics-service`.

**You are now ready to open the next shop — and the family recipe guarantees it will look, feel, build, and test exactly like `invoice-service`.** 🎉

 **🧒 The final kid summary:** "You have built **the drop-box** (presigned URL), **the four guards** (size, type, sha256, magic bytes), **the quarantine room** (copy + delete + failed outbox), and **the records shelf** (documents metadata). You have proven all of it works against a **real PostgreSQL AND real MinIO in Docker** — including **uploading a fake PDF** and watching the quarantine branch fire. **The office is open!** 📮"