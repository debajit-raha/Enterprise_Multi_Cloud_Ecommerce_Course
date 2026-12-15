# ADR-0005: Edge Ingress and API Gateway

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Architecture owner + infrastructure owner (not assigned)
- Related work packages: ARCH-01, COMP-01, INFRA-01

## Context and problem

The platform needs a secure public entry point, private service routing, token validation,
throttling and observability, but the course also needs a cost-controlled disposable demo. A
single ingress design that is both maximal and cheap does not exist. The decision must be explicit
about fidelity versus cost.

## Decision drivers

- No public service or database.
- Central token validation and throttling.
- Private integration to container services.
- Observable request IDs and logs.
- Cost control for a disposable demo.
- Teaching API gateway concepts honestly.

## Options considered

1. **ALB only.** Cheapest and simplest. Public ALB in public subnets, services in private subnets.
   Loses managed WAF, gateway throttling and a clean JWT-authorizer layer.
2. **CloudFront + WAF + API Gateway HTTP API + VPC Link v2 + internal ALB.** Full teaching profile.
   Higher cost and more moving parts.
3. **API Gateway REST API + VPC Link v2 + NLB/ALB.** More features, more complexity; the blueprint
   notes REST and HTTP API differences that must be verified.
4. **Third-party gateway (Kong, Envoy Gateway, Traefik) on ECS.** Portable but adds operational
   burden and is not the AWS-native teaching target.
5. **No edge; expose services directly.** Rejected: violates security and cost-safety rules.

## Decision

Adopt a two-profile design:

### Full profile (teaching and non-production demo)

```text
Route 53 → CloudFront + WAF → API Gateway HTTP API (JWT authorizer, throttling)
         → VPC Link v2 → internal ALB → ECS services
```

### Minimal profile (cost-constrained disposable demo)

```text
Route 53 (optional) → public ALB → ECS services in private subnets
```

Rules:

- The minimal profile is allowed only for a time-boxed, synthetic-data demo with an approved
  budget. Its reduced fidelity must be stated in the lab.
- `/internal/**` is never routed at the public edge in either profile.
- Services are never directly internet-reachable.
- Gateway-level validation is coarse; services always re-validate.
- Access logs include correlation IDs and redact authorization headers and tokens.
- The exact API Gateway type, VPC Link version and ALB integration must be verified in COMP-01
  before implementation.

## Consequences and trade-offs

Positive:

- The full profile teaches real edge security, token validation and throttling.
- The minimal profile keeps the first demo affordable.
- Private service subnets are preserved in both profiles.

Negative:

- Two profiles mean two deployment paths and two test matrices.
- The minimal profile lacks WAF and gateway throttling; it is easier to abuse.
- API Gateway/VPC Link configuration has regional and feature constraints that must be verified.
- CloudFront caching can complicate API behaviour if misconfigured.

Mitigations:

- Default the first cloud demo to minimal, with a written risk note.
- Keep the application contract identical in both profiles.
- Test the full profile in a separate lab only when the budget allows.
- Never claim the minimal profile is production-grade.

## Security and privacy impact

- Full profile: WAF, rate limiting, JWT validation at the edge, TLS policy, access logs.
- Minimal profile: security groups, private services, application-level auth, but no managed WAF.
- Both: no public database, no public admin endpoint, no wildcard management port.
- Presigned upload/download URLs are short-lived and scoped.

## Cost and operational impact

- CloudFront, WAF, API Gateway, VPC Link, ALB and NAT all have cost.
- The minimal profile removes several fixed costs but keeps ALB and NAT (if used).
- More components mean more logs, alarms and teardown steps.
- Teardown must remove API stages, custom domains, WAF associations and VPC Links.

## Local development impact

- A local reverse proxy mirrors the public route table.
- Local JWT validation uses Keycloak.
- Local TLS is optional; if enabled, use a trusted development certificate.
- Path and header behaviour must be testable locally.

## Cloud deployment and teardown impact

- Ingress resources are Terraform-owned; the optional CDK appendix (excluded from this run) would have its own ALB and no shared ingress.
- Destroy order matters: remove DNS/edge first, then services, then network.
- Residual check includes WAF, API Gateway, VPC Link, ALB, target groups and certificates.

## Testing and evidence required

- Unauthenticated request → 401.
- Wrong scope → 403.
- Malformed payload → 400 before the service, plus service-level validation test.
- Rate-limit test → 429.
- Correlation ID appears in gateway logs and service logs.
- `/internal/**` is unreachable from the internet.
- Private service has no public IP.
- TLS policy and certificate validation.

## Official references

- Workspace: `SECURITY_AND_INGRESS.md`, `INFRASTRUCTURE_AND_CLOUD_MAPPING.md`.
- Blueprint Part 06 (networking/ingress), Part 15 (API Gateway), source register [S29][S30].
- The VPC Link v2 and API type claims are **blueprint claims, not verified here**. Official URLs
  and access dates must be recorded in `10_RESEARCH/` during COMP-01.
