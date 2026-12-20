# Reference 62 — Confluent Cloud Topics, Schemas, ACLs and Private Network Lab

Status: **LOCAL_OFFLINE_PACKAGE_VALIDATED_CLOUD_NOT_EXECUTED**.

This package is the approval-gated Confluent Cloud hands-on lab that follows the local
streaming lab in reference 61. It is prepared entirely offline from repository contracts:
eleven catalog topics, twenty-one Schema Registry subjects with `BACKWARD_TRANSITIVE`
compatibility, nine least-privilege runtime service accounts with 63 explicit `ALLOW`
Kafka ACL rows, conditional PrivateLink/peering networking with DNS gates, optional
connectors disabled by default, pinned Terraform provider templates, deterministic
validators, plan-only Terraform/CLI/HTTP/Console procedures, teardown order and a residual
checklist.

**No Confluent Cloud, Terraform init/validate/plan/apply/destroy, provider download,
Kafka broker, Schema Registry, connector, DNS or billing action was executed.** Every
cloud status is `NOT EXECUTED`.

## Boundaries preserved

- ECS Fargate remains the primary runtime for the commerce platform.
- Vault reference 43 is the only secret manager; Consul KV stays non-secret only; Boundary
  provides operator access only; Nomad is comparison-only; Packer builds EC2 AMIs only and
  never Fargate images.
- No cloud credentials, API keys, Kafka key/secret pairs, Schema Registry credentials,
  service-account JSON, tfvars, tfstate, tfplan, backend file, provider cache or committed
  lockfile are stored. Approved apply-time credentials come only from Vault-injected
  environment variables.
- No vendor benchmarks, price quotes, SLA claims, feature-parity claims, zone availability
  claims or exam guarantees are made. Official tier/feature/region/pricing verification is
  `NOT EXECUTED` and must be recorded separately before any approval.

## Quick local/offline validation

Run from this directory (`platform/confluent-cloud-lab`):

```bash
bash scripts/run-local-validation.sh --package-only
```

Full local validation including the documentation and service-map verifier:

```bash
bash scripts/run-local-validation.sh
```

The runner sets `PYTHONDONTWRITEBYTECODE=1`, validates JSON contracts, parses Python ASTs,
checks shell syntax, runs `terraform fmt -check -recursive`, scans for secrets/markers/
residue, validates contracts and static Terraform/network/schema/identity/plan rules, runs
the deterministic scenarios and static audit, runs the unit tests and (unless
`--package-only`) verifies the reference document byte-for-byte.

Individual local commands:

```bash
python3 scripts/scan_project.py
python3 scripts/validate_cloud_contracts.py
python3 scripts/run_cloud_lab_plan.py
python3 scripts/run_cloud_lab_plan.py --json
python3 scripts/run_cloud_lab_plan.py --plan
PYTHONPATH=src python3 -m unittest discover -s tests -v
terraform fmt -check -recursive .
python3 scripts/verify_reference_62.py
```

No command above calls a cloud API, downloads a provider, starts Docker/Kafka, or writes
state/plan/credential files. `--plan` prints command templates only; every entry has
`executed: false` and `status: NOT EXECUTED`.

## Package layout

- `config/cloud-lab-contract.json` — approval gate fields, tier verification rows (all
  unverified), secret boundary, private network/connector gates, teardown order, residual
  checklist and 10 recorded gaps.
- `config/topic-plan.json` — 11 topics (8 event + 3 DLQ) with partitions, retention,
  `cleanup.policy=delete`, key rationale, producers/consumers and subject mapping.
- `config/schema-gate-cases.json` — 21-subject compatibility policy and 8 evolution cases
  (3 compatible, 5 breaking).
- `config/identity-acl-plan.json` — 9 runtime service accounts and 63 derived ACL rows.
- `config/network-dns-plan.json` — private network default disabled, PrivateLink/peering
  modes, DNS verification and residual checks.
- `config/connector-plan.json` — connectors optional and disabled by default with separate
  approval, billing and teardown requirements.
- `config/teardown-plan.json` — ordered 9-step teardown and residual/billing-lag review.
- `config/checklist.json` — 18 honest checklist items across 12 areas.
- `terraform/bootstrap/` — pinned provider 2.97.0 templates for environment, cluster and
  conditional private network resources; no inline credentials.
- `terraform/controlplane/` — pinned provider templates for topics, subject configs,
  schemas, service accounts and ACL rows driven by the JSON contracts; no API keys.
- `src/confluent_cloud_lab/` — deterministic offline modules:
  - `approval.py` — approval gate (always `executed=False`).
  - `contracts.py` — JSON contract validation and ACL derivation.
  - `schema_gate.py` — offline JSON Schema subset and `BACKWARD_TRANSITIVE` registry.
  - `identity.py` — deny-by-default ACL simulation and least-privilege checks.
  - `network.py` — private networking/DNS approval gate and template guardrails.
  - `terraform_static.py` — template static audit and teardown order checks.
  - `planner.py` — plan-only Terraform/CLI/HTTP/Console/teardown templates.
  - `secrets.py` — secret/marker/residue scanner.
  - `scenarios.py` — 11 deterministic local scenarios (88 checks).
  - `audit.py` — 11-check static audit.
  - `cli.py` — local CLI facade (`status`, `contracts`, `plan`, `scenarios`, `audit`).
- `scripts/` — scan, contract validator, scenario/plan runner, local validation shell and
  reference verifier.
- `tests/test_cloud_lab.py` — 58 offline unit tests.

## Approval-gated cloud procedure summary

1. Record written approval with all 16 fields: approval reference, approver, account/org,
   cloud, region, tier, budget cap/currency/owner, time-box, stop conditions, teardown
   owner, billing-lag acknowledgement, official docs verification date, private network
   decision and operator replay decision.
2. Verify official Confluent Cloud docs on approval date for tier/feature limits, topic
   config support, Schema Registry package/quota, service account/ACL/RBAC behavior,
   PrivateLink/peering region/zone support, connector availability/billing and billing lag.
   Store only URL/date/initials evidence; do not store price quotes or credentials.
3. Inject provider and runtime credentials from Vault reference 43 into the approved
   operator environment only. Never write credentials to tfvars, plans, state or repo.
4. Run `terraform init`/`validate`/`plan`/`apply` for `terraform/bootstrap` with an approved
   encrypted remote backend, then for `terraform/controlplane` using approved environment
   variables. Every step remains `NOT EXECUTED` in this package.
5. Verify 11 topics, 21 subjects at `BACKWARD_TRANSITIVE`, 9 service accounts, 63 ACL rows,
   optional/disabled connector state and network/DNS state according to the approved
   decision using redacted CLI/Console/HTTP checks.
6. Teardown in order: optional connectors -> topics -> schema subjects -> ACLs -> service
   accounts/API keys -> network/DNS attachments -> cluster -> environment -> residual check.
   Revoke keys/leases, remove temp evidence, review billing/usage after possible billing
   lag and never claim zero cost.

## Teardown and residual invariants

- Connectors are optional and step 1 if ever approved; otherwise confirm none exist.
- Topics precede subject cleanup; subjects precede ACL removal; ACLs precede service
  accounts because ACL principals reference service account ids; service accounts and
  network resources precede cluster; cluster precedes environment; residual check is last.
- Residual checklist covers connectors, topics, subjects, ACLs, service accounts/API keys,
  Vault leases/rotation, network/attachments/peering/DNS, customer route changes, cluster,
  environment, scheduling billing review and removing temporary local evidence.
- Billing can lag teardown; zero cost is never claimed.

## Honest gap register (all `NOT EXECUTED` or `RECORDED - NOT FIXED`)

`GAP-CONFLUENT-CLOUD-EXECUTION`, `GAP-OFFICIAL-DOCS-TIER-PRICE-VERIFY`,
`GAP-PROVIDER-INIT-VALIDATE`, `GAP-PRIVATENET-VERIFY`, `GAP-RBAC-SCHEMA-VERIFY`,
`GAP-AUTOCREATE-CONTROL`, `GAP-CONNECTOR-OPTIONAL`, `GAP-KEY-ROTATION-OWNERSHIP`,
`GAP-BILLING-LAG-COST`, `GAP-OPERATOR-REPLAY-POLICY`.

The current peering template implements AWS VPC peering only; Azure/GCP peering require a
separately reviewed template and approval. Kafka ACLs do not model full Schema Registry
RBAC; schema access is documented as an approval-time check. No cluster-level Terraform
setting disables auto-topic creation, so approval-time cluster verification is required.

## Related references

- Reference 61: local/loopback streaming lab and platform comparison (validated locally).
- Reference 63: certification/hands-on troubleshooting drills (reserved; follows this lab
  if approved).
- Teardown/lifecycle/residual rules: references 52 and 43.
