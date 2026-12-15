# ADR-0011: Multi-Cloud Portability Strategy and Provider Mapping

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Architecture owner + infrastructure owner (not assigned)
- Related work packages: ARCH-01, COMP-01, AZURE-01, GCP-01

## Context and problem

The course promises AWS primary plus Azure and Google Cloud tracks. A naive portability claim
("the same architecture everywhere") is false: services differ in semantics, identity, networking
and failure modes. The platform needs a rule that preserves business contracts while allowing
provider-native infrastructure.

## Decision drivers

- Portable business contracts (OpenAPI, event schemas).
- Provider-native infrastructure and identity.
- No hidden semantic differences.
- Independent state per provider.
- Shared application artefact where technically valid.
- Measured cross-cloud behaviour, not asserted equivalence.

## Options considered

1. **One universal Terraform module for all clouds.** Rejected: hides differences and tends to
   create unsupported resources.
2. **Rewrite the application per cloud.** Rejected: duplicates business logic and breaks contract
   parity.
3. **Portable application contracts + provider-native adapters and infrastructure.** Chosen.
4. **Kubernetes everywhere to force uniformity.** Rejected as the default: it hides managed-service
   differences and adds operational weight; GKE/AKS remain options within a provider track.
5. **Comparison-only for Azure/GCP.** Allowed as a fallback if budget/time is insufficient, but it
   must be labeled as such.

## Decision

1. AWS is the primary implementation.
2. Azure and GCP are later portability slices, not simultaneous production targets.
3. The following remain portable:
   - OpenAPI contracts and error schema;
   - event envelope, names and schemas;
   - OCI container images where runtime/dependencies allow;
   - OpenTelemetry instrumentation and semantic conventions;
   - SQL schema shape where the engine supports it;
   - Kafka client contract.
4. The following are provider-native with explicit adapters:
   - identity and workload credentials;
   - object storage;
   - queue/pub-sub semantics;
   - managed database;
   - ingress/edge;
   - secrets;
   - observability backend.
5. Each provider has its own Terraform root, state, credentials, region and teardown.
6. Cross-cloud replication is asynchronous; measure lag and document consistency.
7. Provider-specific exceptions are documented, not hidden.
8. No single Terraform state mixes providers.

## Consequences and trade-offs

Positive:

- Business contracts stay stable.
- Infrastructure uses the best native service per provider.
- Differences become teaching content, not surprises.
- Independent state reduces blast radius.

Negative:

- Three infrastructure tracks cost time and money.
- Adapters add code and tests.
- True parity is impossible; some features differ.
- Cross-cloud networking and identity are complex.

Mitigations:

- Start with AWS; add Azure/GCP only after the AWS slice is tested.
- Use contract tests to prove equivalent business outcomes.
- Maintain a capability matrix with verified/unverified labels.
- Keep provider slices small (catalogue + order read path).

## Security and privacy impact

- Each provider uses its native identity; no static keys.
- Cross-cloud credentials are scoped and rotated.
- Data residency and egress are documented.
- No production data crosses clouds in the course.

## Cost and operational impact

- Each provider adds fixed and variable cost.
- Cross-cloud data transfer and replication add cost.
- Three teardown paths and residual checks.
- Budget approval is required per provider.

## Local development impact

- Local development stays provider-neutral.
- Provider-specific behaviour is tested only in disposable cloud environments.
- Adapters are unit-tested locally with contract fixtures.

## Cloud deployment and teardown impact

- Separate Terraform roots and state per provider.
- Separate destroy and residual checks.
- Cross-cloud Cluster Linking has its own cleanup.
- No provider's destroy may touch another provider's resources.

## Testing and evidence required

- Contract tests pass on each provider slice.
- No AWS-specific API in shared domain code.
- Managed identity/workload identity used; no static key.
- Network, IAM and telemetry verified per provider.
- Cross-cloud replication lag measured.
- Provider parity matrix updated with actual results.

## Official references

- Workspace: `INFRASTRUCTURE_AND_CLOUD_MAPPING.md` §5-6.
- Blueprint Part 29-31 (Azure, GCP, multi-cloud), section 7 service mapping.
- All Azure/GCP capability claims are **candidates, not verified here**. Official URLs and access
  dates must be recorded in `10_RESEARCH/` during COMP-01.
