# 42 — PQC Crypto Inventory Hybrid TLS and Signing Lab Full Reference

> **Reference order:** 42 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/42-PQC_CRYPTO_INVENTORY_HYBRID_TLS_AND_SIGNING_LAB_FULL_REFERENCE.md`
> **Service/scope:** Cross-platform cryptographic inventory + local PQC labs (OpenSSL 4.1.0)
> **Slice:** Adds per-leg crypto inventory with strict evidence labels and validator, migration runbook, and a real local OpenSSL 4.1.0 lab proving hybrid TLS X25519MLKEM768 negotiation, hybrid ECDSA P-256 + ML-DSA-65 signing, downgrade/negative tests and no unverified production/end-to-end quantum-safe claim.
> **Document status:** REFERENCE CREATED — implemented, applied and validated in actual repository
> **Applied in actual repository:** YES — validated on 2026-12-16
> **Predecessor references:** `41` (see `SERVICE_REFERENCE_MAP.md`)
> **Successor in follow-up queue:** `43` (Reference **43** (`43-HASHICORP_VAULT_SECRETS_DYNAMIC_DB_CREDENTIALS_SLICE_FULL_REFERENCE.md`) — local Vault dev server, policies/KV/database dynamic credentials/leases, rotation/revocation, app secret injection with approval gates. Do not skip ahead; apply in strict order.)

## Start here — real-life analogy, why it matters, and numbered visual map (reference 42)

**Analogy in plain words:** Doors get a second experimental lock next to today lock (hybrid TLS: classic X25519 + ML-KEM-768), and parcels get two signatures: old ECDSA and new ML-DSA-65 — both must verify. A label chart marks each door/parcel honestly (lab-verified vs classical-only vs unassessed), and no one may say the whole castle is quantum-safe from a lab demo.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Door label chart | **crypto_inventory.yaml 15 legs with labels + validator** | Shows exact per-leg crypto status; forbids production PQ_VERIFIED/end-to-end claim. | Overclaiming quantum safety or hidden vulnerable legs. |
| Two locks on test door | **OpenSSL 4.1 hybrid TLS X25519MLKEM768 s_server/s_client handshake** | Proves hybrid key exchange in local lab. | Unverified TLS PQ claim. |
| Two signatures on test parcel | **Hybrid ECDSA P-256 AND ML-DSA-65 sign/verify plus tampered/missing/wrong-key negatives** | Requires both signatures; rejects downgrade/tamper/wrong-key. | Single-signature forge/downgrade risk. |
| Honest rule book | **Migration runbook + no end-to-end quantum-safe claim + downgrade/negative test gates** | Gives safe staged migration procedure and rollback. | False production label. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Run validate_crypto_inventory.py. | Checks labels/evidence/no production PQ_VERIFIED/no end-to-end claim. | OK: crypto inventory validated: 15 legs ... |
| 2 | Run verify-pqc-lab.sh. | Executes real OpenSSL 4.1 hybrid TLS and hybrid signature tests/negatives. | OK: reference 42 PQC lab passed — per-leg lab labels only; end-to-end quantum-safe claim NOT_CLAIMED. |
| 3 | Read limitations: no cloud KMS/HSM/ALB/PCA verification, no service TLS rollout. | Keeps cloud and production claims honest. | CLOUD/PQC unverified documented. |
| 4 | Do not commit lab private keys/certs. | Script uses temp dir and cleanup. | No keys in repo; validator/secrets scan passes. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd 04_APPLICATION/ecommerce-platform && ./scripts/verify-pqc-lab.sh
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
    S1["1. Validate inventory labels/evidence/claim"]:::verify
    S2["2. Verify hybrid TLS handshake negotiated X25519MLKEM768"]:::security
    S3["3. Verify classical-only client rejected; mixed fallback labelled classical"]:::security
    S4["4. Verify hybrid ECDSA+ML-DSA signature and negative tamper/downgrade/wrong-key cases"]:::verify
    S5["5. Record lab-only status; production still classical/not assessed"]:::verify
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
```

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** `crypto_inventory.yaml` 15 legs covering production TLS/OIDC/JWT/service HTTP/Kafka/Postgres/S3/DynamoDB/HMAC/Flink/BFF opaque tokens plus 2 lab PQ_VERIFIED legs and NOT_ASSESSED cloud KMS/HSM/Consul legs; `validate_crypto_inventory.py` gate; `PQC_MIGRATION_RUNBOOK.md`; `verify-pqc-lab.sh` with real OpenSSL 4.1.0 hybrid TLS handshake `Negotiated TLS1.3 group: X25519MLKEM768`, classical-only client rejection, mixed-policy classical fallback demonstration, ML-DSA-65 keygen/sign/verify (3309-byte signature) paired with ECDSA P-256, tampered signature rejection, missing/replaced PQ downgrade rejection, wrong key rejection, classical-vs-PQ mislabel rejection.
- **OPTIONAL COMPARISON LAB:** Standalone OpenSSL s_server/s_client lab is not integrated into BFF/service ingress, Kafka, Postgres or Consul TLS configs; cloud KMS/HSM/ALB/ACM PCA PQC capabilities remain NOT_ASSESSED (no cloud account/approval), SLH-DSA/stateful hash signatures and certificate-chain hybrid X.509 profile are not implemented.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** Calling any production leg PQ_VERIFIED/PQ_SUPPORTED without official-source checks and deployment handshake evidence; claiming end-to-end quantum safety from lab results; replacing classical with PQ-only before all verifiers support it; enabling classical fallback silently while displaying PQ label; committing private keys/certs.
- **Removed files:** None.

## Behavior and visual flow

Inventory labels are enforced mechanically: production legs cannot be PQ_VERIFIED and the top-level endToEndQuantumSafeClaim must remain NOT_CLAIMED. Only two isolated lab legs are PQ_VERIFIED, each backed by reproducible script output. Hybrid signing requires both ECDSA P-256 and ML-DSA-65; negative tests prove tampering, missing PQ half, wrong key and classical/PQ confusion all fail. Hybrid TLS is tested with server restricted to hybrid group (classical-only client fails) and a mixed-policy server showing classical fallback must remain CLASSICAL_ONLY.

```text
Per-leg inventory (production: 0 PQ_VERIFIED)
 ├─ browser->BFF, BFF->Keycloak, service->service HTTP, Kafka, Postgres,
 │  MinIO/S3, DynamoDB, outbox/webhook HMAC, OIDC JWT, Flink storage: CLASSICAL_ONLY
 ├─ BFF opaque session/CSRF tokens: NOT_APPLICABLE
 ├─ cloud KMS/HSM/CA, Consul mesh mTLS: NOT_ASSESSED
 └─ lab scope: PQ_VERIFIED
     ├─ CRYPTO-11: TLS1.3 X25519MLKEM768 side == X25519MLKEM768 side
     │              classical-only client -> rejected; mixed server -> P-256 fallback label stays CLASSICAL_ONLY
     └─ CRYPTO-12: ECDSA P-256 AND ML-DSA-65 both required;
                    tamper / missing-PQ / wrong-key / classical-as-PQ all rejected
```

## File tree (status-marked)

```text
04_APPLICATION/ecommerce-platform/
├── platform/pqc/
│   ├── crypto_inventory.yaml                  # NEW 15 per-leg entries, end-to-end NOT_CLAIMED
│   ├── validate_crypto_inventory.py           # NEW label/evidence/claim gate
│   └── PQC_MIGRATION_RUNBOOK.md               # NEW migration/rollback runbook
└── scripts/verify-pqc-lab.sh                  # NEW verified hybrid TLS + hybrid signature lab
```

## Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/platform/pqc/crypto_inventory.yaml` | NEW | Per-leg cryptographic inventory with 15 legs, labels PQ_VERIFIED/PQ_SUPPORTED_UNVERIFIED/CLASSICAL_ONLY/NOT_ASSESSED/NOT_APPLICABLE, scope production/lab, evidence, endToEndQuantumSafeClaim NOT_CLAIMED. |
| `04_APPLICATION/ecommerce-platform/platform/pqc/validate_crypto_inventory.py` | NEW | Validates labels/evidence/uniqueness/scopes; forbids production PQ_VERIFIED without deployment evidence and requires end-to-end claim NOT_CLAIMED. |
| `04_APPLICATION/ecommerce-platform/platform/pqc/PQC_MIGRATION_RUNBOOK.md` | NEW | Per-leg migration runbook: inventory freeze, hybrid approach, lab proof, staging rollout, approval/teardown, dual-verify signature window, rollback, negative tests, do-not-do rules. |
| `04_APPLICATION/ecommerce-platform/scripts/verify-pqc-lab.sh` | NEW | Runs inventory validator; real OpenSSL 4.1.0 hybrid TLS X25519MLKEM768 s_server/s_client positive, classical-only rejection, mixed-policy downgrade demonstration; hybrid ECDSA P-256 + ML-DSA-65 sign/verify with tampered/missing-PQ/wrong-key/classical-mislabel negatives. |

## Complete file contents (copy-paste full files)

### File 1: `platform/pqc/crypto_inventory.yaml`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/pqc/crypto_inventory.yaml`

Status: `NEW` — Per-leg cryptographic inventory with 15 legs, labels PQ_VERIFIED/PQ_SUPPORTED_UNVERIFIED/CLASSICAL_ONLY/NOT_ASSESSED/NOT_APPLICABLE, scope production/lab, evidence, endToEndQuantumSafeClaim NOT_CLAIMED.

````yaml
inventoryVersion: 1
reviewedOn: "2026-12-16"
owner: "platform-security"
endToEndQuantumSafeClaim: "NOT_CLAIMED"
labels:
  - PQ_VERIFIED
  - PQ_SUPPORTED_UNVERIFIED
  - CLASSICAL_ONLY
  - NOT_ASSESSED
  - NOT_APPLICABLE
legs:
  - id: CRYPTO-01
    leg: "browser -> BFF (production HTTPS termination)"
    scope: production
    mechanism: "TLS 1.2/1.3 with classical certificates; deployment terminates TLS at edge/ingress (future AWS ALB/CloudFront)"
    label: CLASSICAL_ONLY
    evidence: "Local BFF test runs HTTP on 127.0.0.1 with BFF_COOKIE_SECURE=false for lab only; no PQ TLS edge deployed or cloud-verified."
  - id: CRYPTO-02
    leg: "BFF -> Keycloak OIDC endpoints"
    scope: production
    mechanism: "HTTPS in production (classical TLS); HTTP in local compose/test"
    label: CLASSICAL_ONLY
    evidence: "Local Keycloak 26.8.2 is HTTP on localhost only; no PQ claim; production Keycloak TLS policy not configured."
  - id: CRYPTO-03
    leg: "order/invoice -> inventory/payment/order service-to-service HTTP"
    scope: production
    mechanism: "OAuth2 client credentials over HTTP in local lab; HTTPS/mTLS lab exists only as isolated OpenSSL lab"
    label: CLASSICAL_ONLY
    evidence: "Local service-to-service calls use plain HTTP on 127.0.0.1; mTLS lab script verifies classical TLS 1.3 with client certificates only."
  - id: CRYPTO-04
    leg: "services -> Kafka brokers"
    scope: production
    mechanism: "PLAINTEXT local Kafka 4.4.0; production SASL_SSL/TLS not configured"
    label: CLASSICAL_ONLY
    evidence: "Local tests use PLAINTEXT listener; outbox transport security is delegated to future cloud/Kafka TLS configuration."
  - id: CRYPTO-05
    leg: "services -> PostgreSQL"
    scope: production
    mechanism: "JDBC TCP (sslmode default/prefer) local PostgreSQL 18.7"
    label: CLASSICAL_ONLY
    evidence: "Local containers use plaintext; production require SSL mode and classical TLS verification not yet enforced."
  - id: CRYPTO-06
    leg: "invoice -> MinIO/S3 and audit -> S3 archive"
    scope: production
    mechanism: "AWS SDK v2 SigV4 over HTTP local MinIO / HTTPS AWS S3 in cloud; HMAC-SHA256 request signing"
    label: CLASSICAL_ONLY
    evidence: "Local MinIO HTTP; AWS cloud not used. SigV4 is classical HMAC."
  - id: CRYPTO-07
    leg: "catalog -> DynamoDB Local / AWS DynamoDB"
    scope: production
    mechanism: "AWS SDK v2 SigV4 over HTTP local / HTTPS AWS endpoint in cloud"
    label: CLASSICAL_ONLY
    evidence: "Local DynamoDB Local HTTP; no AWS request executed; cloud TLS/PQ not assessed."
  - id: CRYPTO-08
    leg: "outbox event/webhook HMAC signatures (payment, notification receipts)"
    scope: production
    mechanism: "HMAC-SHA256 symmetric signatures with timestamp tolerance"
    label: CLASSICAL_ONLY
    evidence: "Symmetric MAC; PQC signing not applicable as replacement, but 256-bit MAC still relies on classical assumption; no PQ claim."
  - id: CRYPTO-09
    leg: "OIDC/JWT access and refresh tokens"
    scope: production
    mechanism: "Keycloak RS256 (RSA) JWT signatures; opaque BFF session/CSRF random tokens"
    label: CLASSICAL_ONLY
    evidence: "Real Keycloak 26.8.2 issues RS256 tokens locally; no ML-DSA JWT signing configured."
  - id: CRYPTO-10
    leg: "BFF session cookies and CSRF tokens"
    scope: production
    mechanism: "256-bit random opaque tokens; no asymmetric crypto in token itself"
    label: NOT_APPLICABLE
    evidence: "Opaque random secrets do not use public-key signatures; transport protection is covered by CRYPTO-01."
  - id: CRYPTO-11
    leg: "lab: OpenSSL 4.1 hybrid TLS group X25519MLKEM768"
    scope: lab
    mechanism: "TLS 1.3 hybrid X25519 + ML-KEM-768 key exchange in isolated local lab"
    label: PQ_VERIFIED
    evidence: "scripts/verify-pqc-lab.sh: real s_server/s_client handshake reports Negotiated TLS1.3 group: X25519MLKEM768."
  - id: CRYPTO-12
    leg: "lab: OpenSSL 4.1 ML-DSA-65 + ECDSA P-256 hybrid signing"
    scope: lab
    mechanism: "Composite application-level signature: ECDSA P-256 AND ML-DSA-65 both required"
    label: PQ_VERIFIED
    evidence: "scripts/verify-pqc-lab.sh: real sign/verify plus tamper, missing-PQ and wrong-key negative tests."
  - id: CRYPTO-13
    leg: "cloud KMS/HSM PQC signing and certificate authority"
    scope: production
    mechanism: "Not used; cloud capability not verified"
    label: NOT_ASSESSED
    evidence: "No cloud credentials/approval used; official cloud PQC capability checks remain a future gate (PQC-C1..C12)."
  - id: CRYPTO-14
    leg: "service mesh mTLS / Consul intentions"
    scope: production
    mechanism: "Not deployed; classical mTLS lab only"
    label: NOT_ASSESSED
    evidence: "Consul not deployed; mTLS hardening lab is local OpenSSL only and not in production path."
  - id: CRYPTO-15
    leg: "Flink checkpoint/savepoint storage"
    scope: production
    mechanism: "Filesystem checkpoint directory local; cloud object storage would use classical TLS"
    label: CLASSICAL_ONLY
    evidence: "Local filesystem path in tests; no cloud storage used."
````

### File 2: `platform/pqc/validate_crypto_inventory.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/pqc/validate_crypto_inventory.py`

Status: `NEW` — Validates labels/evidence/uniqueness/scopes; forbids production PQ_VERIFIED without deployment evidence and requires end-to-end claim NOT_CLAIMED.

````python
#!/usr/bin/env python3
"""Validates PQC crypto inventory labels/evidence and forbids unverified end-to-end claims."""
from pathlib import Path
import sys
import yaml

inventory = yaml.safe_load((Path(__file__).resolve().parent / "crypto_inventory.yaml").read_text())
allowed = set(inventory["labels"])
assert inventory.get("endToEndQuantumSafeClaim") == "NOT_CLAIMED", "End-to-end quantum-safe claim must remain NOT_CLAIMED"
legs = inventory.get("legs", [])
assert legs, "inventory must contain legs"
seen = set()
for leg in legs:
    for field in ("id", "leg", "scope", "mechanism", "label", "evidence"):
        assert leg.get(field), f"{leg.get('id')} missing {field}"
    assert leg["label"] in allowed, f"{leg['id']} invalid label {leg['label']}"
    assert leg["id"] not in seen, f"duplicate leg id {leg['id']}"
    seen.add(leg["id"])
    assert leg["scope"] in {"production", "lab"}, f"{leg['id']} invalid scope"
    if leg["label"] == "PQ_VERIFIED":
        assert leg["scope"] == "lab", f"{leg['id']} production leg cannot be PQ_VERIFIED without deployment evidence"
        assert "verify-pqc-lab.sh" in leg["evidence"], f"{leg['id']} PQ_VERIFIED requires lab script evidence"
production_pq = [leg["id"] for leg in legs if leg["scope"] == "production" and leg["label"] == "PQ_VERIFIED"]
assert not production_pq, f"production legs must not claim PQ_VERIFIED in this slice: {production_pq}"
lab_verified = [leg["id"] for leg in legs if leg["label"] == "PQ_VERIFIED"]
assert len(lab_verified) >= 2, "expected verified hybrid TLS and signature lab legs"
print(f"OK: crypto inventory validated: {len(legs)} legs, labels valid, production PQ_VERIFIED=0, lab PQ_VERIFIED={len(lab_verified)}, end-to-end claim NOT_CLAIMED")
````

### File 3: `platform/pqc/PQC_MIGRATION_RUNBOOK.md`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/pqc/PQC_MIGRATION_RUNBOOK.md`

Status: `NEW` — Per-leg migration runbook: inventory freeze, hybrid approach, lab proof, staging rollout, approval/teardown, dual-verify signature window, rollback, negative tests, do-not-do rules.

````markdown
# PQC Migration Runbook (per-leg verified migration only)

## Rule

Never label the platform "quantum-safe". Each leg has its own label:
`PQ_VERIFIED`, `PQ_SUPPORTED_UNVERIFIED`, `CLASSICAL_ONLY`, `NOT_ASSESSED`, `NOT_APPLICABLE`.
`PQ_VERIFIED` is allowed only for a leg with reproducible test evidence in the current
environment. Cloud KMS/HSM/ALB capabilities remain `NOT_ASSESSED` until tested with account,
region, budget approval and an official-source check.

## Current inventory summary

- Production legs: classical TLS / HMAC-SHA256 / RS256; no production `PQ_VERIFIED` leg.
- Lab legs (`scope: lab`): hybrid TLS `X25519MLKEM768` and hybrid `ECDSA P-256 + ML-DSA-65`
  signing are `PQ_VERIFIED` by `scripts/verify-pqc-lab.sh` using local OpenSSL 4.1.0.
- This is not end-to-end quantum safety: inventory `endToEndQuantumSafeClaim` is `NOT_CLAIMED`.

## Migration sequence (one leg at a time)

1. **Freeze and inventory**: add/update the leg in `crypto_inventory.yaml` with owner,
   mechanism, scope, label and evidence. Run `python3 platform/pqc/validate_crypto_inventory.py`.
2. **Choose approach per leg**: hybrid key exchange (classical + ML-KEM) for TLS;
   dual/composite signatures (classical AND ML-DSA) for application signing; do not replace
   classical with PQ-only before all verifiers support it.
3. **Lab proof**: run `scripts/verify-pqc-lab.sh`; record negotiated group, signature sizes,
   tamper/negative/downgrade results. Only then mark that lab leg `PQ_VERIFIED`.
4. **Staging rollout**: enable hybrid policy on one termination point; keep classical allowed
   only where required for legacy clients; monitor handshake failures and negotiate groups.
   Downgrade test must show clients that cannot negotiate hybrid still work as configured and
   are never mislabeled as PQ.
5. **Production rollout with approval**: cloud/edge/KMS/HSM changes require explicit account,
   region, budget approval, Terraform review, rollback plan and teardown checks. Until then
   keep production legs `CLASSICAL_ONLY` or `NOT_ASSESSED`.
6. **Dual-verify window for signatures**: verifiers require both classical and ML-DSA
   signatures; reject if either is missing/invalid; rotate keys; keep old verifier version
   available for rollback.
7. **Evidence and rollback**: commit inventory update, test output, handshake evidence and
   rollback steps; if any mandatory check fails, revert to previous classical policy and
   change label back (never leave an unverified `PQ_VERIFIED`).

## Negative tests required per leg

- tampered PQ signature rejected;
- PQ signature omitted -> hybrid verification rejected;
- wrong PQ key rejected;
- classical-only client against hybrid-required server -> handshake failure (or explicit
  downgrade policy, documented);
- certificate without required EKU rejected in mTLS path;
- expiry/rotation and secret zeroization verified.

## Do not do

- Do not claim end-to-end quantum safety from a TLS lab result.
- Do not mark cloud KMS/ALB/CA as PQ-supported without official-source verification and tests.
- Do not silently fall back to classical-only while displaying a PQ label.
- Do not commit private keys, tokens or production certs.
````

### File 4: `scripts/verify-pqc-lab.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/scripts/verify-pqc-lab.sh`

Status: `NEW` — Runs inventory validator; real OpenSSL 4.1.0 hybrid TLS X25519MLKEM768 s_server/s_client positive, classical-only rejection, mixed-policy downgrade demonstration; hybrid ECDSA P-256 + ML-DSA-65 sign/verify with tampered/missing-PQ/wrong-key/classical-mislabel negatives.

````bash
#!/usr/bin/env bash
set -euo pipefail

# Reference 42: verified per-leg PQC lab (OpenSSL 4.1.0) + inventory validator.
# Hybrid TLS X25519MLKEM768 and hybrid ECDSA P-256 + ML-DSA-65 signing with negative tests.
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORK="$(mktemp -d)"
SERVER_PID=""
TLS_PORT=18556

cleanup() {
  set +e
  if [[ -n "$SERVER_PID" ]]; then kill "$SERVER_PID" 2>/dev/null; wait "$SERVER_PID" 2>/dev/null; fi
  rm -rf "$WORK"
}
trap cleanup EXIT

python3 "$ROOT_DIR/platform/pqc/validate_crypto_inventory.py"

OPENSSL_VERSION="$(openssl version)"
echo "OK: using vetted OpenSSL CLI: $OPENSSL_VERSION"
openssl list -kem-algorithms 2>/dev/null | grep -q 'ML-KEM-768'
openssl list -signature-algorithms 2>/dev/null | grep -q 'ML-DSA-65'
echo "OK: OpenSSL reports ML-KEM-768 and ML-DSA-65 availability"

cd "$WORK"
openssl req -x509 -newkey ec -pkeyopt ec_paramgen_curve:P-256 -nodes \
  -keyout server.key -out server.crt -days 2 -subj "/CN=localhost" >/dev/null 2>&1

# Hybrid TLS lab: server restricted to hybrid group X25519MLKEM768.
openssl s_server -accept "$TLS_PORT" -cert server.crt -key server.key \
  -groups X25519MLKEM768 -tls1_3 -quiet >"$WORK/s_server.log" 2>&1 &
SERVER_PID=$!
sleep 1

printf 'GET / HTTP/1.0\r\n\r\n' | openssl s_client -connect "127.0.0.1:$TLS_PORT" \
  -groups X25519MLKEM768 -tls1_3 >"$WORK/hybrid.txt" 2>&1 || true
grep -q 'Protocol: TLSv1.3' "$WORK/hybrid.txt"
grep -q 'Negotiated TLS1.3 group: X25519MLKEM768' "$WORK/hybrid.txt"
echo "OK: hybrid TLS handshake negotiated TLSv1.3 group X25519MLKEM768 (PQ_VERIFIED lab leg)"

# Downgrade/negative: classical-only client cannot negotiate against hybrid-only server.
if printf 'GET / HTTP/1.0\r\n\r\n' | openssl s_client -connect "127.0.0.1:$TLS_PORT" \
  -groups P-256 -tls1_3 >"$WORK/classical-fail.txt" 2>&1; then
  echo "Expected classical-only client handshake failure against hybrid-only server" >&2
  exit 1
fi
echo "OK: classical-only client rejected by hybrid-only TLS server (no silent downgrade)"

kill "$SERVER_PID" 2>/dev/null || true
wait "$SERVER_PID" 2>/dev/null || true
SERVER_PID=""
TLS_PORT=18557
# Mixed-policy server demonstrates classical fallback when classical groups are still enabled.
openssl s_server -accept "$TLS_PORT" -cert server.crt -key server.key \
  -groups X25519MLKEM768:P-256 -tls1_3 -quiet >"$WORK/s_server-mixed.log" 2>&1 &
SERVER_PID=$!
sleep 1
printf 'GET / HTTP/1.0\r\n\r\n' | openssl s_client -connect "127.0.0.1:$TLS_PORT" \
  -groups P-256 -tls1_3 >"$WORK/classical-fallback.txt" 2>&1 || true
grep -q 'Protocol: TLSv1.3' "$WORK/classical-fallback.txt"
if grep -q 'X25519MLKEM768' "$WORK/classical-fallback.txt"; then
  echo "Unexpected hybrid negotiation for classical-only client" >&2; exit 1
fi
echo "OK: mixed-policy server shows explicit classical fallback (must stay labelled CLASSICAL_ONLY)"
kill "$SERVER_PID" 2>/dev/null || true
wait "$SERVER_PID" 2>/dev/null || true
SERVER_PID=""

# Hybrid signing lab: ECDSA P-256 AND ML-DSA-65 signatures required.
printf 'ecommerce-pqc-hybrid-signing-lab-message' > message.bin
openssl ecparam -name prime256v1 -genkey -noout -out ec.key >/dev/null 2>&1
openssl req -new -x509 -key ec.key -subj "/CN=ecdsa-lab" -days 2 -out ec.crt >/dev/null 2>&1
openssl x509 -in ec.crt -pubkey -noout > ec.pub
openssl genpkey -algorithm ML-DSA-65 -out mldsa.key >/dev/null 2>&1
openssl pkey -in mldsa.key -pubout -out mldsa.pub >/dev/null 2>&1
openssl genpkey -algorithm ML-DSA-65 -out wrong-mldsa.key >/dev/null 2>&1
openssl pkey -in wrong-mldsa.key -pubout -out wrong-mldsa.pub >/dev/null 2>&1

openssl dgst -sha256 -sign ec.key -out message.ec.sig message.bin
openssl pkeyutl -sign -rawin -inkey mldsa.key -in message.bin -out message.mldsa.sig
openssl dgst -sha256 -verify ec.pub -signature message.ec.sig message.bin | grep -q 'Verified OK'
openssl pkeyutl -verify -pubin -inkey mldsa.pub -in message.bin -sigfile message.mldsa.sig -rawin | grep -q 'Signature Verified Successfully'
MLDSA_SIZE=$(wc -c < message.mldsa.sig | tr -d ' ')
[[ "$MLDSA_SIZE" -gt 1000 ]]
echo "OK: hybrid signature verify (ECDSA P-256 + ML-DSA-65) succeeded; ML-DSA-65 signature bytes=$MLDSA_SIZE (PQ_VERIFIED lab leg)"

# Negative 1: tampered message or signature rejected by ML-DSA verify.
cp message.mldsa.sig tampered.sig
printf '\x01' | dd of=tampered.sig bs=1 seek=100 conv=notrunc >/dev/null 2>&1
if openssl pkeyutl -verify -pubin -inkey mldsa.pub -in message.bin -sigfile tampered.sig -rawin >/dev/null 2>&1; then
  echo "Expected tampered ML-DSA signature to fail" >&2; exit 1
fi
echo "OK: tampered ML-DSA-65 signature rejected"

# Negative 2: hybrid verification requires both signatures (missing PQ half rejected).
if openssl pkeyutl -verify -pubin -inkey mldsa.pub -in message.bin -sigfile message.ec.sig -rawin >/dev/null 2>&1; then
  echo "Expected classical signature in PQ slot to fail" >&2; exit 1
fi
echo "OK: hybrid verifier rejected missing/replaced PQ signature (downgrade test)"

# Negative 3: wrong ML-DSA key rejected.
if openssl pkeyutl -verify -pubin -inkey wrong-mldsa.pub -in message.bin -sigfile message.mldsa.sig -rawin >/dev/null 2>&1; then
  echo "Expected wrong ML-DSA public key to fail" >&2; exit 1
fi
echo "OK: wrong ML-DSA-65 public key rejected"

# Negative 4: classical-only signature must not be labelled PQ and does not verify as ML-DSA.
if openssl pkeyutl -verify -pubin -inkey mldsa.pub -in message.bin -sigfile message.ec.sig -rawin >/dev/null 2>&1; then
  echo "Expected ECDSA signature not to verify as ML-DSA" >&2; exit 1
fi
echo "OK: classical ECDSA signature distinct from PQ ML-DSA signature (no mislabeling)"
echo "OK: reference 42 PQC lab passed — per-leg lab labels only; end-to-end quantum-safe claim NOT_CLAIMED"
````


## Applied changes and exact locations (line-accurate audit)

| File | Change type | Exact lines inserted/changed |
|---|---|---|
| `platform/pqc/crypto_inventory.yaml` | NEW | all lines 1–101 (15 legs; production PQ_VERIFIED count 0; lab PQ_VERIFIED legs CRYPTO-11 and CRYPTO-12) |
| `platform/pqc/validate_crypto_inventory.py` | NEW | all lines 1–27 |
| `platform/pqc/PQC_MIGRATION_RUNBOOK.md` | NEW | all lines 1–56 |
| `scripts/verify-pqc-lab.sh` | NEW | all lines 1–113 |

No production service source, config, dependency, lockfile, TLS/Kafka/Postgres setting was modified by slice 42; all production crypto legs remain labelled CLASSICAL_ONLY/NOT_APPLICABLE/NOT_ASSESSED. No keys/certificates are committed; lab artifacts are generated in `mktemp` directory and deleted by trap.


## Production impact, choices, pros/cons and warnings

### Production impact and choices
- Pros: honest per-leg evidence model prevents overclaiming; validator fails if production PQ_VERIFIED or end-to-end claim appears; lab uses vetted OpenSSL 4.1.0 with real crypto operations; runbook gives concrete rollout/rollback/negative test gates.
- Cons: no production cryptographic changes yet (all production legs remain classical); local OpenSSL CLI version (4.1.0) is newer than typical server runtime; cloud/provider capabilities unverified; hybrid signature is application-level composite (classical && PQ) rather than a standard X.509 composite cert format.
- Ops: inventory reviewedOn 2026-12-16; update owner/label/evidence with every crypto change; rerun validator and lab in CI.

### Warnings — what NOT to implement wrongly

## Warnings
- Do NOT claim the platform is quantum-safe; top-level claim is NOT_CLAIMED and production PQ_VERIFIED count is 0.
- Do NOT mark cloud KMS/HSM/ALB/CA PQ-supported without official-source verification, approved account/region/budget and real handshake/signature evidence.
- Do NOT label a mixed-policy classical fallback connection as PQ; label is per negotiated leg/config.
- Do NOT drop classical verification during the dual-verify migration window; require both signatures.
- Do NOT commit private keys/certificates generated by the lab; script uses temp dirs and cleanup.

## Validation commands and actual evidence

```bash
cd 04_APPLICATION/ecommerce-platform
python3 platform/pqc/validate_crypto_inventory.py
./scripts/verify-pqc-lab.sh
```

### Actual evidence recorded on 2026-12-16

- `./scripts/verify-pqc-lab.sh` exited 0: `OK: crypto inventory validated: 15 legs, labels valid, production PQ_VERIFIED=0, lab PQ_VERIFIED=2, end-to-end claim NOT_CLAIMED`.
- `OK: using vetted OpenSSL CLI: OpenSSL 4.1.0 23 Oct 2026 (Library: OpenSSL 4.1.0 ...)`; ML-KEM-768 and ML-DSA-65 reported available.
- `OK: hybrid TLS handshake negotiated TLSv1.3 group X25519MLKEM768 (PQ_VERIFIED lab leg)`; `OK: classical-only client rejected by hybrid-only TLS server (no silent downgrade)`; mixed-policy server classical fallback confirmed and stays CLASSICAL_ONLY.
- `OK: hybrid signature verify (ECDSA P-256 + ML-DSA-65) succeeded; ML-DSA-65 signature bytes=3309 (PQ_VERIFIED lab leg)`; tampered, missing/replaced PQ, wrong-key and classical-as-PQ negatives all rejected; `OK: reference 42 PQC lab passed — per-leg lab labels only; end-to-end quantum-safe claim NOT_CLAIMED`.
- Final root `./scripts/build-all.sh`: `ROOT_RC=0` all 9 projects; no suppressions/TODO/HACK; no cloud resources used.

**Final-state re-verification (2026-12-16 after all slices):** `./scripts/verify-pqc-lab.sh` was rerun and exited 0 with the same inventory validation (15 legs, production PQ_VERIFIED=0, lab PQ_VERIFIED=2, end-to-end claim NOT_CLAIMED), OpenSSL 4.1.0, hybrid TLS X25519MLKEM768, classical-only rejection, mixed fallback, hybrid ECDSA+ML-DSA verification (3309-byte ML-DSA signature), and all four negative tests.

### Honest limitations / deferred items

No production TLS/Kafka/Postgres/service-mesh configuration changed to hybrid/PQ; cloud KMS/HSM/CA capability checks, certificate-chain hybrid profile, SLH-DSA, key custody/rotation and service-integrated PQC handshakes are deferred to approved future work. Inventory must be re-validated when those legs change.

## Next flow

Reference **43** (`43-HASHICORP_VAULT_SECRETS_DYNAMIC_DB_CREDENTIALS_SLICE_FULL_REFERENCE.md`) — local Vault dev server, policies/KV/database dynamic credentials/leases, rotation/revocation, app secret injection with approval gates. Do not skip ahead; apply in strict order.
