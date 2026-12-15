# ADR-0015: Consul for Service Discovery, Configuration and Intentions

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Platform/infrastructure owner (not assigned)
- Related work packages: ARCH-01, COMP-01, INFRA-04, OBS-02

## Story analogy

A large office building has eight shops. A customer does not memorise which corridor each shop is
on. They ask the building directory. The directory also knows which shops are open, which lift is
broken and which staff may enter the stockroom. Consul is that directory and internal security
desk. It does not replace the front door or the mall security guard at the entrance.

## Context and problem

Services currently assume fixed hostnames supplied by the ALB or environment variables. That
works for north-south traffic, but it does not teach health-aware discovery, non-secret
configuration, service-to-service authorization or mTLS. The course requires HashiCorp Consul as a
first-class platform component, and the design must avoid duplicating the ALB.

## Decision drivers

- One health-aware directory for east-west calls.
- One versioned place for non-secret configuration.
- Explicit service-to-service authorization.
- Optional mTLS without rewriting business code.
- Local and AWS teaching continuity.
- No second north-south ingress path.

## Options considered

1. **Environment variables and ALB DNS only.** Simple, but no health-aware discovery, no
   intentions and no config history. Rejected as the only mechanism.
2. **AWS Cloud Map / ECS Service Connect.** AWS-native and operationally simpler, but does not
   teach Consul, which is a course requirement. Kept as a documented fallback.
3. **Kubernetes DNS and network policies.** Valid if the runtime is Kubernetes, but the proposal
   uses ECS Fargate. Rejected for v1.
4. **Consul for discovery/config/intentions; ALB stays north-south.** Chosen.
5. **Consul service mesh for every call in the core lab.** Deferred to an advanced profile because
   sidecars, mTLS and ACL bootstrap add significant complexity and cost.

## Decision

1. Consul is the service registry and health source for east-west traffic.
2. The internal ALB remains the north-south path from API Gateway to services.
3. Services register with Consul and expose readiness/liveness checks. Only passing instances are
   returned.
4. East-west calls resolve through Consul DNS (for example
   `inventory.service.consul`) rather than hard-coded task IPs.
5. Non-secret configuration is stored in Consul KV, versioned and reviewed. Secrets stay in the
   secret manager.
6. Intentions define allowed callers; default deny is the target where the tooling supports it.
7. The advanced mesh profile adds sidecar proxies and mTLS for east-west traffic. It is a separate
   lab, not a prerequisite for the first checkout slice.
8. AWS topology is three Consul server tasks across AZs, or a verified supported topology. If
   Consul-on-ECS is not viable, the fallback is Cloud Map/Service Connect and the Consul lab is
   explicitly local-only.

## Why this decision

- It gives the course a real discovery and policy layer without replacing the edge.
- It keeps one north-south path, so learners do not have two competing ingress stories.
- It makes health and configuration visible, which is hard to teach with static environment
  variables.
- The fallback is honest: if the cloud integration fails verification, the course says so instead
  of pretending.

## What we give up

- Another control plane to secure, back up and upgrade.
- More moving parts during local troubleshooting.
- Mesh sidecars add memory, latency and failure modes.
- Consul KV can become an ungoverned configuration dump if review is weak.

## Consequences and trade-offs

Positive:

- Health-aware discovery and explicit call policy.
- One place to change non-secret configuration.
- Credible mTLS/east-west security lab.
- Strong local-to-cloud continuity.

Negative:

- Consul on ECS is not identical to Consul on Kubernetes.
- ACL bootstrap and DNS forwarding are easy to misconfigure.
- A Consul outage can affect discovery even when services are healthy.

Mitigations:

- Three servers in AWS; documented restore and snapshot test.
- Read-only KV policy for services; config changes through reviewed CI.
- Health checks that test dependencies, not just process liveness.
- A documented fallback and a clear lab limitation if cloud integration is not verified.

## Security and privacy impact

- Intentions reduce accidental call paths.
- mTLS protects east-west traffic in the mesh profile.
- Consul ACL tokens are secrets and must be rotated.
- KV must not contain PII, tokens, passwords or card data.
- Audit Consul configuration changes.

## Cost and operational impact

- Local: one small container.
- AWS: three server tasks, storage, cross-AZ traffic and snapshots.
- Mesh: sidecar CPU/memory per task and more telemetry.
- Snapshot/restore drills consume operator time.

## Local development impact

- `consul` compose profile runs a dev server.
- Services register with a local health check.
- KV is seeded from a versioned file.
- The mesh profile is opt-in and documented as heavier.

## Cloud deployment and teardown impact

- Terraform owns Consul servers, IAM, security groups, storage and DNS forwarding.
- Intentions and KV bootstrap are applied by reviewed automation.
- Teardown removes servers, volumes, snapshots and DNS records; residual check includes Consul
  snapshots and load balancer target groups.

## Testing and evidence required

- Healthy instance is returned; failed instance is removed.
- DNS resolution from an ECS task.
- Intention allows an approved call and denies an unapproved one.
- KV change is versioned and audited.
- Mesh mTLS handshake and certificate rotation (advanced profile).
- Consul server loss does not stop existing connections; recovery is measured.
- Snapshot/restore with integrity check.

## Official references

- Workspace: `PLATFORM_COMPONENTS.md` §3, `SECURITY_AND_INGRESS.md`.
- Blueprint Part 12-13 (platform/security), Part 24 (service discovery), source register as
  applicable.
- Consul-on-ECS support, DNS forwarding, ACL bootstrap and mesh behaviour are **not verified
  here**. Official URLs and access dates must be recorded in `10_RESEARCH/` during COMP-01.
