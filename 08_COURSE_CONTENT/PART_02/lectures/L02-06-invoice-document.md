# L02-06 — Invoice and Document Boundary

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 02
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram or evidence changes
- Code implemented by this lecture: **NONE** (domain design)

## Purpose

Explain invoice metadata, object storage, upload workflow, quarantine and retention ownership.

## Prerequisite check

L02-05. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

The invoice clerk keeps a paper index card and stores the actual invoice file in a locked filing cabinet. The index card is not the file, and the file is not kept in the card drawer.

## Where the analogy is not exact

The story maps to the domain concepts, not to a literal software screen. Use the Technical mapping and Architecture explanation for the exact boundary, aggregate and event names.

## Technical mapping

Part 02 scope: invoice domain and document workflow; uses SERVICE_BOUNDARIES.md, ADR-0008 and diagram 08.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Invoice
- Document metadata
- Presigned URL
- Quarantine
- Object lifecycle
- Magic bytes

## Architecture explanation

invoice-service owns invoice metadata and status; file bytes live in S3-compatible object storage under pending, accepted and quarantine prefixes. Upload uses a short-lived presigned URL, queue notification, validation of size/magic bytes/checksum and move to accepted or quarantine. Only accepted objects can be downloaded.

## Exact implementation steps

1. Read invoice boundary and ADR-0008.
2. Read invoice upload sequence diagram 08.
3. Find invoice endpoints and events.
4. Check retention table for invoice metadata and documents.
5. List three invalid-upload cases.

## Full code references

- 02_ARCHITECTURE/SERVICE_BOUNDARIES.md (exists)
- 02_ARCHITECTURE/adr/ADR-0008-invoice-and-object-storage.md (exists)
- 02_ARCHITECTURE/diagrams/08-invoice-upload.mmd (exists)
- 02_ARCHITECTURE/DATA_OWNERSHIP.md (exists)

No application source code is created in Part 02. This is a domain design Part; implementation starts after compatibility and repository bootstrap.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  SERVICE_BOUNDARIES.md
  adr/ADR-0008-invoice-and-object-storage.md
  diagrams/08-invoice-upload.mmd
```

## Complete commands

```bash
grep -n -i "invoice\|quarantine\|presigned" 02_ARCHITECTURE/DATA_OWNERSHIP.md
grep -n "invoice" 02_ARCHITECTURE/API_AND_EVENT_INVENTORY.md
```

## Spoken narration

Invoices have two different kinds of data: metadata and the actual document file. The metadata belongs in the invoice service relational database, but the file belongs in object storage. We use a short-lived presigned URL so the browser uploads directly, and a validation worker checks the file before moving it to accepted or quarantine. This separation keeps the database small and keeps invalid files away from users.

## On-screen action

- Invoice metadata vs object storage.
- Upload flow 1-15.
- Quarantine rule.

## Terminal action

- Search invoice endpoints and upload sequence.

## Code action

No code; draw metadata and object store split.

## Expected output

You can explain metadata vs file bytes, upload steps and quarantine.

## Pause / checkpoint

Why is a successful upload not a valid invoice? Upload only stores bytes; validation checks content, magic bytes, size and checksum.

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Upload steps confusing | Follow DIAGRAM_GUIDE section 8 numbers 1-15. |
| Quarantine missing | Read ADR-0008 decision. |

## Security and cost implications

Never log presigned URLs; quarantined files are never served.

## Test evidence

No runtime test.

## Exercise

Where are invoice bytes stored?

## Answer key

In object storage under pending, accepted or quarantine; metadata is in PostgreSQL.

## Transition

Next: audit and notification boundaries.
