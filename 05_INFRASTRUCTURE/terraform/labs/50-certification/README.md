# Reference 50 — Terraform Associate/Operations local hands-on labs

This lab set is **local-only and free**: every resource is Terraform's built-in `terraform_data`
resource (no AWS provider, no credentials, no cloud resources, no cost). It proves the Terraform
workflow, modules, variables/locals/outputs, validation, preconditions/checks, moved refactoring,
workspaces, local state, refresh/replace, local-exec provisioner, terraform test, and policy/scanner
gates. Remote S3 backend, real AWS import/apply/destroy, and provider upgrades are **documented
procedures only** requiring reference 44 approval; see doc 50 for exact commands.

Run everything in temporary copies (no state files left in this repository):

```bash
cd 05_INFRASTRUCTURE/terraform
./scripts/run-certification-labs.sh
```

Files:
- `lab-01-basics/` — inputs, validation, locals, outputs, terraform test (`basics.tftest.hcl`).
- `modules/naming/` — tiny reusable module used for composition and moved-block refactoring.
- `lab-02-modules/` — module composition root + module test.
- `lab-03-refactor/stage1|stage2` — `moved` block refactor from `module.old` to `module.new`.
- `lab-04-lifecycle/` — `depends_on`, `lifecycle.precondition`, `check` block, local-exec provisioner.
- `lab-05-testing/` — terraform test plan + validation-failure drill.
