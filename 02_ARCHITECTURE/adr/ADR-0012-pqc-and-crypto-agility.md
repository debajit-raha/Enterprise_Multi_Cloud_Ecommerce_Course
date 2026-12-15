# ADR-0012: Post-Quantum Cryptography Scope and Crypto-Agility

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Security owner (not assigned)
- Related work packages: ARCH-01, COMP-01, SEC-PQC-01

## Context and problem

Post-quantum cryptography is a required course track, but it is easy to overclaim. A hybrid TLS
handshake at one load balancer does not make every hop quantum-safe. A vendor feature may not be
available in the chosen region. The course needs a scope, a verification gate and an honest
per-leg evidence model.

## Decision drivers

- Teach migration engineering, not speculation.
- Verify capabilities before claiming them.
- Keep crypto-agility in the design.
- Measure and label each connection leg.
- Do not implement custom cryptography.
- Do not conflate data-at-rest encryption with key exchange.

## Options considered

1. **Theory-only PQC module.** Honest but weak; the blueprint requires practical labs.
2. **Enable one load-balancer policy and call the system quantum-safe.** Rejected: false.
3. **Full end-to-end PQ migration across every leg.** Not feasible in the course time and not
   supported by every dependency.
4. **Inventory + prioritized labs + per-leg labels + migration runbook.** Chosen.

## Decision

1. Maintain a cryptographic inventory of every connection leg and non-TLS crypto operation.
2. Classify data by confidentiality lifetime and harvest-now-decrypt-later risk.
3. Run a hybrid post-quantum TLS lab at a load balancer **only after** the selected region,
   service, policy name and client support are verified against official documentation.
4. Run a post-quantum signature lab for artifact signing **only after** the key service and API are
   verified.
5. Keep a crypto-agility design: algorithm selection from configuration, a reviewed provider
   abstraction, rotation procedures and expiry alarms.
6. Label every leg as `PQ_VERIFIED`, `PQ_SUPPORTED_UNVERIFIED`, `CLASSICAL_ONLY`, `NOT_ASSESSED`
   or `NOT_APPLICABLE`.
7. Publish a migration runbook and an exception register.
8. Do not claim PCI, FIPS 140-3, FedRAMP or any certification for the demo.
9. Do not claim AES-256 at rest is broken. Separate symmetric encryption, key exchange and
   signatures.

## Consequences and trade-offs

Positive:

- The course teaches a realistic, prioritized migration.
- Claims are evidence-backed and limited.
- Crypto-agility reduces future migration cost.
- Per-leg labels prevent false confidence.

Negative:

- The lab may be constrained by region/client support.
- Full end-to-end PQ coverage is not achieved.
- Inventory work is manual and time-consuming.
- Some legs remain `NOT_ASSESSED`.

Mitigations:

- Verify early; choose a supported region or mark the lab as theory/demo.
- Use a documented client matrix.
- Keep the inventory in version control.
- State limitations in every lecture.

## Security and privacy impact

- Positive: identifies weak/legacy crypto and long-lived data exposure.
- Negative: inventory itself can reveal sensitive architecture; restrict access.
- Keys and certificates must be handled in a secret manager/HSM.
- No private key material in Git, logs or course downloads.

## Cost and operational impact

- Load balancer, KMS and Private CA labs have cost.
- Handshake tests consume compute/time.
- Certificate and key rotation add operational work.
- Teardown must remove keys/certificates and check deletion windows.

## Local development impact

- Local TLS tests can use open-source libraries and test certificates.
- Cloud-specific PQ features cannot be reproduced locally; the lab must say so.
- Signature tests can run locally with a vetted library where supported.

## Cloud deployment and teardown impact

- PQ listener policies are attached to load balancers; reverting is part of the lab.
- Keys and certificates have deletion/recovery windows.
- Guardrails may block non-compliant listeners; document the policy.
- Residual check includes keys, certificates, private CA and load balancers.

## Testing and evidence required

- Handshake capture with negotiated protocol/group/cipher.
- Classical-only client behavior.
- Downgrade/negative tests.
- Sign → verify → tamper → reject → rotate.
- Performance measurement.
- Per-leg evidence labels.
- Capability checklist PQC-C1..C12 with status and source.

## Official references

- Workspace: `PQC_AND_CRYPTO_AGILITY.md`.
- Blueprint Part 05 and Part 23, source register [S16]-[S22].
- NIST FIPS 203, FIPS 204, FIPS 205 and NIST IR 8547 are named standards. Their exact status and
  the AWS feature claims are **not verified here**. Official URLs, access dates and test evidence
  must be recorded in `10_RESEARCH/` during COMP-01.
