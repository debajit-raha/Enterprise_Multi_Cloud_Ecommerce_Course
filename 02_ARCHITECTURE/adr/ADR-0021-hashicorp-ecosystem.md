# ADR-0021: HashiCorp Ecosystem Scope — Vault, Packer, Consul, Boundary and Nomad

- Status: ACCEPTED (human approval 2026-12-15)
- Date: 2026-12-15
- Owners: Platform/security owner (not assigned)
- Related work packages: ARCH-01, COMP-01, SEC-01, INFRA-02
- Blueprint source: Part 09 — HashiCorp ecosystem

## Story analogy

A secure office building needs a locked safe for keys (Vault), a standard way to build identical
locked doors (Packer), a directory of open shops (Consul), a receptionist who escorts visitors to
restricted rooms (Boundary) and an alternative building-management system kept for comparison
(Nomad). Each tool has a different job; none is the whole building.

## Context and problem

The blueprint requires the HashiCorp ecosystem: Vault, Packer, Consul, Boundary and Nomad. The
earlier architecture included Consul only. Leaving the rest out would make the course incomplete
and would leave secret management, image building, privileged access and scheduler comparison
unexplained.

## Decision drivers

- Cover every blueprint HashiCorp teaching objective.
- Keep the first local demo small enough to finish.
- Do not use a tool where a simpler platform-native option is the primary path.
- Keep secrets out of Consul, Git and Terraform state.
- Keep every cloud resource under Terraform ownership.
- Verify product capabilities instead of guessing.

## Options considered

1. **Ignore the ecosystem except Consul.** Rejected: blueprint Part 09 would be missed.
2. **Put Vault, Packer, Consul, Boundary and Nomad in the first local demo.** Rejected: too much
   operational weight before the core business flow works.
3. **Stage the tools by job:** Vault for secrets, Packer for AMIs, Consul for discovery, Boundary
   for advanced access, Nomad as a comparison lab. Chosen.
4. **Replace Consul with Vault or Boundary.** Rejected: each tool solves a different problem.

## Decision

1. **Vault** is the secret-management lab: local dev server first, policies/KV/database leases,
   then a verified AWS deployment. Consul KV never stores secrets.
2. **Packer** builds immutable AMIs for EC2-hosted platform components where an AMI is needed. It
   does not build ECS Fargate task images.
3. **Consul** remains the discovery/health/non-secret-KV/intentions layer; mesh is an advanced lab.
4. **Boundary** is an advanced operator-access lab, not an application authentication service.
5. **Nomad** is a comparison lab only. ECS Fargate remains the primary AWS runtime.
6. All cloud resources for these labs are Terraform-owned under `05_INFRASTRUCTURE/terraform/`.
7. Each product lab is time-boxed, evidenc-linked, and destroyed with a residual check.

## Why this decision

- It aligns the architecture with blueprint Part 09.
- It keeps the first local vertical slice focused on business flow.
- It teaches each tool for its real job rather than as a product checklist.

## What we give up

- Additional labs and setup time.
- Vault/Boundary/Nomad operational learning is spread across later Parts.
- Packer AMI builds add image lifecycle work.
- The course must consciously explain why Nomad is not the production runtime.

## When this hurts

A learner asks why we do not run Kubernetes or Nomad as the primary runtime. The answer is in
ADR-0001 and the blueprint: ECS Fargate is the primary AWS runtime; Nomad is a comparison lab.
If the course later adopts Nomad as primary, that requires a new ADR and rebuild of deployment
assumptions.

## Consequences and trade-offs

Positive: complete blueprint coverage; secrets, images, discovery and privileged access each have
a clear owner; Nomad comparison does not destabilise the platform.

Negative: more labs, more credentials, more teardown paths, and more COMP-01 verification work.

Mitigations: opt-in local profiles; staged AWS labs; one Terraform owner; expiry tags; residual
checks; explicit verification gates.

## Security and privacy impact

- Vault root tokens and unseal keys are never committed or logged.
- Dynamic database credentials must be revoked after tests.
- Packer base images are pinned and scanned.
- Boundary access is audited and time-limited.
- Consul KV is non-secret only.

## Cost and operational impact

- Local Vault/Packer/Nomad labs are free but consume laptop resources.
- AWS EC2-hosted Consul/ELK/Vault/Boundary/Nomad lab resources bill hourly; time-box them.
- AMIs and snapshots can remain after instances are deleted; residual check includes them.
- HCP Vault/Boundary managed offerings require price approval if selected.

## Local development impact

- Vault dev server is in the `secrets` profile.
- Packer build can run locally against a documented builder.
- Boundary advanced lab is opt-in.
- Nomad comparison profile is opt-in and separate from the eight-service runtime.

## Cloud deployment and teardown impact

- Terraform roots/modules own Vault, Packer-related image tags, Consul, Boundary and Nomad lab.
- Packer produces an AMI ID passed to Terraform; destroy must deregister the AMI and snapshots.
- Vault leases and credentials are revoked before destroy.
- Residual check includes AMIs, snapshots, secrets, KMS keys, load balancers and volumes.

## Testing and evidence required

- Vault policy allows/denies expected paths; database lease expires and is revoked.
- Packer build produces a reproducible AMI with tags; scan result recorded.
- Consul healthy/unhealthy discovery and intention tests (ADR-0015).
- Boundary session is authenticated, authorised and audited.
- Nomad comparison lab deploys one sample workload and destroys it.
- No secret appears in Git, logs, Terraform state or lecture notes.

## Official references

- Workspace: `02_ARCHITECTURE/HASHICORP_ECOSYSTEM.md`, `PLATFORM_COMPONENTS.md` §3.
- Blueprint Part 09; source register entries for HashiCorp products.
- Product capabilities, HCP offerings, Terraform providers and versions are **not verified here**;
  record official URLs and access dates in `10_RESEARCH/` during COMP-01.
