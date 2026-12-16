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
