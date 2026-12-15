# L03-08 — Install AWS CLI v2; Configure Credential Profiles and IAM Identity Center SSO; Verify Role Without Exposing Secrets

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Install AWS CLI v2 on macOS/Windows/Linux; configure a named profile using IAM Identity Center SSO when account is approved; verify caller identity without printing secrets.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 8: install AWS CLI v2, credential profiles, IAM Identity Center SSO login and role verification.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- AWS CLI v2
- Profile
- IAM Identity Center
- SSO
- Role
- Credential

## Architecture explanation

AWS CLI v2 is the command-line interface to AWS. No AWS account is approved in Phase A, so installation and version verification can be done locally, but SSO login and role verification are BLOCKED until the human provides account/region/budget after the local exit gate. Never create access keys in a personal file.

## Exact implementation steps

1. Install AWS CLI v2 from official docs `https://docs.aws.amazon.com/cli/latest/userguide/getting-started-install.html`:
   - macOS: download `https://awscli.amazonaws.com/AWSCLIV2.pkg`, install pkg; or `brew install awscli` only if version is v2.
   - Windows: download `https://awscli.amazonaws.com/AWSCLIV2.msi`, run installer, reopen PowerShell.
   - Linux: download official zip `awscli-exe-linux-x86_64.zip` or `awscli-exe-linux-aarch64.zip`, unzip, `sudo ./aws/install`, verify.
2. Verify:
   ```bash
   aws --version
   ```
   Expected `aws-cli/2.x`.
3. When AWS account is approved later, configure SSO using a named profile (do not use default profile for production):
   ```bash
   aws configure sso --profile ecom-dev
   # Enter the SSO start URL, region, account ID and role from the approved account documentation.
   aws sso login --profile ecom-dev
   aws sts get-caller-identity --profile ecom-dev
   ```
4. Verify configuration without printing secrets: `aws configure list --profile ecom-dev` (never cat ~/.aws/credentials in recordings).
5. No account is approved now: stop after installation/version check and mark SSO/role verification `BLOCKED — awaiting AWS account approval`. Do not invent a role ARN or account ID.

## Full code references

- 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
- 03_COMPATIBILITY/README.md
- tools-versions.yaml
- 08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md

No application source code is created in this lecture unless the lecture explicitly provides a complete lab script (preflight scripts are lab scripts, not application code).

## Updated new file tree and file structure

```text
~/ecommerce-course/
08_COURSE_CONTENT/PART_03/lectures/
```

## Complete commands

```bash
aws --version
# When account is approved only:
aws configure sso --profile ecom-dev
aws sso login --profile ecom-dev
aws sts get-caller-identity --profile ecom-dev
aws configure list --profile ecom-dev
```

## Spoken narration

AWS CLI v2 is installed and verified locally. Because this course is local-first and no AWS account is approved yet, we stop after the version check. When the account is approved we will use IAM Identity Center SSO with a named profile, never long-lived access keys. The SSO login and role verification steps are written down but marked blocked. Do not invent an account ID or role ARN.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

AWS CLI v2 version prints. SSO/role verification expects `aws-cli/2.x`; SSO commands are BLOCKED until account approval.

## Pause / checkpoint

Show `aws --version`; explain why SSO/role verification is blocked until account/region/budget approval.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| aws command not found | Reopen terminal; check PATH and installer output. |
| Wrong CLI major version | Install AWS CLI v2 from official docs; remove old v1 path. |
| SSO login fails later | Check start URL, region, account/role and system clock; do not paste tokens. |
| Tempted to create access key | Stop; use IAM Identity Center/SSO as approved. |

## Security and cost implications

Never create or commit long-lived access keys; never screenshot credentials/tokens; `aws configure list` redacts secrets, but still avoid showing account IDs in public recordings.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Install AWS CLI v2 and record version; write the exact future SSO commands without running them.

## Answer key

`aws --version` shows 2.x; future commands are `aws configure sso --profile ecom-dev`, `aws sso login --profile ecom-dev`, `aws sts get-caller-identity --profile ecom-dev`.

## Transition

L03-09 installs Terraform, provider plugin cache, Confluent CLI, Azure CLI, gcloud CLI, Vault, Packer and Consul CLI.
