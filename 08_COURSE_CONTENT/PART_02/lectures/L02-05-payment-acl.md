# L02-05 — Payment Boundary and Anti-Corruption Layer

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Explain payment state ownership, provider adapter, PCI boundary, idempotency and reconciliation.

## Prerequisite check

L02-04. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A shop does not print its own banknotes. It uses a payment terminal from a trusted provider and records only the receipt reference.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: payment capability and anti-corruption layer; uses SERVICE_BOUNDARIES.md, SECURITY_AND_INGRESS.md and ADR-0006.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- PaymentTransaction
- Payment intent
- Capture
- Refund
- Provider reference
- Anti-corruption layer
- Idempotency key
- Reconciliation

## Architecture explanation

Payment-service owns payment transaction state and wraps the external provider behind an adapter. Our systems never receive or store card data; card entry is hosted by the provider. An idempotency key prevents double charge on retry. Timeouts can create unknown outcomes, so the service queries provider state or reconciles before retrying.

## Exact implementation steps

1. Read payment row and boundary justification in SERVICE_BOUNDARIES.md.
2. Read payment endpoint list in API_AND_EVENT_INVENTORY.md.
3. Read no-card-data rule in SECURITY_AND_INGRESS.md.
4. Identify where provider references are stored in DATA_OWNERSHIP.md.
5. Explain why payment is a separate service even if provider offers hosted checkout.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md (exists)
- 02_ARCHITECTURE/SECURITY_AND_INGRESS.md (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SERVICE_BOUNDARIES.md
  API_AND_EVENT_INVENTORY.md
  SECURITY_AND_INGRESS.md
  DATA_OWNERSHIP.md
```

## Complete commands

```bash
grep -n -i "payment\|card\|PCI" 02_ARCHITECTURE/SECURITY_AND_INGRESS.md
grep -n "/v1/payments" 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md
```

## Spoken narration

Payment is a security boundary, not just another CRUD service. Payment-service owns the transaction state and talks to an external provider through an adapter so provider details do not leak into order or inventory. The customer enters card details in the provider hosted page, which means our systems never store card numbers. Idempotency protects against double charges, and a timeout is treated as an unknown outcome until we query the provider state. This is a realistic enterprise pattern called an anti-corruption layer.

## On-screen action

- Payment adapter boundary.
- No-card-data rule.
- Timeout unknown-outcome flow.

## Terminal action

- Search payment endpoints and card rules.

## Code action

No code; draw provider adapter boundary.

## Expected output

You can explain the provider adapter, payment state and no-card-data boundary.

## Pause / checkpoint

Why does a timeout require querying provider state before retry? The charge may have succeeded even though the response was lost.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| PCI scope unclear | Read section 5 of SECURITY_AND_INGRESS. |
| Unknown outcome unclear | Read ADR-0003 timeout rule. |

## Security and cost implications

Use Stripe test mode and provider test cards only. Never store card data.

## Test evidence

No runtime test.

## Exercise

What does payment-service store instead of card data?

## Answer key

Payment transaction state, amount/currency and provider reference only.

## Transition

Next: invoice and document boundary.
