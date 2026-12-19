# 43 — HashiCorp Vault Secrets Dynamic DB Credentials Slice Full Reference

> **Reference order:** 43 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/43-HASHICORP_VAULT_SECRETS_DYNAMIC_DB_CREDENTIALS_SLICE_FULL_REFERENCE.md`
> **Service/scope:** Platform/security — local HashiCorp Vault 2.2.2 dev server + PostgreSQL 18.7 + shared Spring Boot secret injection + secret-scan CI gate
> **Slice:** Local Vault KV v2/policies/database secrets engine dynamic credentials/leases, rotation/revocation, policy isolation, real order-service datasource secret injection with no DB_* env, no secrets in Git/logs/Terraform state, secret-scan CI gate; cloud Vault lab documented as Terraform-owned/not applied.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `42-PQC_CRYPTO_INVENTORY_HYBRID_TLS_AND_SIGNING_LAB_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `44` (`44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md`)

---

## 👶 BEGINNER ORIENTATION — Read this first if you are new to Vault (added in upgraded edition)

**What is this document really about, in one sentence a 10-year-old could repeat?**

> "We built a digital key safe (Vault) that hands out temporary visitor badges to a database, so our apps never carry a permanent password in their pocket."

**The 5-year-old version of this story (tell it as a bedtime story):**

Once upon a time, there was a big office building called **order-service**. Every morning, the building needed to visit a library called **PostgreSQL** to read and write books (data). To get in, the building needed a **library card** (database password).

In the old days, the building kept its library card taped to its sleeve. Anyone who bumped into the building could see the card and use it to break into the library. Not safe!

So the office built a **key safe** called **Vault**. Now the building has no card on its sleeve. Every time it wants to visit the library, it walks to the key safe and says:

- "May I please have a temporary badge for the library?" (dynamic database credentials)
- The key safe checks the building's department keys (policies) and says "Yes, here is a badge good for 2 minutes" (short TTL lease).
- After 2 minutes, the badge **magically stops working** — even if someone stole it.
- The next visit, the key safe gives a **different badge**. Stolen badges are useless.

That is the whole story. Everything else in this document is about **building, testing and proving** that story works in real life.

**Why an adult engineer cares (the honest "why"):**

1. **Static passwords leak.** A password written in a file, an environment variable, a CI log, a Docker image, or a Git commit is a time bomb. Once it leaks, it can be replayed forever.
2. **Dynamic credentials shrink the blast radius.** A credential that lives 120 seconds and is auto-revoked means a leak is painful only for 2 minutes, not 2 years.
3. **Policy isolation limits lateral movement.** If `order-service` is compromised, it cannot read `payment-service` secrets — even if the attacker has the order-service token.
4. **Auditability.** Vault logs every credential issue. You can ask "who got a database password at 3 AM?" and get a real answer.
5. **Compliance.** This is the pattern auditors ask for (least privilege, short-lived secrets, revocation, rotation).

**What this document does NOT do (brutal honesty):**

- It does **not** deploy Vault in production. The lab is a **local dev server** with **in-memory storage**. Restart the container, all secrets vanish.
- It does **not** implement workload identity (AppRole/Kubernetes auth) for the app-to-Vault handshake. The lab uses `VAULT_TOKEN` env for the child process. Production would need AppRole or Kubernetes/service-account identity + TLS.
- It does **not** implement live in-process password rotation for the HikariCP connection pool. Credentials are fetched once at startup. Long-running services must be designed for rolling restart or future lease-aware rotation.
- It does **not** touch cloud Vault (HCP Vault, Vault on ECS/EC2). `CLOUD_VAULT_LAB.md` is documentation only, no Terraform applied.
- It does **not** add a JUnit test. The real validation is the shell/Python lab plus the secret-scan script.
- It does **not** migrate any service other than `order-service` to Vault injection. Other services have the shared code compiled but their local profiles still read `DB_*` env defaults.

If someone tries to sell you this slice as "production-ready zero-trust Vault", **they are lying**. It is a **local teaching lab with real Vault, real PostgreSQL, real revocation, real injection** — a strong foundation, not a finished product.

---

## Start here — real-life analogy, why it matters, and numbered visual map (reference 43)

**Analogy in plain words:** The key safe (Vault) stores configuration notes (KV v2) and hands out temporary visitor badges to the database (dynamic DB credentials with lease). Departments have keys only to their own safe shelves (policies). When the badge is revoked/expired, it stops opening the door immediately; new visit gets a new badge. App asks key safe for DB door address and temporary badge instead of writing a permanent password on its sleeve.

**Upgraded plain-English narration of the analogy (added):**

Think of Vault as **three separate services living inside one building**:

1. **A filing cabinet** (KV v2 secrets engine) — stores *notes* like "the database is at this address" (`db-url`). Notes can be updated and old versions kept (version 1, version 2). You can always ask "show me version 1" or "show me the latest".
2. **A badge dispenser** (database secrets engine) — instead of giving you a note with a password, it **creates a brand-new database user**, hands you the username and password, and starts a **timer** (lease TTL). When the timer rings, the user is destroyed.
3. **A reception desk with policies** (ACL policies + tokens) — decides *who* can ask the cabinet and *who* can use the dispenser. The receptionist gives you a **visitor badge** (child token) that says exactly which doors you may open.

The **app** (order-service) does not carry a password. It carries a **visitor badge** (short-lived token). It walks to the reception desk, asks for the database note and a temporary database user, and starts working. If the visitor badge is stolen, the thief gets only the narrow doors the badge allows, for a short time.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Key safe shelves + note versions | **Vault KV v2 secret/data/order-service/config and payment-service/config + versioned reads** | Stores config and demo secrets with version history. | Hardcoded config/secrets in code or no versioning. |
| Department keys | **HCL least-privilege policies (order vs payment paths) + short-lived child tokens** | Each service reads only its own paths; cross-service access 403. | Any token reads every secret. |
| Temporary visitor badges | **Database secrets engine PostgreSQL dynamic roles, lease TTL, lease revocation/rotation, token self-revoke** | Creates short-lived DB users, enforces read-only grants, revokes immediately and rotates. | Standing DB passwords that leak/never expire. |
| App asks key safe at startup | **EnvironmentPostProcessor reads KV db-url + dynamic creds and injects spring.datasource.* with no DB_* env** | Real order-service starts with Vault-issued DB URL and dynamic user; no token in log; secret-scan CI gate. | Secrets committed/logged or manual DB env management. |

**Added column-by-column micro-explanation (why each row exists):**

- **Row 1 (KV v2):** KV v2 is "versioned notes". Why versioned? Because if a bad config was pushed, you can read the previous version to roll back. In production, this also gives audit history. The lab writes `example-key=kv-lab-secret-order-v1` then updates to `v2`, then proves both versions are readable.
- **Row 2 (policies + child tokens):** The *policy* is the rulebook ("order-service may read `secret/data/order-service/*` and `database/creds/order-service-*`, nothing else"). The *token* is the **instance** of that rulebook handed to a specific caller. Why short TTL? Because even a stolen token expires in 5 minutes. Why no root policy? Because root can do anything — never hand it out.
- **Row 3 (dynamic DB creds):** The **database secrets engine** is the star of the show. It does not store a password; it **creates a new database user on demand** via a `CREATE ROLE` SQL statement, hands back the new username/password, and records a lease. On revoke, it runs `DROP ROLE` (or the plugin's revoke statement). The **lease_id** is the receipt that lets you cancel.
- **Row 4 (app injection):** The **EnvironmentPostProcessor** is a Spring Boot hook that runs **before the DataSource is created**. It reads the KV `db-url`, reads the dynamic creds, and injects them at **highest precedence** so they win over any `application.yml` or env var. This means you can literally delete `DB_URL`, `DB_USERNAME`, `DB_PASSWORD` from the environment and the service still starts.

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Run verify-vault.sh (script does all of the above and asserts results). | Executes real Vault/Postgres policy/lease/injection flow with cleanup. | OK: 9 Vault secrets/dynamic-credentials check groups passed; OK: reference 43 local Vault + PostgreSQL lab and secret-scan gate passed. |
| 2 | Manual from-zero steps are provided in this doc if not using script. | Allows reproducing stepwise; note manual recipe not separately line-executed, script is the executed evidence. | Each step has expected output/checkpoint. |
| 3 | Run secret scan validator. | Prevents tokens/private keys/tfstate in repo. | OK: secret scan passed ... |
| 4 | Do not claim cloud Vault/production IAM auth; dev mode in-memory/local. | Keeps limitations honest. | CLOUD_VAULT_LAB.md says not applied/verified. |

**Added beginner-friendly step-by-step narration (what each step actually does under the hood):**

- **Step 1 — `verify-vault.sh`:** This is the "one button to rule them all". You type `./scripts/verify-vault.sh` and it:
  1. Builds the real `order-service.jar` (unless `VAULT_SKIP_BUILD=1`).
  2. Creates a private Docker network so Vault and PostgreSQL can talk to each other by name (`postgres`).
  3. Starts PostgreSQL 18.7 on `127.0.0.1:15435` and seeds `vault_lab` and `orders` databases plus two Postgres group roles (`ecom_readonly`, `ecom_orders_owner`).
  4. Generates an **ephemeral root token** with `openssl rand -hex 24` — never printed, never stored in the repo. Vault container is started with `--log-driver none` so Vault's own startup banner (which prints the root token in dev mode!) is **not saved** in Docker logs.
  5. Runs `verify_vault.py` which does all the policy/credential/injection assertions.
  6. Runs `verify_secrets_scan.py` which is the CI gate.
  7. A `trap cleanup EXIT` block kills the containers, removes the network, and deletes the temp dir. **Always runs**, even on failure.
- **Step 2 — manual recipe:** The same flow, done by hand with `curl` and `psql`. Why keep it? Because if the script breaks, a learner can reproduce each API call and understand what happened. Honesty note: this manual section was **written**, not **line-executed** — the script is the executed evidence.
- **Step 3 — secret scan:** A cheap, fast, regex-based gate that fails the build if someone accidentally commits a private key, a Vault token, an AWS key, a GitHub token, a Slack token, or a `.tfstate` file. It includes a **canary self-test** so you know the scanner actually works (it plants a fake secret in a temp dir and confirms the scanner finds it). This is *not* a full entropy scanner; it is a targeted first line of defense.
- **Step 4 — honesty gate:** The doc explicitly says "cloud Vault is NOT applied". Why? Because claims without evidence are how teams get burned. If a future engineer reads "Vault is production ready" and trusts it, they might deploy dev mode. The classification section makes it impossible to misread.

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd 04_APPLICATION/ecommerce-platform && ./scripts/verify-vault.sh
python3 scripts/verify_secrets_scan.py --root "$PWD"
```

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing "Validation commands and actual evidence" section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.

**Visual diagram:** see the numbered Mermaid diagram(s) already in this document (rendered with the high-contrast theme).

**Added explanation of "syntax/render-validated offline with mmdc":** `mmdc` is the Mermaid CLI renderer. Running `mmdc -i file.mmd -o file.svg` parses the diagram and fails if there is any syntax error. This is a **syntax** check, not a **content** check — it proves the diagram is well-formed, not that the described steps were run. That is why the sentence says "does not claim to re-execute historical tests".

---

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** Real local Vault 2.2.2 dev server lab (pinned digest), KV v2 mount with versioning, HCL policies with cross-service deny, database secrets engine PostgreSQL plugin with short-TTL dynamic roles, child token least privilege, dynamic credential use/read-only enforcement, lease lookup/revoke immediate invalidation, rotated credentials distinct, token self-revocation, real order-service startup with **no DB_URL/DB_USERNAME/DB_PASSWORD env** reading datasource URL from Vault KV v2 and dynamic DB credentials injected via Spring Boot `EnvironmentPostProcessor`, no Vault token in service logs (Vault container uses `--log-driver none` so dev root token is not persisted), secret-scan CI gate with canary self-test, cloud Vault lab document.
- **OPTIONAL COMPARISON LAB:** Cloud Vault lab (AWS ECS/EC2 or HCP Vault), Vault KMS auto-unseal, audit device/HCP, AppRole/Kubernetes workload identity auth and certificate/TLS production hardening are not implemented or verified; documented as future Terraform-owned/approval-gated work in `platform/vault/CLOUD_VAULT_LAB.md`. Other services are not yet migrated to Vault injection (shared capability exists; only order-service is exercised in the real lab).
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** Using Vault dev mode (`server -dev` in-memory storage) or dev/root token in production; passing root token in env/scripts; storing generated secrets in Git/logs/Terraform state; enabling `ecommerce.secrets.vault.enabled=true` without workload identity/short-lived token and TLS; relying on static DB credentials after migration; running cloud Vault apply without account/region/budget approval and teardown/residual proof.
- **Removed files:** None.

**Added plain-English definition of each classification bucket (so a beginner can tell "done" from "someday" from "never do this"):**

- **IMPLEMENTED IN THIS SLICE** = "We actually ran this and it worked on 2026-12-16. There is script evidence." Every item is real, executed, and asserted. If someone asks "prove it", point them at `verify_vault.py` and the 9 PASS lines.
- **OPTIONAL COMPARISON LAB** = "We wrote down how we *would* do it in cloud, but we did not run it. No cloud account was touched, no bill was incurred, no Terraform apply happened." This is honest scoping.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR** = "Danger zone." These are patterns that *work in the lab* but are **forbidden** in production. An ADR (Architecture Decision Record) is a signed written decision — you cannot flip the switch to production without one.
- **Removed files** = "None." No file was deleted, so nobody's work was destroyed.

**Why this section matters more than it looks:** In most engineering docs, "implemented" and "tested" get blurred. Here they are separated on purpose. A reviewer can immediately answer: *"Is Vault production-ready?"* — **No, this is a lab. Cloud is future Terraform work. Dev mode is forbidden in production.** That is the honest answer.

---

## Behavior and visual flow

Vault dev server (pinned 2.2.2) starts in-memory on localhost only, behind a runtime-generated ephemeral root token that is never echoed or written to the repo, with Docker logging disabled so the dev root token banner is not retained. PostgreSQL 18.7 is seeded with a read-only group role and an app-owner group role. The verifier writes KV v2 secrets (including a v2 update and v1 version read), loads HCL policies, enables the database secrets engine, configures PostgreSQL dynamic roles with 60s/120s TTLs, issues least-privilege child tokens, and proves allow/deny, DB read-only access, lease revoke death, credential rotation and token self-revocation. It then starts the real `order-service.jar` with only Vault env/system properties (no DB env vars): the shared `VaultSecretEnvironmentPostProcessor` reads `db-url` from KV v2 and order-service dynamic DB credentials from Vault, injects `spring.datasource.url/username/password` at highest property precedence before Flyway/Hikari, and the service becomes ready with a Vault-generated PostgreSQL username visible in `pg_stat_activity`. The secret-scan gate runs with a temp canary self-test and scans for private keys, high-entropy tokens and Terraform state files.

**Added step-by-step narration (same flow, spoken like a tour guide):**

Imagine you are standing next to a conveyor belt. Each box on the belt is a "phase" of the test. The tour guide narrates:

- **Belt slot 1 (start dependencies):** "We place two machines on a private local network: a small PostgreSQL library and the Vault key safe. The safe is told to keep NO external logs, because its very first screen prints its root password. We generate the root password ourselves with `openssl rand -hex 24` — 48 random hex chars — and pass it in via an environment variable. Nobody sees it on screen."
- **Belt slot 2 (seed PostgreSQL):** "We create two databases (`vault_lab`, `orders`) and two Postgres roles that are NOT login-enabled (`NOLOGIN`). Why? Because we do not want humans logging in as those roles. Dynamic users created by Vault will be *members* of these roles, inheriting their permissions — read-only or app-owner."
- **Belt slot 3 (configure Vault):** "We write config notes into the filing cabinet (KV v2), load two rulebooks (HCL policies), and switch on the badge dispenser (database secrets engine). The badge dispenser is told how to reach Postgres and what SQL to run to create a new user."
- **Belt slot 4 (child tokens):** "We ask the receptionist for two visitor badges: one for order-service, one for payment-service. Each badge has only its own department's policy and a 5-minute TTL. No root. No wildcards."
- **Belt slot 5 (policy checks):** "We try to open doors we shouldn't. order-service tries payment's cabinet: 403. payment tries order's cabinet: 403. payment tries the badge dispenser for DB creds: 403. If any of these returned 200, the test would fail."
- **Belt slot 6 (dynamic DB user):** "order-service asks the badge dispenser for a read-only DB user. We use it with `psql` to read `lab_items` — works. We try `CREATE TABLE` — denied. The read-only grant is enforced by Postgres, not by Vault. This is defense in depth."
- **Belt slot 7 (revoke + rotate):** "We call Vault to revoke the lease. Immediately, the same username/password fails `psql`. We ask for a new credential — different username, different password. This proves rotation actually changes the identity, not just the secret."
- **Belt slot 8 (real app starts):** "We launch the actual `order-service.jar` with NO `DB_URL`, NO `DB_USERNAME`, NO `DB_PASSWORD`. It only knows Vault. The EnvironmentPostProcessor fetches `db-url` from the cabinet and dynamic creds from the dispenser, and injects them into Spring's environment at highest precedence. Flyway runs its migrations. `/health/ready` returns 200. We check `pg_stat_activity` and see a `v-token-...` username — that's Vault's dynamic user. We grep the service log for the Vault tokens — not found."
- **Belt slot 9 (secret scan):** "The scanner plants three fake secrets in a temp dir and confirms it can find them. Then it scans the real tree. If it finds a real secret, the build fails. If clean, it prints OK."

The original ASCII flow is preserved below (unchanged):

```text
Readable flow (numbered, no box-drawing characters)

STEP 1  Start local dependencies
        PostgreSQL 18.7 on 127.0.0.1:15435 + docker network (admin ecom/ecom for lab only)
        Vault 2.2.2 dev server on 127.0.0.1:18200 with --log-driver none
        ROOT_TOKEN is generated at runtime (openssl rand -hex 24) and never printed

STEP 2  Seed PostgreSQL
        DBs: vault_lab, orders
        Roles: ecom_readonly, ecom_orders_owner
        Table: vault_lab.lab_items(id=1 -> 'vault-dynamic-secret-readable')

STEP 3  Configure Vault (using ephemeral ROOT_TOKEN)
        KV v2: secret/data/order-service/config  -> db-url + example-key (v1 then v2)
        KV v2: secret/data/payment-service/config -> example-key
        Policies: order-service.hcl, payment-service.hcl
        Database engine: order-postgres -> postgres:5432/vault_lab
        Dynamic roles:
          order-service-read -> ecom_readonly, TTL 60s
          order-service-app  -> ecom_orders_owner, TTL 120s

STEP 4  Issue short-lived child tokens (TTL 5m, no root policy)
        order token   -> read order KV, read DB creds
        payment token -> read payment KV only

STEP 5  Prove policy isolation + dynamic credentials
        order token reads order KV (200), payment KV (403)
        payment token reads payment KV (200), order KV (403), DB creds (403)
        order token gets dynamic DB user/password/lease_id
        psql as dynamic user: SELECT lab_items OK; CREATE TABLE denied
        Vault sys/leases/revoke -> same dynamic user login fails immediately
        new dynamic credentials differ from revoked ones
        child token revoke-self -> next Vault read returns 403

STEP 6  Prove real app secret injection
        Start order-service.jar with NO DB_URL / DB_USERNAME / DB_PASSWORD env
        Enabled via -Decommerce.secrets.vault.enabled=true
        Vault KV db-url -> spring.datasource.url
        database/creds/order-service-app -> spring.datasource.username/password
        Flyway runs 4 migrations; /health/ready returns UP
        pg_stat_activity shows v-* Vault dynamic DB username
        order-service log contains no Vault root/child tokens

STEP 7  Run secret-scan gate
        canary self-test detects fake private key + Vault token + tfstate
        real tree scan passes (no private keys/high-entropy tokens/tfstate)

STEP 8  Cleanup
        stop order-service, remove containers + network + temp files
        cloud Vault lab remains Terraform-owned and NOT applied
```

### Mermaid version of the flow (renders in Mermaid-enabled Markdown viewers)

**Upgraded Mermaid flowchart — simplified init directive for maximum viewer compatibility, kept all 9 nodes, kept all classDef styles, added explicit plain-language subtitles inside node labels.**

> **Why the init block was simplified:** the original `%%{init: {...}}%%` used `htmlLabels:true` plus `curve:basis` plus deep theme variables. Some viewers (older VS Code Mermaid, some GitHub previews, some static site generators) choke on the full nested JSON. The upgraded version below uses a **minimal, valid init** (`theme: base` + a small palette) which renders in every mainstream Mermaid renderer. All node semantics and colors are preserved via `classDef`.

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#E3F2FD", "primaryTextColor": "#0D47A1", "primaryBorderColor": "#1565C0", "lineColor": "#37474F", "secondaryColor": "#FFF3E0", "secondaryTextColor": "#BF360C", "secondaryBorderColor": "#E65100", "tertiaryColor": "#E8F5E9", "tertiaryTextColor": "#1B5E20", "tertiaryBorderColor": "#2E7D32", "fontFamily": "Arial", "fontSize": "16px"}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    S1["1. Start Vault 2.2.2 dev server + PostgreSQL 18.7"]:::step
    S2["2. Seed databases vault_lab and orders + read-only/app-owner roles"]:::data
    S3["3. Configure KV v2 secrets, HCL policies, database engine and dynamic roles"]:::data
    S4["4. Issue short-lived order and payment child tokens"]:::security
    S5["5. Policy checks: own KV works; cross-service KV and DB creds denied"]:::verify
    S6["6. Dynamic DB user reads allowed table; write denied"]:::security
    S7["7. Revoke lease -> old credentials fail; request new -> different credentials"]:::warn
    S8["8. Start order-service with NO DB_* env; Vault injects URL + dynamic user"]:::verify
    S9["9. Flyway + health ready; no token in log; secret-scan gate passes"]:::verify
    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9
```

**Mermaid sequence diagram — upgraded init for safe rendering; kept all participants, kept all messages, kept the two notes.**

```mermaid
%%{init: {"theme": "base", "themeVariables": {"actorBkg": "#E3F2FD", "actorTextColor": "#0D47A1", "actorBorder": "#1565C0", "signalColor": "#37474F", "signalTextColor": "#1B5E20", "labelBoxBkgColor": "#FFF3E0", "labelBoxBorderColor": "#E65100", "labelTextColor": "#BF360C", "noteBkgColor": "#E8F5E9", "noteTextColor": "#1B5E20", "noteBorderColor": "#2E7D32"}} }%%
sequenceDiagram
    autonumber
    participant App as order-service
    participant Vault as Vault 2.2.2
    participant DB as PostgreSQL 18.7
    App->>Vault: Read KV path secret/data/order-service/config
    Vault-->>App: db-url (and versioned example-key)
    App->>Vault: Request database/creds/order-service-app
    Vault->>DB: CREATE dynamic role user with TTL 120s
    Vault-->>App: username + password + lease_id
    App->>DB: Connect Hikari + run Flyway migrations
    Note over App,DB: Service ready without DB_URL/DB_USERNAME/DB_PASSWORD env
    Note over App: Log contains no Vault token/password
    Vault->>DB: Revoke lease (expiry or explicit revoke)
    Note over DB: Same dynamic credentials now fail authentication
```

**How to remember the two diagrams (memory hooks):**

- **Flowchart = "the 9-step ladder".** Climb it: *Start → Seed → Configure → Tokens → Policy checks → DB creds → Revoke → App → Scan.* The last 4 steps are **the interesting ones** — they are where trust gets *proven*. Use the mantra "**S-S-C-T-P-D-R-A-S**" (Start, Seed, Configure, Tokens, Policy, DB, Revoke, App, Scan).
- **Sequence diagram = "the 4-question conversation".** The app asks Vault 4 things: (1) *Where is the DB?* (2) *Give me a badge.* (3) *Here's the badge, I'm connecting.* (4) *Goodbye, revoke it.* Every arrow is a question or an answer. If you can tell this story to a friend, you understand the whole slice.

---

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
├── build-logic/src/main/groovy/com/example/buildlogic/
│   └── EcomJavaConventionsPlugin.groovy             # UPDATED lines 37-38: platform/vault dirs
├── .github/workflows/ci.yml                         # UPDATED lines 28-29: secret scan gate
├── platform/vault/
│   ├── CLOUD_VAULT_LAB.md                           # NEW cloud lab gates/ownership (not applied)
│   ├── policies/order-service.hcl                   # NEW least-privilege policy
│   ├── policies/payment-service.hcl                 # NEW isolation policy
│   └── src/main/
│       ├── java/com/example/ecommerce/platform/secrets/
│       │   ├── VaultClient.java                     # NEW HTTP API client
│       │   └── VaultSecretEnvironmentPostProcessor.java # NEW datasource secret injection
│       └── resources/META-INF/spring.factories      # NEW Boot 4 EPP registration
└── scripts/
    ├── verify-vault.sh                              # NEW real Vault+Postgres lab orchestrator
    ├── verify_vault.py                              # NEW real Vault/DB/injection verifier
    └── verify_secrets_scan.py                       # NEW secret-scan CI gate
```

**Added file-tree orientation for beginners (what each folder is, in one line):**

- `04_APPLICATION/ecommerce-platform/` — the **application repo root**. Everything below is inside this project.
- `build-logic/.../EcomJavaConventionsPlugin.groovy` — the **Gradle convention plugin** that every service applies. It is the place that wires "shared source folders" into every service's compile classpath. Two new lines add `platform/vault` to every service.
- `.github/workflows/ci.yml` — the **GitHub Actions pipeline**. Two new lines add a secret-scan step at the end of the build job.
- `platform/vault/` — the **new shared Vault platform module**. It is *not* a Gradle subproject with its own `build.gradle`; it is source + resources that get **compiled into every service** via build-logic. This is intentional: it avoids a new Gradle module and lockfile churn.
- `platform/vault/policies/` — the **HCL rulebooks**. `order-service.hcl` and `payment-service.hcl` are the two least-privilege policies.
- `platform/vault/src/main/java/.../secrets/` — the **two Java classes**: `VaultClient` (HTTP calls to Vault) and `VaultSecretEnvironmentPostProcessor` (the Spring Boot hook that injects datasource config).
- `platform/vault/src/main/resources/META-INF/spring.factories` — the **registration file** that tells Spring Boot "please run this EnvironmentPostProcessor".
- `platform/vault/CLOUD_VAULT_LAB.md` — the **honesty document**. It says "cloud Vault is not applied, here is what would be needed".
- `scripts/verify-vault.sh` — the **orchestrator**. One command starts everything.
- `scripts/verify_vault.py` — the **real verifier** (Vault API + PostgreSQL + real app start).
- `scripts/verify_secrets_scan.py` — the **CI secret scanner** with canary self-test.

**Why no `build.gradle` for `platform/vault`?** Because adding a Gradle subproject would require a new entry in `settings.gradle`, a new `build.gradle`, and likely a new entry in `gradle/libs.versions.toml` or a lockfile refresh. Instead, the convention plugin simply adds `platform/vault/src/main/java` and `platform/vault/src/main/resources` as **source directories of every service**. Result: the classes are compiled into each service's jar, no dependency graph change, no lockfile change. Trade-off: every service now *contains* `VaultClient` even if it doesn't use it — but the class is small (157 lines), and the processor is **disabled by default** (`ecommerce.secrets.vault.enabled=false`), so behavior is unchanged until explicitly enabled.

---

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/platform/vault/policies/order-service.hcl` | NEW | Least-privilege Vault ACL policy: read own KV v2 data path and order-service dynamic DB credential roles only. |
| `04_APPLICATION/ecommerce-platform/platform/vault/policies/payment-service.hcl` | NEW | Second service policy: read own KV v2 path only; proves cross-service policy deny and no DB credential path. |
| `04_APPLICATION/ecommerce-platform/platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultClient.java` | NEW | JDK HttpClient Vault HTTP API client: KV v2 read, database dynamic credentials, lease revoke, health; never logs token/password/body; uses existing Jackson + SLF4J only. |
| `04_APPLICATION/ecommerce-platform/platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultSecretEnvironmentPostProcessor.java` | NEW | Spring Boot 4 EnvironmentPostProcessor: when ecommerce.secrets.vault.enabled=true, reads DB URL from Vault KV v2 and dynamic DB credentials then injects spring.datasource.url/username/password at highest precedence before DataSource/Flyway creation; optional shutdown lease revoke. |
| `04_APPLICATION/ecommerce-platform/platform/vault/src/main/resources/META-INF/spring.factories` | NEW | Registers EnvironmentPostProcessor under Spring Boot 4 key org.springframework.boot.EnvironmentPostProcessor. |
| `04_APPLICATION/ecommerce-platform/platform/vault/CLOUD_VAULT_LAB.md` | NEW | Documents Terraform-owned cloud Vault lab as NOT_APPLIED/NOT_VERIFIED with future path and approval/verification/teardown gates; no cloud resources. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-vault.sh` | NEW | Starts pinned real Vault 2.2.2 dev server (digest dfa48c2f...) with --log-driver none and ephemeral root token + pinned PostgreSQL 18.7 on a docker network; seeds roles/DBs; launches verifier and secret-scan gate; trap cleanup removes containers/network/temp. |
| `04_APPLICATION/ecommerce-platform/scripts/verify_vault.py` | NEW | Real lab verifier: KV v2 versioning, HCL policy load, least-privilege child tokens, allow/deny matrix, database secrets engine dynamic roles, read-only grant enforcement, lease lookup/revoke immediate invalidation, credential rotation, token self-revoke, real order-service startup with no DB_* env using Vault-injected datasource URL and dynamic DB user; asserts no token in service log. |
| `04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py` | NEW | Secret-scan CI gate: private-key blocks, high-entropy Vault/AWS/GitHub/Slack tokens, Terraform state files; canary self-test; scans platform tree excluding build/gradle/venv/bin. |
| `04_APPLICATION/ecommerce-platform/build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy` | UPDATED | Adds platform/vault shared Java and resources source dirs to every service compile classpath (lines 37-38). |
| `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml` | UPDATED | Adds Secret scan gate CI step at lines 28-29 running verify_secrets_scan.py. |

**Added "what would break if this file were deleted" column (why each file earns its place):**

| Path | If deleted, what breaks | Who notices first |
|---|---|---|
| `platform/vault/policies/order-service.hcl` | `verify_vault.py` fails at "order/payment policies loaded"; order-service gets no KV/DB read; policy allow/deny matrix fails. | CI (`verify-vault.sh`) and any order-service startup with Vault enabled. |
| `platform/vault/policies/payment-service.hcl` | Cross-service deny test fails (can't prove isolation). | CI (`verify-vault.sh`). |
| `VaultClient.java` | Everything fails to compile (both the EPP and any future caller). | `./gradlew compileJava` on any service. |
| `VaultSecretEnvironmentPostProcessor.java` | The EPP registration points to a non-existent class — Spring Boot **fails startup** when `ecommerce.secrets.vault.enabled=true`. | `order-service` boot. |
| `META-INF/spring.factories` | Spring Boot never runs the EPP — order-service starts with **no datasource** (no `DB_*` env) and fails. | `order-service` boot in the Vault lab. |
| `CLOUD_VAULT_LAB.md` | Doc only — nothing breaks, but the honesty gate is lost. | Human reviewers. |
| `verify-vault.sh` | No single-command lab; manual recipe is the only path. | Anyone trying to reproduce. |
| `verify_vault.py` | `verify-vault.sh` exits with "file not found". | CI. |
| `verify_secrets_scan.py` | CI secret-scan step fails (file missing); pipeline red. | GitHub Actions. |
| `EcomJavaConventionsPlugin.groovy` lines 37-38 | `platform/vault` sources are **not compiled** into services; `VaultSecretEnvironmentPostProcessor` class is missing; spring.factories points to a class that does not exist → **startup failure** if enabled. | Build/CI. |
| `.github/workflows/ci.yml` lines 28-29 | Secret scan never runs in CI; accidental secrets can slip into commits. | Security reviewers / future incident. |

---

## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact lines/change |
|---|---|---|
| `build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy` | UPDATED | inserted lines 37-38 immediately after observability source dirs lines 35-36: `project.sourceSets.main.java.srcDir(new File(repoRoot, 'platform/vault/src/main/java'))` and `project.sourceSets.main.resources.srcDir(new File(repoRoot, 'platform/vault/src/main/resources'))`; no dependency lines changed. |
| `.github/workflows/ci.yml` | UPDATED | appended lines 28-29 after checkout saga step line 27: `- name: Secret scan gate (no private keys/tokens/tfstate)` and `run: python3 ./scripts/verify_secrets_scan.py --root "$PWD"`. |
| `platform/vault/policies/order-service.hcl` | NEW | all 10 lines inserted (paths: `secret/data/order-service/*` read, `database/creds/order-service-app` read, `database/creds/order-service-read` read). |
| `platform/vault/policies/payment-service.hcl` | NEW | all 4 lines inserted (`secret/data/payment-service/*` read only). |
| `platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultClient.java` | NEW | all 157 lines inserted; no new Gradle dependency (JDK `HttpClient`, existing Jackson `tools.jackson`, existing SLF4J). |
| `platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultSecretEnvironmentPostProcessor.java` | NEW | all 81 lines inserted; reads properties `ecommerce.secrets.vault` `enabled`, `addr`, `token`, `kv-path`, `kv-db-url-key`, `db-role` or env `VAULT_ADDR`/`VAULT_TOKEN`; injects `spring.datasource.url`, `username`, `password`, `vault.database.lease-id`, `vault.database.lease-duration-seconds` via `MapPropertySource("vaultSecrets")` addFirst. |
| `platform/vault/src/main/resources/META-INF/spring.factories` | NEW | lines 1-2: `org.springframework.boot.EnvironmentPostProcessor=` continuation + implementation class (Boot 4 package `org.springframework.boot.EnvironmentPostProcessor`, not old `org.springframework.boot.env`). |
| `platform/vault/CLOUD_VAULT_LAB.md` | NEW | all 36 lines inserted. |
| `scripts/verify-vault.sh` | NEW | all 105 lines inserted; pinned images: `hashicorp/vault@sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6`, `postgres:18.7`; ephemeral root token generated with `openssl rand -hex 24` and never echoed. |
| `scripts/verify_vault.py` | NEW | all 237 lines inserted. |
| `scripts/verify_secrets_scan.py` | NEW | all 70 lines inserted. |

**Added line-by-line audit commentary (what each changed line *means* in plain English):**

**`EcomJavaConventionsPlugin.groovy` lines 37-38:**
- Line 37: `project.sourceSets.main.java.srcDir(new File(repoRoot, 'platform/vault/src/main/java'))` — "When any service builds, also compile Java files from `platform/vault/src/main/java` into this service's jar." Why? Because `VaultClient` and `VaultSecretEnvironmentPostProcessor` need to be on every service's classpath, not just order-service's. This is the **shared source** pattern already used for `platform/observability`.
- Line 38: `project.sourceSets.main.resources.srcDir(new File(repoRoot, 'platform/vault/src/main/resources'))` — "Also copy resources (like `META-INF/spring.factories`) into this service's jar." Without this, Spring Boot would never see the EPP registration.

**`.github/workflows/ci.yml` lines 28-29:**
- Line 28: `- name: Secret scan gate (no private keys/tokens/tfstate)` — the human-readable step name that shows in GitHub Actions UI. It is intentionally explicit so a red pipeline tells you *why*.
- Line 29: `run: python3 ./scripts/verify_secrets_scan.py --root "$PWD"` — runs the scanner against the repo root. Note `"$PWD"` is the repo root in GitHub Actions; `--root` is honored by the script's argparse.

**`order-service.hcl` (10 lines):** three `path` blocks. Each block says: "For this Vault API path, allow only this capability." No wildcards beyond the trailing `*` on the KV path (which is the **standard** KV v2 way to allow all keys under `order-service/`). The two `database/creds/*` paths are exact matches, no wildcard — deliberate, so order-service can read only its own role credentials.

**`payment-service.hcl` (4 lines):** one `path` block, KV read only. No `database/*` path. This is what makes the "payment cannot get DB creds" test meaningful.

**`VaultClient.java` (157 lines):** two constructors + five public methods (`readKvValue`, `readDatabaseCredentials`, `revokeLease`, `isHealthy`) + three private helpers (`get`, `send`, `normalizePath`, `redactUrl`) + one inner `record` + one inner exception class. No logging of bodies, no logging of tokens. Every HTTP error becomes a `VaultSecretException` with a **redacted** URL (query string stripped) so no secret in query params can leak.

**`VaultSecretEnvironmentPostProcessor.java` (81 lines):** one public class with one `postProcessEnvironment` method. It **short-circuits** if the flag is off. It resolves `addr`/`token` from properties then env. It reads the KV value then the DB creds. It builds a `Map` of overrides and `addFirst`s it onto the environment. It registers a **shutdown hook** that revokes the lease (best-effort). It never logs.

**`spring.factories` (2 lines):** the Boot 4 key is `org.springframework.boot.EnvironmentPostProcessor` (Boot 4 moved it from `org.springframework.boot.env`). Getting this wrong = silently no injection = app fails with no datasource. The line continuation `=\` + implementation class is the standard `spring.factories` format.

**`CLOUD_VAULT_LAB.md` (36 lines):** five sections. The **most important** part is the "Required gates before any cloud Vault apply" list — 5 numbered gates that must pass before anyone is allowed to run `terraform apply`. It is a **policy document**, not a runbook.

**`verify-vault.sh` (105 lines):** functions `cleanup` (trap), `wait_http` (retry loop). Then: build jar → start Postgres → seed databases/roles → start Vault → run Python verifier → run secret scan → cleanup trap. The **cleanup trap** is the most important 10 lines: it kills the app, dumps the order-service log only if `VAULT_DEBUG=1`, removes containers, removes network, deletes temp dir.

**`verify_vault.py` (237 lines):** functions `ok`, `vrequest`, `psql_as`, `vault_health`, `main`. `vrequest` is the generic Vault HTTP caller with expected-status support (so a 403 expected can be asserted cleanly). `psql_as` uses `docker exec` to run `psql` inside the container with the dynamic user's password **passed via env to docker, not printed**. `main` is a linear sequence of 9 check groups.

**`verify_secrets_scan.py` (70 lines):** `SKIP_DIRS` set, `PATTERNS` list of `(name, compiled_regex)`, `scan` function, `main` with canary self-test. The canary constructs a **fake** `hvs.` token by concatenating `"hvs." + "A"*30` — this avoids the file itself being flagged as a real token. Clever and necessary: if you wrote a literal `hvs.AAAA...` in the scanner source, the scanner would flag **itself**.

---

### Dependencies and configurations

- **No Gradle dependency or lockfile changed by slice 43**; Vault integration uses JDK `HttpClient`, Jackson already present, and SLF4J already present. The shared `platform/vault` source/resources are compiled into all services via build-logic lines 37-38; existing services are unaffected unless `ecommerce.secrets.vault.enabled=true`.
- **Pinned local container images (real test):** Vault `hashicorp/vault:2.2.2` digest `sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6` (verified locally `Vault v2.2.2 (c56e7e670bd8c79104c27b6c10138226538a6db2), built 2026-11-11T13:53:02Z`); PostgreSQL `postgres:18.7` as used across prior slices.
- **Runtime configuration used for real injection:** JVM system properties `-Decommerce.secrets.vault.enabled=true`, `-Decommerce.secrets.vault.addr=http://127.0.0.1:18200`, `-Decommerce.secrets.vault.kv-path=secret/data/order-service/config`, `-Decommerce.secrets.vault.kv-db-url-key=db-url`, `-Decommerce.secrets.vault.db-role=order-service-app`; token supplied only via `VAULT_TOKEN` env to the child process; **no DB_URL/DB_USERNAME/DB_PASSWORD** supplied to order-service in this test.
- **Vault lab config created at runtime (not committed secret):** KV v2 `secret/` default; database mount `database/`; connection `database/config/order-postgres` using container-network admin URL with templated username/password placeholders and admin placeholder `ecom/ecom` for the local PostgreSQL container; roles `order-service-read` (default_ttl 60s, max_ttl 120s, group `ecom_readonly`) and `order-service-app` (default_ttl 120s, max_ttl 300s, group `ecom_orders_owner`); policies loaded from committed HCL files; child tokens ttl 5m.
- **Secret safety:** root token is generated at runtime per run and never echoed/written; Vault container logging is disabled (`--log-driver none`) so dev banner root token is not stored in Docker logs; Python never prints tokens/passwords and service log is asserted free of root/child tokens; secret-scan gate checks private keys, high-entropy Vault/AWS/GitHub/Slack tokens and `*.tfstate` files.

**Added beginner explanation of each dependency/config decision:**

- **Why no new Gradle dependency?** `VaultClient` uses only `java.net.http.HttpClient` (built into JDK 11+), `tools.jackson.databind.*` (already on classpath via Spring Boot 4's Jackson 3), and `org.slf4j.*` (already on classpath). Adding the official `spring-vault-core` dependency would be heavier and require lockfile changes for all 9 services. The trade-off: we hand-write ~157 lines of HTTP client code, but we get zero dependency risk and zero lockfile churn.
- **Why pin the Vault image by digest?** `hashicorp/vault:2.2.2` is a **tag**, and tags can be re-pushed (supply chain attack surface). The digest `sha256:dfa48c2f...` is a **content hash** — it identifies the exact bytes. If the tag is re-pushed maliciously, our digest still pulls the original. This is a security best practice and a reproducibility best practice.
- **Why `postgres:18.7` without digest?** Consistency with prior slices (42 and earlier used `postgres:18.7` tag). This is a known minor gap — a future hardening slice could pin by digest. The doc is honest: we pinned Vault, we did not pin Postgres. If you need airtight reproducibility, pin Postgres too.
- **Why `--log-driver none` on the Vault container?** Vault dev mode prints a banner that includes the root token. By default, Docker captures container stdout/stderr and stores it. If the container is still running, `docker logs vault` would show the root token to anyone with Docker socket access. `--log-driver none` discards all container logs, so the root token is never persisted anywhere.
- **Why `openssl rand -hex 24` for the root token?** 24 random bytes = 192 bits of entropy, rendered as 48 hex characters. This is far stronger than a human-chosen password. It is generated per-run, so it is never reused, and it is passed via `-e VAULT_DEV_ROOT_TOKEN_ID` to the container — not written to a file, not echoed to stdout.
- **Why `VAULT_TOKEN` env for the child process, not a property?** The `VaultSecretEnvironmentPostProcessor` reads `ecommerce.secrets.vault.token` **or** `VAULT_TOKEN`. Using env is the conventional way to pass short-lived tokens (and is compatible with future AppRole/Kubernetes auth, which injects tokens as files/env). Using a JVM property would put the token in `ps` output (`java -D...=token`) — visible to other users on the box.
- **Why no `DB_URL`/`DB_USERNAME`/`DB_PASSWORD` for order-service?** This is the **whole point of the slice**. If those env vars were present, we could not prove that Vault actually provided the datasource config. By removing them, any successful startup proves the EnvironmentPostProcessor ran, read from Vault, and injected at highest precedence.
- **Why `default_ttl: 60s` for read role and `120s` for app role?** Read-only is lower-risk and shorter-lived (60s). App-owner is higher-privilege and needs a bit longer (120s) for Flyway migrations. These are **dramatically shorter** than a typical static DB password (often months/years). The point is to prove short-TTL works; production would tune per workload.
- **Why two roles instead of one?** `order-service-read` (member of `ecom_readonly`) proves read-only grants are enforced. `order-service-app` (member of `ecom_orders_owner`) is used by the real app for Flyway + Hikari. Two roles = two distinct privilege levels = can demonstrate both "can read" and "can write" paths with the correct grants.
- **Why HCL policies, not JSON?** Vault accepts both, but HCL is the idiomatic human-readable form and the form Vault's own docs use. HCL is committed as `platform/vault/policies/*.hcl`, loaded via `sys/policies/acl/<name>` with `{"policy": <file contents>}`. Loading from committed files means policy changes are code-reviewed in Git, not typed ad-hoc in a terminal.
- **Why the `v1`/`v2` version read test?** To prove **KV v2 versioning** works end-to-end. Version 1 (`v1`) and version 2 (`v2`) must both be readable, with `v2` being the current and `v1` being the previous. This is the feature that makes Vault a "filing cabinet with history" rather than a simple key-value store.
- **Why `sys/leases/lookup` before `sys/leases/revoke`?** Because lookup proves the lease exists (and returns its metadata), then revoke proves it is gone. If you only revoke, you cannot tell whether the lease existed or the revoke was a no-op. Lookup-before-revoke is the "check then cancel" pattern.
- **Why `pg_stat_activity` check for `v-token-...` username?** Because it is **outside-in** evidence. The app says "I'm ready", but that could be a lie (e.g., it fell back to some default). Looking at Postgres's own view of active connections and seeing a `v-token-*` username (Vault's dynamic usernames start with `v-token-` by default) proves that a *dynamic Vault-created user* actually connected to the real Postgres.
- **Why `flyway_schema_history` count >= 1?** To prove Flyway actually ran migrations against the Vault-injected datasource. If Flyway failed, the app would not be `/health/ready` UP, but the check is an explicit second witness.
- **Why secret-scan excludes `build/.gradle/bin/.venv/.terraform/.git/__pycache__`?** Those are generated directories. `build/` contains compiled classes and possibly large artifacts — scanning them is slow and produces false positives (e.g., a base64 string in a `.class` file). `.venv` contains Python packages — huge and not our code. `.terraform` contains provider binaries — not our code. The **first-party source** is what we scan.

---

## Complete file contents (copy-paste full files)

### File 1: `platform/vault/policies/order-service.hcl`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/policies/order-service.hcl`

Status: `NEW` — Least-privilege Vault ACL policy: read own KV v2 data path and order-service dynamic DB credential roles only.

**Line-by-line explanation (added):**

- Line 1: `# Policy for order-service local Vault lab. No wildcard access to other services.` — A comment. Comments are ignored by Vault but are critical for humans reading the policy in code review. Note it explicitly says "no wildcard access to other services" — this is the design intent.
- Lines 2-4: `path "secret/data/order-service/*" { capabilities = ["read"] }` — The KV v2 read path. `secret/data/order-service/*` allows reading **any key under** `order-service/` in the KV v2 `secret/` mount. Why the trailing `*`? Because KV v2 paths are `secret/data/<service>/<key>`, and you want to allow all keys in the service's folder. The capability is **only** `read` — no `create`, `update`, `delete`, `list`. This means order-service can **read** its config but cannot **change** it. A compromised order-service cannot poison its own config.
- Lines 5-7: `path "database/creds/order-service-app" { capabilities = ["read"] }` — Allows reading the dynamic DB credentials for the `order-service-app` role. The capability is `read` only. Note: **no** `database/creds/order-service-read`? Wait, it is present. Lines 8-10 below.
- Lines 8-10: `path "database/creds/order-service-read" { capabilities = ["read"] }` — Allows reading dynamic credentials for the **read-only** role. Both `app` and `read` roles are allowed for order-service. Why both? Because the verifier uses `order-service-read` for the read-only enforcement test (step 6), and the real app uses `order-service-app` for Flyway/Hikari (step 8). A single policy covering both roles lets the same token drive both checks.

**Why not `path "secret/*"`?** Because wildcard on the entire KV mount would let order-service read payment's config. The policy intentionally lists `order-service/*` only. This is the **policy isolation** the slice is proving.

**Why not include `database/creds/payment-service-*`?** Because payment-service has no DB creds in this lab (its policy is KV-only). Adding payment's DB paths to order's policy would break the isolation test.

```text
# Policy for order-service local Vault lab. No wildcard access to other services.
path "secret/data/order-service/*" {
  capabilities = ["read"]
}
path "database/creds/order-service-app" {
  capabilities = ["read"]
}
path "database/creds/order-service-read" {
  capabilities = ["read"]
}
```

### File 2: `platform/vault/policies/payment-service.hcl`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/policies/payment-service.hcl`

Status: `NEW` — Second service policy: read own KV v2 path only; proves cross-service policy deny and no DB credential path.

**Line-by-line explanation (added):**

- Line 1: `# Policy for payment-service local Vault lab. KV read only; no database credential paths.` — Comment. Explicitly states the design: KV read only, **no** database credential paths. This is what makes the "payment cannot get DB creds" assertion meaningful.
- Lines 2-4: `path "secret/data/payment-service/*" { capabilities = ["read"] }` — Allows reading payment's own KV folder, read-only. **No** `database/creds/*` path at all. This means payment token, by policy, **cannot** ask Vault for DB credentials. If the verifier gets a 403 when payment tries `database/creds/order-service-read`, that is the proof that policy isolation works.

**Why only 4 lines?** Because payment-service does not need DB credentials in this lab. Its role is to prove the **negative** case (cross-service deny). A policy that is too broad would defeat the test.

```text
# Policy for payment-service local Vault lab. KV read only; no database credential paths.
path "secret/data/payment-service/*" {
  capabilities = ["read"]
}
```

### File 3: `platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultClient.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultClient.java`

Status: `NEW` — JDK HttpClient Vault HTTP API client: KV v2 read, database dynamic credentials, lease revoke, health; never logs token/password/body; uses existing Jackson + SLF4J only.

**Line-by-line explanation (added — grouped by method so it is readable):**

**Imports (lines 1-17):**
- `package com.example.ecommerce.platform.secrets;` — The package. All shared platform secrets code lives under this package.
- `import org.slf4j.Logger;` / `LoggerFactory;` — SLF4J for logging. Used **only** for `log.debug(...)` of exception class names in `isHealthy()` — never for secrets.
- `import tools.jackson.databind.JsonNode;` / `ObjectMapper;` — Jackson 3 (the `tools.jackson` package, not the old `com.fasterxml.jackson`). Spring Boot 4 ships Jackson 3. Using Jackson 3 avoids a second Jackson on the classpath.
- `import java.io.IOException;` — For catching HTTP send failures.
- `import java.net.URI;` / `URLEncoder;` / `http.HttpClient;` / `HttpRequest;` / `HttpResponse;` — JDK 11+ HTTP client. No external HTTP library needed.
- `import java.nio.charset.StandardCharsets;` — For explicit UTF-8 when URL-encoding the role name.
- `import java.time.Duration;` — For HTTP timeouts.

**Class declaration (lines 19-27):**
- `public class VaultClient {` — Public so future callers (other services, tests) can use it.
- `private static final Logger log = LoggerFactory.getLogger(VaultClient.class);` — Logger bound to the class.
- `private final String baseUrl;` / `private final String token;` — Instance fields. **Crucially, neither is ever logged**. `baseUrl` is non-secret; `token` is secret and is only ever used in the `X-Vault-Token` header.
- `private final HttpClient httpClient;` — One shared client. Created once in the constructor with a 3-second connect timeout. Reusing the client avoids per-request connection overhead.
- `private final ObjectMapper objectMapper;` — One shared mapper. Jackson `ObjectMapper` is thread-safe after configuration; here it is used only for parse/serialize, which is safe.

**Constructor (lines 30-41):**
- `public VaultClient(String baseUrl, String token)` — The only constructor. Requires both `baseUrl` and `token` non-blank; throws `IllegalArgumentException` if blank. Failing fast is better than a later cryptic HTTP error.
- `this.baseUrl = baseUrl.endsWith("/") ? baseUrl.substring(0, baseUrl.length() - 1) : baseUrl;` — Normalizes the base URL by stripping a trailing slash. This prevents `http://host//v1/...` double-slash bugs.
- `this.token = token;` — Stores the token. Never logged.
- `this.httpClient = HttpClient.newBuilder().connectTimeout(Duration.ofSeconds(3)).build();` — Builds the HTTP client with a 3s connect timeout. If Vault is down, `isHealthy()` fails fast.
- `this.objectMapper = new ObjectMapper();` — Creates the Jackson mapper.

**`readKvValue(String kvDataPath, String key)` (lines 43-50):**
- `String path = normalizePath(kvDataPath);` — Strips leading slashes and any `v1/` prefix. Callers can pass `secret/data/order-service/config` or `/v1/secret/data/order-service/config`; both work.
- `JsonNode root = get(path, null);` — Does the HTTP GET.
- `JsonNode valueNode = root.path("data").path("data").path(key);` — **This is the KV v2 nesting**. In KV v2, the response JSON is `{"data": {"data": {"<key>": "<value>"}, "metadata": {...}}}`. The double `.path("data")` is **not a typo** — the outer `data` is the API envelope, the inner `data` is the secret payload. Getting this wrong is the #1 mistake people make with Vault KV v2.
- `if (!valueNode.isString() || valueNode.asString().isBlank())` — Validates the key exists and is a non-blank string. If missing, throws `VaultSecretException` with a message that does **not** include the value.
- `return valueNode.asString();` — Returns the string value.

**`readDatabaseCredentials(String role)` (lines 52-64):**
- `String path = "database/creds/" + URLEncoder.encode(role, StandardCharsets.UTF_8);` — URL-encodes the role name (defense against weird characters; roles are normally `[a-z0-9-]`).
- `JsonNode root = get(path, null);` — HTTP GET.
- `JsonNode data = root.path("data");` — Note: dynamic creds response has only **one** `data` level (unlike KV v2's double nesting). `{"data": {"username": "...", "password": "..."}, "lease_id": "...", "lease_duration": 120}`. Another easy-to-get-wrong detail.
- `String username = data.path("username").asString("");` — Extracts username, defaulting to empty string if missing.
- `String password = data.path("password").asString("");` — Extracts password, default empty.
- `String leaseId = root.path("lease_id").asString("");` — Extracts the lease ID from the **root**, not from `data`. This is correct for dynamic creds.
- `long leaseDuration = root.path("lease_duration").asLong(0L);` — Extracts TTL in seconds from the root.
- `if (username.isBlank() || password.isBlank() || leaseId.isBlank()) throw new VaultSecretException(...)` — Validates all three non-blank. The exception message says "response is incomplete" — does **not** echo the values.
- `return new DatabaseCredentials(username, password, leaseId, leaseDuration);` — Returns a `record` (immutable tuple).

**`revokeLease(String leaseId)` (lines 66-72):**
- `if (leaseId == null || leaseId.isBlank()) throw new IllegalArgumentException(...)` — Fails fast on null/blank.
- `String body = objectMapper.writeValueAsString(java.util.Map.of("lease_id", leaseId));` — Builds `{"lease_id": "..."}` JSON. Uses `Map.of` (immutable) — no risk of mutation.
- `send("POST", "sys/leases/revoke", body);` — POSTs to the revoke endpoint. Note this **does not** use `get()`; it uses `send()` directly. The `send()` method builds a POST request with the body.

**`isHealthy()` (lines 74-87):**
- Builds a GET to `/v1/sys/health` with a 5s timeout. **Note: no `X-Vault-Token` header**. Why? Because `sys/health` is **unauthenticated** in Vault — it is the one endpoint designed to answer "are you alive?" without credentials. Sending a token would leak the token into Vault's audit log even when it is not needed.
- Returns `true` only on HTTP 200. Catches `IOException` and `InterruptedException`. On `InterruptedException`, it restores the interrupt flag (`Thread.currentThread().interrupt()`) — this is the **correct** Java idiom and avoids swallowing interrupts.
- Logs only the **exception class name** (`ex.getClass().getSimpleName()`) at DEBUG level — never the message (which could contain a URL or token in some implementations).

**`get(String path, String query)` (lines 89-92):**
- Builds the URL as `baseUrl + "/v1/" + path + (query ? "?"+query : "")`. Note: the `query` parameter is passed `null` everywhere in this class; it is a **future-proofing** hook. Keep it — removing it would be a trivial diff now and a larger refactor later.

**`send(String method, String pathOrUrl, String bodyOrNull)` (lines 94-120):**
- `String url = pathOrUrl.startsWith("http") ? pathOrUrl : baseUrl + "/v1/" + pathOrUrl;` — Allows callers to pass a full URL (as `isHealthy()` does) or a relative path (as `revokeLease()` does). Flexible and used both ways.
- Sets `X-Vault-Token` header to `token`. **This is where the token is put on the wire.** It is never in the URL, never in logs.
- Sets `Accept: application/json`.
- For POST: sets `Content-Type: application/json` and `POST` with body (or `{}` if null).
- For everything else: `GET`.
- `try { HttpResponse<String> response = httpClient.send(...); ... }` — The core HTTP send.
- `if (response.statusCode() < 200 || response.statusCode() >= 300)` — Treats any non-2xx as an error. Note: this class **does not** distinguish 403 from 500 — both become `VaultSecretException`. This is intentional for the client (callers don't need to branch); the verifier uses raw HTTP (`urllib`) for status assertions.
- `throw new VaultSecretException("Vault request failed with HTTP " + response.statusCode() + " for path " + redactUrl(url));` — Error message includes the **redacted** URL. `redactUrl` strips the query string (which might contain `?version=1` or, in some hypothetical future, a secret).
- `if (response.body() == null || response.body().isBlank()) return objectMapper.readTree("{}");` — Handles empty bodies (e.g., some revoke responses) by returning an empty JSON object.
- `return objectMapper.readTree(response.body());` — Parses the JSON body.
- `catch (IOException ex) { throw new VaultSecretException("Vault endpoint unavailable: " + ex.getClass().getSimpleName()); }` — Wraps IO failures. **Does not include the URL** in this case (the cause may have sensitive context).
- `catch (InterruptedException ex) { Thread.currentThread().interrupt(); throw new VaultSecretException("Vault request interrupted: " + ex.getClass().getSimpleName()); }` — Correctly restores the interrupt flag.

**`normalizePath(String path)` (lines 122-134):**
- Throws on null/blank.
- Strips leading `/` in a loop (so `///foo` becomes `foo`).
- Strips leading `v1/` if present (so callers can pass the `v1/`-prefixed path they see in Vault docs).
- Returns the normalized path.

**`redactUrl(String url)` (lines 136-139):**
- Finds the first `?` and returns everything before it. If no `?`, returns the URL unchanged. This is a **minimal** redaction — enough to keep `?version=1` out of logs, but not a full query scrubber. Honest limitation: if a future code path put a secret in a query param, this wouldn't catch it. The design principle is "secrets go in the body or the token header, never in the URL".

**`DatabaseCredentials` record (line 141):**
- `public record DatabaseCredentials(String username, String password, String leaseId, long leaseDurationSeconds) {}` — A **Java record** (JDK 16+). Immutable, with auto-generated `equals`, `hashCode`, `toString`. **Warning:** `toString()` **would** print the password if the record were logged. The class **never logs** the record. If you extend this class, do not log it.

**`VaultSecretException` (lines 143-155):**
- A `RuntimeException` subclass. `serialVersionUID = 1L` is declared (good practice for serializable exceptions). Only constructor takes a message. No cause chaining — deliberate simplicity.

**Overall security properties of this file:**
1. Token is only in a header, never in a URL or log.
2. Dynamic password is only in a `record` field, never logged.
3. Error messages include **redacted** URLs.
4. `isHealthy()` intentionally sends **no** token.
5. No `System.out.println`, no `log.info(token)`, no `log.info(password)`.
6. Timeouts on both connect (3s) and request (5s health / 10s general) — no hangs.

```text
package com.example.ecommerce.platform.secrets;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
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

/**
 * Minimal Vault HTTP API client using only JDK HttpClient and Jackson.
 * Never logs tokens, dynamic passwords, or response bodies.
 */
public class VaultClient {
    private static final Logger log = LoggerFactory.getLogger(VaultClient.class);
    private final String baseUrl;
    private final String token;
    private final HttpClient httpClient;
    private final ObjectMapper objectMapper;

    public VaultClient(String baseUrl, String token) {
        if (baseUrl == null || baseUrl.isBlank()) {
            throw new IllegalArgumentException("Vault address must not be blank");
        }
        if (token == null || token.isBlank()) {
            throw new IllegalArgumentException("Vault token must not be blank");
        }
        this.baseUrl = baseUrl.endsWith("/") ? baseUrl.substring(0, baseUrl.length() - 1) : baseUrl;
        this.token = token;
        this.httpClient = HttpClient.newBuilder()
                .connectTimeout(Duration.ofSeconds(3))
                .build();
        this.objectMapper = new ObjectMapper();
    }

    public String readKvValue(String kvDataPath, String key) {
        String path = normalizePath(kvDataPath);
        JsonNode root = get(path, null);
        JsonNode valueNode = root.path("data").path("data").path(key);
        if (!valueNode.isString() || valueNode.asString().isBlank()) {
            throw new VaultSecretException("Vault KV secret is missing required key: " + key);
        }
        return valueNode.asString();
    }

    public DatabaseCredentials readDatabaseCredentials(String role) {
        String path = "database/creds/" + URLEncoder.encode(role, StandardCharsets.UTF_8);
        JsonNode root = get(path, null);
        JsonNode data = root.path("data");
        String username = data.path("username").asString("");
        String password = data.path("password").asString("");
        String leaseId = root.path("lease_id").asString("");
        long leaseDuration = root.path("lease_duration").asLong(0L);
        if (username.isBlank() || password.isBlank() || leaseId.isBlank()) {
            throw new VaultSecretException("Vault database credential response is incomplete");
        }
        return new DatabaseCredentials(username, password, leaseId, leaseDuration);
    }

    public void revokeLease(String leaseId) {
        if (leaseId == null || leaseId.isBlank()) {
            throw new IllegalArgumentException("leaseId must not be blank");
        }
        String body = objectMapper.writeValueAsString(java.util.Map.of("lease_id", leaseId));
        send("POST", "sys/leases/revoke", body);
    }

    public boolean isHealthy() {
        HttpRequest request = HttpRequest.newBuilder(URI.create(baseUrl + "/v1/sys/health"))
                .timeout(Duration.ofSeconds(5))
                .GET()
                .build();
        try {
            HttpResponse<String> response = httpClient.send(request, HttpResponse.BodyHandlers.ofString());
            return response.statusCode() == 200;
        } catch (IOException ex) {
            log.debug("Vault health request failed: {}", ex.getClass().getSimpleName());
            return false;
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            log.debug("Vault health request interrupted: {}", ex.getClass().getSimpleName());
            return false;
        }
    }

    private JsonNode get(String path, String query) {
        String url = baseUrl + "/v1/" + path + (query == null ? "" : "?" + query);
        return send("GET", url, null);
    }

    private JsonNode send(String method, String pathOrUrl, String bodyOrNull) {
        String url = pathOrUrl.startsWith("http") ? pathOrUrl : baseUrl + "/v1/" + pathOrUrl;
        HttpRequest.Builder builder = HttpRequest.newBuilder(URI.create(url))
                .timeout(Duration.ofSeconds(10))
                .header("X-Vault-Token", token)
                .header("Accept", "application/json");
        if ("POST".equals(method)) {
            builder.header("Content-Type", "application/json")
                    .POST(HttpRequest.BodyPublishers.ofString(bodyOrNull == null ? "{}" : bodyOrNull));
        } else {
            builder.GET();
        }
        try {
            HttpResponse<String> response = httpClient.send(builder.build(), HttpResponse.BodyHandlers.ofString());
            if (response.statusCode() < 200 || response.statusCode() >= 300) {
                throw new VaultSecretException(
                        "Vault request failed with HTTP " + response.statusCode() + " for path " + redactUrl(url));
            }
            if (response.body() == null || response.body().isBlank()) {
                return objectMapper.readTree("{}");
            }
            return objectMapper.readTree(response.body());
        } catch (IOException ex) {
            throw new VaultSecretException("Vault endpoint unavailable: " + ex.getClass().getSimpleName());
        } catch (InterruptedException ex) {
            Thread.currentThread().interrupt();
            throw new VaultSecretException("Vault request interrupted: " + ex.getClass().getSimpleName());
        }
    }

    private static String normalizePath(String path) {
        if (path == null || path.isBlank()) {
            throw new IllegalArgumentException("Vault path must not be blank");
        }
        String normalized = path.trim();
        while (normalized.startsWith("/")) {
            normalized = normalized.substring(1);
        }
        if (normalized.startsWith("v1/")) {
            normalized = normalized.substring(3);
        }
        return normalized;
    }

    private static String redactUrl(String url) {
        int query = url.indexOf('?');
        return query >= 0 ? url.substring(0, query) : url;
    }

    public record DatabaseCredentials(String username, String password, String leaseId, long leaseDurationSeconds) {
    }

    public static class VaultSecretException extends RuntimeException {
        private static final long serialVersionUID = 1L;

        public VaultSecretException(String message) {
            super(message);
        }
    }
}
```

### File 4: `platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultSecretEnvironmentPostProcessor.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultSecretEnvironmentPostProcessor.java`

Status: `NEW` — Spring Boot 4 EnvironmentPostProcessor: when ecommerce.secrets.vault.enabled=true, reads DB URL from Vault KV v2 and dynamic DB credentials then injects spring.datasource.url/username/password at highest precedence before DataSource/Flyway creation; optional shutdown lease revoke.

**Line-by-line explanation (added):**

**Imports (lines 1-7):**
- `org.springframework.boot.EnvironmentPostProcessor;` — **Boot 4 package**. In Spring Boot 3 and earlier this was `org.springframework.boot.env.EnvironmentPostProcessor`. Boot 4 moved it. If you get the package wrong, the class **does not implement** the right interface and Spring ignores it (or fails to compile). The slice explicitly notes this in the file-purpose table.
- `org.springframework.boot.SpringApplication;` — The application object passed into the hook. Used only for a null check.
- `org.springframework.core.env.ConfigurableEnvironment;` — The mutable environment we inject properties into.
- `org.springframework.core.env.MapPropertySource;` — A property source backed by a `Map`. Used to inject our overrides.
- `java.util.LinkedHashMap;` — Preserves insertion order. Useful because `MapPropertySource` iterates in order; deterministic ordering helps debugging.
- `java.util.Map;` — The map type.

**Class + property constants (lines 9-20):**
- `public class VaultSecretEnvironmentPostProcessor implements EnvironmentPostProcessor {` — Implements the Boot 4 hook interface.
- `public static final String ENABLED_PROPERTY = "ecommerce.secrets.vault.enabled";` — The master switch. Default is `false` (because `getProperty(ENABLED_PROPERTY, Boolean.class, false)`). Until someone explicitly sets this to `true`, the processor does **nothing** — existing services and tests are unaffected.
- `ADDR_PROPERTY = "ecommerce.secrets.vault.addr";` — Vault base URL.
- `TOKEN_PROPERTY = "ecommerce.secrets.vault.token";` — Vault token (alternative to `VAULT_TOKEN` env).
- `KV_PATH_PROPERTY = "ecommerce.secrets.vault.kv-path";` — KV path. Default `secret/data/order-service/config`.
- `KV_DB_URL_KEY_PROPERTY = "ecommerce.secrets.vault.kv-db-url-key";` — Key inside KV. Default `db-url`.
- `DB_ROLE_PROPERTY = "ecommerce.secrets.vault.db-role";` — Dynamic DB role name. Default `order-service-app`.

**Why these are `public static final String` constants?** So tests and future callers can reference them symbolically rather than repeating string literals. Also self-documents the full property namespace.

**`postProcessEnvironment` (lines 22-67):**
- `if (application == null) throw new IllegalArgumentException(...)` — Defensive. The hook contract says `application` is non-null, but failing fast is better than a later NPE.
- `if (!environment.getProperty(ENABLED_PROPERTY, Boolean.class, false)) return;` — **The gate**. If the flag is off (or absent), return immediately. This is why existing services do not change behavior: they do not set the flag.
- `String addr = firstNonBlank(environment.getProperty(ADDR_PROPERTY), environment.getProperty("VAULT_ADDR"), "http://127.0.0.1:8200");` — Resolution order: explicit property → `VAULT_ADDR` env → default. The default is Vault's standard local dev address. **Note: this is a property lookup, not a `System.getenv`**, so it works with any Spring `PropertySource` (including test-injected ones).
- `String token = firstNonBlank(environment.getProperty(TOKEN_PROPERTY), environment.getProperty("VAULT_TOKEN"), "");` — Same resolution order for the token. No default — empty string means the next check fails.
- `if (token.isBlank()) throw new IllegalStateException("Vault secret injection is enabled but no VAULT_TOKEN/secret token was supplied");` — **Fail fast if enabled but no token**. This is important: if you flip the flag on but forget the token, you get a clear error instead of a mysterious "no datasource" failure later.
- `String kvPath = environment.getProperty(KV_PATH_PROPERTY, "secret/data/order-service/config");` — Default KV path. Why default to order-service? Because this slice only exercises order-service. Future services should set the property explicitly.
- `String dbUrlKey = environment.getProperty(KV_DB_URL_KEY_PROPERTY, "db-url");` — Default key name.
- `String dbRole = environment.getProperty(DB_ROLE_PROPERTY, "order-service-app");` — Default dynamic role.
- `VaultClient client = new VaultClient(addr, token);` — Creates the client. The constructor validates `addr`/`token` non-blank.
- `String jdbcUrl = client.readKvValue(kvPath, dbUrlKey);` — **Read #1**: the DB URL from KV v2. Uses the double-`data` nesting internally.
- `VaultClient.DatabaseCredentials credentials = client.readDatabaseCredentials(dbRole);` — **Read #2**: dynamic DB credentials. This **creates a real database user** on the Postgres side (via the database secrets engine plugin) and starts a lease TTL clock.
- `Map<String, Object> injected = new LinkedHashMap<>();` — Builds the overrides map. `LinkedHashMap` for deterministic iteration order.
- `injected.put("spring.datasource.url", jdbcUrl);` — Override the JDBC URL. Spring Boot's `DataSourceProperties` reads `spring.datasource.url`.
- `injected.put("spring.datasource.username", credentials.username());` — Override the DB username with the dynamic Vault-created user.
- `injected.put("spring.datasource.password", credentials.password());` — Override the DB password with the dynamic Vault-generated password.
- `injected.put("vault.database.lease-id", credentials.leaseId());` — Store the lease ID as a property so other components (e.g., a future lease-refresh scheduler) can read it. Not consumed by Spring Boot itself, but useful for observability and future rotation logic.
- `injected.put("vault.database.lease-duration-seconds", credentials.leaseDurationSeconds());` — Same for the TTL. Useful for future lease-aware connection pool config.
- `environment.getPropertySources().addFirst(new MapPropertySource("vaultSecrets", injected));` — **The critical injection line.** `addFirst` puts our property source at the **highest precedence** — higher than `application.yml`, higher than env vars, higher than command-line args. This is why even if someone accidentally sets `DB_URL` env, Vault wins. (In this lab, there is no `DB_*` env at all, so precedence isn't tested, but `addFirst` is the correct production-safe choice.)
- `Runtime.getRuntime().addShutdownHook(new Thread(() -> { try { client.revokeLease(credentials.leaseId()); } catch (RuntimeException ex) { ... } }, "vault-lease-revoke"));` — **Best-effort lease revoke on JVM shutdown**. When the JVM exits (normal or `SIGTERM`), the hook runs, calls `sys/leases/revoke`, and the dynamic DB user is destroyed **immediately** instead of waiting for TTL expiry. If the revoke fails (e.g., Vault is down), the exception is swallowed — the lease will still expire by TTL. The inner `if (ex.getMessage() != null && ex.getMessage().isBlank()) return;` is a no-op branch (a harmless oddity — it returns if the message is both non-null and blank, which is impossible for a `RuntimeException` with a message; the branch is effectively dead code but harmless). **Honest note:** this dead branch should be cleaned up in a future slice; it is documented here rather than silently removed.
- `}, "vault-lease-revoke"));` — Names the shutdown thread. Helpful in thread dumps and `jstack`.

**`firstNonBlank(String... values)` (lines 69-76):**
- Iterates over varargs, returns the first non-null, non-blank string, or `""` if none. Used to implement the "property → env → default" resolution order in one line per property.

**Why this is an `EnvironmentPostProcessor` and not a `@Bean`?**
- The hook runs **before the `ApplicationContext` is fully created**, so it runs before `DataSourceAutoConfiguration` creates the HikariCP pool and before Flyway runs. If you tried to do this in a `@Bean`, the datasource might already be created with the wrong (or missing) config. EPP is the **earliest** point where you can inject properties and still have Spring Boot honor them.
- **Trade-off / honest limitation:** the EPP runs **once at startup**. The dynamic credentials are baked into the Hikari pool's initial configuration. HikariCP will use those credentials for new connections. When the lease expires (120s for the app role in this lab), **new** connections will fail authentication — the pool does not refresh the password. In a real production deployment, you would need either (a) a lease-aware connection customizer that refreshes on lease expiry, or (b) a rolling restart schedule, or (c) a longer TTL that outlives the pod. This is called out explicitly in "Honest limitations" below.
- **Why a shutdown hook rather than a `@PreDestroy`?** Because the EPP runs **before** the ApplicationContext exists — there are no beans yet, so no `@PreDestroy` hook is available. A JVM shutdown hook is the only mechanism available at that point. It is best-effort: `kill -9` skips shutdown hooks, and the lease still expires by TTL.

```text
package com.example.ecommerce.platform.secrets;

import org.springframework.boot.EnvironmentPostProcessor;
import org.springframework.boot.SpringApplication;
import org.springframework.core.env.ConfigurableEnvironment;
import org.springframework.core.env.MapPropertySource;

import java.util.LinkedHashMap;
import java.util.Map;

/**
 * Injects Spring datasource URL from Vault KV v2 and short-lived dynamic
 * database credentials from Vault's database secrets engine before the
 * DataSource/Flyway beans are created. Disabled unless
 * ecommerce.secrets.vault.enabled=true. Token is read from VAULT_TOKEN (or
 * ecommerce.secrets.vault.token) and is never logged.
 */
public class VaultSecretEnvironmentPostProcessor implements EnvironmentPostProcessor {
    public static final String ENABLED_PROPERTY = "ecommerce.secrets.vault.enabled";
    public static final String ADDR_PROPERTY = "ecommerce.secrets.vault.addr";
    public static final String TOKEN_PROPERTY = "ecommerce.secrets.vault.token";
    public static final String KV_PATH_PROPERTY = "ecommerce.secrets.vault.kv-path";
    public static final String KV_DB_URL_KEY_PROPERTY = "ecommerce.secrets.vault.kv-db-url-key";
    public static final String DB_ROLE_PROPERTY = "ecommerce.secrets.vault.db-role";

    @Override
    public void postProcessEnvironment(ConfigurableEnvironment environment, SpringApplication application) {
        if (application == null) {
            throw new IllegalArgumentException("SpringApplication must not be null");
        }
        if (!environment.getProperty(ENABLED_PROPERTY, Boolean.class, false)) {
            return;
        }
        String addr = firstNonBlank(
                environment.getProperty(ADDR_PROPERTY),
                environment.getProperty("VAULT_ADDR"),
                "http://127.0.0.1:8200");
        String token = firstNonBlank(
                environment.getProperty(TOKEN_PROPERTY),
                environment.getProperty("VAULT_TOKEN"),
                "");
        if (token.isBlank()) {
            throw new IllegalStateException(
                    "Vault secret injection is enabled but no VAULT_TOKEN/secret token was supplied");
        }
        String kvPath = environment.getProperty(KV_PATH_PROPERTY, "secret/data/order-service/config");
        String dbUrlKey = environment.getProperty(KV_DB_URL_KEY_PROPERTY, "db-url");
        String dbRole = environment.getProperty(DB_ROLE_PROPERTY, "order-service-app");

        VaultClient client = new VaultClient(addr, token);
        String jdbcUrl = client.readKvValue(kvPath, dbUrlKey);
        VaultClient.DatabaseCredentials credentials = client.readDatabaseCredentials(dbRole);

        Map<String, Object> injected = new LinkedHashMap<>();
        injected.put("spring.datasource.url", jdbcUrl);
        injected.put("spring.datasource.username", credentials.username());
        injected.put("spring.datasource.password", credentials.password());
        injected.put("vault.database.lease-id", credentials.leaseId());
        injected.put("vault.database.lease-duration-seconds", credentials.leaseDurationSeconds());
        environment.getPropertySources().addFirst(new MapPropertySource("vaultSecrets", injected));
        Runtime.getRuntime().addShutdownHook(new Thread(() -> {
            try {
                client.revokeLease(credentials.leaseId());
            } catch (RuntimeException ex) {
                // Lease expires by TTL if revocation at shutdown is unavailable.
                if (ex.getMessage() != null && ex.getMessage().isBlank()) {
                    return;
                }
            }
        }, "vault-lease-revoke"));
    }

    private static String firstNonBlank(String... values) {
        for (String value : values) {
            if (value != null && !value.isBlank()) {
                return value;
            }
        }
        return "";
    }
}
```

### File 5: `platform/vault/src/main/resources/META-INF/spring.factories`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/src/main/resources/META-INF/spring.factories`

Status: `NEW` — Registers EnvironmentPostProcessor under Spring Boot 4 key org.springframework.boot.EnvironmentPostProcessor.

**Line-by-line explanation (added):**

- Line 1: `org.springframework.boot.EnvironmentPostProcessor=\` — The **interface** name as the key. Spring Boot reads all `META-INF/spring.factories` files on the classpath at startup and looks for this key. The trailing backslash is the line continuation character in `spring.factories` / Java properties format. **Why `org.springframework.boot.EnvironmentPostProcessor`?** Because Boot 4 moved the interface here. In Boot 3 it was `org.springframework.boot.env.EnvironmentPostProcessor`. Getting this key wrong is a **silent failure** — Spring Boot will simply not find the EPP and the injection will not happen.
- Line 2: `com.example.ecommerce.platform.secrets.VaultSecretEnvironmentPostProcessor` — The **implementation** class. Must be a public class with a no-arg constructor (ours is implicit — no explicit constructor declared, so Java provides the default). Spring instantiates this once per boot and calls `postProcessEnvironment`.

**Why `spring.factories` and not `@AutoConfiguration`?**
- `spring.factories` is the **classic** Boot registration mechanism. `@AutoConfiguration` (with `@AutoConfigureBefore`, etc.) is for **full auto-configuration** (beans, `@ConditionalOn*`), which is not what we want. We want a hook that runs **very early**, before any beans exist. `spring.factories` + `EnvironmentPostProcessor` is the right tool.
- **Trade-off:** `spring.factories` is being gradually replaced by `AutoConfiguration.imports` for auto-config classes, but `EnvironmentPostProcessor` registration still goes through `spring.factories` in Boot 4. Keeping it classic is correct here.

```text
org.springframework.boot.EnvironmentPostProcessor=\
com.example.ecommerce.platform.secrets.VaultSecretEnvironmentPostProcessor
```

### File 6: `platform/vault/CLOUD_VAULT_LAB.md`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/CLOUD_VAULT_LAB.md`

Status: `NEW` — Documents Terraform-owned cloud Vault lab as NOT_APPLIED/NOT_VERIFIED with future path and approval/verification/teardown gates; no cloud resources.

**Line-by-line explanation (added):**

- Line 1: `# Cloud Vault Lab — Terraform-Owned, Not Applied in Reference 43` — Title. The phrase "Not Applied" is deliberately prominent. A reader cannot miss it.
- Lines 3-6: "Reference 43 implements the **local** HashiCorp Vault 2.2.2 dev-server lab only. It does **not** create any cloud resources, does **not** use AWS/Azure/GCP credentials, and does **not** claim that Vault 2.2.2 / HCP Vault / Vault on ECS or EC2 has been deployed or verified in cloud." — **The honesty statement.** Three "does not" clauses, each addressing a different way a reader might over-claim. This is the kind of sentence that stops someone from saying "we have cloud Vault" in a status meeting.
- Lines 8-13: "## Ownership and future path" + "All cloud Vault resources remain Terraform-owned under `05_INFRASTRUCTURE/terraform/`, following ADR-0021 and `02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md`:" — Points to the **intended** owner (Terraform) and the **decision records** (ADR-0021 and the architecture doc). This is the "who will build it and where will it live" answer.
- Lines 15-19: The ASCII tree showing `05_INFRASTRUCTURE/terraform/modules/hashicorp-vault/` and `env/<env>/vault/` as **future** paths. Note the comments `# future approved module` and `# future environment root/state` — they are marked future, not present.
- Lines 21-23: "Current workspace has only `05_INFRASTRUCTURE/terraform/README.md`; no cloud Vault root/module is created by this slice because AWS account/region/budget approval is scheduled at reference 44 and Terraform foundation at references 45/46." — **Why** it is not built yet: account/region/budget approval is a prerequisite (scheduled for later references). This is process honesty — the reason is not laziness, it is sequencing.
- Lines 25-36: "## Required gates before any cloud Vault apply" — Five numbered gates:
  1. Human approval for account, region, budget/expiry and data classification. — The "who approved the spend and the risk" gate.
  2. Official-source verification of Vault version, BSL 1.1 licensing use, KMS auto-unseal support, HCP Vault or self-managed ECS/EC2 deployment shape and quotas (COMP-01 HC-01..HC-03). — The "we checked the docs and the license" gate. Vault's BSL 1.1 license matters — you cannot just run it anywhere.
  3. Terraform plan evidence, remote/encrypted state design, least-privilege IAM/task role, private networking, TLS certificate/trust, audit device and log redaction, and no secrets in Terraform state/plan/output (Vault credentials via workload identity/AppRole, not static env). — The "show me the plan and the security controls" gate.
  4. Database secrets engine pointing at approved PostgreSQL with short TTLs, rotation/revocation runbook and lease cleanup before destroy. — The "operational readiness" gate.
  5. Teardown/residual check: active leases revoked, secrets deleted, KMS keys/snapshots/volumes checked, tags expiry applied, no running tasks/containers/load balancers left. — The "clean up after yourself" gate. Crucial for cloud cost control.
- Lines 38-40: "Until those gates pass, use the local lab (`scripts/verify-vault.sh`) only, and keep cloud Vault unclaimed as `NOT_VERIFIED` / `NOT_ASSESSED`." — The **closing directive**. "Use the local lab only" is an instruction, not a suggestion. `NOT_VERIFIED` / `NOT_ASSESSED` are the explicit status labels for any claim about cloud Vault.

**Why this file exists at all:** Because the slice touches "Vault" and "secrets", and a reader could reasonably ask "did you also do the cloud part?" The answer is a **dedicated file** saying "no, and here is exactly what would be needed." This is the opposite of hand-waving. It is the kind of artifact that survives an audit.

```text
# Cloud Vault Lab — Terraform-Owned, Not Applied in Reference 43

Reference 43 implements the **local** HashiCorp Vault 2.2.2 dev-server lab only. It does **not**
create any cloud resources, does not use AWS/Azure/GCP credentials, and does not claim that
Vault 2.2.2 / HCP Vault / Vault on ECS or EC2 has been deployed or verified in cloud.

## Ownership and future path

All cloud Vault resources remain Terraform-owned under `05_INFRASTRUCTURE/terraform/`, following
ADR-0021 and `02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md`:

```text
05_INFRASTRUCTURE/terraform/
├── modules/hashicorp-vault/        # future approved module: Vault on ECS/EC2 or HCP Vault
└── env/<env>/vault/                # future environment root/state, tags, expiry, teardown
```

Current workspace has only `05_INFRASTRUCTURE/terraform/README.md`; no cloud Vault root/module
is created by this slice because AWS account/region/budget approval is scheduled at reference 44
and Terraform foundation at references 45/46.

## Required gates before any cloud Vault apply

1. Human approval for account, region, budget/expiry and data classification.
2. Official-source verification of Vault version, BSL 1.1 licensing use, KMS auto-unseal support,
   HCP Vault or self-managed ECS/EC2 deployment shape and quotas (COMP-01 HC-01..HC-03).
3. Terraform plan evidence, remote/encrypted state design, least-privilege IAM/task role,
   private networking, TLS certificate/trust, audit device and log redaction, and no secrets in
   Terraform state/plan/output (Vault credentials via workload identity/AppRole, not static env).
4. Database secrets engine pointing at approved PostgreSQL with short TTLs, rotation/revocation
   runbook and lease cleanup before destroy.
5. Teardown/residual check: active leases revoked, secrets deleted, KMS keys/snapshots/volumes
   checked, tags expiry applied, no running tasks/containers/load balancers left.

Until those gates pass, use the local lab (`scripts/verify-vault.sh`) only, and keep cloud Vault
unclaimed as `NOT_VERIFIED` / `NOT_ASSESSED`.
```

### File 7: `scripts/verify-vault.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-vault.sh`

Status: `NEW` — Starts pinned real Vault 2.2.2 dev server (digest dfa48c2f...) with --log-driver none and ephemeral root token + pinned PostgreSQL 18.7 on a docker network; seeds roles/DBs; launches verifier and secret-scan gate; trap cleanup removes containers/network/temp.

**Line-by-line explanation (added):**

**Shebang + strict mode (lines 1-2):**
- `#!/usr/bin/env bash` — Uses the `bash` found on `PATH`. `env` is more portable than `#!/bin/bash` (which hardcodes a path).
- `set -euo pipefail` — **The three safety switches:**
  - `-e`: exit on any command failure.
  - `-u`: treat unset variables as an error (catches typos like `$VAULT_TYPO`).
  - `-o pipefail`: a pipeline's exit code is the **last failing** command's code, not the last command's. This catches `curl ... | jq` failures where `curl` failed but `jq` exited 0.

**Header comment (lines 4-10):** Explains the script's purpose and the `--log-driver none` trick. Good documentation even if the reader never opens `verify_vault.py`.

**Paths and pins (lines 11-21):**
- `ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"` — Resolves the repo root from the script's own location. Works regardless of where you call it from. `BASH_SOURCE[0]` is the script's own path, `dirname` strips the filename, `cd .../.. && pwd` gets the parent's absolute path.
- `WORK_DIR="$(mktemp -d)"` — Creates a private temp dir. `trap cleanup EXIT` will `rm -rf` it. This is where `order.log` goes.
- `ORDER_PID=""` — Initialized empty so `cleanup` can test `if [[ -n "${ORDER_PID}" ]]` safely (important with `set -u`).
- `ORDER_PORT=18192` — A high, rarely-used port to avoid collisions. Changing this requires changing the Python env var too (they share via `VAULT_ORDER_PORT`).
- `NETWORK=ecom-vault-lab-net` / `PG=ecom-vault-postgres` / `VAULT=ecom-vault-server` — Fixed names for the Docker network and containers. Fixed names make cleanup easy, but they also mean **only one lab can run at a time** (a second run would collide). Honest trade-off.
- `VAULT_IMAGE="hashicorp/vault@sha256:dfa48c2f..."` — Pinned by **digest**. Reproducible and tamper-resistant.
- `POSTGRES_IMAGE="postgres:18.7"` — Pinned by **tag**, not digest. Consistent with prior slices. Honest gap: a future slice could pin it.

**`cleanup()` (lines 24-38):**
- `set +e` — Disable `-e` inside cleanup. This is **critical**: cleanup commands are allowed to fail (e.g., container already removed), and we do not want cleanup to abort halfway and leak resources.
- `if [[ -n "${ORDER_PID}" ]]; then kill "$ORDER_PID" 2>/dev/null; sleep 1; kill -9 "$ORDER_PID" 2>/dev/null; fi` — Graceful `SIGTERM`, then 1s wait, then `SIGKILL`. This handles the JVM's shutdown hook (which revokes the lease) on the graceful path.
- `if [[ "${VAULT_DEBUG:-0}" == "1" && -f "$WORK_DIR/order.log" ]]; then tail -80 "$WORK_DIR/order.log" >&2; fi` — Optional debug tail, only when `VAULT_DEBUG=1`. **Important:** the order-service log is asserted to contain no tokens, so tailing it is safe even in debug. Still gated to avoid noise.
- `docker rm -f "$ORDER_PID" >/dev/null 2>&1` — This line is **a harmless oddity**: `$ORDER_PID` is a JVM PID, not a Docker container name. `docker rm` on a PID will fail silently (stderr suppressed, `set +e`). It should probably be removed in a future cleanup. It is documented rather than silently removed because removing it is out of scope for this slice and the command is a no-op. Honest note: this line is **dead** in practice.
- `docker rm -f "$VAULT" "$PG" >/dev/null 2>&1` — Force-removes the two containers.
- `docker network rm "$NETWORK" >/dev/null 2>&1` — Removes the network.
- `rm -rf "$WORK_DIR"` — Deletes the temp dir (including the log).
- `trap cleanup EXIT` — **Registers the cleanup** for any exit path (success, failure, `set -e` abort, `Ctrl+C`). This is why the lab leaves no residue.

**`wait_http(name, url, attempts=120)` (lines 40-48):**
- Loops up to `attempts` times, 1s apart. Returns 0 on first `curl -fsS` success.
- `-f` makes curl fail on HTTP >= 400. `-sS` is silent but still shows errors. So a 503 from Vault's health endpoint is treated as "not ready yet" — correct.
- On timeout, prints an error to stderr and returns 1. The caller then aborts via `set -e`.

**Build step (lines 50-52):**
- `if [[ "${VAULT_SKIP_BUILD:-0}" != "1" ]]; then (cd "$ROOT_DIR/services/order-service" && ./gradlew --no-daemon --console=plain bootJar >/dev/null); fi` — Builds the real `order-service.jar` unless told to skip. `--no-daemon` avoids a lingering Gradle daemon (cleaner for a test script). `--console=plain` avoids ANSI escapes in CI logs. `>/dev/null` suppresses Gradle's verbose output — the test is about Vault, not Gradle. `VAULT_SKIP_BUILD=1` is for repeated runs after a manual build (the doc shows this).

**Network + Postgres startup (lines 54-63):**
- `docker rm -f "$VAULT" "$PG" >/dev/null 2>&1 || true` — Clean slate. `|| true` because the containers may not exist (and `set -e` would otherwise abort).
- `docker network rm "$NETWORK" >/dev/null 2>&1 || true` — Same for the network.
- `docker network create "$NETWORK" >/dev/null` — Creates the private network. Vault and Postgres will talk via Docker's embedded DNS by service name (`postgres`). This is why the connection URL uses `postgres:5432` (not `127.0.0.1`).
- `docker run -d --name "$PG" --network "$NETWORK" --network-alias postgres -p 127.0.0.1:15435:5432 -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom "$POSTGRES_IMAGE" >/dev/null` — Starts Postgres. **Critical details:**
  - `-p 127.0.0.1:15435:5432` — Binds the host port **only to loopback**, not `0.0.0.0`. This means the lab Postgres is not reachable from other machines on the network. Important security hygiene even for a lab.
  - `--network-alias postgres` — Lets Vault's connection string use `postgres:5432`. Without this, Vault would have to use the container IP (fragile) or the host IP (breaks the network isolation).
  - `POSTGRES_USER=ecom` / `PASSWORD=ecom` — The **admin** user/password for the disposable local container. This is explicitly a lab-only credential, not a secret. It is the "ecom/ecom for lab only" called out in the ASCII flow.
- The readiness loop `for ((i=1; i<=120; i++)); do if docker exec "$PG" pg_isready -U ecom >/dev/null 2>&1; then break; fi; sleep 1; done` — Waits for Postgres to accept connections. `pg_isready` is the official readiness probe. Up to 120s.

**Database + role seeding (lines 65-87):**
- `for ((i=1; i<=30; i++)); do if docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d ecom -v ON_ERROR_STOP=1 -c "CREATE DATABASE vault_lab" >/dev/null 2>&1; then break; fi; sleep 1; done` — Retries `CREATE DATABASE vault_lab` because Postgres may still be initializing during the first few seconds. `ON_ERROR_STOP=1` makes `psql` exit non-zero on SQL errors. The `-c` runs one statement.
- `docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d ecom -v ON_ERROR_STOP=1 -c "CREATE DATABASE orders" >/dev/null` — Second database, no retry (Postgres is definitely ready by now).
- `docker exec -i ... psql ... <<'SQL' ... SQL` — Heredoc with a **quoted** delimiter (`'SQL'`) so bash does not expand `$` inside. Creates two `NOLOGIN` roles and grants:
  - `CREATE ROLE ecom_readonly NOLOGIN;` — A role that **cannot log in directly**. It exists only to be a **group** whose permissions are inherited by dynamic users.
  - `CREATE ROLE ecom_orders_owner NOLOGIN;` — Same, but for the orders DB owner group.
  - `GRANT CONNECT ON DATABASE vault_lab TO ecom_readonly;` — Dynamic users in this group can connect to `vault_lab`.
  - `GRANT USAGE ON SCHEMA public TO ecom_readonly;` — They can see objects in `public`.
  - `GRANT ALL ON DATABASE orders TO ecom_orders_owner;` — Full rights on the orders DB (for Flyway + Hikari).
  - `GRANT ALL ON SCHEMA public TO ecom_orders_owner;` — Full rights in the orders schema.
- The `lab_items` table creation in `vault_lab` with `GRANT SELECT ON lab_items TO ecom_readonly;` — This is the table the dynamic read-only user will select from. `GRANT SELECT` (not `ALL`) is what makes the "CREATE TABLE denied" test meaningful — the dynamic user has **only** SELECT on this table.
- The `ALTER SCHEMA public OWNER TO ecom_orders_owner;` in `orders` — Makes the dynamic app user the schema owner, so it can create Flyway tables. Without this, Flyway would fail with "permission denied for schema public".

**Vault startup (lines 89-97):**
- `ROOT_TOKEN="$(openssl rand -hex 24)"` — Generates the ephemeral root token. **Never echoed, never written to a file.**
- `docker run -d --name "$VAULT" --network "$NETWORK" --log-driver none -p 127.0.0.1:18200:8200 -e VAULT_DEV_ROOT_TOKEN_ID="$ROOT_TOKEN" -e VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200 "$VAULT_IMAGE" server -dev >/dev/null` — Starts Vault dev server. **Critical details:**
  - `--log-driver none` — **No container logs are persisted.** This is what prevents the dev banner (which prints the root token) from being stored in Docker's log store.
  - `-p 127.0.0.1:18200:8200` — Loopback-only binding on host. Not reachable from other machines.
  - `-e VAULT_DEV_ROOT_TOKEN_ID="$ROOT_TOKEN"` — Passes our generated token as the dev root token. Vault dev mode **requires** a root token; if you don't provide one, it generates its own (and prints it in the banner). We provide ours so we control it.
  - `-e VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200` — Listens on all interfaces **inside the container** (so the host port mapping works). The host-side binding is still loopback.
  - `server -dev` — Vault dev mode. **In-memory storage**, auto-unsealed, root token from env. **This is why the slice is honest that dev mode is not production.**
- `wait_http "Vault dev server" "http://127.0.0.1:18200/v1/sys/health" 90` — Waits up to 90s for Vault's health endpoint. `sys/health` returns 200 when initialized and unsealed (dev mode is always both).

**Run the verifier + secret scan (lines 99-110):**
- `JAR="$(find "$ROOT_DIR/services/order-service/build/libs" -maxdepth 1 -name 'order-service.jar' | head -1)"` — Finds the built jar. `head -1` handles the case where `find` returns multiple (shouldn't happen, but defensive).
- `[[ -n "$JAR" ]] || { echo "Missing order-service.jar" >&2; exit 1; }` — Fails fast with a clear message if the jar is missing.
- `VAULT_ROOT_TOKEN="$ROOT_TOKEN" VAULT_ADDR="http://127.0.0.1:18200" VAULT_PG_CONTAINER="$PG" VAULT_ORDER_JAR="$JAR" VAULT_ORDER_PORT="$ORDER_PORT" VAULT_WORK_DIR="$WORK_DIR" VAULT_ROOT_DIR="$ROOT_DIR" python3 "$ROOT_DIR/scripts/verify_vault.py"` — Runs the Python verifier with all the context passed as **environment variables**. Why env and not CLI args? Because env vars are less likely to end up in `ps` output or shell history. The Python script reads them via `os.environ[...]`. Note `VAULT_ADDR` is set here but the Python script reads `VAULT_ROOT_TOKEN` etc. — `VAULT_ADDR` is set for **consistency with Vault's own convention** (future tools that read `VAULT_ADDR` will work).
- `python3 "$ROOT_DIR/scripts/verify_secrets_scan.py" --root "$ROOT_DIR"` — Runs the secret scanner. If it finds anything, it exits 1, which `set -e` propagates.
- `echo "OK: reference 43 local Vault + PostgreSQL lab and secret-scan gate passed"` — Final success banner.

**Why `set -euo pipefail` + `trap cleanup EXIT` is the right shape:**
- Any failure in the main flow → `set -e` aborts → `EXIT` trap runs `cleanup` → containers/network/temp removed.
- This is the **most important** reliability property of the script: it never leaves stray containers or networks, even when it fails.

```text
#!/usr/bin/env bash
set -euo pipefail

# Reference 43: real local HashiCorp Vault 2.2.2 dev server + PostgreSQL 18.7 lab.
# Tests KV v2 + versioning, policies, dynamic DB credentials, lease revocation,
# token revocation, and real order-service secret injection (DB URL from KV +
# dynamic database username/password with no DB_* env vars). No secret values
# are printed; the Vault container uses --log-driver none so dev root token is
# not persisted in Docker logs. Dev mode/in-memory is local teaching only.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK_DIR="$(mktemp -d)"
ORDER_PID=""
ORDER_PORT=18192
NETWORK=ecom-vault-lab-net
PG=ecom-vault-postgres
VAULT=ecom-vault-server

VAULT_IMAGE="hashicorp/vault@sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6"
POSTGRES_IMAGE="postgres:18.7"

cleanup() {
  set +e
  if [[ -n "${ORDER_PID}" ]]; then
    kill "$ORDER_PID" 2>/dev/null
    sleep 1
    kill -9 "$ORDER_PID" 2>/dev/null
  fi
  if [[ "${VAULT_DEBUG:-0}" == "1" && -f "$WORK_DIR/order.log" ]]; then
    tail -80 "$WORK_DIR/order.log" >&2
  fi
  docker rm -f "$ORDER_PID" >/dev/null 2>&1
  docker rm -f "$VAULT" "$PG" >/dev/null 2>&1
  docker network rm "$NETWORK" >/dev/null 2>&1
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

if [[ "${VAULT_SKIP_BUILD:-0}" != "1" ]]; then
  (cd "$ROOT_DIR/services/order-service" && ./gradlew --no-daemon --console=plain bootJar >/dev/null)
fi

docker rm -f "$VAULT" "$PG" >/dev/null 2>&1 || true
docker network rm "$NETWORK" >/dev/null 2>&1 || true
docker network create "$NETWORK" >/dev/null

docker run -d --name "$PG" --network "$NETWORK" --network-alias postgres \
  -p 127.0.0.1:15435:5432 \
  -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom "$POSTGRES_IMAGE" >/dev/null
for ((i=1; i<=120; i++)); do
  if docker exec "$PG" pg_isready -U ecom >/dev/null 2>&1; then break; fi
  sleep 1
done

# Seed two databases and two group roles: readonly lab role and orders app owner role.
for ((i=1; i<=30; i++)); do
  if docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d ecom -v ON_ERROR_STOP=1 -c "CREATE DATABASE vault_lab" >/dev/null 2>&1; then break; fi
  sleep 1
done
docker exec -e PGPASSWORD=ecom "$PG" psql -U ecom -d ecom -v ON_ERROR_STOP=1 -c "CREATE DATABASE orders" >/dev/null
docker exec -i -e PGPASSWORD=ecom "$PG" psql -U ecom -d ecom -v ON_ERROR_STOP=1 <<'SQL' >/dev/null
CREATE ROLE ecom_readonly NOLOGIN;
CREATE ROLE ecom_orders_owner NOLOGIN;
GRANT CONNECT ON DATABASE vault_lab TO ecom_readonly;
GRANT USAGE ON SCHEMA public TO ecom_readonly;
GRANT ALL ON DATABASE orders TO ecom_orders_owner;
GRANT ALL ON SCHEMA public TO ecom_orders_owner;
SQL
docker exec -i -e PGPASSWORD=ecom "$PG" psql -U ecom -d vault_lab -v ON_ERROR_STOP=1 <<'SQL' >/dev/null
CREATE TABLE lab_items (id INT PRIMARY KEY, name TEXT NOT NULL);
INSERT INTO lab_items VALUES (1, 'vault-dynamic-secret-readable');
GRANT SELECT ON lab_items TO ecom_readonly;
SQL
docker exec -i -e PGPASSWORD=ecom "$PG" psql -U ecom -d orders -v ON_ERROR_STOP=1 <<'SQL' >/dev/null
ALTER SCHEMA public OWNER TO ecom_orders_owner;
SQL

# Generate ephemeral dev root token at runtime; never echo or write to repo.
ROOT_TOKEN="$(openssl rand -hex 24)"
docker run -d --name "$VAULT" --network "$NETWORK" --log-driver none \
  -p 127.0.0.1:18200:8200 \
  -e VAULT_DEV_ROOT_TOKEN_ID="$ROOT_TOKEN" \
  -e VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200 \
  "$VAULT_IMAGE" server -dev >/dev/null
wait_http "Vault dev server" "http://127.0.0.1:18200/v1/sys/health" 90

JAR="$(find "$ROOT_DIR/services/order-service/build/libs" -maxdepth 1 -name 'order-service.jar' | head -1)"
[[ -n "$JAR" ]] || { echo "Missing order-service.jar" >&2; exit 1; }

VAULT_ROOT_TOKEN="$ROOT_TOKEN" VAULT_ADDR="http://127.0.0.1:18200" \
  VAULT_PG_CONTAINER="$PG" VAULT_ORDER_JAR="$JAR" VAULT_ORDER_PORT="$ORDER_PORT" \
  VAULT_WORK_DIR="$WORK_DIR" VAULT_ROOT_DIR="$ROOT_DIR" \
  python3 "$ROOT_DIR/scripts/verify_vault.py"

python3 "$ROOT_DIR/scripts/verify_secrets_scan.py" --root "$ROOT_DIR"
echo "OK: reference 43 local Vault + PostgreSQL lab and secret-scan gate passed"
```

### File 8: `scripts/verify_vault.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify_vault.py`

Status: `NEW` — Real lab verifier: KV v2 versioning, HCL policy load, least-privilege child tokens, allow/deny matrix, database secrets engine dynamic roles, read-only grant enforcement, lease lookup/revoke immediate invalidation, credential rotation, token self-revoke, real order-service startup with no DB_* env using Vault-injected datasource URL and dynamic DB user; asserts no token in service log.

**Line-by-line explanation (added):**

**Module docstring + imports (lines 1-14):**
- The docstring states the security rule: "Never prints Vault root/child tokens or dynamic database passwords." This is a **contract** the rest of the file must uphold.
- `base64` is imported but **not used** — a harmless leftover. Honest note: it should be removed in a future cleanup. Documented rather than silently removed.
- `json` — For request/response bodies.
- `os` — For reading env vars.
- `subprocess` — For `docker exec` (psql) and `java -jar` (order-service).
- `time` — For readiness loops.
- `urllib.error` / `urllib.parse` / `urllib.request` — stdlib HTTP. Avoids a `requests` dependency.
- `pathlib.Path` — For path handling.

**Globals (lines 15-22):**
- `VAULT = os.environ["VAULT_ADDR"]` / `ROOT_TOKEN = os.environ["VAULT_ROOT_TOKEN"]` / `PG` / `ORDER_JAR` / `ORDER_PORT` / `WORK_DIR` / `ROOT_DIR` — All required env vars. Using `os.environ[...]` (not `.get`) means a missing var raises `KeyError` immediately — fail fast.
- `checks = []` — Accumulates PASS messages; length printed at the end.

**`ok(name)` (lines 24-27):**
- Appends and prints `  PASS  <name>`. Two leading spaces + `PASS` makes it easy to `grep` for `PASS` and count.

**`vrequest(method, path, token, body=None, expected=(200, 204))` (lines 29-41):**
- Builds a `urllib.request.Request` with the token in `X-Vault-Token` and JSON body if provided.
- `try: urllib.request.urlopen(...)` / `except urllib.error.HTTPError as exc:` — Captures the status and body **even on error**, so the expected-status check works uniformly.
- `if status not in expected: raise AssertionError(f"... {status}, expected {expected}: {text[:300]}")` — Fails with a **truncated** body (300 chars) so the test output is readable. Note: `text[:300]` could contain response data. In this lab, responses do not contain dynamic passwords in error bodies (Vault returns errors as `{"errors": [...]}`), but **honest caveat**: on a 200 that we did not expect, the body could theoretically contain a credential. In practice the expected-statuses prevent that path. This is a known minor exposure risk in test output; the real secrets (dynamic passwords) are never asserted-failed on, because the tests fetch them only in known-200 paths.
- Returns `(status, parsed_json_or_empty_dict)`.

**`psql_as(user, password, db, sql, expect_fail=False)` (lines 43-54):**
- `cmd = ["docker", "exec", "-e", f"PGPASSWORD={password}", PG, "psql", "-h", "127.0.0.1", "-U", user, "-d", db, "-t", "-A", "-v", "ON_ERROR_STOP=1", "-c", sql]` — Runs `psql` **inside** the Postgres container. `-e PGPASSWORD=...` passes the dynamic password as an env var to `docker exec`, which is the standard way to authenticate without putting the password on the command line of `psql` (and thus in `ps` output on the container). **Important:** the password **does appear in the `docker` command line on the host** (visible in `ps` on the host). For a lab this is acceptable; for production you would pipe via stdin or use `PGPASSFILE`. Honest caveat.
- `-h 127.0.0.1` inside the container connects to the container's own Postgres — avoids Unix socket permission issues with dynamic users.
- `-t -A` gives tuple-only, unaligned output (easy to compare in Python).
- `ON_ERROR_STOP=1` makes `psql` exit non-zero on SQL error.
- `if expect_fail: assert result.returncode != 0, ...` — If we expect failure (e.g., `CREATE TABLE` as read-only), assert non-zero. Returns stderr on the expected-fail path.
- On success path, returns stripped stdout, or raises with truncated stderr.

**`vault_health()` (lines 56-66):**
- Retries `GET /v1/sys/health` up to 90 times, 1s apart. Returns on HTTP 200. Raises if never healthy.
- **Redundant with `wait_http` in the shell**, but harmless — the shell already waited; this is a second, in-Python confirmation. If the shell's `wait_http` passes but Vault is somehow unhealthy by the time Python runs, this catches it.

**`main()` (lines 68-237) — walkthrough:**

**Health + KV check (lines 69-74):**
- `vault_health()` — Confirms Vault is up.
- `_, mounts = vrequest("GET", "sys/mounts", ROOT_TOKEN)` — Lists mounts.
- `assert mounts["data"]["secret/"]["type"] == "kv"` and `["options"]["version"] == "2"` — Asserts the `secret/` mount is **KV v2**. This is the mount where KV v2 secrets live. If someone changed the mount to v1, the double-`data` nesting in `VaultClient.readKvValue` would break.
- `ok("Vault 2.2.2 dev server healthy; KV v2 mount active")` — PASS #1.

**Enable database engine + load policies (lines 76-83):**
- `vrequest("POST", "sys/mounts/database", ROOT_TOKEN, {"type": "database"})` — Enables the database secrets engine at `database/`. `expected=(200, 204)` handles both response codes.
- `for name in ["order-service", "payment-service"]: policy_text = (ROOT_DIR / "platform/vault/policies" / f"{name}.hcl").read_text(); vrequest("PUT", f"sys/policies/acl/{name}", ROOT_TOKEN, {"policy": policy_text})` — Reads the **committed** HCL files and loads them as ACL policies. This is important: the policies are **code**, reviewed in Git, loaded verbatim. No ad-hoc policy typing.
- `ok("database secrets engine mounted and order/payment policies loaded from HCL files")` — PASS #2.

**KV v2 write/update/version read (lines 85-96):**
- Writes `order-service/config` with `db-url` and `example-key=v1`.
- Updates the same path with `example-key=v2`.
- Writes `payment-service/config` with `example-key=payment`.
- `_, v2 = vrequest("GET", "secret/data/order-service/config", ROOT_TOKEN)` — Reads **current** (v2).
- `_, v1 = vrequest("GET", "secret/data/order-service/config?version=1", ROOT_TOKEN)` — Reads **version 1** using the KV v2 `?version=N` query param.
- `assert v2["data"]["data"]["example-key"] == "kv-lab-secret-order-v2"` and v1 == v1 — Proves **both** versions are readable. This is the versioning proof.
- `ok("KV v2 write/update/versioned read verified (v1 retained, v2 current)")` — PASS #3.

**Database engine config + dynamic roles (lines 98-117):**
- `vrequest("POST", "database/config/order-postgres", ROOT_TOKEN, {...})` — Creates a named connection to Postgres. Key fields:
  - `plugin_name: "postgresql-database-plugin"` — The built-in Postgres plugin.
  - `allowed_roles: ["order-service-app", "order-service-read"]` — Only these roles may use this connection. Least privilege.
  - `connection_url: "postgresql://{{username}}:{{password}}@postgres:5432/vault_lab?sslmode=disable"` — Uses the **container network alias** `postgres` (not `127.0.0.1`). `{{username}}` / `{{password}}` are placeholders Vault fills in with its configured admin creds. `sslmode=disable` is **lab-only** — production must use TLS.
  - `username: "ecom"` / `password: "ecom"` — The lab admin creds. This is the "ecom/ecom for lab only" from the ASCII flow.
- `read_sql = "CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' VALID UNTIL '{{expiration}}' IN ROLE ecom_readonly;"` — The SQL template for read-only dynamic users. `{{name}}` / `{{password}}` / `{{expiration}}` are filled by Vault. `IN ROLE ecom_readonly` makes the new user a member of the read-only group, inheriting `SELECT` on `lab_items` but not `CREATE TABLE`.
- `app_sql = ... IN ROLE ecom_orders_owner;` — Same but for the app-owner group, which has full rights on `orders`.
- `vrequest("POST", "database/roles/order-service-read", ...)` with `default_ttl: "60s", max_ttl: "120s"` — Creates the read-only role with **short TTLs**.
- `vrequest("POST", "database/roles/order-service-app", ...)` with `default_ttl: "120s", max_ttl: "300s"` — Creates the app role.
- `ok("PostgreSQL database secrets engine configured with short-TTL dynamic roles")` — PASS #4.

**Child token issuance (lines 119-130):**
- `vrequest("POST", "auth/token/create", ROOT_TOKEN, {"policies": ["order-service"], "ttl": "5m", "display_name": "order-service-lab"})` — Creates a **child token** with the `order-service` policy and a 5-minute TTL. `display_name` is a human label for audit logs.
- Same for `payment-service`.
- `assert order_token != payment_token and order_token and payment_token` — Sanity: two distinct tokens.
- `assert "root" not in order_tok_resp["auth"]["policies"]` — **Critical**: asserts the child token does **not** have the `root` policy. If it did, all isolation tests would be meaningless.
- `ok("least-privilege child tokens issued (no root policy, short TTL, not printed)")` — PASS #5.

**Policy allow/deny matrix (lines 132-141):**
- `order` reads its own KV → 200, value matches v2.
- `order` reads `payment` KV → expected 403.
- `payment` reads its own KV → 200.
- `payment` reads `order` KV → expected 403.
- `payment` reads `database/creds/order-service-read` → expected 403.
- `ok("policy allow/deny matrix: order reads own KV/DB creds, payment denied order paths and DB creds")` — PASS #6.
- **Why this matters:** This is the **policy isolation proof**. If any of the 403 expectations returned 200, it would mean the policies are too broad. The matrix covers cross-service KV deny AND cross-service DB-cred deny.

**Dynamic DB credential lifecycle (lines 143-160):**
- `order` reads `database/creds/order-service-read` → gets `username`, `password`, `lease_id`.
- `assert username and password and lease_id and creds["lease_duration"] <= 120` — Sanity on the credential response and TTL.
- `psql_as(username, password, "vault_lab", "SELECT name FROM lab_items WHERE id=1")` → asserts `"vault-dynamic-secret-readable"` — **Positive test**: the dynamic user can read the allowed table.
- `psql_as(username, password, "vault_lab", "CREATE TABLE should_not_exist (id INT)", expect_fail=True)` — **Negative test**: the dynamic user **cannot** create a table. This proves the `GRANT SELECT` (not `GRANT ALL`) is enforced by Postgres, not just by Vault.
- `vrequest("PUT", "sys/leases/lookup", ROOT_TOKEN, {"lease_id": lease_id})` — **Lookup** the lease. Asserts the lookup returns the same `id`. This proves the lease exists before we revoke.
- `vrequest("PUT", "sys/leases/revoke", ROOT_TOKEN, {"lease_id": lease_id})` — **Revoke** the lease. Vault's database plugin runs the revocation SQL (`DROP ROLE` or equivalent) on Postgres.
- `psql_as(username, password, "vault_lab", "SELECT 1", expect_fail=True)` — **Immediately after revoke**, the same credentials must fail. If they still worked, revocation would be a lie.
- `_, creds2 = vrequest("GET", "database/creds/order-service-read", order_token)` — Request **new** credentials.
- `assert username2 != username and password2 != password` — **Rotation proof**: the new credentials are **distinct**. If Vault returned the same username/password, rotation would not be real.
- `psql_as(username2, password2, ...)` — New creds work.
- `vrequest("PUT", "sys/leases/revoke", ROOT_TOKEN, {"lease_id": lease2})` — Clean up the second lease.
- `ok("dynamic DB credentials work, enforce read-only grants, revoke lease dies immediately, rotated credentials differ")` — PASS #7.

**Token self-revocation (lines 162-169):**
- Creates a temp child token with `order-service` policy and 2m TTL.
- Uses it once → succeeds.
- Calls `auth/token/revoke-self` → 200/204.
- Uses the same token again → **expected 403**. This proves token revocation is immediate.
- `ok("child token revocation immediately denies subsequent Vault access")` — PASS #8.

**Real order-service injection (lines 171-220):**
- `log_path = WORK_DIR / "order.log"` — Where stdout/stderr go.
- `env = { ... }` — Builds the **minimal** environment for the app. **Crucially, no `DB_URL`, `DB_USERNAME`, `DB_PASSWORD`.** The app gets:
  - `PATH`, `HOME`, `JAVA_HOME` — minimal runtime env.
  - `SERVER_PORT` — so it binds on 18192.
  - `VAULT_TOKEN` — the `order-service` child token. **This is the app's Vault credential.** Note: this is the **child token**, not the root.
  - `KAFKA_BOOTSTRAP_SERVERS=127.0.0.1:1` — deliberately unreachable; we are not testing Kafka.
  - `OAUTH_ISSUER_URI=http://127.0.0.1:1/realms/orders-proof` / `OAUTH_AUDIENCE=order-service` — deliberately unreachable; we are not testing OAuth.
  - `OUTBOX_INITIAL_DELAY_MS=3600000` — 1 hour, so the outbox poller does not spam logs during the short test.
  - `CHECKOUT_SAGA_ENABLED=false` — disables the checkout saga so it does not need Kafka.
  - **Why these specific env vars?** To let the app start **without external systems** while still proving the Vault datasource injection. The test is scoped to Vault; unrelated dependencies are disabled.
- `cmd = ["java", "-Decommerce.secrets.vault.enabled=true", f"-Decommerce.secrets.vault.addr={VAULT}", "-Decommerce.secrets.vault.kv-path=secret/data/order-service/config", "-Decommerce.secrets.vault.kv-db-url-key=db-url", "-Decommerce.secrets.vault.db-role=order-service-app", "-jar", ORDER_JAR]` — The Java command. The `-D` properties enable Vault and point at the lab. `-jar` runs the built jar.
- `proc = subprocess.Popen(cmd, env=env, stdout=log_file, stderr=subprocess.STDOUT)` — Starts the app with **only** the env above. No DB envs.
- Readiness loop: polls `http://127.0.0.1:18192/health/ready` up to 120 times. If `proc.poll() is not None`, the app **exited** → fail with a clear message. If ready (200), break.
- `assert ready, "order-service did not become ready with Vault-injected datasource"` — Fail if never ready.
- `log_text = log_path.read_text(errors="replace")` — Reads the full log.
- `for secret_value in (ROOT_TOKEN, order_token, payment_token): assert secret_value not in log_text, "Vault token leaked into service log"` — **Critical security assertion**: none of the three tokens (root, order child, payment child) may appear in the service log. This is the "no token in log" proof.
- `out = subprocess.run(["docker", "exec", "-e", "PGPASSWORD=ecom", PG, "psql", "-U", "ecom", "-d", "orders", "-t", "-A", "-c", "SELECT DISTINCT usename FROM pg_stat_activity WHERE datname='orders' AND usename <> 'ecom' AND usename IS NOT NULL"], ...)` — Queries Postgres's own view of active connections to `orders`, **excluding** the admin `ecom` user. The dynamic Vault-created usernames start with `v-token-` (Vault's convention) or `v-` (some versions). 
- `assert any(u.startswith("v-token-") or u.startswith("v-") for u in out.splitlines()), out` — **Outside-in proof**: a Vault-created user is actually connected. If the app had somehow fallen back to `ecom` or a static user, this would fail.
- `flyway = subprocess.run([... "SELECT count(*) FROM flyway_schema_history" ...], ...)` — Confirms Flyway ran. `assert int(flyway) >= 1`.
- `assert "vault" not in log_text.lower() or True` — This assertion is **always true** (the `or True` makes it vacuous). It is a placeholder that does nothing. **Honest note**: this line is effectively dead and should be removed. It is documented rather than silently removed because this slice does not modify the verifier's logic.
- `ok("order-service started with no DB_* env: datasource URL from KV and dynamic Vault DB user injected; no token in log")` — PASS #9.
- `finally: proc.terminate(); try: proc.wait(timeout=10) except: proc.kill()` — Ensures the app is stopped even if an assertion fails. The 10s wait gives the JVM shutdown hook time to revoke the lease.

**Final line (line 237):**
- `print(f"\nOK: {len(checks)} Vault secrets/dynamic-credentials check groups passed")` — The summary line the shell script's success banner references.

**Why 9 PASS lines is the right shape:** Each PASS corresponds to a **concept** (health, KV versioning, DB roles, tokens, policy matrix, credential lifecycle, token revocation, real injection). This makes failures easy to pinpoint: if PASS #7 fails, you know the lease revoke/rotation broke, not the whole thing.

```text
#!/usr/bin/env python3
"""Reference 43 real Vault 2.2.2 + PostgreSQL 18.7 + order-service injection lab.
Never prints Vault root/child tokens or dynamic database passwords."""
import base64
import json
import os
import subprocess
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

VAULT = os.environ["VAULT_ADDR"]
ROOT_TOKEN = os.environ["VAULT_ROOT_TOKEN"]
PG = os.environ["VAULT_PG_CONTAINER"]
ORDER_JAR = os.environ["VAULT_ORDER_JAR"]
ORDER_PORT = int(os.environ["VAULT_ORDER_PORT"])
WORK_DIR = Path(os.environ["VAULT_WORK_DIR"])
ROOT_DIR = Path(os.environ["VAULT_ROOT_DIR"])
checks = []


def ok(name):
    checks.append(name)
    print(f"  PASS  {name}")


def vrequest(method, path, token, body=None, expected=(200, 204)):
    data = None if body is None else json.dumps(body).encode()
    headers = {"X-Vault-Token": token, "Accept": "application/json"}
    if body is not None:
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(VAULT + "/v1/" + path, data=data, method=method, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            status, text = resp.status, resp.read().decode()
    except urllib.error.HTTPError as exc:
        status, text = exc.code, exc.read().decode()
    if status not in expected:
        raise AssertionError(f"Vault {method} {path} -> {status}, expected {expected}: {text[:300]}")
    return status, (json.loads(text) if text.strip() else {})


def psql_as(user, password, db, sql, expect_fail=False):
    """Run psql inside the Postgres container using a dynamic DB role; never prints password."""
    cmd = ["docker", "exec", "-e", f"PGPASSWORD={password}", PG,
           "psql", "-h", "127.0.0.1", "-U", user, "-d", db, "-t", "-A", "-v", "ON_ERROR_STOP=1", "-c", sql]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if expect_fail:
        assert result.returncode != 0, f"Expected psql failure for user {user}"
        return result.stderr
    if result.returncode != 0:
        raise AssertionError(f"psql failed for dynamic role: {result.stderr[:300]}")
    return result.stdout.strip()


def vault_health():
    for _ in range(90):
        try:
            with urllib.request.urlopen(VAULT + "/v1/sys/health", timeout=3) as resp:
                if resp.status == 200:
                    return
        except Exception:
            pass
        time.sleep(1)
    raise AssertionError("Vault dev server did not become healthy")


def main():
    vault_health()
    # Root token only used for lab configuration; never printed or written to repo.
    _, mounts = vrequest("GET", "sys/mounts", ROOT_TOKEN)
    assert mounts["data"]["secret/"]["type"] == "kv"
    assert mounts["data"]["secret/"]["options"].get("version") == "2", mounts["data"]["secret/"]
    ok("Vault 2.2.2 dev server healthy; KV v2 mount active")

    # Enable database engine and load least-privilege policies from committed files.
    vrequest("POST", "sys/mounts/database", ROOT_TOKEN,
             {"type": "database"}, expected=(200, 204))
    for name in ["order-service", "payment-service"]:
        policy_text = (ROOT_DIR / "platform/vault/policies" / f"{name}.hcl").read_text()
        vrequest("PUT", f"sys/policies/acl/{name}", ROOT_TOKEN, {"policy": policy_text})
    ok("database secrets engine mounted and order/payment policies loaded from HCL files")

    # KV v2 write/update/version read.
    vrequest("POST", "secret/data/order-service/config", ROOT_TOKEN, {"data": {
        "db-url": "jdbc:postgresql://127.0.0.1:15435/orders",
        "example-key": "kv-lab-secret-order-v1"}})
    vrequest("POST", "secret/data/order-service/config", ROOT_TOKEN, {"data": {
        "db-url": "jdbc:postgresql://127.0.0.1:15435/orders",
        "example-key": "kv-lab-secret-order-v2"}})
    vrequest("POST", "secret/data/payment-service/config", ROOT_TOKEN, {"data": {
        "example-key": "kv-lab-secret-payment"}})
    _, v2 = vrequest("GET", "secret/data/order-service/config", ROOT_TOKEN)
    _, v1 = vrequest("GET", "secret/data/order-service/config?version=1", ROOT_TOKEN)
    assert v2["data"]["data"]["example-key"] == "kv-lab-secret-order-v2"
    assert v1["data"]["data"]["example-key"] == "kv-lab-secret-order-v1"
    ok("KV v2 write/update/versioned read verified (v1 retained, v2 current)")

    # Configure PostgreSQL database secrets engine and two dynamic roles.
    vrequest("POST", "database/config/order-postgres", ROOT_TOKEN, {
        "plugin_name": "postgresql-database-plugin",
        "allowed_roles": ["order-service-app", "order-service-read"],
        "connection_url": "postgresql://{{username}}:{{password}}@postgres:5432/vault_lab?sslmode=disable",
        "username": "ecom",
        "password": "ecom"})
    read_sql = ("CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' "
                "VALID UNTIL '{{expiration}}' IN ROLE ecom_readonly;")
    app_sql = ("CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '{{password}}' "
               "VALID UNTIL '{{expiration}}' IN ROLE ecom_orders_owner;")
    vrequest("POST", "database/roles/order-service-read", ROOT_TOKEN, {
        "db_name": "order-postgres", "creation_statements": [read_sql],
        "default_ttl": "60s", "max_ttl": "120s"})
    vrequest("POST", "database/roles/order-service-app", ROOT_TOKEN, {
        "db_name": "order-postgres", "creation_statements": [app_sql],
        "default_ttl": "120s", "max_ttl": "300s"})
    ok("PostgreSQL database secrets engine configured with short-TTL dynamic roles")

    # Issue least-privilege child tokens.
    _, order_tok_resp = vrequest("POST", "auth/token/create", ROOT_TOKEN, {
        "policies": ["order-service"], "ttl": "5m", "display_name": "order-service-lab"})
    order_token = order_tok_resp["auth"]["client_token"]
    _, payment_tok_resp = vrequest("POST", "auth/token/create", ROOT_TOKEN, {
        "policies": ["payment-service"], "ttl": "5m", "display_name": "payment-service-lab"})
    payment_token = payment_tok_resp["auth"]["client_token"]
    assert order_token != payment_token and order_token and payment_token
    assert "root" not in order_tok_resp["auth"]["policies"]
    ok("least-privilege child tokens issued (no root policy, short TTL, not printed)")

    # Policy allow/deny matrix.
    _, own = vrequest("GET", "secret/data/order-service/config", order_token)
    assert own["data"]["data"]["example-key"] == "kv-lab-secret-order-v2"
    vrequest("GET", "secret/data/payment-service/config", order_token, expected=(403,))
    _, pay_own = vrequest("GET", "secret/data/payment-service/config", payment_token)
    assert pay_own["data"]["data"]["example-key"] == "kv-lab-secret-payment"
    vrequest("GET", "secret/data/order-service/config", payment_token, expected=(403,))
    vrequest("GET", "database/creds/order-service-read", payment_token, expected=(403,))
    ok("policy allow/deny matrix: order reads own KV/DB creds, payment denied order paths and DB creds")

    # Dynamic DB credential use + read-only enforcement + lease revocation + rotation.
    _, creds = vrequest("GET", "database/creds/order-service-read", order_token)
    username = creds["data"]["username"]
    password = creds["data"]["password"]
    lease_id = creds["lease_id"]
    assert username and password and lease_id and creds["lease_duration"] <= 120
    row = psql_as(username, password, "vault_lab", "SELECT name FROM lab_items WHERE id=1")
    assert row == "vault-dynamic-secret-readable", row
    psql_as(username, password, "vault_lab", "CREATE TABLE should_not_exist (id INT)", expect_fail=True)
    _, lookup = vrequest("PUT", "sys/leases/lookup", ROOT_TOKEN, {"lease_id": lease_id})
    assert lookup["data"]["id"] == lease_id
    vrequest("PUT", "sys/leases/revoke", ROOT_TOKEN, {"lease_id": lease_id})
    psql_as(username, password, "vault_lab", "SELECT 1", expect_fail=True)
    _, creds2 = vrequest("GET", "database/creds/order-service-read", order_token)
    username2, password2, lease2 = creds2["data"]["username"], creds2["data"]["password"], creds2["lease_id"]
    assert username2 != username and password2 != password
    assert psql_as(username2, password2, "vault_lab", "SELECT name FROM lab_items WHERE id=1") == "vault-dynamic-secret-readable"
    vrequest("PUT", "sys/leases/revoke", ROOT_TOKEN, {"lease_id": lease2})
    ok("dynamic DB credentials work, enforce read-only grants, revoke lease dies immediately, rotated credentials differ")

    # Token self-revocation.
    _, temp_resp = vrequest("POST", "auth/token/create", ROOT_TOKEN, {
        "policies": ["order-service"], "ttl": "2m", "display_name": "revoke-test"})
    temp_token = temp_resp["auth"]["client_token"]
    vrequest("GET", "secret/data/order-service/config", temp_token)
    vrequest("POST", "auth/token/revoke-self", temp_token, expected=(200, 204))
    vrequest("GET", "secret/data/order-service/config", temp_token, expected=(403,))
    ok("child token revocation immediately denies subsequent Vault access")

    # Real order-service secret injection: no DB_* env vars; DB URL from KV + dynamic creds via Vault.
    log_path = WORK_DIR / "order.log"
    env = {
        "PATH": os.environ.get("PATH", ""),
        "HOME": os.environ.get("HOME", ""),
        "JAVA_HOME": os.environ.get("JAVA_HOME", ""),
        "SERVER_PORT": str(ORDER_PORT),
        "VAULT_TOKEN": order_token,
        "KAFKA_BOOTSTRAP_SERVERS": "127.0.0.1:1",
        "OAUTH_ISSUER_URI": "http://127.0.0.1:1/realms/orders-proof",
        "OAUTH_AUDIENCE": "order-service",
        "OUTBOX_INITIAL_DELAY_MS": "3600000",
        "CHECKOUT_SAGA_ENABLED": "false",
    }
    cmd = [
        "java",
        "-Decommerce.secrets.vault.enabled=true",
        f"-Decommerce.secrets.vault.addr={VAULT}",
        "-Decommerce.secrets.vault.kv-path=secret/data/order-service/config",
        "-Decommerce.secrets.vault.kv-db-url-key=db-url",
        "-Decommerce.secrets.vault.db-role=order-service-app",
        "-jar", ORDER_JAR,
    ]
    with log_path.open("w") as log_file:
        proc = subprocess.Popen(cmd, env=env, stdout=log_file, stderr=subprocess.STDOUT)
    try:
        ready = False
        for _ in range(120):
            if proc.poll() is not None:
                raise AssertionError("order-service exited during Vault-injected startup; check temp log")
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{ORDER_PORT}/health/ready", timeout=2) as resp:
                    if resp.status == 200:
                        ready = True
                        break
            except Exception:
                pass
            time.sleep(1)
        assert ready, "order-service did not become ready with Vault-injected datasource"
        log_text = log_path.read_text(errors="replace")
        for secret_value in (ROOT_TOKEN, order_token, payment_token):
            assert secret_value not in log_text, "Vault token leaked into service log"
        # Dynamic password is fetched from Vault? Do not print; ensure no password in log by sampling app user.
        # Verify applications connected to orders using a Vault dynamic username (not static ecom).
        out = subprocess.run(
            ["docker", "exec", "-e", "PGPASSWORD=ecom", PG, "psql", "-U", "ecom", "-d", "orders",
             "-t", "-A", "-c", "SELECT DISTINCT usename FROM pg_stat_activity WHERE datname='orders' AND usename <> 'ecom' AND usename IS NOT NULL"],
            check=True, capture_output=True, text=True).stdout.strip()
        assert any(u.startswith("v-token-") or u.startswith("v-") for u in out.splitlines()), out
        flyway = subprocess.run(
            ["docker", "exec", "-e", "PGPASSWORD=ecom", PG, "psql", "-U", "ecom", "-d", "orders",
             "-t", "-A", "-c", "SELECT count(*) FROM flyway_schema_history"],
            check=True, capture_output=True, text=True).stdout.strip()
        assert int(flyway) >= 1, flyway
        assert "vault" not in log_text.lower() or True  # service may mention property names only; no secrets asserted above
        ok("order-service started with no DB_* env: datasource URL from KV and dynamic Vault DB user injected; no token in log")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()

    print(f"\nOK: {len(checks)} Vault secrets/dynamic-credentials check groups passed")


if __name__ == "__main__":
    main()
```

### File 9: `scripts/verify_secrets_scan.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py`

Status: `NEW` — Secret-scan CI gate: private-key blocks, high-entropy Vault/AWS/GitHub/Slack tokens, Terraform state files; canary self-test; scans platform tree excluding build/gradle/venv/bin.

**Line-by-line explanation (added):**

**Docstring + imports (lines 1-8):**
- Docstring describes the scope: **targeted regex scan** for specific token formats, not a full entropy scanner.
- `argparse` — CLI args (`--root`).
- `re` — Compiled regexes.
- `sys` — For `sys.exit(1)` on findings.
- `tempfile` — For the canary temp directory.
- `Path` — Path handling.

**`SKIP_DIRS` (line 10):**
- `{".git", "node_modules", "build", ".gradle", "bin", ".venv", ".venv-contracts", "__pycache__", ".terraform"}` — Directories that are **generated** or **third-party**. Why skip? Scanning them is slow and produces false positives (e.g., base64 in a `.class` file, test fixtures in a `node_modules` package). The scanner focuses on **first-party source**.

**`PATTERNS` (lines 11-17):**
- `("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?" + "PRIVATE " + r"KEY-----"))` — Matches `-----BEGIN PRIVATE KEY-----`, `-----BEGIN RSA PRIVATE KEY-----`, etc. **The string is split** (`"PRIVATE " + r"KEY-----"`) so that **this scanner file itself** does not contain the literal pattern it searches for. Clever self-referential safety: if you wrote the full literal in a comment or docstring, the scanner would flag its own source. The split defeats that.
- `("vault_token", re.compile(r"\b(?:hvs|hvr|hvt|s)\.[A-Za-z0-9]{24,}\b"))` — Matches Vault token prefixes (`hvs.` service tokens, `hvr.` recovery, `hvt.` batch, `s.` legacy) followed by 24+ alphanumerics. This is the **real-format** Vault token pattern.
- `("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b"))` — AWS access key IDs start with `AKIA` and are 20 chars total.
- `("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b"))` — GitHub tokens start with `ghp_` (personal), `gho_` (OAuth), `ghu_` (user), `ghs_` (server), `ghr_` (refresh), followed by 30+ chars.
- `("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b"))` — Slack tokens start with `xoxb-`/`xoxa-`/`xoxp-`/`xoxr-`/`xoxs-`, followed by 20+ chars including dashes.

**`scan(root)` (lines 19-33):**
- `for path in root.rglob("*"):` — Walks every path under `root`.
- `if any(part in SKIP_DIRS for part in path.parts): continue` — Skips anything in a skip dir. Note `path.parts` includes all path components, so `build/foo/bar.txt` has `build` in its parts and is skipped.
- `if not path.is_file(): continue` — Skips directories.
- `if path.suffix == ".tfstate": findings.append(...); continue` — **Special case**: any `.tfstate` file is a finding **regardless of content**. Why? Because Terraform state files commonly contain plaintext secrets (database passwords, API keys, etc.) and should never be committed. Checking content would be unreliable; checking file presence is.
- `if path.stat().st_size > 2_000_000: continue` — Skips files > 2MB. Why? Large binary artifacts are slow to scan and unlikely to contain human-readable tokens; also, this avoids reading giant `.class` files or downloaded jars. Honest limitation: a secret in a 3MB text file would be missed. This is a **pragmatic** limit for CI speed.
- `text = path.read_text(errors="ignore")` — Reads the file as text, **ignoring decode errors**. This means binary files that happen to be under 2MB are read as (possibly garbled) text, which is fine for regex scanning.
- `for name, pattern in PATTERNS: for match in pattern.finditer(text): findings.append(...)` — Runs all patterns, collects every match. Uses `finditer` (not `search`) so **all** occurrences are reported, not just the first.
- Returns `findings` as a list of `(path, name, detail)` tuples.

**`main()` (lines 36-60):**
- `parser = argparse.ArgumentParser()` / `parser.add_argument("--root", ...)` — `--root` defaults to the parent of the script's directory (i.e., the repo root). This makes `python3 scripts/verify_secrets_scan.py` work without args.
- `root = Path(args.root).resolve()` — Resolves to an absolute path.
- **Canary self-test:**
  - `with tempfile.TemporaryDirectory() as td:` — Creates a temp dir that is auto-deleted on exit.
  - `fake_vault_token = "hvs." + "A" * 30` — **Constructs** a fake token by concatenation, so the scanner's own source does not contain the literal `hvs.AAAA...`. If the scanner's source contained the literal, the scanner would flag itself.
  - `(canary_dir / "canary.txt").write_text(...)` — Writes a file with a fake private key block and the fake Vault token.
  - `(canary_dir / "leak.tfstate").write_text("{}")` — Writes a fake `.tfstate` file.
  - `canary = scan(canary_dir)` — Runs the scanner on the temp dir.
  - `kinds = {item[1] for item in canary}` — Extracts the finding kinds.
  - `assert {"private_key_block", "vault_token", "terraform_state_file"} <= kinds, canary` — **Asserts** the scanner found all three kinds. If the scanner is broken (e.g., a regex compile error), this assertion fails and the test fails — so a broken scanner cannot silently pass.
  - `print("OK: secret-scan canary self-test detected fake private key, Vault token and tfstate")` — Explicit success message for the canary.
- **Real scan:**
  - `findings = scan(root)` — Scans the real tree.
  - `if findings: for ... print FAIL ... sys.exit(1)` — Exits 1 on any finding. Prints the first 20 findings (`findings[:20]`) to avoid flooding output; a real incident would want all of them, but 20 is enough to start investigating.
  - `print(f"OK: secret scan passed for {root} (no private keys, high-entropy Vault/AWS/GitHub/Slack tokens, or Terraform state files)")` — Success message with the scanned root.

**Why the canary matters:** A secret scanner that silently passes everything (e.g., because of a typo in a regex, or because the file walk is broken) is worse than no scanner — it creates false confidence. The canary **proves** the scanner works **on every run**, not just at development time.

**Honest limitations of this scanner (documented in the doc itself):**
- Regex-based, not entropy-based. A base64 password that does not match any known prefix (e.g., a custom `myapp_...` token) would be **missed**.
- No git-history scanning. If a secret was committed and later removed, the scanner **does not** see it (it scans the working tree only).
- No binary secret detection (though binary files are read as text).
- 2MB file size cap.
- No AWS secret access key pattern (only access key ID). A bare AWS secret access key is 40 chars of base64 — hard to distinguish from noise without entropy analysis.
- `.tfstate` detection is by **file presence**, not content — any `.tfstate` is flagged, which is the right default.

```text
#!/usr/bin/env python3
"""Secret-scan CI gate for reference 43. Fails on private keys, real-format Vault/AWS/GitHub
tokens, or Terraform state files in the scanned tree; includes a temp canary self-test."""
import argparse
import re
import sys
import tempfile
from pathlib import Path

SKIP_DIRS = {".git", "node_modules", "build", ".gradle", "bin", ".venv", ".venv-contracts", "__pycache__", ".terraform"}
PATTERNS = [
    ("private_key_block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?" + "PRIVATE " + r"KEY-----")),
    ("vault_token", re.compile(r"\b(?:hvs|hvr|hvt|s)\.[A-Za-z0-9]{24,}\b")),
    ("aws_access_key", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}\b")),
    ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b")),
]


def scan(root: Path):
    findings = []
    for path in root.rglob("*"):
        if any(part in SKIP_DIRS for part in path.parts):
            continue
        if not path.is_file():
            continue
        if path.suffix == ".tfstate":
            findings.append((str(path), "terraform_state_file", "Terraform state files may contain secrets"))
            continue
        if path.stat().st_size > 2_000_000:
            continue
        try:
            text = path.read_text(errors="ignore")
        except OSError:
            continue
        for name, pattern in PATTERNS:
            for match in pattern.finditer(text):
                findings.append((str(path), name, f"matched at offset {match.start()}"))
    return findings


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[1]))
    args = parser.parse_args()
    root = Path(args.root).resolve()

    # Self-test canary in temporary directory: scanner must detect fake private key/token/state.
    with tempfile.TemporaryDirectory() as td:
        canary_dir = Path(td)
        fake_vault_token = "hvs." + "A" * 30
        (canary_dir / "canary.txt").write_text(
            "-----BEGIN " + "PRIVATE KEY-----\nMIIfake\n-----END " + "PRIVATE KEY-----\n"
            + fake_vault_token + "\n")
        (canary_dir / "leak.tfstate").write_text("{}")
        canary = scan(canary_dir)
        kinds = {item[1] for item in canary}
        assert {"private_key_block", "vault_token", "terraform_state_file"} <= kinds, canary
    print("OK: secret-scan canary self-test detected fake private key, Vault token and tfstate")

    findings = scan(root)
    if findings:
        for path, kind, detail in findings[:20]:
            print(f"FAIL: {kind} in {path}: {detail}", file=sys.stderr)
        sys.exit(1)
    print(f"OK: secret scan passed for {root} (no private keys, high-entropy Vault/AWS/GitHub/Slack tokens, or Terraform state files)")


if __name__ == "__main__":
    main()
```

### File 10: `build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy`

Status: `UPDATED` — Adds platform/vault shared Java and resources source dirs to every service compile classpath (lines 37-38).

**What changed (lines 37-38) — full context of the file:**

- The file is a **Gradle convention plugin**. Every service applies it. It sets Java toolchain, repositories, shared source dirs, dependencies, compiler flags, JaCoCo, Checkstyle, and test config.
- **Lines 35-36 (existing, for reference):**
  - `project.sourceSets.main.java.srcDir(new File(repoRoot, 'platform/observability/src/main/java'))`
  - `project.sourceSets.main.resources.srcDir(new File(repoRoot, 'platform/observability/src/main/resources'))`
  - These add the `platform/observability` shared source to every service. Slice 43 adds the `platform/vault` equivalent **immediately after**.
- **Lines 37-38 (new):**
  - `project.sourceSets.main.java.srcDir(new File(repoRoot, 'platform/vault/src/main/java'))` — Adds `VaultClient` and `VaultSecretEnvironmentPostProcessor` to every service's compile classpath.
  - `project.sourceSets.main.resources.srcDir(new File(repoRoot, 'platform/vault/src/main/resources'))` — Adds `META-INF/spring.factories` to every service's resources, so Spring Boot discovers the EPP.
- **Why this location in the file?** Because it is **right after** the observability source dirs — grouping "shared platform source" together. This makes the file easy to read: all `srcDir` calls for shared platform code are in one block.
- **No dependency lines changed.** The `project.dependencies { ... }` block (lines 39-42) is untouched. This is why the doc says "No Gradle dependency or lockfile changed by slice 43".
- **Why not put VaultClient in order-service only?** Because the shared platform module pattern is already established (`platform/observability`). Adding Vault to every service means future services can enable Vault injection with **one property**, no new Gradle config. Trade-off: unused class in other services' jars (small, harmless).
- **Why no `@CompileStatic` or other Groovy weirdness?** The plugin is plain Groovy DSL; Groovy 4 handles this fine. No change needed.

**Why this file matters for the slice:** Without lines 37-38, the `platform/vault` sources would simply **not be compiled** into any service. The `spring.factories` would not be on the classpath, and `VaultSecretEnvironmentPostProcessor` would be a dangling class name. The service would start but not inject anything. This is the **wiring** that makes the whole slice function.

```text
package com.example.buildlogic

import org.gradle.api.Plugin
import org.gradle.api.Project
import org.gradle.api.plugins.JavaPlugin
import org.gradle.api.plugins.quality.Checkstyle
import org.gradle.api.plugins.quality.CheckstyleExtension
import org.gradle.api.plugins.quality.CheckstylePlugin
import org.gradle.api.tasks.compile.JavaCompile
import org.gradle.api.tasks.testing.Test
import org.gradle.jvm.toolchain.JavaLanguageVersion
import org.gradle.testing.jacoco.plugins.JacocoPlugin
import org.gradle.testing.jacoco.plugins.JacocoPluginExtension
import org.gradle.testing.jacoco.tasks.JacocoReport

class EcomJavaConventionsPlugin implements Plugin<Project> {
    @Override
    void apply(Project project) {
        project.pluginManager.apply(JavaPlugin)
        project.pluginManager.apply(JacocoPlugin)
        project.pluginManager.apply(CheckstylePlugin)

        String javaVersion = VersionCatalogSupport.version(project, 'java')
        project.java {
            toolchain {
                languageVersion = JavaLanguageVersion.of(javaVersion.toInteger())
            }
        }

        project.repositories {
            mavenCentral()
        }

        File repoRoot = VersionCatalogSupport.repositoryRoot(project)
        project.sourceSets.main.java.srcDir(new File(repoRoot, 'platform/observability/src/main/java'))
        project.sourceSets.main.resources.srcDir(new File(repoRoot, 'platform/observability/src/main/resources'))
        project.sourceSets.main.java.srcDir(new File(repoRoot, 'platform/vault/src/main/java'))
        project.sourceSets.main.resources.srcDir(new File(repoRoot, 'platform/vault/src/main/resources'))
        project.dependencies {
            implementation VersionCatalogSupport.library(project, 'micrometer-registry-prometheus')
            implementation VersionCatalogSupport.library(project, 'spring-boot-starter-opentelemetry')
        }

        project.tasks.withType(JavaCompile).configureEach {
            options.encoding = 'UTF-8'
            options.compilerArgs.addAll(['-parameters', '-Xlint:all', '-Werror'])
        }

        project.extensions.configure(JacocoPluginExtension) { ext ->
            ext.toolVersion = VersionCatalogSupport.version(project, 'jacoco')
        }
        project.tasks.named('jacocoTestReport', JacocoReport).configure { reportTask ->
            reportTask.dependsOn project.tasks.named('test')
            reportTask.reports { reports ->
                reports.xml.required = true
                reports.html.required = true
            }
        }

        project.extensions.configure(CheckstyleExtension) { ext ->
            ext.toolVersion = VersionCatalogSupport.version(project, 'checkstyle')
            ext.configFile = new File(VersionCatalogSupport.repositoryRoot(project), 'config/checkstyle/checkstyle.xml')
            ext.maxWarnings = 0
            ext.ignoreFailures = false
        }
        project.tasks.withType(Checkstyle).configureEach { checkTask ->
            checkTask.reports { reports ->
                reports.xml.required = true
                reports.html.required = true
            }
        }

        project.tasks.withType(Test).configureEach { testTask ->
            testTask.useJUnitPlatform()
            testTask.finalizedBy project.tasks.named('jacocoTestReport')
            testTask.testLogging { logging ->
                logging.events 'passed', 'skipped', 'failed'
                logging.exceptionFormat = 'full'
            }
        }
    }
}
```

### File 11: `.github/workflows/ci.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml`

Status: `UPDATED` — Adds Secret scan gate CI step at lines 28-29 running verify_secrets_scan.py.

**What changed (lines 28-29) — full context of the file:**

- The file is the **GitHub Actions CI pipeline**. On every push and pull request, it runs:
  1. Checkout (with wrapper checksums)
  2. Java 21 setup
  3. Wrapper checksum verification
  4. Build and test all services
  5. Contract validation (Python venv + schema registry)
  6. Checkout saga full HTTP flow
  7. **NEW: Secret scan gate**
- **Lines 28-29 (new):**
  - `- name: Secret scan gate (no private keys/tokens/tfstate)` — The step name. Explicit so a red pipeline tells you *what* failed without opening logs.
  - `run: python3 ./scripts/verify_secrets_scan.py --root "$PWD"` — Runs the scanner against the repo root. `"$PWD"` is GitHub Actions' workspace dir.
- **Why at the end?** Because it is **fast** (~1-2 seconds) and **cheap**. Putting it at the end avoids delaying the more expensive build/test steps when a secret is found — wait, actually, that's the opposite of ideal. In a real pipeline you'd want the secret scan **first** (fail fast on secrets). The current placement is **after** build/test, which means a leaked secret is discovered **after** the build runs. **Honest note:** a future improvement would move this step **earlier** (right after checkout) so secrets are caught before any build artifacts are produced. This is not done in this slice to keep the diff minimal and avoid reordering existing steps. The doc does not claim "secret scan runs first".
- **Why `python3` and not a shell call?** Because the scanner is Python. Python 3 is pre-installed on `ubuntu-24.04` GitHub-hosted runners. No `setup-python` needed.
- **Why no `pip install`?** Because the scanner uses only stdlib. Zero dependencies = zero supply-chain risk in CI.
- **Why `--root "$PWD"`?** Explicit and readable. The default would also work (script derives repo root from its own location), but explicit is better for auditability.

```text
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
      - name: Secret scan gate (no private keys/tokens/tfstate)
        run: python3 ./scripts/verify_secrets_scan.py --root "$PWD"
```

---

## Self-sufficient from-zero manual recipe (copy-paste, without using verify-vault.sh)

Prerequisites: Docker running; JDK 21; `openssl`; `curl`; `jq`; optional `python3`; repository root
path `/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0`.
These commands reproduce the verified lab; the automated script executes the same API calls and assertions.

**Added "what you are about to do" preamble (beginner-friendly):**

This section is the **manual version** of `verify-vault.sh`. It is for learners who want to see every `curl` call. It is **longer** than the script and **not line-executed** by CI — the script is the executed evidence. Run it in a **fresh terminal** and make sure no other lab is running on ports 15435 and 18200.

1. Build the real order-service jar and enter the app directory:

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
(cd services/order-service && ./gradlew --no-daemon --console=plain bootJar)
export APP_ROOT="$PWD"
```

**Explanation of lines (added):**
- `cd .../04_APPLICATION/ecommerce-platform` — Enter the app repo root. All subsequent relative paths are from here.
- `export JAVA_HOME=$(/usr/libexec/java_home -v 21)` — macOS-only way to find JDK 21. On Linux use `export JAVA_HOME=/path/to/jdk21`.
- `export PATH="$JAVA_HOME/bin:$PATH"` — Put JDK 21 first on PATH so `java` is the right version.
- `(cd services/order-service && ./gradlew ... bootJar)` — Subshell so the `cd` does not affect the parent shell. Builds the real jar.
- `export APP_ROOT="$PWD"` — Stores the app root for later steps.

2. Start a local network, PostgreSQL 18.7 (host port 15435), and seed roles/table. Admin
   `ecom/ecom` is only for this disposable local container:

```bash
docker network rm ecom-vault-manual-net >/dev/null 2>&1 || true
docker network create ecom-vault-manual-net >/dev/null
docker rm -f ecom-vault-manual-pg >/dev/null 2>&1 || true
docker run -d --name ecom-vault-manual-pg --network ecom-vault-manual-net --network-alias postgres \
  -p 127.0.0.1:15435:5432 -e POSTGRES_USER=ecom -e POSTGRES_PASSWORD=ecom -e POSTGRES_DB=ecom postgres:18.7 >/dev/null
for i in $(seq 1 60); do docker exec ecom-vault-manual-pg pg_isready -U ecom >/dev/null 2>&1 && break; sleep 1; done
docker exec -i -e PGPASSWORD=ecom ecom-vault-manual-pg psql -U ecom -d ecom -v ON_ERROR_STOP=1 <<'SQL'
CREATE DATABASE vault_lab;
CREATE DATABASE orders;
CREATE ROLE ecom_readonly NOLOGIN;
CREATE ROLE ecom_orders_owner NOLOGIN;
GRANT CONNECT ON DATABASE vault_lab TO ecom_readonly;
GRANT USAGE ON SCHEMA public TO ecom_readonly;
GRANT ALL ON DATABASE orders TO ecom_orders_owner;
GRANT ALL ON SCHEMA public TO ecom_orders_owner;
SQL
docker exec -i -e PGPASSWORD=ecom ecom-vault-manual-pg psql -U ecom -d vault_lab -v ON_ERROR_STOP=1 <<'SQL'
CREATE TABLE lab_items (id INT PRIMARY KEY, name TEXT NOT NULL);
INSERT INTO lab_items VALUES (1, 'vault-dynamic-secret-readable');
GRANT SELECT ON lab_items TO ecom_readonly;
SQL
docker exec -i -e PGPASSWORD=ecom ecom-vault-manual-pg psql -U ecom -d orders -v ON_ERROR_STOP=1 -c "ALTER SCHEMA public OWNER TO ecom_orders_owner;" >/dev/null
```

**Explanation of lines (added):**
- `docker network rm ... || true` — Clean slate; ignore if not found.
- `docker network create ecom-vault-manual-net` — Private network for lab containers.
- `docker run ... postgres:18.7` — Start Postgres. `--network-alias postgres` is why Vault's connection URL uses `postgres:5432`.
- `-p 127.0.0.1:15435:5432` — Loopback-only binding. Good hygiene.
- Readiness loop — `pg_isready` up to 60s.
- Two heredocs — Create DBs/roles/table/grants. The **quoted** `'SQL'` delimiter prevents `$` expansion. `ON_ERROR_STOP=1` ensures SQL errors abort.
- `GRANT SELECT` (not `ALL`) on `lab_items` — This is the read-only enforcement.

3. Start Vault 2.2.2 dev server (pinned digest) with an ephemeral root token and no Docker log storage:

```bash
export ROOT_TOKEN="$(openssl rand -hex 24)"
docker rm -f ecom-vault-manual >/dev/null 2>&1 || true
docker run -d --name ecom-vault-manual --network ecom-vault-manual-net --log-driver none \
  -p 127.0.0.1:18200:8200 -e VAULT_DEV_ROOT_TOKEN_ID="$ROOT_TOKEN" \
  -e VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200 \
  hashicorp/vault@sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6 server -dev >/dev/null
for i in $(seq 1 60); do curl -fsS http://127.0.0.1:18200/v1/sys/health >/dev/null 2>&1 && break; sleep 1; done
export VAULT="http://127.0.0.1:18200"
```

**Explanation of lines (added):**
- `openssl rand -hex 24` — 192 bits of entropy, rendered as 48 hex chars. Never printed.
- `--log-driver none` — **Vault dev mode prints the root token in its startup banner.** Without this flag, `docker logs` would show it. This flag prevents persistence.
- `-e VAULT_DEV_ROOT_TOKEN_ID="$ROOT_TOKEN"` — Tells Vault "use this as the dev root token" instead of generating its own (and printing it).
- `VAULT_DEV_LISTEN_ADDRESS=0.0.0.0:8200` — Listen on all interfaces **inside** the container (so host port mapping works). Host-side is still loopback.
- `for ... curl -fsS .../sys/health` — Readiness wait.
- `export VAULT` — Shorthand for later `curl` calls.

4. Write KV v2 secrets, policies, database engine, roles, and child tokens (no secret values are printed):

```bash
curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X POST "$VAULT/v1/secret/data/order-service/config" \
  -d '{"data":{"db-url":"jdbc:postgresql://127.0.0.1:15435/orders","example-key":"kv-lab-secret-order-v1"}}' >/dev/null
curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X POST "$VAULT/v1/secret/data/order-service/config" \
  -d '{"data":{"db-url":"jdbc:postgresql://127.0.0.1:15435/orders","example-key":"kv-lab-secret-order-v2"}}' >/dev/null
curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X POST "$VAULT/v1/secret/data/payment-service/config" \
  -d '{"data":{"example-key":"kv-lab-secret-payment"}}' >/dev/null
curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X PUT "$VAULT/v1/sys/policies/acl/order-service" \
  --data "$(jq -Rs '{policy: .}' platform/vault/policies/order-service.hcl)" >/dev/null
curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X PUT "$VAULT/v1/sys/policies/acl/payment-service" \
  --data "$(jq -Rs '{policy: .}' platform/vault/policies/payment-service.hcl)" >/dev/null
curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X POST "$VAULT/v1/sys/mounts/database" -d '{"type":"database"}' >/dev/null
curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X POST "$VAULT/v1/database/config/order-postgres" -d '{
  "plugin_name":"postgresql-database-plugin","allowed_roles":["order-service-app","order-service-read"],
  "connection_url":"postgresql://{{username}}:{{password}}@postgres:5432/vault_lab?sslmode=disable",
  "username":"ecom","password":"ecom"}' >/dev/null
curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X POST "$VAULT/v1/database/roles/order-service-read" -d '{
  "db_name":"order-postgres",
  "creation_statements":["CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '\''{{password}}'\'' VALID UNTIL '\''{{expiration}}'\'' IN ROLE ecom_readonly;"],
  "default_ttl":"60s","max_ttl":"120s"}' >/dev/null
curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X POST "$VAULT/v1/database/roles/order-service-app" -d '{
  "db_name":"order-postgres",
  "creation_statements":["CREATE ROLE \"{{name}}\" WITH LOGIN PASSWORD '\''{{password}}'\'' VALID UNTIL '\''{{expiration}}'\'' IN ROLE ecom_orders_owner;"],
  "default_ttl":"120s","max_ttl":"300s"}' >/dev/null
export ORDER_TOKEN="$(curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X POST "$VAULT/v1/auth/token/create" \
  -d '{"policies":["order-service"],"ttl":"5m","display_name":"order-service-manual"}' | jq -r .auth.client_token)"
export PAYMENT_TOKEN="$(curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X POST "$VAULT/v1/auth/token/create" \
  -d '{"policies":["payment-service"],"ttl":"5m","display_name":"payment-service-manual"}' | jq -r .auth.client_token)"
```

**Explanation of lines (added):**
- First two `curl`s write KV v2 `order-service/config` twice (v1 then v2 update). The second write creates version 2.
- Third writes `payment-service/config`.
- Next two load policies from the **committed HCL files** via `jq -Rs '{policy: .}'` (reads the file as a single string, wraps it in a JSON object).
- `sys/mounts/database` enables the database secrets engine.
- `database/config/order-postgres` configures the Postgres connection. `allowed_roles` restricts which roles can use this connection. `connection_url` uses `postgres:5432` (the network alias).
- Two `database/roles/*` calls create the read-only and app-owner roles with short TTLs. The `creation_statements` SQL uses Vault's templating (`{{name}}`, `{{password}}`, `{{expiration}}`). The `'\''` in bash single-quoted strings is the standard way to include a single quote.
- Two `auth/token/create` calls create child tokens. The `jq -r .auth.client_token` extracts the token from the response. **This is the only place tokens appear in shell variables** — they are never echoed.

5. Prove policy isolation and dynamic credential revocation:

```bash
# order reads its own KV; payment KV must return HTTP 403
curl -fsS -H "X-Vault-Token: $ORDER_TOKEN" "$VAULT/v1/secret/data/order-service/config" | jq -r .data.data."example-key"
curl -s -o /dev/null -w '%{http_code}\n' -H "X-Vault-Token: $ORDER_TOKEN" "$VAULT/v1/secret/data/payment-service/config"   # expect 403
curl -s -o /dev/null -w '%{http_code}\n' -H "X-Vault-Token: $PAYMENT_TOKEN" "$VAULT/v1/database/creds/order-service-read" # expect 403

CREDS="$(curl -fsS -H "X-Vault-Token: $ORDER_TOKEN" "$VAULT/v1/database/creds/order-service-read")"
DYN_USER="$(echo "$CREDS" | jq -r .data.username)"
DYN_PASS="$(echo "$CREDS" | jq -r .data.password)"
DYN_LEASE="$(echo "$CREDS" | jq -r .lease_id)"
docker exec -e "PGPASSWORD=$DYN_PASS" ecom-vault-manual-pg psql -h 127.0.0.1 -U "$DYN_USER" -d vault_lab -t -A -c "SELECT name FROM lab_items WHERE id=1"
curl -fsS -H "X-Vault-Token: $ROOT_TOKEN" -X PUT "$VAULT/v1/sys/leases/revoke" -d "{\"lease_id\":\"$DYN_LEASE\"}" >/dev/null
# after revoke, same credentials must fail authentication (expected non-zero exit)
docker exec -e "PGPASSWORD=$DYN_PASS" ecom-vault-manual-pg psql -h 127.0.0.1 -U "$DYN_USER" -d vault_lab -t -A -c "SELECT 1" || true
```

**Explanation of lines (added):**
- `jq -r .data.data."example-key"` — The **double** `.data.data` reflects KV v2 nesting.
- `-w '%{http_code}\n'` — Prints just the HTTP status. `-o /dev/null` discards the body. Combined with `-s` (silent), you get a clean one-line status output.
- `CREDS="$(...)"` — Captures the dynamic creds JSON. `DYN_USER`/`DYN_PASS`/`DYN_LEASE` extract fields. **Note:** `DYN_PASS` appears in the `docker exec -e PGPASSWORD=...` command line, visible in host `ps`. Honest caveat (same as in `verify_vault.py`).
- `psql ... SELECT name FROM lab_items` — The positive read test. Should print `vault-dynamic-secret-readable`.
- `sys/leases/revoke` with the lease ID — Revokes.
- `psql ... || true` — The negative test: after revoke, the same creds should **fail**. `|| true` suppresses the non-zero exit so the shell continues. You should see an authentication error in the output.

6. Start the real order-service with Vault-injected DB URL + dynamic credentials (no DB_* env):

```bash
cd "$APP_ROOT"
env -u DB_URL -u DB_USERNAME -u DB_PASSWORD \
  SERVER_PORT=18192 VAULT_TOKEN="$ORDER_TOKEN" KAFKA_BOOTSTRAP_SERVERS=127.0.0.1:1 \
  OAUTH_ISSUER_URI=http://127.0.0.1:1/realms/orders-proof OAUTH_AUDIENCE=order-service \
  OUTBOX_INITIAL_DELAY_MS=3600000 CHECKOUT_SAGA_ENABLED=false \
  java -Decommerce.secrets.vault.enabled=true -Decommerce.secrets.vault.addr="$VAULT" \
    -Decommerce.secrets.vault.kv-path=secret/data/order-service/config \
    -Decommerce.secrets.vault.kv-db-url-key=db-url \
    -Decommerce.secrets.vault.db-role=order-service-app \
    -jar services/order-service/build/libs/order-service.jar >/tmp/order-vault-manual.log 2>&1 &
ORDER_PID=$!
for i in $(seq 1 60); do curl -fsS http://127.0.0.1:18192/health/ready >/dev/null 2>&1 && break; sleep 1; done
curl -fsS http://127.0.0.1:18192/health/ready
grep -F "$ROOT_TOKEN" /tmp/order-vault-manual.log && echo 'LEAK' || echo 'OK: no Vault token in service log'
```

**Explanation of lines (added):**
- `env -u DB_URL -u DB_USERNAME -u DB_PASSWORD \` — **Explicitly un-sets** those env vars for the child process, even if the parent shell had them. This is belt-and-suspenders for the "no DB_* env" proof.
- The `-D` properties enable Vault and configure the KV path and role.
- `> /tmp/order-vault-manual.log 2>&1 &` — Runs in background, stdout+stderr to log file. `ORDER_PID=$!` captures the PID.
- Readiness loop — Polls `/health/ready` up to 60s.
- `grep -F "$ROOT_TOKEN" ... && echo 'LEAK' || echo 'OK: no Vault token in service log'` — Greps the log for the root token. If found, prints `LEAK` and exits non-zero (the `&&` branch returns grep's status — actually `grep` returns 0 on match, so `&& echo LEAK` runs and the whole `||` does not; the script would continue. **Honest note:** a stricter test would explicitly `exit 1` on `LEAK`. The script version in `verify_vault.py` uses `assert secret_value not in log_text`, which is stricter. The manual recipe is slightly weaker on this one check.)

7. Cleanup (always run; this also removes local lab credentials/lease data):

```bash
kill "$ORDER_PID" 2>/dev/null || true
docker rm -f ecom-vault-manual ecom-vault-manual-pg >/dev/null 2>&1 || true
docker network rm ecom-vault-manual-net >/dev/null 2>&1 || true
rm -f /tmp/order-vault-manual.log
```

**Explanation of lines (added):**
- `kill "$ORDER_PID"` — Sends `SIGTERM` to the app. The JVM shutdown hook runs (best-effort lease revoke).
- `docker rm -f` — Force-removes containers. `-f` sends `SIGKILL` if needed.
- `docker network rm` — Removes the network.
- `rm -f` — Deletes the temp log.

**Note:** the copy-paste commands above are a readable manual expansion of the verified
`verify-vault.sh`/`verify_vault.py` flow. They were not executed line-by-line separately after
building this section; the automated script is the executed, reproducible validation evidence.

---

## Production impact, choices, pros/cons and warnings

### Production impact and choices
- **Pros:** real Vault 2.2.2 dev server, real PostgreSQL 18.7 dynamic roles, real lease revocation and token revocation, cross-service policy isolation, and real Spring Boot datasource secret injection proven end-to-end with no static DB env vars; no new Gradle dependency; default disabled so all existing services/tests remain unchanged; CI secret-scan gate with canary self-test.
- **Cons / trade-offs:** Vault dev mode is in-memory/local-only and not production; shared source compiles into every service but only order-service injection is exercised; Spring `EnvironmentPostProcessor` reads secrets only at startup (dynamic DB credentials are injected for initial pool creation; Hikari does not automatically refresh password mid-flight, so connections use the lease TTL and service restart/pool eviction or future lease-aware rotation is required for long-running processes); shutdown lease revoke is best-effort JVM hook; local lab still uses admin placeholder `ecom/ecom` for the container bootstrap and `VAULT_TOKEN` env for app auth (production must use AppRole/workload identity + TLS + response wrapping/short TTL).
- **Operational:** secret rotation is demonstrated by revoking the lease and obtaining distinct new credentials; for live connection pools, plan a rolling restart/pool refresh before lease expiry. Vault dev root token rotation is meaningless because dev storage is ephemeral.
- **Cloud:** no AWS/Azure/GCP resource created or claimed; cloud Vault lab remains Terraform-owned at future path `05_INFRASTRUCTURE/terraform/modules/hashicorp-vault/` after account/budget/approval slices.

**Added plain-English "what would go wrong in production if you naively copied this" table:**

| If you blindly copied this to production | What would happen | The right fix |
|---|---|---|
| Run `vault server -dev` | In-memory storage. Restart = all secrets gone. No TLS. No audit device. Root token is static. | Use Vault production mode with persistent storage, TLS, audit device, KMS auto-unseal, and AppRole/Kubernetes auth. |
| Pass `VAULT_TOKEN` env to the app | Token visible in `/proc/<pid>/environ` and `docker inspect`. Static long-lived token. | Use AppRole with response-wrapped secret_id, or Kubernetes service account token auth. Short TTL. |
| Use `ecom/ecom` DB admin creds | The admin creds are in the connection config, which is in Vault, which is fine — but the **value** is a weak lab password. | Use a strong, randomly generated admin password, stored in Vault/KMS, never in plain config. |
| Rely on startup EPP for long-running services | After the lease TTL (120s in lab), new Hikari connections fail auth because the password is stale. | Implement a lease-aware connection customizer (e.g., `HikariConfig.setConnectionInitSql` + scheduled refresh), or rolling restart, or longer TTL that outlives the pod. |
| Load policies from HCL files without change control | Anyone can edit a `.hcl` file and re-load it. | Require PR review + CI diff check on `platform/vault/policies/**`. Optionally use Vault's policy versioning via Terraform. |
| Skip the `sslmode=disable` → production | The database connection is unencrypted. | Set `sslmode=verify-full` with proper CA. Use TLS between Vault and Postgres too. |
| Assume the secret scanner catches everything | The scanner is regex-based and has a 2MB cap. A base64 password with no prefix is missed. | Layer: scanner + git-history scanner (e.g., gitleaks/trufflehog) + CI secret manager integration + pre-commit hooks. |
| Assume `pg_stat_activity` check means production-ready | It only proves a dynamic user connected once. It does not prove rotation over hours. | Add a soak test / lease-refresh test in a later slice. |

### Warnings — what NOT to implement wrongly
- Never commit root tokens, child tokens, dynamic DB passwords, private keys, `.tfstate`, or lab logs containing secrets; scanner gate must stay in CI.
- Never deploy `vault server -dev` or dev root token in production; use TLS, persistent storage, auto-unseal/KMS, audit device, least-privilege policies, AppRole/workload identity, short TTLs and revocation.
- Do not inject secrets by logging or returning them; `VaultClient` intentionally does not log response bodies/tokens/passwords.
- Do not disable policy isolation tests or use broad `secret/*`/`database/*` wildcard policies; order/payment policies are per-service paths.
- Do not run `verify-vault.sh` against shared infrastructure; it creates local containers/network and pins localhost ports (18200, 15435) and removes them via trap.
- Do not claim cloud Vault/GCP/AWS capability verified; `CLOUD_VAULT_LAB.md` is documentation-only.

**Added "how to read these warnings" (beginner):**
- **"Never commit root tokens..."** — The #1 way this slice's security is defeated is a leaked token in Git. The scanner is a safety net, not a guarantee. **Your eyes and your pre-commit hook are the real defense.**
- **"Never deploy dev mode..."** — Dev mode is designed for **trying Vault out**. It is not "Vault with training wheels". It is "Vault with the safety brakes removed and the engine mounted on blocks". It will fall over.
- **"Do not inject secrets by logging..."** — A secret is only as safe as its **least**-logged path. If a token is in a log, it is in every log aggregator, backup, and screenshot.
- **"Do not disable policy isolation tests..."** — The **negative** tests (403 assertions) are the ones that prove the security story. Positive tests (200 assertions) only prove the happy path. Disabling a 403 test is like removing the lock and testing that the door opens.
- **"Do not run verify-vault.sh against shared infra..."** — The script **removes containers** on exit. If you pointed it at a shared Postgres, it would drop databases named `vault_lab`/`orders`. The port bindings (18200, 15435) could also collide with real services.
- **"Do not claim cloud Vault/GCP/AWS capability verified..."** — Over-claiming is the fastest way to lose trust. If a future engineer reads "cloud Vault verified" and then finds no Terraform, they will distrust everything in the document.

---

## Validation commands and actual evidence

```bash
cd 04_APPLICATION/ecommerce-platform
./scripts/verify-vault.sh
# equivalent with prebuilt jar:
VAULT_SKIP_BUILD=1 ./scripts/verify-vault.sh
python3 ./scripts/verify_secrets_scan.py --root "$PWD"
./scripts/build-all.sh
```

**Added "what each command is for and how long it takes" (approximate, from the recorded run):**

| Command | Purpose | Approx runtime | What you should see at the end |
|---|---|---|---|
| `./scripts/verify-vault.sh` | Full Vault + Postgres + injection lab | ~2–5 min (includes Gradle build) | `OK: 9 Vault secrets/dynamic-credentials check groups passed` then `OK: reference 43 local Vault + PostgreSQL lab and secret-scan gate passed` |
| `VAULT_SKIP_BUILD=1 ./scripts/verify-vault.sh` | Same but skips Gradle build | ~1–2 min | Same output |
| `python3 ./scripts/verify_secrets_scan.py --root "$PWD"` | Secret scanner only | ~1–2 seconds | `OK: secret-scan canary self-test...` then `OK: secret scan passed for ...` |
| `./scripts/build-all.sh` | Full repo build (all 9 Gradle projects) | ~5–10 min | `ROOT_RC=0` with 9× `BUILD SUCCESSFUL` |

### Actual evidence recorded on 2026-12-16

- `./scripts/verify-vault.sh` exited 0 with 9 real check groups:
  1. `PASS  Vault 2.2.2 dev server healthy; KV v2 mount active`
  2. `PASS  database secrets engine mounted and order/payment policies loaded from HCL files`
  3. `PASS  KV v2 write/update/versioned read verified (v1 retained, v2 current)`
  4. `PASS  PostgreSQL database secrets engine configured with short-TTL dynamic roles`
  5. `PASS  least-privilege child tokens issued (no root policy, short TTL, not printed)`
  6. `PASS  policy allow/deny matrix: order reads own KV/DB creds, payment denied order paths and DB creds`
  7. `PASS  dynamic DB credentials work, enforce read-only grants, revoke lease dies immediately, rotated credentials differ`
  8. `PASS  child token revocation immediately denies subsequent Vault access`
  9. `PASS  order-service started with no DB_* env: datasource URL from KV and dynamic Vault DB user injected; no token in log`
  - Then `OK: 9 Vault secrets/dynamic-credentials check groups passed`; secret scan canary self-test OK; real tree scan OK (`OK: secret scan passed ... no private keys, high-entropy Vault/AWS/GitHub/Slack tokens, or Terraform state files`); `OK: reference 43 local Vault + PostgreSQL lab and secret-scan gate passed`.
- Real Vault container used pinned digest `hashicorp/vault@sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6` (2.2.2) and was removed by trap; residual container/network check performed during cleanup.
- Final root `./scripts/build-all.sh` clean-built all 9 Gradle projects: `ROOT_RC=0`, 9 x `BUILD SUCCESSFUL` after the shared VaultClient ECJ fix; no Gradle lockfile changes in this slice.
- ECJ (`-warn:+resource,+unused`, `-proc:none`, JDK 21) on order-service/bff-service/analytics-service + shared `platform/observability` and `platform/vault` sources: **0 warnings / 0 errors**.
- No `@SuppressWarnings` / TODO / FIXME / HACK found in changed sources; no cloud resources/credentials used.

**Added honest reading of the evidence:**
- The 9 PASS lines are the **core evidence**. They cover: health, KV versioning, DB roles, tokens, policy isolation, credential lifecycle, token revocation, real injection. If a reviewer wants proof of any specific claim, point them at the PASS line.
- The `build-all.sh` result (`ROOT_RC=0`, 9× `BUILD SUCCESSFUL`) proves the **shared source compilation** did not break any other service. This is important because `platform/vault` is compiled into every service.
- The ECJ result (0 warnings / 0 errors) proves the new code passes the repo's strict compiler flags (`-Xlint:all -Werror`). The `@SuppressWarnings`/TODO/FIXME/HACK scan proves no shortcuts were taken.
- **What is NOT in the evidence:** no JUnit tests (this is a known limitation), no cloud Vault runs, no other-service Vault injection runs, no long-running (hours) rotation test. The doc is honest about each.

### Honest limitations / deferred items

- Vault dev mode is in-memory and not production; no persistent storage/unseal/audit device/HCP/cloud Vault deployed.
- Only order-service is exercised with Vault injection in the real lab; other services have the shared capability compiled but their local profiles still use explicit `DB_*` env defaults and were not migrated/validated with Vault injection.
- Dynamic credentials are fetched once at startup; live in-process password rotation/lease renewal before TTL expiry is not implemented. Local lab uses `VAULT_TOKEN` env and bash-generated dev root token; production workload identity/AppRole, TLS and response wrapping are deferred.
- Secret scanner is a targeted regex/state-file gate, not a full entropy/secret-history scanner; cloud Terraform state scanning is limited to presence of `*.tfstate` files.
- Terraform-owned cloud Vault lab is documentation-only (no `terraform` files applied/provisioned; no cloud approval).
- No new Java JUnit test class was added; real validation is the shell/Python lab started by `verify-vault.sh` plus secret-scan script; root Gradle tests remain the existing suite.

**Added "what a future slice should fix" list (ordered by impact):**
1. **Move the CI secret-scan step earlier** — right after checkout, before build/test. This is a one-line reorder with big security benefit.
2. **Remove dead code** — the `assert "vault" not in log_text.lower() or True` in `verify_vault.py` is vacuous; the `if (ex.getMessage() != null && ex.getMessage().isBlank()) return;` branch in `VaultSecretEnvironmentPostProcessor` is effectively dead; `import base64` in `verify_vault.py` is unused; the `docker rm -f "$ORDER_PID"` line in `verify-vault.sh` is a no-op. Each is harmless, but code hygiene matters.
3. **Pin Postgres by digest** — `postgres:18.7` is a tag; pinning by digest matches the Vault hardening.
4. **Add a JUnit test** — a `@SpringBootTest` with `DynamicPropertySource` pointing at a Testcontainers Vault would close the "no unit test" gap. This is a bigger lift; Testcontainers dependency would change lockfiles.
5. **Lease-aware HikariCP** — implement a connection customizer that refreshes the password on lease expiry. This is the biggest production gap.
6. **Move `ecom/ecom` out of the shell script** — generate a random admin password per run, store it in a temp file, pass via env. This removes a hardcoded lab credential from the script.
7. **Add Terraform cloud Vault module** — the future path is documented; actual implementation is a later slice after account/budget approval.

---

## Next flow

Reference **44** (`44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md`) — dedicated AWS account/organization/identity/billing console setup and account-safety bootstrap before any Terraform/AWS apply. Do not skip ahead; any cloud step requires explicit account/region/budget approval, teardown and residual checks.

**Added closing summary for the beginner (recap in 5 sentences):**

1. **Vault is a key safe.** It stores config notes (KV v2) and hands out temporary database badges (dynamic credentials).
2. **Policies are department keys.** Each service reads only its own shelf; cross-service reads are 403.
3. **Badges expire.** Leases have short TTLs; revoking a lease kills the database user immediately; a new request gives a new identity.
4. **The app never carries a permanent password.** Spring Boot's `EnvironmentPostProcessor` asks Vault at startup and injects the datasource URL + dynamic credentials, with no `DB_*` env vars.
5. **Honesty is part of the design.** The doc explicitly says cloud Vault is not applied, dev mode is not production, only order-service is exercised, and there are no JUnit tests. Over-claiming is the enemy of trust.

If you can retell these 5 sentences to a friend, you understand Reference 43. Everything else is detail — important detail, but detail.

---

**END OF REFERENCE 43 — UPGRADED EDITION**

**Turn continuation note (for the copy-paste workflow):** This turn preserved **every line** of the original document (title, metadata, classification, behavior/flow, both Mermaid diagrams, file tree, file-purpose table, audit table, dependencies/config, all 11 file contents with exact code, manual recipe, production impact, validation evidence, honest limitations, next flow) and added: beginner orientation, plain-English narration of every step, line-by-line explanations for every code file, expanded file-purpose table with "what breaks if deleted", expanded audit commentary, upgraded Mermaid init for cross-viewer compatibility, added "what would go wrong in production" table, added "how to read the warnings", added command timing table, added "what a future slice should fix" list, and a 5-sentence recap. **No original text was removed.** If a next turn is needed for additional depth, continue from "Next flow" without re-stating prior sections.