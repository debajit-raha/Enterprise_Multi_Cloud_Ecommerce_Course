# 18 — Decision Guide — Persistence, Identity, AWS Hardening, PQC and Multicloud (Baby-Story Edition)

> **Reference order:** 18 of creation log (decision guide; not a service code slice)
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/18-DECISION_GUIDE_PERSISTENCE_IDENTITY_AWS_PQC_FULL_REFERENCE.md`
> **Document type:** DECISION GUIDE — explains what is used now, when each option fits, pros/cons, and the honest road to AWS/multicloud/PQC. No source code is changed by this document.
> **Status:** DECISION GUIDE CREATED — documentation only
> **Applied in actual repository:** N/A — no code change. This guide explains the code applied in references `01`–`16` and the temporary reference `17`, and it prepares the future numbered slices tracked in `SERVICE_REFERENCE_MAP.md`.
> **Predecessor references:** `17-ANALYTICS-SERVICE_SECURITY_SLICE_FULL_REFERENCE.md` (latest numbered slice; pending apply)
> **Successor planned references:** `19-CONTRACTS_OPENAPI_ASYNCAPI_SCHEMA_REGISTRY_FOUNDATION_FULL_REFERENCE.md` and the numbered roadmap in `SERVICE_REFERENCE_MAP.md`
> **Purpose:** answer common engineering questions in very simple language. Use short sentences. Use small stories. Connect every story to the real technical point. Keep honesty first. Do not call anything “unbreakable.”
> **Immutability rule:** Once a numbered reference or decision guide is created, do not silently rewrite it later. If a decision changes, create a new numbered `.md` and link it from `SERVICE_REFERENCE_MAP.md`.
> **Production deployment gate:** no real cloud deployment is allowed until all mandatory verification gates pass and a deployment report is produced. A failed or skipped gate must mark the report FAILED and block deployment.

## Start here — real-life analogy, why it matters, and numbered visual map (reference 18)

**Analogy in plain words:** Choosing how to run a shop: use a clear notebook instead of a magic box (SQL/JdbcTemplate vs JPA), give staff badges and visitor tags (OAuth2/OIDC, BFF vs headers), build a guarded campus (AWS account/IAM/VPC/backups), and fit doors with a second future-proof lock side-by-side with today’s lock (PQC per-leg migration).

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Clear notebook vs magic auto-writer | **Spring JDBC/JdbcTemplate explicit SQL vs JPA/Hibernate** | Explicit SQL keeps data ownership/transactions obvious for this course; ORM can hide queries and lazy writes. | Surprising writes/performance/ownership confusion. |
| Visitor badge vs coat-check tag | **OAuth2/OIDC resource servers; BFF deferred** | Stateless services validate JWT; browser BFF keeps tokens server-side with cookies/CSRF. | Tokens in browser localStorage or insecure sessions. |
| Guarded campus | **AWS account/IAM/VPC/Terraform/backups** | Separate accounts/OUs, least privilege, private data, cost controls, teardown. | Public databases, shared prod account, runaway bills. |
| Two locks on the same door | **Per-leg PQC inventory/hybrid TLS/hybrid signatures** | Keep classical + PQ together until every leg is verified; never claim end-to-end quantum safety from one lab. | False security claims or broken legacy clients. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Read decision stories slowly and map each analogy to the technical table. | Builds mental model before choosing tools. | Can explain why SQL/JdbcTemplate and OAuth2 were chosen. |
| 2 | Compare options (SQL vs JPA, headers vs BFF cookies, etc.) with pros/cons. | Avoids cargo-culting technology. | Decision trade-offs written in notes. |
| 3 | Use roadmap 19-65 in order; do not skip security/contracts/cloud approvals. | Prevents building on missing prerequisites. | Map pointer advances only after applied validation. |
| 4 | Mark unknown cloud/PQC claims as unverified until tested with approval. | Keeps honesty and safety. | No cloud/PQ capability claimed without evidence. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
grep -n "Decision\|decision\|analogy\|PQC\|BFF" 04_APPLICATION/ecommerce-platform/docs/18-DECISION_GUIDE_PERSISTENCE_IDENTITY_AWS_PQC_FULL_REFERENCE.md | head
python3 04_APPLICATION/ecommerce-platform/platform/pqc/validate_crypto_inventory.py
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
    S1["1. Choose persistence by data shape/ownership"]:::step
    S2["2. Choose identity boundary by client type"]:::security
    S3["3. Choose cloud architecture with approval/cost/teardown"]:::data
    S4["4. Label crypto per leg; migrate only after verification"]:::security
    S5["5. Document decisions and roadmap in order"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## How to read this document

This guide uses tiny stories first. Then it maps the story to real software. Then it shows when to use the option and what it costs. Acronyms are explained in simple words when they first appear.

### Tiny dictionary (short form -> simple meaning)

| Short form | Simple meaning |
|---|---|
| **CRUD** | Create, Read, Update, Delete. Basic data actions. |
| **SQL** | The language used to ask a relational database for data. |
| **JDBC** | Java’s low-level door to a relational database. |
| **JdbcTemplate** | Spring’s helper around JDBC. You write SQL. Spring handles boilerplate. |
| **JPA** | Java standard for mapping Java objects to database tables. |
| **Hibernate** | A popular JPA implementation. It is an ORM. |
| **ORM** | Object-Relational Mapping. It turns Java objects into database rows and back. |
| **JPQL** | JPA’s query language. It looks like SQL but talks about Java entity names. |
| **Spring Data JDBC** | A Spring way to do repositories with simple SQL and aggregate mapping. Less magic than JPA. |
| **Flyway** | Versioned database migration tool. Each migration file changes the schema in order. |
| **DynamoDB** | AWS managed NoSQL key-value/document database. |
| **GSI** | Global Secondary Index. An extra lookup path in DynamoDB. |
| **Outbox** | A database table that stores events to publish later. Saves business data and event in one transaction. |
| **Kafka** | Durable event log/streaming platform. |
| **Schema Registry** | A service that stores event contract schemas and checks compatibility. |
| **OAuth2** | Standard for authorization: who may do what. |
| **OIDC** | Identity layer on top of OAuth2. Tells us who the user is. |
| **JWT** | Signed token carrying claims: issuer, audience, expiry, scopes, subject. |
| **Keycloak** | Open-source OIDC/OAuth2 identity provider. Used locally in our tests. |
| **Cognito** | AWS managed identity provider service. |
| **Access token** | Short-lived key. Shows what the caller may do. |
| **Refresh token** | Longer-lived key. Used to get a new access token. Must be rotated. |
| **Bearer header** | `Authorization: Bearer <token>` in an HTTP header. |
| **Cookie** | Small value a browser sends automatically to a site. Convenient but needs CSRF protection. |
| **CSRF** | Cross-Site Request Forgery. A bad site makes the browser send a request the user did not intend. |
| **BFF** | Backend-for-Frontend. A small server that holds tokens for a browser UI. |
| **PKCE** | Proof Key for Code Exchange. Safer OAuth2 login for public browser/mobile clients. |
| **AWS** | Amazon Web Services cloud platform. |
| **VPC** | Virtual Private Cloud. A private network inside AWS. |
| **IAM** | Identity and Access Management. Controls who can call which AWS action. |
| **KMS** | Key Management Service. Managed encryption keys. |
| **HSM** | Hardware Security Module. Tamper-resistant hardware for keys. |
| **Vault** | HashiCorp Vault. Secret manager for passwords, keys and dynamic credentials. |
| **Terraform** | Infrastructure as Code. Declares cloud resources in files. |
| **CDK** | AWS Cloud Development Kit. Isolated teaching stack only in this workspace. |
| **TLS / mTLS** | Encrypted connection / mutually authenticated encrypted connection. |
| **PQC** | Post-Quantum Cryptography. Algorithms designed to resist future quantum computers. |
| **Hybrid PQ TLS** | Normal classic key exchange combined with a post-quantum key exchange. |
| **Multicloud** | Running on more than one cloud, such as AWS, Azure and GCP. |

---

## Chapter 1 — Data and CRUD: “The Toy Shop Notebook”

### 1.1 Baby story

A small toy shop has many toys. The shop owner writes each toy in a notebook. Each line says: toy name, price, stock, and who changed it.

One helper is very careful. The owner says, “Write this exact line in the notebook.” The helper writes the exact line. Nothing is guessed. Nothing is hidden. This helper is like **JdbcTemplate with explicit SQL**.

Another helper is very clever. The owner says, “Save this Toy object.” The helper invents the table rows, remembers old objects, and later writes them when it feels ready. This helper is like **Hibernate/JPA ORM**. It saves typing for simple objects. But sometimes it writes late, writes extra queries, or surprises the owner.

A third helper keeps the notebook, but uses a small library of named actions. This is like **Spring Data JDBC**. It is closer to the notebook than full Hibernate, but still reduces some typing.

For the toy catalogue, the shop uses an **index card box** instead of the notebook. Fast lookup by card number. That is like **DynamoDB** for `catalog-service`.

### 1.2 What this codebase actually uses

The eight services in this workspace use:

- **PostgreSQL + Flyway + Spring `@Transactional`**.
- **Spring `JdbcTemplate` with explicit SQL** for order, inventory, payment, invoice, audit, notification and analytics.
- **AWS SDK v2 with DynamoDB** for `catalog-service`.
- **No JPQL, no JPA entities and no Hibernate** in the slices created in references `01`–`17`.

Exact examples in our code:

- `SELECT ... FOR UPDATE` in inventory, order, payment, invoice to lock a row safely.
- Unique constraints for idempotency keys.
- Transactional outbox inserts in the same database transaction as the business change.
- Database triggers to block `UPDATE`/`DELETE` on append-only audit records.
- Monthly PostgreSQL partitions for audit data.

### 1.3 Why explicit SQL/JdbcTemplate is used here

**Pros**

- Clear control. We know the exact SQL that runs.
- Clear locks. `FOR UPDATE` and conditional updates are visible.
- Strong for Postgres features: JSONB, partitions, partial indexes, triggers, `SKIP LOCKED`.
- Easy to prove payment and outbox correctness in tests.
- Less hidden magic. Query plans and indexes are easier to inspect.
- Good performance when SQL is tuned and indexes are correct.

**Cons**

- More manual mapping code. We write row mappers ourselves.
- More discipline needed. Never build SQL by joining user text.
- Schema changes need migrations and careful tests.
- Less automatic convenience for simple CRUD screens.

### 1.4 When JPA/Hibernate/JPQL fits better

**Good fit**

- Simple CRUD applications with many similar forms.
- Rich object graphs with relationships and cascades.
- A team already skilled in JPA and a database that needs portability first.

**Bad fit or risky**

- Heavy custom SQL, partitions, triggers, outbox locks, `SKIP LOCKED`.
- Mixed with JdbcTemplate on the same tables without a clear rule.
- Cases where N+1 queries or lazy loading can hurt latency.

**Pros of JPA/Hibernate/JPQL**

- Less boilerplate for basic CRUD.
- Dirty checking and relationship management.
- JPQL is database-independent for simple queries.

**Cons of JPA/Hibernate/JPQL**

- N+1 queries if relationships are not fetched carefully.
- Lazy loading can fail outside a transaction or trigger surprise queries.
- Flush ordering and locking are less obvious.
- JPQL cannot express many Postgres-specific production patterns cleanly.
- Extra memory and complexity for high-throughput tuned paths.

### 1.5 Is our choice “production friendly, high performing and robust”?

**Honest answer:** For this bounded context, **yes for the current slices**, but not complete yet.

What is already strong:

- Explicit transactions and row locks.
- Idempotency keys and request hashes.
- Outbox rows saved with the business mutation.
- Real PostgreSQL 18.7 integration tests and real DynamoDB Local tests.
- Real Keycloak security tests.
- Flyway migrations and append-only audit triggers.

What is not done yet for “high performing CRUD at production scale”:

- Load/stress benchmarks and latency SLO tests.
- Query-plan review and index tuning under realistic data volume.
- Connection pool sizing per service under real concurrency.
- Caching/read-scale strategy where needed.
- DynamoDB capacity mode, hot-partition review and adaptive capacity evidence.
- Cloud database tuning, backups, PITR, replicas, failover drills.
- Observability for slow SQL and saturation.

**Decision now:** Keep **JdbcTemplate + explicit SQL + Flyway** for these services. Do not add Hibernate just for fashion. Add performance tests and cloud tuning in future numbered slices. If a future service is mostly simple CRUD, evaluate JPA/Spring Data JDBC in a separate decision note before changing direction.

### 1.6 Multicloud data rule

Use a **persistence port** (an interface owned by the service) and an **adapter** (the database code behind it). The domain code should not know AWS or Azure SDK classes. `catalog-service` already follows this shape: `ProductRepository` is the port; `DynamoProductRepository` is the adapter. That makes a future Cosmos DB/Firestore adapter possible without rewriting product rules. Do not pretend databases are identical. Conditional writes in DynamoDB are not the same as Cosmos DB ETags or Firestore transactions. Document the difference.

### 1.7 Where the notebook analogy is not exact

A notebook is one writer and one copy. A database has many connections, locks, MVCC snapshots, retries, replication and crash recovery. A real database has transaction isolation and concurrency rules. The story is only a learning bridge. Always test against the real database engine.

---

## Chapter 2 — Identity: “The School Gate Pass”

### 2.1 Baby story

A school has a gate. A visitor shows a **short-lived pass**. The pass says: name, which rooms they may enter, which school issued it, and when it expires. That is an **access token** (JWT). The school guard checks the pass carefully: signature, issuer, audience, expiry and room permissions (scopes).

The visitor got the pass from the **school office**. The office checks the person’s identity. That is **OIDC login**. The office is the **identity provider**: Keycloak locally, Cognito or another IdP in cloud.

The visitor does not keep the pass forever. Later they use a **renewal slip** to get a new pass. That is a **refresh token**. If the renewal slip is stolen, bad things happen. So every use must change the slip to a new one. If an old slip is used again, the school must lock the whole family of slips. That is **refresh-token rotation with reuse detection**.

For machines (service-to-service), there is no browser. A service gets a short-lived pass with its own identity and limited room list. That is **OAuth2 client credentials** with a **bearer header**.

For a browser app, a **concierge desk** (BFF) holds the tokens. The browser only holds a **locked cookie** (HttpOnly, Secure, SameSite). The concierge checks a **special anti-forgery token** on each changing request. That is **CSRF protection**.

### 2.2 OAuth2 vs OIDC vs Keycloak vs Cognito

They are not competitors on one list:

- **OAuth2** = rules for authorization and tokens.
- **OIDC** = identity layer on top of OAuth2. Adds login and user identity.
- **Keycloak** = an identity provider product that speaks OIDC/OAuth2.
- **Cognito** = AWS managed identity provider.
- **Entra ID / Okta / Auth0** = other managed identity providers.

Our microservices are **OAuth2 resource servers**: they check the JWT and enforce scopes. They do not own user passwords. They do not run login pages.

### 2.3 Which identity provider to use, and when

| Situation | Best fit | Pros | Cons / care |
|---|---|---|---|
| Local development and tests | **Keycloak** real container | Real OIDC tokens and JWKS. Good for course and repeatable tests. Red Hat-backed open source. | Must not run `start-dev` as production. Ops work if self-hosted. |
| AWS-first deployment, small ops team | **Amazon Cognito** | Managed scaling, AWS integration with API Gateway/ALB, less server maintenance. | Feature/customization limits. Some OIDC details differ from Keycloak. Vendor coupling. |
| Multi-cloud or on-prem enterprise SSO | **Keycloak production** or managed enterprise IdP | Portable, full control over realms/mappers/flows. Works outside AWS. | You own HA database, backups, upgrades, TLS, key rotation, monitoring. Real operational cost. |
| Existing enterprise identity | **Entra ID / Okta / Auth0** | Strong SSO/MFA/federation. | Cost and integration work. |
| Service-to-service | **OAuth2 client credentials** at the IdP | Short-lived service tokens, explicit scopes. | Must manage client secrets securely and rotate them. Add mTLS where sensitive. |

**Honest recommendation:**

- Local/course/tests: keep **Keycloak**.
- AWS production: **Cognito** for low-ops AWS-native path, or a hardened production IdP if the business needs enterprise/multicloud identity.
- Do not build our own login/password service. Architecture ADR-0006 forbids it.
- Keycloak in cloud is fine only with HA database, clustering, backups, TLS, observability and key rotation.

### 2.4 Header token vs cookie token (situation-based)

| Situation | Use | Why | Risks to control |
|---|---|---|---|
| Service-to-service API | **Bearer JWT in `Authorization` header** over TLS/mTLS | No browser. No ambient cookie. No CSRF. Simple scope checks. | Short expiry, audience check, scopes, key rotation, no token logging. |
| Mobile app / CLI | Bearer header or secure OS keystore | No ambience if header; can use PKCE login. | Device storage security, short tokens, no secrets in logs. |
| Browser SPA or web UI | **BFF + HttpOnly Secure SameSite cookie** + CSRF protection | Tokens stay server-side. XSS cannot read cookie token. Refresh rotation is central. | CSRF protection, session state, logout/revocation, XSS still acts via BFF requests. |
| Direct microservice calls with cookies | **Avoid** | Cookies are ambient. Every service would need CSRF and session logic. Wrong boundary. | High complexity, CSRF holes, duplicated login code. |

**Do not put refresh tokens in microservices.** Refresh token rotation and session revocation belong to the identity provider and the BFF/session layer.

### 2.5 Current code check

References `10`–`17` made all eight services use **JWT bearer header validation** with:

- issuer check
- audience check
- expiry check
- JWKS key loading
- `SCOPE_*` authority mapping
- deny-by-default
- RFC 9457 `401`/`403` Problem Details with correlation ID
- real Keycloak Testcontainers

Current gaps (honest):

- No browser BFF or cookie/refresh-rotation flow yet. That is planned as reference `40`.
- No service-to-service client-credentials login flow fully wired between services yet. Planned with checkout/internal slices and reference `41`.
- No production IdP configuration (Cognito/Entra/production Keycloak) yet. Planned with AWS Terraform slices.
- No PQC-signed JWTs. PQC is separate; see Chapter 4.

### 2.6 Where the gate-pass analogy is not exact

A paper pass cannot be copied secretly. A JWT can be copied if stolen. TLS protects the trip. Short expiry limits damage. Refresh tokens need rotation and reuse detection. Revocation is hard for stateless JWT; it depends on short expiry, key rotation and IdP session controls.

---

## Chapter 3 — AWS Hardening: “The Castle with Many Rooms”

### 3.1 Baby story

A castle has many rooms. The outer gate has a guard and a strong door. That is **CloudFront/WAF/API Gateway/ALB** and **TLS**.

Inside the castle, servers live in private rooms. No stranger can walk directly to the kitchen. That is **VPC private subnets** and **security groups**.

Staff wear badges that open only the doors they need. That is **IAM roles** and least privilege.

The key safe is locked. Keys are not written on the wall. That is **KMS / Secrets Manager / Vault**.

The castle blueprint is written and versioned. Nobody builds a secret room by hand. That is **Terraform**.

A guard watches every door and writes a log. That is **CloudWatch / OpenTelemetry / ELK / audit records**.

A new builder is not allowed to enter with an old long-lived key. CI gets a short-lived badge from the identity provider. That is **OIDC federation for CI**.

### 3.2 Are we “all good with no gaps” today?

**No. Be honest.**

Current application code is good for local/test correctness and security fundamentals. It is **not yet complete AWS production hardening**.

What is already done:

- Eight services build with independent Gradle builds.
- Real PostgreSQL, MinIO, DynamoDB Local and Keycloak tests.
- JWT resource-server security with scopes, deny-by-default and ownership checks where needed.
- Transactional outbox rows for events.
- Idempotency and conflict handling.
- Health/readiness/info endpoints.
- RFC 9457 error model with no secrets/PII leakage.
- Course references, decision map and reproducible tests.

What is still missing for real AWS hardening:

1. **No Terraform roots implemented yet.** No state bucket/encryption/locking, VPC, subnets, security groups, IAM roles, KMS keys, ECR, RDS/Aurora, DynamoDB IaC, S3 policies, ALB/API Gateway/CloudFront/WAF.
2. **No real AWS deployment or cloud integration tests yet.** No approved account/region/budget.
3. **No real Kafka relay or Schema Registry yet.** Outbox rows exist, but publishers/consumers are later slices.
4. **No checkout saga or full HTTP flow across services yet.** Each service slice works locally; end-to-end business checkout needs later integration slices.
5. **No BFF/cookie/refresh-rotation session layer yet.** That is correct for backend APIs, but a browser UI needs it.
6. **No service-to-service client-credentials/mTLS wiring yet.**
7. **No Vault/KMS/secret rotation implementation yet.**
8. **No observability stack and alerts/dashboards yet.**
9. **No load/performance tests proving high-throughput CRUD or latency SLOs.**
10. **No chaos/black-box/deployment report gate execution yet.**
11. **No PQC lab evidence yet.**
12. **No Azure/GCP portability slices yet.**
13. **Reference `17` analytics security is created and temp-validated, but not yet applied in actual repo.**
14. **Reference `18` this guide is documentation only; future slices `19+` are planned in the map, not implemented.**

So we can continue. But we must not call the platform “production hardened” until those gates are done and evidenced.

### 3.3 High-performance CRUD checklist (what we still need)

| Area | What to do | Proof |
|---|---|---|
| SQL indexes | Add indexes for real query shapes. Check `EXPLAIN (ANALYZE, BUFFERS)`. | Query-plan evidence and load tests. |
| Connection pool | Tune Hikari pool per service and DB limit. | Saturation and latency tests. |
| Pagination | Keyset/cursor pagination. Avoid deep `OFFSET`. | Large dataset tests. |
| Locks | Short transactions. Lock only needed rows. | Concurrency and deadlock tests. |
| DynamoDB | Pick on-demand or provisioned capacity carefully. Check hot partitions and GSI cost. | Real DynamoDB Local access pattern tests plus cloud lab later. |
| Caching | Only add cache after measuring. Plan invalidation. | Hit ratio and stale-data tests. |
| Observability | Metrics for p50/p95/p99, errors, DB time, outbox lag. | Dashboards and alarms. |
| Load tests | Real HTTP load against real local dependencies. No fake numbers. | Saved reports. |
| Chaos/edge | Kill dependencies, slow DB, expired token, duplicate events. | Failure-mode evidence. |

### 3.4 AWS building blocks and simple choices

| Need | Recommended first choice | Why | Care |
|---|---|---|---|
| Network isolation | VPC with private subnets in 2 AZs | Services not exposed directly. | NAT/VPC endpoint cost. |
| Container runtime | ECS Fargate | Matches ADR-0001. No server patching. | Task sizing and autoscaling. |
| Images | ECR with immutable digest deploy | Same artifact promoted. | Scan and retention. |
| Database | RDS/Aurora PostgreSQL for transactional services | Matches current SQL and Flyway. | Backups, PITR, failover, connection limits. |
| DynamoDB | Single table + GSI1 for catalog; PITR/encryption/alarms | Matches current access patterns. | Capacity and hot partition monitoring. |
| Object storage | S3 with KMS, versioning, block public access | Invoice documents. | Lifecycle, presigned URL scope. |
| Edge | API Gateway/ALB (+ CloudFront/WAF in full profile) | JWT authorizer, throttling, private integration. | Cost and profile choice. |
| Secrets | Secrets Manager/SSM or Vault | No secrets in Git/Terraform state. | Rotation and access policy. |
| Keys | KMS | Managed encryption and signing controls. | Key policy and deletion window. |
| Observability | OpenTelemetry + CloudWatch/X-Ray or Prometheus/Grafana/ELK | Metrics, traces, logs. | Redaction before shipping logs. |
| IaC | Terraform primary; CDK isolated lab only | One owner per resource. | Never share resources between Terraform and CDK. |

### 3.5 Where the castle analogy is not exact

A castle wall is physical. Cloud security is configuration plus identity policies plus software. One bad IAM policy or one public bucket can open a door. Security is continuous verification, not one-time building.

---

## Chapter 4 — PQC: “New Locks for Tomorrow”

### 4.1 Baby story

Today’s locks are strong for today. Tomorrow, a new kind of machine might open some old locks quickly. That machine is a **quantum computer**. We do not know exactly when it will be strong enough. So we plan calmly.

A door has three different lock jobs:

1. **The trip lock** — protects the message while traveling. This is **TLS key exchange**.
2. **The signature lock** — proves who signed a document or token. This is **digital signature**.
3. **The room lock** — protects stored data. This is **symmetric encryption** at rest.

A new lock on the front gate does not change the lock on the kitchen door. That is why we label **each leg** separately.

Also, “harvest now, decrypt later” means an attacker may copy encrypted traffic today and try to decrypt it years later. Long-lived secrets and data need early attention. Short-lived access tokens are less exposed, but token signatures still matter.

### 4.2 Honest PQC status in this project

- Current JWT validation uses classical cryptography from the JVM/Keycloak stack, typically RSA/ECDSA.
- No PQC token signing is implemented or claimed.
- No hybrid PQ TLS is verified or claimed.
- ADR-0012 requires per-leg labels and verification. We follow that.
- Do not write our own cryptography. Use vetted libraries, IdP features, KMS/HSM and platform TLS policies only after official verification.

Labels to use for every connection leg:

```text
PQ_VERIFIED
PQ_SUPPORTED_UNVERIFIED
CLASSICAL_ONLY
NOT_ASSESSED
NOT_APPLICABLE
```

### 4.3 What “futuristic multicloud” means for PQC

- Keep **crypto-agility**: algorithm choices from configuration, versioned policy, rotation runbook.
- Inventory every leg: browser→edge, edge→API gateway, gateway→service, service→DB, service→Kafka, Kafka→Flink, service→S3, IdP JWKS, webhook HMAC.
- Run a hybrid PQ TLS lab only after region/load-balancer/client support is verified.
- Run a PQC signature lab only after key service/KMS/HSM API support is verified.
- Keep old classical fallback during migration and document downgrade risks.
- Do not claim “quantum-safe” because one load balancer enabled a hybrid group.

### 4.4 Where the lock analogy is not exact

A quantum computer does not “pick” symmetric AES keys easily just by existing; key size matters. The real risk differs across key exchange, signatures and symmetric keys. Use NIST standards and official provider docs. Keep the claims precise.

---

## Chapter 5 — Multicloud: “Same Recipe, Different Kitchen”

### 5.1 Baby story

One recipe makes a cake in many kitchens. The recipe is the same: mix flour, sugar, eggs, bake. But one kitchen has a gas oven, another has electric. One has a small fridge, another has a big one. You do not carry one stove across every kitchen. You write the steps clearly and handle each kitchen’s tools.

The **recipe** is our business contract: APIs, events, domain rules, tests.
The **kitchen tools** are cloud services: RDS vs Azure Database vs Cloud SQL, DynamoDB vs Cosmos DB vs Firestore, SQS vs Service Bus vs Pub/Sub, Cognito vs Entra vs Cloud IAM.

### 5.2 Rules that keep us aligned

1. Same **OpenAPI/event contracts** across clouds.
2. Same **domain behavior** and tests.
3. **Adapters** for storage, messaging, identity and object storage.
4. **Separate Terraform roots and state** per cloud and environment.
5. No universal magic module that hides big provider differences.
6. Each difference is documented, not hidden.
7. No cloud SDK types leak into domain code.
8. Local tests stay real with local services. Cloud tests run only in approved disposable environments.
9. One owned resource has one IaC owner. Terraform owns platform. CDK isolated lab owns only its own stack.

### 5.3 Current multicloud readiness

**Good now:**

- Service code uses Spring/Java and standard ports/adapters.
- Catalog has a repository port and DynamoDB adapter.
- Storage in invoice uses an `InvoiceStorage` port with S3-compatible adapter.
- Config uses environment variables.
- Security uses standard OIDC/JWT, not a proprietary token format.
- Tests use official/local real services; no mocks for integration.
- Docker images are container-based.

**Still needed:**

- Azure/GCP Terraform roots and adapters.
- Contract tests against alternate managed databases/messaging/identity.
- Async event schema portability and compatibility gate.
- Observability backend abstraction via OpenTelemetry.
- PQC per-cloud capability pairs and evidence labels.

---

## Chapter 6 — Clear decision summary

| Question | Honest answer | What we do next |
|---|---|---|
| Are we using JPQL/Hibernate? | No. We use SQL + JdbcTemplate + Flyway; DynamoDB SDK for catalog. | Keep it. Add performance tuning and tests. |
| Is JdbcTemplate production friendly? | Yes for this system. Explicit, tuned, testable. | Add query-plan/load tests and pool tuning. |
| Should we switch to JPA? | No need now. JPA is good for conventional CRUD, not our lock/outbox/Postgres-heavy paths. | Keep decision documented. Evaluate only per future service. |
| Is Keycloak best for AWS? | Keycloak is best locally and good for self-hosted/multicloud. Cognito is lower-ops on AWS. Managed enterprise IdP fits enterprise identity. | Keep Keycloak local. Add production IdP via AWS Terraform slice. |
| Header token or cookie? | Header bearer for APIs/services. BFF + HttpOnly cookie + CSRF + rotation for browser UI. Never refresh tokens in microservices. | Add BFF slice `40` later. |
| Is our security strong? | Strong fundamentals in code and tests. Not complete for production AWS until infra, secrets, mTLS/client credentials, BFF, PQC labs and evidence exist. | Follow future numbered slices in map. |
| Is our app hardened for real AWS? | Not yet. Local slices are solid; AWS infrastructure and hardening are future slices. | AWS setup `44`, Terraform network/platform/data `45`, runtime/ingress/observability `46`, console verification `47`, metrics visualization `48`. |
| Is it high-performing CRUD? | No benchmark evidence yet. Good patterns exist, but tuning and load evidence are missing. | Performance/stress slice `55`. |
| Is it PQC safe? | No. Classical crypto only today. PQC is a separate verified migration. | PQC lab slice `42`. |
| Is it multicloud ready? | Ports/contracts are friendly. Azure/GCP implementations are future slices. | Portability slices `53`–`54`. |
| Are all gaps gone? | No. Many future slices remain. This guide and map list them in order. | Never skip. Apply `17`, then follow `19+` in map. |

---

## Chapter 7 — Future flow and tracking

`SERVICE_REFERENCE_MAP.md` is the single source of truth for:

- created reference documents `01`–`18`
- applied status
- pending apply turn (`17` analytics security)
- planned future documents `19` through `65`, in implementation order
- decisions, validation log and next-turn pointer

Do not change applied slice files silently. If a decision changes, create a **new numbered `.md`** and update the map. Keep every document complete and self-contained. No “do the same” text. No fake test claims. No deployment without a passed deployment report.

---

## Chapter 8 — Validation of this decision guide

This document changes documentation only. No Java, Gradle, SQL, config or service file is changed.

Checks performed:

- File name has the next unused number `18`.
- The file lives under `04_APPLICATION/ecommerce-platform/docs/`.
- All architecture references cited here exist in the workspace.
- `SERVICE_REFERENCE_MAP.md` links this document by number and full relative path.
- Future roadmap in the map is sequential with no gaps and no skipped dependency.
- Existing numbered references `01`–`17` were not modified.
