# L03-06 (Compatibility Appendix) — Consul, Vault, Packer, Boundary and Nomad Compatibility Check

- Status: **DRAFT — NOT RECORDING-READY**
- Note: Blueprint Part 03 L03-06 is the Node.js installation lecture. This appendix records the HashiCorp ecosystem compatibility family without replacing that installation unit.
- Source of truth: `03_COMPATIBILITY/RESEARCH_hashicorp_ecosystem.md`, `COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`

## Purpose

Explain candidate versions, BSL 1.1 licensing, OS/architecture and Docker constraints, roles and verification commands for Consul, Vault, Packer, Boundary and Nomad.

## Prerequisite check

L03-01 to L03-05 passed; Java 21 and Docker CLI checks recorded; no HashiCorp services required.

## Story

A secure office needs a directory (Consul), a safe (Vault), a way to build identical doors (Packer), an escort desk for restricted rooms (Boundary) and an alternative building manager kept for comparison (Nomad).

## Where the analogy is not exact

These are software processes and APIs, not physical objects. Consul is not a secret store, Boundary is not application login, Nomad is not the primary runtime, and Packer builds images rather than Fargate task images.

## Technical mapping

Consul 2.1.1 (discovery/config/intentions), Vault 2.2.2 (secrets), Packer 1.16.3 (AMI/image build), Boundary 0.21.3 (advanced operator access), Nomad 2.1.1 (comparison only). All are BSL 1.1 source-available; verify official terms.

## Terminology

Consul, Vault, Packer, Boundary, Nomad, BSL 1.1, dev mode, ACL, intention, AMI, controller/worker.

## Architecture explanation

These tools are independent processes, not Java libraries. Consul/Vault expose HTTP/DNS APIs; no Spring Cloud Consul/Vault adapter is selected in v1. Dev modes are local-only, in-memory or single-node and not production. Docker local stack is older and no HashiCorp image pull/run proof exists. No cloud login or resource is approved.

## Exact implementation steps

1. Read `03_COMPATIBILITY/RESEARCH_hashicorp_ecosystem.md`.
2. Verify CLI versions from L03-09: `consul version`, `vault version`, `packer version`, `boundary version`, `nomad version`.
3. Record candidate Docker tags without pulling: `hashicorp/consul:2.1.1`, `hashicorp/vault:2.2.2`, `hashicorp/packer:1.16.3`, `hashicorp/boundary:0.21.3`, `hashicorp/nomad:2.1.1`; verify exact tags/digests later.
4. Read licensing/BSL page and circle that these are not open source; record human review requirement.
5. Stop before `consul agent -dev`, `vault server -dev`, `packer build`, `boundary dev` or `nomad agent -dev`.

## Full code references

- `03_COMPATIBILITY/RESEARCH_hashicorp_ecosystem.md`
- `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`
- `tools-versions.yaml`
- `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`

## Updated new file tree and file structure

`03_COMPATIBILITY/RESEARCH_hashicorp_ecosystem.md`, `03_COMPATIBILITY/evidence/env-hashicorp-2026-12-15.txt`, `08_COURSE_CONTENT/PART_03/compatibility-appendix/L03-06-hashicorp-ecosystem-compatibility.md`.

## Complete commands

```bash
consul version
vault version
packer version
boundary version
nomad version
grep -nE "consul|vault|packer|boundary|nomad" 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
```

## Spoken narration

In this compatibility appendix we check the HashiCorp ecosystem. Consul is the service directory, Vault is the secret safe, Packer builds images, Boundary is an advanced operator-access tool and Nomad is a comparison-only scheduler. All are candidates under Business Source License 1.1, not open source. We verify CLI versions from L03-09 and record Docker tags without pulling or starting anything. No Spring Cloud adapter is selected, and no dev server, root token or cloud login is used in COMP-01.

## On-screen action

Show the five components and roles; show BSL 1.1 warning; show candidate Docker tags; show blocked proof status.

## Terminal action

Run only the five `--version`/`version` commands if CLIs are installed; otherwise record missing tools.

## Code action

No code, container, Vault policy, Consul config, Packer template, Boundary controller or Nomad job is created.

## Expected output

CLI version commands resolve to candidate versions (Consul 2.1.1, Vault 2.2.2, Packer 1.16.3, Boundary 0.21.3, Nomad 2.1.1) or are recorded as missing; no Docker/cloud action.

## Pause / checkpoint

Explain BSL 1.1 status and why Nomad/Boundary are not first-demo dependencies.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| CLI not found | Use L03-09 official install steps; reopen terminal/PATH. |
| Think tools are open source | Read BSL page; do not label them open source. |
| Want to run Vault dev server | Stop; dev root token/in-memory risk and COMP-01 forbids service start. |
| Docker image tag unclear | Verify tag/digest on official Docker Hub later; no pull in COMP-01. |

## Security and cost implications

No secrets or dev root tokens; BSL licence review; no cloud cost; no services started.

## Test evidence

NOT_RUN — compatibility record only; proof blocked.

## Exercise

List the five tools, one job each, and the licence caveat.

## Answer key

Consul discovery/config/intentions; Vault secrets; Packer image builds; Boundary advanced operator access; Nomad comparison-only; all BSL 1.1 source-available, verify terms.

## Transition

L03-07 installs Python virtual environments; the HashiCorp compatibility proof remains blocked until Docker/CLI proof turns.
