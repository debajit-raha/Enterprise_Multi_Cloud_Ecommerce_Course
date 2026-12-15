# Environment Lifecycle — Design Contract

## Command interface to implement
The final command names may be `make`, shell scripts, PowerShell scripts or a cross-platform task runner. Choose one interface and provide macOS/Linux and Windows equivalents.

| Command | Required behavior |
|---|---|
| `env check` | Confirm CLI tools, credentials, account/subscription/project, region and selected environment. Read-only. |
| `env plan` | Show exact resources to create/change/destroy and estimated cost where tooling supports it. |
| `env up` | Require approved environment; validate; show plan; ask confirmation; provision; deploy; smoke-test; save evidence. |
| `env status` | Show deployed resources, service health and current account/region/project. |
| `env logs` | Retrieve service and infrastructure logs. |
| `env test` | Run selected unit/integration/contract/smoke tests. |
| `env down` | Show exact destroy plan; require typed environment confirmation; destroy only owned disposable resources; preserve IaC and remote state; verify leftovers. |
| `env residual-check` | Inspect resource inventory and known billable leftovers, including retained storage/backups/logs/IPs/networking/registries/managed messaging/third-party SaaS. |
| `env up` again | Recreate the same stack from committed IaC and pinned versions; restore only explicitly retained data. |

## `down` safety requirements
1. Resolve and display account, tenant/project, region, workspace, state key, environment name and resource tags.
2. Refuse production, shared or unknown environments.
3. Show plan/preview and resources with deletion/retention behavior.
4. Ask for explicit confirmation. For destructive cloud changes require typed environment name.
5. Protect Terraform state backend, source repository, IaC, container build definitions and course evidence.
6. Delete disposable application data only when the environment policy says it is disposable.
7. Explicitly handle resources that can outlive a stack: snapshots, backups, retained logs, object buckets, container registries/images, public IPs, NAT gateways, load balancers, DNS, certificates, KMS keys, secrets, managed Kafka/Confluent resources and third-party SaaS clusters.
8. Capture destroy output and final inventory.
9. Report resources not deleted, why, owner, likely billing impact and manual action.
10. Do not claim zero cost. State that billing/usage reporting can be delayed and provider charges can persist until residuals are removed.

## Persistence profiles
- `ephemeral-demo`: all application data disposable; destroy data resources after export/confirmation.
- `retain-demo-data`: retain explicitly named data resources; this may continue to incur charges.
- `production`: never controlled by this course cleanup workflow.

## Recreate
`up` must work from a clean checkout with documented prerequisites, valid credentials and existing protected state backend. For a completely new account, bootstrap the state backend separately and document its small ongoing cost and recovery procedure.
