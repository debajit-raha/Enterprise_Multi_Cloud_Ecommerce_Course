# Fresh Enterprise E-commerce Platform + Udemy Course Workspace

**Workspace version:** 2.0.0-draft  
**Operating principle:** build a completely new application from an empty repository. Do not inspect, copy, migrate, or use the old application source code.

## Start here

1. Read `00_GOVERNANCE/PROJECT_RULES.md`.
2. Read the original course blueprint in `01_COURSE_BLUEPRINT/`.
3. Read `02_ARCHITECTURE/ARCHITECTURE_BASELINE_PROPOSAL.md`. It is a proposal, not an approved design.
4. Run Prompt 01 in `09_PROMPTS/` to establish the new project plan and decisions.
5. Work through the prompt sequence in `09_PROMPTS/PROMPT_INDEX.md`, one bounded work package per turn.
6. The new application is built only inside `04_APPLICATION/ecommerce-platform/`.
7. Infrastructure definitions live in `05_INFRASTRUCTURE/`. Operational lifecycle commands live in `06_OPERATIONS/`.
8. Course teaching material lives in `08_COURSE_CONTENT/`. Each Part links to the exact implementation, lab and evidence.
9. Never deploy paid infrastructure until the user explicitly approves the account, region, services, budget ceiling and deployment plan.

## What this workspace intentionally excludes

- The old `Archive.zip`, `ProductsService.zip`, old extracted application source and old source audit snapshots.
- Old modernization prompts that assume existing source must be audited or preserved.
- Duplicate prompt variants and duplicate copies of source code.
- Any assertion that the new application, infrastructure or tests have already been implemented.

The old source is deliberately out of scope. The original course blueprint is retained because it defines the requested course scope; it is not application code.

## Workspace map

| Path | Single responsibility |
|---|---|
| `00_GOVERNANCE/` | Project rules, status model, evidence, cost and safety policy |
| `01_COURSE_BLUEPRINT/` | Original course scope and addendum |
| `02_ARCHITECTURE/` | Proposed architecture, approved ADRs and system diagrams |
| `03_COMPATIBILITY/` | Officially researched, pinned tool/runtime/service compatibility |
| `04_APPLICATION/ecommerce-platform/` | One fresh Git repository and all application code |
| `05_INFRASTRUCTURE/` | Terraform (primary multi-cloud IaC) and isolated AWS CDK track |
| `06_OPERATIONS/` | Repeatable up/down/status/cleanup/restore procedures |
| `07_TEST_EVIDENCE/` | Actual build, test, security, deployment and teardown evidence |
| `08_COURSE_CONTENT/` | Part resource maps, instructor manuals, labs and recording scripts |
| `09_PROMPTS/` | Small, ordered set of prompts with continuation instructions |
| `10_RESEARCH/` | Official documentation sources and dated research records |

## Critical distinction: destroy cloud resources, not the project

`down` must destroy only the explicitly selected disposable demo environment. It must not delete:
- this Git repository or source code;
- Terraform configuration or the Terraform state backend;
- credentials, account configuration or encryption keys needed to manage state;
- course materials, test evidence or deployment manifests.

A successful `terraform destroy` or `cdk destroy` does not guarantee a zero bill. Snapshots, backups, retained logs, container images, object storage, public IPs, DNS zones, managed Kafka clusters, NAT gateways, data-transfer charges and third-party SaaS resources can remain billable. Every environment needs a post-destroy residual-cost checklist and verification.

## Status vocabulary

`NOT_STARTED` → `IN_PROGRESS` → `IMPLEMENTED` → `TESTED` → `REVIEWED` → `APPROVED` → `RELEASED`.

Use `TESTED` only when commands actually ran and logs/reports are saved. Use `APPROVED` only after human approval. A cloud deployment additionally requires a teardown verification record.
