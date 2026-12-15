# Security, Ingress and Identity

- Artifact: A-05
- Work package: ARCH-01
- Status: **PROPOSED — NOT APPROVED**
- Related ADRs: ADR-0005, ADR-0006, ADR-0008

## 1. Trust boundaries

| Boundary | Inside | Outside | Primary controls |
|---|---|---|---|
| B1 Internet → edge | CDN/WAF, API gateway | Browsers, attackers | TLS, WAF, throttling, schema validation, token validation |
| B2 Edge → application | Internal load balancer, services | Public internet | Private subnets, security groups, no public task IPs |
| B3 Service → service | Trusted service identities | Other services, compromised workloads | OAuth2 client credentials, mTLS option, least-privilege scopes, network policy |
| B4 Service → data | Service and its database | Other services | Separate credentials, IAM task roles, no shared schemas |
| B5 Service → Kafka | Authenticated producers/consumers | Unauthorized clients | SASL/TLS, ACLs/RBAC, per-service identities |
| B6 Upload path | Object storage, scanner, invoice service | Untrusted files | Presigned URL constraints, size/type limits, magic-byte check, quarantine |
| B7 Operator → cloud | Human/CI operators | Application users | SSO, MFA, short-lived credentials, approval gates, audit trail |
| B8 Supply chain | Source, build, registry | Dependencies, images | Pinned versions, SBOM, scanning, signing, provenance |

## 2. Ingress architecture

### Full profile (teaching and non-production cloud demo)

```text
Client
  → Route 53 (DNS)
  → CloudFront + WAF (TLS, caching, filtering)
  → API Gateway HTTP API (JWT authorizer, throttling, routing)
  → VPC Link v2
  → Internal Application Load Balancer
  → ECS Fargate services (private subnets)
```

Controls:

- TLS 1.2+ at the edge; TLS policy is explicit and versioned.
- WAF managed rules plus rate-based rules.
- JWT authorizer validates signature, issuer, audience, expiry and scopes.
- Request validation at the gateway for size, content type and required fields; deep validation
  remains in the service.
- Access logs with correlation IDs; authorization headers and query tokens redacted.
- No service is directly reachable from the internet.
- `/internal/**` is never routed at the public edge.

### Minimal profile (cost-constrained disposable demo)

```text
Client
  → Application Load Balancer (public subnets)
  → ECS Fargate services (private subnets)
```

This profile removes CloudFront, WAF and API Gateway. It is cheaper and simpler, but it loses
gateway-level throttling, managed WAF rules and a clean JWT-authorizer boundary. It is acceptable
only for a time-boxed, synthetic-data demo with an explicit cost approval. The reduction in
fidelity must be stated in the lab, not hidden.

### Local profile

```text
Client
  → Local reverse proxy (Traefik; version verified in COMP-01)
  → Service containers
```

Local TLS is optional. If enabled, use a locally trusted development certificate. Local auth uses
a Keycloak realm with synthetic users. Local ingress must mirror the public route table closely
enough that path and header behaviour is testable.

## 3. Authentication

| Actor | Mechanism | Token | Notes |
|---|---|---|---|
| Shopper | OIDC authorization code + PKCE | JWT access token | No password storage in our services |
| Administrator | OIDC authorization code + PKCE | JWT access token | MFA enforced by the IdP for staff |
| Finance / auditor | OIDC authorization code + PKCE | JWT access token | MFA enforced by the IdP |
| Service | OAuth2 client credentials | JWT access token | One client per service, least-privilege scopes |
| CI/CD | OIDC federation to the cloud provider | Short-lived cloud credentials | No long-lived access keys |
| Payment provider webhook | Provider signature | Signed payload | Verify signature, timestamp and replay window |

### Identity provider decision

- The platform does **not** implement its own identity provider.
- Every service is an OAuth2 resource server that validates JWT access tokens.
- Local development uses Keycloak with a committed realm export containing synthetic users only.
- AWS cloud demo uses Amazon Cognito (selected OIDC provider, verified in COMP-01);
  the exact product and configuration must be verified in COMP-01.
- Azure and GCP tracks use their native identity services where they map cleanly, but the
  application contract remains OIDC/JWT.
- Token claims used by the application: `sub`, `iss`, `aud`, `exp`, `iat`, `scope`, `roles`,
  `tenant_id` (reserved), `customer_id` (synthetic).

## 4. Authorization

### Scopes

| Scope | Grants |
|---|---|
| `catalog.read` | Read products |
| `catalog.write` | Create/update/archive products |
| `orders.write` | Create/cancel own orders |
| `orders.read.own` | Read own orders |
| `orders.read.all` | Read all orders (staff/audit) |
| `inventory.read` | Read stock |
| `inventory.write` | Reserve/release/adjust stock |
| `payments.write` | Authorize/capture/refund (service only) |
| `payments.read` | Read payment state (staff/service) |
| `invoices.write` | Request/upload/complete invoices |
| `invoices.read.own` | Read own invoices |
| `invoices.read.all` | Read all invoices (finance/audit) |
| `audit.read` | Query audit records |
| `notifications.read` | Read notification status |
| `analytics.read` | Read analytics projections |
| `ops.read` | Read operational endpoints and dashboards |

### Roles (composite)

| Role | Scopes |
|---|---|
| `customer` | `catalog.read`, `orders.write`, `orders.read.own`, `invoices.read.own` |
| `catalog-admin` | `catalog.read`, `catalog.write`, `inventory.read`, `inventory.write` |
| `finance` | `invoices.read.all`, `invoices.write`, `orders.read.all`, `payments.read` |
| `auditor` | `audit.read`, `orders.read.all`, `invoices.read.all`, `analytics.read` |
| `ops` | `ops.read`, `analytics.read`, `notifications.read` |
| `service` | Explicit per-service scopes only; never a wildcard |

### Enforcement rules

1. The gateway performs coarse scope checks.
2. Every service re-validates the token and performs its own authorization. A gateway decision is
   not trusted as the only control.
3. Object-level authorization is mandatory: a customer may read only their own order/invoice.
   This is tested with IDOR cases.
4. Internal endpoints require a service identity and are not reachable from the public edge.
5. Deny by default. A missing scope is a `403`, not a silent allow.
6. Administrative actions record the actor reference in the audit trail.
7. East-west calls resolve healthy instances through Consul DNS. Consul intentions restrict which
   service may call which; the mesh profile adds mTLS. See `PLATFORM_COMPONENTS.md` §3.
8. Service identities are separate from user tokens. A service must not forward a user token to
   another service as its own workload identity.

## 5. Payment and PCI boundary

- The platform never receives, stores or logs card numbers, CVV, full track data or magnetic
  stripe data.
- Card entry happens in the payment provider's hosted UI or hosted fields.
- Our services store only a provider reference/token, amount, currency, status and timestamps.
- The payment provider sandbox is used for all course labs.
- Webhooks are verified with the provider's signature mechanism and deduplicated by provider
  event ID.
- The design intent is to keep card data out of our systems and minimize PCI DSS scope. A formal
  PCI DSS scope determination and SAQ level are **out of scope** for this course and require a
  qualified assessor. Do not claim PCI compliance.

## 6. Secrets and key management

| Secret | Local | Cloud | Rule |
|---|---|---|---|
| Database password | `.env` file, ignored by Git | Secrets Manager / secret store | Never in Git, logs or Terraform state |
| OIDC client secret | Keycloak realm config, synthetic | Secrets Manager | Rotate; no long-lived shared secret |
| Payment provider key | `.env` sandbox key | Secrets Manager | Sandbox only; never a live key |
| Kafka credentials | Local SASL config | Confluent service account/API key | Least-privilege, per-service |
| Object storage access | Local container credentials | IAM task role / workload identity | Prefer identity over static keys |
| Signing key (PQC lab) | Local test key | KMS-backed key | Never export private key |

Rules:

- `.env.example` is committed with placeholders only.
- `.env`, `*.pem`, `*.key`, `*.p12`, `*.jks` are ignored.
- Terraform variables marked `sensitive` only suppress display; they do not encrypt state.
- CI uses OIDC federation; no static cloud access keys in pipeline secrets.
- Secret scanning runs in CI and fails the build on a detected secret.

## 7. Threat model summary (STRIDE)

| ID | Threat | Boundary | Mitigation | Test |
|---|---|---|---|---|
| T1 | Token forgery/replay | B1 | Signature, issuer, audience, expiry validation; short token lifetime; TLS | Invalid/expired/wrong-audience token tests |
| T2 | Broken object-level authorization (IDOR) | B1/B2 | Per-resource ownership checks; deny by default | Customer A reads customer B order → 403/404 |
| T3 | Injection (SQL/NoSQL/command) | B2/B4 | Parameterized queries, input validation, no string-built queries | Malicious payload tests |
| T4 | SSRF via URL fields | B2 | No user-supplied URLs fetched server-side; allow-list for providers | Attempt internal metadata URL → rejected |
| T5 | Malicious file upload | B6 | Size/type limits, magic-byte check, quarantine, optional malware scan | EICAR-style synthetic test file → quarantined |
| T6 | Presigned URL abuse | B6 | Short expiry, content-type and size conditions, object-key isolation, authorization check | Expired/wrong-tenant URL → denied |
| T7 | Over-privileged service identity | B3/B5 | One identity per service, least-privilege scopes/ACLs, no wildcard | Negative authorization tests |
| T8 | Event injection / poison message | B5 | Schema validation, size limits, DLQ, consumer isolation | Malformed event → DLQ, no crash loop |
| T9 | PII leakage in logs/events | All | Redaction, pseudonymous IDs, schema review | Log scan for email/token patterns |
| T10 | Supply-chain compromise | B8 | Pinned versions, SBOM, scan, signed images, provenance | Tampered artifact fails verification |
| T11 | Privilege escalation via cloud console | B7 | SSO, MFA, permission sets, break-glass procedure, CloudTrail | Access review; denied action test |
| T12 | Destructive teardown of the wrong environment | B7 | Environment guard, typed confirmation, account/region display, state protection | Dry-run refusal test |
| T13 | DoS / cost exhaustion | B1 | WAF rate limits, gateway throttling, budgets, quotas, TTL | Load test with budget alarm |
| T14 | Kafka topic data leak | B5 | Per-service ACLs, no public topics, PII-minimized payloads | Unauthorized consumer denied |

This is a starter threat model, not a complete security assessment. It is expanded in the security
work package with abuse cases, data-flow diagrams and a risk register.

## 8. Upload security detail

1. The client requests an upload; the service validates the order reference and creates a
   `PENDING_UPLOAD` record.
2. The presigned PUT URL has a short expiry (proposal: 5-15 minutes), an allowed content type and
   a maximum size condition.
3. The object key is server-generated and includes the invoice ID and a random suffix. The client
   cannot choose an arbitrary key.
4. The service never trusts the client-declared content type alone. It checks magic bytes and
   size after upload.
5. Files are written to a `pending/` prefix, validated, then moved to `accepted/` or
   `quarantine/`.
6. Only `accepted/` objects can be downloaded. Quarantine objects are never served.
7. A malware scanner is an extension point. If it is not implemented in v1, the lab must say so
   and must not claim malware protection.
8. Object lifecycle rules delete pending and quarantine objects after a short period.

## 9. Supply chain

- Pin dependency versions and commit lock files.
- Generate an SBOM for every image.
- Scan dependencies, images and IaC.
- Sign images and attest provenance where the toolchain supports it.
- Promote immutable digests, not mutable tags.
- Verify signatures before deployment where supported.
- Record exceptions with owner, expiry and compensating control.

## 10. Privacy and logging

- Synthetic data only; no production PII.
- Logs contain correlation IDs and trace IDs, not tokens, presigned URLs or raw contact data.
- Event payloads use pseudonymous references.
- Audit records retain actor references and reason codes, not document content.
- Data retention is defined in `DATA_OWNERSHIP.md` and enforced by lifecycle jobs.

## 11. Open decisions — resolved proposals

1. AWS IdP: Amazon Cognito (verify scopes/client credentials in COMP-01); Keycloak local;
   Azure/GCP identity comparison-only in this run.
2. Service-to-service mTLS is deferred to the Consul mesh advanced lab; Consul intentions apply in
   the core lab.
3. WAF is included in the full ingress profile, which is the target for the first approved AWS
   demo; minimal ALB-only is a cost fallback with stated fidelity loss.
4. Malware scanner is a documented extension point in v1; size, magic-byte, checksum and quarantine
   validation are enforced.
5. Token lifetimes: access token 15 minutes, refresh token 8 hours, clock skew 2 minutes (proposal;
   verify IdP support); key rotation documented in COMP-01.
6. `/internal/**` is never routed at the public edge; path restriction is mandatory and a separate
   listener is preferred where supported.
7. Local reverse proxy is Traefik.

These remain PROPOSED until human approval. See `OPEN_DECISIONS_RESOLUTION.md`.
