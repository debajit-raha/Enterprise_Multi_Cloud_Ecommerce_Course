# ADR-0006: Identity, Authorization and Payment Security Boundary

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Security owner + architecture owner (not assigned)
- Related work packages: ARCH-01, COMP-01, SEC-01

## Context and problem

The platform needs authentication for shoppers and staff, service-to-service identity, fine-grained
authorization and a payment boundary that keeps card data out of our systems. Building an identity
provider is expensive, risky and not a teaching objective. Storing card data would expand PCI scope
and violate the course safety rules.

## Decision drivers

- No password or card storage in our services.
- Short-lived, scoped credentials.
- Local development without a cloud account.
- Portability across AWS, Azure and GCP.
- Object-level authorization and IDOR resistance.
- No long-lived cloud keys in CI.

## Options considered

1. **Build a custom identity service.** Rejected: high risk, high cost, no teaching value.
2. **Session cookies with a custom login.** Rejected: same problem plus CSRF complexity.
3. **External OIDC provider; services are OAuth2 resource servers.** Chosen.
4. **API keys for users.** Rejected: not authentication, hard to scope and rotate.
5. **Store card data and become PCI-scoped.** Rejected: violates safety rules and teaching scope.

## Decision

### Authentication

- Delegate authentication to an OIDC provider.
- Local: Keycloak with a committed synthetic realm.
- AWS cloud: Amazon Cognito is the selected OIDC provider for AWS (user pool, scopes, client
  credentials), to be verified in COMP-01. Keycloak remains the local provider.
  verified in COMP-01.
- Azure/GCP: native identity services where they map cleanly; the application contract stays
  OIDC/JWT.
- Services validate JWT signature, issuer, audience, expiry, `scope` and relevant claims.
- Service-to-service uses OAuth2 client credentials with one client per service.
- CI/CD uses OIDC federation to the cloud provider; no static access keys.

### Authorization

- Scopes and roles as defined in `SECURITY_AND_INGRESS.md`.
- Deny by default. Gateway does coarse checks; each service re-validates and enforces object-level
  ownership.
- Internal endpoints require service identity and are not routed publicly.

### Payment boundary

- No card data enters our services, logs, events or databases.
- Card entry uses the provider's hosted UI/hosted fields.
- We store only provider reference/token, amount, currency, status and timestamps.
- Webhooks are signature-verified and deduplicated.
- The design intent is to minimize PCI scope. A formal PCI DSS scope/SAQ determination is out of
  scope and must not be claimed.

### Secrets

- Cloud secret manager for deployed secrets; local `.env` ignored by Git.
- No secrets in Git, logs, images or Terraform state.
- Rotation procedures and expiry alarms are required.
- Vault is an optional later lab, not a v1 dependency.

## Consequences and trade-offs

Positive:

- No password or card data in our systems.
- Standards-based, portable authentication.
- Local development is realistic with Keycloak.
- Clear security boundary for payments.

Negative:

- External IdP is a dependency and a failure point.
- Token configuration (issuer, audience, scopes, clock skew) is easy to get wrong.
- Keycloak adds a local container and realm management.
- Provider hosted UI limits UI customization.

Mitigations:

- Cache JWKS with bounded refresh and handle key rotation.
- Contract tests for token validation.
- A synthetic realm export is committed and reviewed.
- Document the IdP failure mode and fallback (fail closed).

## Security and privacy impact

- Strong positive: removes card and password data from scope.
- Requires careful audience/issuer validation to prevent token confusion.
- Object-level checks prevent IDOR.
- Pseudonymous customer IDs reduce PII exposure.

## Cost and operational impact

- Managed IdP may have per-user cost; the demo uses a small synthetic user set.
- Keycloak is free locally but consumes resources.
- Token/key rotation requires operational procedures.
- Payment sandbox is free or low-cost within provider limits.

## Local development impact

- Keycloak container with a synthetic realm and test users.
- Services configured with a local issuer URL.
- Tests obtain tokens from Keycloak or a signed test token generator with the same claims.
- No real email or phone numbers.

## Cloud deployment and teardown impact

- IdP configuration is IaC-managed where the provider supports it; otherwise documented console
  steps plus export.
- Teardown removes app clients, test users, secrets and keys.
- Payment provider sandbox resources are cleaned up or documented.
- No production identity tenant is touched.

## Testing and evidence required

- Valid token → allowed.
- Missing token → 401.
- Expired token → 401.
- Wrong audience/issuer → 401.
- Missing scope → 403.
- Customer A reads customer B order/invoice → 403/404 (IDOR).
- Service token cannot call an endpoint outside its scopes.
- Webhook with invalid signature → rejected.
- Log scan finds no token or card data.

## Official references

- Workspace: `SECURITY_AND_INGRESS.md`, `SYSTEM_CONTEXT_AND_JOURNEYS.md` J8.
- Blueprint Part 23 (security), Part 15 (API auth), Part 05 (identity governance).
- OIDC, OAuth 2.0 and PCI DSS references are to be recorded with URL and access date in
  `10_RESEARCH/` during COMP-01. No external URL is asserted here, and no compliance claim is made.
