# L01-11 — Decision Stories and Trade-offs

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 01
- Source of truth: see `../RESOURCE_MAP.md`; update this file when an ADR, diagram, command or evidence changes
- Code implemented by this lecture: **NONE** (architecture orientation)

## Purpose

Use the decision-story format to explain a technical decision with analogy, options, trade-offs and a class question.

## Prerequisite check

L01-10. If the previous lecture checkpoint was not completed, repeat it before continuing.

## Story

A good architecture teacher does not say use Kafka because it is popular. They say here is the noticeboard problem, here are three options, here is what we chose and here is what we gave up.

## Where the analogy is not exact

The story is a teaching analogy, not a literal deployment diagram. People do not literally ask a software directory or drop files into a physical box; the real component names, boundaries and numbered flows are in the Technical mapping, Architecture explanation and the diagrams listed in this lecture. Use the story to remember the idea, then use the diagram and source file to explain the real system.

## Technical mapping

Part 01 architecture baseline and course teaching style. Uses DECISION_STORIES.md and ADR_TEMPLATE.md.

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- Analogy
- Trade-off
- Rejected option
- Decision sentence
- Class question

## Architecture explanation

A decision story has five parts: real-life analogy, decision in one sentence, why it fits, what we give up and a class question. It must not use an analogy that implies a component does something it does not. Consul is a directory, not the front door.

## Exact implementation steps

1. Read DECISION_STORIES Story 2 checkout, Story 3 outbox and Story 9 Consul.
2. Identify the rejected option and the cost of the chosen option.
3. Use ADR_TEMPLATE.md story analogy to explain one decision in five sentences.
4. Ask a partner your class question and compare answers.

## Full code references

- 02_ARCHITECTURE/DECISION_STORIES.md (exists)
- 02_ARCHITECTURE/ADR_TEMPLATE.md (exists)
- 02_ARCHITECTURE/DECISION_LOG.md (exists)

No application source code is created in Part 01. A path marked `NOT CREATED` must be implemented in a later work package; do not invent it here.

## Updated new file tree and file structure

```text
02_ARCHITECTURE/
  DECISION_STORIES.md
  ADR_TEMPLATE.md
  DECISION_LOG.md
```

## Complete commands

```bash
grep -n "^## Story" 02_ARCHITECTURE/DECISION_STORIES.md
sed -n "20,70p" 02_ARCHITECTURE/DECISION_STORIES.md
```

## Spoken narration

A decision story is how we make architecture understandable without hiding the trade-offs. Each story starts with a real-life situation, states the decision in one sentence, and then admits what the team gives up. For example, the cashier and stockroom story explains synchronous checkout, but it also explains that checkout now depends on the stockroom and the card machine being available. The outbox story explains why we write the receipt before announcing the sale. A good story never pretends that a component does something it cannot do.

## On-screen action

- Story template: analogy, decision, why, give up, question.
- Show checkout story and outbox story.

## Terminal action

- Open DECISION_STORIES.md.
- List the story headings.
- Open ADR_TEMPLATE.md.

## Code action

No code. Write your own five-sentence story in notes.

## Expected output

You can state the decision and the trade-off clearly.

## Pause / checkpoint

What is the cost of the outbox pattern?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| Story too long | Limit to five sentences and one trade-off. |

## Security and cost implications

No real customer stories or PII.

## Test evidence

NOT_RUN.

## Exercise

State one rejected option for checkout and why it was rejected.

## Answer key

All asynchronous events was rejected because the shopper would have to poll and failure is not a deterministic answer; event sourcing was deferred as too advanced for the first slice.

## Transition

Next we look at real data and test evidence.
