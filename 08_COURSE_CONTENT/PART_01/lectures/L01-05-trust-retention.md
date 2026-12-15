# L01-05 — SLOs, Retention, Privacy and Trust Boundaries

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Explain trust boundaries, no-card-data rule, PII minimisation, retention periods and audit versus logs.

## Prerequisite check

L01-04. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A bank has a public lobby, a staff corridor and a vault. Visitors stay in the lobby; staff enter the corridor with a badge; only authorised staff open the vault.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 scope: privacy, trust boundaries, retention, auditability. Uses SECURITY_AND_INGRESS.md, DATA_OWNERSHIP.md section 6 and ADR-0006.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Trust boundary
- PII
- Data classification
- Retention
- Audit trail
- Redaction

## Architecture explanation

The public enters through the edge into private services. Internal calls use workload identities, not a user token reused as service identity. The payment provider hosts card entry, so card data never reaches our services. Logs are redacted and separate from append-only audit records. Demo retention values are proposals and require privacy review in production.

## Exact implementation steps

1. Read SECURITY_AND_INGRESS.md sections 3-5.
2. Read DATA_OWNERSHIP.md section 6 and list retention for logs, traces, orders and audit.
3. Find the no-card-data rule.
4. Write the difference between an application log and an audit record.
5. Note the two labelled safety exceptions: synthetic identities and sandbox payments.

## Full code references

- 02_ARCHITECTURE/SECURITY_AND_INGRESS.md (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)
- 02_ARCHITECTURE/adr/ADR-0006-identity-and-authorization.md (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SECURITY_AND_INGRESS.md
  DATA_OWNERSHIP.md
  adr/ADR-0006-identity-and-authorization.md
```

## Complete commands

```bash
grep -n -i "card\|PCI\|trust\|boundary" 02_ARCHITECTURE/SECURITY_AND_INGRESS.md
sed -n "128,160p" 02_ARCHITECTURE/DATA_OWNERSHIP.md
```

## Spoken narration

Security depends on knowing where one trust zone ends and another begins. In this lecture we identify the public edge, the private application, the data stores and the external payment provider. The payment provider collects card details, so our services never see or store the card number. We keep application logs separate from append-only audit records because they serve different purposes. We also review the demo retention periods, which are course proposals and not legal advice for a production system.

## On-screen action

- Trust boundary zones diagram.
- No-card-data rule.
- Retention table excerpts.

## Terminal action

- Open SECURITY_AND_INGRESS.md.
- Search for card and PCI.
- Open DATA_OWNERSHIP.md retention table.

## Code action

No code. If you find a real secret or PII in notes, delete it immediately.

## Expected output

The documents state no card data is stored and list retention periods.

## Pause / checkpoint

Name the two labelled safety exceptions in the dataset policy.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Retention table not found | Search for Data classification and retention. |
| Card rule unclear | Read section 5 of SECURITY_AND_INGRESS.md. |

## Security and cost implications

No real PII or card data.

## Test evidence

NOT_RUN.

## Exercise

Explain why audit records must not be editable.

## Answer key

They are accountability evidence; corrections should be new records, not edits.

## Transition

Next we learn to read the system context and request path diagrams.
