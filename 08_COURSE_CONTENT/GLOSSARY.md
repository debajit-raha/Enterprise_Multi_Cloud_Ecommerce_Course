# Glossary — Part 01 and Architecture Baseline

This glossary defines the jargon used in Part 01 and the architecture baseline in simple English. If a later lecture introduces a new term, add it here and link it from that lecture.

| Term | Simple definition | Where to see it |
|---|---|---|
| Actor | A person or system that interacts with the platform | `SYSTEM_CONTEXT_AND_JOURNEYS.md` |
| ADR | Architecture Decision Record: a short note recording one decision, alternatives and consequences | `02_ARCHITECTURE/adr/` |
| Aggregate | A business object and its child data that must change together, such as an order and its lines | `SERVICE_BOUNDARIES.md` |
| Audit trail | Append-only record of business events used for accountability | `DATA_OWNERSHIP.md` |
| Bounded context | A clear business boundary where one set of terms and rules applies | `SERVICE_BOUNDARIES.md` |
| CDC | Change Data Capture: reading database changes and turning them into events | `PLATFORM_COMPONENTS.md` |
| CI/CD | Continuous Integration / Continuous Delivery: automated build, test and release checks | `OPEN_DECISIONS_RESOLUTION.md` |
| CDK | AWS Cloud Development Kit: defines AWS resources in code and synthesises CloudFormation | ADR-0010 |
| Confluent Cloud | Managed Kafka service with Schema Registry, connectors and governance | ADR-0017 |
| Consul | HashiCorp service directory for health, discovery, non-secret config and intentions | ADR-0015 |
| Contract | Agreed API or event shape shared by producer and consumer | `API_AND_EVENT_INVENTORY.md` |
| DDL/DML | Database schema definition / data manipulation statements | `DATA_OWNERSHIP.md` |
| DynamoDB | AWS key-value/document database used for the catalogue | ADR-0002 |
| ECS Fargate | AWS managed container runtime that runs containers without managing servers | ADR-0013 |
| ELK | Elasticsearch, Logstash (or Fluent Bit) and Kibana, used for searching logs | ADR-0018 |
| Event | A fact that something happened, such as `order.confirmed` | `API_AND_EVENT_INVENTORY.md` |
| Evidence ID | Unique reference for a real command/test/deployment result | `07_TEST_EVIDENCE/EVIDENCE_INDEX.md` |
| Flink | Apache Flink, stateful stream processor that computes analytics projections | ADR-0016 |
| Fargate | See ECS Fargate | ADR-0013 |
| Flyway | Database migration tool that applies versioned SQL changes | `DATA_OWNERSHIP.md` |
| Idempotency key | Client-supplied value that lets the server recognise a repeated request | `API_AND_EVENT_INVENTORY.md` |
| Idempotent | A repeated operation produces the same business effect as one execution | ADR-0003 |
| JWT | JSON Web Token, a signed token carrying user identity and scopes | `SECURITY_AND_INGRESS.md` |
| Kafka | Event log/message broker used for domain events | ADR-0007 |
| KMS | AWS Key Management Service, used to manage encryption keys | `SECURITY_AND_INGRESS.md` |
| MinIO | S3-compatible object storage used locally | `LOCAL_FIRST_AND_CLOUD_DEMO.md` |
| NFR | Non-functional requirement: quality such as latency, availability or security | `OBSERVABILITY_AND_RESILIENCE.md` |
| ODbL | Open Database License, used by Open Food Facts data | ADR-0019 |
| OIDC | OpenID Connect, identity protocol built on OAuth2 | ADR-0006 |
| OpenTelemetry (OTel) | Vendor-neutral standard for traces, metrics and logs | ADR-0009 |
| Outbox | Table written in the same transaction as business data, then published reliably | ADR-0004 |
| PII | Personally Identifiable Information, such as names, emails or phone numbers | `SECURITY_AND_INGRESS.md` |
| PQC | Post-Quantum Cryptography | `PQC_AND_CRYPTO_AGILITY.md` |
| Presigned URL | Short-lived URL that grants temporary upload/download access to one object | ADR-0008 |
| PVC | Persistent Volume Claim (not used in the first ECS design; relevant to Kubernetes comparison) | Blueprint comparison |
| RBAC | Role-Based Access Control | Confluent/identity labs |
| RPO/RTO | Recovery Point Objective / Recovery Time Objective | `DATA_OWNERSHIP.md` |
| Saga | A business workflow split across services with explicit compensation steps | ADR-0003 |
| Schema Registry | Service that stores event schemas and enforces compatibility | ADR-0004 |
| SLO/SLI | Service Level Objective / Indicator: target and measurement of service quality | `OBSERVABILITY_AND_RESILIENCE.md` |
| Span | One timed step inside a trace | `OBSERVABILITY_AND_RESILIENCE.md` |
| Synthetic data | Data created for safe practice, not taken from real customers | ADR-0019 |
| Terraform | HashiCorp infrastructure-as-code tool used for all platform resources | ADR-0010 |
| Trace | The full timed path of one request across services | `OBSERVABILITY_AND_RESILIENCE.md` |
| Vault | HashiCorp secret manager for credentials, leases and policies | ADR-0021 |
| VPC | Virtual Private Cloud: isolated network in AWS | `INFRASTRUCTURE_AND_CLOUD_MAPPING.md` |
| WAF | Web Application Firewall at the public edge | `SECURITY_AND_INGRESS.md` |
