# ADR-0007: Kafka and Confluent Environment Strategy

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Streaming owner (not assigned)
- Related work packages: ARCH-01, COMP-01, STREAM-01

## Context and problem

The course teaches Kafka and Confluent as the event backbone. Managed Confluent features cost money
and require network/credential setup; local Kafka is free but differs from the managed service. The
platform needs a clear rule for when each is used, without pretending they are identical.

## Decision drivers

- Core development must work offline and free.
- Managed labs must demonstrate real Confluent features (message browser, lineage, metrics,
  Schema Registry, Flink, Cluster Linking) honestly.
- Cost must be time-boxed and approved.
- Topics, schemas and ACLs must be reproducible.
- No unverified feature claims.

## Options considered

1. **Confluent Cloud for everything.** Realistic, but costs money, requires network setup and makes
   offline development impossible.
2. **Local Kafka for everything.** Free and simple, but cannot demonstrate managed features such as
   the Cloud console, managed connectors, Flink or Cluster Linking.
3. **Local Kafka for development and integration; Confluent Cloud for specific managed labs.**
   Chosen.
4. **Confluent Platform self-managed for everything.** Heavy; useful as a later comparison lab.
5. **AWS MSK.** A valid AWS-native option, but the course scope names Confluent; MSK can be a
   comparison topic later.

## Decision

1. **Local development:** Kafka in KRaft mode with a local Schema Registry. Single broker is
   acceptable for development; it is not a durability claim.
2. **Integration tests:** real local Kafka via Testcontainers or the compose stack; no mock-only
   Kafka tests for integration claims.
3. **Managed labs:** Confluent Cloud, time-boxed, with explicit approval of organization,
   environment, cluster type, region, budget and teardown date. The **first managed lab uses a
   Basic cluster** (development/testing) with ACLs, connectors, Stream Governance, Stream Catalog
   and Stream Lineage; it does not provide RBAC resource roles. **Standard** is used for a later
   production-like lab. **Enterprise/Dedicated** are deferred to a Cluster Linking or private
   networking lab. Official reference checked 2026-12-15:
   `https://docs.confluent.io/cloud/current/clusters/cluster-types.html`.
4. **First minimal local/AWS demo:** no Confluent Cloud bill; local Kafka is used. Confluent Cloud
   is a separate streaming lab after the local core passes.
5. **Comparison lab:** Confluent Platform self-managed, later, if the budget and time allow.
6. **Not the default:** AWS MSK, Kinesis, SQS/SNS/EventBridge for the domain event backbone. Those
   are taught as alternatives and used only where a lesson explicitly requires them.
7. Topics and schemas are as code. Topic naming and partitions follow `API_AND_EVENT_INVENTORY.md`.
8. Client identities are per service with least-privilege ACLs/RBAC.

## Consequences and trade-offs

Positive:

- Offline development is possible.
- Managed labs show real Confluent capabilities.
- The difference between local and managed is explicit.
- Cost is controlled by time-boxing.

Negative:

- Two environments to maintain and test.
- Local single-broker Kafka does not prove replication or durability.
- Confluent Cloud and Confluent Platform feature differences can confuse learners.
- Managed cluster setup adds network and credential complexity.

Mitigations:

- State the fidelity limits in every lab.
- Use the same topic/schema contracts in both environments.
- Keep a capability matrix and verify it before recording.
- Delete managed resources after the lab and run a residual check.

## Security and privacy impact

- Local Kafka has no TLS by default; this is acceptable only for local synthetic data and must be
  stated.
- Confluent Cloud uses TLS/SASL, service accounts and least-privilege RBAC.
- Event payloads are PII-minimized.
- Topic ACLs prevent cross-service reads/writes.
- Credentials live in a secret manager, never in Git.

## Cost and operational impact

- Local Kafka is free but consumes CPU/memory.
- Confluent Cloud costs depend on cluster type, storage, data transfer, connectors and Flink.
- The message browser itself may incur data transfer when producing.
- Teardown must delete the cluster, topics, connectors, Flink compute and service accounts.

## Local development impact

- Kafka and Schema Registry containers in the `core` profile.
- A deterministic topic-creation script.
- Integration tests use real Kafka.
- Local retention is short (proposal: 7 days) to control disk usage.

## Cloud deployment and teardown impact

- Confluent resources are Terraform-managed or CLI/IaC-managed, never console-only.
- Network path (public endpoint with IP filter vs private link/peering) must be verified.
- Teardown is explicit and residual-checked.
- Cross-region/Cluster Linking labs have separate cost and cleanup.

## Testing and evidence required

- Produce/consume with real local Kafka.
- Schema compatibility pass and deliberate fail.
- Consumer lag observation.
- DLQ and replay.
- Unauthorized consumer denied (managed environment).
- Managed cluster teardown evidence.
- Capability matrix with verified/unverified labels.

## Official references

- Workspace: `API_AND_EVENT_INVENTORY.md`, `LOCAL_FIRST_AND_CLOUD_DEMO.md`.
- Blueprint Part 17 (Confluent foundation), Part 18-21 (streaming), source register [S11]-[S15].
- All Confluent feature claims (tiers, Flink, Cluster Linking, message browser, RBAC) are
  **blueprint claims, not verified here**. Official URLs and access dates must be recorded in
  `10_RESEARCH/` during COMP-01.
