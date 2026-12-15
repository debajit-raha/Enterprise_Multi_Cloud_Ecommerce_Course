# Post-Quantum Cryptography Scope and Crypto-Agility

- Artifact: A-08
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADRs: ADR-0012
- Capability verification status: **NOT_VERIFIED** (every cloud/PQC capability claim below)

## 1. Position

PQC is treated as a **migration engineering discipline**, not a quantum-computing lecture and not
a marketing checkbox. The course will:

1. inventory every cryptographic dependency;
2. classify data by confidentiality lifetime and harvest-now-decrypt-later exposure;
3. run a hybrid post-quantum TLS lab at a load balancer where the selected region and service
   actually support it;
4. run a post-quantum signature lab for artifact signing where the selected service supports it;
5. test interoperability and negative cases;
6. label exactly which connection legs negotiated post-quantum key exchange and which did not;
7. keep a migration runbook and an exception register.

The course will **not**:

- claim that enabling one load-balancer policy makes the whole system quantum-safe;
- claim a cloud feature exists without an official source, access date and reproduction;
- claim PCI, FedRAMP, FIPS 140-3 or any other certification for the demo;
- implement custom cryptography;
- label AES-256 data-at-rest encryption as "broken" because RSA/ECC key exchange is quantum-
  vulnerable. The threats and migration timelines are different.

## 2. Standards in scope

| Standard | Topic | Teaching use | Status |
|---|---|---|---|
| NIST FIPS 203 | ML-KEM (key encapsulation) | Hybrid key exchange, parameter sets, handshake size/latency | Reference only; implementation via platform/library |
| NIST FIPS 204 | ML-DSA (digital signatures) | Artifact/code signing, key and signature sizes, verification | Reference only; implementation via platform library |
| NIST FIPS 205 | SLH-DSA (stateless hash-based signatures) | Trade-offs, suitability, performance | Reference only |
| NIST IR 8547 | Migration guidance | Prioritization and transition policy | **Status must be re-checked**; the blueprint calls it final October 2026, which is unverified here |

Algorithm and parameter choices are made by the vetted library or cloud service. The course does
not invent parameter sets.

## 3. Cryptographic inventory (required)

### Connection legs

| ID | Leg | Current (proposal) | PQ relevance | Evidence |
|---|---|---|---|---|
| L1 | Browser → CDN/edge | TLS 1.2/1.3 | Key exchange | Negotiated group capture |
| L2 | CDN → API Gateway | Provider-internal TLS | Key exchange | Provider documentation; may be unobservable |
| L3 | API Gateway → VPC Link → ALB | TLS | Key exchange | Listener policy + capture where supported |
| L4 | ALB → ECS service | TLS or plaintext inside VPC | Depends on design | Listener/target configuration |
| L5 | Service → service | HTTP or mTLS | Key exchange | TLS config and test |
| L6 | Service → PostgreSQL | TLS | Key exchange | Connection parameters + capture |
| L7 | Service → DynamoDB | TLS via AWS SDK | Key exchange | SDK/library capability |
| L8 | Service → S3 | TLS via AWS SDK | Key exchange | SDK/library capability |
| L9 | Service → Kafka/Confluent | TLS/SASL | Key exchange + auth | Client config + broker evidence |
| L10 | Service → payment provider | TLS | Key exchange | Client/library capability |
| L11 | Service → OIDC IdP | TLS | Key exchange + JWT signatures | Client/library capability |
| L12 | CI/CD → cloud | TLS + OIDC federation | Key exchange + token signatures | Pipeline evidence |
| L13 | Operator → cloud console/CLI | TLS | Key exchange | Browser/CLI evidence |
| L14 | Artifact signing | ML-DSA candidate | Signature | Sign/verify/tamper test |

### Non-TLS cryptography

| Area | Examples | Action |
|---|---|---|
| Data at rest | Database/storage encryption, backups | Inventory key type and rotation; distinguish from key exchange |
| Key management | KMS/HSM keys, envelope encryption | Inventory key specs, rotation, access policy |
| Passwords | Hashing (if any) | Prefer no password storage; use IdP |
| Tokens | JWT signing algorithms | Inventory algorithm, key size, rotation |
| Certificates | CA hierarchy, leaf certs, trust stores | Inventory issuer, algorithm, expiry |
| Code/artifact signing | Image and SBOM signatures | Inventory algorithm and verification path |
| SSH/VPN | Operator access | Inventory and plan |
| Libraries | JCA providers, TLS libraries | Version and PQ capability matrix |

### Data lifetime classification

| Class | Example | Lifetime | HNDL priority |
|---|---|---|---|
| Short | Session tokens, ephemeral cart data | Minutes-hours | Low |
| Medium | Order records, invoices | Months-years | Medium |
| Long | Audit records, legal/financial records | Years | High |
| Secrets | Keys, credentials | Until rotation | High |

## 4. Migration phases

| Phase | Output | Gate |
|---|---|---|
| 0. Discover | Inventory of legs, algorithms, libraries, certificates, owners | Every leg has an owner and status |
| 1. Classify | Data lifetime and HNDL risk per leg/store | Risk register approved |
| 2. Prioritize | Rank by exposure and feasibility | Migration plan approved |
| 3. Prototype | Hybrid TLS lab, signature lab, client matrix | Evidence captured; limitations labeled |
| 4. Test | Interoperability, performance, negative tests | Results recorded |
| 5. Stage | Apply to non-production environment | Rollback proven |
| 6. Monitor | Dashboards for PQ vs classical handshakes | Alerting and exception register |
| 7. Retire | Remove legacy algorithms where feasible | Exception register updated |

## 5. Capability verification checklist

Every item below is **NOT_VERIFIED** in this workspace. It must be checked against official
vendor documentation and, where possible, a real non-production test before any claim is made.

| ID | Capability to verify | Verification method | Status |
|---|---|---|---|
| PQC-C1 | Load balancer supports a hybrid post-quantum TLS policy in the selected region | Official docs + listener configuration + client handshake capture | NOT_VERIFIED |
| PQC-C2 | The exact policy name and TLS version requirement | Official docs | NOT_VERIFIED |
| PQC-C3 | A test client can negotiate the hybrid group | Client build + `openssl s_client` or equivalent capture | NOT_VERIFIED |
| PQC-C4 | A classical-only client still connects or fails as documented | Negative test | NOT_VERIFIED |
| PQC-C5 | Key management supports ML-DSA sign/verify for the selected key spec and region | Official docs + API call | NOT_VERIFIED |
| PQC-C6 | Private CA supports the required post-quantum key/signature algorithm | Official docs + certificate issuance test | NOT_VERIFIED |
| PQC-C7 | SDK/runtime supports the required algorithms without custom crypto | Library version + test | NOT_VERIFIED |
| PQC-C8 | Handshake logs expose the negotiated group for evidence | Log configuration + sample record | NOT_VERIFIED |
| PQC-C9 | Guardrails can detect a non-compliant TLS policy | Policy/resource-control test | NOT_VERIFIED |
| PQC-C10 | Performance impact is measurable | Benchmark with and without hybrid group | NOT_VERIFIED |
| PQC-C11 | Internal legs (service-to-service, DB, Kafka) can negotiate hybrid groups | Per-leg test | NOT_VERIFIED |
| PQC-C12 | Certificate chain and trust store work with the selected algorithms | End-to-end TLS test | NOT_VERIFIED |

The blueprint's source register cites AWS documentation for ALB/NLB hybrid ML-KEM policies, KMS
ML-DSA and Private CA. Those citations are inputs for verification, not proof. Do not copy policy
names or API parameters from the blueprint into code until the official page is checked and the
access date is recorded.

## 6. Crypto-agility design requirements

1. **No hard-coded algorithm strings** scattered through code. Algorithm selection comes from
   configuration and a small, reviewed provider abstraction.
2. **Inventory metadata is code-adjacent.** Each TLS listener, key, certificate and signing
   operation has an owner and a recorded algorithm.
3. **Rotation is routine.** Keys and certificates have rotation procedures and expiry alarms.
4. **Downgrade is observable.** The system records negotiated protocol/group where the platform
   exposes it.
5. **Algorithm change is testable.** A configuration change must be provable with a handshake or
   signature test, not a hope.
6. **No custom crypto.** Use vetted libraries and platform services.
7. **Separate concerns.** Data-at-rest encryption, key exchange, signatures and password hashing
   are inventoried and migrated separately.
8. **Exception register.** Any leg that cannot be migrated has an owner, reason, expiry and
   compensating control.

## 7. Evidence and labeling rules

Every PQC claim in course material must carry one of these labels:

| Label | Meaning |
|---|---|
| `PQ_VERIFIED` | Negotiated/tested in this environment, with captured evidence |
| `PQ_SUPPORTED_UNVERIFIED` | Vendor documentation says supported; not tested here |
| `CLASSICAL_ONLY` | Tested; no PQ negotiation observed |
| `NOT_ASSESSED` | No inventory or test performed |
| `NOT_APPLICABLE` | Leg does not use public-key key exchange (justify) |

A dashboard must show the count of each label. A course video must not say "quantum-safe"
without naming the leg, the negotiated group and the evidence file.

## 8. Required tests

1. Hybrid TLS handshake with a PQ-capable client: capture protocol, group, cipher, certificate.
2. Classical-only client: confirm documented behaviour (connect or fail).
3. TLS downgrade attempt: confirm the policy refuses it.
4. Wrong/expired certificate: confirm failure.
5. ML-DSA sign → verify → tamper → verify failure → rotate key.
6. Signature size and performance measurement.
7. Handshake latency and CPU measurement under concurrency.
8. Internal leg tests for service-to-service, database and Kafka where supported.
9. Guardrail test: a non-compliant listener is detected.
10. Evidence index with per-leg labels and timestamps.

## 9. Risks and limitations

| Risk | Impact | Mitigation |
|---|---|---|
| Vendor feature unavailable in the selected region | Lab cannot run as designed | Verify first; choose a supported region or mark NOT_ASSESSED |
| Client library does not support the hybrid group | Cannot demonstrate negotiation | Use a documented compatible client; record the limitation |
| Provider-internal legs are unobservable | Cannot prove end-to-end PQ | Label them NOT_ASSESSED; do not overclaim |
| Performance regression | Latency/cost impact | Measure and document |
| Algorithm churn | Material becomes outdated | Re-verify at recording time; version the evidence |
| False sense of security | Bad teaching | Per-leg labels and explicit non-equivalence |

## 10. Open decisions

1. Which region is approved for the PQC lab (feature availability varies).
2. Whether the first PQC lab uses a load balancer, a local TLS test, or both.
3. Whether ML-DSA signing uses a cloud KMS or a local test key first.
4. Whether Private CA is in scope for this course run.
5. Which client(s) are used for the interoperability matrix.
6. Whether a third-party crypto inventory tool is used or the inventory is manual.
7. The exact evidence format for handshake capture and signature verification.
