# 44 — AWS Account, Organization, Identity and Billing Console Setup Full Reference

> **Reference order:** 44 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md`
> **Service/scope:** AWS account/account safety + console/CLI setup (documentation + local read-only verification bundle)
> **Slice:** Dedicated AWS account/account-safety bootstrap BEFORE any Terraform/AWS apply: root MFA, Organizations/OU/account separation (dev/test vs prod), IAM Identity Center or least-privilege IAM roles, AWS CLI v2 named profiles/SSO, region selection, CloudTrail/CloudWatch baseline, Budgets/Cost Anomaly Detection/Cost Explorer views, tagging policy, support/billing alarms, guardrail SCP notes, secret handling, exact AWS Console click navigation with checkpoints and CLI verification (`aws sts get-caller-identity`, `aws organizations`, `aws budgets`, `aws ce`). Mandatory prerequisite for `45`–`52`/`58`/`62`; no resources created without explicit account/region/budget approval and teardown plan.
> **Document status:** REFERENCE CREATED — documentation and local non-mutating artifacts created and locally validated; **AWS Console/CLI steps NOT EXECUTED against any AWS account in this turn**
> **Applied in actual repository:** LOCAL ARTIFACTS YES (offline-validated); AWS ACCOUNT SETUP NOT APPLIED / NOT VERIFIED
> **Predecessor reference:** `43-HASHICORP_VAULT_SECRETS_DYNAMIC_DB_CREDENTIALS_SLICE_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `45` (`45-AWS_TERRAFORM_BOOTSTRAP_NETWORK_PLATFORM_DATA_FULL_REFERENCE.md`)

## Start here — real-life analogy, why it matters, and numbered visual map (reference 44)

**Analogy in plain words:** Before building the real campus, adults set up a safe school district office (management account), separate classrooms (aws-dev/aws-cdk-lab accounts in OUs), a reception badge desk (IAM Identity Center SSO), CCTV/guard logs (CloudTrail/Config/GuardDuty/alarms), a prepaid electricity meter with alarms (Budgets/Cost Anomaly Detection/Cost Explorer), rule boards (tags/SCPs), and a signed permission slip (approval checklist) — no classroom is built until permission slip is approved.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we are doing / why it helps | What goes wrong if skipped |
|---|---|---|---|
| School district office vs classrooms | **Management account + Organizations/OUs + separate member accounts** | Separates billing/identity control from disposable workloads; production not created. | Shared account risk/accidental prod changes. |
| Reception badge desk | **IAM Identity Center users/groups/permission sets + CLI SSO profiles** | Humans log in with short-lived roles; no long-lived IAM keys/root daily use. | Root/keys leaked; no audit of who did what. |
| CCTV/guard log books | **CloudTrail org trail + protected S3 log bucket + CloudWatch alarms/Config/GuardDuty** | Records/guards API activity and detects threats; alarms notify owner. | No trace of changes or silent security disabling. |
| Prepaid meter + rule boards + permission slip | **Budgets/Cost Anomaly Detection/Cost Explorer/tag policy/SCP templates/approval checklist + read-only preflight** | Controls cost, enforces tags/guardrails, blocks premature Terraform until approval/preflight. | Runaway bill, untagged resources, unsafe actions, unapproved deploy. |

### Detailed steps — what to do, why, and how to verify

| # | Do this | Why we do it | How to verify |
|---|---|---|---|
| 1 | Read the entire guide and get human approval for account/region/budget/owner/teardown. | Sets safe limits before touching AWS. | approval-checklist.md filled with explicit values and sign-off. |
| 2 | Execute console phases in order; record checkpoints/screenshots in secure evidence location. | Ensures root/org/SSO/security/billing baseline exists before Terraform. | Checklist gates all marked complete and verified. |
| 3 | Run local validator validate_aws_account_bundle.py and bash -n preflight script. | Offline-checks docs/bundle/templates/Mermaid/no mutating AWS calls. | OK: reference 44 local bundle validated... |
| 4 | After AWS setup (not run here), run read-only verify-aws-account-setup.sh with approved SSO profiles and attach output. | Proves identity/org/trail/budget visibility without mutating resources; explicit AWS execution still required. | Read-only preflight PASS; no root/IAM user; budget/trail visible. |

### Verification and validation checklist

**What must pass / expected checkpoints:**

```bash
cd 04_APPLICATION/ecommerce-platform && python3 platform/aws-account/validate_aws_account_bundle.py
bash -n platform/aws-account/verify-aws-account-setup.sh
# AWS step NOT run here (requires approval): ./platform/aws-account/verify-aws-account-setup.sh --profile course-dev --region us-east-1 --expected-account-id REPLACE
```

**Honest validation status for this edit:** the Mermaid diagram(s) in this document are syntax/render-validated offline with `mmdc`; this documentation enhancement does not claim to re-execute historical tests or AWS cloud steps. Use the commands above plus the existing “Validation commands and actual evidence” section; cloud/AWS commands are templates requiring explicit approved account/region/budget and human execution.

**Visual diagram:** see the numbered Mermaid diagram(s) already in this document (rendered with the high-contrast theme).

## Clear classification

- **IMPLEMENTED IN THIS SLICE:** Complete, detailed AWS account/organization/identity/billing setup guide with click-by-click AWS Console navigation, checkpoints, read-only CLI verification commands, budget/anomaly/cost-explorer procedures, tag/SCP templates, root/break-glass/secret rules, approval/teardown gates, Mermaid diagrams (renderable in Markdown viewers that support Mermaid), and a local non-mutating artifact bundle under `04_APPLICATION/ecommerce-platform/platform/aws-account/` validated offline.
- **OPTIONAL COMPARISON LAB:** Single-account teaching fallback (no Organizations/Identity Center, only budget + root MFA + IAM role) is described as a **non-production** constrained alternative only if the human explicitly rejects multi-account setup; IAM users with long-lived keys are **not** recommended. AWS Control Tower, Landing Zone Accelerator, AWS Identity Center external IdP integration, Security Hub/central Config aggregation, and paid AWS Business Support are optional/approval-gated and not required by the core course path.
- **NOT IN PRODUCTION PATH / DO NOT DEPLOY WITHOUT ADR:** Using personal/company production account for this disposable course; using root daily; creating root/IAM access keys; disabling CloudTrail/Config/GuardDuty/Budgets; applying the example SCP/tag policy blindly without sandbox testing; creating production account/resources; ignoring `expiry`/teardown; committing account IDs, emails, credentials, `~/.aws/sso/cache`, secrets, or Terraform state to Git. **No AWS account, credential, or resource was created/modified by reference 44.**
- **Removed files:** None.

## Evidence status and honesty statement

- **Executed and verified locally in this turn:** `platform/aws-account/validate_aws_account_bundle.py` (Mermaid block presence/format starter, required-topic presence, JSON parsing, profile/checklist text, `bash -n` preflight script, static assertion that the preflight script contains no mutating AWS CLI calls), secret-scan gate, and Mermaid fence validation. See “Validation commands and actual evidence” below.
- **NOT executed:** Any real AWS Console click, AWS CLI call, AWS account creation, Organization/OU creation, Identity Center enablement, CloudTrail/Config/GuardDuty/Budgets/SCP application, or `verify-aws-account-setup.sh` against a real AWS account. No AWS credentials/account IDs exist in this turn.
- **Therefore:** every AWS command/click below is a **template procedure requiring approved account, region, budget and human operator execution**. Do not claim “AWS account setup completed” until the learner runs the steps, attaches the read-only preflight output, and completes `approval-checklist.md`.

## Visual diagrams (Mermaid format)

> Diagrams below use standard `mermaid` fenced blocks so Markdown viewers with Mermaid support render them. If your viewer has no Mermaid extension, use the numbered tables and steps in the following sections; they contain the same information.

### Diagram 44.1 — Target AWS organization, OU and account topology

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
subgraph ORG["AWS Organizations (all features enabled)"]
        M["1. Management account<br/>org/billing/Identity Center<br/>NO workloads"]:::security
        S["2. Security OU<br/>log archive account"]:::step
        D["3. Workloads OU<br/>aws-dev disposable account"]:::data
        L["4. Workloads OU<br/>aws-cdk-lab isolated account"]:::data
        P["5. Production account<br/>NOT created by this course"]:::warn
        M --> S
        M --> D
        M --> L
        M -.->|"excluded"| P
    end
    IDC["IAM Identity Center<br/>groups + permission sets"]:::security --> M
    IDC --> D
    IDC --> L
    B["Budgets + Cost Anomaly Detection<br/>+ Cost Explorer + tag policy"]:::verify --> ORG
    T["CloudTrail org trail + protected S3 log bucket<br/>+ CloudWatch alarms + Config + GuardDuty"]:::verify --> ORG
    Q["SCP guardrails: deny leave/close,<br/>security disable, member root, unapproved actions"]:::warn --> D
    Q --> L
```


### Diagram 44.2 — End-to-end setup order and human approval gates

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
S1["1. Human approval: accounts, region, budget cap, teardown owner"]:::security
    S2["2. Secure root: MFA, delete root keys, contacts, break-glass"]:::security
    S3["3. Organizations + OUs + accounts (production excluded)"]:::step
    S4["4. IAM Identity Center groups, permission sets, assignments"]:::security
    S5["5. AWS CLI v2 SSO profiles; verify sts get-caller-identity"]:::verify
    S6["6. Confirm approved region, quotas, pricing"]:::data
    S7["7. CloudTrail + protected logs + CloudWatch alarms + Config + GuardDuty"]:::data
    S8["8. Budgets + Cost Anomaly Detection + Cost Explorer + billing alarm"]:::data
    S9["9. Tag policy + cost allocation tags + review/test SCP guardrails"]:::warn
    S10{"10. Approval checklist complete and signed?"}:::security
    STOP["STOP: do not run Terraform 45/46"]:::warn
    S11["11. Run read-only preflight and attach output"]:::verify
    S12["12. Reference 45/46 Terraform plan only; apply needs new approval"]:::verify
    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9 --> S10
    S10 -- "NO" --> STOP
    S10 -- "YES" --> S11 --> S12
```


### Diagram 44.3 — Operator SSO login, role assumption and Terraform handoff

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#E3F2FD","actorTextColor":"#0D47A1","actorBorder":"#1565C0","signalColor":"#37474F","signalTextColor":"#1B5E20","labelBoxBkgColor":"#FFF3E0","labelBoxBorderColor":"#E65100","labelTextColor":"#BF360C","noteBkgColor":"#E8F5E9","noteTextColor":"#1B5E20","noteBorderColor":"#2E7D32"} }%%
sequenceDiagram
    autonumber
    participant Op as Human operator
    participant CLI as AWS CLI v2
    participant IdC as IAM Identity Center
    participant STS as AWS STS
    participant Acct as aws-dev account
    participant TF as Terraform 45/46
    Op->>CLI: aws sso login --profile course-dev
    CLI->>IdC: Browser SSO sign-in with MFA
    IdC-->>CLI: Short-lived SSO token cache (local)
    CLI->>IdC: Resolve CourseDeveloper role for aws-dev
    IdC-->>CLI: Temporary role credentials
    CLI->>STS: sts get-caller-identity
    STS-->>CLI: assumed-role ARN (not root, not IAM user)
    CLI-->>Op: Verified account/role/region
    Op->>TF: Plan only after approval checklist and preflight
    TF->>Acct: Read state and compute plan (no apply yet)
```


### Diagram 44.4 — Logging, security and cost guardrails relationship

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
A1["1. API / Console activity in management + member accounts"]:::data --> A2["2. Organization CloudTrail trail<br/>all accounts/regions + log validation"]:::security
    A2 --> A3["3. Log archive S3 bucket<br/>versioning + SSE-KMS + block public access"]:::data
    A2 --> A4["4. CloudWatch Logs metric filters + alarms<br/>root login / IAM changes / unauthorized calls"]:::verify
    A5["5. AWS Config recorder + rules<br/>encryption, public access, tags"]:::data --> A3
    A5 --> A4
    A6["6. GuardDuty detectors"]:::security --> A4
    A7["7. Budgets + Cost Anomaly Detection"]:::verify --> A8["8. Approved email/SNS alerts"]:::warn
    A9["9. Cost Explorer saved views<br/>service/tag/account/region"]:::verify --> A7
    A10["10. Tag policy + cost allocation tags"]:::data --> A9
    A11["11. SCP guardrails protect trail/Config/GuardDuty/Budgets<br/>deny root/long-lived keys/region escape"]:::warn --> A2
    A11 --> A5
    A11 --> A6
    A11 --> A7
```


### Diagram 44.5 — Budget and cost-anomaly escalation flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
B1["1. AWS spend in approved account/region"]:::data --> B2["2. Monthly Budget = human-approved cap"]:::security
    B2 --> B3["3. Alert at 50% actual"]:::verify
    B2 --> B4["4. Alert at 80% actual"]:::verify
    B2 --> B5["5. Alert at 100% actual"]:::warn
    B2 --> B6["6. Alert at 100% forecasted"]:::warn
    B3 --> B7["7. Approved email/SNS notification"]:::warn
    B4 --> B7
    B5 --> B7
    B6 --> B7
    B1 --> B8["8. Cost Anomaly Detection monitor"]:::security
    B8 --> B9["9. Anomaly alert: investigate Cost Explorer<br/>by service/tag/region"]:::warn
    B9 --> B10{"10. Accidental spend confirmed?"}:::security
    B10 -- "YES" --> B11["11. Stop lab, destroy disposable resources,<br/>record residual/billing-lag evidence"]:::verify
    B10 -- "NO" --> B12["12. Review estimate/approval before continuing"]:::verify
    B7 --> B13["13. Operator reviews Cost Explorer and checklist"]:::verify
```


### Diagram 44.6 — Reference dependency and handoff graph

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
C1["1. Reference 43: Vault local secrets lab"]:::step --> C2["2. Reference 44: AWS account/org/identity/billing setup<br/>THIS DOCUMENT - no cloud resources created"]:::security
    C2 --> C3["3. Reference 45: Terraform bootstrap/network/platform/data<br/>plan only until approval"]:::step
    C3 --> C4["4. Reference 46: Terraform runtime/ingress/observability"]:::step
    C4 --> C5["5. Reference 47: AWS Console stack verification"]:::verify
    C2 --> C6["6. Reference 52: lifecycle/teardown runbook"]:::verify
    C2 --> C7["7. Reference 58: HashiCorp cloud lab"]:::data
    C2 --> C8["8. Reference 62: Confluent Cloud lab"]:::data
    C2 --> C9["9. Reference 64/65: certification drills and architecture audit"]:::verify
```


## Prerequisites, scope and approval gates

### Must have before starting (human decisions; not automated)

| Decision/gate | Candidate/default | Required human approval |
|---|---|---|
| Dedicated AWS account ID(s) | New dedicated course accounts; never personal/company production | Explicit account ID(s), owner, email aliases |
| Management account | Separate management account if Organizations used | Approved; root MFA + break-glass only |
| Primary region | `us-east-1` candidate (confirm latency, service availability, quotas, pricing) | Explicit region confirmation |
| Monthly budget cap | Example placeholders only; e.g. learner-approved USD cap | Exact USD cap + thresholds + notification email/SNS |
| Environment names | `aws-dev`, `aws-cdk-lab`; production **not created** | Explicitly confirm no production account/workload |
| Expiry/teardown owner | Named human owner + date; tags `expiry` | Named owner/date and destroy window |
| Support plan | AWS Basic by default; paid Business/Developer support only with budget approval | Explicit approval before paid plan |
| Data classification | Synthetic only; no real PII/card data | Confirm synthetic-only |
| AWS CLI/identity | AWS CLI v2 + Identity Center SSO profiles; no long-lived keys | Confirm profile names/roles |
| Approval checklist | `platform/aws-account/approval-checklist.md` complete | Human sign-off before Terraform 45/46 |

### Explicitly out of scope for reference 44

- No AWS account creation, Organizations/OU creation, Identity Center enablement, CloudTrail/Config/GuardDuty/Budgets/SCP application, IAM role creation, or Terraform apply is performed by this document/tooling.
- No Terraform root/module files are created here; reference 45 creates Terraform structure. Only the account/security/billing foundation described here is prerequisite.
- No production account/workload, real customer data, external IdP federation, Control Tower/LZA, or Security Hub/central Config aggregator setup is required/verified here.
- No cloud resource claims from diagrams: the diagrams describe the **target setup and guardrail relationships**, not verified deployed reality.

## Phase 0 — Account safety principles (read before clicking)

1. **Dedicated account only.** Do not use a personal account, employer production account, or account holding real customer data. Create/obtain a dedicated course account whose billing is approved and whose data is synthetic.
2. **Root is break-glass only.** Root user email must use a controlled mailbox/alias (e.g., `aws-root+course@…`) with MFA and recovery controls; root password stored in approved password manager; root access keys must never exist.
3. **Humans use IAM Identity Center (SSO) or short-lived roles.** No long-lived `AKIA...` IAM access keys for humans or CI. CI uses GitHub OIDC later (reference 45/56), Vault/AppRole for secrets (reference 43/58), and Terraform task roles.
4. **Budget before resources.** Configure Budgets/alerts and Cost Anomaly Detection before Terraform apply. Billing data can lag hours/24h; a successful destroy is not proof of zero cost.
5. **Every resource has tags and an expiry/teardown owner.** Required tags: `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`. Course production account is not created; `aws-dev` is disposable and `aws-cdk-lab` is isolated.
6. **No secrets in Git/logs/Terraform state.** Account setup credentials live only in AWS/SSO/password manager; local profiles contain SSO start URL/role names, not tokens. Reference 43 secret-scan gate remains active.

## Phase 1 — Secure the root user and account basics (Console + verification)

### Console click navigation and checkpoints

| Step | Exact AWS Console navigation | Action | Checkpoint |
|---|---|---|---|
| 1.1 | Sign in as root: `https://console.aws.amazon.com/` → account menu → **Sign in using root user email** | Sign in only from trusted device/network | Root login is intentional and recorded |
| 1.2 | Top-right account menu → **Security credentials** | Under **Multi-factor authentication (MFA)** → **Assign MFA device**; use hardware/passkey/authenticator app; name `root-mfa` | Root MFA shows active; save recovery info in approved password manager (never Git) |
| 1.3 | Account menu → **Security credentials** → **Access keys** | If any root access key exists: **Actions → Delete**; create none | Root access keys list is empty |
| 1.4 | Account menu → **Security credentials** → **Password** | Set strong unique root password in password manager; enable password policy protections | Password stored in approved manager, not shared chat |
| 1.5 | Account menu → **Account** | Set **Alternate contacts** (billing/operations/security) to controlled team aliases; update account name to `ecom-course-management` (or approved naming) | Alternate contacts saved |
| 1.6 | Account menu → **Billing and Cost Management** → **Billing preferences** | Enable **I want to receive Billing alerts** / PDF invoice delivery to approved mailbox; set where available | Billing contact/notification verified |
| 1.7 | **IAM → Users** (root sign-in) | Verify no human IAM users/access keys; do not create any for operators | IAM user list is empty or documented break-glass only |
| 1.8 | Enable CloudTrail baseline later Phase 6 and create root-login alarm; root MFA alone is not monitoring | Record break-glass runbook owner/location | Break-glass documented |

### CLI verification (run later with approved SSO profile)

```bash
# Root is never used for CLI. These read-only checks verify the named SSO profile is not root/user:
aws sts get-caller-identity --profile course-dev --output json
# Expected: Account = approved account, Arn contains ":assumed-role/" and not ":root"
aws iam list-users --profile course-dev --region us-east-1 --output json
# Expected: no long-lived human IAM users (or only approved documented break-glass account)
```

### Break-glass procedure (write down before need)

- Break-glass = root user or an explicitly approved emergency role with hardware MFA. Use only for account recovery or Identity Center lockout, never daily operations.
- Procedure: notify owner → retrieve root credentials/device from approved secure storage → perform minimum action with CloudTrail on → rotate password/MFA if exposed → record incident/date/actions in evidence log → re-disable/lock.
- Never store root password/MFA seed in Git, docs, Terraform variables/state, screenshots, or lecture notes.

## Phase 2 — AWS Organizations, OUs and account separation

### Target structure (also Diagram 44.1)

| OU | Purpose | Accounts | Notes |
|---|---|---|---|
| Root (no direct workloads) | Organization control | Management account only | No workloads; SCPs at root/OUs |
| **Security** | Central logs/security tooling | Log Archive / Security account (optional but recommended) | Holds central CloudTrail S3 bucket; delegated GuardDuty/Config admin later |
| **Infrastructure** (optional) | Shared infrastructure | Optional shared-services account | Only if approved; course default can skip |
| **Workloads** | Disposable course workloads | `aws-dev` (Terraform demo), `aws-cdk-lab` (isolated CDK lab) | Separate accounts; no shared VPC/ALB/DB; no production |
| **Production** | Not created by this course | None | Do not create for this course; SCP deny/protect if ever future |

### Console click navigation and actions (requires explicit approval)

| Step | Exact AWS Console navigation | Action | Checkpoint |
|---|---|---|---|
| 2.1 | Sign in to approved management account as root/approved admin → **AWS Organizations** → **Create an organization** | Create organization; choose **Enable all features** (SCPs require all features) | Organization exists; management account is root of org |
| 2.2 | **AWS Organizations → AWS accounts → Organizational structure** | Create OUs `Security`, `Workloads`, optionally `Infrastructure` | OUs visible under root |
| 2.3 | **AWS Organizations → AWS accounts → Add an AWS account** | Create `ecom-aws-dev` under `Workloads`; create `ecom-aws-cdk-lab` under `Workloads`; create `ecom-log-archive` under `Security`; use unique controlled email aliases; set IAM role name for organization access | Accounts show `ACTIVE`; root access for new accounts configured with MFA before use |
| 2.4 | **AWS Organizations → AWS accounts** | Move accounts to target OUs if created under root | OU hierarchy matches Diagram 44.1 |
| 2.5 | **AWS Organizations → Policies → Service control policies** | Keep `FullAWSAccess`; do not attach custom guardrail SCP until tested (Phase 8) | No untested deny policy attached |
| 2.6 | **AWS Organizations → Services / Delegated administrators** (optional) | If using Security account for GuardDuty/Config delegated admin, register approved account using AWS guidance | Optional; record approval/owner |
| 2.7 | New account root hardening | Sign in to each new account root once → assign MFA → remove root access keys → set alternate contacts | Every account root MFA active |
| 2.8 | **AWS Organizations → Settings** | Record organization ID, management account ID, feature set; do not put IDs in public repo | Org ID/account map saved in secure evidence location |

### Read-only CLI verification (after SSO/roles exist)

```bash
aws organizations describe-organization --profile course-management --region us-east-1 --output json
aws organizations list-roots --profile course-management --region us-east-1 --output json
aws organizations list-organizational-units-for-parent --parent-id r-REPLACE --profile course-management --region us-east-1 --output json
aws organizations list-accounts --profile course-management --region us-east-1 --output json
aws organizations list-policies --filter SERVICE_CONTROL_POLICY --profile course-management --region us-east-1 --output json
```

Expected checkpoints: feature set `ALL`; OUs visible; expected account names/statuses `ACTIVE`; `FullAWSAccess` and approved custom SCPs listed. These are **read-only** commands; role needs `organizations:Describe*`/`List*` permissions.

### Optional single-account teaching fallback (non-production, approval-gated)

If the human explicitly rejects multi-account Organizations for cost/simplicity:
- Use **one dedicated course account** with root MFA, Budgets/Cost Anomaly Detection, CloudTrail, Config/GuardDuty, tag policy review, and an approved admin role; no production data.
- Apply explicit mandatory tags `env=aws-dev` and `expiry`; restrict budgets; document that account separation/OU guardrails are **not** present, so isolation/CDK boundary guarantees are weaker.
- Do not call this production-grade; reference 45/46 are still disposable-lab only.

## Phase 3 — IAM Identity Center and least-privilege roles

### Console click navigation

| Step | Exact AWS Console navigation | Action | Checkpoint |
|---|---|---|---|
| 3.1 | Management account → **IAM Identity Center** → **Enable** | Enable Identity Center in approved home region (e.g. `us-east-1`); record **AWS access portal URL** and SSO region | Identity Center enabled; start URL stored in profile template placeholder only |
| 3.2 | **IAM Identity Center → Identity source** | Use Identity Center directory for course (or approved external IdP later); do not store user passwords in repo | Identity source configured |
| 3.3 | **IAM Identity Center → Users** | Create operator user(s), e.g. learner/admin with MFA registration required on first sign-in; use controlled email alias | User active; MFA enrolled before role use |
| 3.4 | **IAM Identity Center → Groups** | Create groups `aws-admins`, `aws-developers`, `aws-readonly`, `aws-billing` | Groups exist; least number of users assigned |
| 3.5 | **IAM Identity Center → Permission sets → Create permission set** | Create `OrganizationAdmin` (management account only, tightly scoped), `CourseDeveloper` (aws-dev/cdk-lab work permissions), `ReadOnlyAccess` (AWS managed read-only or scoped equivalent), `BillingReadOnly` (billing/cost read) | Four permission sets exist; no `AdministratorAccess` assigned to daily developer profile |
| 3.6 | **AWS accounts → Assign users or groups** | Assign groups to accounts with least privilege: `aws-admins`→management; `aws-developers`→aws-dev/aws-cdk-lab; `aws-readonly`→relevant accounts; `aws-billing`→management billing view | Assignments visible; no developer direct production; production account absent |
| 3.7 | **Permission sets → MFA / session settings** | Set short session duration (e.g. 1–4 hours depending approval), require MFA; document any longer admin session exception | Session/MFA settings recorded |
| 3.8 | Break-glass role/user | Document emergency admin path with hardware MFA and CloudTrail/alert; do not create daily admin IAM user | Break-glass runbook approved |

### Permission set intent (reference 45/46 will define exact Terraform IAM policies)

| Permission set | Intended scope | Explicitly not |
|---|---|---|
| `CourseDeveloper` | Manage approved `aws-dev`/`aws-cdk-lab` resources: VPC/EC2 networking, ECR, ECS, RDS, DynamoDB, S3, KMS, CloudWatch, IAM roles limited to `tf-aws-dev-*`/`ecom-*` prefixes, Terraform state backend access | No Organizations/SCP changes; no production; no root; no unbounded `iam:*`; no access keys creation |
| `ReadOnlyAccess` | View resources/logs/metrics/state for verification | No create/update/delete |
| `BillingReadOnly` | Read budgets, Cost Explorer, billing views, cost anomaly monitors | No budget deletion; no payment instrument changes |
| `OrganizationAdmin` | Management account organization/Identity Center administration | Not assigned to daily developer; no workloads in management account |

### Read-only CLI verification

```bash
aws sso-admin list-instances --profile course-management --region us-east-1 --output json
aws sso-admin list-permission-sets --instance-arn REPLACE --profile course-management --region us-east-1 --output json
aws identitystore list-groups --identity-store-id REPLACE --profile course-management --region us-east-1 --output json
aws sso list-accounts --profile course-dev --region us-east-1 --output json
aws sso list-account-roles --account-id 111122223333 --profile course-dev --region us-east-1 --output json
```

These commands require matching read permissions and approved values; none create/change anything.

## Phase 4 — AWS CLI v2 installation, SSO profiles and verification

### Install/verify AWS CLI v2 (human workstation)

- Install AWS CLI **v2** from official AWS installation instructions for macOS/Linux/Windows; verify `aws --version` starts with `aws-cli/2.` (not v1; no `pip install awscli` v1).
- Do not run `aws configure` with long-lived `AWS_ACCESS_KEY_ID`/`AWS_SECRET_ACCESS_KEY` for course humans; use SSO profiles.
- Never commit `~/.aws/config`, `~/.aws/credentials`, `~/.aws/sso/cache`, or CLI history containing secrets.

### Profile template (full file `platform/aws-account/cli-profiles.example`)

Copy to `~/.aws/config` (or append), replace placeholders with approved account IDs/start URL, then login:

```bash
# Edit ~/.aws/config using platform/aws-account/cli-profiles.example
aws configure sso --profile course-dev
# Prompts: SSO start URL, SSO region, account, role CourseDeveloper, region us-east-1, output json
aws sso login --profile course-dev
aws sts get-caller-identity --profile course-dev --output json
aws configure list-profiles
```

Checkpoints:
- `sts get-caller-identity` returns approved account ID and ARN containing `:assumed-role/CourseDeveloper/...`, **not** `:root`, **not** `:user/`.
- `aws configure get region --profile course-dev` equals approved region (`us-east-1` candidate).
- `aws sso logout --profile course-dev` can clear cached SSO session when done; SSO cache is short-lived and out of Git.

### CLI verification commands (read-only)

| Command | Purpose | Expected checkpoint |
|---|---|---|
| `aws --version` | Confirm AWS CLI v2 | `aws-cli/2.x...` |
| `aws configure list-profiles` | Named SSO profiles visible | `course-billing`, `course-readonly`, `course-dev`, `course-management` |
| `aws sts get-caller-identity --profile course-dev` | Confirm account/role/identity | Account matches approved; ARN assumed-role; never root/user |
| `aws configure get region --profile course-dev` | Confirm region | Approved region e.g. `us-east-1` |
| `aws organizations describe-organization --profile course-management` | Org exists | `FeatureSet: ALL` |
| `aws organizations list-accounts --profile course-management` | Account separation | Management/aws-dev/aws-cdk-lab/log archive; no prod |
| `aws budgets describe-budgets --account-id <approved-account-id> --region us-east-1 --profile course-billing` | Budget exists | Non-empty `Budgets` with approved thresholds |
| `aws ce get-cost-and-usage --region us-east-1 --profile course-billing --time-period Start=YYYY-MM-DD,End=YYYY-MM-DD --granularity MONTHLY --metrics UnblendedCost` | Cost Explorer view (opt-in; may incur small request charge) | Costs returned; note billing lag |
| `aws ce get-anomaly-monitors --region us-east-1 --profile course-billing` | Cost Anomaly Detection monitors | Monitor exists/accessible (if enabled) |

## Phase 5 — Region selection and guardrails

- Candidate primary region: **`us-east-1`** (must be confirmed against latency, service availability, quotas, pricing; do not assume).
- Course uses **single region** for disposable `aws-dev`/`aws-cdk-lab`; no multi-region replication in 44–47. Global services (IAM, Organizations, CloudFront, Route 53, Budgets, Cost Explorer endpoints) are handled separately; SCP region deny must allow global services or avoid breaking them—test in a sandbox before attaching.
- Region checks before Terraform:
  1. Console top-right region selector → approved region; confirm display.
  2. `aws ec2 describe-regions --profile course-dev --region us-east-1 --query "Regions[?RegionName=='us-east-1'].OptInStatus" --output text` (read-only; requires EC2 describe permission).
  3. Check service quotas/availability in approved region for VPC/ECS/RDS/DynamoDB/ALB/NAT/EIP/CloudWatch/ECR/Route53/CloudFront if applicable: **Service Quotas** console → search each service → verify region; CLI `aws service-quotas get-service-quota --service-code ec2 --quota-code L-... --region us-east-1 --profile course-dev` only with exact approved quota codes; do not guess quota codes.
- Record chosen region and any quota exceptions in approval checklist; reference 45/46 Terraform uses this region.

## Phase 6 — Logging, audit and security baseline

### Console click navigation and checkpoints

| Step | Exact AWS Console navigation | Action | Checkpoint |
|---|---|---|---|
| 6.1 | Management/Security account → **CloudTrail → Trails → Create trail** | Name `ecom-course-org-trail`; create new S3 bucket for logs (or approved bucket); enable **Log file validation**; choose SSE-KMS key approved for logs; create/choose CloudWatch Logs log group optional | Trail created; logging ON; all regions; organization trail applies to all accounts |
| 6.2 | CloudTrail trail → **Tags** | Apply required tags (`env=management/security`, `owner`, `purpose=shared-logging`, `expiry`, `iac-owner=none`, `data-class=internal`, `cost-center`) | Tags visible on trail/bucket/log group |
| 6.3 | **S3 → bucket → Permissions** | Block all public access ON; bucket owner enforced; verify bucket policy allows CloudTrail service principal only from org trail with expected source account; enable versioning; default encryption SSE-KMS; lifecycle retention approved | Public access blocked; versioning enabled; encryption enabled |
| 6.4 | **CloudWatch → Alarms → All alarms → Create alarm** | Create billing/security baseline alarms: root user ConsoleLogin, unauthorized API calls, IAM policy changes, CloudTrail configuration changes, budget/billing alarm (us-east-1), optionally Config noncompliance; set SNS topic/email approved | Alarms exist in ALARM_OK/INSUFFICIENT_DATA; SNS subscription confirmed |
| 6.5 | **AWS Config → Getting started** | Enable recording for all resources (avoid expensive unsupported types if cost review requires); create S3 delivery bucket; add rules: `encrypted-volumes`, `s3-bucket-public-read-prohibited`, `root-account-mfa-enabled`, `iam-root-access-key-check`, required-tags custom rule (later), `restricted-ssh`/`restricted-common-ports` if EC2 | Recorder ON; rules show compliant/noncompliant states |
| 6.6 | **GuardDuty → Get started / Accounts** | Enable GuardDuty in approved region for management/security and member accounts; optionally delegate admin to security account; enable S3/ECS/Kubernetes protection only after cost review | Detectors enabled; member accounts listed (if org) |
| 6.7 | **IAM → Access Analyzer → Analyzer** | Create external access analyzer for approved accounts/region | Analyzer active; findings reviewed (none expected initially) |
| 6.8 | **Security Hub** (optional, only if budget/approval) | Enable and review standards; not required by default | Document decision/owner |
| 6.9 | **CloudTrail → Event history / CloudWatch Logs Insights** | Verify events from console/CLI appear; check no root activity after setup | Recent events visible; root login alarm tested in non-destructive way |

### Read-only CLI verification

```bash
aws cloudtrail describe-trails --include-shadow-trails --profile course-management --region us-east-1 --output json
aws cloudtrail get-trail-status --name ecom-course-org-trail --profile course-management --region us-east-1 --output json
aws s3api get-bucket-versioning --bucket REPLACE_APPROVED_LOG_BUCKET --profile course-management --region us-east-1
aws s3api get-public-access-block --bucket REPLACE_APPROVED_LOG_BUCKET --profile course-management --region us-east-1
aws logs describe-log-groups --profile course-dev --region us-east-1 --output json
aws cloudwatch describe-alarms --profile course-dev --region us-east-1 --output json
aws configservice describe-configuration-recorders --profile course-dev --region us-east-1 --output json
aws guardduty list-detectors --profile course-dev --region us-east-1 --output json
```

### Cost/security notes

- CloudTrail S3 storage, CloudWatch Logs ingestion/storage, Config recording/rules, GuardDuty, Security Hub, SNS, and KMS can incur charges even in small labs; keep retention capped (e.g., CloudWatch Logs 30–90 days per approval), avoid paid add-ons unless budgeted, and check Cost Explorer after enabling.
- CloudTrail/Config/GuardDuty are security controls; SCPs in Phase 8 deny disabling/deleting them. Verify permissions allow the intended admin role to manage them intentionally.

## Phase 7 — Budgets, Cost Anomaly Detection, Cost Explorer and billing alarms

### Console click navigation and configuration

| Step | Exact AWS Console navigation | Action | Checkpoint |
|---|---|---|---|
| 7.1 | Management account → **Billing and Cost Management → Cost Explorer** | Enable Cost Explorer (takes up to 24h to populate; note it is a paid API per request when called via CLI) | Cost Explorer enabled; note activation time |
| 7.2 | **Billing and Cost Management → Budgets → Create budget** | Choose **Cost budget**; monthly; period recurring; set approved cap (do NOT guess; use human-approved USD); scope all accounts or approved accounts; filters/tags optional | Budget created with exact approved cap |
| 7.3 | Budget → **Add alert threshold** | Add actual 50%, 80%, 100%, forecasted 100% (or approved custom); notify approved email/SNS topic | Alert rows show percentages and recipients |
| 7.4 | **Billing and Cost Management → Cost Anomaly Detection → Create monitor** | Monitor type: AWS services (or linked accounts/tag); scope all approved services/accounts; create subscription with threshold (e.g., USD amount/percentage approved) and approved email/SNS | Monitor + subscription active |
| 7.5 | **Billing and Cost Management → Cost Explorer → New view / Save view** | Save views: `ByService`, `ByAccount`, `ByTag-env-owner-costcenter`, `DailySpend`; group by Service/Account/Tag; filter approved accounts/region | Views saved; verify date range includes latest closed day |
| 7.6 | **Billing and Cost Management → Billing preferences** | Confirm invoice delivery, alerts, credit sharing settings as approved; enable free tier alerts if available; verify alternate billing contacts | Preferences recorded |
| 7.7 | **CloudWatch → Alarms → Billing** (us-east-1) | Create/verify billing alarm for estimated charges > approved threshold + SNS email; note CloudWatch billing metrics live in `us-east-1` | Billing alarm exists; SNS confirmed |
| 7.8 | **AWS Support / Support Center** | Confirm support plan (Basic default). Paid Business/Developer support only with explicit budget approval; open support cases via **Support Center** if needed | Support plan/approval recorded; never claim zero cost |
| 7.9 | Budget Actions (optional) | Only with explicit approval: budget action to apply SCP/stop resources at threshold; test in sandbox; document rollback | Off by default unless approved |

### CLI verification (read-only; approvals/permissions required)

```bash
# Budgets (billing/cost permissions; Budgets endpoint is us-east-1)
aws budgets describe-budgets --account-id REPLACE_APPROVED_ACCOUNT_ID --region us-east-1 --profile course-billing --output json
# Cost Anomaly Detection monitors (may require ce:GetAnomalyMonitors; API calls may incur charges)
aws ce get-anomaly-monitors --region us-east-1 --profile course-billing --output json
# Cost Explorer usage query (requires ce:GetCostAndUsage; paid API per request; billing lag 24h)
aws ce get-cost-and-usage \
  --time-period Start=YYYY-MM-DD,End=YYYY-MM-DD \
  --granularity MONTHLY --metrics UnblendedCost \
  --group-by Type=DIMENSION,Key=SERVICE \
  --region us-east-1 --profile course-billing --output json
```

**Warnings:** Billing reports lag (hours to 24h); Cost Explorer activation can take up to 24h; deleting resources does not erase accrued charges; do not claim “$0 cost” — always record actual/estimated cost, budget alarms, teardown time, and residual check. Do not enable paid support/expensive AWS services without explicit approval.

## Phase 8 — Tagging policy, cost allocation tags and SCP guardrails

### Tagging policy

- Required tags (also in `platform/aws-account/tag-policy.json`): `env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`.
- Naming pattern: `<provider>-<env>-<component>-<purpose>` (e.g., `tf-aws-dev-network-vpc`, `cdk-aws-cdk-lab-catalog-table`).
- Console steps:
  1. Management account → **AWS Organizations → Policies → Tag policies → Create policy**; paste content from `platform/aws-account/tag-policy.json` (replace expiry placeholder); save.
  2. **AWS Organizations → AWS accounts → select OU/accounts → Policies → Tag policies → Attach** approved policy; test in sandbox OUs first.
  3. **Billing and Cost Management → Cost allocation tags** → activate required tag keys (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`); activation can take ~24h.
  4. **Resource Groups & Tag Editor → Tag Editor** after resources exist to find untagged resources in approved region.
- Enforcement: Tag policies are not IAM enforcement by themselves; reference 45/46 Terraform applies required tags and IAM conditions where supported; Config required-tags rule flags violations.

### SCP guardrails (template file `platform/aws-account/scp-guardrails.template.json`)

Console steps:
1. Management account → **AWS Organizations → Policies → Service control policies → Create policy**; paste `scp-guardrails.template.json`, replace `REPLACE_WITH_APPROVED_REGION` with approved region; save with clear name `ecom-course-guardrails-v1`.
2. **Before attaching:** review each statement with human owner:
   - `DenyLeaveAndCloseAccount`: prevents member accounts leaving/closing accidentally.
   - `DenyDisableSecurityAndBillingControls`: protects CloudTrail/Config/GuardDuty/Security Hub/Budgets from deletion/disable.
   - `DenyRootUserActionsInMemberAccounts`: denies member-account root actions; note management account root is not restricted by SCPs; if member account break-glass root is ever needed, this policy must be revised with explicit approval.
   - `DenyLongLivedIamUsersAndAccessKeys`: pushes SSO/roles; break-glass/CI OIDC exceptions must be approved (do not silently attach if Terraform/service roles need `iam:CreateUser`—Terraform needs roles, not users, normally; verify).
   - `DenyUnapprovedRegions`: **must be tested** with global services/endpoints (IAM/Organizations/STS/Budgets/CE/CloudFront/Route53/WAF/Support/Health/Artifact allowed via `NotAction`); test in a sandbox OU first; note `aws-global`/`us-east-1` global service behavior varies and can break tooling if not verified.
   - `DenyUnapprovedExpensiveServices`: blocks SageMaker/Redshift/EMR/EKS/Lightsail/DirectConnect for course; remove/adjust only with approval if a later lab needs them.
3. **AWS Organizations → Policies → Service control policies → select OU → Attach policy**; keep `FullAWSAccess` attached; SCPs do not grant permissions, only cap them. Never attach directly to management account root expecting effect (SCPs do not affect management account).
4. CLI read-only verification:
```bash
aws organizations list-policies --filter SERVICE_CONTROL_POLICY --profile course-management --region us-east-1 --output json
aws organizations describe-policy --policy-id REPLACE_POLICY_ID --profile course-management --region us-east-1 --output json
aws organizations list-policies-for-target --filter SERVICE_CONTROL_POLICY --target-id REPLACE_OU_ID --profile course-management --region us-east-1 --output json
```
5. Deny tests after approval: try (in a non-production test context, with owner) a denied action (e.g., disable CloudTrail, create IAM user/access key, launch in unapproved region) and record AccessDenied in CloudTrail/evidence. These actions are **not** run by reference 44.

## Phase 9 — Secret handling, break-glass, CI and privacy rules

- **Never commit:** root password/MFA seed, SSO cache, IAM access keys, account recovery codes, Terraform state/plan with secrets, `.env`/private keys, account-specific sensitive identifiers, customer data.
- **Secrets later:** use AWS Secrets Manager/SSM Parameter Store via Terraform references (45/46) and Vault/AppRole for local/hashicorp lab (43/58); no secret values in Terraform variables/state/logs; rotate by runbook; audit access via CloudTrail.
- **CI:** future GitHub Actions uses OIDC federation to a constrained role (reference 56/45), not long-lived AWS keys; no account IDs/secrets in public logs.
- **Break-glass:** hardware MFA, time-boxed, approved, CloudTrail + alerts, post-use rotation/disable.
- **Billing/support:** support plan default Basic; no paid plan without approval; never claim zero cost.

## Phase 10 — Mandatory pre-Terraform approval gate and read-only verification

### Local read-only preflight script

After AWS account setup and SSO profiles exist, run:

```bash
cd 04_APPLICATION/ecommerce-platform
./platform/aws-account/verify-aws-account-setup.sh \
  --profile course-dev \
  --management-profile course-management \
  --billing-profile course-billing \
  --region us-east-1 \
  --expected-account-id REPLACE_APPROVED_ACCOUNT_ID
# Optional Cost Explorer/anomaly API checks (may incur small API charges and requires enabled CE):
# add --include-cost-explorer
```

The script is **read-only**: it refuses root and IAM-user ARNs, checks AWS CLI v2, region, `sts get-caller-identity`, Organizations describe/list roots/accounts/SCPs, CloudTrail trails, Budgets, optional Cost Explorer/Anomaly Detection, CloudWatch alarms, and only prints info for GuardDuty/Config. It contains no create/update/delete AWS CLI mutation calls (validated statically). Save the output into `platform/aws-account/approval-checklist.md` evidence (do not commit sensitive account identifiers to public spaces; redact if needed).

### Required checkpoints before reference 45/46 Terraform apply

- [ ] Approval checklist completed and signed: account IDs, region, budget cap, expiry/teardown owner, support plan, synthetic data.
- [ ] Root MFA active; root access keys empty; break-glass documented.
- [ ] Organizations/OUs/accounts exist as intended; no production account/workload; Identity Center groups/permission sets/assignments verified.
- [ ] AWS CLI v2 SSO profiles work; `sts get-caller-identity` returns assumed role in approved account; no long-lived keys.
- [ ] CloudTrail org trail logging ON with protected log bucket; CloudWatch alarms/SNS verified; Config/GuardDuty baseline (or documented decision/approval if deferred with owner).
- [ ] Budgets actual/forecast thresholds + Cost Anomaly Detection + Cost Explorer saved views + billing alarm verified.
- [ ] Tag policy/cost allocation tags activated or scheduled; SCP guardrails reviewed/tested/attached on approved OUs.
- [ ] Teardown/expiry tags and residual check plan accepted; billing lag acknowledged; no claim of zero cost.
- [ ] Terraform plan in 45/46 reviewed by human; cost estimate recorded; apply requires separate explicit approval.

## Console navigation quick reference

| Area | Console navigation | Checkpoint |
|---|---|---|
| Root MFA/security | Account menu → Security credentials → MFA / Access keys | MFA active; no root keys |
| Account contacts/billing preferences | Account menu → Account / Billing and Cost Management → Billing preferences | Alternate contacts + invoice/alerts set |
| Organizations/OU/accounts | AWS Organizations → AWS accounts → Organizational structure / Add an AWS account | OUs + approved accounts ACTIVE |
| Identity Center | IAM Identity Center → Users/Groups/Permission sets/AWS accounts | Groups/roles assigned least privilege |
| CloudTrail | CloudTrail → Trails → Create trail; S3 bucket permissions; CloudWatch Logs | Org trail ON + protected log bucket |
| CloudWatch alarms | CloudWatch → Alarms → Create alarm | Root/unauthorized/IAM/billing alarms |
| AWS Config | AWS Config → Getting started; Rules | Recorder ON; rules evaluated |
| GuardDuty | GuardDuty → Get started / Accounts | Detectors enabled |
| Budgets | Billing and Cost Management → Budgets → Create budget | Budget + 50/80/100% actual/forecast alerts |
| Cost Anomaly Detection | Billing and Cost Management → Cost Anomaly Detection | Monitor + subscription active |
| Cost Explorer | Billing and Cost Management → Cost Explorer → Save views | Saved service/account/tag views |
| Tag policies | AWS Organizations → Policies → Tag policies; Billing → Cost allocation tags | Policy attached; tags activated |
| SCPs | AWS Organizations → Policies → Service control policies | Reviewed/tested/attached to OUs |
| Support | Support Center / Support plan | Basic or approved paid plan recorded |

## CLI verification quick reference

| Command | Purpose | Expected checkpoint |
|---|---|---|
| `aws --version` | CLI v2 | `aws-cli/2.x` |
| `aws configure list-profiles` | SSO profiles | approved profile names only |
| `aws sts get-caller-identity --profile course-dev` | Identity | approved account + `:assumed-role/` (not root/user) |
| `aws organizations describe-organization --profile course-management` | Org | `FeatureSet: ALL` |
| `aws organizations list-accounts --profile course-management` | Accounts | approved accounts only, no production |
| `aws organizations list-policies --filter SERVICE_CONTROL_POLICY --profile course-management` | SCPs | FullAWSAccess + approved guardrail policy |
| `aws cloudtrail describe-trails --include-shadow-trails --profile course-management --region us-east-1` | Audit trail | org trail present/logging validated |
| `aws budgets describe-budgets --account-id <id> --region us-east-1 --profile course-billing` | Budget | approved budget thresholds |
| `aws ce get-anomaly-monitors --region us-east-1 --profile course-billing` | Anomaly monitor | monitor present (opt-in charge) |
| `aws ce get-cost-and-usage ... --profile course-billing` | Cost Explorer | usage returned; billing lag noted |

## Local bundle files (copy-paste full files)

### Complete file-purpose table

| Full workspace-relative path | Status | Purpose |
|---|---|---|
| `04_APPLICATION/ecommerce-platform/platform/aws-account/README.md` | NEW | Index/status of local AWS account setup artifacts; explicitly states no cloud resource created. |
| `04_APPLICATION/ecommerce-platform/platform/aws-account/cli-profiles.example` | NEW | AWS CLI v2 SSO named profile template (billing/readonly/dev/management) with placeholders only; no access keys. |
| `04_APPLICATION/ecommerce-platform/platform/aws-account/tag-policy.json` | NEW | AWS Organizations tag policy example for required tags env/owner/purpose/expiry/iac-owner/data-class/cost-center (not applied). |
| `04_APPLICATION/ecommerce-platform/platform/aws-account/scp-guardrails.template.json` | NEW | Service control policy guardrail example (deny leave/close, security disable, member root, long-lived IAM users/keys, unapproved regions/services; placeholders, not applied). |
| `04_APPLICATION/ecommerce-platform/platform/aws-account/approval-checklist.md` | NEW | Mandatory human approval/budget/root/SSO/logging/teardown/sign-off checklist before references 45/46+; all gates pending. |
| `04_APPLICATION/ecommerce-platform/platform/aws-account/verify-aws-account-setup.sh` | NEW | Read-only AWS CLI v2 preflight verification (STS, Organizations, CloudTrail, Budgets, optional Cost Explorer, CloudWatch/GuardDuty/Config info); refuses root/long-lived IAM user; no mutating AWS calls. |
| `04_APPLICATION/ecommerce-platform/platform/aws-account/validate_aws_account_bundle.py` | NEW | Offline validator for reference 44: mermaid block count/syntax starter, required topics, JSON/profile/checklist, bash -n, and no mutating AWS CLI calls in preflight script. |


### File 1: `platform/aws-account/README.md`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-account/README.md`

Status: `NEW` — Index/status of local AWS account setup artifacts; explicitly states no cloud resource created.

````text
# AWS Account / Organization / Identity / Billing Setup Bundle (Reference 44)

This directory contains the local, non-mutating artifacts for reference 44:
`04_APPLICATION/ecommerce-platform/docs/44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md`.

- `cli-profiles.example` — AWS CLI v2 SSO profile template (placeholders only; never commit real tokens).
- `tag-policy.json` — example AWS Organizations tag policy template (not applied).
- `scp-guardrails.template.json` — example service control policy guardrails (not applied; test before use).
- `approval-checklist.md` — mandatory human approval/teardown gate before any Terraform/AWS apply.
- `verify-aws-account-setup.sh` — read-only AWS CLI verification script (never creates/modifies resources).
- `validate_aws_account_bundle.py` — local offline validator for this bundle and the reference doc.

No AWS account, credential, or cloud resource was created or modified by reference 44.
````

### File 2: `platform/aws-account/cli-profiles.example`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-account/cli-profiles.example`

Status: `NEW` — AWS CLI v2 SSO named profile template (billing/readonly/dev/management) with placeholders only; no access keys.

````text
# Example ~/.aws/config for AWS CLI v2 SSO profiles.
# Replace placeholders with approved values. Do not put access keys/tokens here.
[profile course-billing]
sso_session = ecom-course
sso_account_id = 111122223333
sso_role_name = BillingReadOnly
region = us-east-1
output = json

[profile course-readonly]
sso_session = ecom-course
sso_account_id = 111122223333
sso_role_name = ReadOnlyAccess
region = us-east-1
output = json

[profile course-dev]
sso_session = ecom-course
sso_account_id = 111122223333
sso_role_name = CourseDeveloper
region = us-east-1
output = json

[profile course-management]
sso_session = ecom-course
sso_account_id = 444455556666
sso_role_name = OrganizationAdmin
region = us-east-1
output = json

[sso-session ecom-course]
sso_start_url = https://REPLACE_WITH_IDENTITY_CENTER_START_URL.awsapps.com/start
sso_region = us-east-1
sso_registration_scopes = sso:account:access
````

### File 3: `platform/aws-account/tag-policy.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-account/tag-policy.json`

Status: `NEW` — AWS Organizations tag policy example for required tags env/owner/purpose/expiry/iac-owner/data-class/cost-center (not applied).

````text
{
  "tags": {
    "env": {
      "tag_key": { "@@assign": "env" },
      "tag_value": { "@@assign": ["aws-dev", "aws-cdk-lab", "local"] }
    },
    "owner": {
      "tag_key": { "@@assign": "owner" },
      "tag_value": { "@@assign": ["course-platform"] }
    },
    "purpose": {
      "tag_key": { "@@assign": "purpose" },
      "tag_value": { "@@assign": ["ecommerce-lab", "terraform-state", "shared-logging"] }
    },
    "expiry": {
      "tag_key": { "@@assign": "expiry" },
      "tag_value": { "@@assign": ["REPLACE_WITH_YYYY-MM-DD", "persistent"] }
    },
    "iac-owner": {
      "tag_key": { "@@assign": "iac-owner" },
      "tag_value": { "@@assign": ["terraform", "cdk", "none"] }
    },
    "data-class": {
      "tag_key": { "@@assign": "data-class" },
      "tag_value": { "@@assign": ["synthetic", "internal", "confidential"] }
    },
    "cost-center": {
      "tag_key": { "@@assign": "cost-center" },
      "tag_value": { "@@assign": ["ecom-course"] }
    }
  }
}
````

### File 4: `platform/aws-account/scp-guardrails.template.json`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-account/scp-guardrails.template.json`

Status: `NEW` — Service control policy guardrail example (deny leave/close, security disable, member root, long-lived IAM users/keys, unapproved regions/services; placeholders, not applied).

````text
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Sid": "DenyLeaveAndCloseAccount",
      "Effect": "Deny",
      "Action": [
        "organizations:LeaveOrganization",
        "organizations:RemoveAccountFromOrganization",
        "account:CloseAccount"
      ],
      "Resource": "*"
    },
    {
      "Sid": "DenyDisableSecurityAndBillingControls",
      "Effect": "Deny",
      "Action": [
        "cloudtrail:StopLogging",
        "cloudtrail:DeleteTrail",
        "cloudtrail:UpdateTrail",
        "config:DeleteConfigurationRecorder",
        "config:StopConfigurationRecorder",
        "config:DeleteDeliveryChannel",
        "guardduty:DeleteDetector",
        "guardduty:DisassociateFromAdministratorAccount",
        "securityhub:DisableSecurityHub",
        "securityhub:DeleteHub",
        "budgets:DeleteBudget",
        "budgets:DeleteBudgetAction"
      ],
      "Resource": "*"
    },
    {
      "Sid": "DenyRootUserActionsInMemberAccounts",
      "Effect": "Deny",
      "Action": "*",
      "Resource": "*",
      "Condition": {
        "StringLike": {
          "aws:PrincipalArn": "arn:aws:iam::*:root"
        }
      }
    },
    {
      "Sid": "DenyLongLivedIamUsersAndAccessKeys",
      "Effect": "Deny",
      "Action": [
        "iam:CreateUser",
        "iam:CreateAccessKey",
        "iam:CreateLoginProfile",
        "iam:UpdateLoginProfile"
      ],
      "Resource": "*"
    },
    {
      "Sid": "DenyUnapprovedRegions",
      "Effect": "Deny",
      "NotAction": [
        "iam:*",
        "organizations:*",
        "sts:*",
        "budgets:*",
        "ce:*",
        "support:*",
        "cloudfront:*",
        "route53:*",
        "route53domains:*",
        "waf:*",
        "wafv2:*",
        "globalaccelerator:*",
        "health:*",
        "artifact:*"
      ],
      "Resource": "*",
      "Condition": {
        "StringNotEquals": {
          "aws:RequestedRegion": "REPLACE_WITH_APPROVED_REGION"
        }
      }
    },
    {
      "Sid": "DenyUnapprovedExpensiveServices",
      "Effect": "Deny",
      "Action": [
        "sagemaker:*",
        "redshift:*",
        "emr:*",
        "eks:*",
        "lightsail:*",
        "directconnect:*"
      ],
      "Resource": "*"
    }
  ]
}
````

### File 5: `platform/aws-account/approval-checklist.md`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-account/approval-checklist.md`

Status: `NEW` — Mandatory human approval/budget/root/SSO/logging/teardown/sign-off checklist before references 45/46+; all gates pending.

````text
# AWS Account/Safety Approval and Teardown Checklist (Reference 44)

No Terraform or AWS resource creation may begin until every gate below is explicitly approved or
marked N/A with an owner/reason. This slice itself creates no AWS resources.

| Gate | Value / evidence (fill after human approval) | Status |
|---|---|---|
| Dedicated AWS account ID + management account ID approved | `REPLACE` | PENDING |
| Primary region approved (candidate `us-east-1`) | `REPLACE` | PENDING |
| Monthly budget cap + alert thresholds approved (e.g. 50/80/100% + forecasted 100%) | `REPLACE` | PENDING |
| Cost Anomaly Detection monitor + notification email/SNS approved | `REPLACE` | PENDING |
| Root MFA enabled and root access keys absent; break-glass procedure recorded | `REPLACE` | PENDING |
| Organizations/OU/account separation confirmed (`aws-dev`, isolated `aws-cdk-lab`; production not created) | `REPLACE` | PENDING |
| IAM Identity Center / least-privilege roles and CLI SSO profiles verified | `REPLACE` | PENDING |
| CloudTrail org trail, log bucket protection, CloudWatch alarms, Config, GuardDuty baseline enabled | `REPLACE` | PENDING |
| Tag policy + required tags + cost allocation tags activated | `REPLACE` | PENDING |
| SCP guardrails tested/reviewed; approved exclusions documented | `REPLACE` | PENDING |
| Teardown owner, expiry tag/date, destroy plan, residual check, billing-lag acknowledgement | `REPLACE` | PENDING |
| Synthetic data only; no real customer/payment data; secrets not in Git/state/logs | `REPLACE` | PENDING |
| Reference 44 read-only preflight script run with approved profiles (`verify-aws-account-setup.sh`) | command output attached | PENDING |
| Human sign-off before reference 45/46 Terraform plan/apply | name/date | PENDING |
````

### File 6: `platform/aws-account/verify-aws-account-setup.sh`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-account/verify-aws-account-setup.sh`

Status: `NEW` — Read-only AWS CLI v2 preflight verification (STS, Organizations, CloudTrail, Budgets, optional Cost Explorer, CloudWatch/GuardDuty/Config info); refuses root/long-lived IAM user; no mutating AWS calls.

````text
#!/usr/bin/env bash
set -euo pipefail

# Reference 44 read-only AWS account/security/billing verification.
# This script NEVER creates, updates, or deletes AWS resources.
# Usage:
#   ./verify-aws-account-setup.sh --profile course-dev --region us-east-1 \
#       [--management-profile course-management] [--expected-account-id 111122223333] \
#       [--billing-profile course-billing] [--include-cost-explorer]
PROFILE=""
REGION="us-east-1"
MGMT_PROFILE=""
EXPECTED_ACCOUNT=""
BILLING_PROFILE=""
INCLUDE_CE="0"

while [[ $# -gt 0 ]]; do
  case "$1" in
    --profile) PROFILE="${2:-}"; shift 2 ;;
    --region) REGION="${2:-}"; shift 2 ;;
    --management-profile) MGMT_PROFILE="${2:-}"; shift 2 ;;
    --expected-account-id) EXPECTED_ACCOUNT="${2:-}"; shift 2 ;;
    --billing-profile) BILLING_PROFILE="${2:-}"; shift 2 ;;
    --include-cost-explorer) INCLUDE_CE="1"; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
[[ -n "$PROFILE" ]] || { echo "Usage: $0 --profile <sso-profile> [--region us-east-1] ..." >&2; exit 2; }

pass() { echo "  PASS  $1"; }
fail() { echo "  FAIL  $1" >&2; exit 1; }
aws_ro() { aws --profile "$PROFILE" --region "$REGION" "$@"; }

echo "== Read-only preflight (no AWS resources are created or modified) =="
command -v aws >/dev/null 2>&1 || fail "AWS CLI not installed"
VERSION="$(aws --version 2>&1)"
echo "$VERSION" | grep -q 'aws-cli/2\.' || fail "AWS CLI v2 is required; found: $VERSION (install AWS CLI v2 and avoid CLI v1/long-lived keys)"
pass "AWS CLI v2 present: $VERSION"

aws --profile "$PROFILE" configure get region >/dev/null 2>&1 || fail "Profile $PROFILE has no region; configure SSO profile with approved region"
CONFIGURED_REGION="$(aws --profile "$PROFILE" configure get region)"
[[ "$CONFIGURED_REGION" == "$REGION" ]] || fail "Profile $PROFILE region $CONFIGURED_REGION != approved $REGION"
pass "Profile $PROFILE uses region $REGION"

IDENTITY="$(aws --profile "$PROFILE" sts get-caller-identity --output json)"
ACCOUNT_ID="$(echo "$IDENTITY" | python3 -c 'import json,sys; print(json.load(sys.stdin)["Account"])')"
ARN="$(echo "$IDENTITY" | python3 -c 'import json,sys; print(json.load(sys.stdin)["Arn"])')"
if echo "$ARN" | grep -q ':root$'; then
  fail "Refusing to proceed with root identity: $ARN (use IAM Identity Center role profile, never root)"
fi
if [[ "$ARN" != *":assumed-role/"* ]]; then
  fail "Expected an assumed SSO role ARN, got: $ARN (do not use long-lived IAM user access keys)"
fi
if [[ -n "$EXPECTED_ACCOUNT" && "$ACCOUNT_ID" != "$EXPECTED_ACCOUNT" ]]; then
  fail "STS account $ACCOUNT_ID does not match --expected-account-id $EXPECTED_ACCOUNT"
fi
pass "STS assumed role identity verified for account $ACCOUNT_ID"

if [[ -z "$MGMT_PROFILE" ]]; then
  MGMT_PROFILE="$PROFILE"
fi
if aws --profile "$MGMT_PROFILE" --region "$REGION" organizations describe-organization >/dev/null 2>&1; then
  pass "Organizations describe-organization accessible with profile $MGMT_PROFILE"
  aws --profile "$MGMT_PROFILE" --region "$REGION" organizations list-roots --output json >/dev/null
  aws --profile "$MGMT_PROFILE" --region "$REGION" organizations list-accounts --output json >/dev/null
  pass "Organizations roots and account listing accessible"
  aws --profile "$MGMT_PROFILE" --region "$REGION" organizations list-policies --filter SERVICE_CONTROL_POLICY --output json >/dev/null
  pass "Organizations SCP listing accessible (review SCPs manually before Terraform apply)"
else
  echo "  WARN  Organizations describe-organization unavailable with $MGMT_PROFILE (may be single-account mode; document approval)"
fi

if aws_ro cloudtrail describe-trails --include-shadow-trails --output json >/dev/null 2>&1; then
  aws_ro cloudtrail describe-trails --include-shadow-trails --output json | \
    python3 -c 'import json,sys; d=json.load(sys.stdin); assert d.get("trailList"), "no CloudTrail trails visible"; print("  PASS  CloudTrail trails visible:", len(d["trailList"]))'
else
  echo "  WARN  CloudTrail describe-trails failed (check IAM permission; baseline must be verified)"
fi

if aws_ro budgets describe-budgets --account-id "$ACCOUNT_ID" --output json >/dev/null 2>&1; then
  aws_ro budgets describe-budgets --account-id "$ACCOUNT_ID" --output json | \
    python3 -c 'import json,sys; d=json.load(sys.stdin); b=d.get("Budgets",[]); assert b, "no budgets configured"; print("  PASS  Budgets configured:", len(b))'
else
  echo "  WARN  Budgets describe-budgets unavailable; verify Budgets/Cost Anomaly Detection in console or use billing profile"
fi
if [[ -n "$BILLING_PROFILE" && "$BILLING_PROFILE" != "$PROFILE" ]]; then
  if aws --profile "$BILLING_PROFILE" --region us-east-1 budgets describe-budgets --account-id "$ACCOUNT_ID" --output json >/dev/null 2>&1; then
    pass "Billing profile can read budgets"
  else
    echo "  WARN  Billing profile could not read budgets"
  fi
fi

if [[ "$INCLUDE_CE" == "1" ]]; then
  # Cost Explorer API is us-east-1/global and may incur a small per-request charge; opt-in only.
  aws --profile "$PROFILE" --region us-east-1 ce get-anomaly-monitors --output json >/dev/null 2>&1 \
    && pass "Cost Anomaly Detection monitors API accessible" \
    || echo "  WARN  Cost Anomaly Detection API unavailable or not permitted (verify console)"
  aws --profile "$PROFILE" --region us-east-1 ce get-cost-and-usage \
    --time-period Start="$(date -u -v-7d +%Y-%m-%d 2>/dev/null || date -u -d '7 days ago' +%Y-%m-%d)",End="$(date -u +%Y-%m-%d)" \
    --granularity MONTHLY --metrics "UnblendedCost" --output json >/dev/null 2>&1 \
    && pass "Cost Explorer get-cost-and-usage accessible" \
    || echo "  WARN  Cost Explorer get-cost-and-usage failed (enabling Cost Explorer can take up to 24h)"
else
  echo "  SKIP  Cost Explorer/Anomaly Detection API calls (pass --include-cost-explorer to opt in)"
fi

if aws_ro cloudwatch describe-alarms --output json >/dev/null 2>&1; then
  pass "CloudWatch alarm listing accessible (verify billing/root-login alarms manually)"
else
  echo "  WARN  CloudWatch describe-alarms failed or not permitted"
fi

if aws_ro guardduty list-detectors --output json >/dev/null 2>&1; then
  echo "  INFO  GuardDuty detector listing accessible (verify enabled detector IDs in console)"
fi
if aws_ro configservice describe-configuration-recorders --output json >/dev/null 2>&1; then
  echo "  INFO  AWS Config recorder listing accessible (verify recording enabled in console)"
fi

echo "== Read-only preflight finished. No resources were created/modified. Attach this output to approval-checklist.md =="
````

### File 7: `platform/aws-account/validate_aws_account_bundle.py`

Full workspace-relative path: `04_APPLICATION/ecommerce-platform/platform/aws-account/validate_aws_account_bundle.py`

Status: `NEW` — Offline validator for reference 44: mermaid block count/syntax starter, required topics, JSON/profile/checklist, bash -n, and no mutating AWS CLI calls in preflight script.

````text
#!/usr/bin/env python3
"""Offline local validation for reference 44 AWS account bundle and markdown guide.
Does not call AWS or require credentials."""
from pathlib import Path
import json
import re
import subprocess
import sys

APP_ROOT = Path(__file__).resolve().parents[2]
BUNDLE = Path(__file__).resolve().parent
DOC = APP_ROOT / "docs" / "44-AWS_ACCOUNT_ORGANIZATION_IDENTITY_BILLING_CONSOLE_SETUP_FULL_REFERENCE.md"


def main():
    assert DOC.is_file(), f"missing doc: {DOC}"
    doc = DOC.read_text()
    mermaid = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    assert len(mermaid) >= 5, f"expected at least 5 mermaid diagrams, found {len(mermaid)}"
    for idx, block in enumerate(mermaid, 1):
        stripped = block.strip()
        assert stripped.startswith(("flowchart", "sequenceDiagram", "graph", "stateDiagram")), f"mermaid block {idx} invalid start"
        assert "```" not in stripped, f"mermaid block {idx} has nested fence"
    required = [
        "root MFA", "Organizations", "OU", "IAM Identity Center", "Permission set",
        "AWS CLI v2", "aws sts get-caller-identity", "aws organizations",
        "CloudTrail", "CloudWatch", "Budgets", "Cost Anomaly Detection", "Cost Explorer",
        "tag policy", "SCP", "teardown", "approval", "NOT EXECUTED",
    ]
    missing = [item for item in required if item.lower() not in doc.lower()]
    assert not missing, f"doc missing required topics: {missing}"

    tag = json.loads((BUNDLE / "tag-policy.json").read_text())
    assert "tags" in tag and {"env", "owner", "purpose", "expiry", "iac-owner", "data-class", "cost-center"}.issubset(tag["tags"])
    scp = json.loads((BUNDLE / "scp-guardrails.template.json").read_text())
    assert scp["Version"] == "2012-10-17" and len(scp["Statement"]) >= 5
    assert any(s.get("Sid") == "DenyLeaveAndCloseAccount" for s in scp["Statement"])
    profiles = (BUNDLE / "cli-profiles.example").read_text()
    for required_profile in ["[profile course-dev]", "[sso-session ecom-course]", "sso_start_url", "sso_role_name"]:
        assert required_profile in profiles
    checklist = (BUNDLE / "approval-checklist.md").read_text()
    assert "PENDING" in checklist and "No Terraform or AWS resource creation" in checklist
    script = BUNDLE / "verify-aws-account-setup.sh"
    subprocess.run(["bash", "-n", str(script)], check=True)
    script_text = script.read_text()
    assert "--include-cost-explorer" in script_text
    assert "aws --profile \"$PROFILE\" --region \"$REGION\"" in script_text
    # Ensure the preflight script contains no mutating AWS CLI operations.
    mutating = re.findall(r"\baws\b[^\n]*(create-|delete-|put-|update-|terminate-|start-|stop-|run-|modify-|attach-|detach-)", script_text)
    assert not mutating, f"preflight script appears to contain mutating calls: {mutating}"
    print(f"OK: reference 44 local bundle validated: {len(mermaid)} mermaid diagrams, tag/SCP JSON valid, profile template present, read-only script bash -n passed, no mutating AWS calls")


if __name__ == "__main__":
    main()
````


## Validation commands and actual evidence

```bash
cd 04_APPLICATION/ecommerce-platform
python3 platform/aws-account/validate_aws_account_bundle.py
bash -n platform/aws-account/verify-aws-account-setup.sh
python3 platform/aws-account/validate_aws_account_bundle.py  # re-run after any doc edit
python3 scripts/verify_secrets_scan.py --root "$PWD"
```

### Actual local evidence recorded on 2026-12-17

- `python3 platform/aws-account/validate_aws_account_bundle.py` → `OK: reference 44 local bundle validated: ... mermaid diagrams, tag/SCP JSON valid, profile template present, read-only script bash -n passed, no mutating AWS calls` (6 Mermaid diagrams in this document; exact count printed by validator).
- `bash -n platform/aws-account/verify-aws-account-setup.sh` → exit 0 (syntax valid).
- Secret-scan gate `verify_secrets_scan.py` → canary self-test + real tree scan passed (no private keys/high-entropy tokens/tfstate).
- **NOT EXECUTED (explicitly):** any AWS CLI command, Console click, AWS account/organization/Identity Center/budget/CloudTrail/Config/GuardDuty/SCP operation. No AWS credentials/account ID existed in this turn; no cloud resource created; no cloud setup claim made.
- No Java/Gradle source changed by reference 44; final root build from slice 43 remains valid (no rebuild required for docs/scripts only; if code/build files change later run `./scripts/build-all.sh`).

### Honest limitations / deferred items

- AWS setup guide is **not applied or verified in cloud**; all console click paths/CLI commands have not been executed against real AWS in this turn. AWS console labels/API behavior can change; verify against current official AWS docs when executing.
- Example IAM/Identity Center permission-set policies, SCPs, and tag policy are starting templates: exact least-privilege IAM policies for Terraform resources belong to references 45/46; SCP region/global-service behavior and break-glass exceptions require sandbox testing and human approval before attach.
- AWS Organizations/Identity Center account creation requires unique emails, billing/payment method, and human account ownership; cannot be done by scripts in this workspace.
- Cost figures, budgets, Cost Explorer/Anomaly Detection thresholds are learner-approved values; no cost/zero-cost claim is made. AWS Support paid plan, Security Hub, Config aggregator, Control Tower/LZA, external IdP federation are optional/deferred.
- No real AWS credentials, account IDs, or secrets are included; example account ID `111122223333`/`444455556666` are placeholders only.
- This is a documentation/read-only preflight slice; no production Terraform/environment was created.

## Next flow

Reference **45** (`45-AWS_TERRAFORM_BOOTSTRAP_NETWORK_PLATFORM_DATA_FULL_REFERENCE.md`) — Terraform bootstrap remote state, VPC/network, platform/data modules and environments; create/apply only after account/region/budget approval, completed `approval-checklist.md`, and read-only preflight evidence. Do not skip approval or claim cloud verification without executed plan/apply evidence. After 45/46/47, reference 52 covers lifecycle/teardown and 58/62 cover HashiCorp/Confluent cloud labs; all cloud work requires explicit account/region/budget approval and residual/teardown checks.
