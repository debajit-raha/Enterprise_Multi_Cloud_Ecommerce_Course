# L01-02 — E-commerce Use Cases and Customer Journeys

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Explain actors, capabilities and journeys J1-J10; separate product acceptance from operational acceptance.

## Prerequisite check

L01-01. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

Think of a shopping mall. A shopper browses, pays and asks for a receipt. Staff manage products and invoices. Operators keep the lights on and the fire exits working.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 scope: e-commerce use cases, user journeys, catalogue, checkout, invoices, audit and analytics. Uses SYSTEM_CONTEXT_AND_JOURNEYS.md.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Actor
- Capability
- Journey
- Happy path
- Compensation
- Operational journey
- PCI boundary

## Architecture explanation

A journey is a business outcome, not a technical call. J1-J8 cover browsing, checkout, decline, invoice upload/download, duplicate submission, audit and notification. J9-J10 are operational acceptance scenarios. The payment provider hosts card entry, so our platform never stores card data.

## Exact implementation steps

1. Open SYSTEM_CONTEXT_AND_JOURNEYS.md and list actors and capabilities C1-C12.
2. Read J1-J8 and state the business outcome of each.
3. Read J9-J10 and note they are operational.
4. Open 04-checkout-sequence.mmd or its PNG and trace the happy path.
5. Write one sentence per journey in your own words.

## Full code references

- 02_ARCHITECTURE/SYSTEM_CONTEXT_AND_JOURNEYS.md (exists)
- 02_ARCHITECTURE/diagrams/04-checkout-sequence.mmd (exists)
- 02_ARCHITECTURE/DIAGRAM_GUIDE.md section 4 (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SYSTEM_CONTEXT_AND_JOURNEYS.md
  DIAGRAM_GUIDE.md
  diagrams/04-checkout-sequence.mmd
```

## Complete commands

```bash
grep -n "^## \|^### " 02_ARCHITECTURE/SYSTEM_CONTEXT_AND_JOURNEYS.md
sed -n "1,120p" 02_ARCHITECTURE/SYSTEM_CONTEXT_AND_JOURNEYS.md
grep -n "J[0-9]" 02_ARCHITECTURE/SYSTEM_CONTEXT_AND_JOURNEYS.md
```

## Spoken narration

Every technical feature in this course exists to serve a business journey. In this lecture we identify the actors, the capabilities and the ten journeys. Some journeys are customer journeys, and two are operational scenarios used to prove that the platform can be observed and recovered. We also make the payment boundary explicit: the provider handles card entry and our platform never stores card data. Keep these names because every later diagram uses them.

## On-screen action

- Actors and capabilities table.
- Journey map J1-J10.
- Highlight J3, J4, J6 and J7.

## Terminal action

- Run grep for journey headings.
- Open the markdown file.
- Open the checkout sequence PNG.

## Code action

No code changes. If you find an inconsistency, correct only the documentation and record it in the decision log.

## Expected output

The actor and journey list is visible and matches the architecture documents.

## Pause / checkpoint

Name the two operational journeys.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Grep returns too many lines | Limit to the journey section. |
| PNG not opening | Use the SVG or read the Mermaid source. |

## Security and cost implications

No real customer information in any journey example.

## Test evidence

NOT_RUN.

## Exercise

List which journeys require a payment provider call.

## Answer key

Checkout and payment failure/refund journeys; invoice download does not call the payment provider.

## Transition

Next we define the eight services and one-writer data ownership.
