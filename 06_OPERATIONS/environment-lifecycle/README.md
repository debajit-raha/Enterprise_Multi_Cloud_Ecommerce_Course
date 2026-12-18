# Environment Lifecycle Controller (Reference 52)

Repeatable lifecycle commands for one loopback-only local demo environment and one
explicitly guarded disposable AWS environment. The Python core is cross-platform;
small POSIX, CMD and PowerShell wrappers delegate to it.

**Cloud execution status:** the cloud paths (`aws-dev`) are implemented and tested
offline with guards/refusals and mocked unit tests only. Real AWS commands are
**NOT EXECUTED** in this course turn: no AWS credentials, account or AWS CLI v2
were used. Do not run cloud commands without recorded account, region, budget,
profile and expiry approval plus a reviewed Terraform plan.

## Commands

Run from this directory (or call the scripts by path from the workspace root):

| Command | Local (`local-demo`) | Cloud (`aws-dev`, guarded, NOT EXECUTED) |
|---|---|---|
| `./bin/env check -e local-demo` | Read-only Python/probe/port/state check. | Read-only tool/profile/account/expiry preflight plus STS caller identity; requires `ALLOW_CLOUD_READ`. |
| `./bin/env plan -e local-demo` | Shows loopback probe start/keep plan and persistence behavior. | `terraform init` + `terraform plan` preview; requires `ALLOW_CLOUD_READ`; no apply. |
| `./bin/env up -e local-demo --confirm local-demo` | Shows plan, requires typed confirmation, starts synthetic loopback probe, runs smoke checks, writes evidence. | Shows Terraform plan, requires typed environment confirmation, applies reviewed plan, reads outputs, runs HTTP smoke, writes evidence; requires `ALLOW_CLOUD_READ` and `ALLOW_CLOUD_LIFECYCLE=1`. |
| `./bin/env status -e local-demo` | Shows ledger, owned process check, health and evidence counts. | Shows account/region/workspace/state key, Terraform outputs, tagged inventory, ECS service health; read-only. |
| `./bin/env logs -e local-demo --lines 20` | Tails the local JSON-lines probe log. | Reads CloudWatch Logs for the eight service log groups; read-only. |
| `./bin/env test -e local-demo --suite smoke` | Suites: `smoke`, `unit`, `contract`, `integration` (`contract`+`smoke`), `all` (`unit`+`contract`+`smoke`). | Same selection; `unit` runs offline tests, `contract` checks policy/contracts, `smoke` calls guarded cloud HTTP checks. |
| `./bin/env down -e local-demo --confirm local-demo` | Shows destroy/stop plan, requires typed confirmation, verifies and stops only its owned probe, handles runtime/retained data, reports residuals and saves evidence. | Shows `terraform plan -destroy`, requires typed confirmation, applies reviewed destroy plan, collects residual inventory/report and saves evidence; requires write guard. Never destroys source, IaC, evidence or the remote state backend. |
| `./bin/env residual-check -e local-demo` | Reports loopback/disk residuals (`probe-process`, `runtime-data`, `retained-data`, `evidence`, `temp-files`) with owner/billing/manual action. | Runs allowlisted read-only AWS discovery for 15 categories plus protected-source and state-backend rows; three external categories (`confluent-cloud`, `ci-caches`, `saas-trials`) are `MANUAL_REVIEW`. |

Every command requires `-e/--environment`; there is no implicit default. Exit codes:
`0` success, `2` usage, `3` refusal, `4` cloud guard missing, `5` execution/preflight/
health failure, `6` typed confirmation failure. For cloud `down`, exit `0` means the
destroy plan applied, **not** that residual inventory or billing is clean.

## Local quick start (executed locally, no cloud)

```bash
cd 06_OPERATIONS/environment-lifecycle
./bin/env check -e local-demo
./bin/env plan -e local-demo --port 18080
./bin/env up -e local-demo --confirm local-demo --port 18080
./bin/env status -e local-demo
./bin/env logs -e local-demo --lines 10
./bin/env test -e local-demo --suite integration
./bin/env residual-check -e local-demo
./bin/env down -e local-demo --confirm local-demo
./bin/env status -e local-demo
./bin/env up -e local-demo --confirm local-demo --port 18080
./bin/env down -e local-demo --confirm local-demo
```

State, evidence and retained data default under the git-ignored `.lifecycle/` directory.
Use `--state-root <temp-dir>` or `ECOMMERCE_LIFECYCLE_STATE_ROOT=<temp-dir>` to isolate
validation runs. The optional HTTP probe binds only to `127.0.0.1` and exposes
`/health/live`, `/health/ready`, `/api/info`, `/api/synthetic` and a JSON `404`; writes
over HTTP return `405`.

### Persistence profiles and recreate

- `ephemeral-demo` (default, local and cloud): `down` removes disposable runtime logs
  and data but preserves `evidence/` and the lifecycle state ledger.
- `retain-demo-data` (local only): `down` moves synthetic runtime data to
  `retained-data/<timestamp>/`; the next `up` starts a fresh runtime data directory and
  retains earlier snapshots. The third-party/remote data-restore path is not automated
  by this local probe.
- `production`: always refused.

`up` can be repeated from committed IaC/policy with a clean runtime after `down`.
Corrupt state fails closed. A recorded PID is never signalled unless its command line
matches `probe_server.py`, `--instance-token` and the stored per-instance token. Stale
state pointing to a dead or unrelated process requires review and `down` cleanup before
a fresh `up`.

## Platform equivalents

The core is `lifecycle.py` (Python 3.10+). Wrappers:

- macOS/Linux: `./bin/env <command> ...` (uses `PYTHON` or `python3`).
- Windows CMD: `bin\env.cmd <command> ...` (uses `%PYTHON%` or `python`).
- PowerShell (Windows/macOS/Linux): `./bin/env.ps1 <command> ...` (uses `$env:PYTHON`,
  `python3`, or `python`).

Local validation was executed on macOS with Python 3.12.12, Terraform 1.17.2 and Bash.
`aws` CLI v2 is absent here and `pwsh` is not installed, so Windows wrappers and CMD/PowerShell
syntax were inspected but not executed.

## Cloud safety gates (implemented; real cloud NOT EXECUTED)

Cloud commands for `aws-dev` fail closed unless all preflight checks pass:

- `ALLOW_CLOUD_READ=1` (or `--cloud-read`) for read commands; `ALLOW_CLOUD_LIFECYCLE=1`
  for mutating `up`/`down` (write also allows read preflight).
- `LIFECYCLE_EXPECTED_ACCOUNT_ID` or `--expected-account` is exactly 12 digits and must
  match live STS identity; root-account ARNs (`:root`) are refused.
- `LIFECYCLE_EXPIRY` or `--expiry` is a valid future `YYYY-MM-DD`; `up`, `plan`, `check`
  require a future date. Cloud profile allowlist is only `ephemeral-demo`.
- `AWS_PROFILE` or `--aws-profile` names an approved profile; AWS CLI v2 and Terraform
  must be on `PATH`; `backend.hcl` must exist, match state key
  `env/aws-dev/terraform.tfstate`, and contain no placeholder values.
- `up`/`down` review `terraform show` of the saved plan, require `--confirm aws-dev`
  (or interactive typed environment name), apply only that saved plan, delete the plan
  file, capture apply/destroy output plus SHA-256 and residual output in evidence.
- The controller never destroys the source repository, IaC, course evidence or remote
  Terraform state backend; bootstrap state backend stacks are separate.

Cloud `up`/`plan`/`status`/`logs`/`smoke` functions and the cloud test paths were exercised
locally only through mocked unit tests (no real subprocess AWS calls) and no-guard or
preflight-refusal tests using an empty `PATH` and missing tools. The raw cloud flow
(including Terraform state/backend operations and AWS API reads) is **NOT EXECUTED**.

## Offline validation and scans

```bash
cd 06_OPERATIONS/environment-lifecycle
./scripts/run-local-validation.sh
python3 scripts/verify_reference_52.py
python3 scripts/scan_project.py .
```

`run-local-validation.sh` uses a temporary state root, exercises local lifecycle commands
including recreation and `retain-demo-data`, checks refusal/guard failures, runs Python
unit tests, scans the project and validates the reference document sections. It never
invokes AWS or Terraform cloud operations.

## Honest limitations

- Residual checks are a teaching guardrail, not proof of zero cost. AWS billing and usage
  reports can lag (this policy states `24` hours); provider charges can persist until all
  residuals are removed, and external SaaS/Confluent resources require manual review.
- The policy command `aws kms list-keys --region {region} --output json` is intentionally
  account-wide and read-only; it can report unrelated/AWS-managed keys and must be
  manually interpreted. It is not an ownership filter.
- `confluent-cloud`, `ci-caches` and `saas-trials` have no AWS discovery command and are
  always reported `MANUAL_REVIEW`.
- Local mode proves loopback process/persistence/safety mechanics only. It does not prove
  cloud deployment, managed data retention/restore, live JWT/429/WAF behavior, alarms,
  billing settlement, Windows wrapper execution or production suitability.
- `billing_lag_hours=24`, the JSON policy, state ledger and evidence files are local
  course artifacts and do not replace official provider billing statements or budgets.
