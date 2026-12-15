# L03-09 — Install Terraform, Provider Plugin Cache, Confluent CLI, Azure CLI, gcloud CLI, Vault, Packer and Consul CLI

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Prerequisites: L03-01
- Code implemented by this lecture: **NONE** (workstation setup)
- Source of truth: `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`, official vendor documentation

## Purpose

Install and verify the remaining command-line tools from official sources; configure Terraform plugin cache; record exact versions and unverified status.

## Prerequisite check

L03-01. Complete the prerequisite checkpoints before this lecture; no cloud account is required unless an approval note explicitly says so.

## Story

A practical setup task: follow the official installer, verify the exact version, then record evidence before moving on.

## Where the analogy is not exact

The story is a teaching analogy, not a literal command. Follow the exact OS-specific commands and official installers in the steps; the matrix records candidate versions, not verified cloud results.

## Technical mapping

Blueprint Part 03 unit 9: install Terraform, provider plugin cache, Confluent CLI, Azure CLI, gcloud CLI, Vault, Packer and Consul CLI.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Terraform
- OpenTofu
- Provider plugin cache
- Confluent CLI
- Azure CLI
- gcloud CLI
- Vault
- Packer
- Consul CLI

## Architecture explanation

Terraform is primary IaC; the other tools support later labs. Candidate versions are Terraform 1.17.3, Consul 2.1.1, Vault 2.2.2, Packer 1.16.3, Boundary 0.21.3 and Nomad 2.1.1 (comparison-only); Confluent CLI, Azure CLI and gcloud CLI versions must be verified from their official current release pages in a later proof. HashiCorp tools use Business Source License 1.1 (source-available, not open source); verify exact terms before distribution. None is verified in this lecture; installation commands must be run on the learner workstation with output saved.

## Exact implementation steps

1. Terraform from official `https://developer.hashicorp.com/terraform/install`:
   - macOS: `brew tap hashicorp/tap && brew install hashicorp/tap/terraform`.
   - Windows: download the Windows AMD64 zip from the install page, extract to a tools folder and add it to PATH (or use the official package manager instructions); reopen PowerShell.
   - Linux: follow the official apt/yum repository commands on the install page or use the standalone zip.
   Verify `terraform version` (candidate 1.17.3).
2. Terraform provider plugin cache: create folder and set environment variable in shell profile:
   ```bash
   mkdir -p "$HOME/.terraform.d/plugin-cache"
   export TF_PLUGIN_CACHE_DIR="$HOME/.terraform.d/plugin-cache"
   ```
   Add that export to your zsh/bash profile or Windows user environment variable; reopen terminal. Do not run `terraform init` against cloud.
3. Install Confluent CLI from official docs `https://docs.confluent.io/confluent-cli/current/install.html` (use the documented package manager/binary for your OS), verify `confluent version`.
4. Install Azure CLI candidate 2.94.1 from `https://learn.microsoft.com/en-us/cli/azure/install-azure-cli`:
   - macOS 13+: `brew update && brew install azure-cli`.
   - Windows: `winget install -e --id Microsoft.AzureCLI` or download the official MSI; reopen PowerShell.
   - Linux/WSL: follow the official apt/dnf/zypper/script instructions on the install page.
   Verify `az version`; expected `azure-cli 2.94.1`. The local machine has older 2.76.0; record actual version. Do not run `az login` (comparison-only; no subscription approved).
5. Install Google Cloud CLI candidate 595.0.0 from `https://cloud.google.com/sdk/docs/install`:
   - macOS: `brew install --cask google-cloud-sdk` or follow official package instructions.
   - Windows: run the official installer and reopen PowerShell.
   - Linux: use the official package/tarball for your architecture; the bundled Linux package requires Python 3.11-3.15 (verify official page).
   Verify `gcloud version`; expected 595.0.0. Do not run `gcloud auth login` or create a project (comparison-only; none approved).
6. Install HashiCorp CLIs from official install pages:
   - macOS (Homebrew tap): `brew tap hashicorp/tap` then `brew install hashicorp/tap/vault hashicorp/tap/packer hashicorp/tap/consul hashicorp/tap/boundary hashicorp/tap/nomad`.
   - Windows: download the Windows AMD64 zip for each product from its official install page, extract to a tools folder, add to PATH, reopen PowerShell.
   - Linux: follow the official apt/yum repository commands or use standalone zip per install page.
   Verify `vault version`, `packer version`, `consul version`, `boundary version`, `nomad version`. Expected candidates: Vault 2.2.2, Packer 1.16.3, Consul 2.1.1, Boundary 0.21.3, Nomad 2.1.1.
   - Note: Nomad is comparison-only; ECS Fargate remains primary. Boundary is advanced lab only. Vault dev mode is in-memory and prints a root token that must never be recorded. Consul KV is non-secret config only.
7. Docker image tags are candidates only (verify exact tag/digest later after Docker proof): `hashicorp/consul:2.1.1`, `hashicorp/vault:2.2.2`, `hashicorp/packer:1.16.3`, `hashicorp/boundary:0.21.3`, `hashicorp/nomad:2.1.1`. Do not pull/run in this lecture.
8. Record all exact versions and note that none is cloud-verified; do not run cloud logins (AWS/Azure/GCP), Vault dev server, Consul agent, Packer build, Boundary controller or Nomad agent in COMP-01. Azure/GCP are comparison-only in this run; implementation follows later after the local and AWS vertical slice with explicit approval and separate Terraform roots/state.

## Full code references

- 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
- 03_COMPATIBILITY/README.md
- tools-versions.yaml
- 08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md
- 08_COURSE_CONTENT/PART_03/compatibility-appendix/L03-06-hashicorp-ecosystem-compatibility.md
- 08_COURSE_CONTENT/PART_03/compatibility-appendix/azure-gcp-tools-compatibility.md

No application source code is created in this lecture unless the lecture explicitly provides a complete lab script (preflight scripts are lab scripts, not application code).

## Updated new file tree and file structure

```text
~/ecommerce-course/
08_COURSE_CONTENT/PART_03/lectures/
```

## Complete commands

```bash
terraform version
echo "$TF_PLUGIN_CACHE_DIR"   # PowerShell: $env:TF_PLUGIN_CACHE_DIR
confluent version
az version
gcloud version
vault version
packer version
consul version
boundary version
nomad version
```

## Spoken narration

This lecture installs the remaining CLI tools from official sources: Terraform, Confluent CLI, Azure CLI, gcloud CLI, and the HashiCorp tools Vault, Packer, Consul, Boundary and Nomad. We configure a Terraform provider plugin cache and verify each version command. HashiCorp products use Business Source License 1.1, so we do not call them open source. We do not start dev servers, pull images, log in to cloud providers or create resources. Some versions remain candidates from COMP-01; record what you actually install and do not claim verification.

## On-screen action

- Show the official download page and exact installer.
- Show the verification command and expected version shape.

## Terminal action

- Run the OS-specific install command for your machine.
- Run the verification command captured below.

## Code action

No application code change; only tool installation/configuration files described in the steps.

## Expected output

Each command resolves and prints a version; Terraform plugin cache path set; tools not cloud login/verified.

## Pause / checkpoint

Show version outputs and TF_PLUGIN_CACHE_DIR; list which tools are pending official candidate pin verification.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Command not found | Check PATH and installer; reopen terminal. |
| Wrong package manager tap | Use official HashiCorp tap/URL; remove stale taps if needed. |
| Terraform OpenTofu confusion | Primary is Terraform; OpenTofu comparison only; do not substitute silently. |
| License questions | Terraform 1.6+ is BSL; HashiCorp tools have individual licenses; review before distribution. |

## Security and cost implications

Do not authenticate Azure/GCP/HashiCorp cloud in COMP-01; no credentials or state files; plugin cache must not contain secrets.

## Test evidence

NOT_RUN — instructor must record actual OS output before marking recording-ready.

## Exercise

Record versions for Terraform plus one other CLI and explain TF_PLUGIN_CACHE_DIR.

## Answer key

Terraform version prints 1.17.3 candidate; plugin cache env points to local folder; no cloud login.

## Transition

L03-10 troubleshoots certificate stores, local DNS, proxy, VPN, firewall, ports and trust stores.
