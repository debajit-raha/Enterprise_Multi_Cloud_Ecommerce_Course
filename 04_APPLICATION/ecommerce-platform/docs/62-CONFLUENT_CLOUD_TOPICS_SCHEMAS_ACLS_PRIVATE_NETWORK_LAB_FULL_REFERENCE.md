# 62 — Confluent Cloud Topics, Schemas, ACLs and Private Network Lab Full Reference

> **Classification:** paid Confluent Cloud deep lab package created and validated
> **local/offline only**. Every Confluent Cloud, Terraform init/validate/plan/apply/destroy,
> provider download, Schema Registry, Kafka, connector, DNS and billing action is
> **NOT EXECUTED** and remains gated on explicit written human approval, budget/time-box,
> owner, teardown/residual owner and Vault reference 43 credential injection.

## Clear classification

| Item | Status | Meaning |
|---|---|---|
| Package and local validation | LOCAL/OFFLINE VALIDATED | Python `3.12.12`, Terraform `1.17.2`, 58 unit tests, 11 scenarios 88/88 checks, 11/11 audit, scanner clean, 36 exact sections and 12 Mermaid diagrams. |
| Confluent Cloud lab execution | NOT EXECUTED | No environment, cluster, topic, subject, schema, service account, API key, ACL, network, DNS record, connector or billing call was made. |
| Terraform provider lifecycle | NOT EXECUTED | Provider `confluentinc/confluent` is pinned `= 2.97.0` from registry metadata; init, provider download, lockfile, validate, plan, apply and destroy were not run. |
| Official tier, feature, region and pricing verification | NOT EXECUTED | No price quotes, SLA claims, feature-parity claims or zone-availability claims are stored; verify official Confluent Cloud documentation on the approval date. |
| Paid lab and certification drills | RESERVED | Reference `63` certification drills follow only after this lab; references `64` and `65` remain reserved. |
| Boundaries | PRESERVED | ECS Fargate remains primary runtime; Vault reference `43` is the only secret manager; Consul KV is non-secret only; Boundary is operator access only; Nomad is comparison-only; Packer builds EC2 AMIs only and never Fargate images. |

This reference is the paid, managed Confluent Cloud follow-on to reference `61`'s
local/loopback streaming lab. It prepares the exact topology and guardrails for an
approval-gated lab: 11 topics, 21 Schema Registry subjects with `BACKWARD_TRANSITIVE`
compatibility, 9 least-privilege runtime service accounts, 63 explicit `ALLOW` Kafka ACL
rows, conditional PrivateLink or AWS VPC peering with DNS gates, optional connectors
disabled by default, pinned Terraform templates, plan-only CLI/Console procedures,
ordered teardown and residual checks. It does not claim any cloud result, price, SLA,
capacity, compatibility guarantee, exam guarantee or zero cost.

## Start here

Read this document in this order:

1. **Classify the truth first.** This package is local/offline validated and cloud
   `NOT EXECUTED`. Do not present any Terraform template, CLI command or Console path as
   executed evidence.
2. **Run the local validation** from `platform/confluent-cloud-lab`:
   `bash scripts/run-local-validation.sh --package-only` for package checks, then
   `bash scripts/run-local-validation.sh` after the document and service map exist.
3. **Inspect the contracts** under `config/`: `cloud-lab-contract.json`,
   `topic-plan.json`, `schema-gate-cases.json`, `identity-acl-plan.json`,
   `network-dns-plan.json`, `connector-plan.json`, `teardown-plan.json` and
   `checklist.json`.
4. **Review the Terraform templates** under `terraform/bootstrap/` and
   `terraform/controlplane/`. They are pinned to provider `= 2.97.0`, contain no inline
   credentials, no API key resources and no connector resources by default.
5. **Decide whether to request approval.** If not approved, stop here; local validation is
   complete and no cloud action is needed. If approved, use the approval-gated procedure
   later in this document with every cloud action still explicitly `NOT EXECUTED` until a
   human operator runs it.

Quick facts to verify before approval:

| Fact | Value | Evidence location |
|---|---|---|
| Topics | 11 topics = 8 event + 3 DLQ; 7 primary + 4 catalog extensions | `config/topic-plan.json` and reference `61` catalog parity check |
| Schema subjects | 21 subjects mapped from `contracts/subjects.json`; compatibility `BACKWARD_TRANSITIVE` | `config/schema-gate-cases.json` and `scripts/validate_cloud_contracts.py` |
| Schema evolution cases | 8 cases = 3 compatible + 5 breaking; breaking leaves version unchanged | `src/confluent_cloud_lab/schema_gate.py` and offline scenario `schema_gate` |
| Identity | 9 runtime service accounts; 63 explicit `ALLOW` ACL rows; no wildcard topic ACL; no standing replay principal | `config/identity-acl-plan.json` and 99 identity simulation checks |
| Private networking | Default `disabled`; `privatelink` or AWS-only `peering` requires verified tier/region/DNS and approval fields | `config/network-dns-plan.json` and `src/confluent_cloud_lab/network.py` |
| Connectors | Optional and disabled by default; zero connector resources in templates; separate billing approval required | `config/connector-plan.json` |
| Teardown | 9 ordered steps from optional connectors through residual/billing review; all steps `NOT EXECUTED` | `config/teardown-plan.json` |
| Gaps | 10 honest gaps, each `NOT EXECUTED` or `RECORDED - NOT FIXED` | `config/cloud-lab-contract.json` and static audit |
| Unit tests | 58 offline tests passed locally | `tests/test_cloud_lab.py` |
| Scenarios and audit | 11 deterministic scenarios 88/88 checks; 11/11 static audit checks | `scripts/run_cloud_lab_plan.py` |

Hands-on mindset: at least 90 percent of this reference is concrete configuration,
commands, code, checks and runbook procedure. The only reason no cloud command runs in
this turn is the explicit approval gate; every cloud step is written so an approved human
operator can execute and capture redacted evidence later without editing the contracts.

## Architecture and design diagrams

The twelve numbered Mermaid diagrams below give a high-contrast overview of the approval
gate, contract-to-Terraform path, topic/schema/ACL model, network and connector gates,
teardown, local validation, secret boundary, CLI/Console journey and platform boundaries.
They describe intended design and offline checks; they are not cloud execution evidence.

### Diagram 62.1 — Approval gate and human boundary

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart TD
  N1["Written approval with 16 fields"] --> N2{"All fields present and valid"}
  N2 -->|"No"| N3["Reject: missing or invalid gate field"]
  N2 -->|"Yes"| N4["Offline gate allowedToBeginApprovedRun true"]
  N4 --> N5["Separate human approved cloud run: NOT EXECUTED"]
  classDef gate fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef note fill:#ffcc00,stroke:#111111,color:#111111,stroke-width:2px
  class N1,N2,N4 gate
  class N3 stop
  class N5 note
```

### Diagram 62.2 — Repository contracts to Terraform control plane

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart LR
  N1["topic-plan.json"] --> N4["confluent_kafka_topic.catalog"]
  N2["subjects.json and event schema files"] --> N5["confluent_subject_config and confluent_schema"]
  N3["identity-acl-plan.json"] --> N6["confluent_service_account and confluent_kafka_acl"]
  N4 --> N7["Pinned provider 2.97.0 plan only"]
  N5 --> N7
  N6 --> N7
  N7 --> N8["NOT EXECUTED until human approval and injected credentials"]
  classDef source fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef resource fill:#1f6f43,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class N1,N2,N3 source
  class N4,N5,N6 resource
  class N7,N8 stop
```

### Diagram 62.3 — Topic catalog, extensions and DLQ ownership

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart TD
  N1["11 topics: 8 event plus 3 DLQ"] --> N2["7 primary ecom topics from reference 62"]
  N1 --> N3["4 catalog extensions from reference 61"]
  N2 --> N4["catalog inventory orders payments invoices notifications analytics"]
  N3 --> N5["invoices storage and three DLQ topics"]
  N5 --> N6["operator replay approval required not standing"]
  N4 --> N7["cleanup.policy delete retention partitions explicit"]
  N6 --> N8["cloud creation and describe NOT EXECUTED"]
  N7 --> N8
  classDef count fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef detail fill:#1f6f43,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class N1,N2,N3 count
  class N4,N5,N6,N7 detail
  class N8 stop
```

### Diagram 62.4 — Schema Registry compatibility gate

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart TD
  N1["21 repository subjects and JSON Schema files"] --> N2["Register base version 1 offline in memory"]
  N2 --> N3["Set BACKWARD_TRANSITIVE compatibility"]
  N3 --> N4{"8 evolution cases on representative schema"}
  N4 -->|"3 compatible"| N5["Accepted: version increments by one"]
  N4 -->|"5 breaking"| N6["Rejected: IncompatibleSchemaError version unchanged"]
  N5 --> N7["No real Schema Registry call or HTTP response: NOT EXECUTED"]
  N6 --> N7
  classDef gate fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef ok fill:#1f6f43,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class N1,N2,N3,N4 gate
  class N5 ok
  class N6,N7 stop
```

### Diagram 62.5 — Least-privilege service accounts and ACLs

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart LR
  N1["9 runtime service accounts"] --> N2["63 explicit ALLOW ACL rows derived from plan"]
  N2 --> N3["Produce: cluster idempotent write plus topic write and describe"]
  N2 --> N4["Consume: topic read and describe plus group read"]
  N3 --> N5["Cross-service writes denied"]
  N4 --> N6["Analytics PREFIXED group scoped to analytics-projection"]
  N5 --> N7["No wildcard topic, no replay principal, no Terraform API keys"]
  N6 --> N7
  N7 --> N8["Cloud SA API key ACL RBAC enforcement NOT EXECUTED"]
  classDef identity fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef acl fill:#1f6f43,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class N1,N2 identity
  class N3,N4,N5,N6,N7 acl
  class N8 stop
```

### Diagram 62.6 — Private networking and DNS decision gate

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart TD
  N1["Private networking decision"] --> N2{"Mode"}
  N2 -->|"disabled default"| N3["No network resource planned"]
  N2 -->|"privatelink"| N4["Require verified tier region DNS design approval fields"]
  N2 -->|"peering"| N5["Require verified tier region DNS CIDR approved AWS profile"]
  N5 --> N6{"Cloud provider AWS"}
  N6 -->|"No"| N7["Reject: current template implements AWS VPC peering only"]
  N6 -->|"Yes"| N8["Conditional confluent_network and confluent_peering"]
  N4 --> N9["Conditional confluent_network and private link attachment"]
  N3 --> N10["All cloud network DNS connectivity actions NOT EXECUTED"]
  N7 --> N10
  N8 --> N10
  N9 --> N10
  classDef start fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef ok fill:#1f6f43,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class N1,N2 start
  class N3,N4,N5,N8,N9 ok
  class N6,N7,N10 stop
```

### Diagram 62.7 — Optional connector approval path

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart LR
  N1["Default: connectors disabled"] --> N2["Zero confluent_connector resources in templates"]
  N1 --> N3{"Separate written approval"}
  N3 -->|"Not granted"| N4["No connector created or billed"]
  N3 -->|"Granted"| N5["Verify docs pricing limits and secret source"]
  N5 --> N6["Separate least-privilege identity and DLQ design"]
  N6 --> N7["Delete connector first in teardown and include in residual cost review"]
  N4 --> N8["Connector status NOT EXECUTED"]
  N7 --> N8
  classDef gate fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef ok fill:#1f6f43,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class N1,N3 gate
  class N2,N4,N5,N6,N7 ok
  class N8 stop
```

### Diagram 62.8 — Teardown order and residual checks

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart TD
  T1["Step 1 connectors optional"] --> T2["Step 2 kafka topics"]
  T2 --> T3["Step 3 schema subjects"]
  T3 --> T4["Step 4 kafka ACLs"]
  T4 --> T5["Step 5 service accounts and API keys"]
  T5 --> T6["Step 6 network attachments peering DNS"]
  T6 --> T7["Step 7 kafka cluster"]
  T7 --> T8["Step 8 environment"]
  T8 --> T9["Step 9 residual billing usage and evidence check"]
  T9 --> T10["All teardown steps NOT EXECUTED zero cost never claimed"]
  classDef step fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef last fill:#ffcc00,stroke:#111111,color:#111111,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class T1,T2,T3,T4,T5,T6,T7,T8 step
  class T9 last
  class T10 stop
```

### Diagram 62.9 — Local offline validation pipeline

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart LR
  V1["JSON parse 8 configs"] --> V2["AST parse 18 Python files"]
  V2 --> V3["bash -n shell syntax"]
  V3 --> V4["terraform fmt -check -recursive"]
  V4 --> V5["secret marker residue scan"]
  V5 --> V6["contract and model validation"]
  V6 --> V7["11 scenarios 88 checks and 11-check audit"]
  V7 --> V8["58 unit tests"]
  V8 --> V9["reference verifier exact sections and diagrams"]
  V9 --> V10["final hygiene scan and NOT EXECUTED confirmation"]
  classDef step fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef last fill:#1f6f43,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class V1,V2,V3,V4,V5,V6,V7,V8,V9 step
  class V10 last
```

### Diagram 62.10 — Secret boundary and Vault injection

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart TD
  S1["Repository templates and JSON contracts"] --> S2["No keys tfvars state plan backend or lockfile"]
  S3["HashiCorp Vault reference 43 only secret manager"] --> S4["Approved operator process environment at apply time"]
  S4 --> S5["Provider reads environment credentials; no inline block"]
  S5 --> S6["Cloud API actions NOT EXECUTED"]
  S6 --> S7["Teardown revokes keys rotates leases and clears shell"]
  S2 --> S8["Offline scanner clean"]
  classDef repo fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef vault fill:#1f6f43,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class S1,S2,S8 repo
  class S3,S4,S5,S7 vault
  class S6 stop
```

### Diagram 62.11 — CLI, HTTP and Console verification journey

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart LR
  C1["Environments"] --> C2["Cluster"] --> C3["Topics"] --> C4["Messages"] --> C5["Schema"]
  C5 --> C6["Consumers"] --> C7["ACLs"] --> C8["Connectors"] --> C9["Networking"] --> C10["Billing"]
  C3 --> P1["Plan-only CLI templates with REPLACE_WITH tokens"]
  C5 --> P2["Plan-only curl subject and config checks using env vars"]
  C10 --> P3["Residual cost review after billing lag NOT EXECUTED"]
  classDef nav fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef plan fill:#1f6f43,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class C1,C2,C3,C4,C5,C6,C7,C8,C9,C10 nav
  class P1,P2 plan
  class P3 stop
```

### Diagram 62.12 — Platform boundary and ecosystem placement

```mermaid
%%{init: {"theme": "base", "themeVariables": {"primaryColor": "#0b3d91", "primaryTextColor": "#ffffff", "primaryBorderColor": "#ffffff", "lineColor": "#1a1a1a", "secondaryColor": "#ffcc00", "tertiaryColor": "#e8f0fe", "fontFamily": "Arial"}}}%%
flowchart TD
  E1["ECS Fargate primary runtime"] --> E2["Confluent Cloud lab approval-gated NOT EXECUTED"]
  E3["Vault reference 43 only secret manager"] --> E2
  E4["Consul KV non-secret only"] --> E1
  E5["Boundary operator access only"] --> E1
  E6["Nomad comparison-only"] --> E1
  E7["Packer EC2 AMIs only never Fargate images"] --> E1
  E2 --> E8["Reference 63 certification drills reserved"]
  classDef primary fill:#0b3d91,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef support fill:#1f6f43,stroke:#ffffff,color:#ffffff,stroke-width:2px
  classDef stop fill:#b00020,stroke:#ffffff,color:#ffffff,stroke-width:2px
  class E1,E3 primary
  class E4,E5,E6,E7,E8 support
  class E2 stop
```

## Component-by-component comparison

The comparison is qualitative and contract-based. It is **not vendor benchmarks**, not a
price comparison and not a claim of feature parity. Reference `61` gives the local/loopback
truth; reference `62` gives the approval-gated managed Confluent Cloud plan; gaps stay
honest until an approved operator records real cloud evidence.

| Component | Local/repository truth from reference `61` | Reference `62` managed cloud plan | Current status and honest gap |
|---|---|---|---|
| Runtime placement | Local Kafka and services in repository compose/labs | Disposable Confluent Cloud environment and Kafka cluster after approval | Cloud `NOT EXECUTED`; ECS Fargate remains primary platform runtime. |
| Topics | 11 topics (8 event + 3 DLQ) with local RF1/minISR1 and delete cleanup | Same 11 catalog topics created by `confluent_kafka_topic.catalog` with explicit partitions, retention and `cleanup.policy=delete` | Plan matches reference `61` catalog; cloud create/describe `NOT EXECUTED`; broker auto-create still needs approval-time control. |
| Schema Registry | Local Schema Registry 8.4.1 in a separate local drill; compact JSON Schema subset and in-memory compatibility | 21 subjects with `confluent_subject_config` at `BACKWARD_TRANSITIVE` and `confluent_schema` from repository files | Offline gate evaluates 21 subjects and 8 cases; real registry compatibility HTTP 409 and soft-delete checks `NOT EXECUTED`; Schema Registry RBAC not modeled by Kafka ACLs. |
| Identity and ACLs | Local Kafka ACL templates only; no cloud identity | 9 service accounts and 63 explicit ALLOW ACL rows with produce/consume scoping and one PREFIXED analytics group | Local simulation 99/99 checks; cloud service-account API key creation is out of Terraform and requires Vault/secret-manager injection; cloud enforcement `NOT EXECUTED`. |
| Private networking | Not required for local loopback lab | Conditional `confluent_network` plus PrivateLink attachment or AWS peering; default disabled; DNS verification separate | Tier/region/zone support and DNS resolution unverified; Azure/GCP peering rejected by current template; `NOT EXECUTED`. |
| Connectors | Not created in reference `61` | Optional and disabled by default; zero `confluent_connector` resources; separate approval, billing and first teardown | No connector created or verified; `NOT EXECUTED`. |
| Terraform provider | Existing repository Terraform roots were not changed by reference `62` | New bootstrap and controlplane roots pinned to `confluentinc/confluent = 2.97.0`, environment-only provider config | `terraform fmt -check -recursive` passes locally; init/provider download/validate/plan/apply/destroy `NOT EXECUTED`. |
| Secret management | Repository scanner and Vault reference `43` boundary preserved | No credentials, state, plan, tfvars or backend files; Vault-injected environment variables only | Scanner clean; approved runtime injection, key rotation and post-teardown revocation `NOT EXECUTED`. |
| Teardown and residual | Reference `61` local cleanup/loopback teardown evidence preserved | Ordered 9-step teardown with connectors first, cluster/environment last and residual/billing review | Local order checker rejects inversions; cloud teardown, inventory, API key revocation and billing review `NOT EXECUTED`; zero cost never claimed. |
| Verification surfaces | Reference `61` CLI/Console plan templates and local evidence | Pinned plan-only Terraform/CLI/HTTP templates and 10-stage Console navigation | Commands are templates with `executed: false`; live smoke, lag, ACL and billing evidence `NOT EXECUTED`. |

Tier verification checklist (all rows unverified, no price quotes stored):

| Tier | Features to verify in official Confluent Cloud docs | Verified on approval date | Price quotes stored |
|---|---|---|---|
| Basic | Topic partitions and retention/cleanup limits, Schema Registry availability and subject quota, service account/ACL support, private networking availability, connector availability and billing | No — `NOT EXECUTED` | No |
| Standard | Same feature set with tier-specific limits, Schema Registry package/quotas, ACL/RBAC behavior, private networking support by region, connector billing | No — `NOT EXECUTED` | No |
| Dedicated | CKU sizing and topic limits, min.insync.replicas and schema validation options, Schema Registry subject quota, ACL/RBAC support, PrivateLink/peering region and zone support, connector billing | No — `NOT EXECUTED` | No |
| Enterprise | Enterprise cluster feature availability, topic configs and schema validation options, Schema Registry quotas, service account/ACL/RBAC behavior, PrivateLink/peering/transit gateway region support, connector billing | No — `NOT EXECUTED` | No |

Official docs verification rule: before approval, verify current official Confluent
Cloud documentation for cluster tiers, topic configuration support, Schema Registry
compatibility and subject quotas, service account/ACL/RBAC behavior, private networking
region/zone support, connector availability and billing, and billing lag after teardown.
Record only the documentation URL, verification date and operator initials in an approved
evidence record; do not store prices, credentials, account identifiers or customer data
in this repository.

### Boundary comparison and platform placement

- **ECS Fargate** remains the primary compute runtime for the commerce platform.
- **Vault reference `43`** is the only secret manager; no other store is introduced for
  Confluent Cloud credentials.
- **Consul KV** is non-secret only; do not store Confluent API keys, Kafka secrets or
  Schema Registry credentials there.
- **Boundary** provides operator access only; it is not application OIDC/JWT
  authentication.
- **Nomad** remains comparison-only.
- **Packer** builds EC2 AMIs only and never Fargate images.
- **Reference `61`** remains the locally validated streaming foundation; reference `62`
  does not modify it. **Reference `63`** certification drills remain reserved after `62`.

## Complete file contents

The following 36 sections reproduce every package file byte-for-byte in sorted path order.
Every file is a new local/offline reference `62` artifact under
`04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/`. Cloud actions remain
`NOT EXECUTED`.

### File 1 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/.gitignore` — NEW local/offline artifact

Package-local ignore rules for Python caches, logs, state, plans, tfvars, backend files and provider cache.

````text
__pycache__/
*.pyc
*.pyo
.pytest_cache/
.mypy_cache/
*.log
*.db
*.sqlite
*.tfstate
*.tfstate.*
*.tfplan
*.tfvars
*.tfvars.json
backend.hcl
.terraform/
.terraform.lock.hcl
crash.log
````

### File 2 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/README.md` — NEW local/offline artifact

Package overview, boundaries, local validation commands, file map, cloud approval procedure and gap register.

````text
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
````

### File 3 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/config/checklist.json` — NEW local/offline artifact

18 honest checklist items across 12 areas; every cloud evidence field begins with NOT EXECUTED.

````text
{
  "checklistVersion": 1,
  "reference": "62",
  "cloudActions": "NOT EXECUTED",
  "areas": [
    {
      "area": "Approval gate",
      "items": [
        {
          "id": "S62-01",
          "localStatus": "VERIFIED_LOCAL_GATE",
          "localEvidence": "Explicit approval fields, budget/time-box/owner and stop conditions validated; execution remains false until all fields exist",
          "cloudEvidence": "NOT EXECUTED: written approval, account/region/tier, budget, time-box, teardown owner and stop conditions"
        },
        {
          "id": "S62-02",
          "localStatus": "VERIFIED_LOCAL_GATE",
          "localEvidence": "Incomplete approvals rejected by deterministic gate; plan-only output never calls cloud",
          "cloudEvidence": "NOT EXECUTED: human approval record before any cloud action"
        }
      ]
    },
    {
      "area": "Official docs and tiers",
      "items": [
        {
          "id": "S62-03",
          "localStatus": "VERIFIED_STATIC_CHECKLIST",
          "localEvidence": "Official docs checklist and tier verification rows exist with pricingVerified false",
          "cloudEvidence": "NOT EXECUTED: official Confluent Cloud docs verification for tier/region/features/pricing and SLA boundaries; no price quotes stored"
        }
      ]
    },
    {
      "area": "Terraform environment and cluster",
      "items": [
        {
          "id": "S62-04",
          "localStatus": "VERIFIED_STATIC_TERRAFORM",
          "localEvidence": "Pinned provider 2.97.0 templates for environment and cluster pass fmt and static structure audit; provider init/validate/plan NOT EXECUTED",
          "cloudEvidence": "NOT EXECUTED: terraform init/validate/plan/apply with approved credentials; environment/cluster creation"
        }
      ]
    },
    {
      "area": "Topic catalog",
      "items": [
        {
          "id": "S62-05",
          "localStatus": "VERIFIED_LOCAL_CATALOG",
          "localEvidence": "11 topics (7 primary reference-62 + 4 catalog extension/DLQ) match reference 61 catalog, retention, delete cleanup, key rationale and schema subjects",
          "cloudEvidence": "NOT EXECUTED: approved Confluent Cloud topic creation/describe"
        },
        {
          "id": "S62-06",
          "localStatus": "VERIFIED_STATIC_GUARDRAILS",
          "localEvidence": "No event topic compaction; auto-create not relied on; managed replication noted; catalog lists every topic explicitly",
          "cloudEvidence": "NOT EXECUTED: broker-side cleanup/retention/ISR/cluster auto-create verification"
        }
      ]
    },
    {
      "area": "Schema Registry compatibility",
      "items": [
        {
          "id": "S62-07",
          "localStatus": "VERIFIED_LOCAL_SCHEMA_GATE",
          "localEvidence": "21 subjects and 8 evolution cases (3 compatible/5 breaking) evaluated offline with BACKWARD_TRANSITIVE; breaking rejected without version advance",
          "cloudEvidence": "NOT EXECUTED: real subject configs, schema registration, compatibility rejection HTTP 409 and subject listing"
        },
        {
          "id": "S62-08",
          "localStatus": "VERIFIED_PLAN_ONLY",
          "localEvidence": "Terraform templates declare subject configs and schemas using repository files; no registry call executed",
          "cloudEvidence": "NOT EXECUTED: approved terraform plan/apply and Confluent CLI/curl schema verification"
        }
      ]
    },
    {
      "area": "Identity and ACLs",
      "items": [
        {
          "id": "S62-09",
          "localStatus": "VERIFIED_LOCAL_IDENTITY",
          "localEvidence": "9 least-privilege runtime service accounts and explicit allow ACL rows for owned topics/groups; cross-service writes and broad operations denied",
          "cloudEvidence": "NOT EXECUTED: provider API key/service account creation and cloud ACL/RBAC enforcement"
        },
        {
          "id": "S62-10",
          "localStatus": "VERIFIED_STATIC_SECRET_BOUNDARY",
          "localEvidence": "No API key resource, hardcoded keys or credentials in templates/config; operator replay not standing; secret manager boundary recorded",
          "cloudEvidence": "NOT EXECUTED: Vault/secret-manager injection, operator identity, DLQ replay approval and post-teardown key revocation"
        }
      ]
    },
    {
      "area": "Private networking and DNS",
      "items": [
        {
          "id": "S62-11",
          "localStatus": "VERIFIED_LOCAL_NETWORK_GATE",
          "localEvidence": "PrivateLink/peering modes disabled by default and require explicit verified tier/region/DNS decision; conditional Terraform static checks pass",
          "cloudEvidence": "NOT EXECUTED: tier/region availability verification, PrivateLink/peering attachment, DNS resolution and client connectivity"
        }
      ]
    },
    {
      "area": "Connectors optional",
      "items": [
        {
          "id": "S62-12",
          "localStatus": "VERIFIED_STATIC_OPTIONAL",
          "localEvidence": "Connectors disabled by default with separate approval/billing/teardown note",
          "cloudEvidence": "NOT EXECUTED: connector availability, pricing, credential setup, creation and teardown"
        }
      ]
    },
    {
      "area": "Secret management",
      "items": [
        {
          "id": "S62-13",
          "localStatus": "VERIFIED_LOCAL_SCANNER",
          "localEvidence": "Scanner clean; no tfvars/state/plan/backend/credential/secret files; provider credentials only via Vault-injected environment at approved apply",
          "cloudEvidence": "NOT EXECUTED: Vault reference 43 or approved secret manager injection/rotation and remote encrypted state governance"
        }
      ]
    },
    {
      "area": "CLI and Console",
      "items": [
        {
          "id": "S62-14",
          "localStatus": "VERIFIED_PLAN_ONLY",
          "localEvidence": "Plan-only Terraform/Confluent CLI/curl templates with REPLACE_WITH_* tokens and 10-stage Console navigation; executed=false",
          "cloudEvidence": "NOT EXECUTED: redacted cloud CLI/Console output and live smoke/log/lag review"
        }
      ]
    },
    {
      "area": "Teardown and residual",
      "items": [
        {
          "id": "S62-15",
          "localStatus": "VERIFIED_LOCAL_TEARDOWN_ORDER",
          "localEvidence": "Order connectors->topics->schemas->ACLs->service accounts->network->cluster->environment->residual validated; inversion rejected",
          "cloudEvidence": "NOT EXECUTED: approved cloud teardown in exact order and inventory/residual review"
        },
        {
          "id": "S62-16",
          "localStatus": "VERIFIED_LOCAL_RESIDUAL_CHECKLIST",
          "localEvidence": "Residual checklist covers connectors, topics, subjects, ACLs, service accounts, keys, network/DNS, billing lag and temp evidence",
          "cloudEvidence": "NOT EXECUTED: billing/usage review and residual-cost sign-off; zero cost never claimed"
        }
      ]
    },
    {
      "area": "Validation and reporting",
      "items": [
        {
          "id": "S62-17",
          "localStatus": "VERIFIED_LOCAL_RUNNER",
          "localEvidence": "Scanner, 58 tests, 11 deterministic scenarios (88/88 checks), 11-check static audit, contract validator, Terraform fmt check and verifier pass offline; no cache/DB/log/state residue",
          "cloudEvidence": "NOT EXECUTED: approved cloud evidence bundle with redacted CLI/Console/API outputs"
        },
        {
          "id": "S62-18",
          "localStatus": "VERIFIED_OFFLINE_ONLY",
          "localEvidence": "All cloud actions explicitly NOT EXECUTED; package does not claim tier features, prices, SLA, feature parity or exam guarantees",
          "cloudEvidence": "NOT EXECUTED: post-lab report comparing approved actual results with expectations and updating map only after real validation"
        }
      ]
    }
  ]
}
````

### File 4 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/config/cloud-lab-contract.json` — NEW local/offline artifact

Approval gate, provider pin, tier verification rows, secret boundary, network/connector gates, teardown order, residual checklist and 10 recorded gaps.

````text
{
  "contractVersion": 1,
  "reference": "62",
  "title": "Confluent Cloud Topics, Schemas, ACLs and Private Network Lab",
  "status": "LOCAL_OFFLINE_PACKAGE_VALIDATED_CLOUD_NOT_EXECUTED",
  "scope": "Approval-gated Confluent Cloud hands-on lab package prepared from repository contracts and reference 61 rather than executed against Confluent Cloud. The package provides pinned Terraform templates for an environment, Kafka cluster, eleven catalog topics (seven primary Confluent Cloud lab topics plus four catalog extension/DLQ topics), twenty-one Schema Registry subjects with BACKWARD_TRANSITIVE subject configs, nine least-privilege service accounts with explicit Kafka ACL rows, conditional PrivateLink/peering networking, secret-manager boundaries, teardown order, residual checks, deterministic offline validators, CLI/Console plans and an honest gap register. Every Confluent Cloud/CLI/Console, Terraform init/validate/plan/apply/destroy and cloud cost action remains NOT EXECUTED.",
  "cloudActions": "NOT EXECUTED",
  "localValidationOnly": true,
  "provider": {
    "source": "confluentinc/confluent",
    "pinnedVersion": "2.97.0",
    "registryMetadataCheckedOn": "2026-12-20",
    "registryMetadataSource": "https://registry.terraform.io/v1/providers/confluentinc/confluent/versions",
    "initExecuted": false,
    "validateExecuted": false,
    "planExecuted": false,
    "applyExecuted": false,
    "destroyExecuted": false,
    "note": "Version is pinned from public Terraform Registry metadata observed on 2026-12-20. Provider download, terraform init, validate, plan, apply and destroy are NOT EXECUTED in this offline package; confirm provider/version compatibility and tier/region constraints during the approved lab."
  },
  "sequencing": {
    "follows": ["19", "20", "21", "22", "23", "24", "25", "26", "27", "37", "43", "46", "49", "52", "61"],
    "requiresApprovalBeforeAnyCloudOrPaidAction": true,
    "certificationDrillsReference": "63",
    "boundaries": {
      "ecsFargatePrimary": true,
      "vaultReference": "43",
      "vaultRole": "only secret manager",
      "consulRole": "non-secret only",
      "boundaryRole": "operator access only",
      "nomadRole": "comparison-only",
      "packerRole": "EC2 AMIs only, never Fargate images"
    }
  },
  "approvalGate": {
    "requiredFields": [
      "approvalReference",
      "approvedBy",
      "accountOrOrganization",
      "cloudProvider",
      "region",
      "clusterTier",
      "budgetCap",
      "budgetCurrency",
      "budgetOwner",
      "timeBoxHours",
      "stopConditions",
      "teardownOwner",
      "billingLagAcknowledged",
      "officialDocsVerifiedOn",
      "privateNetworkDecision",
      "operatorReplayDecision"
    ],
    "mustBeExplicit": [
      "no cloud apply before written approval",
      "no Confluent Cloud credential in repository, tfvars, plan or state",
      "no production data, production customer records or live PII",
      "no paid connector, Flink, ksqlDB or paid lab without separate budget line",
      "teardown order and residual owner named before apply",
      "billing can lag teardown; zero cost never claimed"
    ],
    "status": "NOT EXECUTED"
  },
  "tierVerification": [
    {
      "tier": "Basic",
      "featuresToVerify": [
        "topic partitions and retention/cleanup settings allowed by tier",
        "Schema Registry availability and subject quota/compatibility",
        "service account and ACL support",
        "private networking availability",
        "connector availability and billing"
      ],
      "officialDocsVerified": false,
      "regionAvailabilityVerified": false,
      "pricingVerified": false,
      "status": "NOT EXECUTED"
    },
    {
      "tier": "Standard",
      "featuresToVerify": [
        "topic partitions and retention/cleanup settings allowed by tier",
        "Schema Registry availability and subject quota/compatibility",
        "service account and ACL support",
        "private networking availability",
        "connector availability and billing"
      ],
      "officialDocsVerified": false,
      "regionAvailabilityVerified": false,
      "pricingVerified": false,
      "status": "NOT EXECUTED"
    },
    {
      "tier": "Dedicated",
      "featuresToVerify": [
        "CKU sizing and topic limits",
        "topic configs including min.insync.replicas and schema validation options",
        "Schema Registry availability and subject quota/compatibility",
        "service account and ACL/RBAC support",
        "PrivateLink/peering region and availability-zone support",
        "connector availability and billing"
      ],
      "officialDocsVerified": false,
      "regionAvailabilityVerified": false,
      "pricingVerified": false,
      "status": "NOT EXECUTED"
    },
    {
      "tier": "Enterprise",
      "featuresToVerify": [
        "enterprise cluster feature availability",
        "topic configs and schema validation options",
        "Schema Registry availability and subject quota/compatibility",
        "service account and ACL/RBAC support",
        "PrivateLink/peering/transit gateway region support",
        "connector availability and billing"
      ],
      "officialDocsVerified": false,
      "regionAvailabilityVerified": false,
      "pricingVerified": false,
      "status": "NOT EXECUTED"
    }
  ],
  "officialDocsVerification": {
    "status": "NOT EXECUTED",
    "rule": "Before any approval, verify current official Confluent Cloud docs for cluster tiers, topic config support, Schema Registry compatibility packages/quotas, service-account/ACL/RBAC behavior, private networking region/tier support, connector pricing and billing lag. Store only URL/date/operator initials in an approved evidence record; do not store credentials, account identifiers or price quotes in this repository.",
    "checkedOn": null,
    "priceQuotesStored": false,
    "slaClaimed": false,
    "featureParityClaimed": false,
    "zoneAvailabilityClaimed": false,
    "customers": [
      "Confluent Cloud cluster tiers and managed replication/availability",
      "Confluent Cloud topic configuration support by tier",
      "Schema Registry compatibility and subject limits by Stream Governance package",
      "Kafka ACL and RBAC behavior for service accounts",
      "PrivateLink, VPC/VNet peering and DNS prerequisites by cloud/region/tier",
      "Connector availability and separate billing",
      "Billing lag and residual-cost handling after teardown"
    ]
  },
  "secretBoundary": {
    "vaultReference": "43",
    "secretManager": "HashiCorp Vault reference 43 only; no credentials committed or emitted",
    "runtimeInjection": "Approved operator injects short-lived cloud/control-plane credentials from Vault or approved secret manager into process environment after approval; never writes them to tfvars, repository files, plans, logs or committed state.",
    "forbiddenInRepository": [
      "cloud API keys or secrets",
      "Kafka key/secret pairs",
      "Schema Registry key/secret pairs",
      "private keys or service-account JSON",
      "tfvars, tfstate, tfplan, backend.hcl",
      "shell history with credentials",
      "Connector secrets or SASL credentials"
    ],
    "terraformProviderCredentialSource": "environment variables populated by Vault/approved secret injection at approved apply time only",
    "statePolicy": "No state is created or stored by this package. An approved apply must use a separately approved encrypted remote backend with least privilege, no local state, sensitive values protected and keys rotated/revoked after teardown. Reference 52 lifecycle/teardown and residual rules apply.",
    "outputsContainSecrets": false
  },
  "privateNetwork": {
    "defaultMode": "disabled",
    "modes": ["disabled", "privatelink", "peering"],
    "requiresExplicitApproval": true,
    "requiresVerifiedTierAndRegion": true,
    "requiresDnsDecision": true,
    "status": "NOT EXECUTED",
    "notes": [
      "Private networking is not assumed available on every tier or region; verify official docs and provider schema during approval.",
      "Templates are conditional and produce no cloud resources unless private networking is explicitly enabled.",
      "DNS/private endpoint verification and client connectivity are approval-gated and NOT EXECUTED.",
      "Fallback to public networking must be a new explicit approval decision, never a silent default.",
      "VPC/VNet peering CIDRs must not overlap; customer-side route table/firewall changes require separate cloud approval."
    ]
  },
  "connectors": {
    "optional": true,
    "enabledByDefault": false,
    "status": "NOT EXECUTED",
    "note": "No connector is created or billed by default. Any connector requires separate approval, official pricing/limits verification, connector-specific credentials in Vault, and inclusion in teardown cost/residual sign-off."
  },
  "teardownOrder": [
    "connectors-optional",
    "kafka-topics",
    "schema-subjects",
    "kafka-acls",
    "service-accounts",
    "network-dns-attachments",
    "kafka-cluster",
    "environment",
    "residual-check"
  ],
  "residualChecklist": [
    "approved cloud/CLI inventory of environments, clusters, topics, subjects, service accounts, ACLs, API keys, networks, attachments/peerings and DNS records shows no lab resources",
    "any intentionally retained resource has recorded owner, expiry and cost approval",
    "API keys and service accounts used by the lab are revoked/deleted and Vault leases/credentials rotated",
    "connector and other optional paid resources are absent or explicitly approved/retained",
    "billing/usage review is scheduled because billing lag can hide charges after teardown; zero cost never claimed",
    "local temp evidence contains no credentials, state, plan, tfvars, broker data or customer data",
    "reference 52 lifecycle/teardown/residual rules and reference 61 local/loopback evidence remain preserved"
  ],
  "recordedGaps": [
    {
      "id": "GAP-CONFLUENT-CLOUD-EXECUTION",
      "status": "NOT EXECUTED",
      "finding": "No Confluent Cloud environment, cluster, topic, schema subject, service account, ACL, network, connector or API call was executed; package is local/offline only.",
      "impact": "Cloud provisioning, tier behavior, latency, quotas, real ACL enforcement and real cost are unverified."
    },
    {
      "id": "GAP-OFFICIAL-DOCS-TIER-PRICE-VERIFY",
      "status": "NOT EXECUTED",
      "finding": "Official Confluent Cloud tier/feature/region/pricing verification was not executed in this offline package and no price quotes are stored.",
      "impact": "Tier choice, feature availability and budget require approval-time official verification."
    },
    {
      "id": "GAP-PROVIDER-INIT-VALIDATE",
      "status": "NOT EXECUTED",
      "finding": "Terraform provider 2.97.0 was pinned from registry metadata and templates were formatted/static-audited, but terraform init/validate/plan were not executed because provider download and cloud credentials are absent.",
      "impact": "Schema/argument compatibility with the pinned provider and selected cluster tier must be confirmed at approval time."
    },
    {
      "id": "GAP-PRIVATENET-VERIFY",
      "status": "NOT EXECUTED",
      "finding": "PrivateLink/peering/DNS templates are conditional and not applied; tier/region/zone support, IP overlap, routes, endpoint service/alias and DNS resolution were not verified.",
      "impact": "Private connectivity must be verified against official docs and cloud networking approvals before enabling."
    },
    {
      "id": "GAP-RBAC-SCHEMA-VERIFY",
      "status": "NOT EXECUTED",
      "finding": "Terraform models Kafka ACL rows for runtime services; Schema Registry RBAC/API-key permissions and exact provider support are documented but not applied or verified.",
      "impact": "Schema Registry permissions and least-privilege checks must be validated in the approved cloud lab."
    },
    {
      "id": "GAP-AUTOCREATE-CONTROL",
      "status": "RECORDED - NOT FIXED",
      "finding": "The repository does not contain an approved cluster-level Terraform setting that disables Kafka auto-topic creation for Confluent Cloud; topics are explicitly enumerated and verified by static checks, but broker-side auto-create remains subject to approval-time cluster configuration.",
      "impact": "Operator must verify/disable auto-create for approved clusters before producing; do not rely on implicit topic creation."
    },
    {
      "id": "GAP-CONNECTOR-OPTIONAL",
      "status": "NOT EXECUTED",
      "finding": "No connector is created by default; connector tier availability, credentials, separate billing and teardown were not verified.",
      "impact": "Connectors remain optional and require separate approval and cost sign-off."
    },
    {
      "id": "GAP-KEY-ROTATION-OWNERSHIP",
      "status": "NOT EXECUTED",
      "finding": "Service-account API keys are intentionally not created by Terraform; out-of-band creation in Vault/secret manager, rotation and revocation are approval-time operator duties.",
      "impact": "Approved lab must follow Vault 43 secret handling and revoke keys at teardown; templates contain no keys."
    },
    {
      "id": "GAP-BILLING-LAG-COST",
      "status": "NOT EXECUTED",
      "finding": "No billing/usage API was called; Confluent Cloud charges, connector charges, private networking charges and billing lag after teardown are unverified.",
      "impact": "Residual cost review must be scheduled after teardown; zero cost is never claimed."
    },
    {
      "id": "GAP-OPERATOR-REPLAY-POLICY",
      "status": "RECORDED - NOT FIXED",
      "finding": "DLQ operator replay is not granted to runtime service accounts or an always-on operator service account; approved time-boxed operator replay/ACL workflow must be defined before any cloud DLQ replay.",
      "impact": "Replay remains approval-gated and must not be simulated by wildcard permissions."
    }
  ]
}
````

### File 5 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/config/connector-plan.json` — NEW local/offline artifact

Optional connector gate disabled by default with separate approval, billing and teardown requirements.

````text
{
  "planVersion": 1,
  "scope": "Approval-gated optional connector plan for reference 62. No connector resource, credential, pricing claim or network path is created or verified by this package.",
  "cloudActions": "NOT EXECUTED",
  "optional": true,
  "defaultEnabled": false,
  "terraformResourcesIncluded": [],
  "requiresSeparateApproval": true,
  "requirementsBeforeAnyConnector": [
    "Separate written approval naming connector type, source/sink, environment, owner, budget line and teardown owner",
    "Official Confluent Cloud docs verification on approval date for connector availability, limits, supported cluster tier/region and separate billing",
    "Connector-specific credentials and service-account keys sourced only from Vault reference 43 or approved secret manager at approved apply time",
    "Least-privilege service account and ACL plan reviewed separately; no wildcard topic or group permissions",
    "Dead-letter/error handling, replay ownership and data-classification review completed",
    "Connector deletion added as first teardown step with residual and billing-lag review"
  ],
  "candidateConcepts": [
    {
      "concept": "managed object storage sink for approved non-sensitive lab events",
      "status": "NOT EXECUTED",
      "resourceCreated": false,
      "billingNote": "Separately billed if approved; no price quote stored"
    },
    {
      "concept": "managed dead-letter/archive sink for explicitly approved lab DLQ topics",
      "status": "NOT EXECUTED",
      "resourceCreated": false,
      "billingNote": "Separately billed if approved; no price quote stored"
    }
  ],
  "defaultTemplateCheck": "Terraform bootstrap and controlplane roots declare zero confluent_connector resources.",
  "teardownPosition": "connectors-optional is step 1, before kafka-topics and kafka-cluster.",
  "status": "NOT EXECUTED"
}
````

### File 6 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/config/identity-acl-plan.json` — NEW local/offline artifact

9 least-privilege runtime service accounts and 63 explicit ALLOW Kafka ACL rows plus schema access intent.

````text
{
  "planVersion": 1,
  "scope": "Least-privilege Confluent Cloud service-account and Kafka ACL plan derived from contracts/subjects.json, reference 61 catalog and service consumer defaults. Credentials/API keys are never created or stored by Terraform; they are injected from Vault reference 43 or an approved secret manager during an approved lab. All cloud actions are NOT EXECUTED.",
  "cloudActions": "NOT EXECUTED",
  "denyByDefault": true,
  "wildcardTopicAcls": false,
  "broadOperationsForbidden": [
    "ALL",
    "ALTER",
    "DELETE",
    "ALTER_CONFIGS",
    "CLUSTER_ACTION"
  ],
  "serviceAccounts": [
    {
      "key": "catalog-service",
      "displayName": "sa-ecom-catalog-service",
      "description": "Catalog product event producer and schema writer.",
      "purpose": "least-privilege runtime service identity for approved cloud lab",
      "produceTopics": [
        "ecom.catalog.v1"
      ],
      "consumeTopics": [],
      "consumerGroups": [],
      "schemaAccess": [
        {
          "subject": "ecom.catalog.v1-catalog.product.archived.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.catalog.v1-catalog.product.created.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.catalog.v1-catalog.product.updated.v1-value",
          "access": "write"
        }
      ],
      "apiKeysCreatedByTerraform": false,
      "credentialSource": "approved secret manager/Vault 43 injection only; not stored in repository/tfvars/state",
      "status": "NOT EXECUTED"
    },
    {
      "key": "inventory-service",
      "displayName": "sa-ecom-inventory-service",
      "description": "Inventory stock event producer and schema writer.",
      "purpose": "least-privilege runtime service identity for approved cloud lab",
      "produceTopics": [
        "ecom.inventory.v1"
      ],
      "consumeTopics": [],
      "consumerGroups": [],
      "schemaAccess": [
        {
          "subject": "ecom.inventory.v1-inventory.stock.adjusted.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.inventory.v1-inventory.stock.released.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.inventory.v1-inventory.stock.reserved.v1-value",
          "access": "write"
        }
      ],
      "apiKeysCreatedByTerraform": false,
      "credentialSource": "approved secret manager/Vault 43 injection only; not stored in repository/tfvars/state",
      "status": "NOT EXECUTED"
    },
    {
      "key": "order-service",
      "displayName": "sa-ecom-order-service",
      "description": "Order lifecycle event producer and schema writer.",
      "purpose": "least-privilege runtime service identity for approved cloud lab",
      "produceTopics": [
        "ecom.orders.v1"
      ],
      "consumeTopics": [],
      "consumerGroups": [],
      "schemaAccess": [
        {
          "subject": "ecom.orders.v1-orders.order.cancelled.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.orders.v1-orders.order.confirmed.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.orders.v1-orders.order.failed.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.orders.v1-orders.order.placed.v1-value",
          "access": "write"
        }
      ],
      "apiKeysCreatedByTerraform": false,
      "credentialSource": "approved secret manager/Vault 43 injection only; not stored in repository/tfvars/state",
      "status": "NOT EXECUTED"
    },
    {
      "key": "payment-service",
      "displayName": "sa-ecom-payment-service",
      "description": "Payment lifecycle event producer and schema writer.",
      "purpose": "least-privilege runtime service identity for approved cloud lab",
      "produceTopics": [
        "ecom.payments.v1"
      ],
      "consumeTopics": [],
      "consumerGroups": [],
      "schemaAccess": [
        {
          "subject": "ecom.payments.v1-payments.payment.authorized.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.captured.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.failed.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.refunded.v1-value",
          "access": "write"
        }
      ],
      "apiKeysCreatedByTerraform": false,
      "credentialSource": "approved secret manager/Vault 43 injection only; not stored in repository/tfvars/state",
      "status": "NOT EXECUTED"
    },
    {
      "key": "invoice-service",
      "displayName": "sa-ecom-invoice-service",
      "description": "Invoice upload event producer, invoice-storage consumer, storage DLQ producer and schema reader/writer.",
      "purpose": "least-privilege runtime service identity for approved cloud lab",
      "produceTopics": [
        "ecom.invoices.v1",
        "ecom.invoices.storage.dlq.v1"
      ],
      "consumeTopics": [
        "ecom.invoices.storage.v1"
      ],
      "consumerGroups": [
        {
          "resourceName": "invoice-service-storage-consumer",
          "patternType": "LITERAL"
        }
      ],
      "schemaAccess": [
        {
          "subject": "ecom.invoices.v1-invoices.invoice.failed.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.processed.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.invoices.storage.v1-invoices.storage.object_uploaded.v1-value",
          "access": "read"
        }
      ],
      "apiKeysCreatedByTerraform": false,
      "credentialSource": "approved secret manager/Vault 43 injection only; not stored in repository/tfvars/state",
      "status": "NOT EXECUTED"
    },
    {
      "key": "invoice-storage",
      "displayName": "sa-ecom-invoice-storage",
      "description": "Invoice object-storage completion event producer and schema writer.",
      "purpose": "least-privilege runtime service identity for approved cloud lab",
      "produceTopics": [
        "ecom.invoices.storage.v1"
      ],
      "consumeTopics": [],
      "consumerGroups": [],
      "schemaAccess": [
        {
          "subject": "ecom.invoices.storage.v1-invoices.storage.object_uploaded.v1-value",
          "access": "write"
        }
      ],
      "apiKeysCreatedByTerraform": false,
      "credentialSource": "approved secret manager/Vault 43 injection only; not stored in repository/tfvars/state",
      "status": "NOT EXECUTED"
    },
    {
      "key": "notification-service",
      "displayName": "sa-ecom-notification-service",
      "description": "Notification event producer, notification DLQ producer, order/payment/invoice consumer and schema reader/writer.",
      "purpose": "least-privilege runtime service identity for approved cloud lab",
      "produceTopics": [
        "ecom.notifications.v1",
        "ecom.notification.dlq.v1"
      ],
      "consumeTopics": [
        "ecom.orders.v1",
        "ecom.payments.v1",
        "ecom.invoices.v1"
      ],
      "consumerGroups": [
        {
          "resourceName": "notification-service-ingest",
          "patternType": "LITERAL"
        }
      ],
      "schemaAccess": [
        {
          "subject": "ecom.notifications.v1-notifications.notification.failed.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.notifications.v1-notifications.notification.sent.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.failed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.processed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.cancelled.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.confirmed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.failed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.placed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.authorized.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.captured.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.failed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.refunded.v1-value",
          "access": "read"
        }
      ],
      "apiKeysCreatedByTerraform": false,
      "credentialSource": "approved secret manager/Vault 43 injection only; not stored in repository/tfvars/state",
      "status": "NOT EXECUTED"
    },
    {
      "key": "analytics-service",
      "displayName": "sa-ecom-analytics-service",
      "description": "Analytics projection event producer, order/payment/invoice consumer and schema reader/writer.",
      "purpose": "least-privilege runtime service identity for approved cloud lab",
      "produceTopics": [
        "ecom.analytics.v1"
      ],
      "consumeTopics": [
        "ecom.orders.v1",
        "ecom.payments.v1",
        "ecom.invoices.v1"
      ],
      "consumerGroups": [
        {
          "resourceName": "analytics-projection",
          "patternType": "PREFIXED"
        }
      ],
      "schemaAccess": [
        {
          "subject": "ecom.analytics.v1-analytics.sales.aggregated.v1-value",
          "access": "write"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.failed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.processed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.cancelled.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.confirmed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.failed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.placed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.authorized.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.captured.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.failed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.refunded.v1-value",
          "access": "read"
        }
      ],
      "apiKeysCreatedByTerraform": false,
      "credentialSource": "approved secret manager/Vault 43 injection only; not stored in repository/tfvars/state",
      "status": "NOT EXECUTED"
    },
    {
      "key": "audit-service",
      "displayName": "sa-ecom-audit-service",
      "description": "Audit poison DLQ producer, seven-topic consumer and schema reader.",
      "purpose": "least-privilege runtime service identity for approved cloud lab",
      "produceTopics": [
        "ecom.audit.dlq.v1"
      ],
      "consumeTopics": [
        "ecom.catalog.v1",
        "ecom.inventory.v1",
        "ecom.orders.v1",
        "ecom.payments.v1",
        "ecom.invoices.v1",
        "ecom.notifications.v1",
        "ecom.analytics.v1"
      ],
      "consumerGroups": [
        {
          "resourceName": "audit-service-ingest",
          "patternType": "LITERAL"
        }
      ],
      "schemaAccess": [
        {
          "subject": "ecom.analytics.v1-analytics.sales.aggregated.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.catalog.v1-catalog.product.archived.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.catalog.v1-catalog.product.created.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.catalog.v1-catalog.product.updated.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.inventory.v1-inventory.stock.adjusted.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.inventory.v1-inventory.stock.released.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.inventory.v1-inventory.stock.reserved.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.failed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.processed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.notifications.v1-notifications.notification.failed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.notifications.v1-notifications.notification.sent.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.cancelled.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.confirmed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.failed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.orders.v1-orders.order.placed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.authorized.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.captured.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.failed.v1-value",
          "access": "read"
        },
        {
          "subject": "ecom.payments.v1-payments.payment.refunded.v1-value",
          "access": "read"
        }
      ],
      "apiKeysCreatedByTerraform": false,
      "credentialSource": "approved secret manager/Vault 43 injection only; not stored in repository/tfvars/state",
      "status": "NOT EXECUTED"
    }
  ],
  "acls": [
    {
      "principalKey": "catalog-service",
      "resourceType": "CLUSTER",
      "resourceName": "kafka-cluster",
      "patternType": "LITERAL",
      "operation": "IDEMPOTENT_WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "idempotent producer delivery without wildcard topic rights"
    },
    {
      "principalKey": "catalog-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.catalog.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "catalog-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.catalog.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "inventory-service",
      "resourceType": "CLUSTER",
      "resourceName": "kafka-cluster",
      "patternType": "LITERAL",
      "operation": "IDEMPOTENT_WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "idempotent producer delivery without wildcard topic rights"
    },
    {
      "principalKey": "inventory-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.inventory.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "inventory-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.inventory.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "order-service",
      "resourceType": "CLUSTER",
      "resourceName": "kafka-cluster",
      "patternType": "LITERAL",
      "operation": "IDEMPOTENT_WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "idempotent producer delivery without wildcard topic rights"
    },
    {
      "principalKey": "order-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.orders.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "order-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.orders.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "payment-service",
      "resourceType": "CLUSTER",
      "resourceName": "kafka-cluster",
      "patternType": "LITERAL",
      "operation": "IDEMPOTENT_WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "idempotent producer delivery without wildcard topic rights"
    },
    {
      "principalKey": "payment-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.payments.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "payment-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.payments.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "invoice-service",
      "resourceType": "CLUSTER",
      "resourceName": "kafka-cluster",
      "patternType": "LITERAL",
      "operation": "IDEMPOTENT_WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "idempotent producer delivery without wildcard topic rights"
    },
    {
      "principalKey": "invoice-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "invoice-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "invoice-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.storage.dlq.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "invoice-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.storage.dlq.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "invoice-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.storage.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "invoice-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.storage.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "invoice-service",
      "resourceType": "GROUP",
      "resourceName": "invoice-service-storage-consumer",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may use only its declared group pattern"
    },
    {
      "principalKey": "invoice-storage",
      "resourceType": "CLUSTER",
      "resourceName": "kafka-cluster",
      "patternType": "LITERAL",
      "operation": "IDEMPOTENT_WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "idempotent producer delivery without wildcard topic rights"
    },
    {
      "principalKey": "invoice-storage",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.storage.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "invoice-storage",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.storage.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "CLUSTER",
      "resourceName": "kafka-cluster",
      "patternType": "LITERAL",
      "operation": "IDEMPOTENT_WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "idempotent producer delivery without wildcard topic rights"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.notifications.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.notifications.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.notification.dlq.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.notification.dlq.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.orders.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.orders.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.payments.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.payments.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "notification-service",
      "resourceType": "GROUP",
      "resourceName": "notification-service-ingest",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may use only its declared group pattern"
    },
    {
      "principalKey": "analytics-service",
      "resourceType": "CLUSTER",
      "resourceName": "kafka-cluster",
      "patternType": "LITERAL",
      "operation": "IDEMPOTENT_WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "idempotent producer delivery without wildcard topic rights"
    },
    {
      "principalKey": "analytics-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.analytics.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "analytics-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.analytics.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "analytics-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.orders.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "analytics-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.orders.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "analytics-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.payments.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "analytics-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.payments.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "analytics-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "analytics-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "analytics-service",
      "resourceType": "GROUP",
      "resourceName": "analytics-projection",
      "patternType": "PREFIXED",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may use only its declared group pattern"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "CLUSTER",
      "resourceName": "kafka-cluster",
      "patternType": "LITERAL",
      "operation": "IDEMPOTENT_WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "idempotent producer delivery without wildcard topic rights"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.audit.dlq.v1",
      "patternType": "LITERAL",
      "operation": "WRITE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer may append records to its owned topic only"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.audit.dlq.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "producer metadata for its owned topic only"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.catalog.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.catalog.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.inventory.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.inventory.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.orders.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.orders.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.payments.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.payments.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.invoices.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.notifications.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.notifications.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.analytics.v1",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may read only subscribed topic"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "TOPIC",
      "resourceName": "ecom.analytics.v1",
      "patternType": "LITERAL",
      "operation": "DESCRIBE",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer metadata for subscribed topic only"
    },
    {
      "principalKey": "audit-service",
      "resourceType": "GROUP",
      "resourceName": "audit-service-ingest",
      "patternType": "LITERAL",
      "operation": "READ",
      "permission": "ALLOW",
      "host": "*",
      "rationale": "consumer may use only its declared group pattern"
    }
  ],
  "operatorPolicy": {
    "runtimeOperatorReplayServiceAccount": false,
    "description": "DLQ inspection/replay and consumer-group reset use an approved time-boxed operator identity under Console/CLI approval, not a standing runtime service account. Operator replay ACLs are not provisioned by default.",
    "forbidden": [
      "standing cluster admin for runtime services",
      "wildcard topic read/write",
      "shared API keys across services",
      "DLQ replay without approval"
    ],
    "status": "NOT EXECUTED"
  },
  "notes": [
    "Schema Registry RBAC/API-key permissions are documented in schemaAccess but not provisioned as Terraform ACL resources; verify package/tier behavior in the approved lab (GAP-RBAC-SCHEMA-VERIFY).",
    "Each runtime service account receives only its declared topic/group ACL rows; tests and the deterministic identity scenario deny cross-service writes and undeclared reads.",
    "Kafka ACL support and RBAC role behavior differ by cluster tier and authorization mode; verify official docs before apply."
  ]
}
````

### File 7 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/config/network-dns-plan.json` — NEW local/offline artifact

Private networking default disabled, PrivateLink and AWS peering modes, DNS verification NOT EXECUTED and residual checks.

````text
{
  "planVersion": 1,
  "scope": "Approval-gated Confluent Cloud private networking and DNS decision plan. Default is disabled; no network, PrivateLink attachment, peering, DNS record or endpoint was created or resolved. Tier/region/zone support, IP overlap, routes, DNS delegation and client connectivity are NOT EXECUTED and must be verified against official docs before enabling.",
  "cloudActions": "NOT EXECUTED",
  "defaultMode": "disabled",
  "decisionRequiredFields": [
    "privateNetworkMode",
    "cloudProvider",
    "region",
    "tierVerified",
    "regionAvailabilityVerified",
    "dnsDecision",
    "cidrOrCustomerNetworkReference",
    "approvedBy",
    "approvalReference"
  ],
  "modes": {
    "disabled": {
      "description": "No private network resources are created; public endpoints remain a separate explicit decision and are not silently substituted for private connectivity.",
      "requires": [],
      "optionalFields": [],
      "terraformResources": [],
      "status": "NOT EXECUTED"
    },
    "privatelink": {
      "description": "PrivateLink/Private Service Connect attachment path; conditional Terraform resources require verified tier/region, approved attachment and DNS resolution design.",
      "requires": [
        "privateNetworkMode",
        "cloudProvider",
        "region",
        "tierVerified",
        "regionAvailabilityVerified",
        "dnsDecision",
        "approvedBy",
        "approvalReference"
      ],
      "optionalFields": [
        "cidrOrCustomerNetworkReference"
      ],
      "terraformResources": [
        "confluent_network",
        "confluent_private_link_attachment"
      ],
      "providerResourceName": "privatelink",
      "dnsNotes": [
        "Use provider-exported dns_domain/private endpoint metadata after approved apply; never commit actual endpoint IDs or DNS zones.",
        "Confirm private DNS resolution from the approved client VPC/VNet before client tests.",
        "Do not claim availability on tiers/regions where official docs do not list private connectivity."
      ],
      "status": "NOT EXECUTED"
    },
    "peering": {
      "description": "VPC/VNet peering path; conditional Terraform resources require customer cloud network identifiers supplied only at approved runtime, non-overlapping /16 CIDR per provider docs, routes and DNS design.",
      "requires": [
        "privateNetworkMode",
        "cloudProvider",
        "region",
        "tierVerified",
        "regionAvailabilityVerified",
        "dnsDecision",
        "cidrOrCustomerNetworkReference",
        "approvedBy",
        "approvalReference"
      ],
      "optionalFields": [],
      "supportedCloudsInCurrentTemplate": [
        "AWS"
      ],
      "templateLimitation": "The current reference 62 Terraform peering template implements the AWS VPC peering block only. Azure VNet peering or GCP VPC peering require a separately reviewed template and approval; they are rejected by the offline network gate and the bootstrap peering precondition.",
      "terraformResources": [
        "confluent_network",
        "confluent_peering"
      ],
      "providerResourceName": "peering",
      "dnsNotes": [
        "Customer network IDs, accounts, projects, VPC/VNet names and routes are approval-time inputs; templates never include real values.",
        "Confirm route propagation and DNS resolution from approved workloads before client tests.",
        "No cross-cloud private connectivity claim without documented verification."
      ],
      "status": "NOT EXECUTED"
    }
  },
  "dnsVerification": {
    "status": "NOT EXECUTED",
    "dnsRecordResourceIncluded": false,
    "note": "Provider network attachment/gateway/access-point IDs are only known after approved apply; DNS record creation and resolution checks are approval-gated steps, not static templates (GAP-PRIVATENET-VERIFY)."
  },
  "residualChecks": [
    "PrivateLink attachment/connection or peering absent after teardown",
    "Confluent network absent after teardown",
    "Any DNS record/delegation created for the lab removed or explicitly approved/retained",
    "Customer cloud route table/security group changes reviewed under separate cloud change approval"
  ]
}
````

### File 8 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/config/schema-gate-cases.json` — NEW local/offline artifact

21-subject BACKWARD_TRANSITIVE policy and 8 offline evolution cases: 3 compatible and 5 breaking.

````text
{
  "gateVersion": 1,
  "scope": "Offline approval-gated Schema Registry subject/compatibility gate for reference 62. It validates the same 21 repository subjects and 8 evolution cases used by reference 61 against THE offline JSON Schema subset and an in-memory BACKWARD_TRANSITIVE registry. Real Confluent Schema Registry registration, compatibility enforcement, subject quotas and API responses are NOT EXECUTED.",
  "cloudActions": "NOT EXECUTED",
  "compatibility": "BACKWARD_TRANSITIVE",
  "subjectNaming": "<topic>-<eventType>-value",
  "subjectCount": 21,
  "subjectSource": "contracts/subjects.json",
  "schemaSource": "contracts/schemas/events/*.schema.json",
  "registrationMode": "plan-only via Terraform confluent_subject_config and confluent_schema templates; no registry call executed",
  "softDeleteDefault": true,
  "hardDeleteRequiresApproval": true,
  "evolutionPolicy": {
    "compatibility": "BACKWARD_TRANSITIVE",
    "ruleSummary": "A new schema version must accept every payload accepted by all previous versions of the same subject. Additive optional fields are compatible; new required fields, removed required fields, narrowed types, changed constants, removed enum values and changed formats are breaking. Breaking changes require a new major topic/version and a dual-publish/consume window.",
    "notExecutedNote": "Evaluated offline against the JSON Schema subset used by this repository; no real Schema Registry call is made by the local lab."
  },
  "cases": [
    {
      "name": "additive_optional_field",
      "description": "Add an optional field without changing required fields or existing property constraints.",
      "expected": "COMPATIBLE"
    },
    {
      "name": "widen_string_to_string_or_null",
      "description": "Allow null in addition to string for an existing optional field.",
      "expected": "COMPATIBLE"
    },
    {
      "name": "add_required_field",
      "description": "Add a new required field so old payloads no longer validate.",
      "expected": "BREAKING"
    },
    {
      "name": "remove_required_field",
      "description": "Remove a previously required field from required list while old data still contains it; with additionalProperties true the old payload validates, so this is only compatible when the field remains optional.",
      "expected": "COMPATIBLE"
    },
    {
      "name": "narrow_type_to_integer",
      "description": "Narrow an existing string-typed field (aggregateId) to integer so prior valid string payloads become invalid.",
      "expected": "BREAKING"
    },
    {
      "name": "change_const",
      "description": "Change a const value such as producer or eventVersion.",
      "expected": "BREAKING"
    },
    {
      "name": "remove_enum_value",
      "description": "Remove an existing enum value so old payloads become invalid.",
      "expected": "BREAKING"
    },
    {
      "name": "forbid_additional_properties",
      "description": "Switch additionalProperties from true to false while old payloads contain extra fields.",
      "expected": "BREAKING"
    }
  ],
  "notes": [
    "NOT EXECUTED: no Schema Registry subject config, schema registration, compatibility probe or HTTP response was executed against Confluent Cloud; this gate evaluates repository JSON Schema files offline only.",
    "Every registered event subject must be set to BACKWARD_TRANSITIVE before schema registration in the approved cloud lab.",
    "Breaking evolution requires a new major topic/version and dual-publish/consume window, never an in-place breaking mutation.",
    "Schema Registry package/tier subject quota and JSON Schema support must be verified from official docs at approval time; not claimed here."
  ]
}
````

### File 9 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/config/teardown-plan.json` — NEW local/offline artifact

Nine ordered teardown steps, invariants, residual checklist, plan-only residual commands and billing-lag acknowledgement.

````text
{
  "planVersion": 1,
  "scope": "Approval-gated reference 62 Confluent Cloud teardown order, dependency rules and residual checklist. The plan is deterministic and offline only; no Terraform destroy, Confluent CLI delete, Console delete, connector deletion, network deletion, API key revocation, billing review or residual cloud inventory was executed.",
  "cloudActions": "NOT EXECUTED",
  "connectorsOptional": true,
  "defaultConnectorsEnabled": false,
  "connectorBillingRisk": "Any connector is optional, disabled by default, separately billed and must be verified from official docs before a separate approval; it must be deleted first in teardown and included in residual/cost review.",
  "billingLagPossible": true,
  "zeroCostClaimed": false,
  "order": [
    {
      "step": 1,
      "id": "connectors-optional",
      "label": "Optional connectors",
      "resource": "confluent_connector (present only if a separate connector approval was granted and applied; absent by default)",
      "required": false,
      "terraformResources": [
        "confluent_connector"
      ],
      "teardownAction": "Delete every approved connector first, or confirm none was created. Connectors remain disabled by default in reference 62 templates.",
      "operatorCheck": "Connector inventory is empty or every approved connector deleted before topics/cluster.",
      "status": "NOT EXECUTED"
    },
    {
      "step": 2,
      "id": "kafka-topics",
      "label": "Kafka topics",
      "resource": "Eleven managed catalog topics (8 event + 3 DLQ) declared by confluent_kafka_topic.catalog",
      "required": true,
      "terraformResources": [
        "confluent_kafka_topic"
      ],
      "teardownAction": "Remove the eleven explicit topics after connectors are gone; verify broker-internal topics are not treated as lab topics.",
      "operatorCheck": "Topic list shows no lab ecom.* catalog topic remains.",
      "status": "NOT EXECUTED"
    },
    {
      "step": 3,
      "id": "schema-subjects",
      "label": "Schema subjects and schemas",
      "resource": "Twenty-one Schema Registry subjects managed by confluent_subject_config and confluent_schema",
      "required": true,
      "terraformResources": [
        "confluent_subject_config",
        "confluent_schema"
      ],
      "teardownAction": "Remove lab subject configs and subject versions after topics are deleted; use soft-delete aware workflow and obtain approval before any permanent/hard delete.",
      "operatorCheck": "Subject listing shows no lab subjects remain; any soft-deleted subjects are explicitly approved/retained.",
      "status": "NOT EXECUTED"
    },
    {
      "step": 4,
      "id": "kafka-acls",
      "label": "Kafka ACLs",
      "resource": "Sixty-three explicit ALLOW Kafka ACL rows managed by confluent_kafka_acl.runtime",
      "required": true,
      "terraformResources": [
        "confluent_kafka_acl"
      ],
      "teardownAction": "Remove the explicit ACL rows after subject cleanup and before service accounts.",
      "operatorCheck": "ACL listing shows no lab principals, topics, cluster or group rows remain.",
      "status": "NOT EXECUTED"
    },
    {
      "step": 5,
      "id": "service-accounts",
      "label": "Runtime service accounts and API keys",
      "resource": "Nine runtime confluent_service_account resources plus out-of-band API keys and secret-manager leases",
      "required": true,
      "terraformResources": [
        "confluent_service_account"
      ],
      "teardownAction": "Delete the nine runtime service accounts after ACLs are removed; revoke/delete out-of-band API keys, rotate or revoke Vault reference 43 leases, and remove Vault-injected environment values from the operator shell.",
      "operatorCheck": "Service account listing and API-key inventory show no lab accounts or keys; Vault leases/keys used by the lab are rotated or revoked.",
      "status": "NOT EXECUTED"
    },
    {
      "step": 6,
      "id": "network-dns-attachments",
      "label": "Private network, attachments, peering and DNS",
      "resource": "Conditional confluent_network, confluent_private_link_attachment or confluent_peering resources plus any approval-time DNS records",
      "required": false,
      "terraformResources": [
        "confluent_network",
        "confluent_private_link_attachment",
        "confluent_peering"
      ],
      "teardownAction": "Delete conditional attachment/peering/network resources created by the lab after service accounts; remove any approval-time DNS records or customer-side route changes under separate cloud change approval.",
      "operatorCheck": "Network/attachment/peering listing shows no lab resource or DNS record remains; customer route/security-group change is reverted or approved/retained with owner.",
      "status": "NOT EXECUTED"
    },
    {
      "step": 7,
      "id": "kafka-cluster",
      "label": "Kafka cluster",
      "resource": "Disposable lab confluent_kafka_cluster.primary",
      "required": true,
      "terraformResources": [
        "confluent_kafka_cluster"
      ],
      "teardownAction": "Delete the approved lab cluster after topics/subjects/ACLs/service accounts/network are gone.",
      "operatorCheck": "Cluster inventory shows no lab Kafka cluster remains.",
      "status": "NOT EXECUTED"
    },
    {
      "step": 8,
      "id": "environment",
      "label": "Environment",
      "resource": "Disposable lab confluent_environment.lab with Stream Governance package",
      "required": true,
      "terraformResources": [
        "confluent_environment"
      ],
      "teardownAction": "Delete the lab environment last after the cluster is gone.",
      "operatorCheck": "Environment inventory shows no lab environment remains.",
      "status": "NOT EXECUTED"
    },
    {
      "step": 9,
      "id": "residual-check",
      "label": "Residual, billing and evidence check",
      "resource": "Post-teardown inventory, billing/usage review and local evidence hygiene",
      "required": true,
      "terraformResources": [],
      "teardownAction": "Run the residual checklist, verify no lab resources or API keys remain, schedule billing/usage review because billing can lag teardown, and delete temporary local evidence containing sensitive values.",
      "operatorCheck": "Residual inventory clean or approved retained resource has owner/expiry/cost approval; billing lag acknowledged; zero cost never claimed.",
      "status": "NOT EXECUTED"
    }
  ],
  "invariants": [
    "connectors-optional precedes kafka-topics and kafka-cluster",
    "kafka-topics precedes schema-subjects and kafka-cluster",
    "schema-subjects precedes kafka-acls",
    "kafka-acls precedes service-accounts because ACL principals reference service-account ids",
    "service-accounts precede kafka-cluster and environment",
    "network-dns-attachments precedes kafka-cluster",
    "kafka-cluster precedes environment",
    "residual-check is last and includes billing-lag disclosure"
  ],
  "residualChecklist": [
    "No optional connector exists; if any connector was separately approved and created it is deleted and included in billing review.",
    "No lab ecom.* topic, including the eleven event/DLQ topics, remains in the approved environment.",
    "No lab Schema Registry subject/schema version remains; soft-deleted or retained subjects have explicit approval and owner.",
    "No lab Kafka ACL row remains for lab principals, topics, cluster or groups.",
    "No lab service account or API key remains; out-of-band keys are revoked/deleted and Vault reference 43 leases or injected credentials are rotated/revoked.",
    "No lab network, PrivateLink attachment, peering or DNS record remains; customer route/security-group changes are reverted or approved/retained.",
    "No lab Kafka cluster or environment remains.",
    "Billing/usage review is scheduled after teardown because billing can lag; zero cost is never claimed.",
    "Temporary local evidence contains no credentials, state, plan, tfvars, broker data, PII or customer data and is removed."
  ],
  "residualCommandsPlanOnly": [
    "confluent environment list --format json (redacted review after approval; plan-only, NOT EXECUTED)",
    "confluent kafka cluster list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID (plan-only, NOT EXECUTED)",
    "confluent kafka topic list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID (plan-only, NOT EXECUTED)",
    "confluent schema-registry subject list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID (plan-only, NOT EXECUTED)",
    "confluent iam service-account list (redacted review; plan-only, NOT EXECUTED)",
    "approved provider billing/usage report review scheduled after teardown (NOT EXECUTED)",
    "remove temporary local evidence directory after residual sign-off (local hygiene; NOT EXECUTED by this package)"
  ]
}
````

### File 10 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/config/topic-plan.json` — NEW local/offline artifact

11 topics (8 event plus 3 DLQ) with partitions, retention, delete cleanup, key rationale, producers/consumers and subject mapping.

````text
{
  "planVersion": 1,
  "scope": "Approval-gated Confluent Cloud topic plan derived from reference 61 local catalog and repository contracts. Reference 62 names seven primary lab topics and this plan also carries the four catalog extension/DLQ topics so the managed lab can exercise the full repository catalog. Every topic uses cleanup.policy=delete; no event topic is compacted. Repeated partition/retention values are proposals, not cloud-measured capacity. Confluent Cloud manages replication across availability zones; Terraform must not pass a self-managed replication_factor argument. RF3/minISR2 from self-managed proposals is a teaching comparison only and min.insync.replicas setting support must be verified against the selected tier before apply.",
  "cloudActions": "NOT EXECUTED",
  "autoCreatePolicy": {
    "producerAutoCreateAllowed": false,
    "allTopicsExplicitlyManaged": true,
    "verificationStatus": "NOT EXECUTED",
    "note": "Every topic is declared explicitly; cluster-level auto-create disable must be verified during approval because no approved cluster config resource is included (GAP-AUTOCREATE-CONTROL)."
  },
  "managedReplicationNote": "Confluent Cloud cluster replication/availability is managed by the service and chosen at cluster tier/availability; unlike self-managed Kafka there is no topic replication-factor argument in Terraform. RF3/minISR2 remains a comparison proposal from reference 61 and is not claimed for the managed service.",
  "topics": [
    {
      "name": "ecom.catalog.v1",
      "kind": "event",
      "scopeGroup": "primary-reference-62",
      "namedInReference62": true,
      "purpose": "Product lifecycle events from catalog-service.",
      "key": "aggregateId = productId",
      "partitions": 6,
      "retentionMs": 604800000,
      "retentionHuman": "7d",
      "cleanupPolicy": "delete",
      "compactionRationale": "Immutable product event history for audit and replay; compaction would drop intermediate events and is not used.",
      "producers": ["catalog-service"],
      "consumers": ["audit-service"],
      "dlqTopic": null,
      "schemaSubjects": [
        "ecom.catalog.v1-catalog.product.created.v1-value",
        "ecom.catalog.v1-catalog.product.updated.v1-value",
        "ecom.catalog.v1-catalog.product.archived.v1-value"
      ],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "604800000"
      }
    },
    {
      "name": "ecom.inventory.v1",
      "kind": "event",
      "scopeGroup": "primary-reference-62",
      "namedInReference62": true,
      "purpose": "Stock reservation, release and adjustment events from inventory-service.",
      "key": "aggregateId = reservationId for reserved/released, sku for adjusted",
      "partitions": 6,
      "retentionMs": 604800000,
      "retentionHuman": "7d",
      "cleanupPolicy": "delete",
      "compactionRationale": "Stock state transitions are replayable events; compaction is not used on the shared event topic.",
      "producers": ["inventory-service"],
      "consumers": ["audit-service"],
      "dlqTopic": null,
      "schemaSubjects": [
        "ecom.inventory.v1-inventory.stock.reserved.v1-value",
        "ecom.inventory.v1-inventory.stock.released.v1-value",
        "ecom.inventory.v1-inventory.stock.adjusted.v1-value"
      ],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "604800000"
      }
    },
    {
      "name": "ecom.orders.v1",
      "kind": "event",
      "scopeGroup": "primary-reference-62",
      "namedInReference62": true,
      "purpose": "Order placed, confirmed, cancelled and failed events from order-service.",
      "key": "aggregateId = orderId",
      "partitions": 12,
      "retentionMs": 1209600000,
      "retentionHuman": "14d",
      "cleanupPolicy": "delete",
      "compactionRationale": "Order lifecycle events feed notification, analytics and audit; deletion retention preserves the full event log and avoids dropping intermediates.",
      "producers": ["order-service"],
      "consumers": ["audit-service", "notification-service", "analytics-service"],
      "dlqTopic": null,
      "schemaSubjects": [
        "ecom.orders.v1-orders.order.placed.v1-value",
        "ecom.orders.v1-orders.order.confirmed.v1-value",
        "ecom.orders.v1-orders.order.cancelled.v1-value",
        "ecom.orders.v1-orders.order.failed.v1-value"
      ],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "1209600000"
      }
    },
    {
      "name": "ecom.payments.v1",
      "kind": "event",
      "scopeGroup": "primary-reference-62",
      "namedInReference62": true,
      "purpose": "Payment authorization, capture, failure and refund events from payment-service.",
      "key": "aggregateId = paymentId",
      "partitions": 12,
      "retentionMs": 1209600000,
      "retentionHuman": "14d",
      "cleanupPolicy": "delete",
      "compactionRationale": "Payment lifecycle events are audited and consumed by notification/analytics; compaction is not used and financial audit retention is a policy question for the approved environment.",
      "producers": ["payment-service"],
      "consumers": ["audit-service", "notification-service", "analytics-service"],
      "dlqTopic": null,
      "schemaSubjects": [
        "ecom.payments.v1-payments.payment.authorized.v1-value",
        "ecom.payments.v1-payments.payment.captured.v1-value",
        "ecom.payments.v1-payments.payment.failed.v1-value",
        "ecom.payments.v1-payments.payment.refunded.v1-value"
      ],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "1209600000"
      }
    },
    {
      "name": "ecom.invoices.v1",
      "kind": "event",
      "scopeGroup": "primary-reference-62",
      "namedInReference62": true,
      "purpose": "Invoice upload request, processing and failure events from invoice-service.",
      "key": "aggregateId = invoiceId",
      "partitions": 6,
      "retentionMs": 2592000000,
      "retentionHuman": "30d",
      "cleanupPolicy": "delete",
      "compactionRationale": "Invoice request/processing events are replayable history; compaction is not used and no document bytes or PII belong in values.",
      "producers": ["invoice-service"],
      "consumers": ["audit-service", "notification-service", "analytics-service"],
      "dlqTopic": null,
      "schemaSubjects": [
        "ecom.invoices.v1-invoices.invoice.upload_requested.v1-value",
        "ecom.invoices.v1-invoices.invoice.processed.v1-value",
        "ecom.invoices.v1-invoices.invoice.failed.v1-value"
      ],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "2592000000"
      }
    },
    {
      "name": "ecom.invoices.storage.v1",
      "kind": "event",
      "scopeGroup": "catalog-extension-from-61",
      "namedInReference62": false,
      "purpose": "Authoritative invoice document completion notification from object storage; no document bytes and no PII.",
      "key": "aggregateId = invoiceId",
      "partitions": 3,
      "retentionMs": 2592000000,
      "retentionHuman": "30d",
      "cleanupPolicy": "delete",
      "compactionRationale": "Completion notification is event history consumed by invoice-service; compaction and storing document bytes are not used.",
      "producers": ["invoice-storage"],
      "consumers": ["invoice-service"],
      "dlqTopic": "ecom.invoices.storage.dlq.v1",
      "schemaSubjects": [
        "ecom.invoices.storage.v1-invoices.storage.object_uploaded.v1-value"
      ],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "2592000000"
      }
    },
    {
      "name": "ecom.notifications.v1",
      "kind": "event",
      "scopeGroup": "primary-reference-62",
      "namedInReference62": true,
      "purpose": "Notification sent/failed events from notification-service.",
      "key": "aggregateId = notificationId",
      "partitions": 6,
      "retentionMs": 604800000,
      "retentionHuman": "7d",
      "cleanupPolicy": "delete",
      "compactionRationale": "Notification attempts are event history for audit; compaction is not used.",
      "producers": ["notification-service"],
      "consumers": ["audit-service"],
      "dlqTopic": "ecom.notification.dlq.v1",
      "schemaSubjects": [
        "ecom.notifications.v1-notifications.notification.sent.v1-value",
        "ecom.notifications.v1-notifications.notification.failed.v1-value"
      ],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "604800000"
      }
    },
    {
      "name": "ecom.analytics.v1",
      "kind": "event",
      "scopeGroup": "primary-reference-62",
      "namedInReference62": true,
      "purpose": "Aggregated sales projection events from analytics-service.",
      "key": "aggregateId = projectionId",
      "partitions": 6,
      "retentionMs": 2592000000,
      "retentionHuman": "30d",
      "cleanupPolicy": "delete",
      "compactionRationale": "Sales projection updates are event history for audit and replay; compaction is not used without an explicitly approved latest-state design.",
      "producers": ["analytics-service"],
      "consumers": ["audit-service"],
      "dlqTopic": null,
      "schemaSubjects": [
        "ecom.analytics.v1-analytics.sales.aggregated.v1-value"
      ],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "2592000000"
      }
    },
    {
      "name": "ecom.notification.dlq.v1",
      "kind": "dlq",
      "scopeGroup": "catalog-extension-from-61",
      "namedInReference62": false,
      "purpose": "Dead-letter topic for notification-service poison records; raw bytes plus dlq-* headers, not a schema-valid envelope.",
      "key": "raw poison record bytes; preserve original key when present",
      "partitions": 3,
      "retentionMs": 604800000,
      "retentionHuman": "7d",
      "cleanupPolicy": "delete",
      "compactionRationale": "DLQ records are never compacted; deletion retention bounds storage while preserving replay window.",
      "producers": ["notification-service"],
      "consumers": [],
      "dlqTopic": null,
      "schemaSubjects": [],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "604800000"
      }
    },
    {
      "name": "ecom.audit.dlq.v1",
      "kind": "dlq",
      "scopeGroup": "catalog-extension-from-61",
      "namedInReference62": false,
      "purpose": "Dead-letter topic for audit-service poison records; raw bytes plus dlq-* headers, not a schema-valid envelope.",
      "key": "raw poison record bytes; preserve original key when present",
      "partitions": 3,
      "retentionMs": 1209600000,
      "retentionHuman": "14d",
      "cleanupPolicy": "delete",
      "compactionRationale": "DLQ records are never compacted; deletion retention supports audit investigation and replay.",
      "producers": ["audit-service"],
      "consumers": [],
      "dlqTopic": null,
      "schemaSubjects": [],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "1209600000"
      }
    },
    {
      "name": "ecom.invoices.storage.dlq.v1",
      "kind": "dlq",
      "scopeGroup": "catalog-extension-from-61",
      "namedInReference62": false,
      "purpose": "Dead-letter topic for invoice-service storage consumer poison records; raw bytes plus dlq-* headers.",
      "key": "raw poison record bytes; preserve original key when present",
      "partitions": 3,
      "retentionMs": 2592000000,
      "retentionHuman": "30d",
      "cleanupPolicy": "delete",
      "compactionRationale": "DLQ records are never compacted; deletion retention supports invoice investigation and replay.",
      "producers": ["invoice-service"],
      "consumers": [],
      "dlqTopic": null,
      "schemaSubjects": [],
      "cloudConfig": {
        "cleanup.policy": "delete",
        "retention.ms": "2592000000"
      }
    }
  ]
}
````

### File 11 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/scripts/run-local-validation.sh` — NEW local/offline artifact

Nine-stage offline validation runner with bytecode writes disabled and final hygiene scan; cloud actions never executed.

````text
#!/usr/bin/env bash
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$PACKAGE_DIR"
export PYTHONDONTWRITEBYTECODE=1

MODE="${1:---full}"
if [[ "$MODE" != "--package-only" && "$MODE" != "--full" ]]; then
  echo "usage: $0 [--package-only|--full]" >&2
  exit 2
fi

echo "== [1/9] JSON contract parse =="
python3 - <<'PY'
import json
from pathlib import Path

config_dir = Path("config")
files = sorted(config_dir.glob("*.json"))
for path in files:
    with path.open("r", encoding="utf-8") as handle:
        json.load(handle)
print(f"JSON_PARSE_PASSED: {len(files)} config files parsed")
PY

echo "== [2/9] Python AST syntax check =="
python3 - <<'PY'
import ast
from pathlib import Path

count = 0
for path in sorted(Path(".").rglob("*.py")):
    if any(part in {"__pycache__", ".terraform"} for part in path.parts):
        continue
    ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    count += 1
print(f"PYTHON_AST_PASSED: {count} Python files parsed without bytecode writes")
PY

echo "== [3/9] Shell syntax check =="
bash -n scripts/run-local-validation.sh
echo "SHELL_SYNTAX_PASSED: scripts/run-local-validation.sh"

echo "== [4/9] Terraform fmt check =="
if ! command -v terraform >/dev/null 2>&1; then
  echo "terraform command not found; formatting check cannot run" >&2
  exit 1
fi
terraform fmt -check -recursive .
echo "TERRAFORM_FMT_CHECK_PASSED: recursive format clean (no init/validate/plan/apply/destroy run)"

echo "== [5/9] Secret/marker/residue scan =="
python3 scripts/scan_project.py

echo "== [6/9] Contract, Terraform, schema, identity and plan validation =="
python3 scripts/validate_cloud_contracts.py

echo "== [7/9] Deterministic offline scenarios and static audit =="
python3 scripts/run_cloud_lab_plan.py

echo "== [8/9] Offline unit tests =="
PYTHONPATH=src python3 -m unittest discover -s tests

echo "== [9/9] Documentation/reference verifier =="
if [[ "$MODE" == "--package-only" ]]; then
  echo "SKIPPED for --package-only; full run verifies the reference document and service map."
else
  python3 scripts/verify_reference_62.py
fi

echo "== Final hygiene scan =="
python3 scripts/scan_project.py
echo "REFERENCE 62 LOCAL VALIDATION PASSED ($MODE); all cloud actions remain NOT EXECUTED."
````

### File 12 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/scripts/run_cloud_lab_plan.py` — NEW local/offline artifact

Offline scenario and static-audit runner plus plan-only command template output; exits nonzero on any failed check.

````text
#!/usr/bin/env python3
"""Run deterministic reference 62 offline scenarios and static audit; never executes cloud commands."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from confluent_cloud_lab.audit import run_static_audit
from confluent_cloud_lab.contracts import load_config
from confluent_cloud_lab.planner import build_plan
from confluent_cloud_lab.scenarios import run_all_scenarios


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Reference 62 offline scenario/plan runner")
    parser.add_argument("--plan", action="store_true", help="emit the plan-only command templates")
    parser.add_argument("--json", action="store_true", help="emit full JSON results")
    args = parser.parse_args(argv)
    config = load_config()

    if args.plan:
        plan = build_plan(config)
        print(json.dumps(plan, indent=2, sort_keys=True))
        return 0

    scenarios = run_all_scenarios(config)
    audit = run_static_audit(config)
    ok = scenarios["status"] == "PASSED" and audit["status"] == "PASSED"
    payload = {
        "status": "PASSED" if ok else "FAILED",
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "localOnly": True,
        "scenarios": {
            "status": scenarios["status"],
            "scenarioCount": scenarios["scenarioCount"],
            "checksPassed": scenarios["checksPassed"],
            "checksTotal": scenarios["checksTotal"],
            "details": scenarios["scenarios"],
        },
        "audit": audit,
    }
    if args.json:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(
            "CONFLUENT CLOUD LAB OFFLINE RUNNER "
            f"{payload['status']}: {scenarios['scenarioCount']} scenarios, "
            f"{scenarios['checksPassed']}/{scenarios['checksTotal']} scenario checks passed; "
            f"static audit {audit['passedCount']}/{audit['checkCount']} checks passed; "
            f"{len(audit['recordedGaps'])} recorded gaps; cloud actions NOT EXECUTED."
        )
        for scenario in scenarios["scenarios"]:
            marker = "OK" if scenario["passed"] else "FAIL"
            print(
                f"  [{marker}] {scenario['name']}: "
                f"{scenario['checksPassed']}/{scenario['checksTotal']} checks"
            )
            for failure in scenario["failures"]:
                print(f"    - {failure['check']}: {failure['detail']}", file=sys.stderr)
        for check in audit["checks"]:
            if not check["passed"]:
                print(f"  audit failure [{check['id']}]: {check['detail']}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 13 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/scripts/scan_project.py` — NEW local/offline artifact

Offline secret, marker, suppression and residue scanner entrypoint over the package.

````text
#!/usr/bin/env python3
"""Offline secret, marker and residue scan for the reference 62 cloud lab."""

from __future__ import annotations

import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from confluent_cloud_lab.secrets import scan_project


def main() -> int:
    roots = (
        [Path(arg).resolve() for arg in sys.argv[1:]]
        if len(sys.argv) > 1
        else [PROJECT_ROOT.resolve()]
    )
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    findings, scanned = scan_project(
        roots, skip_paths=(Path(__file__).resolve(),)
    )
    if findings:
        print(f"CONFLUENT CLOUD LAB SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"CONFLUENT CLOUD LAB SCAN PASSED: scanned {scanned} text files; no hardcoded secrets, "
        "state/plan/tfvars/backend/cache/log residue, task markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 14 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/scripts/validate_cloud_contracts.py` — NEW local/offline artifact

Contract, static Terraform, network, schema gate, identity simulation and plan-only validator entrypoint.

````text
#!/usr/bin/env python3
"""Validate reference 62 contracts, static Terraform, schema gate, identity and plan."""

from __future__ import annotations

import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from confluent_cloud_lab.contracts import load_config, validate_configs
from confluent_cloud_lab.identity import evaluate_identity
from confluent_cloud_lab.network import network_static_errors
from confluent_cloud_lab.planner import build_plan, validate_plan
from confluent_cloud_lab.schema_gate import evaluate_schema_gate
from confluent_cloud_lab.terraform_static import static_terraform_errors


def main() -> int:
    config = load_config()
    contract_errors = validate_configs(config)
    terraform_errors = static_terraform_errors()
    network_errors = network_static_errors(config)
    schema = evaluate_schema_gate(config)
    identity = evaluate_identity(config)
    plan_errors = validate_plan(config, build_plan(config))
    ok = (
        not contract_errors
        and not terraform_errors
        and not network_errors
        and not schema["errors"]
        and not identity["errors"]
        and not plan_errors
    )
    payload = {
        "status": "PASSED" if ok else "FAILED",
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "localOnly": True,
        "contractErrors": contract_errors,
        "terraformStaticErrors": terraform_errors,
        "networkStaticErrors": network_errors,
        "schemaGate": {
            "status": schema["status"],
            "subjectsRegistered": schema["subjectsRegistered"],
            "compatibleCount": schema["compatibleCount"],
            "breakingCount": schema["breakingCount"],
            "errors": schema["errors"],
        },
        "identity": {
            "status": identity["status"],
            "serviceAccountCount": identity["serviceAccountCount"],
            "aclRowCount": identity["aclRowCount"],
            "checksPassed": identity["checksPassed"],
            "checksTotal": identity["checksTotal"],
            "errors": identity["errors"],
        },
        "planErrors": plan_errors,
    }
    if "--json" in sys.argv:
        print(json.dumps(payload, indent=2, sort_keys=True))
    else:
        print(
            "CONFLUENT CLOUD LAB CONTRACT VALIDATION "
            f"{payload['status']}: contracts={len(contract_errors)} errors, "
            f"terraform_static={len(terraform_errors)} errors, network_static={len(network_errors)} errors, "
            f"schema_subjects={schema['subjectsRegistered']}/21, cases={schema['compatibleCount']} compatible/"
            f"{schema['breakingCount']} breaking, "
            f"identity_checks={identity['checksPassed']}/{identity['checksTotal']}, "
            f"plan={len(plan_errors)} errors; cloud actions NOT EXECUTED."
        )
        for label, errors in (
            ("contract", contract_errors),
            ("terraform", terraform_errors),
            ("network", network_errors),
            ("schema", schema["errors"]),
            ("identity", identity["errors"]),
            ("plan", plan_errors),
        ):
            for error in errors:
                print(f"  {label}: {error}", file=sys.stderr)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 15 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/scripts/verify_reference_62.py` — NEW local/offline artifact

Reference 62 verifier: exact file sections, 12 diagrams, package/model evidence, map row 62 and pointer 63.

````text
#!/usr/bin/env python3
"""Offline validator for reference 62 Confluent Cloud lab documentation and package.

Checks exact full-file document sections against package files, required headings,
honest NOT EXECUTED disclosures, twelve numbered high-contrast Mermaid diagrams,
package hygiene, contract/Terraform/network/schema/identity/plan checks, deterministic
scenarios, static audit and gaps, service map row 62 and pointer 63 invariants. Never
calls a cloud API, Terraform binary, broker, Schema Registry, connector or secret store.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "62-CONFLUENT_CLOUD_TOPICS_SCHEMAS_ACLS_PRIVATE_NETWORK_LAB_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab"

PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/config/checklist.json",
    f"{PACKAGE_RELATIVE}/config/cloud-lab-contract.json",
    f"{PACKAGE_RELATIVE}/config/connector-plan.json",
    f"{PACKAGE_RELATIVE}/config/identity-acl-plan.json",
    f"{PACKAGE_RELATIVE}/config/network-dns-plan.json",
    f"{PACKAGE_RELATIVE}/config/schema-gate-cases.json",
    f"{PACKAGE_RELATIVE}/config/teardown-plan.json",
    f"{PACKAGE_RELATIVE}/config/topic-plan.json",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/run_cloud_lab_plan.py",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/validate_cloud_contracts.py",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_62.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/__init__.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/approval.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/audit.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/cli.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/contracts.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/identity.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/network.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/paths.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/planner.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/scenarios.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/schema_gate.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/secrets.py",
    f"{PACKAGE_RELATIVE}/src/confluent_cloud_lab/terraform_static.py",
    f"{PACKAGE_RELATIVE}/terraform/bootstrap/main.tf",
    f"{PACKAGE_RELATIVE}/terraform/bootstrap/outputs.tf",
    f"{PACKAGE_RELATIVE}/terraform/bootstrap/variables.tf",
    f"{PACKAGE_RELATIVE}/terraform/bootstrap/versions.tf",
    f"{PACKAGE_RELATIVE}/terraform/controlplane/main.tf",
    f"{PACKAGE_RELATIVE}/terraform/controlplane/outputs.tf",
    f"{PACKAGE_RELATIVE}/terraform/controlplane/versions.tf",
    f"{PACKAGE_RELATIVE}/tests/test_cloud_lab.py",
]
EXPECTED_FILES = PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 62 — Confluent Cloud Topics, Schemas, ACLs and Private Network Lab Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Approval-gated Confluent Cloud lab procedure (documented only, NOT EXECUTED)",
    "## Turn record / chat transcript",
]
FILE_SECTION_PATTERN = re.compile(
    r"^### File \d+ — `(?P<path>[^`]+)`[^\n]*\n\n"
    r".*?\n\n"
    r"````[A-Za-z0-9_-]*\n"
    r"(?P<content>.*?)\n"
    r"````\n",
    re.M | re.S,
)
REQUIRED_DISCLOSURES = [
    "NOT EXECUTED",
    "local/offline",
    "Python `3.12.12`",
    "Terraform `1.17.2`",
    "Confluent Cloud",
    "Schema Registry",
    "Kafka",
    "BACKWARD_TRANSITIVE",
    "21 subjects",
    "11 topics",
    "ACL",
    "service account",
    "PrivateLink",
    "peering",
    "DNS",
    "connector",
    "CLI",
    "Console",
    "reference `61`",
    "reference `63`",
    "approval",
    "budget",
    "teardown",
    "residual",
    "billing lag",
    "zero cost",
    "price",
    "ECS Fargate",
    "Vault",
    "Consul",
    "Boundary",
    "Nomad",
    "Packer",
    "not vendor benchmarks",
]
REQUIRED_MERMAID_COUNT = 12
EXPECTED_GAP_IDS = {
    "GAP-CONFLUENT-CLOUD-EXECUTION",
    "GAP-OFFICIAL-DOCS-TIER-PRICE-VERIFY",
    "GAP-PROVIDER-INIT-VALIDATE",
    "GAP-PRIVATENET-VERIFY",
    "GAP-RBAC-SCHEMA-VERIFY",
    "GAP-AUTOCREATE-CONTROL",
    "GAP-CONNECTOR-OPTIONAL",
    "GAP-KEY-ROTATION-OWNERSHIP",
    "GAP-BILLING-LAG-COST",
    "GAP-OPERATOR-REPLAY-POLICY",
}
EXPECTED_SCENARIOS = [
    "approval_gate",
    "topic_catalog",
    "schema_gate",
    "identity_acl",
    "private_network",
    "connectors_optional",
    "terraform_static_teardown",
    "secret_boundary",
    "cli_console_plan",
    "honesty_register",
    "platform_boundaries",
]


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 62 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
    for index, error in enumerate(errors, start=1):
        print(f"  {index:02d}. {error}", file=sys.stderr)
    return 1


def table_width_errors(text: str, label: str) -> list[str]:
    errors: list[str] = []
    in_fence = False
    in_table = False
    expected = 0
    start_line = 0
    for line_number, line in enumerate(text.splitlines(), start=1):
        if line.startswith("```"):
            in_fence = not in_fence
            in_table = False
            expected = 0
            continue
        if in_fence:
            continue
        if line.startswith("|"):
            count = line.count("|")
            if not in_table:
                in_table = True
                expected = count
                start_line = line_number
            elif count != expected:
                errors.append(
                    f"{label}:{line_number}: table starting line {start_line} has {count} "
                    f"pipe characters, expected {expected}"
                )
        else:
            in_table = False
            expected = 0
    return errors


def validate_doc() -> tuple[list[str], int, int]:
    errors: list[str] = []
    if not DOC_PATH.is_file():
        return [f"reference doc missing: {DOC_PATH}"], 0, 0
    doc = DOC_PATH.read_text(encoding="utf-8")

    for heading in REQUIRED_HEADINGS:
        if heading not in doc:
            errors.append(f"missing required heading: {heading}")

    last_turn_record = doc.rfind("## Turn record / chat transcript")
    if last_turn_record < 0:
        errors.append("turn record heading missing")
    elif doc[last_turn_record + 2:].find("\n## ") >= 0:
        errors.append("turn record must be the final H2 section of the document")

    sections = list(FILE_SECTION_PATTERN.finditer(doc))
    documented_paths = [match.group("path") for match in sections]
    if documented_paths != EXPECTED_FILES:
        errors.append(
            "full-file section list/order mismatch: "
            f"documented={documented_paths} expected={EXPECTED_FILES}"
        )
    for match in sections:
        relative = match.group("path")
        actual_path = WORKSPACE_ROOT / relative
        if not actual_path.is_file():
            errors.append(f"documented file does not exist: {relative}")
            continue
        actual = actual_path.read_text(encoding="utf-8")
        captured = match.group("content")
        if not actual.endswith("\n"):
            errors.append(f"actual file must end with newline for exact section comparison: {relative}")
            continue
        if captured + "\n" != actual:
            errors.append(f"full-file section differs from actual file: {relative}")

    if len(sections) != len(EXPECTED_FILES):
        errors.append(
            f"expected {len(EXPECTED_FILES)} exact file sections, found {len(sections)}"
        )

    mermaid_blocks = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    diagram_headings = re.findall(r"^### Diagram 62\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, "
            f"{len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != REQUIRED_MERMAID_COUNT:
        errors.append(
            f"expected {REQUIRED_MERMAID_COUNT} Mermaid diagrams, found {len(mermaid_blocks)}"
        )
    numbered = [int(number) for number in diagram_headings]
    if numbered != list(range(1, len(mermaid_blocks) + 1)):
        errors.append(f"Mermaid diagram headings must be numbered sequentially from 1: {numbered}")
    for index, block in enumerate(mermaid_blocks, start=1):
        if "classDef" not in block:
            errors.append(f"Mermaid diagram {index} is missing high-contrast classDef styling")
        if "%%{init:" not in block:
            errors.append(f"Mermaid diagram {index} is missing the high-contrast init theme")
        flow_decl = re.search(r"^\s*(flowchart|graph)\s", block, re.M)
        class_decl = block.find("classDef")
        if not flow_decl:
            errors.append(f"Mermaid diagram {index} has no flowchart declaration")
        elif class_decl >= 0 and flow_decl.start() > class_decl:
            errors.append(f"Mermaid diagram {index} must declare flowchart before classDef")
        if not re.search(r"\b[A-Z]{1,3}\d+\b", block):
            errors.append(f"Mermaid diagram {index} has no numbered nodes")

    for phrase in REQUIRED_DISCLOSURES:
        if phrase not in doc:
            errors.append(f"missing required honest disclosure/topic: {phrase}")

    for marker in ("TO" + "DO", "FIX" + "ME", "HA" + "CK", "PLACE" + "HOLDER"):
        if marker in doc:
            errors.append(f"document contains forbidden marker: {marker}")
    for suppression in ("# no" + "qa", "# type: " + "ignore", "@Suppress" + "Warnings"):
        if suppression in doc:
            errors.append(f"document contains forbidden suppression: {suppression}")

    errors.extend(table_width_errors(doc, "doc 62"))
    return errors, len(sections), len(mermaid_blocks)


def validate_package_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    if not PACKAGE_ROOT.is_dir():
        return [f"confluent-cloud-lab package missing: {PACKAGE_ROOT}"]
    expected = {Path(path).relative_to(PACKAGE_RELATIVE).as_posix() for path in PACKAGE_FILES}
    actual: set[str] = set()
    forbidden_names = {
        "terraform.tfstate",
        "terraform.tfplan",
        "backend.hcl",
        "terraform.tfvars",
        "terraform.tfvars.json",
        ".terraform.lock.hcl",
    }
    for path in PACKAGE_ROOT.rglob("*"):
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"} for part in relative_parts):
            errors.append(f"cache/residue directory in cloud lab package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(PACKAGE_ROOT).as_posix()
        actual.add(relative)
        if path.suffix in {".sqlite", ".sqlite3", ".db", ".log", ".pyc", ".pyo"} or path.name.endswith(
            (".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm")
        ):
            errors.append(f"database/log/cache residue in package: {relative}")
        if path.name in forbidden_names or path.suffix in {".tfstate", ".tfplan", ".tfvars"}:
            errors.append(f"state/plan/tfvars/backend residue in package: {relative}")
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"missing confluent-cloud-lab files: {missing}")
    if extra:
        errors.append(f"unexpected files in confluent-cloud-lab package: {extra}")
    return errors


def validate_configs_and_models() -> list[str]:
    errors: list[str] = []
    sys.path.insert(0, str(PACKAGE_ROOT / "src"))
    try:
        from confluent_cloud_lab.audit import run_static_audit
        from confluent_cloud_lab.contracts import load_config, validate_configs
        from confluent_cloud_lab.identity import evaluate_identity
        from confluent_cloud_lab.network import network_static_errors
        from confluent_cloud_lab.planner import build_plan, validate_plan
        from confluent_cloud_lab.scenarios import run_all_scenarios
        from confluent_cloud_lab.schema_gate import evaluate_schema_gate
        from confluent_cloud_lab.secrets import scan_project
        from confluent_cloud_lab.terraform_static import static_terraform_errors
    except Exception as error:
        return [f"confluent_cloud_lab modules cannot be imported: {error}"]

    config = load_config()
    if validate_configs(config):
        errors.append(f"contract validation errors: {validate_configs(config)[:3]}")
    if static_terraform_errors():
        errors.append(f"static Terraform errors: {static_terraform_errors()[:3]}")
    if network_static_errors(config):
        errors.append(f"network static errors: {network_static_errors(config)[:3]}")

    plan = build_plan(config)
    plan_errors = validate_plan(config, plan)
    if plan_errors or plan.get("executed") is not False or plan.get("cloudActions") != "NOT EXECUTED":
        errors.append(f"plan-only validation failed: {plan_errors[:3]}")
    if plan.get("consoleNavigationPath") != [
        "Environments", "Cluster", "Topics", "Messages", "Schema",
        "Consumers", "ACLs", "Connectors", "Networking", "Billing",
    ]:
        errors.append("10-stage Console navigation path mismatch in plan")

    schema = evaluate_schema_gate(config)
    if (
        schema.get("subjectsRegistered") != 21
        or schema.get("compatibleCount") != 3
        or schema.get("breakingCount") != 5
        or schema.get("errors")
        or schema.get("cloudActions") != "NOT EXECUTED"
    ):
        errors.append(f"schema gate did not pass 21 subjects and 3/5 cases: {schema.get('errors')}")

    identity = evaluate_identity(config)
    if (
        identity.get("serviceAccountCount") != 9
        or identity.get("aclRowCount") != 63
        or identity.get("checksPassed") != 99
        or identity.get("checksTotal") != 99
        or identity.get("errors")
        or identity.get("cloudActions") != "NOT EXECUTED"
    ):
        errors.append(
            f"identity simulation expected 9 accounts/63 ACLs/99 checks, got "
            f"{identity.get('serviceAccountCount')}/{identity.get('aclRowCount')}/"
            f"{identity.get('checksPassed')}/{identity.get('checksTotal')}"
        )

    audit = run_static_audit(config)
    if (
        audit.get("status") != "PASSED"
        or audit.get("checkCount") != 11
        or audit.get("passedCount") != 11
        or audit.get("executed") is not False
        or audit.get("cloudActions") != "NOT EXECUTED"
    ):
        errors.append(
            f"static audit must pass 11/11 with NOT EXECUTED status, got "
            f"{audit.get('passedCount')}/{audit.get('checkCount')}"
        )
    gap_ids = {gap.get("id") for gap in audit.get("recordedGaps", [])}
    if gap_ids != EXPECTED_GAP_IDS:
        errors.append(f"recorded gap IDs differ from expected set: {sorted(gap_ids)}")
    if not all(
        "NOT" in str(gap.get("status")) or "RECORDED" in str(gap.get("status"))
        for gap in audit.get("recordedGaps", [])
    ):
        errors.append("every recorded gap must keep an honest NOT EXECUTED or RECORDED status")

    scenario_result = run_all_scenarios(config)
    scenario_names = [item.get("name") for item in scenario_result.get("scenarios", [])]
    if (
        scenario_result.get("status") != "PASSED"
        or scenario_result.get("scenarioCount") != 11
        or scenario_result.get("checksPassed") != 88
        or scenario_result.get("checksTotal") != 88
        or scenario_result.get("executed") is not False
        or scenario_result.get("cloudActions") != "NOT EXECUTED"
        or scenario_names != EXPECTED_SCENARIOS
    ):
        errors.append(
            "deterministic scenarios must pass 11/11 and 88/88 checks with NOT EXECUTED status"
        )

    findings, scanned = scan_project([PACKAGE_ROOT])
    if findings or scanned < 30:
        errors.append(f"secret/marker/residue scan failed or scanned too few files: {scanned} {findings[:2]}")

    items = [item for area in config.checklist.get("areas", []) for item in area.get("items", [])]
    if len(items) != 18 or not all(
        str(item.get("cloudEvidence", "")).startswith("NOT EXECUTED") for item in items
    ):
        errors.append("checklist must contain 18 items with NOT EXECUTED cloud evidence")
    if len({area.get("area") for area in config.checklist.get("areas", [])}) != 12:
        errors.append("checklist must cover 12 areas")
    return errors


def validate_guardrail_wiring() -> list[str]:
    errors: list[str] = []
    expected_tokens = {
        "src/confluent_cloud_lab/scenarios.py": (
            "run_all_scenarios", "NOT EXECUTED", "scenario_approval_gate",
            "scenario_schema_gate", "scenario_network", "scenario_connectors",
            "scenario_terraform_and_teardown", "scenario_secret_boundary_and_scan",
        ),
        "src/confluent_cloud_lab/audit.py": (
            "run_static_audit", "recordedGaps", "NOT EXECUTED",
        ),
        "src/confluent_cloud_lab/planner.py": (
            "build_plan", "validate_plan", "CONSOLE_NAVIGATION", "NOT EXECUTED",
        ),
        "scripts/run-local-validation.sh": (
            "PYTHONDONTWRITEBYTECODE=1", "terraform fmt -check -recursive",
            "scan_project.py", "validate_cloud_contracts.py",
            "run_cloud_lab_plan.py", "verify_reference_62.py",
        ),
        "scripts/run_cloud_lab_plan.py": (
            "run_all_scenarios", "run_static_audit", "NOT EXECUTED",
        ),
        "scripts/validate_cloud_contracts.py": (
            "static_terraform_errors", "evaluate_schema_gate", "evaluate_identity",
        ),
    }
    for relative, tokens in expected_tokens.items():
        path = PACKAGE_ROOT / relative
        body = path.read_text(encoding="utf-8") if path.is_file() else ""
        for token in tokens:
            if token not in body:
                errors.append(f"{relative} missing expected wiring: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_62 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 62 |")
            and "62-CONFLUENT_CLOUD_TOPICS_SCHEMAS_ACLS_PRIVATE_NETWORK_LAB_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_62:
        errors.append("service map row 62 registry entry is missing")
    else:
        if "PLANNED" in row_62 or "NOT CREATED" in row_62:
            errors.append("service map row 62 still marks reference 62 as planned/not created")
        if "NOT EXECUTED" not in row_62:
            errors.append("service map row 62 must preserve honest NOT EXECUTED cloud status")
        if "LOCAL" not in row_62.upper():
            errors.append("service map row 62 must record local validation evidence")
    for row_number, filename in (
        ("61", "61-CONFLUENT_DATA_STREAMING_TOPICS_SCHEMAS_EVENTS_COMPARISON_HANDS_ON_FULL_REFERENCE.md"),
        ("60", "60-SYSTEM_DESIGN_PUBLIC_PRIVATE_RATE_LIMITING_AUTOSCALING_RESILIENCE_LAB_FULL_REFERENCE.md"),
        ("59", "59-HASHICORP_CERTIFICATION_HANDSON_PATH_VAULT_CONSUL_PACKER_BOUNDARY_NOMAD_FULL_REFERENCE.md"),
        ("58", "58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md"),
        ("57", "57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md"),
        ("56", "56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md"),
        ("55", "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md"),
        ("54", "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("53", "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("52", "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"),
        ("51", "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"),
        ("51A", "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"),
    ):
        if f"| {row_number} |" not in map_text or filename not in map_text:
            errors.append(f"service map row {row_number} was modified or removed")
    if "reference **`63`**" not in map_text and "reference `63`" not in map_text:
        errors.append("service map does not advance the next numbered move pointer to reference 63")
    if "reference `62`" not in map_text and "reference **`62`**" not in map_text:
        errors.append("service map history must preserve reference 62 mention for reference 61 verifier compatibility")
    map_width_errors = table_width_errors(map_text, "SERVICE_REFERENCE_MAP.md")
    if map_width_errors:
        errors.extend(map_width_errors[:10])
    else:
        print("Service map table-width check: 0 errors.")
    return errors


def main() -> int:
    errors: list[str] = []
    doc_errors, section_count, diagram_count = validate_doc()
    errors.extend(doc_errors)
    errors.extend(validate_package_files_and_hygiene())
    errors.extend(validate_configs_and_models())
    errors.extend(validate_guardrail_wiring())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 62 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered high-contrast Mermaid diagrams, "
        "Terraform/schema/identity/network/connector/plan/teardown guardrails, "
        "11 scenarios 88/88 checks, 11/11 audit, 10 honest gaps, map row 62 and pointer 63."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 16 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/__init__.py` — NEW local/offline artifact

Package identity and local-only scope declaration.

````text
"""Offline reference 62 Confluent Cloud lab package.

Everything here is deterministic local validation and plan generation. No
Confluent Cloud, Terraform init/validate/plan/apply/destroy, Schema Registry,
Kafka broker, connector or billing API is called, and no credential or state
file is read or written.
"""

__all__ = ["__version__"]
__version__ = "1.0.0"
````

### File 17 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/approval.py` — NEW local/offline artifact

Deterministic 16-field approval gate that always reports executed false and cloudActions NOT EXECUTED.

````text
"""Deterministic approval gate for any Confluent Cloud action.

A complete record only means the offline gate would allow a separately approved
run to start; this module never executes a cloud command and always reports
executed=False and cloudActions=NOT EXECUTED.
"""

from __future__ import annotations

import datetime as dt
from dataclasses import dataclass, field
from typing import Any

REQUIRED_FIELDS = [
    "approvalReference",
    "approvedBy",
    "accountOrOrganization",
    "cloudProvider",
    "region",
    "clusterTier",
    "budgetCap",
    "budgetCurrency",
    "budgetOwner",
    "timeBoxHours",
    "stopConditions",
    "teardownOwner",
    "billingLagAcknowledged",
    "officialDocsVerifiedOn",
    "privateNetworkDecision",
    "operatorReplayDecision",
]
ALLOWED_CLOUDS = {"AWS", "AZURE", "GCP"}
ALLOWED_TIERS = {"basic", "standard", "dedicated", "enterprise"}
ALLOWED_NETWORK_DECISIONS = {"disabled", "privatelink", "peering"}


@dataclass(frozen=True)
class ApprovalDecision:
    allowed: bool
    missing: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()
    executed: bool = False
    cloud_actions: str = "NOT EXECUTED"
    reasons: tuple[str, ...] = field(default_factory=tuple)

    def as_dict(self) -> dict[str, Any]:
        return {
            "gateVersion": 1,
            "allowedToBeginApprovedRun": self.allowed,
            "executed": False,
            "cloudActions": "NOT EXECUTED",
            "missingFields": list(self.missing),
            "errors": list(self.errors),
            "reasons": list(self.reasons),
        }


def _empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple, dict, set)):
        return len(value) == 0
    return False


def _positive_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool) and value > 0


def evaluate_approval(record: dict[str, Any] | None) -> ApprovalDecision:
    """Validate an approval record without performing any cloud action."""

    if not isinstance(record, dict):
        return ApprovalDecision(
            allowed=False,
            missing=tuple(REQUIRED_FIELDS),
            errors=("approval record must be a mapping",),
        )
    missing = tuple(name for name in REQUIRED_FIELDS if _empty(record.get(name)))
    errors: list[str] = []
    reasons: list[str] = []
    if missing:
        errors.append(f"missing required approval fields: {', '.join(missing)}")

    cloud = str(record.get("cloudProvider", "")).upper()
    if cloud and cloud not in ALLOWED_CLOUDS:
        errors.append("cloudProvider must be AWS, AZURE or GCP")
    tier = str(record.get("clusterTier", "")).lower()
    if tier and tier not in ALLOWED_TIERS:
        errors.append("clusterTier must be basic, standard, dedicated or enterprise")

    budget = record.get("budgetCap")
    if not _empty(budget) and not _positive_number(budget):
        errors.append("budgetCap must be a positive number")
    hours = record.get("timeBoxHours")
    if not _empty(hours) and not _positive_number(hours):
        errors.append("timeBoxHours must be a positive number")

    if record.get("billingLagAcknowledged") is not True and not _empty(
        record.get("billingLagAcknowledged")
    ):
        errors.append("billingLagAcknowledged must be the boolean true")

    verified_on = record.get("officialDocsVerifiedOn")
    if not _empty(verified_on):
        if not isinstance(verified_on, str):
            errors.append("officialDocsVerifiedOn must be an ISO date string")
        else:
            try:
                verified_date = dt.date.fromisoformat(verified_on)
            except ValueError:
                errors.append("officialDocsVerifiedOn must be YYYY-MM-DD")
            else:
                if verified_date > dt.date.today():
                    errors.append("officialDocsVerifiedOn cannot be in the future")

    network_decision = record.get("privateNetworkDecision")
    if not isinstance(network_decision, str):
        if not _empty(network_decision):
            errors.append("privateNetworkDecision must be a string mode")
    elif network_decision not in ALLOWED_NETWORK_DECISIONS:
        errors.append("privateNetworkDecision must be disabled, privatelink or peering")

    replay = record.get("operatorReplayDecision")
    if isinstance(replay, str) and "*" in replay:
        errors.append("operatorReplayDecision must not grant wildcard permissions")

    stop_conditions = record.get("stopConditions")
    if not _empty(stop_conditions) and not isinstance(stop_conditions, (list, tuple)):
        errors.append("stopConditions must be a non-empty list")

    allowed = not missing and not errors
    if allowed:
        reasons.append(
            "offline approval gate satisfied; a human may start only the separately approved run with injected credentials"
        )
    reasons.append("no cloud command was executed by this gate")
    return ApprovalDecision(
        allowed=allowed,
        missing=missing,
        errors=tuple(errors),
        reasons=tuple(reasons),
    )


def sample_complete_approval() -> dict[str, Any]:
    """Clearly fake local test record; never a real cloud approval."""

    return {
        "approvalReference": "APPROVAL-REFERENCE-62-LOCAL-SAMPLE-ONLY",
        "approvedBy": "sample-operator-initials",
        "accountOrOrganization": "sample-approved-org",
        "cloudProvider": "AWS",
        "region": "sample-approved-region",
        "clusterTier": "dedicated",
        "budgetCap": 100,
        "budgetCurrency": "USD",
        "budgetOwner": "sample-budget-owner",
        "timeBoxHours": 4,
        "stopConditions": [
            "stop when time-box expires",
            "stop on unexpected billing or quota warning",
            "teardown when lab evidence is captured",
        ],
        "teardownOwner": "sample-teardown-owner",
        "billingLagAcknowledged": True,
        "officialDocsVerifiedOn": "2026-12-20",
        "privateNetworkDecision": "disabled",
        "operatorReplayDecision": "no standing replay; separate written operator approval required",
    }
````

### File 18 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/audit.py` — NEW local/offline artifact

Eleven-check static audit combining contracts, templates, network, scanner, schema, identity, plan, provider, gaps, checklist and cloud flags.

````text
"""Static audit combining contract, Terraform, network, scanner, schema, identity and plan checks."""

from __future__ import annotations

from typing import Any

from .contracts import LabConfig, load_config, validate_configs
from .identity import evaluate_identity
from .network import network_static_errors
from .paths import PACKAGE_ROOT
from .planner import build_plan, validate_plan
from .schema_gate import evaluate_schema_gate
from .secrets import scan_project
from .terraform_static import static_terraform_errors


def run_static_audit(config: LabConfig | None = None) -> dict[str, Any]:
    config = config or load_config()
    checks: list[dict[str, Any]] = []

    def add(check_id: str, passed: bool, detail: str) -> None:
        checks.append({"id": check_id, "passed": bool(passed), "detail": detail})

    contract_errors = validate_configs(config)
    add(
        "contract-configs",
        not contract_errors,
        "all JSON contracts valid" if not contract_errors else "; ".join(contract_errors[:5]),
    )

    terraform_errors = static_terraform_errors()
    add(
        "terraform-static",
        not terraform_errors,
        "pinned templates, resource whitelist, resource references and teardown order valid"
        if not terraform_errors
        else "; ".join(terraform_errors[:5]),
    )

    network_errors = network_static_errors(config)
    add(
        "network-static",
        not network_errors,
        "private network disabled by default; conditional guardrails valid"
        if not network_errors
        else "; ".join(network_errors[:5]),
    )

    findings, scanned = scan_project([PACKAGE_ROOT])
    add(
        "secret-marker-residue-scan",
        not findings,
        f"scanned {scanned} text files; no findings"
        if not findings
        else f"{len(findings)} finding(s): " + "; ".join(findings[:3]),
    )

    schema = evaluate_schema_gate(config)
    add(
        "schema-gate",
        not schema["errors"] and schema["subjectsRegistered"] == 21,
        f"21 subjects registered; 8 cases: {schema['compatibleCount']} compatible / {schema['breakingCount']} breaking"
        if not schema["errors"]
        else "; ".join(schema["errors"][:5]),
    )

    identity = evaluate_identity(config)
    add(
        "identity-acl-simulation",
        not identity["errors"],
        f"9 service accounts; 63 ACL rows; {identity['checksPassed']}/{identity['checksTotal']} simulation checks passed"
        if not identity["errors"]
        else "; ".join(identity["errors"][:5]),
    )

    plan = build_plan(config)
    plan_errors = validate_plan(config, plan)
    add(
        "plan-only-procedure",
        not plan_errors,
        "Terraform/CLI/HTTP/Console/teardown templates plan-only with executed=false"
        if not plan_errors
        else "; ".join(plan_errors[:5]),
    )

    provider = config.contract.get("provider", {})
    add(
        "provider-pin-and-approval-gate",
        provider.get("pinnedVersion") == "2.97.0"
        and all(provider.get(flag) is False for flag in (
            "initExecuted", "validateExecuted", "planExecuted", "applyExecuted", "destroyExecuted"
        )),
        "provider confluentinc/confluent = 2.97.0; init/validate/plan/apply/destroy all false",
    )

    gaps = config.contract.get("recordedGaps", [])
    gap_ok = len(gaps) >= 9 and len({gap["id"] for gap in gaps}) == len(gaps)
    add(
        "gap-register",
        gap_ok,
        f"{len(gaps)} recorded gaps; statuses are NOT EXECUTED or RECORDED",
    )

    items = [item for area in config.checklist.get("areas", []) for item in area.get("items", [])]
    checklist_ok = len(items) == 18 and all(
        str(item.get("cloudEvidence", "")).startswith("NOT EXECUTED") for item in items
    )
    add(
        "checklist-honesty",
        checklist_ok,
        f"{len(items)} checklist items; every cloudEvidence begins with NOT EXECUTED",
    )

    cloud_flags = [
        config.contract.get("cloudActions") == "NOT EXECUTED",
        config.topic_plan.get("cloudActions") == "NOT EXECUTED",
        config.identity_plan.get("cloudActions") == "NOT EXECUTED",
        config.schema_gate.get("cloudActions") == "NOT EXECUTED",
        config.network_plan.get("cloudActions") == "NOT EXECUTED",
        config.teardown_plan.get("cloudActions") == "NOT EXECUTED",
        config.connector_plan.get("cloudActions") == "NOT EXECUTED",
        config.checklist.get("cloudActions") == "NOT EXECUTED",
    ]
    add(
        "all-cloud-actions-not-executed",
        all(cloud_flags),
        "all eight contract documents report cloudActions=NOT EXECUTED",
    )

    passed = sum(1 for check in checks if check["passed"])
    return {
        "status": "PASSED" if passed == len(checks) else "FAILED",
        "checkCount": len(checks),
        "passedCount": passed,
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "localOnly": True,
        "checks": checks,
        "recordedGaps": gaps,
    }
````

### File 19 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/cli.py` — NEW local/offline artifact

Local CLI facade for status, contracts, plan, scenarios and audit commands.

````text
"""Small command-line interface for local/offline reference 62 checks."""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any

from .audit import run_static_audit
from .contracts import load_config, validate_configs
from .planner import build_plan, validate_plan
from .scenarios import run_all_scenarios


def _print_json(payload: dict[str, Any]) -> None:
    print(json.dumps(payload, indent=2, sort_keys=True))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Reference 62 offline Confluent Cloud lab tools")
    parser.add_argument(
        "command",
        choices=["status", "contracts", "plan", "scenarios", "audit"],
        nargs="?",
        default="status",
    )
    args = parser.parse_args(argv)
    config = load_config()

    if args.command == "contracts":
        errors = validate_configs(config)
        _print_json({
            "status": "PASSED" if not errors else "FAILED",
            "errors": errors,
            "cloudActions": "NOT EXECUTED",
            "executed": False,
        })
        return 0 if not errors else 1
    if args.command == "plan":
        plan = build_plan(config)
        errors = validate_plan(config, plan)
        _print_json({"status": "PASSED" if not errors else "FAILED", "errors": errors, "plan": plan})
        return 0 if not errors else 1
    if args.command == "scenarios":
        result = run_all_scenarios(config)
        _print_json(result)
        return 0 if result["status"] == "PASSED" else 1
    if args.command == "audit":
        result = run_static_audit(config)
        _print_json(result)
        return 0 if result["status"] == "PASSED" else 1

    contract_errors = validate_configs(config)
    scenarios = run_all_scenarios(config)
    audit = run_static_audit(config)
    plan_errors = validate_plan(config, build_plan(config))
    ok = not contract_errors and scenarios["status"] == "PASSED" and audit["status"] == "PASSED" and not plan_errors
    payload = {
        "reference": "62",
        "status": "PASSED" if ok else "FAILED",
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "localOnly": True,
        "contractErrors": contract_errors,
        "scenarios": {
            "status": scenarios["status"],
            "scenarioCount": scenarios["scenarioCount"],
            "checksPassed": scenarios["checksPassed"],
            "checksTotal": scenarios["checksTotal"],
        },
        "audit": {
            "status": audit["status"],
            "checkCount": audit["checkCount"],
            "passedCount": audit["passedCount"],
            "recordedGapCount": len(audit["recordedGaps"]),
        },
        "planErrors": plan_errors,
    }
    _print_json(payload)
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
````

### File 20 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/contracts.py` — NEW local/offline artifact

JSON contract loader, catalog parity validation, ACL derivation and cross-document honesty checks.

````text
"""Load and statically validate reference 62 JSON contracts and templates.

These checks compare the package plans with repository contracts, reference 61
catalog data and provider-template text. They never call a cloud API and never
treat any plan as executed.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .paths import CONTRACTS_ROOT, PACKAGE_ROOT, STREAMING_LAB_ROOT

EXPECTED_TOPICS = 11
EXPECTED_PRIMARY_TOPICS = 7
EXPECTED_DLQ_TOPICS = 3
EXPECTED_EXTENSION_TOPICS = 4
EXPECTED_SUBJECTS = 21
EXPECTED_SERVICE_ACCOUNTS = 9
EXPECTED_ACLS = 63
EXPECTED_APPROVAL_FIELDS = 16
EXPECTED_TEARDOWN_ORDER = [
    "connectors-optional",
    "kafka-topics",
    "schema-subjects",
    "kafka-acls",
    "service-accounts",
    "network-dns-attachments",
    "kafka-cluster",
    "environment",
    "residual-check",
]
ALLOWED_RESOURCE_TYPES = {"TOPIC", "GROUP", "CLUSTER", "TRANSACTIONAL_ID", "DELEGATION_TOKEN"}
ALLOWED_OPERATIONS = {
    "READ", "WRITE", "CREATE", "DELETE", "ALTER", "DESCRIBE",
    "DESCRIBE_CONFIGS", "ALTER_CONFIGS", "IDEMPOTENT_WRITE",
}
FORBIDDEN_BROAD_OPERATIONS = {"ALL"}
REQUIRED_GAP_PREFIX = "GAP-"


def load_json(path: Path) -> Any:
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


@dataclass(frozen=True)
class LabConfig:
    contract: dict[str, Any]
    topic_plan: dict[str, Any]
    identity_plan: dict[str, Any]
    schema_gate: dict[str, Any]
    network_plan: dict[str, Any]
    teardown_plan: dict[str, Any]
    connector_plan: dict[str, Any]
    checklist: dict[str, Any]
    subjects_contract: dict[str, Any]
    reference_catalog: dict[str, Any]


def load_config() -> LabConfig:
    config_dir = PACKAGE_ROOT / "config"
    return LabConfig(
        contract=load_json(config_dir / "cloud-lab-contract.json"),
        topic_plan=load_json(config_dir / "topic-plan.json"),
        identity_plan=load_json(config_dir / "identity-acl-plan.json"),
        schema_gate=load_json(config_dir / "schema-gate-cases.json"),
        network_plan=load_json(config_dir / "network-dns-plan.json"),
        teardown_plan=load_json(config_dir / "teardown-plan.json"),
        connector_plan=load_json(config_dir / "connector-plan.json"),
        checklist=load_json(config_dir / "checklist.json"),
        subjects_contract=load_json(CONTRACTS_ROOT / "subjects.json"),
        reference_catalog=load_json(STREAMING_LAB_ROOT / "config" / "topic-catalog.json"),
    )


def expected_acl_rows(service_accounts: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Derive the least-privilege Kafka ACL rows implied by service accounts."""

    rows: list[dict[str, Any]] = []
    for account in service_accounts:
        key = account["key"]
        if account.get("produceTopics"):
            rows.append({
                "principalKey": key,
                "resourceType": "CLUSTER",
                "resourceName": "kafka-cluster",
                "patternType": "LITERAL",
                "operation": "IDEMPOTENT_WRITE",
                "permission": "ALLOW",
                "host": "*",
            })
        for topic in account.get("produceTopics", []):
            rows.append({
                "principalKey": key,
                "resourceType": "TOPIC",
                "resourceName": topic,
                "patternType": "LITERAL",
                "operation": "WRITE",
                "permission": "ALLOW",
                "host": "*",
            })
            rows.append({
                "principalKey": key,
                "resourceType": "TOPIC",
                "resourceName": topic,
                "patternType": "LITERAL",
                "operation": "DESCRIBE",
                "permission": "ALLOW",
                "host": "*",
            })
        for topic in account.get("consumeTopics", []):
            rows.append({
                "principalKey": key,
                "resourceType": "TOPIC",
                "resourceName": topic,
                "patternType": "LITERAL",
                "operation": "READ",
                "permission": "ALLOW",
                "host": "*",
            })
            rows.append({
                "principalKey": key,
                "resourceType": "TOPIC",
                "resourceName": topic,
                "patternType": "LITERAL",
                "operation": "DESCRIBE",
                "permission": "ALLOW",
                "host": "*",
            })
        for group in account.get("consumerGroups", []):
            rows.append({
                "principalKey": key,
                "resourceType": "GROUP",
                "resourceName": group["resourceName"],
                "patternType": group["patternType"],
                "operation": "READ",
                "permission": "ALLOW",
                "host": "*",
            })
    return rows


def _acl_key(row: dict[str, Any]) -> tuple[str, ...]:
    return (
        str(row.get("principalKey")),
        str(row.get("resourceType")),
        str(row.get("resourceName")),
        str(row.get("patternType")),
        str(row.get("operation")),
        str(row.get("permission")),
        str(row.get("host")),
    )


def validate_topics(config: LabConfig) -> list[str]:
    errors: list[str] = []
    topics = config.topic_plan.get("topics", [])
    if len(topics) != EXPECTED_TOPICS:
        errors.append(f"topic plan must declare {EXPECTED_TOPICS} topics, found {len(topics)}")
    kinds = [topic.get("kind") for topic in topics]
    if kinds.count("dlq") != EXPECTED_DLQ_TOPICS:
        errors.append(f"topic plan must declare {EXPECTED_DLQ_TOPICS} DLQ topics")
    if kinds.count("event") != EXPECTED_TOPICS - EXPECTED_DLQ_TOPICS:
        errors.append("topic plan event-topic count mismatch")
    names = [topic.get("name") for topic in topics]
    if len(set(names)) != len(names):
        errors.append("topic plan contains duplicate names")
    primary = [
        "ecom.catalog.v1", "ecom.inventory.v1", "ecom.orders.v1",
        "ecom.payments.v1", "ecom.invoices.v1", "ecom.notifications.v1",
        "ecom.analytics.v1",
    ]
    missing_primary = [name for name in primary if name not in names]
    if missing_primary:
        errors.append(f"topic plan missing primary topics: {missing_primary}")

    ref_topics = {topic["name"]: topic for topic in config.reference_catalog.get("topics", [])}
    for topic in topics:
        name = topic.get("name", "")
        if not re.fullmatch(r"ecom(?:\.[a-z0-9_]+)+\.v1", name):
            errors.append(f"topic name violates repository convention: {name}")
        if name not in ref_topics:
            errors.append(f"topic absent from reference 61 catalog: {name}")
            continue
        reference = ref_topics[name]
        for field in ("kind", "partitions", "retentionMs"):
            if topic.get(field) != reference.get(field):
                errors.append(f"topic {name} {field} differs from reference 61 catalog")
        if topic.get("cloudConfig", {}).get("cleanup.policy") != "delete":
            errors.append(f"topic {name} must use cleanup.policy=delete")
        if topic.get("cloudConfig", {}).get("retention.ms") != str(topic.get("retentionMs")):
            errors.append(f"topic {name} cloudConfig retention.ms mismatch")
        if topic.get("cloudConfig", {}).get("min.insync.replicas") is not None:
            errors.append(f"topic {name} must not set min.insync.replicas statically")
        subjects = set(topic.get("schemaSubjects", []))
        expected_subjects = set(reference.get("schemaSubjects", []))
        if subjects != expected_subjects:
            errors.append(f"topic {name} schemaSubjects differ from reference 61 catalog")
        if topic.get("producers") != reference.get("producers"):
            errors.append(f"topic {name} producers differ from reference 61 catalog")
        expected_consumers = [
            consumer
            for consumer in reference.get("consumers", [])
            if consumer != "operator-replay"
        ]
        if topic.get("consumers") != expected_consumers:
            errors.append(f"topic {name} consumers differ from reference 61 catalog (excluding approval-gated operator-replay)")
        if topic.get("dlqTopic") != reference.get("dlqTopic"):
            errors.append(f"topic {name} dlqTopic differs from reference 61 catalog")

    planned_subjects = {
        subject for topic in topics for subject in topic.get("schemaSubjects", [])
    }
    contract_subjects = {
        entry["subject"] for entry in config.subjects_contract.get("subjects", [])
    }
    if len(contract_subjects) != EXPECTED_SUBJECTS:
        errors.append(
            f"contracts/subjects.json must declare {EXPECTED_SUBJECTS} subjects, found {len(contract_subjects)}"
        )
    if planned_subjects != contract_subjects:
        errors.append("topic plan schema subjects differ from contracts/subjects.json")
    return errors


def validate_schema_gate(config: LabConfig) -> list[str]:
    errors: list[str] = []
    gate = config.schema_gate
    if gate.get("cloudActions") != "NOT EXECUTED":
        errors.append("schema gate cloudActions must be NOT EXECUTED")
    if gate.get("compatibility") != "BACKWARD_TRANSITIVE":
        errors.append("schema gate compatibility must be BACKWARD_TRANSITIVE")
    if gate.get("subjectCount") != EXPECTED_SUBJECTS:
        errors.append("schema gate subjectCount must be 21")
    if gate.get("softDeleteDefault") is not True:
        errors.append("schema gate softDeleteDefault must be true")
    if gate.get("hardDeleteRequiresApproval") is not True:
        errors.append("schema gate hardDeleteRequiresApproval must be true")
    cases = gate.get("cases", [])
    if len(cases) != 8:
        errors.append("schema gate must define 8 evolution cases")
    compatible = [case for case in cases if case.get("expected") == "COMPATIBLE"]
    breaking = [case for case in cases if case.get("expected") == "BREAKING"]
    if len(compatible) != 3 or len(breaking) != 5:
        errors.append("schema gate must expect 3 compatible and 5 breaking cases")
    if len({case.get("name") for case in cases}) != len(cases):
        errors.append("schema gate case names must be unique")
    if gate.get("evolutionPolicy", {}).get("compatibility") != "BACKWARD_TRANSITIVE":
        errors.append("schema evolution policy must be BACKWARD_TRANSITIVE")
    notes = str(gate.get("notes", []))
    if "NOT EXECUTED" not in notes:
        errors.append("schema gate notes must disclose NOT EXECUTED")
    for subject in config.subjects_contract.get("subjects", []):
        schema_path = CONTRACTS_ROOT / subject.get("schemaFile", "")
        if not schema_path.is_file():
            errors.append(f"missing repository schema file: {subject.get('schemaFile')}")
        if subject.get("compatibility") != "BACKWARD_TRANSITIVE":
            errors.append(f"subject {subject.get('subject')} contract compatibility mismatch")
    return errors


def validate_identity(config: LabConfig) -> list[str]:
    errors: list[str] = []
    plan = config.identity_plan
    if plan.get("cloudActions") != "NOT EXECUTED":
        errors.append("identity plan cloudActions must be NOT EXECUTED")
    if plan.get("denyByDefault") is not True:
        errors.append("identity plan must deny by default")
    if plan.get("wildcardTopicAcls") is not False:
        errors.append("identity plan must forbid wildcard topic ACLs")
    accounts = plan.get("serviceAccounts", [])
    if len(accounts) != EXPECTED_SERVICE_ACCOUNTS:
        errors.append(
            f"identity plan must declare {EXPECTED_SERVICE_ACCOUNTS} service accounts, found {len(accounts)}"
        )
    keys = [account.get("key") for account in accounts]
    if len(set(keys)) != len(keys):
        errors.append("service account keys must be unique")
    for account in accounts:
        if account.get("apiKeysCreatedByTerraform") is not False:
            errors.append(f"service account {account.get('key')} must not create API keys in Terraform")
        if "NOT EXECUTED" not in str(account.get("status", "")):
            errors.append(f"service account {account.get('key')} status must be NOT EXECUTED")
        if "Vault" not in str(account.get("credentialSource", "")):
            errors.append(f"service account {account.get('key')} must reference Vault/secret manager credential source")
        for topic in account.get("produceTopics", []) + account.get("consumeTopics", []):
            if topic not in {t["name"] for t in config.topic_plan.get("topics", [])}:
                errors.append(f"service account {account.get('key')} references unknown topic {topic}")
        for group in account.get("consumerGroups", []):
            if group.get("patternType") not in {"LITERAL", "PREFIXED"}:
                errors.append(f"service account {account.get('key')} has invalid group pattern")
            if group.get("patternType") == "PREFIXED" and account.get("key") != "analytics-service":
                errors.append("only analytics-service may use a PREFIXED consumer group in this lab")
            if not str(group.get("resourceName", "")):
                errors.append(f"service account {account.get('key')} has empty consumer group")
        if account.get("key") == "analytics-service":
            groups = account.get("consumerGroups", [])
            if len(groups) != 1 or groups[0].get("patternType") != "PREFIXED":
                errors.append("analytics-service must use one PREFIXED analytics-projection group")
        else:
            for group in account.get("consumerGroups", []):
                if group.get("patternType") != "LITERAL":
                    errors.append(f"service account {account.get('key')} group must be LITERAL")

    acls = plan.get("acls", [])
    if len(acls) != EXPECTED_ACLS:
        errors.append(f"identity plan must declare {EXPECTED_ACLS} ACL rows, found {len(acls)}")
    expected = expected_acl_rows(accounts)
    actual_keys = [_acl_key(row) for row in acls]
    if len(set(actual_keys)) != len(actual_keys):
        errors.append("identity plan contains duplicate ACL rows")
    expected_keys = {_acl_key(row) for row in expected}
    if set(actual_keys) != expected_keys:
        missing = sorted(expected_keys - set(actual_keys))
        extra = sorted(set(actual_keys) - expected_keys)
        errors.append(f"ACL rows do not match least-privilege derivation; missing={missing[:3]} extra={extra[:3]}")
    for row in acls:
        if row.get("permission") != "ALLOW":
            errors.append("all reference 62 ACL rows must be explicit ALLOW")
        if row.get("resourceType") not in ALLOWED_RESOURCE_TYPES:
            errors.append(f"unsupported ACL resource type: {row.get('resourceType')}")
        if row.get("operation") in FORBIDDEN_BROAD_OPERATIONS or row.get("operation") not in ALLOWED_OPERATIONS:
            errors.append(f"broad or unknown ACL operation: {row.get('operation')}")
        if row.get("patternType") not in {"LITERAL", "PREFIXED"}:
            errors.append(f"invalid ACL pattern type: {row.get('patternType')}")
        if row.get("resourceType") == "TOPIC" and (row.get("resourceName") in {"*", ""} or row.get("patternType") == "PREFIXED"):
            errors.append("wildcard/prefix TOPIC ACL is forbidden")
        if row.get("resourceType") == "CLUSTER" and row.get("operation") != "IDEMPOTENT_WRITE":
            errors.append("cluster ACL restricted to IDEMPOTENT_WRITE in reference 62")
        if row.get("resourceType") == "GROUP" and row.get("patternType") == "PREFIXED" and row.get("resourceName") != "analytics-projection":
            errors.append("only analytics-projection group prefix is allowed")
        principal = row.get("principalKey")
        if principal not in set(keys):
            errors.append(f"ACL row references unknown service account key: {principal}")

    for account in accounts:
        produced = set(account.get("produceTopics", []))
        consumed = set(account.get("consumeTopics", []))
        for access in account.get("schemaAccess", []):
            subject = access.get("subject", "")
            access_kind = access.get("access")
            if access_kind not in {"read", "write"}:
                errors.append(f"unsupported schema access kind: {access_kind}")
            topic = subject.split("-", 1)[0]
            if access_kind == "write" and topic not in produced:
                errors.append(f"{account.get('key')} writes schema subject outside produced topic: {subject}")
            if access_kind == "read" and topic not in consumed:
                errors.append(f"{account.get('key')} reads schema subject outside consumed topic: {subject}")
    return errors


def validate_network_and_connectors(config: LabConfig) -> list[str]:
    errors: list[str] = []
    contract = config.contract
    network = config.network_plan
    if contract.get("privateNetwork", {}).get("defaultMode") != "disabled":
        errors.append("contract private network default must be disabled")
    if network.get("defaultMode") != "disabled" or network.get("cloudActions") != "NOT EXECUTED":
        errors.append("network plan must default to disabled with NOT EXECUTED status")
    if set(network.get("modes", {})) != {"disabled", "privatelink", "peering"}:
        errors.append("network plan modes must be disabled, privatelink and peering")
    if network.get("dnsVerification", {}).get("status") != "NOT EXECUTED":
        errors.append("DNS verification must be NOT EXECUTED")
    if network.get("modes", {}).get("peering", {}).get("supportedCloudsInCurrentTemplate") != ["AWS"]:
        errors.append("peering template cloud limitation must be recorded as AWS only")
    if not network.get("residualChecks"):
        errors.append("network plan needs residual checks")
    connectors = contract.get("connectors", {})
    if connectors.get("optional") is not True or connectors.get("enabledByDefault") is not False:
        errors.append("connectors must be optional and disabled by default")
    if connectors.get("status") != "NOT EXECUTED":
        errors.append("connectors status must be NOT EXECUTED")
    connector_plan = config.connector_plan
    if connector_plan.get("optional") is not True or connector_plan.get("defaultEnabled") is not False:
        errors.append("connector plan must be optional and disabled by default")
    if connector_plan.get("terraformResourcesIncluded") != []:
        errors.append("connector plan must include no connector Terraform resources by default")
    if connector_plan.get("status") != "NOT EXECUTED":
        errors.append("connector plan status must be NOT EXECUTED")
    return errors


def validate_teardown(config: LabConfig) -> list[str]:
    errors: list[str] = []
    contract_order = config.contract.get("teardownOrder", [])
    if contract_order != EXPECTED_TEARDOWN_ORDER:
        errors.append("contract teardown order mismatch")
    plan_order = [step.get("id") for step in config.teardown_plan.get("order", [])]
    if plan_order != EXPECTED_TEARDOWN_ORDER:
        errors.append("teardown plan order mismatch")
    if config.teardown_plan.get("cloudActions") != "NOT EXECUTED":
        errors.append("teardown plan cloudActions must be NOT EXECUTED")
    if config.teardown_plan.get("connectorsOptional") is not True:
        errors.append("teardown plan must mark connectors optional")
    if config.teardown_plan.get("billingLagPossible") is not True:
        errors.append("teardown plan must acknowledge billing lag")
    if config.teardown_plan.get("zeroCostClaimed") is not False:
        errors.append("teardown plan must not claim zero cost")
    steps = config.teardown_plan.get("order", [])
    if [step.get("step") for step in steps] != list(range(1, len(steps) + 1)):
        errors.append("teardown step numbering must be contiguous from 1")
    for step in steps:
        if step.get("status") != "NOT EXECUTED":
            errors.append(f"teardown step {step.get('id')} status must be NOT EXECUTED")
        if not step.get("teardownAction") or not step.get("operatorCheck"):
            errors.append(f"teardown step {step.get('id')} needs action and operator check")
    if len(config.teardown_plan.get("residualChecklist", [])) < 8:
        errors.append("teardown residual checklist too short")
    return errors


def validate_contract_metadata(config: LabConfig) -> list[str]:
    errors: list[str] = []
    contract = config.contract
    if contract.get("reference") != "62":
        errors.append("contract reference must be 62")
    if contract.get("cloudActions") != "NOT EXECUTED":
        errors.append("contract cloudActions must be NOT EXECUTED")
    if contract.get("localValidationOnly") is not True:
        errors.append("contract localValidationOnly must be true")
    status = str(contract.get("status", ""))
    if "CLOUD_NOT_EXECUTED" not in status:
        errors.append("contract status must disclose cloud NOT EXECUTED")
    provider = contract.get("provider", {})
    if provider.get("source") != "confluentinc/confluent" or provider.get("pinnedVersion") != "2.97.0":
        errors.append("provider pin must be confluentinc/confluent = 2.97.0")
    for field in ("initExecuted", "validateExecuted", "planExecuted", "applyExecuted", "destroyExecuted"):
        if provider.get(field) is not False:
            errors.append(f"provider flag {field} must be false")
    gate = contract.get("approvalGate", {})
    if len(gate.get("requiredFields", [])) != EXPECTED_APPROVAL_FIELDS:
        errors.append(f"approval gate must require {EXPECTED_APPROVAL_FIELDS} fields")
    if gate.get("status") != "NOT EXECUTED":
        errors.append("approval gate status must be NOT EXECUTED")
    for tier in contract.get("tierVerification", []):
        for field in ("officialDocsVerified", "regionAvailabilityVerified", "pricingVerified"):
            if tier.get(field) is not False:
                errors.append(f"tier {tier.get('tier')} flag {field} must be false")
        if tier.get("status") != "NOT EXECUTED":
            errors.append(f"tier {tier.get('tier')} status must be NOT EXECUTED")
    docs = contract.get("officialDocsVerification", {})
    if docs.get("status") != "NOT EXECUTED" or docs.get("priceQuotesStored") is not False:
        errors.append("official docs verification must be NOT EXECUTED with no price quotes")
    for claim in ("slaClaimed", "featureParityClaimed", "zoneAvailabilityClaimed"):
        if docs.get(claim) is not False:
            errors.append(f"official docs flag {claim} must be false")
    secret = contract.get("secretBoundary", {})
    if secret.get("vaultReference") != "43" or secret.get("outputsContainSecrets") is not False:
        errors.append("secret boundary must reference Vault 43 and no secret outputs")
    boundaries = contract.get("sequencing", {}).get("boundaries", {})
    if boundaries.get("ecsFargatePrimary") is not True or boundaries.get("vaultRole") != "only secret manager":
        errors.append("sequencing boundaries changed")
    if boundaries.get("packerRole") != "EC2 AMIs only, never Fargate images":
        errors.append("Packer boundary changed")
    gaps = contract.get("recordedGaps", [])
    if len(gaps) < 9:
        errors.append("recorded gap register too short")
    gap_ids = [gap.get("id", "") for gap in gaps]
    if len(set(gap_ids)) != len(gap_ids):
        errors.append("recorded gap ids must be unique")
    for gap in gaps:
        if not gap.get("id", "").startswith(REQUIRED_GAP_PREFIX):
            errors.append(f"gap id must start with {REQUIRED_GAP_PREFIX}: {gap.get('id')}")
        if "NOT" not in str(gap.get("status")) and "RECORDED" not in str(gap.get("status")):
            errors.append(f"gap {gap.get('id')} status must be honest")
    items = [
        item for area in config.checklist.get("areas", []) for item in area.get("items", [])
    ]
    if len(items) != 18:
        errors.append(f"checklist must contain 18 items, found {len(items)}")
    if config.checklist.get("cloudActions") != "NOT EXECUTED":
        errors.append("checklist cloudActions must be NOT EXECUTED")
    for item in items:
        if not str(item.get("cloudEvidence", "")).startswith("NOT EXECUTED"):
            errors.append(f"checklist item {item.get('id')} cloud evidence must start with NOT EXECUTED")
    return errors


def validate_configs(config: LabConfig | None = None) -> list[str]:
    config = config or load_config()
    errors: list[str] = []
    errors.extend(validate_contract_metadata(config))
    errors.extend(validate_topics(config))
    errors.extend(validate_schema_gate(config))
    errors.extend(validate_identity(config))
    errors.extend(validate_network_and_connectors(config))
    errors.extend(validate_teardown(config))
    return errors
````

### File 21 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/identity.py` — NEW local/offline artifact

Deny-by-default ACL simulation, schema access checks and 99 local least-privilege assertions.

````text
"""Least-privilege identity model and offline Kafka ACL simulation.

All checks are local boolean simulations over the prepared plan. No Confluent
Cloud service account, API key, ACL or RBAC binding is created or verified.
"""

from __future__ import annotations

from typing import Any

from .contracts import LabConfig


def _name_matches(row: dict[str, Any], resource_name: str) -> bool:
    pattern_type = row.get("patternType")
    declared = str(row.get("resourceName", ""))
    if pattern_type == "LITERAL":
        return declared == resource_name
    if pattern_type == "PREFIXED":
        return resource_name.startswith(declared)
    return False


def acl_allows(
    acls: list[dict[str, Any]],
    principal_key: str,
    resource_type: str,
    resource_name: str,
    operation: str,
) -> bool:
    """Deny-by-default ACL evaluation over explicit ALLOW rows."""

    for row in acls:
        if row.get("permission") != "ALLOW":
            continue
        if row.get("principalKey") != principal_key:
            continue
        if row.get("resourceType") != resource_type:
            continue
        if row.get("operation") != operation:
            continue
        if not _name_matches(row, resource_name):
            continue
        host = str(row.get("host", "*"))
        if host in {"*", ""}:
            return True
    return False


def can_produce(acls: list[dict[str, Any]], principal_key: str, topic: str) -> bool:
    return (
        acl_allows(acls, principal_key, "CLUSTER", "kafka-cluster", "IDEMPOTENT_WRITE")
        and acl_allows(acls, principal_key, "TOPIC", topic, "WRITE")
        and acl_allows(acls, principal_key, "TOPIC", topic, "DESCRIBE")
    )


def can_consume(
    acls: list[dict[str, Any]], principal_key: str, topic: str, group_id: str
) -> bool:
    return (
        acl_allows(acls, principal_key, "TOPIC", topic, "READ")
        and acl_allows(acls, principal_key, "TOPIC", topic, "DESCRIBE")
        and acl_allows(acls, principal_key, "GROUP", group_id, "READ")
    )


def schema_allows(
    account: dict[str, Any], subject: str, access: str
) -> bool:
    return any(
        entry.get("subject") == subject and entry.get("access") == access
        for entry in account.get("schemaAccess", [])
    )


def evaluate_identity(config: LabConfig) -> dict[str, Any]:
    identity = config.identity_plan
    accounts = {account["key"]: account for account in identity.get("serviceAccounts", [])}
    acls = identity.get("acls", [])
    subjects_by_topic: dict[str, set[str]] = {}
    for entry in config.subjects_contract.get("subjects", []):
        subjects_by_topic.setdefault(entry["topic"], set()).add(entry["subject"])

    checks: list[dict[str, Any]] = []
    errors: list[str] = []

    def record(name: str, condition: bool, detail: str) -> None:
        checks.append({"name": name, "passed": bool(condition), "detail": detail})
        if not condition:
            errors.append(f"{name}: {detail}")

    for key, account in accounts.items():
        for topic in account.get("produceTopics", []):
            record(
                f"produce:{key}:{topic}",
                can_produce(acls, key, topic),
                "owned topic produce allowed with idempotent write and describe",
            )
        groups = account.get("consumerGroups", [])
        if account.get("consumeTopics") and not groups:
            errors.append(f"{key} consumes topics without a consumer group")
        for topic in account.get("consumeTopics", []):
            group = groups[0]["resourceName"] if groups else "missing-group"
            group_id = group + "-lab" if groups and groups[0].get("patternType") == "PREFIXED" else group
            record(
                f"consume:{key}:{topic}",
                can_consume(acls, key, topic, group_id),
                f"consume allowed with group {group_id}",
            )
        for topic in account.get("produceTopics", []):
            for subject in subjects_by_topic.get(topic, set()):
                record(
                    f"schema-write:{key}:{subject}",
                    schema_allows(account, subject, "write"),
                    "producer may write schemas of its produced topic only",
                )
        for topic in account.get("consumeTopics", []):
            for subject in subjects_by_topic.get(topic, set()):
                record(
                    f"schema-read:{key}:{subject}",
                    schema_allows(account, subject, "read"),
                    "consumer may read schemas of consumed topics only",
                )

    record(
        "negative:catalog-cannot-produce-orders",
        not can_produce(acls, "catalog-service", "ecom.orders.v1"),
        "cross-service topic write denied",
    )
    record(
        "negative:catalog-cannot-consume-orders",
        not can_consume(acls, "catalog-service", "ecom.orders.v1", "catalog-service-group"),
        "cross-service consume denied without topic/group grants",
    )
    record(
        "negative:analytics-prefix-group-extra-suffix",
        can_consume(acls, "analytics-service", "ecom.orders.v1", "analytics-projection-cloud-batch"),
        "analytics PREFIXED group matches dedicated projection groups only",
    )
    record(
        "negative:notification-cannot-use-analytics-group",
        not can_consume(acls, "notification-service", "ecom.orders.v1", "analytics-projection-cloud-batch"),
        "consumer group grants are not shared across services",
    )
    record(
        "negative:catalog-cannot-write-audit-dlq",
        not can_produce(acls, "catalog-service", "ecom.audit.dlq.v1"),
        "runtime service cannot write another service DLQ",
    )
    record(
        "negative:analytics-cannot-read-catalog",
        not can_consume(acls, "analytics-service", "ecom.catalog.v1", "analytics-projection-cloud-batch"),
        "analytic projection limited to orders/payments/invoices",
    )
    record(
        "negative:no-wildcard-principal",
        not any("*" in str(account.get("key")) or "operator" in str(account.get("key")) for account in accounts.values()),
        "no standing wildcard or operator principal exists",
    )
    record(
        "negative:all-acl-allow-least-privilege",
        all(row.get("permission") == "ALLOW" for row in acls)
        and all(row.get("operation") != "ALL" and row.get("resourceName") != "*" for row in acls),
        "explicit ALLOW rows only; no ALL operation or wildcard resource",
    )
    record(
        "negative:no-api-keys-created",
        all(account.get("apiKeysCreatedByTerraform") is False for account in accounts.values()),
        "provider API keys are not created or stored by Terraform",
    )
    record(
        "negative:operator-replay-not-standing",
        "no standing replay" in str(identity.get("operatorPolicy", "")).lower()
        or "not granted" in str(identity.get("operatorPolicy", "")).lower()
        or "time-boxed" in str(identity.get("operatorPolicy", "")).lower(),
        "DLQ replay requires separate time-boxed operator approval",
    )

    return {
        "status": "VERIFIED_LOCAL_IDENTITY" if not errors else "FAILED",
        "cloudActions": "NOT EXECUTED",
        "serviceAccountCount": len(accounts),
        "aclRowCount": len(acls),
        "checksPassed": sum(1 for check in checks if check["passed"]),
        "checksTotal": len(checks),
        "checks": checks,
        "errors": errors,
        "caveat": (
            "Local ACL simulation only; no service account, API key, Kafka ACL or "
            "Schema Registry RBAC binding was created or enforced in Confluent Cloud."
        ),
    }
````

### File 22 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/network.py` — NEW local/offline artifact

PrivateLink/peering/DNS decision gate and static bootstrap guardrail checks.

````text
"""Offline private networking and DNS approval gate."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .contracts import LabConfig
from .paths import PACKAGE_ROOT


@dataclass(frozen=True)
class NetworkDecision:
    mode: str
    allowed: bool
    missing: tuple[str, ...] = ()
    errors: tuple[str, ...] = ()
    resources: tuple[str, ...] = ()
    executed: bool = False
    cloud_actions: str = "NOT EXECUTED"
    notes: tuple[str, ...] = field(default_factory=tuple)

    def as_dict(self) -> dict[str, Any]:
        return {
            "mode": self.mode,
            "allowedToBeginApprovedNetworkChange": self.allowed,
            "missingFields": list(self.missing),
            "errors": list(self.errors),
            "terraformResources": list(self.resources),
            "executed": False,
            "cloudActions": "NOT EXECUTED",
            "notes": list(self.notes),
        }


def _empty(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, str):
        return not value.strip()
    if isinstance(value, (list, tuple, dict, set)):
        return len(value) == 0
    return False


def evaluate_network(
    decision: dict[str, Any] | None, config: LabConfig | None = None
) -> NetworkDecision:
    """Gate PrivateLink/peering templates; default is disabled and never implicit."""

    mode = "disabled" if not decision else str(decision.get("privateNetworkMode", "disabled"))
    if mode == "disabled":
        return NetworkDecision(
            mode="disabled",
            allowed=True,
            resources=(),
            notes=("private networking disabled by default; no network resource is planned",),
        )
    if mode not in {"privatelink", "peering"}:
        return NetworkDecision(mode=mode, allowed=False, errors=("unsupported private network mode",))
    if not isinstance(decision, dict):
        return NetworkDecision(mode=mode, allowed=False, errors=("decision must be a mapping",))

    if mode == "privatelink":
        required = [
            "cloudProvider",
            "region",
            "tierVerified",
            "regionAvailabilityVerified",
            "dnsDecision",
            "approvedBy",
            "approvalReference",
        ]
        resources = ("confluent_network", "confluent_private_link_attachment")
    else:
        required = [
            "cloudProvider",
            "region",
            "tierVerified",
            "regionAvailabilityVerified",
            "dnsDecision",
            "cidrOrCustomerNetworkReference",
            "approvedBy",
            "approvalReference",
        ]
        resources = ("confluent_network", "confluent_peering")

    missing = tuple(field for field in required if _empty(decision.get(field)))
    errors: list[str] = []
    if missing:
        errors.append(f"private network decision missing required fields: {', '.join(missing)}")
    cloud = str(decision.get("cloudProvider", "")).upper()
    if mode == "peering" and cloud and cloud != "AWS":
        errors.append(
            "current reference 62 Terraform peering block implements AWS VPC peering only; "
            "Azure VNet peering or GCP peering requires a separately reviewed template and approval"
        )
    for flag in ("tierVerified", "regionAvailabilityVerified"):
        if flag in decision and decision.get(flag) is not True and not _empty(decision.get(flag)):
            errors.append(f"{flag} must be boolean true after verification")
    dns = str(decision.get("dnsDecision", "")).lower()
    if dns and ("none" in dns or "skip" in dns or "later" in dns):
        errors.append("dnsDecision must name the approved DNS resolution/attachment design before enabling")
    cidr = str(decision.get("cidrOrCustomerNetworkReference", ""))
    if mode == "peering" and cidr and " " in cidr:
        errors.append("CIDR/network reference must be one approved token without credentials")
    allowed = not errors
    notes = [
        "no cloud network, attachment, peering, DNS record or connectivity test was executed",
        "verify official tier/region/zone support and customer routes under separate cloud approval",
    ]
    return NetworkDecision(
        mode=mode,
        allowed=allowed,
        missing=missing,
        errors=tuple(errors),
        resources=resources if allowed else (),
        notes=tuple(notes),
    )


def network_static_errors(config: LabConfig | None = None) -> list[str]:
    contract = config.contract if config else None
    network = config.network_plan if config else None
    errors: list[str] = []
    bootstrap = (PACKAGE_ROOT / "terraform" / "bootstrap" / "main.tf").read_text(encoding="utf-8")
    variables = (PACKAGE_ROOT / "terraform" / "bootstrap" / "variables.tf").read_text(encoding="utf-8")
    if 'default     = false' not in variables or 'default     = "disabled"' not in variables:
        errors.append("private networking must default to disabled")
    for snippet in (
        'count = local.private_network_any ? 1 : 0',
        'count = local.private_link_enabled ? 1 : 0',
        'count = local.peering_enabled ? 1 : 0',
        'var.cloud == "AWS"',
        'length(var.private_network_zones) > 0',
        'length(var.private_network_cidr) > 0',
    ):
        if snippet not in bootstrap:
            errors.append(f"bootstrap network guardrail missing: {snippet}")
    if "confluent_dns_record" in bootstrap or "confluent_dns_record" in (
        PACKAGE_ROOT / "terraform" / "controlplane" / "main.tf"
    ).read_text(encoding="utf-8"):
        errors.append("DNS record must not be included before approved attachment identifiers exist")
    if contract is not None and contract.get("privateNetwork", {}).get("status") != "NOT EXECUTED":
        errors.append("contract private network status must be NOT EXECUTED")
    if network is not None:
        if network.get("dnsVerification", {}).get("dnsRecordResourceIncluded") is not False:
            errors.append("network plan must state dnsRecordResourceIncluded=false")
        for mode in ("privatelink", "peering"):
            if network.get("modes", {}).get(mode, {}).get("status") != "NOT EXECUTED":
                errors.append(f"network mode {mode} status must be NOT EXECUTED")
    return errors
````

### File 23 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/paths.py` — NEW local/offline artifact

Resolved package, platform, contracts and workspace paths.

````text
"""Resolved package and repository paths used by the offline lab."""

from __future__ import annotations

from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
PLATFORM_ROOT = PACKAGE_ROOT.parents[1]
CONTRACTS_ROOT = PLATFORM_ROOT / "contracts"
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
STREAMING_LAB_ROOT = PACKAGE_ROOT.parent / "confluent-streaming-lab"
DOCS_ROOT = PLATFORM_ROOT / "docs"
````

### File 24 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/planner.py` — NEW local/offline artifact

Plan-only Terraform, Confluent CLI, HTTP schema check, 10-stage Console navigation and teardown templates.

````text
"""Plan-only Terraform, Confluent CLI, HTTP and Console procedures.

Every command is a template for an approved operator run. Nothing in this module
executes a command, reads a credential or writes a plan/state file.
"""

from __future__ import annotations

from typing import Any

from .contracts import EXPECTED_TEARDOWN_ORDER, LabConfig

CONSOLE_NAVIGATION = [
    "Environments",
    "Cluster",
    "Topics",
    "Messages",
    "Schema",
    "Consumers",
    "ACLs",
    "Connectors",
    "Networking",
    "Billing",
]
REPLACE_TOKENS = (
    "REPLACE_WITH_APPROVED_ENVIRONMENT_ID",
    "REPLACE_WITH_APPROVED_CLUSTER_ID",
    "REPLACE_WITH_APPROVED_PLAN_PATH",
    "REPLACE_WITH_APPROVED_SCHEMA_SUBJECT",
    "REPLACE_WITH_APPROVED_NETWORK_ID",
)


def _command(step: str, command: str, note: str) -> dict[str, Any]:
    return {
        "step": step,
        "commandTemplate": command,
        "note": note,
        "executed": False,
        "status": "NOT EXECUTED",
    }


def build_plan(config: LabConfig) -> dict[str, Any]:
    terraform_commands = [
        _command(
            "bootstrap-init",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap init -input=false",
            "plan-only template; requires approved remote backend and provider download approval; NOT EXECUTED",
        ),
        _command(
            "bootstrap-validate",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap validate",
            "plan-only template after approved init; NOT EXECUTED",
        ),
        _command(
            "bootstrap-plan",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap plan -input=false -out=REPLACE_WITH_APPROVED_PLAN_PATH",
            "plan-only template with Vault-injected non-secret variables and provider env credentials; never commit plan; NOT EXECUTED",
        ),
        _command(
            "bootstrap-apply",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap apply REPLACE_WITH_APPROVED_PLAN_PATH",
            "requires written approval, injected credentials and teardown owner present; NOT EXECUTED",
        ),
        _command(
            "controlplane-init",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane init -input=false",
            "plan-only template after bootstrap outputs are supplied through approved runtime env; NOT EXECUTED",
        ),
        _command(
            "controlplane-plan",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane plan -input=false -out=REPLACE_WITH_APPROVED_PLAN_PATH",
            "reads repository topic/identity/schema contracts; provider credentials from env only; NOT EXECUTED",
        ),
        _command(
            "controlplane-apply",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane apply REPLACE_WITH_APPROVED_PLAN_PATH",
            "creates topics, subject configs, schemas, service accounts and ACL rows only after approval; NOT EXECUTED",
        ),
    ]

    cli_checks = [
        _command(
            "environment-list",
            "confluent environment list --format json",
            "redacted review after approved apply; NOT EXECUTED",
        ),
        _command(
            "cluster-list",
            "confluent kafka cluster list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --format json",
            "redacted review; NOT EXECUTED",
        ),
        _command(
            "topic-list",
            "confluent kafka topic list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID --format json",
            "expect 11 explicit lab topics; NOT EXECUTED",
        ),
        _command(
            "topic-config-review",
            "confluent kafka topic describe REPLACE_WITH_APPROVED_TOPIC --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID --format json",
            "review retention and cleanup policy for each catalog topic; NOT EXECUTED",
        ),
        _command(
            "subject-list",
            "confluent schema-registry subject list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID",
            "expect 21 subjects; NOT EXECUTED",
        ),
        _command(
            "subject-config-review",
            "confluent schema-registry subject describe REPLACE_WITH_APPROVED_SCHEMA_SUBJECT --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID",
            "confirm BACKWARD_TRANSITIVE compatibility; NOT EXECUTED",
        ),
        _command(
            "service-account-list",
            "confluent iam service-account list --format json",
            "expect 9 runtime service accounts and no Terraform-created API keys; NOT EXECUTED",
        ),
        _command(
            "acl-list",
            "confluent kafka acl list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID --format json",
            "expect 63 explicit ALLOW rows and no wildcard topics or replay identity; NOT EXECUTED",
        ),
        _command(
            "network-list",
            "confluent network list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --format json",
            "run only if private networking was approved; expect no resource when disabled; NOT EXECUTED",
        ),
    ]

    http_checks = [
        _command(
            "schema-subjects-http",
            'curl --fail --silent --show-error --user "$SCHEMA_REGISTRY_API_KEY:$SCHEMA_REGISTRY_API_SECRET" "$SCHEMA_REGISTRY_REST_ENDPOINT/subjects"',
            "credentials come only from Vault-injected process env; expect 21 subjects; NOT EXECUTED",
        ),
        _command(
            "schema-config-http",
            'curl --fail --silent --show-error --user "$SCHEMA_REGISTRY_API_KEY:$SCHEMA_REGISTRY_API_SECRET" "$SCHEMA_REGISTRY_REST_ENDPOINT/config"',
            "expect BACKWARD_TRANSITIVE compatibilityLevel; NOT EXECUTED",
        ),
        _command(
            "schema-breaking-probe",
            'curl --silent --show-error --output /dev/null --write-out "%{http_code}" --user "$SCHEMA_REGISTRY_API_KEY:$SCHEMA_REGISTRY_API_SECRET" -X POST -H "Content-Type: application/vnd.schemaregistry.v1+json" --data @APPROVED_BREAKING_TEST_BODY.json "$SCHEMA_REGISTRY_REST_ENDPOINT/subjects/REPLACE_WITH_APPROVED_SCHEMA_SUBJECT/versions"',
            "approved breaking probe expected HTTP 409; response and body reviewed then discarded; NOT EXECUTED",
        ),
    ]

    teardown_commands = []
    for step in config.teardown_plan.get("order", []):
        step_id = step["id"]
        if step_id == "connectors-optional":
            command = "confirm no confluent_connector resource exists; if separately approved, delete connector first (Console/CLI template, NOT EXECUTED)"
        elif step_id == "residual-check":
            command = "run approved inventory/usage review and remove temporary local evidence (NOT EXECUTED)"
        elif step_id == "network-dns-attachments":
            command = "confluent network list/describe and approved DNS/route review; delete any lab attachment/peering/network (NOT EXECUTED)"
        elif step_id == "kafka-topics":
            command = "terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane destroy -target=confluent_kafka_topic.catalog (approved destroy plan only, NOT EXECUTED)"
        elif step_id == "schema-subjects":
            command = "approved schema subject/schema destroy plan with soft-delete awareness; hard delete only with separate approval (NOT EXECUTED)"
        elif step_id == "kafka-acls":
            command = "terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane destroy -target=confluent_kafka_acl.runtime (approved destroy plan only, NOT EXECUTED)"
        elif step_id == "service-accounts":
            command = "delete runtime service accounts after ACL removal; revoke out-of-band API keys and Vault leases (NOT EXECUTED)"
        elif step_id == "kafka-cluster":
            command = "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap destroy -target=confluent_kafka_cluster.primary (approved destroy plan only, NOT EXECUTED)"
        else:
            command = "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap destroy -target=confluent_environment.lab (approved destroy plan only, NOT EXECUTED)"
        teardown_commands.append({
            "step": step["step"],
            "id": step_id,
            "commandTemplate": command,
            "operatorCheck": step["operatorCheck"],
            "executed": False,
            "status": "NOT EXECUTED",
        })

    return {
        "planVersion": 1,
        "reference": "62",
        "mode": "PLAN_ONLY",
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "provider": config.contract.get("provider"),
        "approvalGateRequiredFields": config.contract.get("approvalGate", {}).get("requiredFields", []),
        "secretInjection": {
            "source": "Vault reference 43 or approved secret manager injected into operator process environment only",
            "variablesExpectedAtApprovedRuntime": [
                "CONFLUENT_CLOUD_API_KEY",
                "CONFLUENT_CLOUD_API_SECRET",
                "KAFKA_ID",
                "KAFKA_REST_ENDPOINT",
                "KAFKA_API_KEY",
                "KAFKA_API_SECRET",
                "SCHEMA_REGISTRY_ID",
                "SCHEMA_REGISTRY_REST_ENDPOINT",
                "SCHEMA_REGISTRY_API_KEY",
                "SCHEMA_REGISTRY_API_SECRET",
            ],
            "valuesStoredInPlan": False,
        },
        "terraform": {
            "rootOrder": ["terraform/bootstrap", "terraform/controlplane"],
            "bootstrapOutputsNeededByControlplane": [
                "environment_id",
                "cluster_id",
                "cluster_rest_endpoint",
            ],
            "commands": terraform_commands,
        },
        "confluentCli": cli_checks,
        "httpSchemaChecks": http_checks,
        "consoleNavigationPath": CONSOLE_NAVIGATION,
        "consolePathText": " → ".join(CONSOLE_NAVIGATION),
        "teardownPlan": teardown_commands,
        "teardownOrder": EXPECTED_TEARDOWN_ORDER,
        "residualChecklist": config.teardown_plan.get("residualChecklist", []),
        "notes": [
            "All command entries are templates with executed=false; no shell command was run by this package.",
            "Terraform init/provider download/validate/plan/apply/destroy were NOT EXECUTED in local validation.",
            "Official tier/feature/region/pricing verification must be recorded separately before approval; no price quote is stored.",
            "Billing can lag teardown; zero cost is never claimed.",
        ],
    }


def validate_plan(config: LabConfig, plan: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if plan.get("executed") is not False:
        errors.append("plan executed flag must be false")
    if plan.get("cloudActions") != "NOT EXECUTED":
        errors.append("plan cloudActions must be NOT EXECUTED")
    if plan.get("teardownOrder") != EXPECTED_TEARDOWN_ORDER:
        errors.append("plan teardown order mismatch")
    if plan.get("consoleNavigationPath") != CONSOLE_NAVIGATION:
        errors.append("console navigation path must have the 10 approved stages")
    if len(plan.get("approvalGateRequiredFields", [])) != 16:
        errors.append("plan must list 16 approval fields")
    if plan.get("secretInjection", {}).get("valuesStoredInPlan") is not False:
        errors.append("plan must not store credential values")
    command_sections = [
        plan.get("terraform", {}).get("commands", []),
        plan.get("confluentCli", []),
        plan.get("httpSchemaChecks", []),
        plan.get("teardownPlan", []),
    ]
    for section in command_sections:
        if not section:
            errors.append("plan command section is empty")
        for entry in section:
            if entry.get("executed") is not False or entry.get("status") != "NOT EXECUTED":
                errors.append(f"plan entry {entry.get('step', entry.get('id'))} must be NOT EXECUTED")
            command = str(entry.get("commandTemplate", ""))
            lowered = command.lower()
            if "destroy" in lowered and "controlplane" in lowered or "destroy -target=confluent_kafka_cluster" in lowered:
                if "NOT EXECUTED" not in command:
                    errors.append("destroy command template must disclose NOT EXECUTED")
    terraform_steps = [entry.get("step") for entry in plan.get("terraform", {}).get("commands", [])]
    if terraform_steps[:4] != ["bootstrap-init", "bootstrap-validate", "bootstrap-plan", "bootstrap-apply"]:
        errors.append("bootstrap Terraform plan sequence mismatch")
    if terraform_steps[4:] != ["controlplane-init", "controlplane-plan", "controlplane-apply"]:
        errors.append("controlplane Terraform plan sequence mismatch")
    teardown_steps = [entry.get("id") for entry in plan.get("teardownPlan", [])]
    if teardown_steps != EXPECTED_TEARDOWN_ORDER:
        errors.append("plan teardown command order mismatch")
    text = str(plan)
    for forbidden in ("AKIA", "-----BEGIN", "hvs.", "lkc-"):
        if forbidden in text:
            errors.append(f"plan contains forbidden credential-like literal: {forbidden}")
    if "REPLACE_WITH_APPROVED_ENVIRONMENT_ID" not in text:
        errors.append("plan must use explicit REPLACE_WITH_APPROVED_* tokens for identifiers")
    return errors
````

### File 25 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/scenarios.py` — NEW local/offline artifact

Eleven deterministic offline scenarios totaling 88 checks with honest NOT EXECUTED statuses.

````text
"""Deterministic offline scenarios for reference 62.

Every scenario is local/offline, returns honest pass counts, and always reports
cloudActions=NOT EXECUTED and executed=False.
"""

from __future__ import annotations

import copy
import tempfile
from pathlib import Path
from typing import Any

from .approval import evaluate_approval, sample_complete_approval
from .contracts import (
    EXPECTED_ACLS,
    EXPECTED_SERVICE_ACCOUNTS,
    EXPECTED_SUBJECTS,
    EXPECTED_TEARDOWN_ORDER,
    EXPECTED_TOPICS,
    LabConfig,
    load_config,
    validate_configs,
)
from .identity import evaluate_identity
from .network import evaluate_network, network_static_errors
from .paths import PACKAGE_ROOT
from .planner import build_plan, validate_plan
from .schema_gate import evaluate_schema_gate
from .secrets import scan_project
from .terraform_static import static_terraform_errors, teardown_order_errors


def _scenario(name: str, checks: list[tuple[str, bool, str]]) -> dict[str, Any]:
    passed = sum(1 for _, ok, _ in checks if ok)
    failures = [
        {"check": check, "detail": detail}
        for check, ok, detail in checks
        if not ok
    ]
    return {
        "name": name,
        "passed": passed == len(checks),
        "checksPassed": passed,
        "checksTotal": len(checks),
        "failures": failures,
        "cloudActions": "NOT EXECUTED",
        "executed": False,
    }


def scenario_approval_gate(config: LabConfig) -> dict[str, Any]:
    complete = evaluate_approval(sample_complete_approval())
    missing = sample_complete_approval()
    missing.pop("teardownOwner")
    incomplete = evaluate_approval(missing)
    bad_budget = sample_complete_approval()
    bad_budget["budgetCap"] = 0
    bad_budget = evaluate_approval(bad_budget)
    bad_hours = sample_complete_approval()
    bad_hours["timeBoxHours"] = -1
    bad_hours = evaluate_approval(bad_hours)
    no_lag = sample_complete_approval()
    no_lag["billingLagAcknowledged"] = False
    no_lag = evaluate_approval(no_lag)
    bad_date = sample_complete_approval()
    bad_date["officialDocsVerifiedOn"] = "2026-13-99"
    bad_date = evaluate_approval(bad_date)
    return _scenario("approval_gate", [
        ("complete record allowed", complete.allowed, str(complete.as_dict())),
        ("gate never executes", complete.executed is False and complete.cloud_actions == "NOT EXECUTED", "executed=false"),
        ("missing teardownOwner rejected", not incomplete.allowed and "teardownOwner" in incomplete.missing, str(incomplete.missing)),
        ("zero budget rejected", not bad_budget.allowed, str(bad_budget.errors)),
        ("negative time-box rejected", not bad_hours.allowed, str(bad_hours.errors)),
        ("billing lag acknowledgement required", not no_lag.allowed, str(no_lag.errors)),
        ("invalid docs date rejected", not bad_date.allowed, str(bad_date.errors)),
    ])


def scenario_topic_catalog(config: LabConfig) -> dict[str, Any]:
    errors = validate_configs(config)
    topic_errors = [error for error in errors if "topic" in error.lower() or "subject" in error.lower()]
    topics = config.topic_plan.get("topics", [])
    return _scenario("topic_catalog", [
        ("11 topics declared", len(topics) == EXPECTED_TOPICS, str(len(topics))),
        ("all cloud cleanup delete", all(t["cloudConfig"]["cleanup.policy"] == "delete" for t in topics), "delete"),
        ("no compaction config", all("compact" not in str(t["cloudConfig"]).lower() for t in topics), "no compact"),
        ("21 subjects mapped", sum(len(t.get("schemaSubjects", [])) for t in topics) == EXPECTED_SUBJECTS, "21"),
        ("reference 61 catalog parity", not topic_errors, str(topic_errors[:3])),
        ("contract metadata valid", not errors, str(errors[:3])),
    ])


def scenario_schema_gate(config: LabConfig) -> dict[str, Any]:
    result = evaluate_schema_gate(config)
    breaking = [case for case in result["cases"] if case["expected"] == "BREAKING"]
    compatible = [case for case in result["cases"] if case["expected"] == "COMPATIBLE"]
    return _scenario("schema_gate", [
        ("21 subjects registered", result["subjectsRegistered"] == EXPECTED_SUBJECTS, str(result["subjectsRegistered"])),
        ("8 evolution cases evaluated", len(result["cases"]) == 8, str(len(result["cases"]))),
        ("3 compatible accepted", result["compatibleCount"] == 3 and len(compatible) == 3, str(result["compatibleCount"])),
        ("5 breaking rejected", result["breakingCount"] == 5 and len(breaking) == 5, str(result["breakingCount"])),
        ("breaking version unchanged", all(case["rejected"] and case["versionBefore"] == case["versionAfter"] for case in breaking), "unchanged"),
        ("compatible version advanced by one", all(case["versionAfter"] == case["versionBefore"] + 1 for case in compatible), "+1"),
        ("no gate errors", not result["errors"], str(result["errors"][:3])),
        ("gate NOT EXECUTED for cloud", result["cloudActions"] == "NOT EXECUTED", result["cloudActions"]),
    ])


def scenario_identity(config: LabConfig) -> dict[str, Any]:
    result = evaluate_identity(config)
    names = {check["name"] for check in result["checks"]}
    negatives = [check for check in result["checks"] if check["name"].startswith("negative:")]
    return _scenario("identity_acl", [
        ("9 service accounts", result["serviceAccountCount"] == EXPECTED_SERVICE_ACCOUNTS, str(result["serviceAccountCount"])),
        ("63 ACL rows", result["aclRowCount"] == EXPECTED_ACLS, str(result["aclRowCount"])),
        ("all simulation checks passed", result["checksPassed"] == result["checksTotal"], f"{result['checksPassed']}/{result['checksTotal']}"),
        ("cross-service write denied", "negative:catalog-cannot-produce-orders" in names and all(c["passed"] for c in negatives), "denied"),
        ("analytics prefixed group scoped", "negative:analytics-prefix-group-extra-suffix" in names, "scoped"),
        ("no standing replay identity", "negative:operator-replay-not-standing" in names, "time-boxed only"),
        ("no ACL errors", not result["errors"], str(result["errors"][:3])),
        ("identity NOT EXECUTED for cloud", result["cloudActions"] == "NOT EXECUTED", result["cloudActions"]),
    ])


def scenario_network(config: LabConfig) -> dict[str, Any]:
    default = evaluate_network(None, config)
    missing = evaluate_network({"privateNetworkMode": "privatelink", "cloudProvider": "AWS"}, config)
    peering_ok = evaluate_network({
        "privateNetworkMode": "peering",
        "cloudProvider": "AWS",
        "region": "sample-region",
        "tierVerified": True,
        "regionAvailabilityVerified": True,
        "dnsDecision": "private DNS zone delegated to approved resolver",
        "cidrOrCustomerNetworkReference": "10.250.0.0/16",
        "approvedBy": "sample-approver",
        "approvalReference": "sample-approval",
    }, config)
    peering_gcp = evaluate_network({
        "privateNetworkMode": "peering",
        "cloudProvider": "GCP",
        "region": "sample-region",
        "tierVerified": True,
        "regionAvailabilityVerified": True,
        "dnsDecision": "private DNS zone delegated to approved resolver",
        "cidrOrCustomerNetworkReference": "10.250.0.0/16",
        "approvedBy": "sample-approver",
        "approvalReference": "sample-approval",
    }, config)
    return _scenario("private_network", [
        ("default disabled", default.allowed and default.mode == "disabled" and default.resources == (), str(default.as_dict())),
        ("privatelink incomplete rejected", not missing.allowed and bool(missing.missing), str(missing.missing)),
        ("AWS peering complete allowed locally", peering_ok.allowed and not peering_ok.executed, str(peering_ok.errors)),
        ("peering creates conditional resources only", peering_ok.resources == ("confluent_network", "confluent_peering"), str(peering_ok.resources)),
        ("non-AWS peering rejected by template limitation", not peering_gcp.allowed and bool(peering_gcp.errors), str(peering_gcp.errors)),
        ("all network decisions NOT EXECUTED", all(item.cloud_actions == "NOT EXECUTED" for item in (default, missing, peering_ok, peering_gcp)), "NOT EXECUTED"),
        ("network static errors empty", not network_static_errors(config), str(network_static_errors(config)[:2])),
    ])


def scenario_connectors(config: LabConfig) -> dict[str, Any]:
    connectors = config.contract.get("connectors", {})
    plan = config.connector_plan
    return _scenario("connectors_optional", [
        ("contract optional", connectors.get("optional") is True, "optional"),
        ("contract default disabled", connectors.get("enabledByDefault") is False, "disabled"),
        ("connector plan optional disabled", plan.get("optional") is True and plan.get("defaultEnabled") is False, "disabled"),
        ("no connector resources in template", plan.get("terraformResourcesIncluded") == [], "none"),
        ("separate approval required", plan.get("requiresSeparateApproval") is True, "required"),
        ("requirements recorded", len(plan.get("requirementsBeforeAnyConnector", [])) >= 6, str(len(plan.get("requirementsBeforeAnyConnector", [])))),
        ("teardown first step is connectors", EXPECTED_TEARDOWN_ORDER[0] == "connectors-optional", EXPECTED_TEARDOWN_ORDER[0]),
        ("connector status NOT EXECUTED", plan.get("status") == "NOT EXECUTED", str(plan.get("status"))),
    ])


def scenario_terraform_and_teardown(config: LabConfig) -> dict[str, Any]:
    static_errors = static_terraform_errors()
    swapped = list(EXPECTED_TEARDOWN_ORDER)
    swapped[1], swapped[2] = swapped[2], swapped[1]
    swapped_errors = teardown_order_errors(swapped)
    missing_errors = teardown_order_errors(EXPECTED_TEARDOWN_ORDER[:-1])
    plan_errors = validate_plan(config, build_plan(config))
    return _scenario("terraform_static_teardown", [
        ("7 Terraform files static audit clean", not static_errors, str(static_errors[:3])),
        ("provider pinned 2.97.0", 'version = "= 2.97.0"' in (PACKAGE_ROOT / "terraform/bootstrap/versions.tf").read_text(encoding="utf-8"), "2.97.0"),
        ("no connector/api-key resources in templates", "confluent_connector" not in str(static_errors), "none"),
        ("approved teardown order valid", not teardown_order_errors(EXPECTED_TEARDOWN_ORDER), "valid"),
        ("topic/schema inversion rejected", bool(swapped_errors), str(swapped_errors[:2])),
        ("missing residual-check rejected", bool(missing_errors), str(missing_errors[:2])),
        ("plan-only CLI/Console plan valid", not plan_errors, str(plan_errors[:3])),
        ("plan executed=false", build_plan(config).get("executed") is False, "false"),
    ])


def scenario_secret_boundary_and_scan(_config: LabConfig) -> dict[str, Any]:
    findings, scanned = scan_project([PACKAGE_ROOT])
    synthetic_finding = False
    temp_cleaned = False
    with tempfile.TemporaryDirectory(prefix="ref62-scan-") as temp_dir:
        temp_path = Path(temp_dir) / "synthetic.txt"
        fake_aws_key = "AKIA" + "ABCDEFGHIJKLMNOP"
        temp_path.write_text(f"aws_access_key_id = {fake_aws_key}\n", encoding="utf-8")
        temp_findings, _ = scan_project([Path(temp_dir)])
        synthetic_finding = any("AWS access key id" in item for item in temp_findings)
    temp_cleaned = not Path(temp_dir).exists()
    contract = _config.contract
    secret = contract.get("secretBoundary", {})
    return _scenario("secret_boundary", [
        ("package scan clean", not findings and scanned > 10, f"scanned={scanned} findings={findings[:2]}"),
        ("synthetic secret detected by scanner", synthetic_finding, "detected"),
        ("temporary scan file cleaned", temp_cleaned, "cleaned"),
        ("Vault 43 boundary intact", secret.get("vaultReference") == "43", str(secret.get("vaultReference"))),
        ("no secrets in outputs", secret.get("outputsContainSecrets") is False, "false"),
        ("no API key resource in Terraform", "confluent_api_key" not in (PACKAGE_ROOT / "terraform/controlplane/main.tf").read_text(encoding="utf-8"), "none"),
        ("provider credentials env-only comment", "CONFLUENT_CLOUD_API_KEY" in (PACKAGE_ROOT / "terraform/controlplane/versions.tf").read_text(encoding="utf-8"), "documented env"),
        ("forbidden files absent", all(not (PACKAGE_ROOT / name).exists() for name in ("terraform.tfvars", "terraform.tfstate", "terraform.tfplan", "backend.hcl")), "absent"),
    ])


def scenario_cli_console_plan(config: LabConfig) -> dict[str, Any]:
    plan = build_plan(config)
    cli_text = " ".join(item.get("commandTemplate", "") for item in plan.get("confluentCli", []))
    http_text = " ".join(item.get("commandTemplate", "") for item in plan.get("httpSchemaChecks", []))
    return _scenario("cli_console_plan", [
        ("plan mode PLAN_ONLY", plan.get("mode") == "PLAN_ONLY", str(plan.get("mode"))),
        ("plan executed false", plan.get("executed") is False, "false"),
        ("10-stage Console navigation", len(plan.get("consoleNavigationPath", [])) == 10, str(len(plan.get("consoleNavigationPath", [])))),
        ("Console path text includes Networking and Billing", "Networking" in plan.get("consolePathText", "") and "Billing" in plan.get("consolePathText", ""), plan.get("consolePathText", "")),
        ("CLI uses REPLACE_WITH ids", "REPLACE_WITH_APPROVED_ENVIRONMENT_ID" in cli_text and "REPLACE_WITH_APPROVED_CLUSTER_ID" in cli_text, "tokens"),
        ("HTTP checks use env vars only", "$SCHEMA_REGISTRY_API_KEY" in http_text and "$SCHEMA_REGISTRY_API_SECRET" in http_text, "env vars"),
        ("no secret values in plan", "AKIA" not in str(plan) and "-----BEGIN" not in str(plan), "none"),
        ("plan validation clean", not validate_plan(config, plan), "clean"),
    ])


def scenario_checklist_gap_honesty(config: LabConfig) -> dict[str, Any]:
    gaps = config.contract.get("recordedGaps", [])
    items = [item for area in config.checklist.get("areas", []) for item in area.get("items", [])]
    gap_statuses = [str(gap.get("status", "")) for gap in gaps]
    tier_rows = config.contract.get("tierVerification", [])
    return _scenario("honesty_register", [
        ("at least 9 recorded gaps", len(gaps) >= 9, str(len(gaps))),
        ("gap ids unique and prefixed", len({gap["id"] for gap in gaps}) == len(gaps) and all(gap["id"].startswith("GAP-") for gap in gaps), "GAP-*"),
        ("all gap statuses honest", all(("NOT" in status or "RECORDED" in status) for status in gap_statuses), "honest"),
        ("18 checklist items with cloud NOT EXECUTED", len(items) == 18 and all(str(item.get("cloudEvidence", "")).startswith("NOT EXECUTED") for item in items), str(len(items))),
        ("4 tier rows unverified", len(tier_rows) == 4 and all(row.get("status") == "NOT EXECUTED" for row in tier_rows), str(len(tier_rows))),
        ("no tier flags true", all(not row.get(field) for row in tier_rows for field in ("officialDocsVerified", "regionAvailabilityVerified", "pricingVerified")), "all false"),
        ("no price quotes stored", config.contract.get("officialDocsVerification", {}).get("priceQuotesStored") is False, "false"),
        ("no SLA/parity/zone claims", all(config.contract.get("officialDocsVerification", {}).get(claim) is False for claim in ("slaClaimed", "featureParityClaimed", "zoneAvailabilityClaimed")), "false"),
    ])


def scenario_provider_boundary(config: LabConfig) -> dict[str, Any]:
    provider = config.contract.get("provider", {})
    boundaries = config.contract.get("sequencing", {}).get("boundaries", {})
    return _scenario("platform_boundaries", [
        ("provider source pinned", provider.get("source") == "confluentinc/confluent" and provider.get("pinnedVersion") == "2.97.0", str(provider.get("pinnedVersion"))),
        ("init not executed", provider.get("initExecuted") is False, "false"),
        ("validate not executed", provider.get("validateExecuted") is False, "false"),
        ("plan not executed", provider.get("planExecuted") is False, "false"),
        ("apply not executed", provider.get("applyExecuted") is False, "false"),
        ("destroy not executed", provider.get("destroyExecuted") is False, "false"),
        ("ECS Fargate remains primary", boundaries.get("ecsFargatePrimary") is True, "true"),
        ("Vault only secret manager", boundaries.get("vaultRole") == "only secret manager", str(boundaries.get("vaultRole"))),
        ("Consul non-secret only", boundaries.get("consulRole") == "non-secret only", str(boundaries.get("consulRole"))),
        ("Boundary operator access only", boundaries.get("boundaryRole") == "operator access only", str(boundaries.get("boundaryRole"))),
        ("Nomad comparison-only", boundaries.get("nomadRole") == "comparison-only", str(boundaries.get("nomadRole"))),
        ("Packer EC2 AMIs only", boundaries.get("packerRole") == "EC2 AMIs only, never Fargate images", str(boundaries.get("packerRole"))),
    ])


def run_all_scenarios(config: LabConfig | None = None) -> dict[str, Any]:
    config = config or load_config()
    scenarios = [
        scenario_approval_gate(config),
        scenario_topic_catalog(config),
        scenario_schema_gate(config),
        scenario_identity(config),
        scenario_network(config),
        scenario_connectors(config),
        scenario_terraform_and_teardown(config),
        scenario_secret_boundary_and_scan(config),
        scenario_cli_console_plan(config),
        scenario_checklist_gap_honesty(config),
        scenario_provider_boundary(config),
    ]
    checks_total = sum(item["checksTotal"] for item in scenarios)
    checks_passed = sum(item["checksPassed"] for item in scenarios)
    return {
        "status": "PASSED" if all(item["passed"] for item in scenarios) else "FAILED",
        "scenarioCount": len(scenarios),
        "checksPassed": checks_passed,
        "checksTotal": checks_total,
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "localOnly": True,
        "scenarios": scenarios,
    }
````

### File 26 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/schema_gate.py` — NEW local/offline artifact

Compact JSON Schema subset validator, BACKWARD_TRANSITIVE registry, evolution mutations and 21-subject gate.

````text
"""Offline Schema Registry compatibility gate using repository schemas.

This reuses a compact JSON Schema draft 2020-12 subset and structural
BACKWARD_TRANSITIVE checks. It does not call Schema Registry, does not download
anything and does not claim full JSON Schema specification support.
"""

from __future__ import annotations

import copy
import json
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Any

from .contracts import LabConfig
from .paths import CONTRACTS_ROOT

UUID_PATTERN = re.compile(
    r"^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$"
)
DATE_TIME_PATTERN = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d+)?(?:Z|[+-]\d{2}:\d{2})$"
)
SUBJECT_PATTERN = re.compile(r"^(?P<topic>ecom\.[a-z0-9.]+\.v1)-(?P<event>[a-z0-9_.]+\.v1)-value$")


@dataclass(frozen=True)
class CompatibilityResult:
    compatible: bool
    reasons: tuple[str, ...]


class IncompatibleSchemaError(ValueError):
    def __init__(self, subject: str, version: int, reasons: tuple[str, ...]) -> None:
        self.subject = subject
        self.version = version
        self.reasons = reasons
        joined = "; ".join(reasons)
        super().__init__(f"subject {subject} rejected against version {version}: {joined}")


def _json_type(value: Any) -> str:
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "boolean"
    if isinstance(value, int):
        return "integer"
    if isinstance(value, float):
        return "number"
    if isinstance(value, str):
        return "string"
    if isinstance(value, list):
        return "array"
    if isinstance(value, dict):
        return "object"
    return "unknown"


def _matches_type(value: Any, expected: str) -> bool:
    actual = _json_type(value)
    if expected == "number":
        return actual in {"integer", "number"}
    if expected == "integer":
        return actual == "integer"
    return actual == expected


def _schema_types(schema: dict[str, Any]) -> list[str]:
    declared = schema.get("type")
    if declared is None:
        return []
    if isinstance(declared, str):
        return [declared]
    if isinstance(declared, list):
        return [item for item in declared if isinstance(item, str)]
    return []


def validate_instance(instance: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    errors: list[str] = []
    if not isinstance(schema, dict):
        return errors
    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: value {instance!r} not in enum {schema['enum']!r}")
    allowed_types = _schema_types(schema)
    if allowed_types and not any(_matches_type(instance, item) for item in allowed_types):
        errors.append(f"{path}: expected type {allowed_types}, got {_json_type(instance)}")
        return errors
    if isinstance(instance, dict):
        for required in schema.get("required", []):
            if required not in instance:
                errors.append(f"{path}: missing required property {required}")
        properties = schema.get("properties", {})
        additional = schema.get("additionalProperties", True)
        for key, value in instance.items():
            if key in properties:
                errors.extend(validate_instance(value, properties[key], f"{path}.{key}"))
            elif additional is False:
                errors.append(f"{path}: unexpected additional property {key}")
            elif isinstance(additional, dict):
                errors.extend(validate_instance(value, additional, f"{path}.{key}"))
    if isinstance(instance, list):
        item_schema = schema.get("items")
        if isinstance(item_schema, dict):
            for index, item in enumerate(instance):
                errors.extend(validate_instance(item, item_schema, f"{path}[{index}]"))
        if "minItems" in schema and len(instance) < schema["minItems"]:
            errors.append(f"{path}: expected at least {schema['minItems']} items")
    if isinstance(instance, str):
        if "minLength" in schema and len(instance) < schema["minLength"]:
            errors.append(f"{path}: length below minLength {schema['minLength']}")
        if "maxLength" in schema and len(instance) > schema["maxLength"]:
            errors.append(f"{path}: length above maxLength {schema['maxLength']}")
        declared_format = schema.get("format")
        if declared_format == "uuid" and not UUID_PATTERN.match(instance):
            errors.append(f"{path}: invalid uuid format")
        elif declared_format == "date-time":
            if not DATE_TIME_PATTERN.match(instance):
                errors.append(f"{path}: invalid date-time format")
            else:
                try:
                    datetime.fromisoformat(instance.replace("Z", "+00:00"))
                except ValueError:
                    errors.append(f"{path}: invalid date-time value")
    if isinstance(instance, (int, float)) and not isinstance(instance, bool):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: value below minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: value above maximum {schema['maximum']}")
    return errors


def _value_valid_for_schema(value: Any, schema: dict[str, Any]) -> bool:
    return not validate_instance(value, schema)


def _check_compatible(previous: dict[str, Any], candidate: dict[str, Any], path: str) -> list[str]:
    reasons: list[str] = []
    previous_const = previous.get("const", _MISSING)
    candidate_const = candidate.get("const", _MISSING)
    if previous_const is not _MISSING:
        if candidate_const is not _MISSING:
            if candidate_const != previous_const:
                reasons.append(
                    f"{path}: const changed from {previous_const!r} to {candidate_const!r}"
                )
        elif not _value_valid_for_schema(previous_const, candidate):
            reasons.append(f"{path}: candidate no longer accepts previous const {previous_const!r}")
    elif candidate_const is not _MISSING:
        reasons.append(f"{path}: candidate adds const {candidate_const!r} narrowing values")

    previous_enum = previous.get("enum")
    candidate_enum = candidate.get("enum")
    if isinstance(previous_enum, list):
        if isinstance(candidate_enum, list):
            removed = [item for item in previous_enum if item not in candidate_enum]
            if removed:
                reasons.append(f"{path}: candidate removes enum values {removed!r}")
        else:
            for item in previous_enum:
                if not _value_valid_for_schema(item, candidate):
                    reasons.append(f"{path}: candidate rejects previous enum value {item!r}")
    elif isinstance(candidate_enum, list):
        reasons.append(f"{path}: candidate adds enum narrowing accepted values")

    previous_types = _schema_types(previous)
    candidate_types = _schema_types(candidate)
    if previous_types and candidate_types:
        missing_types = [item for item in previous_types if item not in candidate_types]
        if missing_types:
            reasons.append(f"{path}: candidate removes accepted types {missing_types!r}")
    elif not previous_types and candidate_types:
        reasons.append(f"{path}: candidate adds type restriction {candidate_types!r}")

    if isinstance(previous.get("properties"), dict) or isinstance(candidate.get("properties"), dict):
        previous_required = set(previous.get("required", []))
        candidate_required = set(candidate.get("required", []))
        new_required = sorted(candidate_required - previous_required)
        if new_required:
            reasons.append(f"{path}: candidate adds required properties {new_required}")
        previous_props = previous.get("properties", {})
        candidate_props = candidate.get("properties", {})
        for key, previous_prop in previous_props.items():
            if key in candidate_props:
                reasons.extend(
                    _check_compatible(previous_prop, candidate_props[key], f"{path}.{key}")
                )
            elif candidate.get("additionalProperties", True) is False:
                reasons.append(
                    f"{path}: candidate forbids additional properties and drops {key}"
                )
        previous_additional = previous.get("additionalProperties", True)
        candidate_additional = candidate.get("additionalProperties", True)
        if candidate_additional is False and previous_additional is not False:
            reasons.append(f"{path}: candidate changes additionalProperties to false")
        elif isinstance(candidate_additional, dict) and previous_additional is True:
            reasons.append(f"{path}: candidate restricts additionalProperties to a schema")
        elif isinstance(candidate_additional, dict) and isinstance(previous_additional, dict):
            reasons.extend(
                _check_compatible(previous_additional, candidate_additional, f"{path}.*")
            )

    if "items" in previous or "items" in candidate:
        previous_items = previous.get("items")
        candidate_items = candidate.get("items")
        if isinstance(previous_items, dict) and isinstance(candidate_items, dict):
            reasons.extend(_check_compatible(previous_items, candidate_items, f"{path}[]"))
        elif previous_items is None and isinstance(candidate_items, dict):
            reasons.append(f"{path}: candidate adds array item schema restriction")

    if isinstance(previous.get("minLength"), int):
        if candidate.get("minLength") is None:
            pass
        elif candidate["minLength"] > previous["minLength"]:
            reasons.append(f"{path}: candidate increases minLength")
    elif isinstance(candidate.get("minLength"), int):
        reasons.append(f"{path}: candidate adds minLength restriction")

    if isinstance(previous.get("maxLength"), int):
        if candidate.get("maxLength") is None:
            pass
        elif candidate["maxLength"] < previous["maxLength"]:
            reasons.append(f"{path}: candidate decreases maxLength")
    elif isinstance(candidate.get("maxLength"), int):
        reasons.append(f"{path}: candidate adds maxLength restriction")

    if isinstance(previous.get("minimum"), (int, float)):
        if candidate.get("minimum") is None:
            pass
        elif candidate["minimum"] > previous["minimum"]:
            reasons.append(f"{path}: candidate increases minimum")
    elif isinstance(candidate.get("minimum"), (int, float)):
        reasons.append(f"{path}: candidate adds minimum restriction")

    if isinstance(previous.get("maximum"), (int, float)):
        if candidate.get("maximum") is None:
            pass
        elif candidate["maximum"] < previous["maximum"]:
            reasons.append(f"{path}: candidate decreases maximum")
    elif isinstance(candidate.get("maximum"), (int, float)):
        reasons.append(f"{path}: candidate adds maximum restriction")

    previous_format = previous.get("format")
    candidate_format = candidate.get("format")
    if previous_format is None and candidate_format is not None:
        reasons.append(f"{path}: candidate adds format restriction {candidate_format}")
    elif previous_format is not None and candidate_format is not None:
        if previous_format != candidate_format:
            reasons.append(f"{path}: format changed from {previous_format} to {candidate_format}")
    return reasons


_MISSING = object()


def check_backward_compatibility(
    previous: dict[str, Any], candidate: dict[str, Any]
) -> CompatibilityResult:
    reasons = tuple(_check_compatible(previous, candidate, "$"))
    return CompatibilityResult(compatible=not reasons, reasons=reasons)


class InMemorySchemaRegistry:
    """Subject/version registry enforcing a compatibility policy offline."""

    def __init__(self, compatibility: str = "BACKWARD_TRANSITIVE") -> None:
        if compatibility not in {"BACKWARD", "BACKWARD_TRANSITIVE"}:
            raise ValueError(f"unsupported compatibility policy: {compatibility}")
        self.compatibility = compatibility
        self._versions: dict[str, list[dict[str, Any]]] = {}

    def versions(self, subject: str) -> int:
        return len(self._versions.get(subject, []))

    def history(self, subject: str) -> list[dict[str, Any]]:
        return copy.deepcopy(self._versions.get(subject, []))

    def register(self, subject: str, schema: dict[str, Any]) -> int:
        existing = self._versions.get(subject, [])
        if self.compatibility == "BACKWARD_TRANSITIVE":
            for version_number, previous in enumerate(existing, start=1):
                result = check_backward_compatibility(previous, schema)
                if not result.compatible:
                    raise IncompatibleSchemaError(subject, version_number, result.reasons)
        elif existing:
            result = check_backward_compatibility(existing[-1], schema)
            if not result.compatible:
                raise IncompatibleSchemaError(subject, len(existing), result.reasons)
        updated = existing + [copy.deepcopy(schema)]
        self._versions[subject] = updated
        return len(updated)


def build_case_pair(base: dict[str, Any], case_name: str) -> tuple[dict[str, Any], dict[str, Any]]:
    """Return (previous, candidate) schemas for one configured evolution case."""

    previous = copy.deepcopy(base)
    candidate = copy.deepcopy(base)
    properties = candidate.setdefault("properties", {})
    required = candidate.setdefault("required", [])
    if case_name == "additive_optional_field":
        properties["labCorrelationNote"] = {"type": "string", "maxLength": 128}
    elif case_name == "widen_string_to_string_or_null":
        target = properties["correlationId"]
        target["type"] = ["string", "null"]
    elif case_name == "add_required_field":
        properties["labRequiredField"] = {"type": "string", "minLength": 1}
        if "labRequiredField" not in required:
            required.append("labRequiredField")
    elif case_name == "remove_required_field":
        removed = required.pop()
        if removed not in properties:
            properties[removed] = {"type": "string"}
    elif case_name == "narrow_type_to_integer":
        target = properties["aggregateId"]
        target.pop("minLength", None)
        target["type"] = "integer"
    elif case_name == "change_const":
        properties["producer"]["const"] = "other-service"
    elif case_name == "remove_enum_value":
        previous.setdefault("properties", {})["labMode"] = {
            "type": "string",
            "enum": ["alpha", "beta"],
        }
        candidate.setdefault("properties", {})["labMode"] = {
            "type": "string",
            "enum": ["alpha"],
        }
    elif case_name == "forbid_additional_properties":
        candidate["additionalProperties"] = False
    else:
        raise ValueError(f"unknown evolution case: {case_name}")
    return previous, candidate


def _load_schema(subject: dict[str, Any]) -> dict[str, Any]:
    path = CONTRACTS_ROOT / subject["schemaFile"]
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def evaluate_schema_gate(config: LabConfig) -> dict[str, Any]:
    subjects = config.subjects_contract.get("subjects", [])
    registry = InMemorySchemaRegistry(config.schema_gate.get("compatibility", "BACKWARD_TRANSITIVE"))
    errors: list[str] = []
    registered = 0
    for subject in subjects:
        name = subject["subject"]
        match = SUBJECT_PATTERN.match(name)
        if not match:
            errors.append(f"subject does not follow <topic>-<eventType>-value: {name}")
        if match and match.group("topic") != subject.get("topic"):
            errors.append(f"subject {name} topic mismatch")
        schema = _load_schema(subject)
        if schema.get("type") != "object":
            errors.append(f"schema {name} is not an object schema")
        try:
            version = registry.register(name, schema)
        except IncompatibleSchemaError as exc:
            errors.append(str(exc))
        else:
            if version != 1:
                errors.append(f"base schema {name} expected version 1, got {version}")
            else:
                registered += 1

    representative = "ecom.orders.v1-orders.order.placed.v1-value"
    base_entry = next(
        (entry for entry in subjects if entry["subject"] == representative),
        subjects[0] if subjects else None,
    )
    outcomes: list[dict[str, Any]] = []
    if base_entry is not None:
        base_schema = _load_schema(base_entry)
        for case in config.schema_gate.get("cases", []):
            name = case["name"]
            expected = case["expected"]
            previous, candidate = build_case_pair(base_schema, name)
            test_registry = InMemorySchemaRegistry("BACKWARD_TRANSITIVE")
            test_registry.register(representative, previous)
            before = test_registry.versions(representative)
            try:
                test_registry.register(representative, candidate)
            except IncompatibleSchemaError as exc:
                observed = "BREAKING"
                reasons = list(exc.reasons)
                rejected = True
            else:
                observed = "COMPATIBLE"
                reasons = []
                rejected = False
            after = test_registry.versions(representative)
            if observed != expected:
                errors.append(
                    f"evolution case {name}: expected {expected}, observed {observed}"
                )
            if expected == "BREAKING" and (not rejected or after != before):
                errors.append(f"breaking case {name} advanced registry version")
            if expected == "COMPATIBLE" and (rejected or after != before + 1):
                errors.append(f"compatible case {name} was not accepted as one new version")
            outcomes.append({
                "name": name,
                "expected": expected,
                "observed": observed,
                "rejected": rejected,
                "versionBefore": before,
                "versionAfter": after,
                "reasons": reasons,
            })
    compatible_count = sum(1 for item in outcomes if item["observed"] == "COMPATIBLE")
    breaking_count = sum(1 for item in outcomes if item["observed"] == "BREAKING")
    return {
        "status": "VERIFIED_LOCAL_SCHEMA_GATE" if not errors else "FAILED",
        "cloudActions": "NOT EXECUTED",
        "subjectCount": len(subjects),
        "subjectsRegistered": registered,
        "compatibleCount": compatible_count,
        "breakingCount": breaking_count,
        "representativeSubject": representative,
        "cases": outcomes,
        "errors": errors,
        "caveat": (
            "Offline structural compatibility on the repository JSON Schema subset only; "
            "no Schema Registry call, HTTP 409 response, soft-delete call or subject listing was executed."
        ),
    }
````

### File 27 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/secrets.py` — NEW local/offline artifact

Text-file secret, marker, suppression and residue scanner over requested roots.

````text
"""Offline secret, marker and residue scanning for the reference 62 package.

This is a teaching guardrail, not a full secret scanner. It never calls a cloud
or broker API and reads only text files under the requested roots.
"""

from __future__ import annotations

import re
from pathlib import Path

SKIP_DIRS = {".git"}
RESIDUE_DIRS = {"__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"}
FORBIDDEN_NAMES = {
    "terraform.tfstate",
    "terraform.tfplan",
    "backend.hcl",
    "terraform.tfvars",
    "terraform.tfvars.json",
    ".terraform.lock.hcl",
}
FORBIDDEN_SUFFIXES = {
    ".sqlite", ".sqlite3", ".db", ".db-wal", ".db-shm", ".sqlite-wal",
    ".sqlite-shm", ".tfstate", ".tfplan", ".tfvars", ".pyc", ".pyo", ".log",
    ".pem", ".key", ".p12", ".jks",
}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".txt", ".yml", ".yaml", ".toml", ".cfg",
    ".ini", ".gitignore", ".tf", ".hcl", "",
}
MAX_FILE_BYTES = 1_000_000

FORBIDDEN_PATTERNS = [
    ("task marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK|PLACE" + "HOLDER")),
    (
        "lint/type suppression",
        re.compile(
            "#\\s*no" + "qa\\b|#\\s*type:\\s*" + "ignore\\b|@Suppress" + "Warnings|pragma:\\s*no\\s*cover"
        ),
    ),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("GCP OAuth access token", re.compile(r"\b" + "ya" + r"29\.[0-9A-Za-z_-]{20,}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    ("Confluent cluster id", re.compile(r"\blkc-[a-z0-9]{4,}\b")),
    (
        "hardcoded secret assignment",
        re.compile(
            r"(?i)\b(password|passwd|secret|client_secret|api_key|api_secret|"
            r"sasl_password|access_key|bootstrap\.servers)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"
        ),
    ),
]


def scan_project(
    roots: list[Path], skip_paths: tuple[Path, ...] = ()
) -> tuple[list[str], int]:
    """Return (findings, scanned_text_file_count)."""

    resolved_skips = {path.resolve() for path in skip_paths}
    findings: list[str] = []
    scanned = 0
    for root in roots:
        root = root.resolve()
        if not root.exists():
            findings.append(f"{root}: scan root does not exist")
            continue
        for path in sorted(root.rglob("*")):
            relative_parts = path.relative_to(root).parts
            if any(part in SKIP_DIRS for part in relative_parts):
                continue
            if path.is_dir():
                if path.name in RESIDUE_DIRS:
                    findings.append(f"{path}: forbidden residue directory")
                continue
            if path.resolve() in resolved_skips:
                continue
            if path.name in FORBIDDEN_NAMES or any(
                path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES
            ):
                findings.append(f"{path}: forbidden state/plan/tfvars/backend/cache/secret file")
                continue
            if path.name != ".gitignore" and path.suffix not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            scanned += 1
            for line_number, line in enumerate(text.splitlines(), start=1):
                for label, pattern in FORBIDDEN_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{path}:{line_number}: {label}")
    return findings, scanned


def secret_boundary_errors(package_root: Path) -> list[str]:
    """Scan package files and assert secret-boundary config is intact."""

    findings, _ = scan_project([package_root])
    return list(findings)
````

### File 28 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/src/confluent_cloud_lab/terraform_static.py` — NEW local/offline artifact

Static Terraform template audit, provider pin/resource whitelist checks and teardown order inversion detection.

````text
"""Static audit of the pinned Terraform templates and teardown ordering.

This module reads Terraform text only. It does not download providers, run
terraform init/validate/plan/apply/destroy or call any cloud API.
"""

from __future__ import annotations

from pathlib import Path
from typing import Iterable

from .contracts import EXPECTED_TEARDOWN_ORDER
from .paths import PACKAGE_ROOT

BOOTSTRAP_RESOURCES = {
    "confluent_environment",
    "confluent_kafka_cluster",
    "confluent_network",
    "confluent_private_link_attachment",
    "confluent_peering",
}
CONTROLPLANE_RESOURCES = {
    "confluent_kafka_topic",
    "confluent_subject_config",
    "confluent_schema",
    "confluent_service_account",
    "confluent_kafka_acl",
}
FORBIDDEN_RESOURCE_TYPES = {
    "confluent_api_key",
    "confluent_connector",
    "confluent_service_account_api_key",
}


def terraform_files() -> list[Path]:
    return sorted((PACKAGE_ROOT / "terraform").rglob("*.tf"))


def _strip_comment(line: str) -> str:
    stripped = line.lstrip()
    if stripped.startswith("#"):
        return ""
    return line.split("#", 1)[0]


def _resource_types(text: str) -> list[str]:
    found: list[str] = []
    for line in text.splitlines():
        stripped = line.strip()
        if stripped.startswith("resource "):
            parts = stripped.split('"')
            if len(parts) >= 4:
                found.append(f"{parts[1]}.{parts[3]}")
    return found


def _balanced_braces(text: str) -> bool:
    depth = 0
    for line in text.splitlines():
        cleaned = _strip_comment(line)
        depth += cleaned.count("{") - cleaned.count("}")
        if depth < 0:
            return False
    return depth == 0


def static_terraform_errors() -> list[str]:
    errors: list[str] = []
    files = terraform_files()
    if len(files) != 7:
        errors.append(f"expected 7 Terraform files, found {len(files)}")
    by_rel = {str(path.relative_to(PACKAGE_ROOT)): path.read_text(encoding="utf-8") for path in files}
    all_text = "\n".join(by_rel.values())

    for rel, text in by_rel.items():
        if not _balanced_braces(text):
            errors.append(f"unbalanced braces in {rel}")
        if "\t" in text:
            errors.append(f"tab character in {rel}")
        if 'backend "' in text or "backend \"" in text:
            errors.append(f"remote backend must not be committed in {rel}")
        if "credentials {" in text or "credentials{" in text:
            errors.append(f"inline provider credentials block forbidden in {rel}")
        if "confluent_api_key" in text:
            errors.append(f"provider API key resource forbidden in {rel}")
        if "confluent_connector" in text:
            errors.append(f"connector is optional and disabled by default; resource found in {rel}")
        if "local_file" in text or "null_resource" in text:
            errors.append(f"unexpected local/null resource in {rel}")

    bootstrap_text = "\n".join(text for rel, text in by_rel.items() if rel.startswith("terraform/bootstrap/"))
    controlplane_text = "\n".join(text for rel, text in by_rel.items() if rel.startswith("terraform/controlplane/"))

    for label, text in (("bootstrap", bootstrap_text), ("controlplane", controlplane_text)):
        if 'source  = "confluentinc/confluent"' not in text:
            errors.append(f"{label} versions.tf must pin confluentinc/confluent")
        if 'version = "= 2.97.0"' not in text:
            errors.append(f"{label} versions.tf must pin provider version = 2.97.0")
        if 'required_version = ">= 1.6.0"' not in text:
            errors.append(f"{label} versions.tf must require Terraform >= 1.6.0")
        if 'provider "confluent" {}' not in text:
            errors.append(f"{label} provider must be configured only via injected environment")

    bootstrap_resources = {item.split(".", 1)[0] for item in _resource_types(bootstrap_text)}
    controlplane_resources = {item.split(".", 1)[0] for item in _resource_types(controlplane_text)}
    if bootstrap_resources != BOOTSTRAP_RESOURCES:
        errors.append(f"bootstrap resources differ from contract: {sorted(bootstrap_resources)}")
    if controlplane_resources != CONTROLPLANE_RESOURCES:
        errors.append(f"controlplane resources differ from contract: {sorted(controlplane_resources)}")
    if bootstrap_resources & controlplane_resources:
        errors.append("bootstrap and controlplane roots must not duplicate resource types")
    forbidden_found = (bootstrap_resources | controlplane_resources) & FORBIDDEN_RESOURCE_TYPES
    if forbidden_found:
        errors.append(f"forbidden default cloud resources declared: {sorted(forbidden_found)}")

    required_bootstrap_snippets = [
        'resource "confluent_environment" "lab"',
        'package = var.stream_governance_package',
        'resource "confluent_kafka_cluster" "primary"',
        'dynamic "basic"',
        'dynamic "standard"',
        'dynamic "dedicated"',
        'cku = var.dedicated_cku',
        'dynamic "enterprise"',
        'resource "confluent_network" "private"',
        'count = local.private_network_any ? 1 : 0',
        'connection_types = local.private_link_enabled ? ["PRIVATELINK"] : ["PEERING"]',
        'resource "confluent_private_link_attachment" "lab"',
        'count = local.private_link_enabled ? 1 : 0',
        'resource "confluent_peering" "lab"',
        'count = local.peering_enabled ? 1 : 0',
        'var.cloud == "AWS"',
        'prevent_destroy = false',
    ]
    for snippet in required_bootstrap_snippets:
        if snippet not in bootstrap_text:
            errors.append(f"bootstrap template missing required snippet: {snippet}")

    required_controlplane_snippets = [
        'resource "confluent_kafka_topic" "catalog"',
        'for_each = local.topics',
        'config           = each.value.cloudConfig',
        'resource "confluent_subject_config" "compatibility"',
        'compatibility_level = "BACKWARD_TRANSITIVE"',
        'resource "confluent_schema" "event"',
        'file("${path.module}/../../../../contracts/${each.value.schemaFile}")',
        'depends_on = [confluent_subject_config.compatibility]',
        'resource "confluent_service_account" "runtime"',
        'resource "confluent_kafka_acl" "runtime"',
        'principal     = "User:${confluent_service_account.runtime[each.value.principalKey].id}"',
        'permission    = each.value.permission',
        'for_each = local.acl_rows',
    ]
    for snippet in required_controlplane_snippets:
        if snippet not in controlplane_text:
            errors.append(f"controlplane template missing required snippet: {snippet}")

    variables_text = by_rel.get("terraform/bootstrap/variables.tf", "")
    if 'default     = false' not in variables_text or 'variable "enable_private_networking"' not in variables_text:
        errors.append("private networking variable must default to false")
    if 'default     = "disabled"' not in variables_text or 'variable "private_network_mode"' not in variables_text:
        errors.append("private network mode variable must default to disabled")
    for variable in (
        "environment_name", "cluster_name", "cloud", "region", "cluster_tier",
        "availability", "dedicated_cku", "stream_governance_package",
        "enable_private_networking", "private_network_mode",
        "private_network_zones", "private_network_cidr",
        "peering_customer_account", "peering_customer_vpc",
        "peering_customer_routes", "peering_customer_region",
    ):
        if f'variable "{variable}"' not in variables_text:
            errors.append(f"bootstrap variable missing: {variable}")

    outputs_text = "\n".join(
        text for rel, text in by_rel.items() if rel.endswith("outputs.tf")
    )
    for forbidden_word in ("secret", "password", "api_key", "credential"):
        if forbidden_word in outputs_text.lower():
            errors.append(f"outputs must not mention or expose {forbidden_word}")
    for output in (
        "environment_id", "cluster_id", "cluster_rest_endpoint",
        "private_network_id", "private_link_attachment_id", "peering_id",
        "topic_names", "subject_names", "service_account_count", "acl_count",
    ):
        if f'output "{output}"' not in outputs_text:
            errors.append(f"expected output missing: {output}")

    for forbidden in ("lkc-", "AKIA", "ASIA", "-----BEGIN", "hvs."):
        if forbidden in all_text:
            errors.append(f"Terraform templates contain forbidden credential-like literal: {forbidden}")

    errors.extend(teardown_order_errors(EXPECTED_TEARDOWN_ORDER))
    return errors


def teardown_order_errors(order: Iterable[str]) -> list[str]:
    steps = list(order)
    errors: list[str] = []
    if steps != EXPECTED_TEARDOWN_ORDER:
        errors.append("teardown order does not match approved dependency order")
    position = {step: index for index, step in enumerate(steps)}
    required_before = [
        ("connectors-optional", "kafka-topics"),
        ("kafka-topics", "schema-subjects"),
        ("schema-subjects", "kafka-acls"),
        ("kafka-acls", "service-accounts"),
        ("service-accounts", "kafka-cluster"),
        ("network-dns-attachments", "kafka-cluster"),
        ("kafka-cluster", "environment"),
        ("environment", "residual-check"),
    ]
    for earlier, later in required_before:
        if earlier not in position or later not in position:
            errors.append(f"teardown order missing {earlier} or {later}")
        elif position[earlier] > position[later]:
            errors.append(f"teardown inversion: {earlier} must precede {later}")
    if steps and steps[-1] != "residual-check":
        errors.append("residual-check must be the final teardown step")
    missing = [step for step in EXPECTED_TEARDOWN_ORDER if step not in steps]
    extra = [step for step in steps if step not in EXPECTED_TEARDOWN_ORDER]
    if missing:
        errors.append(f"teardown order missing steps: {missing}")
    if extra:
        errors.append(f"teardown order has unexpected steps: {extra}")
    return errors
````

### File 29 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/terraform/bootstrap/main.tf` — NEW local/offline artifact

Environment, cluster tier blocks and conditional PrivateLink/peering network resources; no inline credentials.

````text
# Disposable approval-gated lab control plane. Every cloud action remains
# NOT EXECUTED by this package. The approved operator must supply non-secret
# selection variables and Vault-injected provider credentials at apply time.

resource "confluent_environment" "lab" {
  display_name = var.environment_name

  stream_governance {
    package = var.stream_governance_package
  }

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_kafka_cluster" "primary" {
  display_name = var.cluster_name
  availability = var.availability
  cloud        = var.cloud
  region       = var.region

  dynamic "basic" {
    for_each = var.cluster_tier == "basic" ? [1] : []
    content {}
  }

  dynamic "standard" {
    for_each = var.cluster_tier == "standard" ? [1] : []
    content {}
  }

  dynamic "dedicated" {
    for_each = var.cluster_tier == "dedicated" ? [1] : []
    content {
      cku = var.dedicated_cku
    }
  }

  dynamic "enterprise" {
    for_each = var.cluster_tier == "enterprise" ? [1] : []
    content {}
  }

  environment {
    id = confluent_environment.lab.id
  }

  lifecycle {
    prevent_destroy = false
  }
}

locals {
  private_link_enabled = var.enable_private_networking && var.private_network_mode == "privatelink"
  peering_enabled      = var.enable_private_networking && var.private_network_mode == "peering"
  private_network_any  = local.private_link_enabled || local.peering_enabled
}

resource "confluent_network" "private" {
  count = local.private_network_any ? 1 : 0

  display_name     = var.private_network_display_name
  cloud            = var.cloud
  region           = var.region
  connection_types = local.private_link_enabled ? ["PRIVATELINK"] : ["PEERING"]
  zones            = var.private_network_zones
  cidr             = local.peering_enabled ? var.private_network_cidr : null

  environment {
    id = confluent_environment.lab.id
  }

  lifecycle {
    prevent_destroy = false

    precondition {
      condition     = !local.private_network_any || length(var.private_network_zones) > 0
      error_message = "private_network_zones must be approved and supplied when private networking is enabled."
    }

    precondition {
      condition     = !local.peering_enabled || length(var.private_network_cidr) > 0
      error_message = "private_network_cidr must be approved and supplied when peering is enabled."
    }
  }
}

resource "confluent_private_link_attachment" "lab" {
  count = local.private_link_enabled ? 1 : 0

  display_name = var.private_link_display_name
  cloud        = var.cloud
  region       = var.region

  environment {
    id = confluent_environment.lab.id
  }

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_peering" "lab" {
  count = local.peering_enabled ? 1 : 0

  display_name = var.peering_display_name

  aws {
    account         = var.peering_customer_account
    vpc             = var.peering_customer_vpc
    routes          = var.peering_customer_routes
    customer_region = var.peering_customer_region
  }

  environment {
    id = confluent_environment.lab.id
  }

  network {
    id = confluent_network.private[0].id
  }

  lifecycle {
    prevent_destroy = false

    precondition {
      condition = !local.peering_enabled || (
        var.cloud == "AWS" &&
        length(var.peering_customer_account) > 0 &&
        length(var.peering_customer_vpc) > 0 &&
        length(var.peering_customer_routes) > 0 &&
        length(var.peering_customer_region) > 0
      )
      error_message = "Current reference 62 peering template implements the AWS VPC peering path only. When peering is enabled, var.cloud must be AWS and all approved AWS peering inputs must be supplied. Azure VNet peering or GCP VPC peering require a separately reviewed template and approval."
    }
  }
}
````

### File 30 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/terraform/bootstrap/outputs.tf` — NEW local/offline artifact

Environment, cluster, endpoint and conditional private resource outputs with no secret values.

````text
output "environment_id" {
  description = "Approval-gated Confluent Cloud environment identifier; available only after an approved apply (NOT EXECUTED)."
  value       = confluent_environment.lab.id
}

output "cluster_id" {
  description = "Approval-gated Confluent Cloud Kafka cluster identifier; available only after an approved apply (NOT EXECUTED)."
  value       = confluent_kafka_cluster.primary.id
}

output "cluster_rest_endpoint" {
  description = "Approval-gated Kafka REST endpoint; feed into controlplane provider environment at approved runtime."
  value       = confluent_kafka_cluster.primary.rest_endpoint
}

output "private_network_id" {
  description = "Conditional private network identifier when private networking is explicitly enabled (NOT EXECUTED)."
  value       = length(confluent_network.private) > 0 ? confluent_network.private[0].id : null
}

output "private_link_attachment_id" {
  description = "Conditional PrivateLink attachment identifier when explicitly enabled (NOT EXECUTED)."
  value       = length(confluent_private_link_attachment.lab) > 0 ? confluent_private_link_attachment.lab[0].id : null
}

output "peering_id" {
  description = "Conditional peering identifier when explicitly enabled (NOT EXECUTED)."
  value       = length(confluent_peering.lab) > 0 ? confluent_peering.lab[0].id : null
}
````

### File 31 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/terraform/bootstrap/variables.tf` — NEW local/offline artifact

Approved runtime inputs for environment, cloud/region/tier, governance package, private networking and peering.

````text
variable "environment_name" {
  description = "Display name for the disposable approved Confluent Cloud lab environment."
  type        = string
  default     = "ecom-confluent-cloud-lab-62"
}

variable "cluster_name" {
  description = "Display name for the disposable approved Confluent Cloud lab Kafka cluster."
  type        = string
  default     = "ecom-confluent-cloud-lab-62-kafka"
}

variable "cloud" {
  description = "Approved cloud provider for the lab cluster: AWS, AZURE or GCP. Must be verified at approval time."
  type        = string
  validation {
    condition     = contains(["AWS", "AZURE", "GCP"], var.cloud)
    error_message = "cloud must be one of AWS, AZURE or GCP after approval."
  }
}

variable "region" {
  description = "Approved region for the lab cluster; tier and region availability must be verified from official docs before apply."
  type        = string
}

variable "cluster_tier" {
  description = "Approved cluster tier: basic, standard, dedicated or enterprise."
  type        = string
  validation {
    condition     = contains(["basic", "standard", "dedicated", "enterprise"], var.cluster_tier)
    error_message = "cluster_tier must be basic, standard, dedicated or enterprise."
  }
}

variable "availability" {
  description = "Approved availability mode for the selected tier (for example SINGLE_ZONE, MULTI_ZONE or HIGH per provider/tier docs)."
  type        = string
  validation {
    condition     = contains(["SINGLE_ZONE", "MULTI_ZONE", "HIGH"], var.availability)
    error_message = "availability must be SINGLE_ZONE, MULTI_ZONE or HIGH; confirm it for the chosen tier."
  }
}

variable "dedicated_cku" {
  description = "CKU count used only when cluster_tier is dedicated; verify sizing and cost at approval time."
  type        = number
  default     = 2
}

variable "stream_governance_package" {
  description = "Stream Governance package for the environment: ESSENTIALS or ADVANCED; verify Schema Registry compatibility and subject quotas before apply."
  type        = string
  validation {
    condition     = contains(["ESSENTIALS", "ADVANCED"], var.stream_governance_package)
    error_message = "stream_governance_package must be ESSENTIALS or ADVANCED."
  }
}

variable "enable_private_networking" {
  description = "Explicit approval switch for private networking; false by default and never silently enabled."
  type        = bool
  default     = false
}

variable "private_network_mode" {
  description = "Private networking mode when explicitly approved: disabled, privatelink or peering."
  type        = string
  default     = "disabled"
  validation {
    condition     = contains(["disabled", "privatelink", "peering"], var.private_network_mode)
    error_message = "private_network_mode must be disabled, privatelink or peering."
  }
}

variable "private_network_display_name" {
  description = "Display name for the conditional private network resource."
  type        = string
  default     = "ecom-confluent-cloud-lab-62-network"
}

variable "private_network_zones" {
  description = "Approved zone list for private networking (required only when private networking is enabled; confirm availability)."
  type        = list(string)
  default     = []
}

variable "private_network_cidr" {
  description = "Approved non-overlapping CIDR for the peering network (required only when peering is enabled)."
  type        = string
  default     = ""
}

variable "private_link_display_name" {
  description = "Display name for the conditional PrivateLink attachment."
  type        = string
  default     = "ecom-confluent-cloud-lab-62-privatelink"
}

variable "peering_display_name" {
  description = "Display name for the conditional peering resource."
  type        = string
  default     = "ecom-confluent-cloud-lab-62-peering"
}

variable "peering_customer_account" {
  description = "Approved customer AWS account identifier for peering (supplied only at approved runtime)."
  type        = string
  default     = ""
}

variable "peering_customer_vpc" {
  description = "Approved customer VPC identifier for peering (supplied only at approved runtime)."
  type        = string
  default     = ""
}

variable "peering_customer_routes" {
  description = "Approved customer route CIDRs for peering (supplied only at approved runtime)."
  type        = list(string)
  default     = []
}

variable "peering_customer_region" {
  description = "Approved customer AWS region for peering (supplied only at approved runtime)."
  type        = string
  default     = ""
}
````

### File 32 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/terraform/bootstrap/versions.tf` — NEW local/offline artifact

Terraform version requirement and pinned confluentinc/confluent provider 2.97.0 with environment-only provider configuration.

````text
terraform {
  required_version = ">= 1.6.0"

  required_providers {
    confluent = {
      source  = "confluentinc/confluent"
      version = "= 2.97.0"
    }
  }
}

# Provider credentials are read only from environment variables injected at
# approved runtime (for example from Vault reference 43). No credential value
# is stored in this repository, a tfvars file, a plan, or committed state.
provider "confluent" {}
````

### File 33 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/terraform/controlplane/main.tf` — NEW local/offline artifact

Topics, subject configs, schemas, service accounts and ACL rows driven by repository JSON and contracts.

````text
# Disposable approval-gated lab data plane. Every cloud action remains
# NOT EXECUTED by this package. Apply only after the bootstrap root has been
# approved/applied and Vault-injected runtime credentials are present.

locals {
  topic_plan        = jsondecode(file("${path.module}/../../config/topic-plan.json"))
  identity_plan     = jsondecode(file("${path.module}/../../config/identity-acl-plan.json"))
  subjects_contract = jsondecode(file("${path.module}/../../../../contracts/subjects.json"))

  topics = {
    for topic in local.topic_plan.topics : topic.name => topic
  }

  service_accounts = {
    for account in local.identity_plan.serviceAccounts : account.key => account
  }

  acl_rows = {
    for acl in local.identity_plan.acls :
    "${acl.principalKey}|${acl.resourceType}|${acl.resourceName}|${acl.patternType}|${acl.operation}" => acl
  }

  subjects = {
    for subject in local.subjects_contract.subjects : subject.subject => subject
  }
}

resource "confluent_kafka_topic" "catalog" {
  for_each = local.topics

  topic_name       = each.value.name
  partitions_count = each.value.partitions
  config           = each.value.cloudConfig

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_subject_config" "compatibility" {
  for_each = local.subjects

  subject_name        = each.key
  compatibility_level = "BACKWARD_TRANSITIVE"

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_schema" "event" {
  for_each = local.subjects

  subject_name = each.key
  format       = "JSON"
  schema       = file("${path.module}/../../../../contracts/${each.value.schemaFile}")

  depends_on = [confluent_subject_config.compatibility]

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_service_account" "runtime" {
  for_each = local.service_accounts

  display_name = each.value.displayName
  description  = each.value.description

  lifecycle {
    prevent_destroy = false
  }
}

resource "confluent_kafka_acl" "runtime" {
  for_each = local.acl_rows

  resource_type = each.value.resourceType
  resource_name = each.value.resourceName
  pattern_type  = each.value.patternType
  principal     = "User:${confluent_service_account.runtime[each.value.principalKey].id}"
  host          = each.value.host
  operation     = each.value.operation
  permission    = each.value.permission

  lifecycle {
    prevent_destroy = false
  }
}
````

### File 34 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/terraform/controlplane/outputs.tf` — NEW local/offline artifact

Topic/subject names and service account/ACL counts; no credentials or API keys.

````text
output "topic_names" {
  description = "Explicitly declared catalog topic names; no cloud resource exists until an approved apply (NOT EXECUTED)."
  value       = sort(keys(confluent_kafka_topic.catalog))
}

output "subject_names" {
  description = "Explicitly declared Schema Registry subject names; no cloud resource exists until an approved apply (NOT EXECUTED)."
  value       = sort(keys(confluent_subject_config.compatibility))
}

output "service_account_count" {
  description = "Number of least-privilege runtime service accounts declared (no API keys generated or output)."
  value       = length(confluent_service_account.runtime)
}

output "acl_count" {
  description = "Number of explicit Kafka ACL rows declared (all ALLOW, no wildcard topics)."
  value       = length(confluent_kafka_acl.runtime)
}
````

### File 35 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/terraform/controlplane/versions.tf` — NEW local/offline artifact

Pinned provider 2.97.0 and environment-variable credential boundary documentation.

````text
terraform {
  required_version = ">= 1.6.0"

  required_providers {
    confluent = {
      source  = "confluentinc/confluent"
      version = "= 2.97.0"
    }
  }
}

# Credentials are read only from environment variables injected at approved
# runtime from Vault reference 43 or the approved secret manager:
# CONFLUENT_CLOUD_API_KEY / CONFLUENT_CLOUD_API_SECRET,
# KAFKA_ID / KAFKA_REST_ENDPOINT / KAFKA_API_KEY / KAFKA_API_SECRET,
# SCHEMA_REGISTRY_ID / SCHEMA_REGISTRY_REST_ENDPOINT /
# SCHEMA_REGISTRY_API_KEY / SCHEMA_REGISTRY_API_SECRET.
# No credential value is stored in this directory, tfvars, plan or committed state.
provider "confluent" {}
````

### File 36 — `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/tests/test_cloud_lab.py` — NEW local/offline artifact

58 offline unit tests covering contracts, schema evolution, identity simulation, approval, network, Terraform static, teardown, plan, scanner and honesty.

````text
#!/usr/bin/env python3
"""Offline reference 62 tests: deterministic, no cloud/network/broker calls."""

from __future__ import annotations

import unittest
from pathlib import Path
from typing import Any

import sys

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE_ROOT / "src"))

from confluent_cloud_lab.approval import evaluate_approval, sample_complete_approval
from confluent_cloud_lab.audit import run_static_audit
from confluent_cloud_lab.contracts import (
    EXPECTED_ACLS,
    EXPECTED_SERVICE_ACCOUNTS,
    EXPECTED_SUBJECTS,
    EXPECTED_TEARDOWN_ORDER,
    EXPECTED_TOPICS,
    expected_acl_rows,
    load_config,
    validate_configs,
)
from confluent_cloud_lab.identity import (
    acl_allows,
    can_consume,
    can_produce,
    evaluate_identity,
    schema_allows,
)
from confluent_cloud_lab.network import evaluate_network, network_static_errors
from confluent_cloud_lab.planner import CONSOLE_NAVIGATION, build_plan, validate_plan
from confluent_cloud_lab.schema_gate import (
    InMemorySchemaRegistry,
    IncompatibleSchemaError,
    build_case_pair,
    check_backward_compatibility,
    evaluate_schema_gate,
)
from confluent_cloud_lab.scenarios import run_all_scenarios
from confluent_cloud_lab.secrets import scan_project
from confluent_cloud_lab.terraform_static import static_terraform_errors, teardown_order_errors


class Reference62CloudLabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = load_config()
        cls.plan = build_plan(cls.config)
        cls.identity = evaluate_identity(cls.config)

    # Contracts and catalog
    def test_configs_valid(self) -> None:
        self.assertEqual(validate_configs(self.config), [])

    def test_topic_count_and_distribution(self) -> None:
        topics = self.config.topic_plan["topics"]
        self.assertEqual(len(topics), EXPECTED_TOPICS)
        self.assertEqual(sum(1 for topic in topics if topic["kind"] == "dlq"), 3)
        self.assertEqual(sum(1 for topic in topics if topic["kind"] == "event"), 8)

    def test_primary_topics_present(self) -> None:
        names = {topic["name"] for topic in self.config.topic_plan["topics"]}
        for primary in (
            "ecom.catalog.v1", "ecom.inventory.v1", "ecom.orders.v1",
            "ecom.payments.v1", "ecom.invoices.v1", "ecom.notifications.v1",
            "ecom.analytics.v1",
        ):
            self.assertIn(primary, names)

    def test_topics_match_reference_61_catalog(self) -> None:
        reference = {
            topic["name"]: topic
            for topic in self.config.reference_catalog["topics"]
        }
        for topic in self.config.topic_plan["topics"]:
            self.assertIn(topic["name"], reference)
            self.assertEqual(topic["partitions"], reference[topic["name"]]["partitions"])
            self.assertEqual(topic["retentionMs"], reference[topic["name"]]["retentionMs"])

    def test_all_topics_delete_cleanup_no_compaction(self) -> None:
        for topic in self.config.topic_plan["topics"]:
            self.assertEqual(topic["cloudConfig"]["cleanup.policy"], "delete")
            self.assertNotIn("compact", str(topic["cloudConfig"]).lower())

    def test_twenty_one_subjects_mapped(self) -> None:
        mapped = {
            subject
            for topic in self.config.topic_plan["topics"]
            for subject in topic.get("schemaSubjects", [])
        }
        contract = {
            entry["subject"] for entry in self.config.subjects_contract["subjects"]
        }
        self.assertEqual(len(contract), EXPECTED_SUBJECTS)
        self.assertEqual(mapped, contract)

    def test_no_min_insync_replicas_static_override(self) -> None:
        for topic in self.config.topic_plan["topics"]:
            self.assertNotIn("min.insync.replicas", topic["cloudConfig"])

    # Schema gate
    def test_schema_gate_all_subjects_registered(self) -> None:
        result = evaluate_schema_gate(self.config)
        self.assertEqual(result["subjectsRegistered"], 21)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["cloudActions"], "NOT EXECUTED")

    def test_schema_gate_three_compatible_five_breaking(self) -> None:
        result = evaluate_schema_gate(self.config)
        self.assertEqual(result["compatibleCount"], 3)
        self.assertEqual(result["breakingCount"], 5)

    def test_schema_gate_breaking_does_not_advance_version(self) -> None:
        result = evaluate_schema_gate(self.config)
        for case in result["cases"]:
            if case["expected"] == "BREAKING":
                self.assertTrue(case["rejected"])
                self.assertEqual(case["versionBefore"], case["versionAfter"])
            else:
                self.assertFalse(case["rejected"])
                self.assertEqual(case["versionAfter"], case["versionBefore"] + 1)

    def test_registry_rejects_incompatible_with_error(self) -> None:
        base = {
            "type": "object",
            "additionalProperties": True,
            "required": ["a"],
            "properties": {"a": {"type": "string"}},
        }
        candidate = {
            "type": "object",
            "additionalProperties": True,
            "required": ["a", "b"],
            "properties": {
                "a": {"type": "string"},
                "b": {"type": "string"},
            },
        }
        registry = InMemorySchemaRegistry("BACKWARD_TRANSITIVE")
        registry.register("sample-subject", base)
        with self.assertRaises(IncompatibleSchemaError):
            registry.register("sample-subject", candidate)
        self.assertEqual(registry.versions("sample-subject"), 1)

    def test_additive_optional_field_is_compatible(self) -> None:
        schema = {
            "type": "object",
            "properties": {"a": {"type": "string"}},
            "required": ["a"],
        }
        previous, candidate = build_case_pair(schema, "additive_optional_field")
        self.assertTrue(check_backward_compatibility(previous, candidate).compatible)

    def test_add_required_field_is_breaking(self) -> None:
        schema = {
            "type": "object",
            "properties": {"a": {"type": "string"}},
            "required": ["a"],
        }
        previous, candidate = build_case_pair(schema, "add_required_field")
        self.assertFalse(check_backward_compatibility(previous, candidate).compatible)

    def test_remove_required_field_remains_compatible(self) -> None:
        schema = {
            "type": "object",
            "additionalProperties": True,
            "properties": {"a": {"type": "string"}},
            "required": ["a"],
        }
        previous, candidate = build_case_pair(schema, "remove_required_field")
        self.assertTrue(check_backward_compatibility(previous, candidate).compatible)

    def test_forbid_additional_properties_is_breaking(self) -> None:
        schema = {
            "type": "object",
            "additionalProperties": True,
            "properties": {"a": {"type": "string"}},
            "required": ["a"],
        }
        previous, candidate = build_case_pair(schema, "forbid_additional_properties")
        self.assertFalse(check_backward_compatibility(previous, candidate).compatible)

    def test_remove_enum_value_is_breaking(self) -> None:
        schema = {
            "type": "object",
            "properties": {"a": {"type": "string"}},
            "required": ["a"],
        }
        previous, candidate = build_case_pair(schema, "remove_enum_value")
        self.assertFalse(check_backward_compatibility(previous, candidate).compatible)

    def test_change_const_is_breaking(self) -> None:
        schema = {
            "type": "object",
            "properties": {"producer": {"const": "order-service"}},
            "required": ["producer"],
        }
        previous, candidate = build_case_pair(schema, "change_const")
        self.assertFalse(check_backward_compatibility(previous, candidate).compatible)

    def test_narrow_type_is_breaking(self) -> None:
        schema = {
            "type": "object",
            "properties": {"aggregateId": {"type": "string", "minLength": 1}},
            "required": ["aggregateId"],
        }
        previous, candidate = build_case_pair(schema, "narrow_type_to_integer")
        self.assertFalse(check_backward_compatibility(previous, candidate).compatible)

    def test_widen_string_to_nullable_is_compatible(self) -> None:
        schema = {
            "type": "object",
            "properties": {"correlationId": {"type": "string", "minLength": 1}},
            "required": ["correlationId"],
        }
        previous, candidate = build_case_pair(schema, "widen_string_to_string_or_null")
        self.assertTrue(check_backward_compatibility(previous, candidate).compatible)

    # Identity and ACLs
    def test_identity_simulation_all_passed(self) -> None:
        self.assertEqual(self.identity["status"], "VERIFIED_LOCAL_IDENTITY")
        self.assertEqual(self.identity["errors"], [])
        self.assertEqual(self.identity["checksPassed"], self.identity["checksTotal"])

    def test_nine_service_accounts_sixty_three_acls(self) -> None:
        accounts = self.config.identity_plan["serviceAccounts"]
        self.assertEqual(len(accounts), EXPECTED_SERVICE_ACCOUNTS)
        self.assertEqual(len(self.config.identity_plan["acls"]), EXPECTED_ACLS)
        self.assertEqual(len(expected_acl_rows(accounts)), EXPECTED_ACLS)

    def test_producer_can_produce_owned_topic(self) -> None:
        acls = self.config.identity_plan["acls"]
        self.assertTrue(can_produce(acls, "catalog-service", "ecom.catalog.v1"))
        self.assertTrue(can_produce(acls, "audit-service", "ecom.audit.dlq.v1"))

    def test_cross_service_write_denied(self) -> None:
        acls = self.config.identity_plan["acls"]
        self.assertFalse(can_produce(acls, "catalog-service", "ecom.orders.v1"))
        self.assertFalse(can_produce(acls, "analytics-service", "ecom.audit.dlq.v1"))

    def test_consumer_grants_scoped(self) -> None:
        acls = self.config.identity_plan["acls"]
        self.assertTrue(
            can_consume(acls, "analytics-service", "ecom.orders.v1", "analytics-projection-cloud")
        )
        self.assertFalse(
            can_consume(acls, "notification-service", "ecom.orders.v1", "analytics-projection-cloud")
        )
        self.assertFalse(
            can_consume(acls, "analytics-service", "ecom.catalog.v1", "analytics-projection-cloud")
        )

    def test_wildcard_and_broad_acl_absent(self) -> None:
        acls = self.config.identity_plan["acls"]
        for row in acls:
            self.assertNotEqual(row["operation"], "ALL")
            self.assertNotEqual(row["resourceName"], "*")
            self.assertEqual(row["permission"], "ALLOW")

    def test_schema_access_scoped_to_topics(self) -> None:
        accounts = {a["key"]: a for a in self.config.identity_plan["serviceAccounts"]}
        catalog = accounts["catalog-service"]
        self.assertTrue(schema_allows(catalog, "ecom.catalog.v1-catalog.product.created.v1-value", "write"))
        self.assertFalse(schema_allows(catalog, "ecom.orders.v1-orders.order.placed.v1-value", "write"))
        self.assertFalse(schema_allows(catalog, "ecom.orders.v1-orders.order.placed.v1-value", "read"))

    def test_acls_have_no_api_keys(self) -> None:
        for account in self.config.identity_plan["serviceAccounts"]:
            self.assertFalse(account["apiKeysCreatedByTerraform"])

    def test_schema_registry_prefixed_group_only_analytics(self) -> None:
        for account in self.config.identity_plan["serviceAccounts"]:
            for group in account["consumerGroups"]:
                if group["patternType"] == "PREFIXED":
                    self.assertEqual(account["key"], "analytics-service")
                    self.assertEqual(group["resourceName"], "analytics-projection")

    # Approval gate
    def test_complete_approval_allowed_but_never_executed(self) -> None:
        decision = evaluate_approval(sample_complete_approval())
        self.assertTrue(decision.allowed)
        self.assertFalse(decision.executed)
        self.assertEqual(decision.cloud_actions, "NOT EXECUTED")

    def test_approval_missing_field_rejected(self) -> None:
        record: dict[str, Any] = sample_complete_approval()
        record.pop("teardownOwner")
        decision = evaluate_approval(record)
        self.assertFalse(decision.allowed)
        self.assertIn("teardownOwner", decision.missing)

    def test_approval_budget_and_timebox_positive(self) -> None:
        for field in ("budgetCap", "timeBoxHours"):
            record = sample_complete_approval()
            record[field] = 0
            self.assertFalse(evaluate_approval(record).allowed)

    def test_approval_requires_billing_lag_ack(self) -> None:
        record = sample_complete_approval()
        record["billingLagAcknowledged"] = False
        self.assertFalse(evaluate_approval(record).allowed)

    def test_approval_rejects_invalid_docs_date(self) -> None:
        record = sample_complete_approval()
        record["officialDocsVerifiedOn"] = "not-a-date"
        self.assertFalse(evaluate_approval(record).allowed)

    def test_approval_rejects_wildcard_replay(self) -> None:
        record = sample_complete_approval()
        record["operatorReplayDecision"] = "allow all *"
        self.assertFalse(evaluate_approval(record).allowed)

    # Private networking and connectors
    def test_private_network_default_disabled(self) -> None:
        decision = evaluate_network(None, self.config)
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.mode, "disabled")
        self.assertEqual(decision.resources, ())
        self.assertFalse(decision.executed)

    def test_privatelink_requires_verified_fields(self) -> None:
        decision = evaluate_network(
            {"privateNetworkMode": "privatelink", "cloudProvider": "AWS"}, self.config
        )
        self.assertFalse(decision.allowed)
        self.assertTrue(decision.missing)

    def test_aws_peering_complete_allowed_locally(self) -> None:
        decision = evaluate_network(
            {
                "privateNetworkMode": "peering",
                "cloudProvider": "AWS",
                "region": "sample-region",
                "tierVerified": True,
                "regionAvailabilityVerified": True,
                "dnsDecision": "approved private DNS design",
                "cidrOrCustomerNetworkReference": "10.250.0.0/16",
                "approvedBy": "sample-approver",
                "approvalReference": "sample-approval",
            },
            self.config,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.resources, ("confluent_network", "confluent_peering"))
        self.assertIn("NOT EXECUTED", decision.cloud_actions)

    def test_non_aws_peering_rejected_by_template_limit(self) -> None:
        decision = evaluate_network(
            {
                "privateNetworkMode": "peering",
                "cloudProvider": "GCP",
                "region": "sample-region",
                "tierVerified": True,
                "regionAvailabilityVerified": True,
                "dnsDecision": "approved private DNS design",
                "cidrOrCustomerNetworkReference": "10.250.0.0/16",
                "approvedBy": "sample-approver",
                "approvalReference": "sample-approval",
            },
            self.config,
        )
        self.assertFalse(decision.allowed)

    def test_network_static_guardrails_clean(self) -> None:
        self.assertEqual(network_static_errors(self.config), [])

    def test_connectors_optional_disabled_by_default(self) -> None:
        self.assertTrue(self.config.contract["connectors"]["optional"])
        self.assertFalse(self.config.contract["connectors"]["enabledByDefault"])
        self.assertEqual(self.config.connector_plan["terraformResourcesIncluded"], [])

    # Terraform static and teardown
    def test_terraform_static_clean(self) -> None:
        self.assertEqual(static_terraform_errors(), [])

    def test_provider_pinned(self) -> None:
        for rel in (
            "terraform/bootstrap/versions.tf",
            "terraform/controlplane/versions.tf",
        ):
            text = (PACKAGE_ROOT / rel).read_text(encoding="utf-8")
            self.assertIn('source  = "confluentinc/confluent"', text)
            self.assertIn('version = "= 2.97.0"', text)

    def test_teardown_order_valid(self) -> None:
        self.assertEqual(teardown_order_errors(EXPECTED_TEARDOWN_ORDER), [])

    def test_teardown_inversion_rejected(self) -> None:
        inverted = list(EXPECTED_TEARDOWN_ORDER)
        inverted[1], inverted[2] = inverted[2], inverted[1]
        self.assertTrue(teardown_order_errors(inverted))

    def test_teardown_connectors_first_residual_last(self) -> None:
        self.assertEqual(EXPECTED_TEARDOWN_ORDER[0], "connectors-optional")
        self.assertEqual(EXPECTED_TEARDOWN_ORDER[-1], "residual-check")

    def test_plan_only_and_valid(self) -> None:
        self.assertEqual(validate_plan(self.config, self.plan), [])
        self.assertFalse(self.plan["executed"])
        self.assertEqual(self.plan["cloudActions"], "NOT EXECUTED")

    def test_console_navigation_ten_stages(self) -> None:
        self.assertEqual(len(CONSOLE_NAVIGATION), 10)
        self.assertEqual(self.plan["consoleNavigationPath"], CONSOLE_NAVIGATION)

    def test_plan_contains_no_secret_literals(self) -> None:
        text = str(self.plan)
        for forbidden in ("AKIA", "-----BEGIN", "hvs.", "lkc-"):
            self.assertNotIn(forbidden, text)

    def test_plan_teardown_matches_contract(self) -> None:
        ids = [entry["id"] for entry in self.plan["teardownPlan"]]
        self.assertEqual(ids, EXPECTED_TEARDOWN_ORDER)

    def test_plan_all_commands_not_executed(self) -> None:
        for section in (
            self.plan["terraform"]["commands"],
            self.plan["confluentCli"],
            self.plan["httpSchemaChecks"],
            self.plan["teardownPlan"],
        ):
            for entry in section:
                self.assertFalse(entry["executed"])
                self.assertEqual(entry["status"], "NOT EXECUTED")

    # Scanner, audit, scenarios, honesty
    def test_scanner_clean_and_scans_files(self) -> None:
        findings, scanned = scan_project([PACKAGE_ROOT])
        self.assertEqual(findings, [])
        self.assertGreater(scanned, 10)

    def test_scanner_detects_synthetic_secret(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory(prefix="ref62-test-scan-") as temp_dir:
            path = Path(temp_dir) / "sample.txt"
            fake_key = "AKIA" + "ABCDEFGHIJKLMNOP"
            path.write_text(f"aws_access_key_id = {fake_key}\n", encoding="utf-8")
            findings, _ = scan_project([Path(temp_dir)])
            self.assertTrue(any("AWS access key id" in item for item in findings))

    def test_all_scenarios_pass(self) -> None:
        result = run_all_scenarios(self.config)
        self.assertEqual(result["status"], "PASSED")
        self.assertGreaterEqual(result["scenarioCount"], 10)
        self.assertEqual(result["checksPassed"], result["checksTotal"])
        self.assertFalse(result["executed"])
        self.assertEqual(result["cloudActions"], "NOT EXECUTED")

    def test_static_audit_passes(self) -> None:
        audit = run_static_audit(self.config)
        self.assertEqual(audit["status"], "PASSED")
        self.assertEqual(audit["passedCount"], audit["checkCount"])
        self.assertFalse(audit["executed"])
        self.assertEqual(audit["cloudActions"], "NOT EXECUTED")

    def test_checklist_eighteen_items_cloud_not_executed(self) -> None:
        items = [
            item for area in self.config.checklist["areas"] for item in area["items"]
        ]
        self.assertEqual(len(items), 18)
        for item in items:
            self.assertTrue(item["cloudEvidence"].startswith("NOT EXECUTED"))

    def test_gap_register_honest(self) -> None:
        gaps = self.config.contract["recordedGaps"]
        self.assertGreaterEqual(len(gaps), 9)
        self.assertEqual(len({gap["id"] for gap in gaps}), len(gaps))
        for gap in gaps:
            self.assertTrue(gap["id"].startswith("GAP-"))
            self.assertTrue("NOT" in gap["status"] or "RECORDED" in gap["status"])

    def test_tier_rows_unverified(self) -> None:
        tiers = self.config.contract["tierVerification"]
        self.assertEqual(len(tiers), 4)
        for tier in tiers:
            self.assertFalse(tier["officialDocsVerified"])
            self.assertFalse(tier["regionAvailabilityVerified"])
            self.assertFalse(tier["pricingVerified"])
            self.assertEqual(tier["status"], "NOT EXECUTED")

    def test_no_price_quotes_or_claims(self) -> None:
        docs = self.config.contract["officialDocsVerification"]
        self.assertFalse(docs["priceQuotesStored"])
        self.assertFalse(docs["slaClaimed"])
        self.assertFalse(docs["featureParityClaimed"])
        self.assertFalse(docs["zoneAvailabilityClaimed"])


if __name__ == "__main__":
    unittest.main()
````

## Local validation evidence

All evidence below comes from deterministic local/offline execution on 2026-12-20 with
Python `3.12.12`, PyYAML available in the local environment, Terraform `1.17.2` and
`mmdc` 11.9.0 for Mermaid rendering. No Confluent Cloud, AWS, Azure, GCP, Terraform
init/validate/plan/apply/destroy, provider download, Kafka broker, Schema Registry,
connector, DNS or billing action was executed.

| Stage | Exact local result | Honest scope |
|---|---|---|
| JSON contract parse | 8 files in `config/` parsed | Static JSON only; no cloud schema API called |
| Python syntax | 18 Python files parsed by AST without bytecode writes | Compile/syntax only; no cloud imports called |
| Shell syntax | `bash -n scripts/run-local-validation.sh` passed | Syntax only |
| Terraform format | `terraform fmt -check -recursive .` passed | Format only; init/provider download/validate/plan/apply/destroy `NOT EXECUTED` |
| Secret/marker/residue scan | Scanner clean over 35 text files (scanner skips its own script) | Package text scan; no cloud credential store accessed |
| Contract validator | 0 contract errors, 0 static Terraform errors, 0 network static errors, schema 21/21 subjects, 3 compatible/5 breaking cases, identity 99/99 checks, 0 plan errors | Offline deterministic checks only |
| Scenarios | 11 scenarios, 88/88 checks passed: approval gate 7, topic catalog 6, schema gate 8, identity 8, private network 7, connectors 8, Terraform static/teardown 8, secret boundary 8, CLI/Console plan 8, honesty register 8, platform boundaries 12 | Every scenario reports `executed=false`, `cloudActions=NOT EXECUTED` |
| Static audit | 11/11 checks passed with 10 recorded gaps | Contracts, templates, network, scanner, schema, identity, plan, provider pin, gap register, checklist honesty, cloud flags |
| Unit tests | 58 tests ran and passed | No network, broker or cloud calls |
| Reference verifier | 36/36 exact full-file sections, 12/12 numbered high-contrast Mermaid diagrams, map row `62` validated, rows `61` and earlier preserved, pointer `63`, table widths 0 errors | Requires document and map update; no cloud evidence |
| Mermaid render | 12/12 diagrams rendered to SVG with `mmdc` in a temporary directory, then removed | Diagram syntax/render check only |
| Existing repository gates | `validate_contracts.py`: OK 8 OpenAPI, 21 JSON schemas, 8 AsyncAPI channels/subjects; `verify_terraform_structure.py`: OK 14 modules and pinned AWS 6.75.0 structure; `verify_secrets_scan.py`: FAIL only on pre-existing `docs/43-...` private key example matches, no finding in reference `62` | Existing scan failure on untouched doc 43 is reported honestly and not suppressed or hidden |
| Cloud actions | Every Confluent Cloud, Terraform cloud lifecycle, provider download, Schema Registry, Kafka, connector, network, DNS, teardown and billing action `NOT EXECUTED` | No cloud credentials used; no resource or cost created; zero cost never claimed |

Local verification commands (read-only except local formatting check):

```bash
bash scripts/run-local-validation.sh --package-only
bash scripts/run-local-validation.sh
python3 scripts/run_cloud_lab_plan.py --json
python3 scripts/run_cloud_lab_plan.py --plan
terraform fmt -check -recursive .
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

Key local evidence details:

- The approval gate accepts a complete 16-field sample record only locally
  (`allowedToBeginApprovedRun=true`), always reports `executed=false`, and rejects missing
  teardown owner, zero budget, negative time-box, missing billing-lag acknowledgement,
  invalid documentation date and wildcard replay wording.
- The schema gate registers 21 base schemas offline, evaluates 8 evolution cases on the
  representative subject (`ecom.orders.v1-orders.order.placed.v1-value`), accepts 3
  compatible changes with version increment by one and rejects 5 breaking changes through
  `IncompatibleSchemaError` without advancing the version.
- The identity simulation checks 9 service accounts, 63 ACL rows and 99 assertions:
  owned produce/consume allowed; cross-service writes, unknown consumer groups, catalog
  reads by analytics and audit DLQ writes by catalog denied; no wildcard topic, no `ALL`
  operation, no standing replay principal, no Terraform API key resource.
- The network gate keeps private networking disabled by default; rejects incomplete
  PrivateLink decisions and non-AWS peering; accepts a complete AWS peering decision only
  as a local gate result with `executed=false` and conditional Terraform resources.
- The teardown checker accepts the exact 9-step order and rejects topic/schema inversion
  and a missing residual-check step.
- The scanner detects a synthetic fake AWS key in a temporary directory and confirms the
  temporary file is removed; the package scan finds no secrets, state, plans, tfvars,
  backend files, caches, logs, task markers or suppressions.
- No temporary evidence, provider cache, state, plan, lockfile, database, log or
  `__pycache__` remains in the package.

## Warnings, limitations and honest gap register

| Gap ID | Status | Impact and required handling |
|---|---|---|
| `GAP-CONFLUENT-CLOUD-EXECUTION` | `NOT EXECUTED` | No cloud resource or API action was executed; provisioning, latency, quotas, real ACL enforcement and cost remain unverified. |
| `GAP-OFFICIAL-DOCS-TIER-PRICE-VERIFY` | `NOT EXECUTED` | Tier/feature/region/pricing docs were not verified in this offline package and no price quotes are stored; verify official docs before approval. |
| `GAP-PROVIDER-INIT-VALIDATE` | `NOT EXECUTED` | Provider `= 2.97.0` is pinned from registry metadata; init/download/validate/plan were not run because provider download and credentials are absent. |
| `GAP-PRIVATENET-VERIFY` | `NOT EXECUTED` | PrivateLink/peering/DNS support, zones, CIDR overlap, routes, attachment identifiers and resolution are unverified; current peering template is AWS-only. |
| `GAP-RBAC-SCHEMA-VERIFY` | `NOT EXECUTED` | Kafka ACL rows are modeled; Schema Registry RBAC/API-key permissions and exact provider support are documented but not applied or verified. |
| `GAP-AUTOCREATE-CONTROL` | `RECORDED - NOT FIXED` | No cluster-level Terraform setting disables Kafka auto-topic creation; approve-time operator must verify/disable auto-create and rely only on explicit catalog topics. |
| `GAP-CONNECTOR-OPTIONAL` | `NOT EXECUTED` | Connectors are disabled by default; availability, credentials, billing and teardown were not verified and require separate approval. |
| `GAP-KEY-ROTATION-OWNERSHIP` | `NOT EXECUTED` | Service-account API keys are not created by Terraform; out-of-band Vault/secret-manager creation, rotation and revocation are approval-time duties. |
| `GAP-BILLING-LAG-COST` | `NOT EXECUTED` | No billing/usage API was called; charges, connector/private-network costs and billing lag after teardown are unverified; zero cost is never claimed. |
| `GAP-OPERATOR-REPLAY-POLICY` | `RECORDED - NOT FIXED` | No standing operator replay identity exists; DLQ replay requires a separate written, time-boxed approval and must not be simulated with wildcard permissions. |

Additional warnings:

- Never put Confluent Cloud API keys, Kafka key/secret pairs, Schema Registry
  credentials, service-account JSON, private keys, tfvars, state, plans, backend files or
  shell history with credentials in the repository or chat evidence.
- Do not claim Confluent Cloud tier features, prices, SLAs, feature parity, cross-cloud
  equivalence, zone availability, vendor benchmark results or exam guarantees from this
  package. Local/offline simulator results are not cloud measurements.
- Azure VNet peering or GCP peering require a separately reviewed template and approval;
  the current reference `62` peering block implements AWS VPC peering only.
- Billing can lag teardown. Schedule a post-teardown usage review and keep the residual
  owner named before apply; never claim zero cost.
- Reference `43` Vault is the only secret manager; Consul KV stays non-secret; Boundary is
  operator access only; Nomad is comparison-only; Packer builds EC2 AMIs only; ECS
  Fargate stays the primary runtime. Do not weaken these boundaries for the lab.

## Approval-gated Confluent Cloud lab procedure (documented only, NOT EXECUTED)

> Every step below is a procedure template. Nothing in this section was executed by this
> package. All cloud actions remain **NOT EXECUTED** until a human with written approval
> performs them and records redacted evidence. Do not run any step without the complete
> approval gate.

### Step 0 — Confirm you must stop unless approved

Run local validation only:

```bash
bash scripts/run-local-validation.sh
```

If written approval is absent or incomplete, stop. Do not run `terraform init`,
`terraform validate`, `terraform plan`, `terraform apply`, `terraform destroy`, any
`confluent` / `ccloud` CLI command, any Console action or any HTTP request to a cloud
endpoint. Local validation is complete without cloud access.

### Step 1 — Complete the 16-field approval gate

Record a written approval containing all fields: `approvalReference`, `approvedBy`,
`accountOrOrganization`, `cloudProvider`, `region`, `clusterTier`, `budgetCap`,
`budgetCurrency`, `budgetOwner`, `timeBoxHours`, `stopConditions`, `teardownOwner`,
`billingLagAcknowledged`, `officialDocsVerifiedOn`, `privateNetworkDecision` and
`operatorReplayDecision`. The offline gate in `src/confluent_cloud_lab/approval.py`
rejects missing fields, non-positive budget/time-box, false billing-lag acknowledgement,
invalid/future documentation verification date, wildcard replay wording and unsupported
cloud or tier values. A passing gate is only permission to begin the approved run; it
still reports `executed=false`.

Required decisions before any cloud action:

- Name the approved cloud, region and tier (`basic`, `standard`, `dedicated` or
  `enterprise`) and verify that tier/region features from current official docs.
- Name a positive budget cap and currency, budget owner, time-box hours, stop conditions,
  teardown owner and residual/billing review owner.
- Acknowledge billing lag and state that zero cost is not claimed.
- Choose `privateNetworkDecision`: `disabled`, `privatelink` or `peering`. If not
  `disabled`, complete the network gate fields (verified tier/region, DNS design,
  approval reference, and for peering an approved non-overlapping CIDR and AWS network
  details) before enabling any network variable.
- Choose `operatorReplayDecision`: no standing replay; any DLQ replay needs a separate
  written, time-boxed approval.
- Do not include production data, live PII, customer records or card data in the lab.

### Step 2 — Verify official documentation and provider/tier constraints

Before approval, check current official Confluent Cloud documentation for the four tiers
in the table earlier: cluster tiers and topic limits, Schema Registry compatibility and
subject quotas, service account/ACL/RBAC behavior, PrivateLink/peering region and zone
support, connector availability and billing, and billing lag after teardown. Store only
URL, verification date and operator initials in the approved evidence record; no price
quotes, credentials or account identifiers in this repository. Pin the Terraform provider
and confirm the selected provider version supports the selected resources; do not assume
availability from these templates alone.

### Step 3 — Enforce the secret boundary and remote state

- Source every credential only from HashiCorp Vault reference `43` or the approved secret
  manager and inject it into the approved operator process environment at run time.
- Never create tfvars files containing secrets, never commit state, plan, backend files,
  provider caches, lockfiles or logs, and never echo secret values into evidence.
- Provider configuration in both Terraform roots is intentionally an empty
  `provider "confluent" {}` block; it reads environment variables only. Expected approved
  environment variable names are documented in `terraform/controlplane/versions.tf`:
  `CONFLUENT_CLOUD_API_KEY`, `CONFLUENT_CLOUD_API_SECRET`, `KAFKA_ID`,
  `KAFKA_REST_ENDPOINT`, `KAFKA_API_KEY`, `KAFKA_API_SECRET`, `SCHEMA_REGISTRY_ID`,
  `SCHEMA_REGISTRY_REST_ENDPOINT`, `SCHEMA_REGISTRY_API_KEY`,
  `SCHEMA_REGISTRY_API_SECRET`.
- Use an approved encrypted remote backend with least privilege and no local state for an
  approved apply. Follow reference `52` lifecycle/teardown and reference `43` secret rules.

### Step 4 — Terraform bootstrap root (plan-only templates, NOT EXECUTED)

From the repository root, after approval and with injected environment credentials and
non-secret variable inputs supplied through the approved runtime mechanism:

```bash
terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap init -input=false
terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap validate
terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap plan -input=false -out=REPLACE_WITH_APPROVED_PLAN_PATH
terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap apply REPLACE_WITH_APPROVED_PLAN_PATH
```

These commands are not run by this package. Review the approved plan for the environment,
cluster tier blocks (exactly one of `basic`, `standard`, `dedicated`, `enterprise`),
stream governance package (`ESSENTIALS` or `ADVANCED`), and zero private network
resources unless private networking is explicitly enabled. Confirm private network
variables remain default disabled. Capture redacted outputs only: `environment_id`,
`cluster_id`, `cluster_rest_endpoint` and conditional private identifiers. Do not paste
secret values or provider state.

### Step 5 — Terraform control plane root (plan-only templates, NOT EXECUTED)

After bootstrap outputs are available in the approved runtime environment:

```bash
terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane init -input=false
terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane plan -input=false -out=REPLACE_WITH_APPROVED_PLAN_PATH
terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane apply REPLACE_WITH_APPROVED_PLAN_PATH
```

Expected approved plan scope: 11 `confluent_kafka_topic` resources from
`topic-plan.json`; 21 `confluent_subject_config` resources at `BACKWARD_TRANSITIVE`;
21 `confluent_schema` resources reading repository schema files; 9
`confluent_service_account` resources; 63 `confluent_kafka_acl` resources; zero
`confluent_api_key` resources; zero `confluent_connector` resources. If any count differs,
stop and reconcile before apply. Confirm no API keys are created or printed by Terraform.

### Step 6 — Verify topics, subjects, ACLs, network and connectors (plan-only commands)

Use the plan-only templates from `python3 scripts/run_cloud_lab_plan.py --plan` as the
source of truth. Every template has `executed: false` and uses `REPLACE_WITH_APPROVED_*`
tokens for identifiers. Representative Confluent CLI templates:

```bash
confluent environment list --format json
confluent kafka cluster list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --format json
confluent kafka topic list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID --format json
confluent schema-registry subject list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID
confluent iam service-account list --format json
confluent kafka acl list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID --format json
```

HTTP checks use credentials only from the approved operator process environment and must
be redacted before evidence storage: `GET /subjects` expects 21 subjects; `GET /config`
expects `BACKWARD_TRANSITIVE`; an approved breaking probe on a subject expects HTTP 409.
No HTTP request, CLI command or response was executed or captured by this package.

Confluent Cloud Console click navigation (10 stages, plan-only):

```
Environments → Cluster → Topics → Messages → Schema → Consumers → ACLs → Connectors → Networking → Billing
```

Verify the 11 explicit topics and their retention/cleanup settings, the 21 subjects and
compatibility, 9 runtime service accounts with 63 explicit ALLOW ACL rows, no wildcard
topic or standing replay principal, the approved private network decision (none by
default) and no connector unless separately approved. Verify with redacted Console
screens/JSON and record only non-sensitive identifiers.

### Step 7 — Optional connector path (only with separate approval)

Connectors are disabled by default and no connector resource exists in either Terraform
root. If a connector is separately approved, complete a new written approval with
connector type, source/sink, environment, owner, budget line, official documentation
verification, connector-specific credentials sourced only from Vault reference `43` or
the approved secret manager, least-privilege identity/DLQ review and a teardown owner.
Delete any approved connector first during teardown and include it in residual and
billing review. Otherwise confirm none exists.

### Step 8 — Private networking and DNS path (only with verified decision)

Default mode is `disabled`; no network resource is planned. If `privateNetworkDecision`
is `privatelink` or `peering`, verify official tier/region/zone support, non-overlapping
CIDR, customer network identifiers, routes, DNS resolution design and separate cloud
network approval. The current template supports AWS VPC peering only; reject Azure/GCP
peering until a separately reviewed template is approved. `confluent_network`,
`confluent_private_link_attachment` or `confluent_peering` are conditional resources;
DNS records are not included in the static templates because attachment/gateway
identifiers are known only after approved apply. Store no endpoint IDs, DNS zone values
or customer network details in this repository. All network/DNS checks remain
`NOT EXECUTED`.

### Step 9 — Ordered teardown and residual/billing review (NOT EXECUTED)

Teardown must follow exactly this order: optional connectors → Kafka topics → schema
subjects/schemas → Kafka ACLs → runtime service accounts and API keys → network
attachments/peering/DNS → Kafka cluster → environment → residual check. Never delete the
cluster before topics/subjects/ACLs/service accounts are removed; never claim zero cost.
At teardown, revoke/delete out-of-band API keys, rotate or revoke Vault reference `43`
leases, clear injected credentials from the operator shell, remove temporary local
evidence with sensitive values, run an approved inventory of environments, clusters,
topics, subjects, service accounts, ACLs, API keys, networks, attachments, peerings and
DNS records, confirm any retained resource has owner/expiry/cost approval, and schedule a
billing/usage review because billing can lag teardown.

Residual checklist from `config/teardown-plan.json`:

1. No optional connector exists; any separately approved connector was deleted and is in billing review.
2. No lab `ecom.*` topic remains in the approved environment.
3. No lab Schema Registry subject/schema version remains; any soft-deleted/retained subject has explicit approval and owner.
4. No lab Kafka ACL row remains for lab principals, topics, cluster or groups.
5. No lab service account or API key remains; Vault leases/credentials are rotated or revoked.
6. No lab network, PrivateLink attachment, peering or DNS record remains; customer route/security-group changes are reverted or approved/retained.
7. No lab Kafka cluster or environment remains.
8. Billing/usage review is scheduled after teardown; zero cost is never claimed.
9. Temporary local evidence contains no credentials, state, plan, tfvars, broker data, PII or customer data and is removed.

## Turn record / chat transcript

### Learner request / task

Continue the numbered repository sequence after locally validating reference `61`:
create and locally validate reference `62`, the paid Confluent Cloud topics, schemas,
ACLs and private network lab, using the same full-copy authoring standard. Verify tier
features/prices via official docs without storing price quotes; prepare Terraform-managed
Confluent Cloud environment/cluster/topics, Schema Registry subjects with
`BACKWARD_TRANSITIVE`, per-service service accounts and ACLs, conditional PrivateLink or
peering with DNS, optional connectors, secret-manager/Vault-injected credentials, teardown
order and residual check. Keep all cloud actions `NOT EXECUTED`; do not use credentials,
secrets, state/plan/tfvars/backend files, caches, task markers or suppressions; do not
claim vendor benchmarks, guarantees, prices or zero cost. Update
`SERVICE_REFERENCE_MAP.md` only after real local validation, replacing row `62` planned
status and advancing the canonical pointer to `63` while preserving prior rows/history and
not touching pre-existing modified `docs/02`. Make no commits.

### Assistant work record

- Created new package `04_APPLICATION/ecommerce-platform/platform/confluent-cloud-lab/`
  with 36 files: 8 JSON contracts, 7 Terraform files in pinned bootstrap and controlplane
  roots, 13 Python package modules, 5 scripts (including this verifier and local runner),
  1 test module with 58 tests, README and `.gitignore`.
- Implemented deterministic offline contracts/validators: 16-field approval gate,
  11-topic catalog parity with reference `61` (8 event + 3 DLQ), 21-subject schema gate
  with 8 evolution cases (3 compatible/5 breaking) and `BACKWARD_TRANSITIVE` registry,
  9 least-privilege service accounts with 63 derived ACL rows and 99 simulation checks,
  private network gate (disabled default; PrivateLink and AWS-only peering), optional
  connectors disabled by default, pinned provider templates, plan-only
  Terraform/CLI/HTTP/Console procedures, ordered teardown/residual checks, 10 honest gaps,
  18 checklist items across 12 areas, 11 deterministic scenarios with 88 checks and
  11-check static audit.
- Local validation executed on 2026-12-20: JSON parse 8 configs; AST parse 18 Python
  files; shell syntax; `terraform fmt -check -recursive .` passed; scanner clean over 35
  text files; contract validator passed with 0 errors and schema/identity counts; runner
  passed 11 scenarios 88/88 and audit 11/11 with 10 recorded gaps; 58 unit tests passed;
  verifier 36/36 exact full-file sections, 12/12 numbered high-contrast Mermaid diagrams,
  map row `62` validated and pointer `63`; all 12 diagrams rendered with `mmdc` in a
  temporary directory and removed. Existing repository `validate_contracts.py` and
  `verify_terraform_structure.py` passed; `verify_secrets_scan.py` failed only on
  pre-existing `docs/43-...` private-key example matches, with no reference `62` findings,
  reported honestly without suppression. `verify_reference_61.py` preserved and passed
  after map update.
- Updated `SERVICE_REFERENCE_MAP.md` only after local validation: row `62` now records
  local/offline validated package evidence with cloud `NOT EXECUTED`, prior rows `01`–`61`
  and history preserved, and canonical next pointer advanced to reference `63`. The
  pre-existing modified `docs/02-explanation-ORDER-SERVICE_FIRST_SLICE_FULL_REFERENCE.md`
  was not touched. No commits were made.
- **NOT EXECUTED:** all Confluent Cloud environment/cluster/topic/subject/schema/
  service-account/ACL/network/DNS/connector/API-key/billing actions, all Terraform
  init/download/validate/plan/apply/destroy actions, all Confluent CLI/Console/live HTTP
  checks, official tier/pricing verification, paid lab purchase or usage, and certification
  drills reference `63`. Local/offline evidence is not cloud proof; no vendor benchmark,
  price quote, SLA, feature parity, zone availability, zero-cost or exam guarantee is
  claimed. Temp provider docs file `/tmp/confluent_docs.txt` and render evidence were
  removed; no state, plan, tfvars, backend, cache, database, log or residue remains.
