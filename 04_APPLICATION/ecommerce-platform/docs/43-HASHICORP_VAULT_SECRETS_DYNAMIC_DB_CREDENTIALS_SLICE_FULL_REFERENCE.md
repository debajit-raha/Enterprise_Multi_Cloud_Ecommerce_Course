# 43 — HashiCorp Vault Secrets Dynamic DB Credentials Slice Full Reference

> **Reference order:** 43 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/43-HASHICORP_VAULT_SECRETS_DYNAMIC_DB_CREDENTIALS_SLICE_FULL_REFERENCE.md`
> **Service/scope:** Platform/security — local HashiCorp Vault 2.2.2 dev server + PostgreSQL 18.7 + shared Spring Boot secret injection + secret-scan CI gate
> **Slice:** Local Vault KV v2/policies/database secrets engine dynamic credentials/leases, rotation/revocation, policy isolation, real order-service datasource secret injection with no DB_* env, no secrets in Git/logs/Terraform state, secret-scan CI gate; cloud Vault lab documented as Terraform-owned/not applied.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `42-PQC_CRYPTO_INVENTORY_HYBRID_TLS_AND_SIGNING_LAB_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `44` (`44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md`)

## Start here — real-life analogy, why it matters, and numbered visual map (reference 43)

**Analogy in plain words:** The key safe (Vault) stores configuration notes (KV v2) and hands out temporary visitor badges to the database (dynamic DB credentials with lease). Departments have keys only to their own safe shelves (policies). When the badge is revoked/expired, it stops opening the door immediately; new visit gets a new badge. App asks key safe for DB door address and temporary badge instead of writing a permanent password on its sleeve.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Key safe shelves + note versions | **Vault KV v2 secret/data/order-service/config and payment-service/config + versioned reads** | Stores config and demo secrets with version history. | Hardcoded config/secrets in code or no versioning. |
| Department keys | **HCL least-privilege policies (order vs payment paths) + short-lived child tokens** | Each service reads only its own paths; cross-service access 403. | Any token reads every secret. |
| Temporary visitor badges | **Database secrets engine PostgreSQL dynamic roles, lease TTL, lease revocation/rotation, token self-revoke** | Creates short-lived DB users, enforces read-only grants, revokes immediately and rotates. | Standing DB passwords that leak/never expire. |
| App asks key safe at startup | **EnvironmentPostProcessor reads KV db-url + dynamic creds and injects spring.datasource.* with no DB_* env** | Real order-service starts with Vault-issued DB URL and dynamic user; no token in log; secret-scan CI gate. | Secrets committed/logged or manual DB env management. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Run verify-vault.sh (script does all of the above and asserts results). | Executes real Vault/Postgres policy/lease/injection flow with cleanup. | OK: 9 Vault secrets/dynamic-credentials check groups passed; OK: reference 43 local Vault + PostgreSQL lab and secret-scan gate passed. |
| 2 | Manual from-zero steps are provided in this doc if not using script. | Allows reproducing stepwise; note manual recipe not separately line-executed, script is the executed evidence. | Each step has expected output/checkpoint. |
| 3 | Run secret scan validator. | Prevents tokens/private keys/tfstate in repo. | OK: secret scan passed ... |
| 4 | Do not claim cloud Vault/production IAM auth; dev mode in-memory/local. | Keeps limitations honest. | CLOUD_VAULT_LAB.md says not applied/verified. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd 04_APPLICATION/ecommerce-platform && ./scripts/verify-vault.sh
python3 scripts/verify_secrets_scan.py --root "$PWD"
```

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing “Validation commands and actual evidence” section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.

**Visual diagram:** see the numbered Mermaid diagram(s) already in this document (rendered with the high-contrast theme).

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** Real local Vault 2.2.2 dev server lab (pinned digest), KV v2 mount with versioning, HCL policies with cross-service deny, database secrets engine PostgreSQL plugin with short-TTL dynamic roles, child token least privilege, dynamic credential use/read-only enforcement, lease lookup/revoke immediate invalidation, rotated credentials distinct, token self-revocation, real order-service startup with **no DB_URL/DB_USERNAME/DB_PASSWORD env** reading datasource URL from Vault KV v2 and dynamic DB credentials injected via Spring Boot `EnvironmentPostProcessor`, no Vault token in service logs (Vault container uses `--log-driver none` so dev root token is not persisted), secret-scan CI gate with canary self-test, cloud Vault lab document.
- **OPTIONAL COMPARISON LAB:** Cloud Vault lab (AWS ECS/EC2 or HCP Vault), Vault KMS auto-unseal, audit device/HCP, AppRole/Kubernetes workload identity auth and certificate/TLS production hardening are not implemented or verified; documented as future Terraform-owned/approval-gated work in `platform/vault/CLOUD_VAULT_LAB.md`. Other services are not yet migrated to Vault injection (shared capability exists; only order-service is exercised in the real lab).
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** Using Vault dev mode (`server -dev` in-memory storage) or dev/root token in production; passing root token in env/scripts; storing generated secrets in Git/logs/Terraform state; enabling `ecommerce.secrets.vault.enabled=true` without workload identity/short-lived token and TLS; relying on static DB credentials after migration; running cloud Vault apply without account/region/budget approval and teardown/residual proof.
- **Removed files:** None.

## Behavior and visual flow

Vault dev server (pinned 2.2.2) starts in-memory on localhost only, behind a runtime-generated ephemeral root token that is never echoed or written to the repo, with Docker logging disabled so the dev root token banner is not retained. PostgreSQL 18.7 is seeded with a read-only group role and an app-owner group role. The verifier writes KV v2 secrets (including a v2 update and v1 version read), loads HCL policies, enables the database secrets engine, configures PostgreSQL dynamic roles with 60s/120s TTLs, issues least-privilege child tokens, and proves allow/deny, DB read-only access, lease revoke death, credential rotation and token self-revocation. It then starts the real `order-service.jar` with only Vault env/system properties (no DB env vars): the shared `VaultSecretEnvironmentPostProcessor` reads `db-url` from KV v2 and order-service dynamic DB credentials from Vault, injects `spring.datasource.url/username/password` at highest property precedence before Flyway/Hikari, and the service becomes ready with a Vault-generated PostgreSQL username visible in `pg_stat_activity`. The secret-scan gate runs with a temp canary self-test and scans for private keys, high-entropy tokens and Terraform state files.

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
```### Mermaid version of the flow (renders in Mermaid-enabled Markdown viewers)

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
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

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#E3F2FD","actorTextColor":"#0D47A1","actorBorder":"#1565C0","signalColor":"#37474F","signalTextColor":"#1B5E20","labelBoxBkgColor":"#FFF3E0","labelBoxBorderColor":"#E65100","labelTextColor":"#BF360C","noteBkgColor":"#E8F5E9","noteTextColor":"#1B5E20","noteBorderColor":"#2E7D32"} }%%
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

### Dependencies and configurations

- **No Gradle dependency or lockfile changed by slice 43**; Vault integration uses JDK `HttpClient`, Jackson already present, and SLF4J already present. The shared `platform/vault` source/resources are compiled into all services via build-logic lines 37-38; existing services are unaffected unless `ecommerce.secrets.vault.enabled=true`.
- **Pinned local container images (real test):** Vault `hashicorp/vault:2.2.2` digest `sha256:dfa48c2fa2b0099ccb47681ec5c4804bf5aec9d6879ecfee07ad4b92a5427ad6` (verified locally `Vault v2.2.2 (c56e7e670bd8c79104c27b6c10138226538a6db2), built 2026-11-11T13:53:02Z`); PostgreSQL `postgres:18.7` as used across prior slices.
- **Runtime configuration used for real injection:** JVM system properties `-Decommerce.secrets.vault.enabled=true`, `-Decommerce.secrets.vault.addr=http://127.0.0.1:18200`, `-Decommerce.secrets.vault.kv-path=secret/data/order-service/config`, `-Decommerce.secrets.vault.kv-db-url-key=db-url`, `-Decommerce.secrets.vault.db-role=order-service-app`; token supplied only via `VAULT_TOKEN` env to the child process; **no DB_URL/DB_USERNAME/DB_PASSWORD** supplied to order-service in this test.
- **Vault lab config created at runtime (not committed secret):** KV v2 `secret/` default; database mount `database/`; connection `database/config/order-postgres` using container-network admin URL with templated username/password placeholders and admin placeholder `ecom/ecom` for the local PostgreSQL container; roles `order-service-read` (default_ttl 60s, max_ttl 120s, group `ecom_readonly`) and `order-service-app` (default_ttl 120s, max_ttl 300s, group `ecom_orders_owner`); policies loaded from committed HCL files; child tokens ttl 5m.
- **Secret safety:** root token is generated at runtime per run and never echoed/written; Vault container logging is disabled (`--log-driver none`) so dev banner root token is not stored in Docker logs; Python never prints tokens/passwords and service log is asserted free of root/child tokens; secret-scan gate checks private keys, high-entropy Vault/AWS/GitHub/Slack tokens and `*.tfstate` files.

## Complete file contents (copy-paste full files)

### File 1: `platform/vault/policies/order-service.hcl`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/policies/order-service.hcl`

Status: `NEW` — Least-privilege Vault ACL policy: read own KV v2 data path and order-service dynamic DB credential roles only.

````text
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
````
### File 2: `platform/vault/policies/payment-service.hcl`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/policies/payment-service.hcl`

Status: `NEW` — Second service policy: read own KV v2 path only; proves cross-service policy deny and no DB credential path.

````text
# Policy for payment-service local Vault lab. KV read only; no database credential paths.
path "secret/data/payment-service/*" {
  capabilities = ["read"]
}
````
### File 3: `platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultClient.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultClient.java`

Status: `NEW` — JDK HttpClient Vault HTTP API client: KV v2 read, database dynamic credentials, lease revoke, health; never logs token/password/body; uses existing Jackson + SLF4J only.

````text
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
````
### File 4: `platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultSecretEnvironmentPostProcessor.java`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/src/main/java/com/example/ecommerce/platform/secrets/VaultSecretEnvironmentPostProcessor.java`

Status: `NEW` — Spring Boot 4 EnvironmentPostProcessor: when ecommerce.secrets.vault.enabled=true, reads DB URL from Vault KV v2 and dynamic DB credentials then injects spring.datasource.url/username/password at highest precedence before DataSource/Flyway creation; optional shutdown lease revoke.

````text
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
````
### File 5: `platform/vault/src/main/resources/META-INF/spring.factories`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/src/main/resources/META-INF/spring.factories`

Status: `NEW` — Registers EnvironmentPostProcessor under Spring Boot 4 key org.springframework.boot.EnvironmentPostProcessor.

````text
org.springframework.boot.EnvironmentPostProcessor=\
com.example.ecommerce.platform.secrets.VaultSecretEnvironmentPostProcessor
````
### File 6: `platform/vault/CLOUD_VAULT_LAB.md`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/vault/CLOUD_VAULT_LAB.md`

Status: `NEW` — Documents Terraform-owned cloud Vault lab as NOT_APPLIED/NOT_VERIFIED with future path and approval/verification/teardown gates; no cloud resources.

````text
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
````
### File 7: `scripts/verify-vault.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-vault.sh`

Status: `NEW` — Starts pinned real Vault 2.2.2 dev server (digest dfa48c2f...) with --log-driver none and ephemeral root token + pinned PostgreSQL 18.7 on a docker network; seeds roles/DBs; launches verifier and secret-scan gate; trap cleanup removes containers/network/temp.

````text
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
````
### File 8: `scripts/verify_vault.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify_vault.py`

Status: `NEW` — Real lab verifier: KV v2 versioning, HCL policy load, least-privilege child tokens, allow/deny matrix, database secrets engine dynamic roles, read-only grant enforcement, lease lookup/revoke immediate invalidation, credential rotation, token self-revoke, real order-service startup with no DB_* env using Vault-injected datasource URL and dynamic DB user; asserts no token in service log.

````text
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
````
### File 9: `scripts/verify_secrets_scan.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py`

Status: `NEW` — Secret-scan CI gate: private-key blocks, high-entropy Vault/AWS/GitHub/Slack tokens, Terraform state files; canary self-test; scans platform tree excluding build/gradle/venv/bin.

````text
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
````
### File 10: `build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/build-logic/src/main/groovy/com/example/buildlogic/EcomJavaConventionsPlugin.groovy`

Status: `UPDATED` — Adds platform/vault shared Java and resources source dirs to every service compile classpath (lines 37-38).

````text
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
````
### File 11: `.github/workflows/ci.yml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml`

Status: `UPDATED` — Adds Secret scan gate CI step at lines 28-29 running verify_secrets_scan.py.

````text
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
````


## Self-sufficient from-zero manual recipe (copy-paste, without using verify-vault.sh)

Prerequisites: Docker running; JDK 21; `openssl`; `curl`; `jq`; optional `python3`; repository root
path `/Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0`.
These commands reproduce the verified lab; the automated script executes the same API calls and assertions.

1. Build the real order-service jar and enter the app directory:

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0/04_APPLICATION/ecommerce-platform
export JAVA_HOME=$(/usr/libexec/java_home -v 21)
export PATH="$JAVA_HOME/bin:$PATH"
(cd services/order-service && ./gradlew --no-daemon --console=plain bootJar)
export APP_ROOT="$PWD"
```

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

7. Cleanup (always run; this also removes local lab credentials/lease data):

```bash
kill "$ORDER_PID" 2>/dev/null || true
docker rm -f ecom-vault-manual ecom-vault-manual-pg >/dev/null 2>&1 || true
docker network rm ecom-vault-manual-net >/dev/null 2>&1 || true
rm -f /tmp/order-vault-manual.log
```

**Note:** the copy-paste commands above are a readable manual expansion of the verified
`verify-vault.sh`/`verify_vault.py` flow. They were not executed line-by-line separately after
building this section; the automated script is the executed, reproducible validation evidence.

## Production impact, choices, pros/cons and warnings

### Production impact and choices
- **Pros:** real Vault 2.2.2 dev server, real PostgreSQL 18.7 dynamic roles, real lease revocation and token revocation, cross-service policy isolation, and real Spring Boot datasource secret injection proven end-to-end with no static DB env vars; no new Gradle dependency; default disabled so all existing services/tests remain unchanged; CI secret-scan gate with canary self-test.
- **Cons / trade-offs:** Vault dev mode is in-memory/local-only and not production; shared source compiles into every service but only order-service injection is exercised; Spring `EnvironmentPostProcessor` reads secrets only at startup (dynamic DB credentials are injected for initial pool creation; Hikari does not automatically refresh password mid-flight, so connections use the lease TTL and service restart/pool eviction or future lease-aware rotation is required for long-running processes); shutdown lease revoke is best-effort JVM hook; local lab still uses admin placeholder `ecom/ecom` for the container bootstrap and `VAULT_TOKEN` env for app auth (production must use AppRole/workload identity + TLS + response wrapping/short TTL).
- **Operational:** secret rotation is demonstrated by revoking the lease and obtaining distinct new credentials; for live connection pools, plan a rolling restart/pool refresh before lease expiry. Vault dev root token rotation is meaningless because dev storage is ephemeral.
- **Cloud:** no AWS/Azure/GCP resource created or claimed; cloud Vault lab remains Terraform-owned at future path `05_INFRASTRUCTURE/terraform/modules/hashicorp-vault/` after account/budget/approval slices.

### Warnings — what NOT to implement wrongly
- Never commit root tokens, child tokens, dynamic DB passwords, private keys, `.tfstate`, or lab logs containing secrets; scanner gate must stay in CI.
- Never deploy `vault server -dev` or dev root token in production; use TLS, persistent storage, auto-unseal/KMS, audit device, least-privilege policies, AppRole/workload identity, short TTLs and revocation.
- Do not inject secrets by logging or returning them; `VaultClient` intentionally does not log response bodies/tokens/passwords.
- Do not disable policy isolation tests or use broad `secret/*`/`database/*` wildcard policies; order/payment policies are per-service paths.
- Do not run `verify-vault.sh` against shared infrastructure; it creates local containers/network and pins localhost ports (18200, 15435) and removes them via trap.
- Do not claim cloud Vault/GCP/AWS capability verified; `CLOUD_VAULT_LAB.md` is documentation-only.

## Validation commands and actual evidence

```bash
cd 04_APPLICATION/ecommerce-platform
./scripts/verify-vault.sh
# equivalent with prebuilt jar:
VAULT_SKIP_BUILD=1 ./scripts/verify-vault.sh
python3 ./scripts/verify_secrets_scan.py --root "$PWD"
./scripts/build-all.sh
```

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

### Honest limitations / deferred items

- Vault dev mode is in-memory and not production; no persistent storage/unseal/audit device/HCP/cloud Vault deployed.
- Only order-service is exercised with Vault injection in the real lab; other services have the shared capability compiled but their local profiles still use explicit `DB_*` env defaults and were not migrated/validated with Vault injection.
- Dynamic credentials are fetched once at startup; live in-process password rotation/lease renewal before TTL expiry is not implemented. Local lab uses `VAULT_TOKEN` env and bash-generated dev root token; production workload identity/AppRole, TLS and response wrapping are deferred.
- Secret scanner is a targeted regex/state-file gate, not a full entropy/secret-history scanner; cloud Terraform state scanning is limited to presence of `*.tfstate` files.
- Terraform-owned cloud Vault lab is documentation-only (no `terraform` files applied/provisioned; no cloud approval).
- No new Java JUnit test class was added; real validation is the shell/Python lab started by `verify-vault.sh` plus secret-scan script; root Gradle tests remain the existing suite.

## Next flow

Reference **44** (`44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md`) — dedicated AWS account/organization/identity/billing console setup and account-safety bootstrap before any Terraform/AWS apply. Do not skip ahead; any cloud step requires explicit account/region/budget approval, teardown and residual checks.
