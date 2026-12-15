# Compatibility Research — Terraform, OpenTofu and AWS/Azure/GCP Providers

- Family: Terraform, OpenTofu comparison, and AWS/Azure/GCP Terraform providers
- Research date: 2026-12-15
- Status: CANDIDATE — no Terraform/OpenTofu proof yet
- Follows: Prompt 02 (one named technology family at a time)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| Terraform install page | https://developer.hashicorp.com/terraform/install | Current observed Terraform 1.17.3; supported macOS, Windows, Linux, FreeBSD, OpenBSD, Solaris binary targets |
| Terraform releases index | https://releases.hashicorp.com/terraform/index.json | Stable releases through 1.17.3 |
| Terraform LICENSE | https://github.com/hashicorp/terraform/blob/main/LICENSE | Business Source License 1.1 for Terraform 1.6.0 or later; not open source |
| HashiCorp licensing FAQ | https://hashicorp.com/en/license-faq | BSL interpretation and provider licensing context (page returned 429 during automated fetch; verify manually before publishing legal guidance) |
| OpenTofu install docs | https://opentofu.org/docs/intro/install/ | Installation paths: Alpine, .deb, FreeBSD, Fedora, RPM, Snap, Homebrew, Windows, Docker/OCI, standalone |
| OpenTofu releases | https://github.com/opentofu/opentofu/releases | Current observed release v1.13.11 (2026-11-30) |
| OpenTofu LICENSE | https://github.com/opentofu/opentofu/blob/main/LICENSE | Mozilla Public License 2.0 (MPL-2.0) |
| AWS provider release | https://github.com/hashicorp/terraform-provider-aws/releases/tag/v6.75.0 | Current observed v6.75.0 (2026-12-03) |
| AzureRM provider release | https://github.com/hashicorp/terraform-provider-azurerm/releases/tag/v5.16.0 | Current observed v5.16.0 (2026-12-03) |
| Google provider release | https://github.com/hashicorp/terraform-provider-google/releases/tag/v8.12.0 | Current observed v8.12.0 (2026-11-17) |
| Terraform Registry AWS provider | https://registry.terraform.io/providers/hashicorp/aws/latest | Provider source `hashicorp/aws`; install via `terraform init`; verify exact constraints in proof |
| Terraform Registry AzureRM provider | https://registry.terraform.io/providers/hashicorp/azurerm/latest | Provider source `hashicorp/azurerm`; verify exact constraints in proof |
| Terraform Registry Google provider | https://registry.terraform.io/providers/hashicorp/google/latest | Provider source `hashicorp/google`; verify exact constraints in proof |
| Provider licenses (GitHub API) | https://api.github.com/repos/hashicorp/terraform-provider-aws/license | MPL-2.0 for AWS; AzureRM and Google also MPL-2.0 |

## Candidate selection and why

| Component | Candidate | Why | Status |
|---|---|---|---|
| Terraform CLI | 1.17.3 | Current official install page and releases index at access date; primary IaC per ADR-0010 | CANDIDATE |
| OpenTofu | v1.13.11 | Current official release observed 2026-11-30; open-source comparison path only, not primary IaC | CANDIDATE / comparison-only |
| AWS provider | 6.75.0 | Current official release observed 2026-12-03; source `hashicorp/aws` | CANDIDATE |
| AzureRM provider | 5.16.0 | Current official release observed 2026-12-03; comparison-only Azure track | CANDIDATE |
| Google provider | 8.12.0 | Current official release observed 2026-11-17; comparison-only GCP track | CANDIDATE |

The architecture remains **Terraform primary**; OpenTofu is a comparison lab only and cannot become
primary without a new ADR. Providers are MPL-2.0; Terraform CLI 1.6+ is BSL-1.1 source-available,
not open source. Course distribution must not imply Terraform is open source or offer a competing
hosted/embedded Terraform service. Record legal review before any commercial redistribution.

## Supported OS/architectures (official install pages)

| Tool | Official install targets observed | Local proof status |
|---|---|---|
| Terraform 1.17.3 | macOS amd64/arm64; Windows 386/amd64/arm64; Linux 386/amd64/arm/arm64/s390x; FreeBSD/OpenBSD/Solaris targets | Local Terraform 1.17.2 on darwin_arm64; older than candidate; no plan/apply proof |
| OpenTofu v1.13.11 | Alpine/apk, Debian/Ubuntu deb, FreeBSD, Fedora, RHEL/rpm, Snap, Homebrew, Windows, Docker/OCI, standalone Linux/macOS/Windows/BSD | OpenTofu not installed locally; no proof |
| Providers | Distributed by registry per OS/architecture; verify `terraform init` downloads matching platform packages | No provider download/proof run |

## Provider compatibility constraints

1. Exact provider versions must be pinned in `required_providers` and `.terraform.lock.hcl` committed
   per root module; never use `latest`.
2. Terraform 1.17.3 with AWS 6.75.0, AzureRM 5.16.0 and Google 8.12.0 is a **candidate**, not a
   proven combination. Run `terraform init -backend=false` / `validate` / `plan` in a no-cloud proof
   before promotion.
3. OpenTofu compatibility with Terraform registry providers must be proven with `tofu init` and
   validation; do not assume byte-for-byte equivalence. OpenTofu documents v1.x compatibility
   promises for its own CLI/language behaviour, not a blanket guarantee for every provider version.
4. AWS provider 6.x has breaking changes from 5.x; use `required_version` and provider constraints,
   avoid implicit loopback/insecure registry assumptions, and review upgrade guides.
5. AzureRM 5.x and Google 8.x each have their own migration and provider configuration rules; verify
   authentication, plugin protocol and state compatibility before any cross-provider module reuse.
6. One Terraform state per root/environment; never mix AWS, Azure and GCP provider resources in one
   state. Use separate roots and state backends.
7. Do not run `terraform apply` or create cloud resources during COMP-01. Proof is local plan/validate
   only or an explicitly approved no-cloud test.
8. Remote state backend choice (S3 native locking vs lock table) remains verification work in COMP-01.

## Licensing summary

| Component | License observed | Course note |
|---|---|---|
| Terraform CLI 1.6+ (including candidate 1.17.3) | Business Source License 1.1 | Source-available, not open source; review BSL terms and HashiCorp FAQ before redistribution or hosted/embedded use |
| OpenTofu v1.13.11 | Mozilla Public License 2.0 | Open-source comparison path |
| AWS, AzureRM, Google providers | MPL-2.0 | Provider binaries are MPL-2.0 per GitHub license metadata |

## Proof plan (not yet run)

1. Confirm whether the local Terraform 1.17.2 is acceptable for Phase A or upgrade to 1.17.3 with
   checksum verification; record exact binary source and checksum.
2. Install OpenTofu v1.13.11 only for the comparison lab (or mark comparison lab blocked).
3. Create a minimal local Terraform root under `03_COMPATIBILITY/proofs/terraform/` only when
   approved; no cloud credentials; use `required_version = "1.17.3"`, provider source declarations
   and `terraform init -backend=false`, `terraform validate`.
4. If provider downloads are required, prove the exact AWS/AzureRM/Google versions and lock file;
   do not run plan/apply against a real cloud account without approval and budget.
5. Repeat with OpenTofu for the comparison row; record any divergence.
6. Promote rows from `CANDIDATE` only after actual command output is saved.

## Blockers

- Local Terraform is 1.17.2 (candidate is 1.17.3); no provider download or validate proof has run.
- OpenTofu not installed; no comparison proof.
- No provider authentication, backend or state proof exists; no cloud account is authorized.
- AzureRM/Google are comparison-only; no cross-provider compatibility proof.
- Terraform BSL terms and HashiCorp FAQ must be reviewed manually before publishing licensing lessons.
