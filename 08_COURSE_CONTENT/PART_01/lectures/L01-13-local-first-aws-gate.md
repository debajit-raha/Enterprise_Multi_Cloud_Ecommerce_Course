# L01-13 — Local-First Delivery and the AWS Account Gate

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Describe Phase A local complete, the local exit gate and Phase B AWS setup requested later.

## Prerequisite check

L01-12. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

Before a restaurant opens to the public, the chef cooks every dish in the training kitchen and checks the fire exits. Only then does the restaurant open the front door to paying guests.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 definition of done and delivery planning. Uses LOCAL_FIRST_AND_CLOUD_DEMO.md and OPEN_DECISIONS_RESOLUTION.md section 1.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Phase A
- Exit gate
- Phase B
- Phase C
- Budget alarm
- Expiry tag
- Residual check

## Architecture explanation

Phase A runs the complete local stack: UI, eight services, PostgreSQL, Kafka/Schema Registry, Keycloak, MinIO, Consul, Flink, ELK, Prometheus, Grafana and Tempo. The exit gate requires J1-J8 to pass with real local services and evidence. Phase B asks the human to approve a dedicated AWS training account, region and budget. Phase C runs separate time-boxed AWS labs and destroys them.

## Exact implementation steps

1. Read OPEN_DECISIONS_RESOLUTION section 1.
2. Read LOCAL_FIRST_AND_CLOUD_DEMO sections 1-4.
3. List local exit tests for checkout, decline, invoice upload and audit.
4. Write the AWS questions to answer before Phase B.
5. Note that no AWS command is run now.

## Full code references

- 02_ARCHITECTURE/LOCAL_FIRST_AND_CLOUD_DEMO.md (exists)
- 02_ARCHITECTURE/OPEN_DECISIONS_RESOLUTION.md (exists)
- 02_ARCHITECTURE/REAL_DATA_AND_TEST_STRATEGY.md section 6 (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  LOCAL_FIRST_AND_CLOUD_DEMO.md
  OPEN_DECISIONS_RESOLUTION.md
  REAL_DATA_AND_TEST_STRATEGY.md
06_OPERATIONS/
  ENVIRONMENT_LIFECYCLE.md (exists)
```

## Complete commands

```bash
sed -n "1,90p" 02_ARCHITECTURE/LOCAL_FIRST_AND_CLOUD_DEMO.md
grep -n -i "Phase\|exit gate\|AWS account" 02_ARCHITECTURE/OPEN_DECISIONS_RESOLUTION.md
```

## Spoken narration

The first demo is local and complete. In Phase A we run the user interface, all eight services, PostgreSQL, Kafka, Keycloak, MinIO, Consul, Flink, ELK and the observability tools on the local machine. We do not ask for an AWS account until the local exit gate passes: all customer journeys must work with real local services and recorded evidence. When we reach Phase B, we will ask you to approve a dedicated training account, a region and a budget cap. Phase C then runs separate time-boxed AWS labs, and every lab is destroyed after evidence is captured.

## On-screen action

- Phase A local stack.
- Local exit gate checklist.
- Phase B AWS setup questions.
- Phase C time-boxed labs.

## Terminal action

- Open OPEN_DECISIONS_RESOLUTION.md section 1.
- Open LOCAL_FIRST_AND_CLOUD_DEMO.md.
- Do not run any AWS command.

## Code action

No code or infrastructure changes in this lecture.

## Expected output

The delivery sequence and AWS gate are visible.

## Pause / checkpoint

When is the AWS account requested?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| AWS CLI already configured | Do not use production credentials; wait for Phase B approval. |

## Security and cost implications

No AWS credentials or resources in Phase A.

## Test evidence

NOT_RUN — readiness checklist only.

## Exercise

Name the first AWS lab in Phase C.

## Answer key

L1 edge and catalogue with Route 53, CloudFront/WAF, API Gateway, ALB, ECS and DynamoDB.

## Transition

Next: definition of done and Part 02 transition.
