# L01-12 — Real Data, Real Services and Test Evidence

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Explain the real-data policy, labelled safety exceptions and evidence required for each test level.

## Prerequisite check

L01-11. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A cookery school uses real flour, real heat and real knives. It uses a training kitchen and a gas cut-off switch for safety, but never serves a photograph of a cake and calls it dinner.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 scope: definition of done and evidence. Uses REAL_DATA_AND_TEST_STRATEGY.md and ADR-0019.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Licensed dataset
- Provenance manifest
- Open Food Facts
- ODbL
- CC BY-SA
- SYNTHETIC_IDENTITY
- SANDBOX_PAYMENT

## Architecture explanation

The selected dataset is Open Food Facts: ODbL database and CC BY-SA images, with attribution and share-alike. Integration, E2E, performance and cloud tests use real services. Synthetic identities and Stripe sandbox test cards are the only labelled safety exceptions. Unit tests may use test doubles but cannot be cited as integration or deployment evidence.

## Exact implementation steps

1. Read REAL_DATA_AND_TEST_STRATEGY sections 1-3.
2. Read ADR-0019 decisions 1-10.
3. Copy the dataset manifest fields into notes.
4. Classify unit, component, E2E and cloud smoke tests by what they prove.
5. Find one claim that would be false if a mock were used.

## Full code references

- 02_ARCHITECTURE/REAL_DATA_AND_TEST_STRATEGY.md (exists)
- 02_ARCHITECTURE/adr/ADR-0019-real-data-and-test-evidence.md (exists)
- 02_ARCHITECTURE/OPEN_DECISIONS_RESOLUTION.md section 2.2 (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  REAL_DATA_AND_TEST_STRATEGY.md
  adr/ADR-0019-real-data-and-test-evidence.md
  OPEN_DECISIONS_RESOLUTION.md
07_TEST_EVIDENCE/EVIDENCE_INDEX.md
```

## Complete commands

```bash
sed -n "1,110p" 02_ARCHITECTURE/REAL_DATA_AND_TEST_STRATEGY.md
grep -n -i "Open Food\|ODbL\|CC BY" 02_ARCHITECTURE/REAL_DATA_AND_TEST_STRATEGY.md 02_ARCHITECTURE/OPEN_DECISIONS_RESOLUTION.md
```

## Spoken narration

The course must not use fake integrations and then call the result real. We use real PostgreSQL, Kafka, Consul, Flink, ELK and real AWS services in the labs. For business data we select Open Food Facts, which is real product data under an open licence with attribution and share-alike obligations for images. Two safety exceptions are allowed and labelled: synthetic customer identities and provider sandbox test cards. A unit test with a mocked payment provider can prove a small function, but it can never be presented as proof that checkout works.

## On-screen action

- Real vs safety-exception table.
- Open Food Facts licence notice.
- Test-level evidence table.

## Terminal action

- Open REAL_DATA_AND_TEST_STRATEGY.md.
- Search for Open Food Facts and licence.
- Read ADR-0019.

## Code action

No code. Write the dataset manifest fields in notes.

## Expected output

The dataset policy and test-level table are visible.

## Pause / checkpoint

Why is a mock not allowed in an integration test?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Licence unclear | Read the official terms URLs in OPEN_DECISIONS_RESOLUTION. |
| Test claims cloud without evidence | Mark it NOT_RUN until a real run exists. |

## Security and cost implications

No real card data or PII; attribution and share-alike required.

## Test evidence

NOT_RUN.

## Exercise

Name one test that must not be used as deployment evidence.

## Answer key

Any unit test with mocks, or any local test presented as cloud evidence.

## Transition

Next we look at local-first delivery and the AWS account gate.
