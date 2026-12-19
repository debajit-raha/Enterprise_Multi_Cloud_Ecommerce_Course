# 🏦 Payment-Service — The Bank Vault with Three Doors and One Sealed Chute (Kid-Friendly Zero-Knowledge Master Guide)

 **Reference order:** 13 of creation log (follow-up reference 05; first-slice references are 01–08)
 **Document file:** `04_APPLICATION/ecommerce-platform/docs/13-PAYMENT-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
 **Service:** `payment-service`
 **Slice:** FOLLOW-UP UPDATE slice — OAuth2 resource-server security, JWT issuer/audience validation, `payments.write` / `payments.read` service scopes, deny-by-default, explicit public HMAC-verified webhook boundary and RFC 9457 401/403 responses
 **Document status:** REFERENCE CREATED — validated in temporary copy
 **Applied in actual repository:** YES — applied and validated in actual repository on 2026-12-15 (`./gradlew --write-locks clean build` passed; payment + security/webhook-boundary tests all passed)
 **Predecessor references:** `04-PAYMENT-SERVICE_FIRST_SLICE_FULL_REFERENCE.md` (payment first slice, immutable) and `12-INVENTORY-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` (latest applied security reference)
 **Successor in follow-up queue:** `14-INVOICE-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`
 **Purpose of this document:** provide the complete self-contained implementation and validation reference for the `payment-service` security slice. It secures payment state-changing and read APIs with Spring Security OAuth2 resource-server JWT validation against a real local Keycloak 26.8.2 container, enforces service-only `payments.write` / `payments.read` scopes with deny-by-default, keeps the provider webhook endpoint public only behind HMAC-SHA256 signature verification + event-ID deduplication, and returns RFC 9457 Problem Details for 401/403 with correlation IDs. This is a new numbered reference; reference `04` remains immutable.
 **File status marking used by this reference:** Existing payment-service files changed by this slice are `UPDATED`; new files are `NEW`; unchanged wrapper files are `COPIED`/`REFERENCE CHECK`; lockfiles are `GENERATED`. `gradle/libs.versions.toml` is unchanged by this slice because reference `10` already added the `spring-security-oauth2-resource-server` alias.
 **Immutability rule:** Once applied and validated in the actual repository, create a new numbered `.md` for any later slice (for example `14-INVOICE-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`); never overwrite this document or edit applied files for an unrelated feature slice.
 **Production deployment gate:** no deployment is allowed unless all applicable feature gates pass — unit/integration/contract/smoke/edge-case/chaos/black-box/complete HTTP flow tests with real local dependencies (PostgreSQL 18.7 and Keycloak 26.8.2 Testcontainers) — and a deployment report is generated showing PASS for every required check. A failed or skipped gate must produce a FAILED deployment report and block deployment. No production cloud claim is made from local database/Keycloak results; real payment provider sandbox, secret-manager/KMS/HSM integration and cloud deployment require an approved cloud lab with account/region/budget.

---

## 🌟 READ THIS FIRST — The Story of the Bank Vault with Three Doors and One Sealed Chute (for kids and grown-ups who are brand new)

Once upon a time, the family built a **money vault** — this is the `payment-service` (guide 04). The vault holds **payment records** (who paid, how much, whether it was refunded) and talks to a **synthetic money-machine** (the fake payment provider — not real banks).

Now the family asks: **"Wait — anyone can walk into the vault?! That's terrible! Strangers could refund money to themselves! We need to LOCK IT DOWN!"**

So the family installs **security**. But **not just one lock** — because the vault has **three different kinds of visitors**:

1. **Tellers** — people who **actually move money** (authorize a payment, capture it, refund it).
2. **Viewers** — people who **only look** at money (read payment status, inspect refunds).
3. **The Money-Machine's Messenger** — a **robot** from the payment provider who **drops off sealed receipts** (webhooks).

**Each visitor type gets a different door.** And that's the entire security slice.

### 🚪 The Three Doors — Explained Like You're 5

**Door 1 — The Teller Door (`payments.write` scope)**

 **🧒 Imagine:** You want to deposit or withdraw money at the counter. The teller says: *"Show me your wristband!"* You show a wristband with a **yellow band** that says **"WRITE"**. The teller smiles and lets you through. **Yellow wristband = you can move money.**

 You can **authorize** a payment, **capture** it (actually charge), or **refund** it. **These are all money-moving actions.** You need the **yellow wristband** (`payments.write` scope).

**Door 2 — The Viewer Window (`payments.read` scope)**

 **🧒 Imagine:** You just want to **see** if a payment succeeded or if a refund went through. You don't move money — you **read**. You show a wristband with a **blue band** that says **"READ"**. The clerk at the window shows you the receipts. **Blue wristband = you can look but not touch.**

 You can **GET /v1/payments/{id}** to see the current state. **You need the blue wristband** (`payments.read` scope).

**Door 3 — The Provider Chute (HMAC-signed webhook — NO wristband)**

 **🧒 Imagine:** The **money-machine** (payment provider) needs to send **receipts back** to the vault — like "Hey, that charge went through!" But the money-machine is a **ROBOT** — it doesn't have a **wristband**, it doesn't know how to **fill out a form**. It just **drops a sealed envelope** in a chute.

 So the vault installs a **special chute** called the **webhook endpoint**. The robot drops an **envelope** (the webhook payload). But how does the vault know the envelope is **really from the money-machine** and not a fake?

 **THE ANSWER: A WAX SEAL.**

 The robot and the vault **share a secret**. Before the robot drops the envelope, it **melts wax** with that secret and presses it onto the envelope. That **wax impression** is the `X-Provider-Signature` — a **64-character hex code** (an **HMAC-SHA256 hash**).

 The vault's clerk picks up the envelope and **carefully re-melts wax** with the **same secret** on a **copy** of the envelope. If the **copy's wax seal matches the envelope's wax seal**, then the envelope is **genuinely from the robot** (only the robot knows the secret).

 **The chute does NOT ask for a wristband.** It asks for the **wax seal**. **The wax seal IS the authentication.**

 **And** — the robot might send the **same receipt twice** (network glitch, retry). The vault has a **"I've seen this receipt before" book** (`webhook_events` table). If a receipt with the **same `X-Provider-Event-Id`** arrives again, the vault says **"DUPLICATE — I already processed this"** and returns `200 DUPLICATE_IGNORED`. **No double-processing!**

### 🎫 The Wristband (JWT) — Explained Like You're 5

 **🧒 Imagine:** The **security office** (this is **Keycloak** — the family's Identity Provider) hands out **wristbands**. Each wristband has **four secrets**:

 1. **👤 Who are you?** (`sub` — the username, e.g., `payment_admin`).
 2. **🏢 Which building is this for?** (`aud` — the audience, e.g., `payment-service`). If you have a wristband for `other-client`, the **payment vault** says **"This wristband is not for me!"** (`401 UNAUTHENTICATED`).
 3. **🏭 Who made this wristband?** (`iss` — the issuer, e.g., `http://127.0.0.1:18080/realms/payments-proof`). The vault **only trusts wristbands from its own security office**.
 4. **🎨 What colors are on it?** (`scope` — the colored bands, e.g., `payments.read payments.write`). Each band unlocks a door.

 **The wristband is a JWT** (JSON Web Token) — a **JSON document with a cryptographic signature**. When the vault receives a request, it:

 1. **Checks the signature** — is this wristband real? (uses the security office's **public key** from `<issuer>/protocol/openid-connect/certs` — the **JWKS**).
 2. **Checks the issuer** — from **our** security office?
 3. **Checks the audience** — for **payment-service**?
 4. **Checks the scopes** — do you have the right color band for this door?

 If **any** check fails → **401 UNAUTHENTICATED** (no valid identity).
 If the identity is valid but **no matching scope** → **403 FORBIDDEN** (I know who you are, but you can't do this).

### 🚫 "Deny-by-Default" — Explained Like You're 5

 **🧒 Imagine:** A strict bouncer at the vault. **The rule:** *"If I haven't explicitly written you on my list of allowed doors, you don't get through ANY door."*

 In code: `anyRequest().denyAll()` at the **end** of the rules. **Every** endpoint that isn't **explicitly** matched by an earlier rule is **blocked**. Not just "not allowed" — **DENIED**.

 **Why deny-by-default?** Because **new endpoints are added all the time**. If the default were "allow", every new endpoint would be **public** until someone remembered to protect it. **Deny-by-default means new endpoints are protected until someone forgets to open them.** **Fail SAFE, not fail open.**

### 🚨 The Polite Error Slip (RFC 9457 Problem Details for 401/403)

 **🧒 Imagine:** When the bouncer says "no," the vault doesn't yell **"ERROR 500!"** or send back an HTML page. It hands over a **polite slip** in the **standard format** (`application/problem+json`):

 **For missing/invalid wristband (401):**
 ```json
 {
   "type": "about:blank",
   "title": "Unauthorized",
   "status": 401,
   "detail": "Authentication is required to access this resource",
   "instance": "/v1/payments/pay_missing",
   "code": "UNAUTHENTICATED",
   "correlationId": "corr-123"
 }
 ```

 **For valid wristband but wrong color (403):**
 ```json
 {
   "type": "about:blank",
   "title": "Forbidden",
   "status": 403,
   "detail": "The authenticated principal lacks the required scope",
   "instance": "/v1/payments/pay_missing",
   "code": "FORBIDDEN",
   "correlationId": "corr-456"
 }
 ```

 **Every** slip has the **same shape** — `title`, `detail`, `instance`, `code`, `correlationId`. **No secrets leaked.** **The `correlationId` helps support trace the request.**

 **Same shape as the polite error slips from prior guides** — **consistent everywhere in the family.**

---

### 🧠 The Forever Memory Hook — Say it out loud

 **"Yellow wristband. Blue wristband. Wax seal. Deny by default."**

 Four things. Four fingers. If you remember those four, you remember this entire security slice.

| Kid phrase | Technical thing | Where it lives |
|---|---|---|
| **Yellow wristband** | `payments.write` scope (authorize/capture/refund) | `SecurityConfig` scope matchers |
| **Blue wristband** | `payments.read` scope (GET payment) | `SecurityConfig` scope matcher |
| **Wax seal** | HMAC-SHA256 signature (`X-Provider-Signature`) on webhooks | `WebhookVerifier` (unchanged from guide 04) |
| **Deny by default** | `anyRequest().denyAll()` at end of rules | `SecurityConfig` filter chain |

---

## 🗺️ The Master Story Map — The Whole Vault Security (Upgraded, Super-Memorable Mermaid)

This is your mental picture. Every file in this document is one of these boxes.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph SECURITY["🔐 THE SECURITY OFFICE (Keycloak 26.8.2)"]
        S1["👤 payment_admin<br/>(read + write)"]
        S2["👤 payment_reader<br/>(read only)"]
        S3["👤 payment_writer<br/>(write only)"]
        S4["👤 other-client<br/>(wrong audience)"]
    end

    subgraph VISITORS["🚶 VISITORS TO THE VAULT"]
        V1["🧑‍💼 Teller (order-service)<br/>has yellow wristband"]
        V2["📊 Viewer (staff)<br/>has blue wristband"]
        V3["🤖 Money-machine (provider)<br/>has wax seal — NO wristband"]
        V4["👹 Stranger<br/>no wristband at all"]
    end

    subgraph VAULT["🏦 THE VAULT (payment-service)"]
        D1["🚪 Teller Door<br/>POST /authorize<br/>POST /*/capture<br/>POST /*/refund"]
        D2["🪟 Viewer Window<br/>GET /v1/payments/*"]
        D3["📥 Provider Chute<br/>POST /v1/payments/webhooks/*"]
        D4["🚫 Everything else<br/>(deny-by-default)"]
        GATE["🛡️ Security Filter Chain<br/>(SecurityConfig)"]
        JWT["🎫 JWT Decoder<br/>(issuer + audience check)"]
        HMAC["🖋️ HMAC Verifier<br/>(WebhookVerifier)"]
        E401["📋 401 Unauthenticated<br/>(RestAuthenticationEntryPoint)"]
        E403["📋 403 Forbidden<br/>(RestAccessDeniedHandler)"]
    end

    S1 -.->|"issues wristbands"| V1
    S1 -.->|"issues wristbands"| V2
    S2 -.->|"issues read-only"| V2
    S3 -.->|"issues write-only"| V1

    V1 -->|"yellow wristband"| GATE
    V2 -->|"blue wristband"| GATE
    V3 -->|"wax seal"| GATE
    V4 -->|"nothing"| GATE

    GATE --> JWT
    GATE --> D3
    JWT -->|"valid + yellow"| D1
    JWT -->|"valid + blue"| D2
    JWT -->|"wrong audience"| E401
    JWT -->|"missing"| E401
    JWT -->|"valid + no scope"| E403
    D3 --> HMAC
    HMAC -->|"seal matches"| D3
    HMAC -->|"seal fake"| E401
    GATE -->|"any other path"| D4

    classDef office fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    classDef visitor fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef vault fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef door fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef error fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;

    class S1,S2,S3,S4 office;
    class V1,V2,V3,V4 visitor;
    class GATE,JWT,HMAC vault;
    class D1,D2,D3 door;
    class D4,E401,E403 error;
```

 **🧠 Memory hook:** *"Security office → Visitors → Vault doors."* Three layers. Wristbands from the office, presented by visitors, checked by the gate.

---

## 🎫 The Dedicated "JWT Validation Flow" Diagram (the star concept for API routes)

Because **JWT validation** is the single most important security concept for API routes, here is a **dedicated** sequence diagram.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
sequenceDiagram
    autonumber
    participant Client as 🧑 Client<br/>(with JWT)
    participant Gate as 🛡️ Security Filter Chain
    participant KC as 🔐 Keycloak<br/>(JWKS endpoint)
    participant Decoder as 🎫 JwtDecoder
    participant Door as 🚪 Payment Endpoint
    participant Err as 📋 Error Slip Writer

    rect rgb(227, 242, 253)
    Note over Client,Door: STEP 1 — Client sends request with Bearer token
    Client->>Gate: POST /v1/payments/authorize<br/>Authorization: Bearer eyJhbGc...
    end

    rect rgb(255, 243, 224)
    Note over Gate,KC: STEP 2 — Decode + validate JWT
    Gate->>Decoder: decode(token)
    Decoder->>Decoder: Split header.payload.signature
    Decoder->>KC: GET /realms/payments-proof/protocol/openid-connect/certs<br/>(JWKS: public keys)
    KC-->>Decoder: { keys: [ {kty, kid, n, e}, ... ] }
    Decoder->>Decoder: Verify signature using public key
    Decoder->>Decoder: Check issuer (normalized, no trailing /)
    Decoder->>Decoder: Check audience contains "payment-service"
    end

    alt All checks pass
        Decoder-->>Gate: Jwt object (sub, scope, aud, iss, exp)
        Gate->>Gate: Extract scopes from "scope" claim
        Gate->>Gate: Check required scope for this route
        alt Scope matches
            Gate->>Door: Forward request
            Door-->>Client: 201/200 + payment response
        else Scope missing (has valid JWT but wrong color)
            Gate->>Err: AccessDeniedException
            Err-->>Client: 403 FORBIDDEN<br/>{code: FORBIDDEN, correlationId}
        end
    else Token invalid (bad sig / wrong issuer / wrong audience / expired)
        Decoder-->>Gate: OAuth2AuthenticationException
        Gate->>Err: AuthenticationException
        Err-->>Client: 401 UNAUTHENTICATED<br/>{code: UNAUTHENTICATED, correlationId}
    end
```

 **🧒 Kid explanation of the diagram:** "**Read top-to-bottom.** The client sends the request with a **wristband** (`Bearer eyJhbGc...` — that's the JWT). The gate (Security Filter Chain) takes the wristband to the **JwtDecoder**, which does **three things**:

 1. **Asks the security office** (Keycloak) for its **public keys** (the JWKS endpoint — `protocol/openid-connect/certs`). The security office hands over the keys. **The decoder never asks the office "is this wristband valid?" — it checks the signature itself, using the public key.** (That's how JWTs work — self-contained.)
 2. **Checks the issuer** — from **our** security office?
 3. **Checks the audience** — for **payment-service**?

 **If any check fails** → **401 UNAUTHENTICATED** (green branch, wrong turn).
 **If all pass** → the gate reads the **scope** (which colors are on the wristband) and checks: **does this route require this color?**
 **If scope matches** → **door opens, 201/200.**
 **If scope missing** → **403 FORBIDDEN** (identity valid, but you don't have the color for this door)."

 **🧠 Forever memory hook:** *"JWKS → signature → issuer → audience → scope → door."* Six checks in order. **401 = who are you? 403 = I know you, but you can't do that.**

---

## 📥 The Dedicated "Webhook Wax Seal" Diagram (the star concept for the chute)

Because **HMAC signature verification** is the **second most important** security concept, here is a **dedicated** sequence diagram for the webhook boundary.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
sequenceDiagram
    autonumber
    participant Prov as 🤖 Provider<br/>(synthetic money-machine)
    participant Gate as 🛡️ Security Filter Chain
    participant Chute as 📥 Webhook Handler<br/>(WebhookService)
    participant Verify as 🖋️ WebhookVerifier<br/>(HMAC check)
    participant DB as 📖 webhook_events

    rect rgb(227, 242, 253)
    Note over Prov: STEP 1 — Provider computes wax seal
    Prov->>Prov: payload = '{"eventId":"evt_1","type":"payment.synthetic"}'
    Prov->>Prov: signature = HMAC-SHA256(payload, SECRET)<br/>(64 hex chars)
    end

    rect rgb(232, 245, 233)
    Note over Prov,Gate: STEP 2 — Provider drops sealed envelope in chute (NO JWT!)
    Prov->>Gate: POST /v1/payments/webhooks/synthetic<br/>X-Provider-Event-Id: evt_1<br/>X-Provider-Signature: <hex-sig><br/>Body: payload
    Gate->>Gate: route is permitAll (webhooks/*)<br/>(no JWT check!)
    Gate->>Chute: forward request
    end

    rect rgb(255, 243, 224)
    Note over Chute,Verify: STEP 3 — Verify the wax seal
    Chute->>Verify: verify(payload, signature)
    Verify->>Verify: expected = HMAC-SHA256(payload, SECRET)
    Verify->>Verify: is signature == expected?
    end

    alt Seal matches
        Verify-->>Chute: ✅ valid
        Chute->>DB: INSERT (provider, event_id, payload)<br/>WHERE NOT EXISTS
        alt Not seen before
            DB-->>Chute: 1 row inserted
            Chute-->>Prov: 200 ACCEPTED
        else Already seen (retry)
            DB-->>Chute: 0 rows (conflict)
            Chute-->>Prov: 200 DUPLICATE_IGNORED
        end
    else Seal missing or fake
        Verify-->>Chute: ❌ invalid
        Chute-->>Prov: 401 INVALID_WEBHOOK_SIGNATURE
    end
```

 **🧒 Kid explanation of the diagram:** "**Read top-to-bottom.** The provider (the robot) computes a **wax seal** (`HMAC-SHA256(payload, SECRET)`) — that's the signature. Then it drops the envelope in the chute with:
 - **The envelope's ID** (`X-Provider-Event-Id: evt_1`)
 - **The wax seal** (`X-Provider-Signature: <hex>`)
 - **The envelope's content** (the payload)

 **The chute does NOT check a wristband** — `permitAll()` in `SecurityConfig`. Because the robot doesn't have a wristband.

 The chute **does** check the **wax seal**. The `WebhookVerifier` **re-melts wax** with the same secret on a copy of the payload. If the copy's seal matches the envelope's seal → **valid**. If not → **401 INVALID_WEBHOOK_SIGNATURE**.

 **If valid**, the chute checks the **"seen before" book** (`webhook_events` table). **First time** → `200 ACCEPTED`. **Second time with same event ID** → `200 DUPLICATE_IGNORED`. **No double-processing.**"

 **🧠 Forever memory hook:** *"No wristband. Yes wax seal. Check seen-before book. Accepted or ignored."* Four steps. **The wax seal is the identity.**

---

## 🚫 The Dedicated "Deny-by-Default" Diagram (the safety net)

Because **deny-by-default** is the security posture that makes everything else safe, here is a **dedicated** flowchart showing the exact rules order.

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":60,"rankSpacing":70,"padding":15}} }%%
flowchart TD
    START["📥 Request arrives at /v1/payments/..."] --> R1["Rule 1: /health/live, /health/ready, /actuator/info?"]
    R1 -->|"yes"| PASS1["✅ permitAll (no token needed)"]
    R1 -->|"no"| R2["Rule 2: POST /v1/payments/webhooks/*?"]
    R2 -->|"yes"| PASS2["✅ permitAll<br/>(HMAC verifier will check wax seal)"]
    R2 -->|"no"| R3["Rule 3: POST /authorize<br/>or /*/capture or /*/refund?"]
    R3 -->|"yes"| CHECK3["Requires SCOPE_payments.write<br/>(yellow wristband)"]
    R3 -->|"no"| R4["Rule 4: GET /v1/payments/*?"]
    R4 -->|"yes"| CHECK4["Requires SCOPE_payments.read<br/>(blue wristband)"]
    R4 -->|"no"| DENY["🚫 Rule 5 (LAST):<br/>anyRequest().denyAll()<br/>→ 401/403"]

    CHECK3 -->|"yellow present"| PASS3["✅ Forward to controller"]
    CHECK3 -->|"missing"| ERR3["📋 403 FORBIDDEN"]
    CHECK4 -->|"blue present"| PASS4["✅ Forward to controller"]
    CHECK4 -->|"missing"| ERR4["📋 403 FORBIDDEN"]

    DENY --> ERR5["📋 401 UNAUTHENTICATED<br/>(no rule matched, deny)"]

    classDef start fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    classDef rule fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef pass fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20,font-weight:bold;
    classDef err fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef deny fill:#FFEBEE,stroke:#C62828,stroke-width:3px,color:#8E0000,font-weight:bold;

    class START start;
    class R1,R2,R3,R4,CHECK3,CHECK4 rule;
    class PASS1,PASS2,PASS3,PASS4 pass;
    class ERR3,ERR4,ERR5 err;
    class DENY deny;
```

 **🧒 Kid explanation of the diagram:** "**Read top-to-bottom.** Every request hits Rule 1. If it's a health endpoint → **public** (pass). If not, hit Rule 2. If it's a webhook → **permit** (but HMAC still checked inside). If not, hit Rule 3. If it's authorize/capture/refund → **need yellow wristband**. If not, hit Rule 4. If it's a GET payment → **need blue wristband**. If not, hit **Rule 5 (the last rule)** → **DENY ALL**. **Every request that doesn't match an earlier allow rule is DENIED.** New endpoints are **safe by default**."

 **🧠 Forever memory hook:** *"Health → Webhook → Write → Read → Deny."* Five rules. **The last rule is `denyAll()`** — that's the safety net. **New endpoints added later need explicit allow rules, or they get denied.**

---

## 📖 Real-Life Analogy Mapped to Technical Concepts (with Kid Additions)

**Analogy in plain words:** The bank vault has separate doors for teller actions (payments.write), viewing receipts (payments.read), and the provider sealed receipt chute. The chute does not ask for a customer wristband; it checks the wax seal (HMAC) because the provider is a machine.

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Teller/viewer doors | **payments.write / payments.read scopes** | Separate mutation and read permissions. | Any token could refund/capture. |
| Sealed provider chute | **signed webhook boundary without JWT** | Webhook authenticity via HMAC/timestamp, not user token. | Provider callbacks fail or are forged. |
| Service identity separation | **service scopes/audience not mixed with webhook secret** | Keeps machine webhook and OAuth2 API boundaries clear. | Security confusion/replay risk. |
| Safe denial responses | **Problem Details 401/403 without secrets** | Consistent error handling. | Leaks/ambiguous failures. |

### 🧸 Kid-friendly explanation of each row (read this aloud to a 5-year-old)

**Row 1 — "Teller/viewer doors" → `payments.write` / `payments.read` scopes**
 *"Imagine the vault has **two doors**. One door says **'TELLERS ONLY'** — you can move money in and out. The other door says **'LOOKING ONLY'** — you can peek at the money but can't touch it. **Different wristbands for different doors.** A viewer can't suddenly start moving money. A teller doesn't need to peek — they have their own door. **Separate wristbands = separate permissions.**"*

**Row 2 — "Sealed provider chute" → HMAC-signed webhook without JWT**
 *"The money-machine robot **doesn't have a wristband**. It drops envelopes in a chute. But how do we know the envelope is **really from the robot** and not a fake? **The WAX SEAL.** The robot and the vault share a **secret**. The robot melts wax with the secret, presses the seal on the envelope. The vault does the same on a copy — if the seals match, it's **genuinely from the robot**. **No wristband needed — the wax seal IS the proof.**"*

**Row 3 — "Service identity separation" → service scopes / audience ≠ webhook secret**
 *"Here's the tricky part. **Humans use wristbands** (JWTs from Keycloak). **Machines use wax seals** (HMAC from the shared secret). **Never mix them.** A wristband does NOT grant access to the wax-seal chute. A wax seal does NOT grant access to the wristband doors. **Two separate worlds, two separate proofs.** Why? Because mixing them would let a compromised user token forge a webhook, or a leaked webhook secret grant full API access. **Keep the boundaries clean.**"*

**Row 4 — "Safe denial responses" → RFC 9457 Problem Details 401/403**
 *"When the bouncer says 'no,' the vault doesn't yell **'ERROR 500!'** or reveal **'the token's signature is wrong because our public key...'** — that would leak internals. Instead, it hands over a **neat, standard slip**: 'Authentication required (401, UNAUTHENTICATED)' or 'You lack the required scope (403, FORBIDDEN)'. **Always the same shape.** Always includes the `correlationId` for support to trace. **Polite, standard, no leaks.**"*

---

## 📋 Detailed Steps — What to Do, Why, and How to Verify (with Kid Translations Added)

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Apply payment SecurityConfig/WebhookVerifier/test updates. | Adds OAuth2 API protection and signed webhook boundary. | Build passes. |
| 2 | Run payment tests with real Keycloak + PostgreSQL 18.7. | Proves scopes/audience/service-scope separation and signed webhook without JWT. | Payment tests PASSED. |
| 3 | Craft signed vs unsigned webhook payloads in tests. | Confirms signature check mandatory. | Valid accepted; missing/invalid rejected. |
| 4 | Try payments.write token on read route/refund wrong scope. | Verifies least privilege. | 403 FORBIDDEN. |

### 🧒 Kid translation of the 4 steps

1. **Step 1 — "Install the three doors and the chute."** You add `SecurityConfig.java` (the rulebook for who goes where), `RestAuthenticationEntryPoint.java` (the 401 slip writer), and `RestAccessDeniedHandler.java` (the 403 slip writer). You update `build.gradle` to add the OAuth2 resource server starter. **The vault now has a bouncer and a rulebook.**
2. **Step 2 — "Bring in the REAL security office (Keycloak) and the REAL database (Postgres)."** Testcontainers starts **two** containers: PostgreSQL 18.7 (for payments) AND **Keycloak 26.8.2** (the OIDC identity provider). The tests actually **get real JWT tokens** from Keycloak using the OIDC password grant, then present them to the payment-service. **Real proof, no mocks.**
3. **Step 3 — "Test the wax seal on the chute."** The test crafts two webhook payloads: one with a **valid** HMAC signature, one with a **bad** signature. The valid one is accepted (`200 ACCEPTED`), the bad one is rejected (`401 INVALID_WEBHOOK_SIGNATURE`). **The wax seal is real.**
4. **Step 4 — "Try to use the wrong wristband."** The test presents a `payments.write`-only token to a read endpoint → `403 FORBIDDEN`. The test presents a `payments.read`-only token to a write endpoint → `403 FORBIDDEN`. **Least privilege is proven.**

---

## ✅ Verification and Validation Checklist (with Kid-Friendly Reading)

**What must pass / expected checkpoints:**

```bash
cd services/payment-service && ./gradlew --no-daemon --console=plain --write-locks clean build
```

 **🧒 Kid version:** "One magic spell: 'Does the vault build and pass its inspectors?' — `./gradlew ... build`. **Docker must be running** — Testcontainers starts **PostgreSQL 18.7 AND Keycloak 26.8.2**. The Keycloak image is pinned by **digest** (`@sha256:8671e6...`) so we test against the exact same version every time."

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
    S1["1. JWT validation for API routes"]:::security
    S2["2. Scope matchers for authorize/capture/refund/read"]:::security
    S3["3. Webhook route verified by HMAC signature/timestamp"]:::security
    S4["4. Dedup webhook event ID before state change"]:::data
    S5["5. Real Keycloak/Postgres tests prove boundary"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

---

## 🔄 Why This Is a Follow-Up Slice on an Applied Service

`payment-service` first slice was applied and validated from reference `04`. Per the immutability rule, reference `04` and its files are not overwritten; this new numbered reference documents the complete security update slice and exactly which files are `UPDATED`/`NEW`.

 **🧒 Kid explanation of "immutability rule":** "Imagine the family wrote the recipe for the vault in **book 04**. Now they want to add **security** to the vault. **They do NOT scribble new instructions into book 04** — that would change the history of what was built. Instead, they **write a new book, book 13**, that says 'here's how to add security to the vault from book 04.' **Book 04 stays exactly as it was.** Anyone reading book 13 knows it **builds on** book 04. **This is how you keep history clean and reproducible.**"

 **🎯 Why a follow-up slice at all?** Because **the vault in book 04 had NO security** — anyone could authorize or refund payments. That was **deliberate** for the first slice (prove the payment flow works end to end). **Now we add the security layer** as a **separate numbered slice**, so:
 - Book 04 = "the payment flow works" (immutable).
 - Book 13 = "the payment flow is secured" (new slice, references 04).
 - **Book 14** (future) = "invoice-service is secured" (same pattern).
 - **Book 15, 16, 17** (future) = audit, notification, analytics secured.

 **Each slice is a chapter. Each chapter is immutable. Each chapter builds on the previous.**

---

## 🎯 Payment-Specific Security Notes (Validated)

 **🧒 Kid version of this section:** "After the family installed the security, they tested it and found **eleven important truths**. The family wrote them down. **This is the 'how the vault really works' scroll.**"

1. **Sensitive scope design — service-only writes:** payment mutation endpoints (`authorize`, `capture`, `refund`) require `payments.write`; payment reads require `payments.read`. No customer scope can mutate payments directly in this slice; customer checkout calls are expected to be mediated by trusted order/checkout service identities in a later bounded integration slice.
   > **🧒 What this means:** "**No customer can move money directly.** Only **service accounts** (like the future `order-service` acting on behalf of a customer) have the `payments.write` scope. **A customer's JWT (if they had one) would NOT have `payments.write`.** The customer's request flows through the order-service, which is a **trusted service identity**. **This is the 'service-to-service' pattern** — the customer doesn't call payment-service directly; the order-service does. **More secure, more auditable.**"

2. **Webhook endpoint is intentionally public to JWT auth, but NOT unprotected:** Spring Security permits `POST /v1/payments/webhooks/*` because payment providers cannot present our OIDC JWTs. The existing `WebhookService`/`WebhookVerifier` enforces HMAC-SHA256 signature verification (`X-Provider-Signature`) over the raw payload and deduplicates by provider event ID (`X-Provider-Event-Id`). Invalid/missing/bad signatures return `401 INVALID_WEBHOOK_SIGNATURE` (missing signature header still resolves through the existing header validation path where applicable); valid signed payloads are processed without any JWT. This boundary is explicitly tested in the integration test.
   > **🧒 What this means:** "**The chute is open (no JWT) but guarded (HMAC).** The provider can't produce a JWT — it's a machine, not a human. So the chute uses **HMAC** as its authentication. **Missing/bad signature = 401 `INVALID_WEBHOOK_SIGNATURE`. Valid signature = processed.** This is the **two-worlds** pattern — humans/API clients use JWTs, machines/webhooks use HMAC. **Different proofs, same trust model.**"

3. **No card data boundary preserved:** no card numbers/CVV/track data are accepted, stored, logged or returned; `paymentMethodToken` remains a synthetic provider token. Security changes do not log request bodies, Authorization headers or provider signatures. Access logs at ingress must redact `Authorization`, `X-Provider-Signature`, query tokens and card-equivalent fields.
   > **🧒 What this means:** "**No credit card numbers. Ever.** The `paymentMethodToken` is a **fake token** like `tok_synthetic_ok` — not a real card. **The security layer does NOT log** the `Authorization` header (the JWT) or the `X-Provider-Signature` (the wax seal). **Why?** Because logs are visible to many people — if you log a JWT, anyone with log access can replay it. If you log a signature, anyone can forge it. **Redact secrets from logs.** This is the **fundamental secret-handling rule**."

4. **Webhook secret handling:** `PAYMENT_WEBHOOK_SECRET` is read from environment/config and must come from HashiCorp Vault/AWS Secrets Manager/KMS-backed secret injection in non-local environments; the committed local default (`local-synthetic-webhook-secret`) is synthetic-only and must never be used in a deployed environment. Key rotation and expiry alarms remain a platform/IaC slice; do not log or commit rotated values.
   > **🧒 What this means:** "**The wax-seal secret is sacred.** In local tests, it's `local-synthetic-webhook-secret` — **a fake** that's fine for testing. **In production**, it **MUST** come from a **secret manager** (Vault, AWS Secrets Manager, KMS). **Never commit a real secret to git.** **Never log the secret.** **Never print it in an error.** **The local default is a placeholder** — the deployment gate would fail if it were used in production."

5. **Real local identity provider, not a mock:** integration tests run the pinned official Keycloak image `quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406` in `start-dev` mode and configure realm `payments-proof`, client `payment-service` (audience mapper `payment-service`), client `other-client` (wrong-audience test), client scopes `payments.read` / `payments.write`, and users `payment_admin` (both scopes), `payment_reader` (`payments.read`) and `payment_writer` (`payments.write`). Tokens use the real OIDC password grant.
   > **🧒 What this means:** "**A REAL Keycloak, not a fake.** The tests start the **actual Keycloak** in Docker. The test code **creates a realm** (`payments-proof`), **two clients** (`payment-service` with audience mapping, `other-client` for wrong-audience testing), **two scopes** (`payments.read`/`payments.write`), and **three users** (`payment_admin`, `payment_reader`, `payment_writer`). Then it **gets real tokens** via the **OIDC password grant** (the real protocol Keycloak supports). **Everything real: real JWT signing, real JWKS, real signature verification.** If this passes, **real Keycloak integration works.**"

6. **Loopback binding is required for HTTP Keycloak 26 dev mode:** Keycloak treats non-loopback requests as requiring HTTPS. The test container binds container port `8080` to `127.0.0.1` via `withCreateContainerCmdModifier` + `PortBinding(Ports.Binding.bindIp("127.0.0.1"), ...)`. The returned container is assigned in the static initializer to avoid ignoring an AutoCloseable result (ECJ `-warn:+resource,+unused` reports 0 warnings). Wait strategy uses the real Keycloak startup log line `Listening on: http://0.0.0.0:8080` with a 120s timeout.
   > **🧒 What this means:** "**Keycloak 26 in `start-dev` mode requires `127.0.0.1` (loopback) for HTTP.** If you try to talk to Keycloak over a **non-loopback** IP without HTTPS, it says **'you need HTTPS.'** The test container uses a **special `withCreateContainerCmdModifier`** to **bind the port only to `127.0.0.1`** — the container's port 8080 maps to `127.0.0.1:18080` (or a random localhost port). **Then the tests talk HTTP to `127.0.0.1:18080`.** No HTTPS needed. **The wait strategy** uses Keycloak's **real startup log line** (`Listening on: http://0.0.0.0:8080`) — the tests **wait for this line** before proceeding. **Robust startup detection.**"

7. **Issuer normalization:** `SecurityConfig.jwtDecoder` strips a trailing slash from the configured issuer, uses `JwtValidators.createDefaultWithIssuer(normalizedIssuer)` (timestamp + issuer) and a custom audience validator requiring configured `audience` (`payment-service`) in `aud`. JWKS is loaded from `<issuer>/protocol/openid-connect/certs`.
   > **🧒 What this means:** "**Trailing slash matters!** If the issuer is `http://127.0.0.1:18080/realms/payments-proof` (no slash), the JWT `iss` claim **must exactly match**. If the issuer has a **trailing slash** (`...payments-proof/`), the JWT `iss` would need a trailing slash — **which many IdPs don't emit**. So **we normalize by stripping trailing slashes** before comparing. **One convention: no trailing slash.** The `JwtValidators.createDefaultWithIssuer(...)` **combines timestamp validation** (exp, nbf) **with issuer validation** (iss exact match). The **custom audience validator** checks `aud` contains `payment-service`. **JWKS is loaded from `<issuer>/protocol/openid-connect/certs`** — the standard OIDC discovery path."

8. **Problem Details security responses:** `RestAuthenticationEntryPoint` emits `401 UNAUTHENTICATED`; `RestAccessDeniedHandler` emits `403 FORBIDDEN`; all use `application/problem+json`, include request instance and `correlationId`. Handlers wrap `response.getOutputStream()` in try-with-resources for clean ECJ resource analysis without suppressions.
   > **🧒 What this means:** "**Two slip writers: one for 401, one for 403.** `RestAuthenticationEntryPoint` handles **authentication failures** (no token, bad signature, wrong audience, expired). `RestAccessDeniedHandler` handles **authorization failures** (valid token, wrong scope). **Both write `application/problem+json`** — the RFC 9457 format. **Both include `instance` (the request URI) and `correlationId`** — so support can trace. **Both use try-with-resources** for the output stream — **no resource leaks**, no `@SuppressWarnings` needed. **Clean code.**"

9. **Stateless:** CSRF disabled only for this stateless bearer-token API, sessions `STATELESS`; no cookies/login form; no default HTTP Basic.
   > **🧒 What this means:** "**No sessions, no cookies, no login form.** Every request is **stateless** — carries its own JWT. The server doesn't remember "you logged in 5 minutes ago" — the token **is** the state. **CSRF is disabled** (Cross-Site Request Forgery) — because CSRF attacks rely on cookies, and we don't use cookies. **No HTTP Basic** — no username/password prompts. **Only Bearer tokens.** **This is the modern API security pattern.**"

10. **Existing payment behavior preserved:** existing 5 integration tests now send admin bearer tokens on payment endpoints and still pass; `PaymentStatusTest` unchanged; webhook tests remain JWT-free; health/info public.
    > **🧒 What this means:** "**The payment logic did NOT change.** All 5 tests from guide 04 (authorize, capture, refund, webhook, validation) **still pass**. The **only change is the test helper methods** — now they **add `Authorization: Bearer <adminToken>`** on payment endpoints. **The webhook tests stay JWT-free** — the HMAC boundary is unchanged from guide 04. **Health and info stay public** — no token needed. **Security is an ADD-ON, not a rewrite.**"

11. **No suppressions/workarounds:** no `@SuppressWarnings("resource")`; ECJ `-warn:+resource,+unused` reports 0 warnings on payment-service main + test sources.
    > **🧒 What this means:** "**The build treats warnings as errors** (from the `-Werror` flag in `build.gradle`). **The code has ZERO warnings** — including the **resource-leak warning** (`ServletOutputStream` must be closed). The fix: **try-with-resources** on `response.getOutputStream()`. **No `@SuppressWarnings` escape hatch** — the code is genuinely clean. **If you add a new file with a resource leak, the build fails.** **Quality enforced by the compiler.**"

---

## 🔍 Scope of This Security Slice

 **🧒 Kid version:** "Here's **what the vault's security can do now**, and **what it can't do yet**. We are 100% honest about both."

Implemented:

- OAuth2 resource server with JWT verification (JWKS), issuer and audience validation.
- Service-scope authorization: `payments.write` / `payments.read`; deny-by-default.
- Explicit webhook permit + existing HMAC signature verification/dedup boundary tested.
- RFC 9457 `401 UNAUTHENTICATED` / `403 FORBIDDEN` with correlation ID.
- Real Keycloak Testcontainers + integration test: no token, malformed token, wrong audience, writer authorize/capture/refund allowed but writer GET forbidden, reader GET allowed but reader authorize/capture/refund forbidden, signed webhook accepted without JWT, bad webhook signature rejected, public health without token.
- README security/local Keycloak/manual smoke + secret handling notes.

 **🧒 Kid translation:** "**The vault can now:** verify JWTs from Keycloak, enforce scopes (yellow for write, blue for read), deny by default, keep the webhook chute open with HMAC verification, and return polite 401/403 slips. **Tested against real Keycloak + real Postgres in Docker.**"

Deliberately deferred to later bounded slices (do not claim these exist yet):

- Applying equivalent security slices to invoice/audit/notification/analytics services (`14`–`17`).
- Real payment provider sandbox adapter/network calls, provider-specific webhook signature schemes (timestamp/replay window), webhook secret rotation/key IDs, HSM/KMS signing, PAN-like data redaction tests at ingress, PCI scope assessment.
- Service-to-service mTLS/service mesh, production IdP federation, BFF cookies/refresh-token flow, WAF, PQC/TLS lab, Vault/Terraform/IAM IaC, outbox Kafka relay/schema registry, full OpenAPI contract tests, chaos/black-box deployment suite and deployment report generation.

 **🧒 Kid translation:** "**The vault cannot yet:** secure the other shops (invoice/audit/notification/analytics — books 14-17), talk to a **real** payment provider sandbox (still synthetic), use **timestamp**-based webhook signatures (currently raw HMAC without timestamp — real providers use `t=...,v1=...` with a replay window), **rotate** webhook secrets automatically (no key IDs yet), use **HSM/KMS** for signing (no hardware security module yet), run **PCI** compliance tests, use **mTLS** (mutual TLS service mesh — every service proves its identity to every other service), **federate** with a production IdP (still local Keycloak), implement **BFF** cookies/refresh tokens, **WAF** rules, **PQC** (post-quantum crypto) TLS lab, **Vault/Terraform/IAM** as code, **outbox Kafka relay**, **full OpenAPI contract tests**, **chaos testing**, **black-box deployment suite**, and **deployment report generation**. **These all come in later chapters.**"

 **🧠 Forever memory hook:** *"Local Keycloak, not production. Synthetic provider, not real bank. Raw HMAC, not timestamped. No HSM, no mTLS, no federation yet."* **The security slice covers the core API protection; the cloud-native hardening comes later.**

---

## 🏠 Absolute Base Path

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
```

All files below are under `$APP_ROOT`. Every heading gives workspace-root-relative and application-repository-relative paths.

 **🧒 Kid explanation:** "Same front door as all prior guides. **Note the two paths:** the workspace root (whole family house) and the app root (just the ecommerce-platform app). **The headings show both** so you never get lost."

---

## 🌳 File Tree for This Update Slice (Status-Marked)

Status legend: `NEW` created by this slice; `UPDATED` existing applied file changed by this slice; `COPIED` unchanged copied wrapper; `GENERATED` Gradle lockfile; `REFERENCE CHECK` unchanged.

```text
04_APPLICATION/ecommerce-platform/
└── services/
    └── payment-service/
        ├── build.gradle                           # UPDATED: + OAuth2 resource server starter
        ├── README.md                              # UPDATED: security + webhook boundary + local Keycloak
        ├── src/main/resources/
        │   └── application.yml                    # UPDATED: ecommerce.security issuer-uri/audience
        ├── src/main/java/com/example/ecommerce/payment/
        │   ├── config/
        │   │   └── SecurityConfig.java            # NEW
        │   └── web/
        │       ├── RestAuthenticationEntryPoint.java # NEW
        │       └── RestAccessDeniedHandler.java      # NEW
        ├── src/test/java/com/example/ecommerce/payment/
        │   └── PaymentServiceIntegrationTests.java # UPDATED: Keycloak + security/webhook test + auth headers
        ├── gradlew / gradlew.bat / gradle-wrapper.jar # COPIED unchanged
        ├── gradle/wrapper/gradle-wrapper.properties   # REFERENCE CHECK unchanged
        ├── gradle.lockfile                            # GENERATED by --write-locks
        └── settings-gradle.lockfile                   # GENERATED by --write-locks
```

Unchanged files from reference `04` (not modified by this slice): `PaymentServiceApplication.java`, `AuthorizePaymentRequest.java`, `PaymentController.java`, `PaymentResponse.java`, `ProblemDetailsExceptionHandler.java`, `RefundPaymentRequest.java`, `WebhookResponse.java`, `ClockConfig.java`, `IdempotencyConflictException.java`, `InvalidWebhookSignatureException.java`, `PaymentNotFoundException.java`, `PaymentRefund.java`, `PaymentStateConflictException.java`, `PaymentStatus.java`, `PaymentTransaction.java`, `OutboxEvent.java`, `PaymentEventFactory.java`, `PaymentProvider.java`, `ProviderDecision.java`, `SyntheticPaymentProvider.java`, `JdbcPaymentRepository.java`, `PaymentRepository.java`, `WebhookRepository.java`, `PaymentService.java`, `WebhookService.java`, `WebhookVerifier.java`, `CorrelationIdFilter.java`, `PlatformHealthController.java`, `PaymentStatusTest.java`, `application-local.yml`, V1 Flyway migration, `settings.gradle`, `Dockerfile`, wrapper files, and shared `gradle/libs.versions.toml` (alias already introduced by reference `10`).

### 🧒 "The delta tour" — what's NEW and what's UPDATED

 **🧒 Picture the vault from guide 04. Now we're ADDING stuff, not rewriting.**

 **3 NEW files (the security layer):**
 - **`SecurityConfig.java`** — **"the bouncer's rulebook"** — which doors need which wristbands, deny-by-default, JWT decoder wiring.
 - **`RestAuthenticationEntryPoint.java`** — **"the 401 slip writer"** — when someone has no valid wristband.
 - **`RestAccessDeniedHandler.java`** — **"the 403 slip writer"** — when someone has a valid wristband but wrong color for the door.

 **4 UPDATED files:**
 - **`build.gradle`** — adds **one line**: `implementation libs.spring.security.oauth2.resource.server`. **That's the OAuth2 resource server starter** — brings in the JWT decoder, the filter chain, the scope matchers.
 - **`application.yml`** — adds **two lines**: `issuer-uri` and `audience`. **Tells the vault which security office (Keycloak) to trust, and which audience to require.**
 - **`README.md`** — adds a big **security section** (how to get tokens, which doors need which wristbands, local Keycloak smoke test, secret-handling notes).
 - **`PaymentServiceIntegrationTests.java`** — the **big update**. Now has **Keycloak Testcontainers**, **realm/client/scope/user setup**, **bearer headers on payment lifecycle tests**, and a **whole new test method** (`securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary`) that proves all the security behavior.

 **25+ UNCHANGED files from guide 04** — the payment logic (`PaymentService`, `SyntheticPaymentProvider`, `WebhookVerifier`, `CorrelationIdFilter`, `ProblemDetailsExceptionHandler`, all DTOs, the migration, the Dockerfile, etc.). **Security is an add-on, not a rewrite.**

 **🧠 Forever memory hook:** *"3 new files, 4 updated files, 25+ unchanged. **Security is a wrapper around the existing payment logic** — not a replacement."*

---

# 1. File Status and Purpose Table (Complete Mapping)

| Full relative path from workspace root | Status | Purpose of file |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/services/payment-service/build.gradle` | UPDATED | Adds `implementation libs.spring.security.oauth2.resource.server` (alias already added by reference 10) so payment-service is an OAuth2 resource server. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application.yml` | UPDATED | Adds `ecommerce.security.issuer-uri` (`OAUTH_ISSUER_URI`, default local Keycloak `payments-proof` realm URL) and `ecommerce.security.audience` (`OAUTH_AUDIENCE`, default `payment-service`), preserving `ecommerce.payments.webhook-secret`. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/SecurityConfig.java` | NEW | Stateless Spring Security filter chain: public health/info, public POST `/v1/payments/webhooks/*` (HMAC signature boundary inside WebhookService/WebhookVerifier), `payments.write` for authorize/capture/refund, `payments.read` for payment GET, deny-all fallback, JWT decoder with issuer + audience validation, RFC 9457 entry point/access-denied handlers. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAuthenticationEntryPoint.java` | NEW | Returns `401 UNAUTHENTICATED` Problem Details with correlation ID for missing/invalid/expired/wrong-audience JWT; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAccessDeniedHandler.java` | NEW | Returns `403 FORBIDDEN` Problem Details with correlation ID when authenticated principal lacks required scope; writes ServletOutputStream in try-with-resources. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java` | UPDATED | Adds real Keycloak 26.8.2 Testcontainer (loopback-bound port via static block field reassignment), realm/client/scopes/users, bearer headers on existing payment lifecycle tests, and security test for 401/403/audience/scope separation + webhook signature boundary without JWT + public health. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/README.md` | UPDATED | Documents scope rules, public HMAC-verified webhook boundary, issuer/audience env vars, local Keycloak run and authenticated smoke calls; notes production webhook-secret requirement and no-card-data boundary. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradlew` | COPIED | Gradle wrapper Unix script unchanged from reference 04. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradlew.bat` | COPIED | Gradle wrapper Windows script unchanged. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradle/wrapper/gradle-wrapper.jar` | COPIED | Gradle wrapper bootstrap jar unchanged binary. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradle/wrapper/gradle-wrapper.properties` | REFERENCE CHECK | Gradle 9.9.4 wrapper pin unchanged. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/gradle.lockfile` | GENERATED | Updated dependency lock file produced by `--write-locks` after adding OAuth2 resource server starter. |
| `04_APPLICATION/ecommerce-platform/services/payment-service/settings-gradle.lockfile` | GENERATED | Settings/buildscript lock file produced by `--write-locks` (verified unchanged state). |

 **🧒 Kid translation of the file count:** "**6 files really change** (4 updated + 3 new, minus 1 overlap = 6). **6 files stay the same** (wrappers, properties, lockfiles, etc.). **The big change is the 3 NEW Java files.** Everything else is a tweak."

---

# 2. Updated Build, Runtime and Documentation Files

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/payment-service/build.gradle`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/build.gradle`

Full path from application repository root:
`services/payment-service/build.gradle`

```groovy
plugins {
    id 'ecom.java-conventions'
    alias(libs.plugins.springBoot)
    id 'ecom.spring-boot-conventions'
}

group = 'com.example.ecommerce'
version = '0.1.0-SNAPSHOT'
description = 'Payments bounded context service'

dependencies {
    implementation libs.spring.boot.starter.validation
    implementation libs.spring.security.oauth2.resource.server
    implementation libs.spring.boot.starter.flyway
    implementation libs.postgresql.jdbc
    implementation libs.flyway.core
    implementation libs.flyway.database.postgresql

    testImplementation platform(libs.testcontainers.bom)
    testImplementation libs.testcontainers.postgresql
}
```

### 🧒 What is this file? (Analogy)

 **"The vault's to-do card — same as guide 04, plus ONE new line."**

 **New line:** `implementation libs.spring.security.oauth2.resource.server` — the **OAuth2 resource server starter**. **One line = the entire security layer.** It brings in:
 - **Spring Security** (the filter chain, the bouncer).
 - **JWT decoding** (`NimbusJwtDecoder`, `JwtDecoder`).
 - **Scope matchers** (`.hasAuthority("SCOPE_...")`).
 - **The `oauth2ResourceServer` configuration DSL**.

 **All other dependencies are IDENTICAL to guide 04** — validation, Flyway starter, PostgreSQL driver, Flyway core, Flyway PostgreSQL, Testcontainers BOM, Testcontainers PostgreSQL.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `plugins { ... }` | Same three plugins as guide 04. | "Same rulebook, same Spring Boot." |
| `description = 'Payments bounded context service'` | Description. | "I am the payments vault." (Unchanged.) |
| `implementation libs.spring.boot.starter.validation` | Bean Validation. | "The 'check the form' kit." (Unchanged.) |
| **`implementation libs.spring.security.oauth2.resource.server`** | **NEW: OAuth2 resource server.** | "**The bouncer and the wristband checker.**" |
| `implementation libs.spring.boot.starter.flyway` | Flyway starter. | "The librarian (unchanged)." |
| `implementation libs.postgresql.jdbc` | PostgreSQL driver. | "The translator (unchanged)." |
| `implementation libs.flyway.core` | Flyway core. | "The librarian's brain (unchanged)." |
| `implementation libs.flyway.database.postgresql` | Flyway PostgreSQL add-on. | "The librarian's PG pack (unchanged)." |
| `testImplementation platform(libs.testcontainers.bom)` | Testcontainers BOM. | "The 'all Testcontainers fit together' book (unchanged)." |
| `testImplementation libs.testcontainers.postgresql` | Testcontainers PostgreSQL. | "The magic box for Postgres (unchanged)." |

 **🧠 Forever memory hook:** *"One new line: `spring.security.oauth2.resource.server`. That's the whole security layer in one dependency."*

 **🎯 Why `libs.spring.security.oauth2.resource.server` and not a hardcoded version?** Because **the alias was already added to `libs.versions.toml` in reference 10** (inventory-service security slice). **The family parts list already has it.** So we **reference it by alias**, not hardcode a version. **One list, one version, no drift.** If you applied guide 10, `libs.versions.toml` already has `spring-security-oauth2-resource-server`. **This guide does NOT change `libs.versions.toml`** — it just **uses** what's already there.

 **🎯 What does "OAuth2 resource server" mean?** *"Resource server"* = **a service that protects its own resources (APIs) using OAuth2 tokens issued by someone else (the IdP)**. **You don't issue tokens; you validate them.** The **starter** brings in the **JWT decoder** (reads the token, verifies the signature via JWKS, checks issuer/audience) and the **filter chain wiring** (runs the decoder on every request, extracts scopes, enforces matchers). **Without this starter, you'd have to write the filter chain by hand** — dozens of lines of boilerplate. **The starter = the pre-built security system.**

 **🎯 Why not `spring-boot-starter-security` alone?** Because **that alone gives you the filter chain but NO JWT support.** You'd have to add `spring-security-oauth2-jose` (for JWT decoding) manually. The **`spring-boot-starter-oauth2-resource-server`** (alias `spring.security.oauth2.resource.server`) **bundles `spring-boot-starter-security` + `spring-security-oauth2-jose` + `spring-security-oauth2-resource-server`** — **everything you need for JWT-based resource server in one dependency.** **Fewer moving parts, fewer version mismatches.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application.yml`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/src/main/resources/application.yml`

Full path from application repository root:
`services/payment-service/src/main/resources/application.yml`

```yaml
spring:
  application:
    name: payment-service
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
    url: ${DB_URL:jdbc:postgresql://localhost:5432/payments}
    username: ${DB_USERNAME:payments}
    password: ${DB_PASSWORD:payments}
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
    name: payment-service
    description: Payments bounded context service
    version: 0.1.0-SNAPSHOT

ecommerce:
  security:
    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/payments-proof}
    audience: ${OAUTH_AUDIENCE:payment-service}
  payments:
    webhook-secret: ${PAYMENT_WEBHOOK_SECRET:local-synthetic-webhook-secret}
```

### 🧒 What is this file? (Analogy)

 **"The vault's settings board — same as guide 04, plus a new 'security' section."**

 Everything from guide 04's `application.yml` is preserved. **New:** an `ecommerce.security` block with **two settings**:
 - `issuer-uri` — where is the security office (Keycloak)? Default: `http://127.0.0.1:18080/realms/payments-proof`.
 - `audience` — which building is this wristband for? Default: `payment-service`.

 **Preserved:** `ecommerce.payments.webhook-secret` (the wax-seal secret from guide 04). **Unchanged.**

### 🧒 Line-by-line explanation of the new security block

| Line | What it means | Kid explanation |
|---|---|---|
| `ecommerce:` | Top-level config. | "The 'ecommerce' family settings." |
| `  security:` | Security section. | "The security settings." |
| `    issuer-uri: ${OAUTH_ISSUER_URI:http://127.0.0.1:18080/realms/payments-proof}` | Where the security office lives. | "Which security office (Keycloak) do we trust? Default: local Keycloak in the `payments-proof` realm." |
| `    audience: ${OAUTH_AUDIENCE:payment-service}` | Which audience to require. | "Which building is the wristband for? Default: `payment-service` (us)." |
| `  payments:` | Payments section (from guide 04). | "The payments settings (unchanged)." |
| `    webhook-secret: ${PAYMENT_WEBHOOK_SECRET:local-synthetic-webhook-secret}` | Wax-seal secret (from guide 04). | "The shared secret for the wax seal. Local default is synthetic — **must come from a secret manager in production.**" |

 **🧠 Forever memory hook:** *"Two new settings: `issuer-uri` (where's the security office?) and `audience` (which building am I?). Preserved: `webhook-secret`."*

 **🎯 Why `OAUTH_ISSUER_URI` with a trailing-slash-free URL?** Because **`SecurityConfig` normalizes it** (strips trailing slashes). **The issuer in the JWT `iss` claim must exactly match the normalized URL.** Local Keycloak's issuer is `http://127.0.0.1:18080/realms/payments-proof` — **no trailing slash**. In production, this env var would point at your **real IdP** (e.g., `https://idp.example.com/realms/prod`). **The env override makes it production-configurable.**

 **🎯 Why `http://127.0.0.1:18080` (not `https://`)?** Because **Keycloak in `start-dev` mode only accepts HTTP over loopback** (see note 6 in "Payment-specific security notes"). **In production, this would be `https://<idp-host>/...`** — HTTPS. **The local proof uses HTTP loopback; the config is portable.**

 **🎯 Why is `webhook-secret` preserved?** Because **the webhook handler from guide 04 still needs it.** The `WebhookVerifier` reads `ecommerce.payments.webhook-secret` and computes HMAC-SHA256 for signature verification. **This security slice does NOT change the webhook verification** — it just **confirms it works** as the boundary for the public webhook endpoint.

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/payment-service/README.md`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/README.md`

Full path from application repository root:
`services/payment-service/README.md`


# payment-service — Payments bounded context

First bounded implementation slice for Payments as an anti-corruption layer around a synthetic local
payment provider adapter, secured as an OAuth2 resource server:

- `POST /v1/payments/authorize` — authorize + capture by default (v1 sale), or authorize only with
  `"capture": false` for the delayed-capture lab; requires `Idempotency-Key` and `payments.write`
- `POST /v1/payments/{paymentId}/capture` — delayed capture `AUTHORIZED → CAPTURED`; requires
  `payments.write`
- `POST /v1/payments/{paymentId}/refund` — full or partial refund with `Idempotency-Key`; requires
  `payments.write`
- `GET /v1/payments/{paymentId}` — payment state and provider reference; requires `payments.read`
- `POST /v1/payments/webhooks/{provider}` — public endpoint protected by HMAC-SHA256 signature
  verification and provider event-ID deduplication (no JWT; provider signature is the boundary)
- PostgreSQL persistence via Flyway, transactional outbox for authorized/captured/failed/refunded
  events, RFC 9457 Problem Details, `/health/live` and DB-backed `/health/ready`

## Security (OAuth2 resource server)

- `GET /health/live`, `GET /health/ready`, `GET /actuator/info` are public.
- `POST /v1/payments/webhooks/*` is public to the JWT filter chain **only** because the webhook
  handler enforces HMAC-SHA256 signature verification (`X-Provider-Signature`) and event-ID
  deduplication (`X-Provider-Event-Id`); invalid signatures return `401 INVALID_WEBHOOK_SIGNATURE`.
- `POST /v1/payments/authorize`, `POST /v1/payments/*/capture` and `POST /v1/payments/*/refund`
  require `SCOPE_payments.write` (service-only writes; no customer scope).
- `GET /v1/payments/*` requires `SCOPE_payments.read` (staff/service reads).
- All other routes are denied by default (`anyRequest().denyAll()`).
- JWT issuer and audience are configured with `OAUTH_ISSUER_URI` /
  `ecommerce.security.issuer-uri` (default `http://127.0.0.1:18080/realms/payments-proof`) and
  `OAUTH_AUDIENCE` / `ecommerce.security.audience` (default `payment-service`). Tokens must contain
  the configured issuer (normalised without a trailing slash) and audience.
- Authentication failures return RFC 9457 Problem Details `401 UNAUTHENTICATED`; missing scope
  returns `403 FORBIDDEN`; both include the request correlation ID.

Security boundary rules enforced by design:

- No card numbers, CVV, track data or raw payment credentials are accepted or stored.
- `paymentMethodToken` is a synthetic provider token only; provider reference is stored for
  reconciliation.
- The local `SyntheticPaymentProvider` is a deterministic course adapter, **not** a real provider
  integration. A real Stripe/sandbox adapter is a later bounded slice.
- `PAYMENT_WEBHOOK_SECRET` must be supplied from a secret store in non-local environments; the
  local default is synthetic and must never be reused in a deployed environment.

Out of scope for this slice: real payment provider SDK/network calls, production secret-manager /
KMS / HSM integration, outbox Kafka relay, webhook business reconciliation beyond verification/dedup,
refund ownership rules beyond service scope, cloud deployment.

## Local PostgreSQL for manual run

```bash
docker run --rm -d --name ecom-payments-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=payments \
  -e POSTGRES_USER=payments \
  -e POSTGRES_PASSWORD=payments \
  postgres:18.7
```

## Local Keycloak for manual HTTP smoke

Start Keycloak dev mode with loopback HTTP (same pinned image as integration tests):

```bash
docker run --rm -d --name ecom-payments-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

The integration test creates realm `payments-proof`, public client `payment-service` with audience
mapper `payment-service`, optional scopes `payments.read` and `payments.write`, and synthetic users
`payment_admin` (both scopes), `payment_reader` (`payments.read`) and `payment_writer`
(`payments.write`).

Run the service:

```bash
cd services/payment-service
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/payments-proof \
OAUTH_AUDIENCE=payment-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/payments \
PAYMENT_WEBHOOK_SECRET=local-synthetic-webhook-secret \
./gradlew --no-daemon bootRun
```

Smoke authorize with a bearer token carrying `payments.read payments.write` for `payment_admin`:

```bash
TOKEN='<access-token>'
curl -i -X POST http://localhost:8080/v1/payments/authorize \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-payment-001' \
  -H 'X-Correlation-Id: local-payments-1' \
  -d '{"orderId":"ord_demo_1","amountMinor":1299,"currency":"USD","provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}'

curl -i http://localhost:8080/v1/payments/<PAYMENT_ID> \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/payments/<PAYMENT_ID>
# -> 401 UNAUTHENTICATED Problem Details without Authorization
curl -i http://localhost:8080/health/live
# -> 200 with no token
```

Webhook calls are not authenticated with JWT; they must carry a valid
`X-Provider-Signature: <hex hmac-sha256(payload)>` and `X-Provider-Event-Id`. Invalid signatures are
rejected with `401 INVALID_WEBHOOK_SIGNATURE`; replay of the same event ID returns
`DUPLICATE_IGNORED`.

PostgreSQL 18.7 and Keycloak 26.8.2 are real local dependencies, not mocks. Cloud behavior remains
unverified until the approved cloud lab runs.


### 🧒 What is this file? (Analogy)

 **"The vault's welcome mat — same as guide 04, plus a big new 'Security' section."**

 Tells a visitor:
 1. **What the vault does** (the 5 endpoints from guide 04, now with **required scopes** annotated).
 2. **The security rules** (the new "Security" section — which routes need which scope, webhook boundary).
 3. **The security boundary rules** (no card data, `paymentMethodToken` is synthetic, webhook secret from secret manager).
 4. **What it does NOT do yet** (the "Out of scope" line).
 5. **How to start local PostgreSQL + Keycloak** (two `docker run` commands).
 6. **How to run the vault** with **four** env vars (`OAUTH_ISSUER_URI`, `OAUTH_AUDIENCE`, `DB_URL`, `PAYMENT_WEBHOOK_SECRET`).
 7. **Ready-made curl examples** — with **valid bearer token** (should succeed), **no token** (should 401), **health without token** (should 200).

### 🧒 Section-by-section explanation

| Section | What it covers | Kid explanation |
|---|---|---|
| **Intro + 5 endpoints** | The 5 endpoints, now annotated with required scope. | "Here's what it does, **and which wristband each door needs.**" |
| **Security (OAuth2 resource server)** | Public vs protected routes, scope rules, deny-by-default, issuer/audience config, error slip shape. | "**The bouncer's rulebook:** who goes where, what happens if no wristband/wrong color." |
| **Security boundary rules** | No card data, synthetic token, webhook secret from secret manager. | "**The safety promises:** no real card data, no synthetic-in-production, secrets from secret managers." |
| **Out of scope** | What's deferred (real provider, HSM, Kafka relay, cloud). | "What it can't do yet." |
| **Local PostgreSQL** | `docker run` for Postgres 18.7. | "Start your local DB." |
| **Local Keycloak** | `docker run` for Keycloak 26.8.2 (same pinned digest). | "Start your local security office (identity provider)." |
| **Run the service** | `./gradlew bootRun` with **four** env vars. | "How to open the vault, pointed at your local DB + Keycloak." |
| **Smoke authorize** | Ready-made `curl` with `Authorization: Bearer $TOKEN`. | "Here's a curl — with a wristband." |
| **Negative smoke** | `curl` without token → 401; `/health/live` without token → 200. | "Test the denial: no wristband = 401, health is public." |
| **Webhook notes** | No JWT; requires `X-Provider-Signature` + `X-Provider-Event-Id`. | "The chute doesn't need a wristband — just the wax seal." |

 **🧠 Forever memory hook:** *"Welcome mat says: what it does with scopes, security rules, boundary promises, what's deferred, how to start DB + Keycloak, how to run, how to smoke-test authenticated and unauthenticated."*

 **🎯 Why does the README mention "The integration test creates realm `payments-proof`, client `payment-service`, users `payment_admin`/`payment_reader`/`payment_writer`"?** Because **the test code sets up Keycloak from scratch each run** — creating the realm, clients, scopes, users via the **Keycloak Admin REST API**. **The README documents what the test creates** — so a human doing manual smoke testing knows to set up the **same realm, clients, users** in their local Keycloak. **The test is the reference implementation; the README is the manual guide.** **Both use the same setup.**

 **🎯 Why the README keeps the "Out of scope" line?** Because **honesty about what's not built** is critical in a security-sensitive service. If the README said "production-ready payments" without qualification, someone might deploy it against a **real** provider and lose money. The line: *"real payment provider SDK/network calls, production secret-manager/KMS/HSM integration, outbox Kafka relay, webhook business reconciliation beyond verification/dedup, refund ownership rules beyond service scope, cloud deployment"* — **all deferred.** **Honest scope.**

---

# 3. New Security Java Files

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/SecurityConfig.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/config/SecurityConfig.java`

Full path from application repository root:
`services/payment-service/src/main/java/com/example/ecommerce/payment/config/SecurityConfig.java`

```java
package com.example.ecommerce.payment.config;

import com.example.ecommerce.payment.web.RestAccessDeniedHandler;
import com.example.ecommerce.payment.web.RestAuthenticationEntryPoint;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.http.HttpMethod;
import org.springframework.security.config.Customizer;
import org.springframework.security.config.annotation.web.builders.HttpSecurity;
import org.springframework.security.config.annotation.web.configuration.EnableWebSecurity;
import org.springframework.security.config.annotation.web.configurers.AbstractHttpConfigurer;
import org.springframework.security.config.http.SessionCreationPolicy;
import org.springframework.security.oauth2.core.DelegatingOAuth2TokenValidator;
import org.springframework.security.oauth2.core.OAuth2Error;
import org.springframework.security.oauth2.core.OAuth2TokenValidator;
import org.springframework.security.oauth2.core.OAuth2TokenValidatorResult;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.security.oauth2.jwt.JwtDecoder;
import org.springframework.security.oauth2.jwt.JwtValidators;
import org.springframework.security.oauth2.jwt.NimbusJwtDecoder;
import org.springframework.security.web.SecurityFilterChain;

@Configuration
@EnableWebSecurity
public class SecurityConfig {
    @Bean
    SecurityFilterChain securityFilterChain(
            HttpSecurity http,
            RestAuthenticationEntryPoint authenticationEntryPoint,
            RestAccessDeniedHandler accessDeniedHandler) throws Exception {
        http
                .csrf(AbstractHttpConfigurer::disable)
                .sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))
                .authorizeHttpRequests(authorize -> authorize
                        .requestMatchers("/health/live", "/health/ready", "/actuator/info").permitAll()
                        .requestMatchers(HttpMethod.POST, "/v1/payments/webhooks/*").permitAll()
                        .requestMatchers(HttpMethod.POST, "/v1/payments/authorize")
                        .hasAuthority("SCOPE_payments.write")
                        .requestMatchers(HttpMethod.POST, "/v1/payments/*/capture")
                        .hasAuthority("SCOPE_payments.write")
                        .requestMatchers(HttpMethod.POST, "/v1/payments/*/refund")
                        .hasAuthority("SCOPE_payments.write")
                        .requestMatchers(HttpMethod.GET, "/v1/payments/*")
                        .hasAuthority("SCOPE_payments.read")
                        .anyRequest().denyAll())
                .exceptionHandling(exceptions -> exceptions
                        .authenticationEntryPoint(authenticationEntryPoint)
                        .accessDeniedHandler(accessDeniedHandler))
                .oauth2ResourceServer(oauth2 -> oauth2
                        .jwt(Customizer.withDefaults())
                        .authenticationEntryPoint(authenticationEntryPoint)
                        .accessDeniedHandler(accessDeniedHandler));
        return http.build();
    }

    @Bean
    JwtDecoder jwtDecoder(
            @Value("${ecommerce.security.issuer-uri}") String issuerUri,
            @Value("${ecommerce.security.audience}") String audience) {
        String normalizedIssuer = issuerUri.endsWith("/")
                ? issuerUri.substring(0, issuerUri.length() - 1) : issuerUri;
        String jwkSetUri = normalizedIssuer + "/protocol/openid-connect/certs";
        NimbusJwtDecoder decoder = NimbusJwtDecoder.withJwkSetUri(jwkSetUri).build();
        OAuth2TokenValidator<Jwt> issuerValidator = JwtValidators.createDefaultWithIssuer(normalizedIssuer);
        OAuth2TokenValidator<Jwt> audienceValidator = jwt -> {
            if (jwt.getAudience() != null && jwt.getAudience().contains(audience)) {
                return OAuth2TokenValidatorResult.success();
            }
            return OAuth2TokenValidatorResult.failure(
                    new OAuth2Error("invalid_token", "The required audience is missing", null));
        };
        decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(issuerValidator, audienceValidator));
        return decoder;
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The vault's bouncer rulebook."**

 Two `@Bean` methods:
 - **`securityFilterChain(...)`** — **the rulebook** — which doors need which wristbands, deny-by-default, stateless sessions, CSRF disabled, webhook chute open, error slip handlers attached.
 - **`jwtDecoder(...)`** — **the wristband checker** — where to fetch the security office's public keys (JWKS), how to validate issuer + audience.

### 🧒 The five rules (in order) — the heart of this file

```java
.requestMatchers("/health/live", "/health/ready", "/actuator/info").permitAll()
.requestMatchers(HttpMethod.POST, "/v1/payments/webhooks/*").permitAll()
.requestMatchers(HttpMethod.POST, "/v1/payments/authorize").hasAuthority("SCOPE_payments.write")
.requestMatchers(HttpMethod.POST, "/v1/payments/*/capture").hasAuthority("SCOPE_payments.write")
.requestMatchers(HttpMethod.POST, "/v1/payments/*/refund").hasAuthority("SCOPE_payments.write")
.requestMatchers(HttpMethod.GET, "/v1/payments/*").hasAuthority("SCOPE_payments.read")
.anyRequest().denyAll()
```

 **🧒 Kid explanation of the rules:** "**Rule 1:** Health endpoints = **public** (no wristband). **Rule 2:** Webhook chute = **public** (no wristband, but HMAC inside). **Rule 3:** Authorize = **yellow wristband** (`SCOPE_payments.write`). **Rule 4:** Capture = **yellow wristband**. **Rule 5:** Refund = **yellow wristband**. **Rule 6:** GET payment = **blue wristband** (`SCOPE_payments.read`). **Rule 7 (LAST):** Anything else = **DENY ALL**."

 **🧠 Forever memory hook:** *"Health → Webhook → Write → Write → Write → Read → Deny."* Seven rules. **Order matters.** **The `denyAll()` is LAST** — it catches anything that didn't match an earlier allow rule.

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Configuration` | "This class provides beans." | "This file builds the bouncer." |
| `@EnableWebSecurity` | "Enable Spring Security." | "Turn on the security system." |
| `@Bean SecurityFilterChain securityFilterChain(...)` | Create the filter chain bean. | "Build the bouncer rulebook." |
| `http.csrf(AbstractHttpConfigurer::disable)` | **Disable CSRF** (stateless API, no cookies). | "No CSRF check — we don't use cookies." |
| `.sessionManagement(session -> session.sessionCreationPolicy(SessionCreationPolicy.STATELESS))` | **Stateless sessions.** | "No sessions — every request carries its own token." |
| `.authorizeHttpRequests(authorize -> authorize` | Start the rules. | "Now list the door rules." |
| `.requestMatchers("/health/live", "/health/ready", "/actuator/info").permitAll()` | **Rule 1:** Health endpoints are public. | "Health = no wristband." |
| `.requestMatchers(HttpMethod.POST, "/v1/payments/webhooks/*").permitAll()` | **Rule 2:** Webhook chute is public (HMAC inside). | "Webhook = no wristband, but HMAC inside." |
| `.requestMatchers(HttpMethod.POST, "/v1/payments/authorize").hasAuthority("SCOPE_payments.write")` | **Rule 3:** Authorize needs yellow wristband. | "Authorize = `SCOPE_payments.write`." |
| `.requestMatchers(HttpMethod.POST, "/v1/payments/*/capture").hasAuthority("SCOPE_payments.write")` | **Rule 4:** Capture needs yellow wristband. | "Capture = `SCOPE_payments.write`." |
| `.requestMatchers(HttpMethod.POST, "/v1/payments/*/refund").hasAuthority("SCOPE_payments.write")` | **Rule 5:** Refund needs yellow wristband. | "Refund = `SCOPE_payments.write`." |
| `.requestMatchers(HttpMethod.GET, "/v1/payments/*").hasAuthority("SCOPE_payments.read")` | **Rule 6:** GET payment needs blue wristband. | "Read payment = `SCOPE_payments.read`." |
| `.anyRequest().denyAll()` | **Rule 7 (LAST):** anything else → deny. | "**The safety net.** Any unmatched route = denied." |
| `.exceptionHandling(exceptions -> exceptions ... )` | Wire the slip writers. | "Attach the 401 and 403 slip writers." |
| `.authenticationEntryPoint(authenticationEntryPoint)` | Handle auth failures. | "Missing/wrong wristband → 401." |
| `.accessDeniedHandler(accessDeniedHandler)` | Handle missing scope. | "Valid wristband but wrong color → 403." |
| `.oauth2ResourceServer(oauth2 -> oauth2 ... )` | Configure the OAuth2 resource server. | "Turn on the JWT-based resource server." |
| `.jwt(Customizer.withDefaults())` | Use JWT auth (default settings). | "Use JWT for authentication." |
| `.authenticationEntryPoint(authenticationEntryPoint)` | **Also on resource server** (JWT failures go through this too). | "JWT failures also get the 401 slip." |
| `.accessDeniedHandler(accessDeniedHandler)` | **Also on resource server.** | "Scope failures also get the 403 slip." |
| `return http.build();` | Build the chain. | "Return the built bouncer." |
| **`@Bean JwtDecoder jwtDecoder(...)`** | **Second bean: the wristband checker.** | "Build the JWT decoder." |
| `@Value("${ecommerce.security.issuer-uri}") String issuerUri` | Inject issuer URL. | "Read issuer from config." |
| `@Value("${ecommerce.security.audience}") String audience` | Inject audience. | "Read audience from config." |
| `String normalizedIssuer = issuerUri.endsWith("/") ? ... : issuerUri;` | **Strip trailing slash.** | "Normalize issuer (no trailing `/`)." |
| `String jwkSetUri = normalizedIssuer + "/protocol/openid-connect/certs";` | **Build JWKS URL.** | "Where the security office publishes its public keys." |
| `NimbusJwtDecoder decoder = NimbusJwtDecoder.withJwkSetUri(jwkSetUri).build();` | **Create decoder with JWKS.** | "The decoder that fetches keys and verifies signatures." |
| `OAuth2TokenValidator<Jwt> issuerValidator = JwtValidators.createDefaultWithIssuer(normalizedIssuer);` | **Issuer + timestamp validator.** | "Check `iss` matches, plus `exp`/`nbf` (expiry/not-before)." |
| `OAuth2TokenValidator<Jwt> audienceValidator = jwt -> { ... };` | **Custom audience validator.** | "Check `aud` contains our audience." |
| `if (jwt.getAudience() != null && jwt.getAudience().contains(audience))` | Audience present and matches? | "Is our audience in the list?" |
| `return OAuth2TokenValidatorResult.success();` | Yes → success. | "Yes → valid." |
| `return OAuth2TokenValidatorResult.failure(new OAuth2Error("invalid_token", "The required audience is missing", null));` | No → failure. | "No → invalid token (wrong audience)." |
| `decoder.setJwtValidator(new DelegatingOAuth2TokenValidator<>(issuerValidator, audienceValidator));` | **Combine validators.** | "Check BOTH issuer AND audience." |
| `return decoder;` | Return the decoder. | "Return the wristband checker." |

 **🧠 Forever memory hook:** *"Two beans: `securityFilterChain` (the rulebook) and `jwtDecoder` (the wristband checker). **The rulebook has 7 rules, the last is `denyAll()`.** The checker validates **issuer + audience + timestamp**."*

 **🎯 Why `.requestMatchers(HttpMethod.POST, "/v1/payments/webhooks/*").permitAll()` and not the general `/v1/payments/webhooks/**`?** Because **the pattern `/*` matches ONE path segment** — so `/v1/payments/webhooks/synthetic` matches, but `/v1/payments/webhooks/synthetic/extra` does **NOT** match. **The general `/**` would match any depth** — too broad. **`/*` is precise for "one provider segment".** If we ever need nested webhook paths, we'd change to `/**` — but for now, one level is correct. **Least privilege in URL patterns.**

 **🎯 Why `hasAuthority("SCOPE_payments.write")` and not `hasAuthority("payments.write")`?** Because **Spring Security automatically prefixes JWT `scope` claims with `SCOPE_`**. When a JWT has `"scope": "payments.write payments.read"`, Spring translates it to **two authorities**: `SCOPE_payments.write` and `SCOPE_payments.read`. **So the rule matches the prefixed form.** If you wrote `hasAuthority("payments.write")` (without `SCOPE_`), it would **never match**. **Spring Security's convention — the `SCOPE_` prefix is critical.** This is a **common gotcha** — remember it.

 **🎯 Why `JwtValidators.createDefaultWithIssuer(...)` and not just an issuer check?** Because **`createDefaultWithIssuer` includes the default validators** (timestamp/expiry/not-before) **plus** the issuer check. **You get expiry validation for free.** If you only checked issuer, **an expired token would still pass** — a **security hole**. **The default validators catch expiry.** Always use them.

 **🎯 Why a **custom** audience validator and not a built-in one?** Because **Spring Security OAuth2 doesn't have a built-in audience validator by default** — you have to write it yourself. The lambda checks `jwt.getAudience().contains(audience)`. **If `aud` is missing, or doesn't contain our audience, fail with `invalid_token`.** **The audience check is the multi-tenancy guard** — a token issued for `other-client` (wrong audience) **cannot** be used against `payment-service`. **This is critical when one IdP serves multiple services.**

 **🎯 Why `NimbusJwtDecoder.withJwkSetUri(...)` and not a simpler decoder?** Because **JWKS (JSON Web Key Set) is the standard way to distribute public keys**. The decoder **fetches the keys from `<issuer>/protocol/openid-connect/certs` on first use, caches them, and refreshes on `kid` mismatch**. **Supports key rotation** — if Keycloak rotates its signing key, the decoder picks it up. **No manual key management.** **This is the production-grade approach.**

 **🎯 Why `DelegatingOAuth2TokenValidator<>(issuerValidator, audienceValidator)` and not just one?** Because **the validator chain runs BOTH** — if either fails, the token is rejected. **You need BOTH issuer AND audience checks.** The `Delegating` combinator **short-circuits on the first failure** — **if issuer fails, audience never runs**. **Clean combination.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAuthenticationEntryPoint.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAuthenticationEntryPoint.java`

Full path from application repository root:
`services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAuthenticationEntryPoint.java`

```java
package com.example.ecommerce.payment.web;

import jakarta.servlet.ServletOutputStream;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ProblemDetail;
import org.springframework.security.core.AuthenticationException;
import org.springframework.security.web.AuthenticationEntryPoint;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;

@Component
public class RestAuthenticationEntryPoint implements AuthenticationEntryPoint {
    private final ObjectMapper objectMapper;

    public RestAuthenticationEntryPoint(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    public void commence(
            HttpServletRequest request,
            HttpServletResponse response,
            AuthenticationException authException) throws IOException {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(
                HttpStatus.UNAUTHORIZED, "Authentication is required to access this resource");
        problem.setTitle("Unauthorized");
        problem.setInstance(URI.create(request.getRequestURI()));
        problem.setProperty("code", "UNAUTHENTICATED");
        problem.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());
        response.setStatus(HttpStatus.UNAUTHORIZED.value());
        response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE);
        try (ServletOutputStream outputStream = response.getOutputStream()) {
            objectMapper.writeValue(outputStream, problem);
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 401 slip writer."**

 When **authentication fails** (no token, bad signature, wrong audience, expired), Spring Security calls `commence(...)`. This method **writes a `401 UNAUTHENTICATED` Problem Details** to the response:
 ```json
 {
   "type": "about:blank",
   "title": "Unauthorized",
   "status": 401,
   "detail": "Authentication is required to access this resource",
   "instance": "/v1/payments/pay_missing",
   "code": "UNAUTHENTICATED",
   "correlationId": "corr-123"
 }
 ```

 **No secrets leaked.** **Consistent shape.** **Includes the correlation ID.**

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Component` | Spring bean. | "Make me a slip writer automatically." |
| `implements AuthenticationEntryPoint` | Interface from Spring Security. | "I'm the 'on auth failure' handler." |
| `private final ObjectMapper objectMapper;` | JSON serializer. | "The JSON writer." |
| `public RestAuthenticationEntryPoint(ObjectMapper objectMapper)` | Constructor injection. | "Spring, give me a JSON writer." |
| `@Override public void commence(...)` | Handle auth failure. | "Write the 401 slip." |
| `ProblemDetail.forStatusAndDetail(HttpStatus.UNAUTHORIZED, "...")` | Create a 401 Problem Detail. | "Start a 401 slip." |
| `problem.setTitle("Unauthorized")` | Set title. | "Headline." |
| `problem.setInstance(URI.create(request.getRequestURI()))` | Set instance = request path. | "Which path was being requested?" |
| `problem.setProperty("code", "UNAUTHENTICATED")` | Set custom code. | "Our stable error code." |
| `problem.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId())` | Set correlation ID from MDC. | "The request's tag — for support." |
| `response.setStatus(HttpStatus.UNAUTHORIZED.value())` | Set 401. | "Set HTTP status to 401." |
| `response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE)` | Set `application/problem+json`. | "Set the content type — the standard for Problem Details." |
| `try (ServletOutputStream outputStream = response.getOutputStream())` | **Open output stream in try-with-resources.** | "**Get the output stream and auto-close it.**" |
| `objectMapper.writeValue(outputStream, problem)` | Serialize + write. | "Write the JSON to the response." |

 **🧠 Forever memory hook:** *"401 slip writer. `commence(...)` method. `application/problem+json`. `code: UNAUTHENTICATED`. `correlationId` from MDC. **try-with-resources on the output stream.**"*

 **🎯 Why `try-with-resources` for `ServletOutputStream`?** Because **the compiler warns about unclosed streams** (ECJ `-warn:+resource`). **Without try-with-resources**, you'd need to call `outputStream.close()` manually in a `finally` block — OR write `@SuppressWarnings("resource")`. **Both are ugly.** **try-with-resources** closes the stream automatically when the try block exits. **Clean, idiomatic, zero warnings.** **This is the modern Java way.**

 **🎯 Why `CorrelationIdFilter.currentCorrelationId()` and not just `request.getHeader("X-Correlation-Id")`?** Because **the filter may have generated a new ID if the request didn't have one**. The `currentCorrelationId()` reads from MDC (the thread-local store the filter populated). **If a request had no `X-Correlation-Id` header, the filter generates a UUID and puts it in MDC** — so `currentCorrelationId()` returns that UUID. **Always consistent — matches what the response header will say.** **The filter and the slip writer use the same source of truth.**

 **🎯 Why 401 `UNAUTHENTICATED` and not `UNAUTHORIZED`?** Because **`UNAUTHORIZED` is ambiguous** — it can mean "not authenticated" OR "not permitted". `UNAUTHENTICATED` is **specifically "you didn't prove who you are"** — no valid JWT. **HTTP 401 = "who are you?", HTTP 403 = "I know you, but no."** **The `UNAUTHENTICATED` code aligns with the HTTP 401 semantics.** **Clear, unambiguous.**

 **🎯 Why no `authException.getMessage()` in the response detail?** Because **the exception message may contain internals** — like "JWT signature verification failed because our public key...". **Leaking that in the response** would tell attackers **which check failed**. Instead, we use the **generic detail**: "Authentication is required to access this resource". **No information leak.** **Same principle as `application.yml`'s `include-message: never`** — **don't leak error details to clients.**

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAccessDeniedHandler.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAccessDeniedHandler.java`

Full path from application repository root:
`services/payment-service/src/main/java/com/example/ecommerce/payment/web/RestAccessDeniedHandler.java`

```java
package com.example.ecommerce.payment.web;

import jakarta.servlet.ServletOutputStream;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.servlet.http.HttpServletResponse;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ProblemDetail;
import org.springframework.security.access.AccessDeniedException;
import org.springframework.security.web.access.AccessDeniedHandler;
import org.springframework.stereotype.Component;
import tools.jackson.databind.ObjectMapper;

import java.io.IOException;
import java.net.URI;

@Component
public class RestAccessDeniedHandler implements AccessDeniedHandler {
    private final ObjectMapper objectMapper;

    public RestAccessDeniedHandler(ObjectMapper objectMapper) {
        this.objectMapper = objectMapper;
    }

    @Override
    public void handle(
            HttpServletRequest request,
            HttpServletResponse response,
            AccessDeniedException accessDeniedException) throws IOException {
        ProblemDetail problem = ProblemDetail.forStatusAndDetail(
                HttpStatus.FORBIDDEN, "The authenticated principal lacks the required scope");
        problem.setTitle("Forbidden");
        problem.setInstance(URI.create(request.getRequestURI()));
        problem.setProperty("code", "FORBIDDEN");
        problem.setProperty("correlationId", CorrelationIdFilter.currentCorrelationId());
        response.setStatus(HttpStatus.FORBIDDEN.value());
        response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE);
        try (ServletOutputStream outputStream = response.getOutputStream()) {
            objectMapper.writeValue(outputStream, problem);
        }
    }
}
```

### 🧒 What is this file? (Analogy)

 **"The 403 slip writer."**

 When **authorization fails** (valid JWT, but the required scope is missing), Spring Security calls `handle(...)`. This method **writes a `403 FORBIDDEN` Problem Details**:
 ```json
 {
   "type": "about:blank",
   "title": "Forbidden",
   "status": 403,
   "detail": "The authenticated principal lacks the required scope",
   "instance": "/v1/payments/pay_missing",
   "code": "FORBIDDEN",
   "correlationId": "corr-456"
 }
 ```

 **The key difference from 401:** 401 = **"I don't know who you are"** (no valid token). **403 = "I know who you are, but you can't do this"** (valid token, wrong scope). **Two different slips, two different codes.**

### 🧒 Line-by-line explanation

| Line | What it means | Kid explanation |
|---|---|---|
| `@Component` | Spring bean. | "The 403 slip writer." |
| `implements AccessDeniedHandler` | Interface from Spring Security. | "I'm the 'on missing scope' handler." |
| `private final ObjectMapper objectMapper;` | JSON serializer. | "The JSON writer." |
| `@Override public void handle(...)` | Handle authorization failure. | "Write the 403 slip." |
| `ProblemDetail.forStatusAndDetail(HttpStatus.FORBIDDEN, "...")` | Create a 403 Problem Detail. | "Start a 403 slip." |
| `problem.setTitle("Forbidden")` | Set title. | "Headline — 'Forbidden'." |
| `problem.setProperty("code", "FORBIDDEN")` | Set custom code. | "Our stable error code — different from 401's `UNAUTHENTICATED`." |
| `problem.setProperty("correlationId", ...)` | Set correlation ID. | "The request's tag." |
| `response.setStatus(HttpStatus.FORBIDDEN.value())` | Set 403. | "Set HTTP status to 403." |
| `response.setContentType(MediaType.APPLICATION_PROBLEM_JSON_VALUE)` | Set content type. | "Set `application/problem+json`." |
| `try (ServletOutputStream outputStream = response.getOutputStream())` | **try-with-resources.** | "Open output stream, auto-close it." |
| `objectMapper.writeValue(outputStream, problem)` | Write JSON. | "Write the slip." |

 **🧠 Forever memory hook:** *"403 slip writer. `handle(...)` method. `code: FORBIDDEN`. Same shape as 401 slip but different code + title + status."*

 **🎯 Why two separate classes (401 and 403) and not one?** Because **Spring Security has two separate interfaces** — `AuthenticationEntryPoint` (for auth failures) and `AccessDeniedHandler` (for authz failures). **They're called in different situations**:
 - `AuthenticationEntryPoint.commence(...)` — **no valid authentication**. Called by the **entry point** (when the filter chain can't extract a valid principal).
 - `AccessDeniedHandler.handle(...)` — **valid authentication, but access denied**. Called by the **access decision manager** (when the principal's authorities don't satisfy the rule).

 **One class can't implement both interfaces cleanly** (different method signatures, different contexts). **Two classes, each focused.** **Single responsibility.**

 **🎯 Why not let Spring Security return its default 403 page?** Because **the default is an HTML page** — ugly for APIs, inconsistent with the rest of the service's Problem Details. **Our slip writers** always return **`application/problem+json`** — **consistent across all errors.** **API clients parse JSON, not HTML.** **Consistency is king.**

 **🎯 Why include `instance` (the request URI) in the slip?** Because **RFC 9457 recommends it** — it tells the client **which resource was denied**. If a client calls 5 endpoints and one returns 403, `instance` says **which one**. **Helpful for debugging.** Also included in the 401 slip — same shape.

---

# 4. Updated Integration Test (Complete File)

---

## 📄 File: `04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

Full relative path from workspace root:
`04_APPLICATION/ecommerce-platform/services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

Full path from application repository root:
`services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`

```java
package com.example.ecommerce.payment;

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
import org.springframework.test.context.TestPropertySource;
import org.testcontainers.containers.GenericContainer;
import org.testcontainers.containers.wait.strategy.Wait;
import org.testcontainers.postgresql.PostgreSQLContainer;
import org.testcontainers.utility.DockerImageName;

import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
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

@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT)
@TestPropertySource(properties = "ecommerce.payments.webhook-secret=test-webhook-secret")
class PaymentServiceIntegrationTests {
    private static final String WEBHOOK_SECRET = "test-webhook-secret";
    private static final String KEYCLOAK_IMAGE =
            "quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406";
    private static final String REALM = "payments-proof";
    private static final String AUDIENCE = "payment-service";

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
    static String readerToken;
    static String writerToken;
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
        createClientScope(adminAccessToken, "payments.read");
        createClientScope(adminAccessToken, "payments.write");
        createClient(adminAccessToken, AUDIENCE, true, List.of("payments.read", "payments.write"));
        createClient(adminAccessToken, "other-client", false, List.of());
        createUser(adminAccessToken, "payment_admin", "admin-pass");
        createUser(adminAccessToken, "payment_reader", "reader-pass");
        createUser(adminAccessToken, "payment_writer", "writer-pass");
        adminToken = passwordToken(AUDIENCE, "payment_admin", "admin-pass",
                "openid payments.read payments.write");
        readerToken = passwordToken(AUDIENCE, "payment_reader", "reader-pass", "openid payments.read");
        writerToken = passwordToken(AUDIENCE, "payment_writer", "writer-pass", "openid payments.write");
        wrongAudienceToken = passwordToken("other-client", "payment_admin", "admin-pass", "openid");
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
    void authorizeSaleCaptureRefundLifecycleAndIdempotencyWork() throws Exception {
        HttpResponse<String> sale = authorize("pay-idem-1", "corr-pay-1", """
                {"orderId":"ord_pay_1","amountMinor":2500,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(201, sale.statusCode(), sale.body());
        String paymentId = JsonPath.read(sale.body(), "$.paymentId");
        assertTrue(paymentId.startsWith("pay_"));
        assertEquals("CAPTURED", JsonPath.read(sale.body(), "$.status"));
        assertEquals(2500, ((Number) JsonPath.read(sale.body(), "$.amountMinor")).intValue());
        assertEquals(0, ((Number) JsonPath.read(sale.body(), "$.refundedAmountMinor")).intValue());
        assertEquals("USD", JsonPath.read(sale.body(), "$.currency"));
        assertTrue(JsonPath.read(sale.body(), "$.providerReference").toString().startsWith("prov_"));
        assertEquals("corr-pay-1", sale.headers().firstValue("X-Correlation-Id").orElse(null));

        assertEquals(2, outboxCount(paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.authorized.v1'
                """, Integer.class, paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));
        String authorizedPayload = jdbcTemplate.queryForObject("""
                SELECT payload::text FROM outbox
                WHERE aggregate_id = ? AND event_type = 'payments.payment.authorized.v1'
                """, String.class, paymentId);
        assertTrue(authorizedPayload.contains("ord_pay_1"));
        assertTrue(authorizedPayload.contains("prov_"));

        HttpResponse<String> replay = authorize("pay-idem-1", "corr-pay-2", """
                {"orderId":"ord_pay_1","amountMinor":2500,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(201, replay.statusCode(), replay.body());
        assertEquals(paymentId, JsonPath.read(replay.body(), "$.paymentId"));
        assertEquals(2, outboxCount(paymentId));

        HttpResponse<String> conflict = authorize("pay-idem-1", "corr-pay-3", """
                {"orderId":"ord_pay_1","amountMinor":9999,"currency":"USD",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(409, conflict.statusCode(), conflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(conflict.body(), "$.code"));

        HttpResponse<String> partialRefund = refund(paymentId, "ref-idem-1", "corr-ref-1",
                "{\"amountMinor\":1000,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(200, partialRefund.statusCode(), partialRefund.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(partialRefund.body(), "$.status"));
        assertEquals(1000, ((Number) JsonPath.read(partialRefund.body(), "$.refundedAmountMinor")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.refunded.v1'
                """, Integer.class, paymentId));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM payment_refunds WHERE payment_id = ?", Integer.class, paymentId));

        HttpResponse<String> refundReplay = refund(paymentId, "ref-idem-1", "corr-ref-2",
                "{\"amountMinor\":1000,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(200, refundReplay.statusCode(), refundReplay.body());
        assertEquals(1000, ((Number) JsonPath.read(refundReplay.body(), "$.refundedAmountMinor")).intValue());
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM payment_refunds WHERE payment_id = ?", Integer.class, paymentId));

        HttpResponse<String> refundConflict = refund(paymentId, "ref-idem-1", "corr-ref-3",
                "{\"amountMinor\":500,\"reason\":\"CUSTOMER_GOODWILL\"}");
        assertEquals(409, refundConflict.statusCode(), refundConflict.body());
        assertEquals("IDEMPOTENCY_KEY_REUSED", JsonPath.read(refundConflict.body(), "$.code"));

        HttpResponse<String> fullRemainder = refund(paymentId, "ref-idem-2", "corr-ref-4",
                "{\"amountMinor\":1500,\"reason\":\"RETURN\"}");
        assertEquals(200, fullRemainder.statusCode(), fullRemainder.body());
        assertEquals("REFUNDED", JsonPath.read(fullRemainder.body(), "$.status"));
        assertEquals(2500, ((Number) JsonPath.read(fullRemainder.body(), "$.refundedAmountMinor")).intValue());

        HttpResponse<String> overRefund = refund(paymentId, "ref-idem-3", "corr-ref-5",
                "{\"amountMinor\":1,\"reason\":\"RETURN\"}");
        assertEquals(409, overRefund.statusCode(), overRefund.body());
        assertEquals("PAYMENT_STATE_CONFLICT", JsonPath.read(overRefund.body(), "$.code"));

        HttpResponse<String> fetched = get("/v1/payments/" + paymentId);
        assertEquals(200, fetched.statusCode(), fetched.body());
        assertEquals("REFUNDED", JsonPath.read(fetched.body(), "$.status"));
    }

    @Test
    void declinedAuthorizationWritesFailedEventAndBlocksCapture() throws Exception {
        HttpResponse<String> declined = authorize("pay-idem-2", "corr-pay-declined", """
                {"orderId":"ord_pay_2","amountMinor":500,"currency":"EUR",
                 "provider":"synthetic","paymentMethodToken":"tok_declined_card"}
                """);
        assertEquals(201, declined.statusCode(), declined.body());
        String paymentId = JsonPath.read(declined.body(), "$.paymentId");
        assertEquals("FAILED", JsonPath.read(declined.body(), "$.status"));
        assertEquals("PROVIDER_DECLINED", JsonPath.read(declined.body(), "$.failureReason"));
        assertEquals(1, outboxCount(paymentId));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.failed.v1'
                """, Integer.class, paymentId));
        assertEquals(0, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));

        HttpResponse<String> capture = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-declined-1", "corr-cap-declined");
        assertEquals(409, capture.statusCode(), capture.body());
        assertEquals("PAYMENT_STATE_CONFLICT", JsonPath.read(capture.body(), "$.code"));
    }

    @Test
    void delayedCaptureTransitionsAuthorizedToCaptured() throws Exception {
        HttpResponse<String> authorized = authorize("pay-idem-3", "corr-pay-auth", """
                {"orderId":"ord_pay_3","amountMinor":1200,"currency":"GBP",
                 "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok","capture":false}
                """);
        assertEquals(201, authorized.statusCode(), authorized.body());
        String paymentId = JsonPath.read(authorized.body(), "$.paymentId");
        assertEquals("AUTHORIZED", JsonPath.read(authorized.body(), "$.status"));
        assertEquals(1, outboxCount(paymentId));

        HttpResponse<String> capture = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-delayed-1", "corr-cap-delayed-1");
        assertEquals(200, capture.statusCode(), capture.body());
        assertEquals("CAPTURED", JsonPath.read(capture.body(), "$.status"));
        assertEquals(1L, ((Number) JsonPath.read(capture.body(), "$.version")).longValue());
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));

        HttpResponse<String> captureReplay = postNoBody("/v1/payments/" + paymentId + "/capture",
                "cap-delayed-2", "corr-cap-delayed-2");
        assertEquals(200, captureReplay.statusCode(), captureReplay.body());
        assertEquals("CAPTURED", JsonPath.read(captureReplay.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject("""
                SELECT count(*) FROM outbox WHERE aggregate_id = ? AND event_type = 'payments.payment.captured.v1'
                """, Integer.class, paymentId));
    }

    @Test
    void webhookSignatureVerificationAndDeduplicationWork() throws Exception {
        String payload = "{\"eventId\":\"evt_wh_1\",\"type\":\"payment.synthetic\"}";
        String signature = hmacSha256Hex(WEBHOOK_SECRET, payload);

        HttpResponse<String> accepted = webhook("synthetic", "evt_wh_1", signature, payload);
        assertEquals(200, accepted.statusCode(), accepted.body());
        assertEquals("ACCEPTED", JsonPath.read(accepted.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM webhook_events WHERE provider = 'synthetic' AND event_id = 'evt_wh_1'",
                Integer.class));

        HttpResponse<String> duplicate = webhook("synthetic", "evt_wh_1", signature, payload);
        assertEquals(200, duplicate.statusCode(), duplicate.body());
        assertEquals("DUPLICATE_IGNORED", JsonPath.read(duplicate.body(), "$.status"));
        assertEquals(1, jdbcTemplate.queryForObject(
                "SELECT count(*) FROM webhook_events WHERE provider = 'synthetic' AND event_id = 'evt_wh_1'",
                Integer.class));

        HttpResponse<String> badSignature = webhook("synthetic", "evt_wh_2", "deadbeef", payload);
        assertEquals(401, badSignature.statusCode(), badSignature.body());
        assertEquals("INVALID_WEBHOOK_SIGNATURE", JsonPath.read(badSignature.body(), "$.code"));

        HttpResponse<String> missingSignature = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/webhooks/synthetic"))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", "evt_wh_3")
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build());
        assertEquals(400, missingSignature.statusCode(), missingSignature.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingSignature.body(), "$.code"));
    }

    @Test
    void validationNotFoundAndHealthContractsWork() throws Exception {
        HttpResponse<String> missingHeader = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/authorize"))
                .header("Content-Type", "application/json")
                .header("Authorization", "Bearer " + adminToken)
                .timeout(Duration.ofSeconds(5))
                .POST(HttpRequest.BodyPublishers.ofString("""
                        {"orderId":"ord_x","amountMinor":100,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                        """))
                .build());
        assertEquals(400, missingHeader.statusCode(), missingHeader.body());
        assertEquals("MISSING_HEADER", JsonPath.read(missingHeader.body(), "$.code"));

        HttpResponse<String> invalid = authorize("pay-invalid-1", "corr-invalid", """
                {"orderId":"","amountMinor":0,"currency":"usd",
                 "provider":"synthetic","paymentMethodToken":"x"}
                """);
        assertEquals(400, invalid.statusCode(), invalid.body());
        assertEquals("VALIDATION_ERROR", JsonPath.read(invalid.body(), "$.code"));

        HttpResponse<String> unsupportedProvider = authorize("pay-invalid-2", "corr-invalid-2", """
                {"orderId":"ord_pay_x","amountMinor":100,"currency":"USD",
                 "provider":"real-bank","paymentMethodToken":"tok_synthetic_ok"}
                """);
        assertEquals(400, unsupportedProvider.statusCode(), unsupportedProvider.body());
        assertEquals("INVALID_REQUEST", JsonPath.read(unsupportedProvider.body(), "$.code"));

        HttpResponse<String> notFound = get("/v1/payments/pay_missing");
        assertEquals(404, notFound.statusCode(), notFound.body());
        assertEquals("PAYMENT_NOT_FOUND", JsonPath.read(notFound.body(), "$.code"));

        HttpResponse<String> live = get("/health/live");
        assertEquals(200, live.statusCode(), live.body());
        assertTrue(live.body().contains("\"status\":\"UP\""));
        HttpResponse<String> ready = get("/health/ready");
        assertEquals(200, ready.statusCode(), ready.body());
        assertTrue(ready.body().contains("\"status\":\"UP\""));
        HttpResponse<String> info = get("/actuator/info");
        assertEquals(200, info.statusCode(), info.body());
        assertTrue(info.body().contains("payment-service"));
    }

    @Test
    void securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary() throws Exception {
        HttpResponse<String> noToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/pay_missing"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(401, noToken.statusCode(), noToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(noToken.body(), "$.code"));
        assertNotNull(noToken.headers().firstValue("X-Correlation-Id").orElse(null));

        HttpResponse<String> invalidToken = getWithToken("/v1/payments/pay_missing", "not-a-jwt");
        assertEquals(401, invalidToken.statusCode(), invalidToken.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(invalidToken.body(), "$.code"));

        HttpResponse<String> wrongAudience = getWithToken("/v1/payments/pay_missing", wrongAudienceToken);
        assertEquals(401, wrongAudience.statusCode(), wrongAudience.body());
        assertEquals("UNAUTHENTICATED", JsonPath.read(wrongAudience.body(), "$.code"));

        HttpResponse<String> writerAuthorized = authorizeWithToken("pay-sec-w-1", "corr-sec-w-1",
                writerToken, """
                        {"orderId":"ord_sec_pay_1","amountMinor":1200,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok","capture":false}
                        """);
        assertEquals(201, writerAuthorized.statusCode(), writerAuthorized.body());
        String paymentId = JsonPath.read(writerAuthorized.body(), "$.paymentId");
        assertEquals("AUTHORIZED", JsonPath.read(writerAuthorized.body(), "$.status"));

        HttpResponse<String> writerCapture = postNoBodyWithToken(
                "/v1/payments/" + paymentId + "/capture", "cap-sec-w-1", writerToken, "corr-sec-cap-1");
        assertEquals(200, writerCapture.statusCode(), writerCapture.body());
        assertEquals("CAPTURED", JsonPath.read(writerCapture.body(), "$.status"));

        HttpResponse<String> writerRefund = refundWithToken(paymentId, "ref-sec-w-1", writerToken,
                "corr-sec-ref-1", "{\"amountMinor\":200,\"reason\":\"SECURITY_TEST\"}");
        assertEquals(200, writerRefund.statusCode(), writerRefund.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(writerRefund.body(), "$.status"));

        HttpResponse<String> writerGet = getWithToken("/v1/payments/" + paymentId, writerToken);
        assertEquals(403, writerGet.statusCode(), writerGet.body());
        assertEquals("FORBIDDEN", JsonPath.read(writerGet.body(), "$.code"));

        HttpResponse<String> readerGet = getWithToken("/v1/payments/" + paymentId, readerToken);
        assertEquals(200, readerGet.statusCode(), readerGet.body());
        assertEquals("PARTIALLY_REFUNDED", JsonPath.read(readerGet.body(), "$.status"));

        HttpResponse<String> readerAuthorize = authorizeWithToken("pay-sec-r-1", "corr-sec-r-1",
                readerToken, """
                        {"orderId":"ord_sec_pay_2","amountMinor":100,"currency":"USD",
                         "provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}
                        """);
        assertEquals(403, readerAuthorize.statusCode(), readerAuthorize.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerAuthorize.body(), "$.code"));

        HttpResponse<String> readerCapture = postNoBodyWithToken(
                "/v1/payments/" + paymentId + "/capture", "cap-sec-r-1", readerToken, "corr-sec-cap-r");
        assertEquals(403, readerCapture.statusCode(), readerCapture.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerCapture.body(), "$.code"));

        HttpResponse<String> readerRefund = refundWithToken(paymentId, "ref-sec-r-1", readerToken,
                "corr-sec-ref-r", "{\"amountMinor\":100,\"reason\":\"SECURITY_TEST\"}");
        assertEquals(403, readerRefund.statusCode(), readerRefund.body());
        assertEquals("FORBIDDEN", JsonPath.read(readerRefund.body(), "$.code"));

        String webhookPayload = "{\"eventId\":\"evt_sec_wh_1\",\"type\":\"payment.synthetic\"}";
        String webhookSignature = hmacSha256Hex(WEBHOOK_SECRET, webhookPayload);
        HttpResponse<String> webhookOk = webhook(
                "synthetic", "evt_sec_wh_1", webhookSignature, webhookPayload);
        assertEquals(200, webhookOk.statusCode(), webhookOk.body());
        assertEquals("ACCEPTED", JsonPath.read(webhookOk.body(), "$.status"));
        HttpResponse<String> webhookBadSignature = webhook(
                "synthetic", "evt_sec_wh_2", "deadbeef", webhookPayload);
        assertEquals(401, webhookBadSignature.statusCode(), webhookBadSignature.body());
        assertEquals("INVALID_WEBHOOK_SIGNATURE", JsonPath.read(webhookBadSignature.body(), "$.code"));

        HttpResponse<String> healthNoToken = send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/health/live"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build());
        assertEquals(200, healthNoToken.statusCode(), healthNoToken.body());
    }

    private HttpResponse<String> authorize(String idempotencyKey, String correlationId, String body)
            throws Exception {
        return authorizeWithToken(idempotencyKey, correlationId, adminToken, body);
    }

    private HttpResponse<String> authorizeWithToken(
            String idempotencyKey, String correlationId, String token, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/authorize"))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> refund(String paymentId, String idempotencyKey, String correlationId, String body)
            throws Exception {
        return refundWithToken(paymentId, idempotencyKey, adminToken, correlationId, body);
    }

    private HttpResponse<String> refundWithToken(
            String paymentId, String idempotencyKey, String token, String correlationId, String body)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/" + paymentId + "/refund"))
                .header("Content-Type", "application/json")
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(body));
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> postNoBody(String path, String idempotencyKey, String correlationId)
            throws Exception {
        return postNoBodyWithToken(path, idempotencyKey, adminToken, correlationId);
    }

    private HttpResponse<String> postNoBodyWithToken(
            String path, String idempotencyKey, String token, String correlationId)
            throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .header("Idempotency-Key", idempotencyKey)
                .header("X-Correlation-Id", correlationId)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.noBody());
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> webhook(String provider, String eventId, String signature, String payload)
            throws Exception {
        return send(HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + "/v1/payments/webhooks/" + provider))
                .header("Content-Type", "application/json")
                .header("X-Provider-Event-Id", eventId)
                .header("X-Provider-Signature", signature)
                .timeout(Duration.ofSeconds(10))
                .POST(HttpRequest.BodyPublishers.ofString(payload))
                .build());
    }

    private HttpResponse<String> get(String path) throws Exception {
        return getWithToken(path, adminToken);
    }

    private HttpResponse<String> getWithToken(String path, String token) throws Exception {
        HttpRequest.Builder builder = HttpRequest.newBuilder()
                .uri(URI.create("http://localhost:" + port + path))
                .timeout(Duration.ofSeconds(10))
                .GET();
        if (token != null) {
            builder.header("Authorization", "Bearer " + token);
        }
        return send(builder.build());
    }

    private HttpResponse<String> send(HttpRequest request) throws Exception {
        return client.send(request, HttpResponse.BodyHandlers.ofString());
    }

    private int outboxCount(String paymentId) {
        Integer count = jdbcTemplate.queryForObject(
                "SELECT count(*) FROM outbox WHERE aggregate_id = ?", Integer.class, paymentId);
        return count == null ? 0 : count;
    }

    private static String hmacSha256Hex(String secret, String payload) throws Exception {
        Mac mac = Mac.getInstance("HmacSHA256");
        mac.init(new SecretKeySpec(secret.getBytes(StandardCharsets.UTF_8), "HmacSHA256"));
        byte[] raw = mac.doFinal(payload.getBytes(StandardCharsets.UTF_8));
        StringBuilder hex = new StringBuilder(raw.length * 2);
        for (byte value : raw) {
            hex.append(String.format("%02x", value));
        }
        return hex.toString();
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
                {"name":"%s","description":"Payment API scope %s","protocol":"openid-connect",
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
        String mappers = withAudience
                ? """
                  "protocolMappers":[
                   {"name":"payment-audience","protocol":"openid-connect",
                    "protocolMapper":"oidc-audience-mapper",
                    "config":{"included.client.audience":"%s","access.token.claim":"true",
                    "id.token.claim":"false"}}
                  ],
                  """.formatted(AUDIENCE)
                : "";
        String body = """
                {"clientId":"%s","enabled":true,"publicClient":true,
                 "directAccessGrantsEnabled":true,"standardFlowEnabled":false,
                 "protocol":"openid-connect",
                 "optionalClientScopes":[%s],
                 %s
                 "fullScopeAllowed":true}
                """.formatted(clientId, scopesJson, mappers);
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

 **"The inspector's security checklist — with a REAL Keycloak AND a REAL PostgreSQL started by Testcontainers."**

 **7 test methods** total — the **5 from guide 04** (with bearer token added) plus **1 new security test**. Let me count:

 1. **`authorizeSaleCaptureRefundLifecycleAndIdempotencyWork`** (guide 04) — full lifecycle with **admin bearer token**.
 2. **`declinedAuthorizationWritesFailedEventAndBlocksCapture`** (guide 04) — declined card + failed event.
 3. **`delayedCaptureTransitionsAuthorizedToCaptured`** (guide 04) — delayed capture.
 4. **`webhookSignatureVerificationAndDeduplicationWork`** (guide 04) — **unchanged**, stays JWT-free.
 5. **`validationNotFoundAndHealthContractsWork`** (guide 04) — validation + health checks (with bearer token on authorize calls).
 6. **`securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary`** — **NEW!** — the big security test.

 Wait — that's **6 tests**, not 7. Let me recount:
 - `authorizeSaleCaptureRefundLifecycleAndIdempotencyWork` (1)
 - `declinedAuthorizationWritesFailedEventAndBlocksCapture` (2)
 - `delayedCaptureTransitionsAuthorizedToCaptured` (3)
 - `webhookSignatureVerificationAndDeduplicationWork` (4)
 - `validationNotFoundAndHealthContractsWork` (5)
 - `securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary` (6)

 **6 tests.** Plus `PaymentStatusTest` (unchanged) = **7 total** in the payment-service.

### 🧒 The Keycloak container setup — explained like you're 5

 **🧒 Look at this inner class:**
 ```java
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
 ```
 **🧒 Kid explanation:** "**The Keycloak container recipe.** It:
 - Uses the **pinned Keycloak 26.8.2 image** (with digest `@sha256:8671e6...`).
 - Sets **admin username + password** to `admin`.
 - Runs `start-dev` (the dev mode command — no HTTPS required, in-memory H2 DB).
 - Exposes **port 8080** (Keycloak's HTTP port).
 - **Wait strategy:** polls the **log** for the exact line `Listening on: http://0.0.0.0:8080`. When this line appears, Keycloak is **really ready**. **Wait up to 120 seconds** (Keycloak takes 20-40s to boot on typical hardware).

 **The `static { KEYCLOAK = ...; }` block** does the **loopback port binding**:
 ```java
 KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(command -> {
     command.getHostConfig().withPortBindings(
             new PortBinding(Ports.Binding.bindIp("127.0.0.1"), ExposedPort.tcp(8080)));
 });
 ```
 **This is the KEYcloak 26 trick.** By default, Testcontainers binds to `0.0.0.0:random-port`. But Keycloak 26 **requires loopback (127.0.0.1)** for HTTP — otherwise it refuses with 'HTTPS required'. **So we explicitly bind `127.0.0.1:random-port`.** Then the tests can talk to `http://127.0.0.1:<random-port>` over plain HTTP."

 **🎯 Why reassign `KEYCLOAK = KEYCLOAK.withCreateContainerCmdModifier(...)` in the static block?** Because **`withCreateContainerCmdModifier` returns a NEW container instance** (fluent builder pattern — it doesn't mutate `this`). **So we must capture the returned instance.** If you called `KEYCLOAK.withCreateContainerCmdModifier(...)` and **ignored the result**, the modifier would never be applied. **The static block assigns the result back to `KEYCLOAK`**, so the modifier IS applied. **This is the Testcontainers fluent API gotcha.**

 **🎯 Why `addExposedPort(8080)` and `PortBinding(...8080)`?** Because **`addExposedPort` declares the container's port** (which ports to expose from the container), and **`PortBinding`** sets **HOW to map it on the host** (loopback IP + dynamic host port). **Together:** container's 8080 → `127.0.0.1:<random>`. **The random host port** is retrieved via `KEYCLOAK.getMappedPort(8080)` in the test. **No port collisions.**

### 🧒 The `@BeforeAll configureKeycloak()` method — step by step

 **🧒 This runs ONCE, before any test.** It sets up everything in Keycloak:
 1. **Get a master admin token** — via the `admin-cli` client in the `master` realm (Keycloak's built-in admin realm). Username `admin`, password `admin` (from `KC_BOOTSTRAP_ADMIN_*` env vars).
 2. **Create the realm** `payments-proof`.
 3. **Create two client scopes**: `payments.read`, `payments.write`.
 4. **Create client `payment-service`** — public, with audience mapper to `payment-service`, and optional scopes `payments.read`, `payments.write`.
 5. **Create client `other-client`** — **no audience mapper** (this is the "wrong audience" test client).
 6. **Create three users**: `payment_admin` (password `admin-pass`), `payment_reader` (password `reader-pass`), `payment_writer` (password `writer-pass`).
 7. **Get tokens for each** via the **password grant** (the real OIDC password grant):
    - `adminToken` — `payment_admin` with **both scopes**.
    - `readerToken` — `payment_reader` with **only `payments.read`**.
    - `writerToken` — `payment_writer` with **only `payments.write`**.
    - `wrongAudienceToken` — `other-client` (no audience mapper → **no `payment-service` in aud**).

 **🎯 Why create users via the Keycloak Admin REST API?** Because **Keycloak starts empty** — no realm, no clients, no users. **The test sets up what it needs** using the admin API. **This is self-contained** — if Keycloak changes its defaults, the test still works because **it creates everything it needs explicitly**. **No reliance on pre-seeded data.**

 **🎯 Why the `passwordToken(...)` helper for each user?** Because **we need real tokens** — not fake ones. The **OIDC password grant** (also called "resource owner password credentials grant") is a **standard OAuth2 flow**: POST `grant_type=password&client_id=X&username=Y&password=Z&scope=...` → returns `{access_token, refresh_token, expires_in, ...}`. **Keycloak supports it** — and it's exactly what we need for testing **without a browser**. **Real protocol, real tokens.**

 **🎯 Why `wrongAudienceToken` with `other-client`?** Because **we need to prove the audience check works**. The `other-client` client has **no audience mapper**, so its tokens **don't have `payment-service` in `aud`**. When presented to the payment-service, the **audience validator fails** → **401 UNAUTHENTICATED**. **If this test passes, the audience check is real.** If it were skipped, **tokens from other clients could access payment-service** — a **serious multi-tenant security hole**.

### 🧒 The `@TestPropertySource` annotation — quick note

```java
@TestPropertySource(properties = "ecommerce.payments.webhook-secret=test-webhook-secret")
```
 **🧒 Kid explanation:** "**Override one property for this test class.** The webhook secret in tests is `test-webhook-secret` (not `local-synthetic-webhook-secret`). **Why?** Because the test code computes HMAC signatures using `WEBHOOK_SECRET = "test-webhook-secret"`. **The service must use the same secret.** The `@TestPropertySource` sets it. **Test-specific override — doesn't affect production config.**"

 **🎯 Why not just use the default from `application.yml`?** Because **the test explicitly computes HMACs with `WEBHOOK_SECRET`**. If we relied on the default, and someone changed the default in `application.yml`, the tests would break. **Explicit test config is more robust** — the test knows exactly what secret it's testing with. **Isolation from production config.**

### 🧒 The star test — `securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary`

 **🧒 This is the NEW test method. Let me walk through every scenario it proves:**

 **Scenario 1 — No token at all:**
 - `GET /v1/payments/pay_missing` with no `Authorization` header → **401 UNAUTHENTICATED**.
 - **Correlation ID present** in response header.
 - **Proves:** deny-by-default for unauthenticated requests.

 **Scenario 2 — Malformed token:**
 - `GET /v1/payments/pay_missing` with `Authorization: Bearer not-a-jwt` → **401 UNAUTHENTICATED**.
 - **Proves:** garbage tokens rejected.

 **Scenario 3 — Wrong audience:**
 - `GET /v1/payments/pay_missing` with `wrongAudienceToken` (from `other-client`) → **401 UNAUTHENTICATED**.
 - **Proves:** audience check works — a token from another client cannot access payment-service.

 **Scenario 4 — Writer token on write endpoints (should succeed):**
 - `writerToken` calls `POST /authorize` → **201**, status `AUTHORIZED` (capture:false).
 - `writerToken` calls `POST /capture` → **200**, status `CAPTURED`.
 - `writerToken` calls `POST /refund` → **200**, status `PARTIALLY_REFUNDED`.
 - **Proves:** `payments.write` token can do all three write operations.

 **Scenario 5 — Writer token on read endpoint (should fail):**
 - `writerToken` calls `GET /v1/payments/{paymentId}` → **403 FORBIDDEN**.
 - **Proves:** write-only token cannot read. **Least privilege.**

 **Scenario 6 — Reader token on read endpoint (should succeed):**
 - `readerToken` calls `GET /v1/payments/{paymentId}` → **200**, status `PARTIALLY_REFUNDED`.
 - **Proves:** read-only token can read.

 **Scenario 7 — Reader token on write endpoints (should fail):**
 - `readerToken` calls `POST /authorize` → **403 FORBIDDEN**.
 - `readerToken` calls `POST /capture` → **403 FORBIDDEN**.
 - `readerToken` calls `POST /refund` → **403 FORBIDDEN**.
 - **Proves:** read-only token cannot write. **Least privilege.**

 **Scenario 8 — Webhook without JWT (should work with valid HMAC):**
 - `POST /v1/payments/webhooks/synthetic` with **valid HMAC signature** (computed with `WEBHOOK_SECRET`) and **no JWT** → **200 ACCEPTED**.
 - **Proves:** the webhook boundary uses HMAC, not JWT.

 **Scenario 9 — Webhook with bad HMAC (should fail):**
 - `POST /v1/payments/webhooks/synthetic` with **invalid signature** `"deadbeef"` → **401 INVALID_WEBHOOK_SIGNATURE**.
 - **Proves:** bad HMAC rejected.

 **Scenario 10 — Health without token (should work):**
 - `GET /health/live` with **no token** → **200**.
 - **Proves:** health endpoint is public.

 **🧠 Forever memory hook:** *"10 scenarios in one test: no-token, bad-token, wrong-audience, writer-writes-OK, writer-reads-403, reader-reads-OK, reader-writes-403, webhook-OK-no-JWT, webhook-bad-sig-401, health-no-token-200."*

 **🎯 Why so many scenarios in one test?** Because **they're all about the SAME security boundary**. Splitting into 10 test methods would:
 - Multiply container startup cost (Keycloak takes 30s to start; you'd start it 10 times if each test class used its own).
 - Make the setup code (creating realm, clients, users, tokens) run 10 times.
 - Make it harder to see "the whole security picture in one place".

 **One big test = one container startup = one coherent story.** **The test method name (`securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary`) tells you what it proves.** Inside, the 10 scenarios **tell the story in sequence**. **Readable, cohesive, fast.**

 **🎯 Why the writer-token creates a payment in scenario 4 (before scenario 5 tests writer-GET-403)?** Because **scenario 5 needs a real `paymentId`** to test GET. **The write-created payment from scenario 4 is reused in scenario 5.** **Chained test setup** — one scenario sets up state for the next. **Efficient, minimal.**

### 🧒 The existing tests — what changed?

 **🧒 Minimal change:** the `authorize(...)`, `refund(...)`, `postNoBody(...)`, `get(...)` helper methods now **add `Authorization: Bearer adminToken`** to every request. **The test logic itself is unchanged** — same asserts, same flows.

 **The webhook tests stay JWT-free** — `webhook(...)` method does NOT add `Authorization`. **Because webhooks don't use JWTs.** **The HMAC boundary is the security for webhooks.**

 **The health tests stay JWT-free** — `GET /health/live` still works with no token. **Public endpoints remain public.**

 **🧠 Forever memory hook:** *"5 tests updated (add bearer token). 1 test new (10 security scenarios). 1 test unchanged (PaymentStatusTest). Webhook tests stay JWT-free. Health tests stay public."*

---

# 5. Environment, Commands and Validation

---

## 🐳 Real Local Dependency Images (Pinned)

```text
postgres:18.7
quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406
```

Keycloak runs `start-dev` with loopback port binding; PostgreSQL 18.7 runs via Testcontainers. Both are real local services used by integration tests (no mocks).

 **🧒 Kid explanation of the images:**
 - **`postgres:18.7`** — "Real PostgreSQL 18.7 — the payment database."
 - **`quay.io/keycloak/keycloak@sha256:8671e6d0...`** — "**Real Keycloak 26.8.2** — the OIDC identity provider. **Pinned by digest** (not a tag) so we test against the **exact same version every time.** **No surprise updates.** The digest is a **cryptographic hash of the image** — if the image changes even slightly, the digest changes, and Docker refuses to pull it. **Supply-chain security.**"

 **🎯 Why pin by digest (`@sha256:...`) and not by tag (`:26.8.2`)?** Because **tags are mutable** — someone could push a new image under `:26.8.2` (malicious or accidental). **Digests are immutable** — the digest **is** the content hash. **If the image changes, the digest changes.** **So `@sha256:8671e6...` guarantees we test against the exact image the previous run tested against.** **Reproducible tests.** **This is the same principle as the Gradle wrapper SHA-256 from guide 01** — **pin the fingerprint, not the label.**

 **🎯 Why `quay.io/keycloak/keycloak` and not `keycloak/keycloak` (Docker Hub)?** Because **Quay is Red Hat's official registry** — the **authoritative source** for Keycloak images. **Docker Hub has a Keycloak image too** but **Quay is where Red Hat publishes official releases first**. **Safer, more direct.** **Same image content, more trusted source.**

---

## 🎬 Run Tests/Build in Temporary Copy or After Applying

```bash
WORKSPACE_ROOT="/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0"
APP_ROOT="$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform"
JDK21="/private/var/folders/ng/7vx_3sc56px7c_ct5pkqjqcc0000gn/T/opencode/tools/jdk-21.0.13.1+2/Contents/Home"

export JAVA_HOME="$JDK21"
export PATH="$JAVA_HOME/bin:$PATH"

cd "$APP_ROOT/services/payment-service"
./gradlew --no-daemon --console=plain --write-locks clean build
```

 **🧒 Kid explanation of the commands:**
 - **`export JAVA_HOME=...`** — "Use this Java."
 - **`cd .../payment-service`** — "Go into the vault."
 - **`./gradlew --write-locks clean build`** — "Turn the golden key, take the photos, clean the room, build everything."
 - **"Docker must be running"** — "Testcontainers needs Docker to start PostgreSQL 18.7 AND Keycloak 26.8.2. **Keycloak takes 30-60s to start** — the tests wait for the log line `Listening on: http://0.0.0.0:8080`. **Be patient.**"

Expected payment-service test output after applying this slice:

```text
BUILD SUCCESSFUL
PaymentStatusTest > lifecycleAllowsOnlyDefinedTransitions() PASSED
PaymentServiceIntegrationTests > authorizeSaleCaptureRefundLifecycleAndIdempotencyWork() PASSED
PaymentServiceIntegrationTests > declinedAuthorizationWritesFailedEventAndBlocksCapture() PASSED
PaymentServiceIntegrationTests > delayedCaptureTransitionsAuthorizedToCaptured() PASSED
PaymentServiceIntegrationTests > webhookSignatureVerificationAndDeduplicationWork() PASSED
PaymentServiceIntegrationTests > validationNotFoundAndHealthContractsWork() PASSED
PaymentServiceIntegrationTests > securityEnforcesJwtAudienceScopesAndKeepsWebhookSignatureBoundary() PASSED
```

 **🧒 Read it like a story:**
 - `PaymentStatusTest` — "The traffic light unit test (unchanged from guide 04)."
 - **Six `PaymentServiceIntegrationTests`** — "The 5 lifecycle tests (now with bearer tokens) + 1 new security test."
 - **Every `PASSED`** — "All green."
 - **`BUILD SUCCESSFUL`** — "🎉 The vault is secured and works."

Root validation:

```bash
cd "$APP_ROOT"
./scripts/verify-wrappers.sh
./scripts/build-all.sh
./scripts/test-all.sh
```

Expected: all 8 services build and test successfully with secured catalog, order, inventory and payment services. Note that root scripts start real Docker dependencies and may take several minutes; all mandatory gates must pass before deployment is allowed.

 **🧒 Kid translation:** "Walk to the front door. Check all 8 golden keys. Build all 8 shops. Test all 8 shops. **Everyone must be green.** **Note: this takes several minutes** because it starts **8 services with real Docker dependencies** (Postgres for each, Keycloak for the security slices, MinIO for invoice-service). **Plan your coffee break.**"

Static diagnostics validation performed in temporary copy:

- Eclipse ECJ `-warn:+resource,+unused` on payment-service main + test sources: 0 warnings.
- No `@SuppressWarnings("resource")` used anywhere.
- Build/test validated in temporary copy with all 8 services; root `build-all.sh` passed.

 **🧒 Kid explanation of "ECJ `-warn:+resource,+unused`":** "**The Eclipse compiler with extra-strict warnings:** `+resource` = warn about unclosed resources (like streams), `+unused` = warn about unused imports/variables. **The code has ZERO warnings** — every stream is in try-with-resources, no unused imports. **And no `@SuppressWarnings` escape hatches** — the code is genuinely clean. **If you add a new file with a leak, the build fails.** **Quality enforced by the compiler.**"

---

## 🚀 Manual Local Run and Authenticated HTTP Flow

Start PostgreSQL:

```bash
docker run --rm -d --name ecom-payments-postgres \
  -p 127.0.0.1:5432:5432 \
  -e POSTGRES_DB=payments \
  -e POSTGRES_USER=payments \
  -e POSTGRES_PASSWORD=payments \
  postgres:18.7
```

### 🧒 What this command does

 **🧒 "Start the payment database."**
 - `-p 127.0.0.1:5432:5432` — "Expose Postgres on host port 5432."
 - `-e POSTGRES_DB=payments` — "Database name."
 - `-e POSTGRES_USER=payments` — "Username."
 - `-e POSTGRES_PASSWORD=payments` — "Password."
 - `postgres:18.7` — "The Postgres image."

Start Keycloak on loopback HTTP:

```bash
docker run --rm -d --name ecom-payments-keycloak \
  -p 127.0.0.1:18080:8080 \
  -e KC_BOOTSTRAP_ADMIN_USERNAME=admin \
  -e KC_BOOTSTRAP_ADMIN_PASSWORD=admin \
  quay.io/keycloak/keycloak@sha256:8671e6d0c04be1cbad611282a4f01180c548af08a2b028686b00245e90c24406 \
  start-dev
```

### 🧒 What this command does

 **🧒 "Start the security office (Keycloak)."**
 - `-p 127.0.0.1:18080:8080` — "**Loopback-only binding** — Keycloak 26 requires 127.0.0.1 for HTTP. Expose container's 8080 as host's 18080. **NOT `0.0.0.0`** — that would make Keycloak think it needs HTTPS."
 - `-e KC_BOOTSTRAP_ADMIN_USERNAME=admin` — "Admin username."
 - `-e KC_BOOTSTRAP_ADMIN_PASSWORD=admin` — "Admin password."
 - `quay.io/keycloak/keycloak@sha256:8671e6d0...` — "**Pinned Keycloak 26.8.2 image** — same as tests."
 - `start-dev` — "Dev mode (no HTTPS, in-memory DB, fast startup). **Not for production.**"

Configure realm `payments-proof`, public client `payment-service` with audience mapper `payment-service`, optional scopes `payments.read`/`payments.write`, and synthetic users `payment_admin`, `payment_reader`, `payment_writer` as in the integration test. Obtain a token:

```bash
TOKEN=$(curl -s -X POST \
  http://127.0.0.1:18080/realms/payments-proof/protocol/openid-connect/token \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode 'grant_type=password' \
  --data-urlencode 'client_id=payment-service' \
  --data-urlencode 'username=payment_admin' \
  --data-urlencode 'password=admin-pass' \
  --data-urlencode 'scope=openid payments.read payments.write' | jq -r .access_token)
```

### 🧒 What this command does

 **🧒 "Get a wristband (token) for `payment_admin`."**
 - **URL:** `http://127.0.0.1:18080/realms/payments-proof/protocol/openid-connect/token` — "The **token endpoint** in the `payments-proof` realm. This is the **standard OIDC path** for the password grant."
 - **`grant_type=password`** — "The **OAuth2 password grant** — I have username + password, give me a token."
 - **`client_id=payment-service`** — "Which client am I?"
 - **`username=payment_admin`** — "Who am I?"
 - **`password=admin-pass`** — "My password."
 - **`scope=openid payments.read payments.write`** — "**Which scopes do I want?** `openid` is required for OIDC; `payments.read` + `payments.write` are the API scopes."
 - **`jq -r .access_token`** — "**Extract the `access_token` field** from the JSON response. **`jq` is a JSON parser** — `-r` = raw output (no quotes)."
 - **Assign to `$TOKEN`** — "Save it in the `$TOKEN` variable for later `curl` calls."

 **🧒 Kid explanation of what a token looks like:** "**A token is a long string** — three parts separated by dots: `header.payload.signature`. The header says 'this is a JWT'. The payload says 'sub: payment_admin, scope: payments.read payments.write, aud: payment-service, iss: http://127.0.0.1:18080/realms/payments-proof, exp: 1234567890'. The signature is the **wax seal** — the IdP's cryptographic signature. **You can decode it (Base64) but you can't forge it** — the signature would fail. **That's the JWT magic.**"

 **🎯 Why the `scope=openid payments.read payments.write`?** Because **`openid` enables OIDC (adds the `sub`, `iss`, `aud` claims)**. **The `payments.read` and `payments.write` are the API scopes** — they get added to the `scope` claim in the token. **Without `openid`, you'd get a plain OAuth2 token without identity claims.** **Without the payment scopes, you'd get a token with no API permissions.** **All three are needed.** **Also: `payment_admin` user must have these scopes assigned as `optionalClientScopes`** — the test setup does this (`createClient` with `List.of("payments.read", "payments.write")`).

Run service:

```bash
cd "$APP_ROOT/services/payment-service"
OAUTH_ISSUER_URI=http://127.0.0.1:18080/realms/payments-proof \
OAUTH_AUDIENCE=payment-service \
DB_URL=jdbc:postgresql://127.0.0.1:5432/payments \
PAYMENT_WEBHOOK_SECRET=local-synthetic-webhook-secret \
./gradlew --no-daemon bootRun
```

### 🧒 What each env var does

| Env var | Meaning | Kid explanation |
|---|---|---|
| `OAUTH_ISSUER_URI` | Where the security office is. | "Which Keycloak realm to trust? `http://127.0.0.1:18080/realms/payments-proof`." |
| `OAUTH_AUDIENCE` | Which audience to require. | "Which audience? `payment-service`." |
| `DB_URL` | Database URL. | "Where's the database?" |
| `PAYMENT_WEBHOOK_SECRET` | Wax-seal secret. | "The shared HMAC secret for the chute." |

Authenticated and negative smoke calls:

```bash
curl -i -X POST http://localhost:8080/v1/payments/authorize \
  -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -H 'Idempotency-Key: demo-payment-001' \
  -H 'X-Correlation-Id: local-payments-1' \
  -d '{"orderId":"ord_demo_1","amountMinor":1299,"currency":"USD","provider":"synthetic","paymentMethodToken":"tok_synthetic_ok"}'

curl -i http://localhost:8080/v1/payments/<PAYMENT_ID> \
  -H "Authorization: Bearer $TOKEN"

curl -i http://localhost:8080/v1/payments/<PAYMENT_ID>
# 401 UNAUTHENTICATED Problem Details
curl -i http://localhost:8080/health/live
# 200 without token
```

 **🧒 Kid explanation of the four `curl` calls:**
 1. **Authorize with token** — "Send an authorize request **with the yellow wristband**. Should get **201** with `paymentId`. **This is a real payment.**"
 2. **Get payment with token** — "Fetch the payment **with the wristband**. Should get **200** with the payment details."
 3. **Get payment WITHOUT token** — "Try to fetch **without any wristband**. Should get **401 UNAUTHENTICATED** (the bouncer says no)."
 4. **Health WITHOUT token** — "Check `/health/live` **without any wristband**. Should get **200** — health endpoints are **public**."

Webhook call without JWT (signed with local secret):

```bash
PAYLOAD='{"eventId":"evt_demo_1","type":"payment.synthetic"}'
SIG=$(printf '%s' "$PAYLOAD" | openssl dgst -sha256 -hmac 'local-synthetic-webhook-secret' -hex | awk '{print $NF}')
curl -i -X POST http://localhost:8080/v1/payments/webhooks/synthetic \
  -H 'Content-Type: application/json' \
  -H 'X-Provider-Event-Id: evt_demo_1' \
  -H "X-Provider-Signature: $SIG" \
  -d "$PAYLOAD"
# 200 ACCEPTED; bad signature -> 401 INVALID_WEBHOOK_SIGNATURE
```

### 🧒 What these commands do

 **🧒 "Compute a wax seal and drop it in the chute."**
 - **`PAYLOAD='...'`** — "The envelope content — a small JSON."
 - **`SIG=$(printf '%s' "$PAYLOAD" | openssl dgst -sha256 -hmac 'local-synthetic-webhook-secret' -hex | awk '{print $NF}')`** — "**Compute the wax seal** using `openssl`. `-sha256` = the hash algorithm. `-hmac 'secret'` = the shared secret. `-hex` = output as hex. `awk '{print $NF}'` = grab the last field (the hex signature). **This produces the same 64-char hex that the service will compute and compare.**"
 - **`curl -X POST /v1/payments/webhooks/synthetic`** — "**Drop the envelope in the chute.** NO `Authorization` header — no wristband."
 - **`-H 'X-Provider-Event-Id: evt_demo_1'`** — "**The envelope's ID** — for dedup."
 - **`-H "X-Provider-Signature: $SIG"`** — "**The wax seal** — for verification."
 - **`-d "$PAYLOAD"`** — "**The envelope's content.**"
 - **Response:** `200 ACCEPTED` (first time) or `200 DUPLICATE_IGNORED` (retry) or `401 INVALID_WEBHOOK_SIGNATURE` (bad seal).

 **🎯 Why `openssl dgst -sha256 -hmac`?** Because **that's the standard command** to compute HMAC-SHA256. **`openssl` is available on macOS and Linux** — no extra install. **The output matches what the service computes in `WebhookVerifier`** (using Java's `Mac.getInstance("HmacSHA256")`). **Same algorithm, same secret, same result.** **This proves the HMAC is compatible end-to-end.**

Cleanup:

```bash
docker rm -f ecom-payments-postgres ecom-payments-keycloak
```

### 🧒 What this command does

 **🧒 "Delete the two containers."** `-f` = force (even if running). "**Clean up after yourself.**"

---

## 🚦 Deployment Report Gate

For real deployment, the deployment report must be generated only from executed checks and must record PASS/FAIL for every required category: unit, integration, contract, smoke, complete HTTP flow, edge case, chaos/failure injection, regression, white box, ad-hoc and black-box tests. Any failure or skipped mandatory check must mark the deployment report FAILED and block deployment. Local PostgreSQL/Keycloak validation is a pre-deployment prerequisite, not a cloud deployment result.

 **🧒 Kid explanation of "deployment report gate":** "**Before the family can open the vault to the world (deploy to production), they need a REPORT** showing that **ALL** the tests passed:
 - **Unit tests** — pure logic (like `PaymentStatusTest`).
 - **Integration tests** — real Keycloak + real Postgres (like `PaymentServiceIntegrationTests`).
 - **Contract tests** — do we honor the API spec?
 - **Smoke tests** — does it start and respond?
 - **Complete HTTP flow** — create → read → refund → verify all steps.
 - **Edge case** — what if the token is expired? wrong audience?
 - **Chaos** — what if the DB crashes?
 - **Regression** — did we break anything from earlier?
 - **White box** — internal code coverage.
 - **Ad-hoc** — someone's manual test.
 - **Black-box** — external tester, no code knowledge.

 **The report lists PASS or FAIL for each.** **Any FAIL or SKIP → report FAILED → no deploy.** **The gate is binary — either everything passed, or you don't ship.** **Local Postgres + Keycloak results are the FIRST gate, not the final one.** **Real cloud deployment needs its own approved cloud lab.**"

 **🎯 Why is the gate so strict?** Because **payment-service touches money** (even synthetically). **A single bug = wrong refunds, double charges, security holes.** **The strict gate protects customers.** **The report is auditable** — you can show it to auditors, regulators, security teams. **"All tests passed" is evidence.** **"I think it works" is not.** **The gate is the discipline.**

---

## 🔮 Follow-Up Queue

This slice is `13`. Next reference in follow-up queue is `14-INVOICE-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md`, then security slices for audit/notification/analytics (`15`–`17`), then outbox Kafka relay/schema compatibility slices (`18+`), then remaining deferred slices. No applied slice may be overwritten; create a new numbered reference `.md` each time.

 **🧒 Kid translation of the queue:** "**What's next:** apply the same security pattern to `invoice-service` (book 14), then `audit-service` (15), `notification-service` (16), `analytics-service` (17). **After that:** Kafka relay + schema registry (18+). **After that:** remaining deferred slices (real payment provider, HSM, mTLS, cloud deployment). **Never overwrite an applied book** — always create a new numbered one."

---

## 🎬 Final Mermaid — The Whole Payment-Service Security Story in One Memorable Picture

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TB
    subgraph STORY["📖 THE STORY OF PAYMENT-SERVICE SECURITY"]
        A["🏦 The vault (from guide 04)<br/>had NO security"]
        B["🔐 Install Keycloak<br/>(the security office)"]
        C["🎫 Build JWT decoder<br/>(issuer + audience check)"]
        D["🚪 Build 3 doors:<br/>write (yellow), read (blue),<br/>webhook (wax seal)"]
        E["🛡️ Deny by default<br/>(last rule)"]
        F["📋 Build 401 + 403 slip writers"]
        G["🧪 Real Keycloak + Postgres tests"]
        H["✅ All 6 tests pass"]

        A --> B --> C --> D --> E --> F --> G --> H
    end

    subgraph TESTS["🧪 THE 10 SECURITY SCENARIOS"]
        T1["1. No token → 401"]
        T2["2. Bad token → 401"]
        T3["3. Wrong audience → 401"]
        T4["4. Writer writes → 201/200 ✅"]
        T5["5. Writer reads → 403"]
        T6["6. Reader reads → 200 ✅"]
        T7["7. Reader writes → 403"]
        T8["8. Webhook + valid HMAC → 200 ✅"]
        T9["9. Webhook + bad HMAC → 401"]
        T10["10. Health no token → 200 ✅"]
    end

    subgraph LESSONS["⚠️ THE 11 TRUTHS"]
        L1["1. Service-only writes<br/>(no customer scope)"]
        L2["2. Webhook: no JWT, yes HMAC<br/>(two-worlds pattern)"]
        L3["3. No card data<br/>(synthetic tokens only)"]
        L4["4. Webhook secret from secret<br/>manager in prod"]
        L5["5. REAL Keycloak 26.8.2<br/>(not a mock)"]
        L6["6. Loopback binding required<br/>(Keycloak HTTP)"]
        L7["7. Issuer normalization<br/>(no trailing slash)"]
        L8["8. RFC 9457 401/403<br/>(with correlationId)"]
        L9["9. Stateless (no cookies, no CSRF)"]
        L10["10. Existing payment logic<br/>preserved (5 tests pass)"]
        L11["11. Zero warnings<br/>(no @SuppressWarnings)"]
    end

    H -.-> TESTS
    H -.-> LESSONS

    classDef story fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1;
    classDef test fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    classDef success fill:#E8F5E9,stroke:#2E7D32,stroke-width:3px,color:#1B5E20,font-weight:bold;
    classDef fail fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef lesson fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;

    class A,B,C,D,E,F,G story;
    class T1,T2,T3,T5,T7,T9 fail;
    class T4,T6,T8,T10 success;
    class H success;
    class L1,L2,L3,L4,L5,L6,L7,L8,L9,L10,L11 lesson;
```

---

## 🎓 The Five Forever Lessons From This Guide

 **If you remember only five things from this entire document, remember these:**

 1. **🎫 The wristband (JWT) — three checks.** The gate checks: (1) **signature** (using public keys from JWKS), (2) **issuer** (`iss` matches our Keycloak), (3) **audience** (`aud` contains `payment-service`). **All must pass.** **A token from another IdP or another audience is rejected.**
 2. **🎨 The two colors (scopes).** `payments.write` = **yellow** (authorize, capture, refund). `payments.read` = **blue** (GET payment). **Separate wristbands for separate doors. Least privilege.**
 3. **🖋️ The wax seal (HMAC) — the other world.** The webhook chute doesn't take wristbands (the provider is a machine). **It takes wax seals** (`X-Provider-Signature` — HMAC-SHA256). **Bad seal = 401 `INVALID_WEBHOOK_SIGNATURE`.** **The two auth worlds (JWT for humans, HMAC for machines) stay separate.**
 4. **🚫 Deny by default — the last rule.** `anyRequest().denyAll()` at the end. **Every new endpoint is DENIED until explicitly opened.** **Fail safe, not fail open.**
 5. **📋 The two slip writers (401/403).** **401 UNAUTHENTICATED** — no valid JWT. **403 FORBIDDEN** — valid JWT, wrong scope. **Both are RFC 9457 Problem Details** with `code` + `correlationId` + `instance`. **No secrets leaked.**

 **🧠 The sentence to tattoo on your brain:**
 *"JWT = who are you + who sent you + which building. Scope = which door. HMAC = wax seal for machines. Deny-by-default = safety net. 401 = no identity. 403 = wrong color."*

---

## 🏁 The End of the Guide — What You Have Built

You have now:
- ✅ **Added 3 NEW files** — `SecurityConfig.java` (the bouncer rulebook), `RestAuthenticationEntryPoint.java` (the 401 slip writer), `RestAccessDeniedHandler.java` (the 403 slip writer).
- ✅ **Updated 4 files** — `build.gradle` (+ OAuth2 resource server starter), `application.yml` (+ issuer/audience config), `README.md` (+ security section), `PaymentServiceIntegrationTests.java` (+ real Keycloak + security test).
- ✅ **Preserved 25+ files** — the entire payment logic from guide 04 is untouched.
- ✅ **Wired a real Keycloak 26.8.2** — pinned by digest, runs `start-dev` with loopback binding, tests create realm + clients + scopes + users via Admin REST API, and obtain **real JWTs** via the OIDC password grant.
- ✅ **Implemented JWT validation** — signature via JWKS, issuer (normalized), audience (`payment-service`), timestamp (via `JwtValidators.createDefaultWithIssuer`).
- ✅ **Implemented scope enforcement** — `payments.write` for authorize/capture/refund, `payments.read` for GET payment, **deny-by-default** as the last rule.
- ✅ **Kept the webhook boundary clean** — `permitAll()` in the security chain, but HMAC-SHA256 verification + event-ID deduplication still enforced inside `WebhookService`/`WebhookVerifier` (unchanged from guide 04). **Two worlds: JWT for API, HMAC for webhooks.**
- ✅ **Implemented RFC 9457 401/403** — `application/problem+json`, `code: UNAUTHENTICATED` or `FORBIDDEN`, `instance`, `correlationId`. **Try-with-resources on the output stream — zero warnings.**
- ✅ **Wrote 6 integration tests + 1 unit test** — the 5 lifecycle tests now send bearer tokens; the new **10-scenario security test** proves: no-token→401, bad-token→401, wrong-audience→401, writer-writes-OK, writer-reads-403, reader-reads-OK, reader-writes-403, webhook-OK-no-JWT, webhook-bad-sig-401, health-no-token-200.
- ✅ **Documented 11 validated security truths** — service-only writes, webhook two-worlds, no card data, secret manager in prod, real Keycloak, loopback binding, issuer normalization, Problem Details, stateless, existing behavior preserved, zero warnings.
- ✅ **Prepared the queue** — invoice/audit/notification/analytics security slices (14–17), then Kafka relay (18+), then remaining deferred slices.

**The vault is now secured — three doors, one chute, deny by default, two slip writers, all proven against real Keycloak + real Postgres in Docker.** 🎉

 **🧒 The final kid summary:** "You gave the vault **a bouncer** (SecurityConfig), **two slip writers** (401 + 403), **three colored doors** (yellow write, blue read, wax-seal chute), and **a real security office** (Keycloak). You tested **10 ways to break in** — every one of them got the **polite slip** they deserved. **The vault is locked down and works.** 🏦🔒"