# 32A — Payment Provider Real Sandbox: Easy Step-by-Step Recipe (Companion to Reference 32)

> **What this file is:** simple, ordered recipe to understand and remove the limitations of reference `32`.
> **Status:** DOCUMENTATION ONLY — nothing in this file is applied/cloud-tested yet.
> **Revision:** 2 (2026-12-16) — rewritten as baby-step recipe with story/analogy, jargon dictionary, exact current code map, verified official Stripe URLs/date, future code edit plan and traceability/change log (see section 11).
> **Next code change:** when you are ready, create a **new numbered reference** after the current roadmap turn; do not overwrite reference `32`.
> **Official docs checked on 2026-12-16:** Stripe Testing <https://docs.stripe.com/testing>, Stripe Webhooks <https://docs.stripe.com/webhooks>, Stripe API Keys <https://docs.stripe.com/keys>. Provider UI labels can change; always verify the same page again before clicking.
> **Tracking rule:** if a detail is not written in this `.md` file or in `SERVICE_REFERENCE_MAP.md`, do not rely on a chat summary. Every future change to this guide must add a numbered entry in section 11 (revision/tracking log).

## Start here — real-life analogy, why it matters, and numbered visual map (reference 32A)

**Analogy in plain words:** 32A is the real carpenter detailed recipe for replacing the toy cash register with a real bank sandbox register later: you still need approved test keys, webhook tunnel/URL, test cards, signature secret, and adult-approved budget — you cannot pretend the toy register is a real bank.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Recipe for real sandbox register | **Approved provider test-mode setup (Stripe test keys/webhook CLI)** | Step-by-step approved real-sandbox lab for the 12 limitations of slice 32. | Mistaking toy logic for real external provider behavior. |
| Secret signing book | **Provider webhook secret/HMAC rules + key rotation** | Real provider secrets must be stored outside Git and rotated. | Leaked keys/forged webhooks. |
| Adult approval slip | **Account/region/budget/approval gates + tracking log** | Cloud/provider network calls require explicit approval and cleanup. | Unapproved spend/real customer data. |
| Checklist of unfinished work | **Limitation-to-step checklist + revision/chat traceability** | Converts each slice-32 limitation into concrete future code/edit steps. | Hidden gaps/fake completed integration claims. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Read the 12 limitations and approved Stripe official docs links (date-checked). | Understands exactly what is missing from slice 32. | Can name each limitation and its target code change. |
| 2 | Do not create provider account/keys without explicit human approval. | Avoids accidental cost/real data/network calls. | No secrets committed; no unapproved calls. |
| 3 | Follow Path A local recipe only after approval and store secrets outside Git. | Demonstrates real sandbox without leaking credentials. | Provider test payment/webhook verified and cleaned up. |
| 4 | Update tracking log and tests when implemented. | Keeps limitation status truthful. | No production provider claim until tracked evidence exists. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
grep -n "limitation\|Limitation\|Path A\|tracking" 04_APPLICATION/ecommerce-platform/docs/32A-PAYMENT-PROVIDER_REAL_SANDBOX_AND_WEBHOOK_PRODUCTION_LIMITATIONS_RESOLUTION_FULL_REFERENCE.md | head
```

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing “Validation commands and actual evidence” section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.
### Mermaid visual map (numbered steps, high-contrast theme, short labels)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":50,"rankSpacing":60,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. Read 32 limitation list and 32A mapping"]:::step
    S2["2. Wait for human provider/budget approval"]:::security
    S3["3. Create test-mode account/keys/webhook endpoint after approval"]:::data
    S4["4. Implement provider adapter/verification tests and record evidence"]:::verify
    S5["5. Keep toy synthetic mode default; no cloud/prod claim"]:::warn
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## 0. The 30-second story (real-life analogy)

Imagine a shop cashier:

| Real life | Technical name | What it means here |
|---|---|---|
| Cashier takes your order money | `payment-service` | Our Java service that records payments |
| Cashier does **not** keep your credit card | PCI / no-card-data rule | We only pass a **token** (`tok_...`) or provider reference (`sbx_...`), never card number/CVV |
| Cashier has a card machine | Payment provider | Real world: Stripe/Adyen/etc. Local world: our fake machine |
| Cashier uses instruction manual | `PaymentProvider` ACL | Java interface `PaymentProvider` + `PaymentProviderRouter` |
| Toy cash register | `SyntheticPaymentProvider` | Existing local deterministic provider (`provider=synthetic`) |
| Practice cash register | `SandboxPaymentProvider` | Existing local deterministic sandbox (`provider=sandbox`) |
| Real bank's practice machine | Real provider sandbox | Stripe **test mode/sandbox** or another provider's test environment. **Not connected yet.** |
| Bank sends a signed receipt letter | Webhook | Provider HTTP POST to our `/v1/payments/webhooks/{provider}` |
| Letter has a wax seal | HMAC signature | `X-Provider-Signature` / provider signature header |
| Letter has an expiry stamp | Timestamp + tolerance | `X-Provider-Timestamp`; old/future letters rejected |
| Clerk writes incoming letters in a logbook | `webhook_events` dedup | Same provider + event ID ignored as duplicate |
| Clerk checks letter against shop ledger | Reconciliation | `WebhookReconciliationService` changes `AUTHORIZED -> CAPTURED/FAILED` and writes outbox event |
| Clerk notices letter amount/order doesn't match | Mismatch / conflict | HTTP 409 `RECONCILIATION_CONFLICT`; no money state changed |
| Keys locked in a safe | Secret manager / Vault | Future slice `43`; local now uses env variables |
| Clerk's key ring changes padlock | Secret rotation | Add new key, allow old+new briefly, then remove old |
| Traffic guard at door | WAF / firewall / allowlist | Future Terraform ingress slice `46` |
| Insurance claim trail | Audit/log/metrics | Actor/event/outcome logs; future dashboards `39`/`48` |

**One sentence:** current code is a toy cash register with a paper manual; the future job is to put a real practice bank machine behind the **same** manual without letting raw card data enter our shop.

## 1. What already exists in this repository (do not re-create)

Exact files from reference `32`:

| File | Simple purpose | Current behavior |
|---|---|---|
| `services/payment-service/src/main/java/com/example/ecommerce/payment/provider/PaymentProvider.java` | The “manual” interface | `authorize`, `capture`, `refund` methods return `ProviderDecision` |
| `.../provider/SyntheticPaymentProvider.java` | Toy provider | `provider=synthetic`; declined token starts `tok_declined`; unavailable starts `tok_unavailable` |
| `.../provider/SandboxPaymentProvider.java` | Practice provider (local fake) | `provider=sandbox`; `tok_sandbox_declined` -> `SANDBOX_DECLINED`; `tok_sandbox_unavailable` -> `SANDBOX_UNAVAILABLE`; normal token -> `sbx_<random>` reference; requires nonblank sandbox API key; **makes no network call** |
| `.../provider/PaymentProviderRouter.java` | Switchboard | `@Primary`; sends `synthetic` to synthetic, `sandbox` to sandbox; other provider name -> 400 |
| `.../config/PaymentProviderProperties.java` | Settings | `ecommerce.payments.provider.sandbox-api-key`, `sandbox-webhook-secret`, `webhook-tolerance-seconds` |
| `.../web/WebhookVerifier.java` | Letter seal checker | `synthetic`: raw body HMAC-SHA256; `sandbox`: requires `X-Provider-Timestamp` within tolerance and `X-Provider-Signature: t=<ts>,v1=<hmac(secret, ts+"."+payload)>` |
| `.../service/WebhookService.java` | Mail room | Supported providers `synthetic`/`sandbox`; inserts `(provider,event_id)` into `webhook_events`; duplicate returns `DUPLICATE_IGNORED`; new event calls reconciliation; stores outcome |
| `.../service/WebhookReconciliationService.java` | Ledger matcher | Only `sandbox`; handles `payment.captured` and `payment.failed`; checks `providerReference/orderId/amountMinor/currency`; writes `payments.payment.captured.v1` or `.failed.v1` outbox; mismatch throws 409 |
| `.../api/PaymentController.java` | HTTP doors | `POST /v1/payments/webhooks/{provider}` headers: `X-Provider-Event-Id`, `X-Provider-Signature`, optional `X-Provider-Timestamp` |
| `.../repository/PaymentRepository.java` + `JdbcPaymentRepository.java` | Payment ledger | `findByProviderReferenceForUpdate` locks payment row for reconciliation |
| `.../repository/WebhookRepository.java` | Mail log | `insertIfAbsent`, `markReconciliationOutcome` |
| `services/payment-service/src/main/resources/db/migration/V2__add_webhook_reconciliation_outcome.sql` | Small table addition | adds `webhook_events.reconciliation_outcome` |
| `services/payment-service/src/main/resources/application.yml` | Local settings | env names `PAYMENT_WEBHOOK_SECRET`, `PAYMENT_PROVIDER_SANDBOX_API_KEY`, `PAYMENT_SANDBOX_WEBHOOK_SECRET`, `PAYMENT_WEBHOOK_TOLERANCE_SECONDS` |
| `PaymentServiceIntegrationTests.sandboxProviderWebhookTimestampReplayAndBusinessReconciliationWork()` | Local proof | tests authorize/capture/fail/duplicate/stale/mismatch/decline locally; **no real provider call** |

## 2. Jargon dictionary (plain words)

- **API key**: password for a server to call a provider. In Stripe docs, secret key starts `sk_test_` in sandbox and `sk_live_` in live mode. **Never** put it in frontend/JavaScript/Git.
- **Publishable key**: public key safe for browser (`pk_test_...`); not used by our backend payment-service.
- **Sandbox / test mode**: pretend bank. No real money moves. Stripe docs: sandbox keys start `pk_test_` / `sk_test_`; use test cards/payment methods like `pm_card_visa` in test mode, never real card details.
- **Webhook**: provider sends an HTTP POST to tell us “payment succeeded/failed/refunded”.
- **HMAC / SHA-256**: cryptographic stamp. Two parties share a secret; if body changes, stamp changes. Our code uses Java `HmacSHA256` and constant-time compare.
- **Raw body**: exact bytes provider sent before JSON parsing/pretty-printing. Signature is computed on raw body; changing body breaks signature.
- **Timestamp tolerance**: accept timestamp only if close to server time (current default 300 seconds). Reject old/future signed messages to reduce replay.
- **Replay**: attacker sends the same valid signed message again. We stop duplicates by `(provider,event_id)` logbook; timestamp also limits time window.
- **Idempotency key**: “do this only once” ticket. Retrying same key must not charge twice.
- **Reconciliation**: compare provider event with our database payment and correct status safely.
- **Mismatch**: provider says amount/order/reference different from our ledger → stop and review, never update blindly.
- **Secret manager / Vault**: encrypted safe for passwords/keys. Future slice `43`; local teaching uses environment variables.
- **Feature flag/profile**: configuration switch to turn new adapter on/off without changing code.
- **Circuit breaker**: stop calling a broken downstream for a short time to avoid piling up failures.
- **WAF**: web application firewall; blocks bad internet traffic / rate limits at edge.
- **TLS/mTLS**: encrypted HTTPS; mTLS also checks client certificate.
- **Contract test**: test that checks request/response shape/status matches agreed API contract.
- **Outbox**: database table where we store event in same DB transaction; later relay `23` sends it to Kafka.
- **PCI / PII**: PCI = payment card data rules; PII = personal data. Never store card number/CVV or raw secrets in this service/events/logs.

## 3. Choose your path (one-time decision)

### Path A — Learn and prove everything locally (no external account, do now)
Use existing code; limitations L32-01 (real provider HTTP), L32-02 (real secrets), L32-10 (real sandbox evidence) stay open, clearly marked. Steps in section 4.

### Path B — Connect a real provider **sandbox** (needs human approval + provider account)
Do section 5 onward. **Concrete worked example: Stripe sandbox** because official public docs and test mode are available self-service. If your organization uses Adyen/Razorpay/PayPal/another provider, do **not** copy Stripe names/fields: use the “Other provider mapping checklist” in section 9.

**Rules before Path B:**
1. Get written approval: provider name, sandbox account owner, allowed region/endpoint, budget ceiling (sandbox usually no real charge, but verify provider terms), secret owner, data allowed (synthetic test only), teardown owner.
2. Never use real card numbers or real customer data. Use provider test tokens/cards only.
3. Remember: **payment-service code currently does not call Stripe APIs.** Path B needs a new numbered implementation slice that adds a real HTTP adapter behind `PaymentProvider`.

## 4. Path A — exact local recipe you can run today

1. **Purpose:** confirm current toy practice bank works.
   **Run this in terminal** (from repo app root):
   ```bash
   cd "/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform"
   export JAVA_HOME=$(/usr/libexec/java_home -v 21)
   export PATH="$JAVA_HOME/bin:$PATH"
   cd services/payment-service
   ./gradlew --no-daemon --console=plain --write-locks clean build
   ```
   **You should see:** `BUILD SUCCESSFUL`, including `sandboxProviderWebhookTimestampReplayAndBusinessReconciliationWork() PASSED`.
   **Why:** proves all local pieces (DB, HTTP, Keycloak, webhook verify, reconciliation, mismatch rollback) work.
2. **Purpose:** read the one existing local sandbox test to see exact calls.
   **File to open:** `services/payment-service/src/test/java/com/example/ecommerce/payment/PaymentServiceIntegrationTests.java`
   **Search for:** `sandboxProviderWebhookTimestampReplayAndBusinessReconciliationWork`.
   **You will see exact examples of:** `provider:"sandbox"`, `tok_sandbox_ok`, `tok_sandbox_declined`, header `X-Provider-Timestamp`, signature `t=<seconds>,v1=<hex>`, event types `payment.captured`/`payment.failed`, mismatch 409.
3. **Purpose:** see where to change later.
   **Open files in this order:**
   1. `provider/PaymentProvider.java` (manual)
   2. `provider/PaymentProviderRouter.java` (switchboard)
   3. `provider/SandboxPaymentProvider.java` (local practice bank)
   4. `config/PaymentProviderProperties.java` (settings)
   5. `web/WebhookVerifier.java` (seal checker)
   6. `service/WebhookService.java` (mail room)
   7. `service/WebhookReconciliationService.java` (ledger matcher)
   8. `api/PaymentController.java` (HTTP entry)
   9. `resources/application.yml` (env settings)
4. **Purpose:** know current local limits.
   Current local sandbox **never** calls internet. Therefore it proves wiring, not Stripe/real bank behavior. That is limitation `L32-01`; Path B closes it.

## 5. Path B — approval form first (copy into your ticket)

Fill exact values; if unknown, stop and ask owner/give to reviewer:

```text
Provider: ____________________ (e.g. Stripe sandbox)
Provider official docs URL(s) + date checked: ____________________
Sandbox account/merchant ID owner: ____________________
Region/endpoint/base URL: ____________________
Allowed data: synthetic test tokens/cards only; no real cards/PII
Budget ceiling/expiry: ____________________
Secret storage location (local env / Vault path / cloud secret ARN): ____________________
Webhook public URL owner + TLS/certificate owner: ____________________
Teardown/residual owner + date: ____________________
Approver name/date: ____________________
```

## 6. Concrete worked example — Stripe sandbox login, keys, webhook (verify UI at official URLs)

> Checked official Stripe docs on **2026-12-16**. Stripe UI can change; use direct links below and verify wording. Stripe docs mention API version `2026-11-18.preview` in an example; do not hardcode a version in our code—copy the exact current API version/header required by official docs for your account/endpoint.

### Step 6.1 — Open sandbox and get test secret key

1. **What to visit:** open <https://dashboard.stripe.com/sandboxes> (Stripe sandbox picker) and choose/create a **sandbox** (test) environment.
   **Why:** keeps test data separate from live mode. Stripe docs: sandbox uses test keys `pk_test_...` and `sk_test_...`; no real funds move.
2. **What to visit:** open <https://dashboard.stripe.com/apikeys> (API keys page).
   **What to do:**
   - For first try, use the sandbox's existing test secret key (`sk_test_...`) by revealing/copying it in the sandbox.
   - Better/least-privilege: click **Create secret key** → choose “building your own integration” → assign only needed permissions (PaymentIntents write/read, Refunds write/read if refund testing) → **Name and review your key** → **Create key** → copy and store in safe place.
   **Why:** secret key authenticates server calls. Never put it in source code, browser, chat, or committed files.
   **Official doc proof:** <https://docs.stripe.com/keys> (API keys, create secret key, sandbox vs live).

### Step 6.2 — Get webhook signing secret (two options)

**Option 1 (local computer, easiest for learning): Stripe CLI**

1. Install Stripe CLI from official <https://docs.stripe.com/cli/install>.
2. In terminal:
   ```bash
   stripe login
   ```
   Follow browser login; it stores CLI login on your machine.
3. Start forwarding to **our payment webhook path** (when payment-service runs locally on port 8080; if different, change port):
   ```bash
   stripe listen --all-snapshot --forward-to localhost:8080/v1/payments/webhooks/sandbox
   ```
   Stripe docs say `stripe listen` prints `Ready! Your webhook signing secret is 'whsec_...' (^C to quit)`.
4. Copy the `whsec_...` value into your secret store/terminal env (not Git).
   **Important:** CLI forwards events and sends Stripe's `Stripe-Signature` header. Our current `WebhookVerifier` expects `X-Provider-Signature`/`X-Provider-Timestamp`; the new real adapter slice must read `Stripe-Signature` (or you wrap/map headers in a trusted gateway—do not loosen signature checks). Use official Stripe SDK or follow exact manual verification from official docs.

**Option 2 (public HTTPS URL): Stripe Dashboard Webhooks**

1. **What to visit:** open <https://dashboard.stripe.com/webhooks> (Workbench Webhooks).
2. Click **Create an event destination**.
3. Select **Your account** (own account events).
4. Choose payload format: **Snapshot** for full event object (our future mapper easiest to read `data.object`), or **Thin** if using newer thin-event flow. Pick one and document it.
5. Select **only needed event types** (for our payment flow): `payment_intent.succeeded`, `payment_intent.payment_failed` (add refund/dispute events only when implementing handlers).
6. Click **Continue** → choose **Webhook endpoint** → **Continue**.
7. Enter **Endpoint URL** (must be HTTPS publicly reachable; localhost not accepted for registered endpoint):
   `https://<your-domain>/v1/payments/webhooks/sandbox`
8. On webhook settings page reveal/copy **Signing secret** (`whsec_...`) using **Reveal secret**.
   **Why:** needed to verify incoming Stripe webhook signatures. Local CLI gives a different temporary secret from Dashboard endpoint secret—use the matching one.
   **Official doc proof:** <https://docs.stripe.com/webhooks> (set up endpoint, webhook URL, signing secret, test/live different secrets).

### Step 6.3 — Verify Stripe webhook rules from official docs (do not guess)

From official Stripe webhooks docs checked 2026-12-16:

1. Stripe sends `Stripe-Signature` header with comma-separated entries: `t=<unix seconds>`, one or more `v1=<hmac-sha256 hex>`, plus optional debug entries (`v0`, `secret`, `destination`, `payload`).
2. Stripe signs **raw request body exactly as sent**: signed payload = `<t>.<raw body>`; HMAC-SHA256 using endpoint signing secret; compare constant-time against at least one `v1`; ignore `v0` and debug entries; verify timestamp closeness (official docs default tolerance 5 minutes; do not use tolerance 0, which disables recency check).
3. Duplicate events can happen; log/track event ID and process once. Stripe does not guarantee event order; use event IDs, not order of arrival.
4. Stripe retries: official docs say live mode up to 3 days with exponential backoff; sandbox 3 attempts over a few hours. Endpoint must return correct status/body quickly; docs recommend 2xx and async processing. Stripe expects HTTPS/TLS 1.2+ for registered endpoints.
5. Secret rotation: Dashboard Webhooks → endpoint → overflow menu (⋯) → **Roll secret**; old secret can stay active up to 7 days; multiple `v1` signatures may appear during overlap—verifier must accept any valid active secret and use constant-time compare.
6. IP allowlist: Stripe publishes webhook source IPs at <https://docs.stripe.com/ips> and recommends allowlisting plus signature verification.
7. Test events: in Stripe Shell/CLI, e.g. `stripe trigger payment_intent.succeeded`; test PaymentMethods from official testing docs include `pm_card_visa` (success) and `pm_card_visa_chargeDeclined` (generic decline). Never use real cards; Stripe docs explicitly say don't use real card details.

**Why this step matters:** this is the exact contract the future `HttpProviderAdapter` + webhook mapper must implement; copying old blog code or guessing header names breaks security.

## 7. Step-by-step code recipe for the future approved implementation slice

> **Important:** do these edits only in a **new numbered reference/turn** after approval. Do not point `SandboxPaymentProvider` directly at Stripe URL in production without adapter changes; current code cannot translate Stripe APIs yet.

### Step 7.1 — Make provider mode explicit (one small config change)

1. **Purpose:** separate local fake from live sandbox so tests/CI never call internet by accident.
2. **File to edit:** `services/payment-service/src/main/java/com/example/ecommerce/payment/config/PaymentProviderProperties.java`
3. **Add fields** (names are plan; keep local defaults safe):
   - `mode` default `"local"`, allowed `"local"`/`"live-sandbox"` (future ADR for live-production)
   - `liveBaseUrl` (e.g. Stripe default API base `https://api.stripe.com`; verify official docs)
   - `liveApiKey`, `liveWebhookSecretActive`, `liveWebhookSecretNext`, `liveWebhookKeyId`
   - `connectTimeoutMs` default 2000, `requestTimeoutMs` default 5000
   - `maxRetries` default 2, `retryBackoffMs` default 200
   - `circuitFailureThreshold` default 5, `circuitOpenMs` default 10000
4. **Add** `PaymentProviderStartupGuard` (new class) that fails startup if `mode` is `live-sandbox` and:
   - `liveBaseUrl` blank or not `https://`
   - any required secret blank
   - value equals local defaults (`local-sandbox-api-key`, `local-sandbox-webhook-secret`, `local-synthetic-webhook-secret`)
   - **Why:** stops accidental production deployment with toy defaults (`L32-12`).

### Step 7.2 — Add real HTTP adapter behind same manual (`L32-01`, `L32-03`, `L32-04`)

1. **Create new file:** `services/payment-service/src/main/java/com/example/ecommerce/payment/provider/HttpProviderAdapter.java` implementing `PaymentProvider` (or provider-specific `StripeProviderAdapter` implementing same interface).
2. **What code must do, in order:**
   - read `mode`; only active in `live-sandbox` (and later approved live-production), otherwise router keeps local providers.
   - build provider request using official API (for Stripe example: `POST https://api.stripe.com/v1/payment_intents` with form parameters like `amount` in minor units/`currency`/`payment_method`; for capture/refund use official endpoints/parameters from <https://docs.stripe.com/api> — verify exact fields for your account API version).
   - use `Authorization: Bearer <liveApiKey>` (or provider's required header; never log header).
   - send provider idempotency key header; for Stripe docs field is `Idempotency-Key`; derive deterministically from existing payment idempotency key/order operation.
   - set connect/request timeouts; retry only safe idempotent operations; circuit-break repeated failures; on unknown timeout query provider status object before deciding capture/fail/refund.
   - map provider status/decline codes to our normalized `ProviderDecision`/`PaymentStatus`; table below is template—fill from official docs, do not guess:

     | Provider result (from official docs) | Our `PaymentStatus`/`ProviderDecision` | Outbox event |
     |---|---|---|
     | PaymentIntent succeeded/captured | `CAPTURED` approved with provider reference | `payments.payment.captured.v1` |
     | Requires payment method/customer action | do not mark paid; keep safe state/return pending/error per our state machine (needs approved design) | none until resolved |
     | Declined/error code (e.g. test `pm_card_visa_chargeDeclined`) | `FAILED` with normalized code | `payments.payment.failed.v1` |
     | Failed/canceled after authorization | `FAILED`/conflict per state | matching event |
     | Refund succeeded | existing refund status `REFUNDED`/`PARTIALLY_REFUNDED` | refund event |
   - never pass/store raw card number/CVV; use provider test PaymentMethod/token only (`L32-01`).
3. **How to wire:** edit `PaymentProviderRouter.java` constructor to receive `HttpProviderAdapter` (or provider adapter) and route when provider code/mode selects it; run existing local router tests to prove `synthetic`/`sandbox` unchanged.

### Step 7.3 — Fix webhook verification for real provider format (`L32-05`, `L32-06`)

1. **File to edit:** `web/WebhookVerifier.java` (or add provider-specific verifier class).
2. **For Stripe example:**
   - read header **`Stripe-Signature`** (not our current `X-Provider-Signature`) in controller/adapter; capture **raw body string** before Jackson parsing.
   - parse comma-separated `t` and all `v1` entries; ignore `v0`/debug entries; compute HMAC-SHA256(secret, `t + "." + rawBody`); compare constant-time against at least one `v1`.
   - check timestamp tolerance against server clock; reject stale/future; do not use tolerance 0.
   - support multiple active secrets during rotation: verify against active and next/previous secrets; record key id/secret slot safely (never log secret).
   - `payment_intent.succeeded` / `payment_intent.payment_failed` map to our internal event type names; extract event ID from Stripe event `id`, object fields from `data.object` (PaymentIntent id, amount, currency, metadata.our_order_id/payment id mapping—**design metadata mapping explicitly and test**).
   - What to do when signature invalid: reject as provider requires (Stripe docs example returns 400 for signature failure; current project returns 401 `INVALID_WEBHOOK_SIGNATURE`; choose one documented contract and update tests/contracts—do not silently accept).
   - What to do when body not raw/exact: reject; never parse then re-serialize before signature.
3. **Why:** real provider does not use our invented local `t=,v1=` header name/format; it sends its official signature header and multiple signatures during rotation.
4. **Other providers:** map equivalent fields from their official docs (header name, signature scheme, tolerance, secret rotation, raw body). Do not copy Stripe header name blindly.

### Step 7.4 — Reconciliation + mismatch quarantine/review (`L32-05`, `L32-08`, `L32-11`)

1. **File to extend:** `service/WebhookReconciliationService.java`.
2. Add supported event-type handlers only after official docs verified:
   - `payment_intent.succeeded` -> authorize->captured flow (existing local `payment.captured`)
   - `payment_intent.payment_failed` -> authorize->failed (existing local `payment.failed`)
   - refund/dispute/partial refund/expired events when approved
3. Keep strict binding: provider reference, order ID, amount minor, currency, payment ID must match our payment row; mismatch -> 409/quarantine, no mutation, no auto-refund.
4. Add **quarantine/review** path for real provider retries:
   - Current local behavior rolls back `webhook_events` insert and returns 409. Check provider retry policy (Stripe retries failures). For production, store rejected/mismatch envelope hash + safe metadata/outcome in a separate persistent quarantine record/transaction and return provider-compatible response per official docs, then operator reviews via new internal service-only endpoint (like reference `29` actor-audited pattern).
   - Do not store raw card data; store minimal safe references/hash.
5. Add metrics/counters in `WebhookVerifier`/`WebhookService`/`WebhookReconciliationService`:
   `payment.webhook.received`, `verified`, `rejected{reason}`, `duplicate`, `reconciled{outcome}`, `mismatch`; dashboards/alerts in slices `48`/`47`.
6. Emit audit event only through approved new contract/outbox; do not silently add undocumented event type.

### Step 7.5 — Move secrets from env to Vault/secret store (`L32-02`, `L32-12`)

1. Local learning today: use environment exports in terminal (never commit `.env`):
   ```bash
   export PAYMENT_PROVIDER_MODE=local   # keep local fake; for future approved live-sandbox use live-sandbox
   # Future live-sandbox variables (names are implementation plan; fill values from provider secret store):
   export PAYMENT_PROVIDER_LIVE_BASE_URL="https://api.stripe.com"
   export PAYMENT_PROVIDER_LIVE_API_KEY="<copy sk_test_... from Stripe sandbox>"
   export PAYMENT_PROVIDER_LIVE_WEBHOOK_SECRET_ACTIVE="<copy whsec_... from Stripe CLI/Dashboard>"
   export PAYMENT_PROVIDER_LIVE_WEBHOOK_KEY_ID="<sandbox-key-id-label>"
   ```
   **Why no numbers in guide:** never paste real secret values in docs/chat.
2. Future approved cloud/local Vault: store under paths e.g. `secret/payment/sandbox/api-key`, `.../webhook-secret-active`, `.../webhook-secret-next`, `.../webhook-key-id`; injection via Vault/secret manager; slice `43` implements Vault; no Git/Terraform state/secrets in logs.
3. Rotation recipe (exact order):
   1. In Stripe Dashboard webhook endpoint overflow menu (⋯) click **Roll secret**; choose delayed expiry (up to 7 days per official docs) or create new secret.
   2. Save new secret as `next` in secret store; deploy verifier that checks active+next.
   3. Wait/confirm webhook traffic passes with next; monitor rejected count = 0.
   4. Promote next to active, clear next; old expires.
   5. For API key rotation use <https://dashboard.stripe.com/apikeys> overflow **Rotate key**; old/new work up to 7 days per docs; update secret, test, then expire old; monitor request logs before revoke.
   **Failure drill:** with tests only, verify old revoked key fails and next secret accepted before production.

### Step 7.6 — Local test recipe before touching real sandbox

1. **Purpose:** prove new code without internet. Run:
   ```bash
   cd services/payment-service
   ./gradlew --no-daemon --console=plain --write-locks clean build
   ```
   Existing tests must still pass unchanged; add new local tests with fake provider fixtures/HTTP server only if clearly labelled test double (not production proof).
2. **Purpose:** prove raw-body/Stripe signature algorithm using official sample format (no live key): construct `t=...` and `v1=...` with test secret; test multi-v1 header, ignore v0/debug entries, stale/future reject, tamper reject, duplicate ignore.
3. **Purpose:** verify status mapping table from official docs with local fixtures; unknown status rejects safely; no card data accepted/logged.
4. **Purpose:** verify migration/outcome/quarantine with real PostgreSQL 18.7 and real Keycloak.
5. **Purpose:** run root regression:
   ```bash
   cd "$APP_ROOT"
   ./scripts/verify-wrappers.sh
   ./scripts/verify-contracts.sh
   ./scripts/build-all.sh
   ```
   ECJ `-warn:+resource,+unused` must be 0 warnings/errors.

### Step 7.7 — Approved live-sandbox test recipe (`L32-10`)

Only after approval + credentials in safe env:

1. Start PostgreSQL/keycloak/payment-service locally or in approved test environment with `PAYMENT_PROVIDER_MODE=live-sandbox`, base URL and keys from secret store, webhook secret matching CLI/Dashboard.
   **Important:** real adapter code from section 7 must exist first; current `SandboxPaymentProvider` still makes no network call—so running this before implementation will use local fake, not Stripe. Do not claim Stripe proof before actual adapter tests pass.
2. For local webhook forwarding:
   ```bash
   stripe listen --all-snapshot --forward-to localhost:8080/v1/payments/webhooks/sandbox
   ```
   Use printed `whsec_...` as `PAYMENT_PROVIDER_LIVE_WEBHOOK_SECRET_ACTIVE`.
3. Trigger success event via Stripe CLI (official docs command):
   ```bash
   stripe trigger payment_intent.succeeded
   ```
   Or create a payment in Stripe sandbox dashboard with test PaymentMethod `pm_card_visa`.
4. Observe in Stripe Dashboard <https://dashboard.stripe.com/webhooks> → endpoint → **Event deliveries** tab: status `Delivered`/`Pending`/`Failed`, HTTP status/time; inspect Open Workbench/Request logs if error.
5. Test decline using official sandbox test PaymentMethod `pm_card_visa_chargeDeclined` (never real card number; docs table) and verify our DB/outbox receives failed status.
6. Test duplicate/retry: from Dashboard click **Resend** on an event (docs: up to 15 days; CLI `stripe events resend <event_id> --webhook-endpoint=<endpoint_id>` up to 30 days) → our `DUPLICATE_IGNORED` and no second outbox.
7. Test timestamp/replay/tamper locally by sending crafted requests to our endpoint with wrong/stale signatures → 401/400 as designed.
8. Capture redacted evidence: command output, DB rows (`payment_transactions`, `webhook_events.reconciliation_outcome`, `outbox`), metrics/log lines without secrets; never screenshot secret keys.
9. Cleanup:
   - cancel/refund any sandbox test payments as needed; note sandbox doesn't move real funds but check provider terms;
   - in Stripe Dashboard webhooks endpoint menu disable/delete test endpoint or stop `stripe listen` (Ctrl+C);
   - expire/rotate test secret keys per approval; delete temporary secret env entries;
   - record residual/budget owner check. Do not claim zero cost without checking provider/cloud billing; sandbox normally no charge but verify provider terms.
10. Update map/new numbered reference with actual evidence; keep reference `32` unchanged.

## 8. Limitation-to-step checklist (nothing skipped)

| Limitation | Fixed by exact step | Evidence needed |
|---|---|---|
| L32-01 real provider HTTP | 6.1/6.2 + 7.2 + 7.7 | approved sandbox authorize/capture/refund/decline evidence |
| L32-02 credentials/Vault/rotation | 7.5 | Vault/secret config + rotation/revoke test |
| L32-03 status mapping | 7.2 mapping table | fixture tests for every official status/error |
| L32-04 timeout/retry/circuit | 7.1 + 7.2 | timeout/5xx/retry/no-double-charge test |
| L32-05 more event types | 7.3 + 7.4 | verified official event types tests/evidence |
| L32-06 key rotation/key-id | 7.3 + 7.5 | dual-secret accept, revoked reject |
| L32-07 retention/archive | 7.4 + future archive slice | retention documented ≥ provider retry window |
| L32-08 mismatch quarantine/review | 7.4 | mismatch stored/quarantined, operator review/replay test |
| L32-09 HTTPS/WAF/IP allowlist | 7.3 + slice 46 | TLS/allowlist/rate-limit negative tests |
| L32-10 approved live-sandbox evidence | 7.7 | redacted evidence + cleanup/residual |
| L32-11 observability/alerts | 7.4 + slices 48/47 | counters/logs/dashboards/alerts evidence |
| L32-12 local-default fail-fast | 7.1 | startup test rejects local defaults in live mode |

## 9. Other provider mapping checklist (if not Stripe)

Do not copy Stripe labels/headers. For your chosen provider, open official docs/console and write down exact values in this table, then implement with same steps:

| Question | Where to find in official provider docs/console | Your value |
|---|---|---|
| Sandbox login URL | Provider developer dashboard login | ____________ |
| API base URL (sandbox) | Official API reference | ____________ |
| Auth header/key format | Official authentication doc | ____________ |
| Create/capture/refund endpoints + field names | Official API reference | ____________ |
| Idempotency header/retry rules | Official API reference | ____________ |
| Webhook endpoint URL setup UI | Provider dashboard webhooks/developers | ____________ |
| Webhook signature header name/format | Official webhook security doc | ____________ |
| Timestamp/replay tolerance | Official webhook security doc | ____________ |
| Secret rotation steps/overlap | Provider dashboard/security doc | ____________ |
| Test success/decline tokens/cards | Official testing doc | ____________ |
| Event names/status field names | Official webhook event catalog | ____________ |
| Retry schedule/expected 2xx vs error codes | Official webhook doc | ____________ |
| Webhook source IP list | Official docs/status page | ____________ |

## 10. Final “do not do” list (simple)

1. Do not edit reference `32` or pretend local fake hit Stripe.
2. Do not put card numbers/CVV/raw secrets in code, tests, Git, logs, chat, screenshots or Terraform state.
3. Do not use live keys (`sk_live_...`) for training; use sandbox test keys (`sk_test_...`) only.
4. Do not use real card details even in Stripe test mode; official docs say use test PaymentMethods/test cards (e.g. `pm_card_visa`, `pm_card_visa_chargeDeclined`).
5. Do not skip raw-body verification/constant-time compare/timestamp check; do not use tolerance 0.
6. Do not auto-refund/mutate payment on webhook mismatch; store/quarantine + review.
7. Do not return wrong status blindly: check provider docs for retry semantics (Stripe retries failed deliveries; live up to 3 days, sandbox 3 tries over hours).
8. Do not hardcode provider UI labels/API version from this doc forever; re-open official URLs at implementation time (last checked 2026-12-16).
9. Do not skip approval/budget/teardown/residual because “it's sandbox”; check provider terms and cleanup keys/endpoints.
10. Do not claim completion until sections 7+8 have real tests/evidence and a new numbered reference/map update exists.

## 11. Revision history, chat-to-file traceability and tracking log

This section makes every point from the chat summary trackable inside this `.md` file. **Rule for future turns:** update this section whenever this guide or a chat summary changes; put the detail in the file, not only in chat.

### 11.1 Why this section exists

The earlier chat summary described this guide, but chat messages are not versioned documentation. This table maps each summary point to its exact place here so a student/reviewer can find and verify it later.

| Item mentioned in chat / review | Where it is tracked in this file | Status |
|---|---|---|
| Rewritten as simple baby-step recipe with real-life cashier story/analogy | Sections `0` and header Revision `2` | Written in this file |
| Jargon dictionary (API key, webhook, HMAC, raw body, timestamp, replay, idempotency, reconciliation, mismatch, Vault, circuit breaker, WAF/TLS/mTLS, PCI/PII, contract test, outbox) | Section `2` | Written in this file |
| Exact current repository code map and current behavior | Section `1` | Written in this file |
| Current code does not call Stripe/external provider; future slice needed behind same `PaymentProvider` ACL | Header, Section `1`, Section `3` Path B, Section `7`, Section `10` item 1 | Written in this file |
| Two paths: Path A local today; Path B real sandbox with approval | Section `3`; Path A commands in Section `4`; Path B approval in Section `5` | Written in this file |
| Approval ticket template (provider/account/region/budget/secrets/teardown/residual) | Section `5` | Written in this file |
| Concrete Stripe sandbox worked example because official docs/self-service test mode exist | Section `6` (intro + `6.1`–`6.3`) | Written in this file |
| Official docs URLs verified on `2026-12-16`: `docs.stripe.com/testing`, `/webhooks`, `/keys` | Header; Section `6.1`–`6.3`; Section `10` item 8 | Written and dated |
| Stripe sandbox picker URL `https://dashboard.stripe.com/sandboxes` | Section `6.1` step 1 | Written (official docs reference) |
| API keys URL `https://dashboard.stripe.com/apikeys` and create/reveal test secret key steps (`sk_test_...`) | Section `6.1` step 2 | Written (official docs reference) |
| Webhooks URL `https://dashboard.stripe.com/webhooks`, **Create an event destination** flow, Snapshot/Thin choice, event types, HTTPS URL, reveal `whsec_...` | Section `6.2` Option 2 steps 1–8 | Written (official docs reference) |
| Stripe CLI login/listen/trigger commands and `whsec_...` output | Section `6.2` Option 1 steps 1–4; Section `7.7` steps 2–3 | Written (official docs reference) |
| Stripe signature rules: `Stripe-Signature`, `t=...`, multiple `v1=...`, ignore `v0`/debug entries, raw body, HMAC-SHA256, constant-time compare, tolerance (official default 5 min, never 0) | Section `6.3` items 1–2; Section `7.3`; Section `10` item 5 | Written (official docs reference) |
| Replay/duplicate: event ID dedup, unordered delivery, retries (live up to 3 days, sandbox 3 attempts over hours) | Section `6.3` items 3–4; Section `7.4`; Section `10` item 7 | Written (official docs reference) |
| Secret rotation rules (`Roll secret`, old secret up to 7 days, multiple `v1`) and API key rotation (`Rotate key`, up to 7-day overlap) | Section `6.3` item 5; Section `7.5` steps 2–3 | Written (official docs reference) |
| Source IP allowlist docs URL `https://docs.stripe.com/ips` | Section `6.3` item 6; Section `8` `L32-09` | Written (official docs reference) |
| Test PaymentMethods `pm_card_visa` and `pm_card_visa_chargeDeclined`; never real cards | Section `6.3` item 7; Section `7.7` steps 3–5; Section `10` items 3–4 | Written (official docs reference) |
| Stripe example API version mentioned in docs (`2026-11-18.preview`) and warning not to hardcode forever | Section `6` intro; Section `10` item 8 | Written (official docs example; verify current docs) |
| Future code edits 7.1 config/mode/startup guard, 7.2 HTTP adapter ACL/status mapping, 7.3 webhook verify, 7.4 reconciliation/quarantine/audit/metrics, 7.5 Vault secrets/rotation, 7.6 local tests, 7.7 approved live-sandbox evidence/cleanup | Section `7` steps `7.1`–`7.7` | Written in this file (not applied) |
| Limitation-to-step checklist for all `L32-01`…`L32-12` | Section `8` | Written in this file |
| Other-provider mapping checklist (do not copy Stripe labels/headers) | Section `9` | Written in this file |
| Final “do not do” list | Section `10` | Written in this file |
| Map maintenance log registration and note that no code/tests/numbered flow/cloud changed | `SERVICE_REFERENCE_MAP.md` maintenance log entry for `32A`; also statement below in `11.2` and `11.3` | Written in map + this file |

### 11.2 Change/verification record for this revision

| Date | Revision | Change | Verified evidence | What was NOT changed |
|---|---|---|---|---|
| 2026-12-16 | 1 | Created original `32A` limitation list/process addendum | Documentation-only review of reference `32` limitations | No code/tests/cloud change |
| 2026-12-16 | 2 | Rewritten as easy story/analogy + jargon + exact code map + Path A/B + concrete Stripe sandbox recipe + future edit plan + mapping/limitation/do-not-do + this tracking section | Official Stripe docs fetched on 2026-12-16: `/testing`, `/webhooks`, `/keys`; local commands/code paths cross-checked against current payment-service files | No source code, tests, migrations, dependencies, numbered references `01`–`65`, or cloud resources changed. `SERVICE_REFERENCE_MAP.md` maintenance log appended only. |

### 11.3 How to track work later (where to look)

| What you want to track | File / place to check | How to mark done |
|---|---|---|
| Current implemented payment behavior | `services/payment-service/...` and reference `32` document | New numbered reference after implementation; do not edit reference `32` |
| Limitations to close | Section `8` table `L32-01`…`L32-12` in this file | Add evidence/reference link and check box only after tests pass in new numbered slice |
| Every future code change recipe | Section `7` steps `7.1`–`7.7` in this file | Update section `11.2` record when a future slice applies any step |
| Student local verification | Section `4` commands + `PaymentServiceIntegrationTests` | Attach actual command output in future numbered reference |
| Approved provider test | Section `5` approval ticket + Section `7.7` evidence/cleanup steps | Attach redacted evidence + cleanup/residual sign-off in future numbered reference |
| Other provider choices | Section `9` mapping table | Fill exact values from official docs with URL/date before coding |
| Overall course order/status | `docs/SERVICE_REFERENCE_MAP.md` | Update map row/log/pointer per normal process |

### 11.4 Future revision template (copy-paste)

When changing this guide or closing a limitation in a future approved slice, append:

```text
| YYYY-MM-DD | 3 | Short exact change description | Command/test/official-doc evidence | What was not changed |
```
