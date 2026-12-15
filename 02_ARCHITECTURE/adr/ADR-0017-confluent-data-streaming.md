# ADR-0017: Confluent Cloud as the Managed Data-Streaming Track

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Streaming owner + platform owner (not assigned)
- Related work packages: ARCH-01, COMP-01, STREAM-02

## Story analogy

A town has a public noticeboard. Anyone can pin a notice; anyone who cares can read it. The
noticeboard has a strict format so readers are not confused by handwriting. Confluent Cloud is a
managed noticeboard with a format inspector, a courier service and a second noticeboard in another
town. It is not a private phone call and it is not the town's accounting ledger.

## Context and problem

The platform needs durable events, schema compatibility, access control and a realistic managed
Kafka track. The first draft treated Confluent as an optional lab. The course requires Confluent
data streaming, so it needs an explicit role, a Terraform owner and a clear boundary from local
Kafka and from the transactional outbox.

## Decision drivers

- Managed Kafka without broker operations in the course.
- Schema Registry and compatibility gates.
- Service-level ACLs and audit.
- Connectors for CDC and sinks.
- A credible multi-cloud replication lab.
- Local development remains free.

## Options considered

1. **Self-managed Kafka everywhere.** Good for fundamentals, but broker operations dominate the
   course and do not teach managed governance. Rejected as the only path.
2. **Amazon MSK only.** AWS-native, but does not teach Confluent Schema Registry, connectors or
   Cluster Linking. Kept as an AWS alternative.
3. **Confluent Cloud for managed labs; local Kafka for daily development.** Chosen.
4. **Confluent Cloud for everything, including tests.** Expensive and requires network access for
   every test. Rejected.
5. **No Schema Registry; JSON in topics.** Cheap, but turns every consumer into a guessing game.
   Rejected.

## Decision

1. Local Kafka (KRaft) + Schema Registry is the default development path.
2. Confluent Cloud is the managed streaming track for time-boxed labs.
3. Schema Registry is authoritative for event contracts in managed environments; CI checks
   compatibility before deployment.
4. Terraform owns Confluent environments, clusters, topics, service accounts, ACLs, schemas and
   connectors where the provider supports them.
5. Credentials come from a secret manager or CI secret store, never from committed files.
6. Connectors are optional labs: PostgreSQL CDC, S3 sink, Elasticsearch sink. Each connector has a
   version, owner and failure runbook.
7. Cluster Linking is an optional multi-region/multi-cloud lab. It is not required for the first
   slice.
8. The transactional outbox remains mandatory. Confluent does not remove the dual-write problem.

## Why this decision

- It teaches managed streaming without forcing a cloud bill for everyday work.
- It gives schema governance a real home.
- It provides a credible CDC and sink story without custom pollers.
- It keeps local and managed contracts comparable.

## What we give up

- Another vendor, bill, identity and network path.
- Confluent-specific Terraform resources and provider upgrades.
- Tier limits that may block a lab.
- Cross-cloud egress and private networking complexity.

## Consequences and trade-offs

Positive:

- No broker patching in the managed lab.
- Schema compatibility is enforceable.
- CDC connectors are a realistic integration lesson.
- Cluster Linking supports a multi-cloud story.

Negative:

- Cost can surprise a learner.
- Managed service features differ by tier and region.
- Connector semantics are not uniform.
- Credentials and ACLs add operational work.

Mitigations:

- Budget alarm and expiry tag before creating a cluster.
- Small cluster, short retention, destroy after the lab.
- Verify tier features before writing the lesson.
- Test connector failure and lag, not only the happy path.

## Security and privacy impact

- Service accounts are scoped per service.
- ACLs limit topic access.
- TLS and private networking are required for cloud labs.
- Events carry pseudonymous references, not PII or card data.
- Schema changes are reviewed.

## Cost and operational impact

- Cluster, throughput, storage, connectors and egress are the main drivers.
- A managed cluster can bill even when idle.
- Cross-cloud linking adds data transfer cost.
- Teardown must remove connectors, topics, service accounts and the cluster.

## Local development impact

- `core` uses local Kafka; no cloud account is required.
- `confluent-cloud` profile points services at an approved cluster.
- Contract tests run against both local and managed schemas where feasible.
- Local feature differences are documented.

## Cloud deployment and teardown impact

- Terraform owns the Confluent environment and cluster.
- Network peering/private link and DNS are Terraform-owned or explicitly documented as manual.
- Destroy order: connectors, topics, ACLs, service accounts, cluster.
- Residual check includes clusters, connectors, schemas, API keys and network attachments.

## Testing and evidence required

- Produce/consume with the managed cluster.
- Schema compatibility check blocks a breaking change.
- ACL denies an unapproved service.
- CDC connector captures a real database change.
- Sink connector delivers to S3/Elasticsearch.
- Consumer lag and recovery.
- Cost report and teardown evidence.

## Official references

- Workspace: `PLATFORM_COMPONENTS.md` §5, `API_AND_EVENT_INVENTORY.md` §6.
- Blueprint Part 18-19, Part 31 (multi-cloud).
- Confluent tiers, Terraform provider resource names, connector support and Cluster Linking
  behaviour are **not verified here**. Record official URLs and access dates in COMP-01.
