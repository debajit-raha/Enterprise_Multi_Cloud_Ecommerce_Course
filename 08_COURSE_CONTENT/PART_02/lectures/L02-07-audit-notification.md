# L02-07 — Audit and Notification Boundaries

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Explain why audit and notification are separate downstream consumers with different failure behaviour.

## Prerequisite check

L02-06. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

The accountant keeps a locked diary that is never edited. The mailroom sends letters to customers and retries if the post office is closed. The shop never stops selling because the mailroom is late.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: audit and notification boundaries; uses SERVICE_BOUNDARIES.md, DATA_OWNERSHIP.md and ADR-0004.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Append-only
- Audit record
- Notification attempt
- Retry
- DLQ
- Event idempotency

## Architecture explanation

audit-service consumes all business events and appends records; records are not edited. notification-service consumes order, payment and invoice events and records delivery attempts and retries. Neither is on the checkout critical path. Consumers are idempotent by eventId and commit offsets after the business effect.

## Exact implementation steps

1. Read audit and notification rows in SERVICE_BOUNDARIES.md.
2. Read consumer groups in API_AND_EVENT_INVENTORY.md.
3. Read retention for audit and notification in DATA_OWNERSHIP.md.
4. Explain one failure of notification that must not fail checkout.
5. List one event audit consumes but notification may not.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SERVICE_BOUNDARIES.md
  API_AND_EVENT_INVENTORY.md
  DATA_OWNERSHIP.md
```

## Complete commands

```bash
grep -n -i "audit\|notification" 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md
grep -n -i "audit\|notification" 02_ARCHITECTURE/DATA_OWNERSHIP.md
```

## Spoken narration

Audit and notification are both event consumers, but they have very different jobs. Audit writes an append-only record for accountability and is never edited. Notification sends messages and retries when a provider is slow or unavailable. A mail outage must never stop a customer from placing an order, so neither consumer sits on the checkout critical path. Both must handle duplicate events safely by eventId.

## On-screen action

- Audit vs notification table.
- Consumer failure isolation.
- No email/phone in events.

## Terminal action

- Search audit and notification in API inventory.

## Code action

No code; draw two consumer boxes.

## Expected output

You can distinguish append-only audit from retryable notification and explain why both are asynchronous.

## Pause / checkpoint

Why is an application log not the audit trail? Logs are rotated and redacted; audit records are controlled business evidence.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Consumer groups unclear | Read section 5 matrix in API inventory. |
| Retry confusion | Read ACK-after-commit rule in ADR-0004. |

## Security and cost implications

No raw email/phone in event payload; use pseudonymous refs.

## Test evidence

No runtime test.

## Exercise

Which service owns delivery attempts?

## Answer key

notification-service.

## Transition

Next: analytics and Flink read-model boundary.
