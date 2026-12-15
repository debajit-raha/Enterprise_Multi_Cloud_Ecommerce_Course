# Prompt 01 — Fresh Project Architecture and Scope

We are building a completely new e-commerce distributed application from zero. Do not inspect, search, extract, copy, migrate or refer to old application source code or legacy audits. The course blueprint is the scope reference only.

Work package: ARCH-01. Read the project rules, course blueprint, progress file and architecture proposal.

In bounded turns, define and document:
1. Business capabilities, actors and end-to-end customer journeys.
2. Candidate bounded contexts and justified service boundaries. Avoid microservices for their own sake.
3. Data ownership, database choices and migration ownership.
4. Synchronous API and asynchronous event flows.
5. API gateway/ingress, identity and authorization.
6. Kafka/Confluent use cases and local versus managed environment.
7. Invoice/object storage workflow.
8. Observability, security, resilience and operational model.
9. Terraform versus AWS CDK ownership boundaries.
10. AWS primary track and Azure/GCP mapping without pretending services are identical.
11. PQC scope, crypto-agility and capability verification requirements.
12. Local-first and disposable cloud demo architecture.

Create ADRs, C4 diagrams, context/container diagrams, API/event inventory and decision log. Mark every decision PROPOSED until user approval. Do not write application implementation code or deploy resources in this work package.

At the end update progress, list unresolved decisions, and provide the exact next-turn prompt. If the turn cannot finish, checkpoint and continue next turn.
