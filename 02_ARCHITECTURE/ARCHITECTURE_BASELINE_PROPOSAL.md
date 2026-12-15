# Fresh E-commerce Architecture — Proposal, Not Approved

> **Status note (2026-12-15):** This is the original seed proposal. The detailed ARCH-01 package
> now lives in `02_ARCHITECTURE/ARTIFACT_INDEX.md`. Where this seed and the ARCH-01 package differ,
> the ARCH-01 package is the review candidate; both remain PROPOSED and unapproved. No content has
> been deleted from this file.

## Goal
Teach and implement a realistic e-commerce platform from an empty repository, then run the same demo repeatedly using reproducible local/cloud infrastructure.

## Candidate business capabilities
- Catalog/products
- Customer identity/profile (avoid storing real personal data in course demos)
- Orders
- Payments (use provider sandbox; never store card data)
- Inventory
- Notifications
- Audit
- Invoices/documents

Do not automatically turn every capability into a microservice. The architecture decision process must justify service boundaries. A sensible teaching progression may begin with a small number of services and split only when there is a clear distributed-systems learning objective.

## Candidate technical capabilities
- Java + Spring Boot REST services
- Relational persistence for transactional data; select database after requirements review
- Event-driven communication with Kafka/Confluent for selected business events
- Object storage for invoice documents
- API gateway/ingress
- Containerized deployment
- OpenTelemetry-based traces, metrics and logs
- CI/CD, IaC, security, resilience, backups and recovery
- AWS primary implementation; Azure and Google Cloud comparison/implementation tracks
- Terraform as the primary cross-cloud IaC tool
- AWS CDK v2 as a separate AWS-native implementation track for selected resources

## Ownership rules
Terraform and CDK must never manage the same resource in the same environment. Define explicit resource boundaries and separate state/stacks. One tool owns each resource.

## Local-first and cloud lifecycle
Local compose/dev environment must support repeatable `up`, `status`, `logs`, `test`, `down` commands. Cloud environments must have explicit deploy and destroy workflows, environment-specific state, tags, approval gates, and residual-resource verification.

## Decisions still required
- Exact service boundaries and synchronous/asynchronous call map
- Database per service and local equivalents
- Kafka distribution: local Kafka for local labs; Confluent Cloud only for lessons that require managed Confluent capabilities
- AWS service mapping and deployment topology
- Azure and GCP mapping
- Authentication/authorization design
- PCI boundary and payment sandbox approach
- PQC scope and provider support matrix
- Exact tool/runtime versions after official compatibility research
- Budget ceiling and approved regions/accounts

No candidate is a final design until its ADR is approved.
