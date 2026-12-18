# Operations

This folder contains the environment lifecycle contract and its tested local/cloud-guarded tooling.

- `ENVIRONMENT_LIFECYCLE.md` is the required command/safety/persistence/recreate contract.
- `environment-lifecycle/` implements reference `52`: `check`, `plan`, `up`, `status`, `logs`, `test`, `down`, `residual-check` with macOS/Linux (`bin/env`) and Windows (`bin/env.cmd`, `bin/env.ps1`) wrappers around the Python core. Local `local-demo` runs only a loopback synthetic probe; cloud `aws-dev` paths are implemented but guarded and **NOT EXECUTED** against AWS (no AWS credentials/account/CLI v2 used). See `environment-lifecycle/README.md` and reference `52` for commands, evidence, guard approvals and honest limitations.
