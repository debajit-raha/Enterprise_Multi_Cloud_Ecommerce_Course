# ADR-0019: Real Services, Real Dataset, No Fake Integration Evidence

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Test owner + data owner (not assigned)
- Related work packages: ARCH-01, COMP-01, DATA-01, TEST-01

## Story analogy

A cookery school must cook with real food, real heat and real knives. It may use a training kitchen
and a gas cut-off switch, but it cannot serve a photograph of a cake and call it dinner. In the same
way, the course must run real PostgreSQL, Kafka, Consul, Flink, ELK and AWS services. It may use
test identities and provider sandbox cards because using a real customer's card is dangerous and
illegal, but it must label those exceptions honestly.

## Context and problem

The user requires updated real datasets and no mock, false, dummy or conceptual data. That is the
right instinct for deployment evidence, but it collides with privacy, payment and safety rules. A
course cannot use real card numbers, real customer PII or a production payment account. It also
cannot prove a cloud integration with a stub and call the stub real.

## Decision drivers

- Evidence must come from real components and real commands.
- Data must be real-world, licensed and traceable.
- No real PII, card data or production credentials.
- No fake service standing in for an integration test.
- Reproducible snapshots with provenance.
- Clear labels for the unavoidable exceptions.

## Options considered

1. **Use tiny hand-written sample data.** Easy, but the user explicitly rejects conceptual/dummy
   data and it hides volume, skew and dirty-data problems. Rejected.
2. **Use production customer data.** Unacceptable privacy, legal and security risk. Rejected.
3. **Use a real, licensed, public product dataset plus synthetic identities and provider sandbox
   payments.** Chosen.
4. **Mock every external dependency.** Fast but dishonest for integration evidence. Rejected for
   integration, E2E and cloud tests.
5. **Use real cards in a sandbox.** Sandbox cards are provider-issued test data, not real cards.
   This is the only acceptable payment exception.

## Decision

1. Integration, end-to-end, performance, failure and cloud tests run against real services:
   PostgreSQL, Kafka/Confluent, Consul, Flink, ELK, object storage, Keycloak and the real AWS
   services selected for the lab.
2. Business data comes from a real-world, licensed dataset with a recorded source URL, license,
   retrieval date, version and checksum.
3. **Selected dataset: Open Food Facts product snapshot.** The database is under the Open Database
   License (ODbL); images are under Creative Commons Attribution-ShareAlike (CC BY-SA). Source
   pages checked 2026-12-15: `https://world.openfoodfacts.org/terms-of-use` and
   `https://world.openfoodfacts.org/data`. The course must show attribution and licence notice,
   and adapted images must follow share-alike. A dated snapshot, source URL, licence, image
   notices and SHA-256 checksum are recorded in COMP-01 before use; any PII found is minimised or
   the dataset is rejected.
4. Customer identities, email addresses and phone numbers are synthetic. This is a safety
   exception, not conceptual business data.
5. Payments use the Stripe test-mode sandbox and provider-issued test cards only. No real card
   data. The adapter boundary allows another provider later.
6. Unit tests may use in-memory test doubles for pure logic, but those tests are labelled `UNIT`
   and can never be cited as integration, deployment or performance evidence.
7. Database rows inserted directly for test setup are allowed only when the test is explicitly a
   data/migration test. Business-flow evidence must go through the real API and real events.
8. No recorded fixture may be presented as a live cloud result.
9. Every test run records commit, dataset version, environment, command, result and artefact.
10. If a feature cannot be tested with real data for legal or safety reasons, the evidence says
    `NOT_TESTED` with the reason. It does not invent a pass.

## Why this decision

- Real components expose real latency, retries, schema errors and failure modes.
- A licensed real dataset exposes messy names, categories and prices that hand-written data hides.
- Safety exceptions are narrow and labelled, so the course stays honest.
- Reviewers can reproduce the run from the provenance record.

## What we give up

- More setup time and storage.
- Dataset licensing review.
- Larger test fixtures and slower CI.
- Some tests cannot use identical production data.
- Real cloud tests cost money.

## Consequences and trade-offs

Positive:

- Credible evidence.
- Realistic performance and data-quality lessons.
- Reproducible provenance.
- Clear separation between unit and integration claims.

Negative:

- Dataset licences can change or be unclear.
- Real data may contain unexpected PII; it must be scanned and minimised.
- Cloud runs are slower and cost money.
- Large fixtures complicate local onboarding.

Mitigations:

- Keep a small, deterministic snapshot for CI and a larger snapshot for performance labs.
- Scan for PII and remove or hash direct identifiers.
- Record a manifest and checksum.
- Cache the snapshot in object storage with access control.

## Security and privacy impact

- No real PII, card data or production credentials.
- Dataset access is restricted and logged.
- Secrets never appear in fixtures or logs.
- Synthetic identities are clearly marked.
- Takedown process if a dataset license or PII issue is found.

## Cost and operational impact

- Storage for snapshots and indexes.
- Cloud test time and data transfer.
- License review effort.
- Refresh and revalidation effort.

## Local development impact

- A seed command downloads or restores the pinned snapshot.
- The snapshot is not committed if large or license-restricted.
- Tests fail if the dataset checksum does not match.
- A small smoke subset is available offline.

## Cloud deployment and teardown impact

- The same dataset version is loaded into the disposable environment.
- S3 buckets and databases are destroyed after evidence is captured.
- Residual data copies are checked.
- No production data is copied to the lab.

## Testing and evidence required

- Dataset manifest with URL, license, date, checksum and transformations.
- PII scan result.
- Integration test with real PostgreSQL/Kafka/Consul/Flink/ELK.
- End-to-end checkout with real dataset products and sandbox payment.
- Performance test with the larger snapshot.
- Cloud smoke test with real AWS services.
- Negative test proving a mock/fixture cannot be cited as cloud evidence.
- Teardown and residual check.

## Official references

- Workspace: `REAL_DATA_AND_TEST_STRATEGY.md`, `DELIVERY_AND_EVIDENCE_STANDARD.md`.
- Blueprint Part 26 (testing), Part 27 (performance/chaos), Part 32 (FinOps).
- Open Food Facts terms and data pages were checked on 2026-12-15 (ODbL database; images CC BY-SA).
  The dated snapshot manifest, checksum, PII scan and attribution notice are still required in
  COMP-01 before use.
