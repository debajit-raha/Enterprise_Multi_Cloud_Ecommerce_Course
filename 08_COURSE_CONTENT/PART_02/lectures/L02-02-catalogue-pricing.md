# L02-02 — Catalogue and Pricing Boundary Decision

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Explain catalogue ownership, DynamoDB access patterns and why pricing/promotions are out of scope in v1.

## Prerequisite check

L02-01. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A shop window shows products and prices. A separate promotions team might run coupons later, but in our first shop the price tag belongs to the product.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: catalogue and pricing domain model; uses SERVICE_BOUNDARIES.md, DATA_OWNERSHIP.md and ADR-0002.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Product
- SKU
- Price
- Catalog read model
- GSI
- Conditional write
- Pricing service

## Architecture explanation

Catalogue owns product identity, SKU uniqueness, title, category, status and current price. Price is a product attribute in v1; promotions, coupons and dynamic pricing are out of scope. DynamoDB supports access-pattern-first queries and conditional SKU uniqueness, but not ad-hoc SQL joins.

## Exact implementation steps

1. Read catalogue and pricing sections in SERVICE_BOUNDARIES.md and DATA_OWNERSHIP.md.
2. Identify the catalogue key design and SKU uniqueness rule.
3. List three catalogue events from API_AND_EVENT_INVENTORY.md.
4. Explain why pricing is not a separate bounded context in v1.
5. Check the rejected pricing-service row in SERVICE_BOUNDARIES.md.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)
- 02_ARCHITECTURE/adr/ADR-0002-data-ownership.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SERVICE_BOUNDARIES.md
  DATA_OWNERSHIP.md
  adr/ADR-0002-data-ownership.md
```

## Complete commands

```bash
grep -n -i "catalog\|SKU\|price" 02_ARCHITECTURE/SERVICE_BOUNDARIES.md
sed -n "20,65p" 02_ARCHITECTURE/DATA_OWNERSHIP.md
```

## Spoken narration

In this lecture we choose the catalogue boundary. Catalogue owns the product, its SKU uniqueness and its current price. We keep pricing, promotions and coupons out of the first version because they do not yet have independent invariants or a team that deploys separately. DynamoDB is chosen for access-pattern queries, and SKU uniqueness must use a conditional write rather than a race-prone pre-check. This is a real production habit: do not create a service just because a word exists.

## On-screen action

- Catalogue aggregate table.
- SKU conditional write example.
- Pricing out-of-scope decision.

## Terminal action

- Search SERVICE_BOUNDARIES and DATA_OWNERSHIP for catalogue and price.

## Code action

No code; draw the catalogue access pattern.

## Expected output

You can explain one catalogue aggregate, the SKU conditional write, and why pricing stays an attribute in v1.

## Pause / checkpoint

Why would a pricing service be premature in v1? No separate pricing invariants, promotions or pricing team exist yet; adding it creates a hop without a v1 requirement.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| SKU uniqueness unclear | Read the conditional item rule in DATA_OWNERSHIP. |
| Price storage wrong | Check integer minor units in DATA_OWNERSHIP section 1. |

## Security and cost implications

No real product data in notes unless using the licensed Open Food Facts snapshot.

## Test evidence

No runtime test.

## Exercise

Write the catalogue access pattern for get product by ID and list by category.

## Answer key

PK=PRODUCT#<id>, SK=PRODUCT; GSI1 query by category/status with pagination.

## Transition

Next: inventory and reservation model.
