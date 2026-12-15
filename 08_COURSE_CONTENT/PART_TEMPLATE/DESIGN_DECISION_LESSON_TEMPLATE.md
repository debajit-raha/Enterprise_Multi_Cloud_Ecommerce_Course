# Design Decision Lesson Template (Instructables-Ready)

- Template status: DRAFT
- Use for: one architecture decision per lesson, not a whole Part
- Source of truth: `02_ARCHITECTURE/DECISION_LOG.md`, related ADR, `DIAGRAM_GUIDE.md`
- Rule: a lesson is not recording-ready until the diagram is human-reviewed and the evidence exists

## 1. Lesson identity

| Field | Fill in |
|---|---|
| Part / lecture ID | |
| Title | |
| Decision ID | D-___ |
| ADR | ADR-____ |
| Diagram | `diagrams/___.mmd` |
| Dataset version | |
| Estimated time | |
| Cost risk | `NONE` / `LOCAL_ONLY` / `AWS_TIME_BOXED` |
| Status | `DRAFT` / `REVIEWED` / `RECORDING_READY` |

## 2. Learning outcomes

By the end, the learner can:

1. Explain the problem in their own words.
2. Compare at least three options with one trade-off each.
3. Read the diagram and follow the numbered flow.
4. Run the demonstration with real services and the pinned dataset.
5. Interpret the evidence and state one limitation.

## 3. The story hook (60-90 seconds)

Write a short real-life analogy. It must map to the actual components, not just decorate the slide.

```text
Imagine ...
The shop is ...
The cashier is ...
The stockroom is ...
The noticeboard is ...
The mistake we are avoiding is ...
```

Do not use a story that implies a component does something it does not do. For example, do not call
Consul "the front door"; it is the building directory.

## 4. The problem

- What breaks if we do nothing?
- Who feels the pain: shopper, staff, operator, finance?
- What is the smallest realistic failure we can demonstrate?
- Which decision log entry records this?

## 5. Options and trade-offs

| Option | What it buys | What it costs | Why not chosen |
|---|---|---|---|
| A | | | |
| B | | | |
| C (chosen) | | | |

Rules:

- At least one rejected option must be genuinely attractive.
- Do not invent a straw man.
- State the cost of the chosen option, not only its benefit.

## 6. The decision

> **Decision:** one clear sentence.

- Why now?
- What would make us revisit it?
- Which condition would prove it wrong?

## 7. Diagram walkthrough

Paste the diagram image or link it. Then give the numbered reading:

1. Start at ...
2. Follow ...
3. Notice ...
4. Stop at ...

State explicitly:

- what the diagram leaves out;
- which arrow is control, not data;
- which component is not on the request path;
- what a learner should not infer.

## 8. Demonstration with real services

| Step | Command or action | Expected output | Evidence |
|---|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |

Rules:

- Use real PostgreSQL, Kafka, Consul, Flink, ELK or AWS services as the lesson requires.
- Use the pinned dataset and record its checksum.
- No fake service in an integration or cloud demonstration.
- If a safety exception is used, label it `SYNTHETIC_IDENTITY` or `SANDBOX_PAYMENT`.
- If the step was not run, write `NOT RUN`; do not show an expected result as if it happened.

## 9. What the evidence proves

| Claim | Evidence | What it does not prove |
|---|---|---|
| | | |

Example: a trace proves the request path and timing for that run. It does not prove correctness of
the payment amount.

## 10. Failure and recovery

- Deliberate fault:
- Expected behaviour:
- Actual behaviour:
- Recovery:
- What the learner should notice:

## 11. Cost and cleanup

- Resources created:
- Main cost drivers:
- Budget alarm:
- Destroy command:
- Residual check:
- What may still bill:

Never say "zero cost" without a residual check.

## 12. Security and privacy

- Data classification:
- Secrets used:
- What must be redacted in logs/screenshots:
- AuthZ checks demonstrated:
- Known limitation:

## 13. Troubleshooting

| Symptom | Likely cause | Check | Fix |
|---|---|---|---|
| | | | |
| | | | |

## 14. Student exercise

- Small change:
- Constraint:
- Expected trade-off:
- Acceptance check:

## 15. Quiz and answer key

1. Question
   - A. ...
   - B. ...
   - C. ...
   - Correct answer:
   - Why:

## 16. Instructor source-of-truth block

| Item | Exact path | Status |
|---|---|---|
| Architecture decision | `02_ARCHITECTURE/DECISION_LOG.md` | |
| ADR | `02_ARCHITECTURE/adr/` | |
| Diagram source | `02_ARCHITECTURE/diagrams/` | |
| Diagram guide | `02_ARCHITECTURE/DIAGRAM_GUIDE.md` | |
| Story | `02_ARCHITECTURE/DECISION_STORIES.md` | |
| Application files | `04_APPLICATION/ecommerce-platform/` | `NOT CREATED` |
| Infrastructure files | `05_INFRASTRUCTURE/terraform/` | `NOT CREATED` |
| Test evidence | `07_TEST_EVIDENCE/EVIDENCE_INDEX.md` | `NOT RUN` |

If any path changes, update this block and the `RESOURCE_MAP.md` in the same change.

## 17. Accessibility and production notes

- Alt text for the diagram:
- Colour is not the only signal:
- Font size checked at 100% and projector size:
- Captions for any video:
- Diagram source and export committed together:

## 18. Release checklist

- [ ] Decision is `ACCEPTED`, or the lesson clearly says `PROPOSED`.
- [ ] ADR link resolves.
- [ ] Diagram numbers match the guide.
- [ ] Diagram is human-reviewed for clipping and contrast.
- [ ] Dataset manifest and checksum are recorded.
- [ ] Every command was run, or is marked `NOT RUN`.
- [ ] Evidence ID exists.
- [ ] Cost and teardown are complete.
- [ ] No secret, PII, account ID or ARN appears in the lesson.
- [ ] Quiz answer key is correct.
- [ ] Previous and next lesson links resolve.
