**Yes — I can read all lines till end of the reference 47 attachment.** The last complete line I received ends the "Post-creation audit correction (before first live AWS use)" paragraph, and the response closes there. The document is fully read.

**Exact last line (verbatim):**
`Audit found and fixed four readiness issues: (1) reference 46 ingress/edge originally used `/api/<service>/*` while apps expose `/v1/...` controller prefixes without path rewrite, so ALB rules now use real prefixes and edge route is `ANY /v1/{proxy+}` with WAF critical prefix `/v1/payments`; (2) reference 46 runtime module now injects Cloud Map service URLs and Keycloak token URIs for order/invoice; Keycloak client secrets still come from approved secret ARNs via `runtime_extra_service_secrets`; (3) doc 47 smoke commands now use `/v1/products?limit=1`, normalized `EDGE_URL`, read public ALB DNS from `elbv2 describe-load-balancers` (no nonexistent Terraform output), separate API Gateway throttle 429 testing from WAF critical 429 testing, include a safe Keycloak token acquisition template, and clarify `/health/ready` is not exposed by ALB rules; (4) readonly script now checks state bucket metadata, resolves KMS key ID before rotation check, and uses `max_by` for latest ECR image. All offline validations re-run after the correction; no AWS calls executed.`

**Total turns for the upgraded reference 47: 6 turns (this is Turn 1 of 6).**  
**No `markdown` outer wrapper anywhere. Every original line preserved. Explanations added only after original blocks. Copy-paste ready.**

---

# UPGRADED REFERENCE 47 — TURN 1 OF 6

## Continuity and honesty contract

- **Every line from the reference 47 attachment will be present across the 6 turns.**
- **Nothing deleted for brevity.** Explanations are additive.
- **No AWS Console click, AWS CLI call, live smoke test, or cloud verification happened during reference 47 authoring** — preserved verbatim across the upgraded edition.
- **Mermaid diagrams appear in Turn 2**, preserved verbatim with their full init directives. If your renderer errors, share the exact message and diagram name — I will diagnose without deleting nodes/edges.
- **This turn covers:** coverage checklist, title block, clear classification, NEW beginner orientation (added for this upgraded edition), Start here story, real-life analogy table with per-row explanations, baby-step rows 1–9 (first half).
- **Turn 2 will continue** at baby-step row 10, then checklist, all 7 Mermaid diagrams with memory hooks.

---

## Coverage checklist for the upgraded guide (audit list)

| # | Section of reference 47 | Status | Delivered in |
|---|---|---|---|
| 1 | Title block (Reference order, Document file, Service/scope, Slice, Document status, Applied in actual repository, Predecessor, Successor) | DELIVERING | Turn 1 |
| 2 | Clear classification (IMPLEMENTED / OPTIONAL / NOT IN THIS SLICE / NOT IN PRODUCTION PATH / Removed files) | DELIVERING | Turn 1 |
| 3 | Beginner orientation (NEW for upgraded edition — not in original) | DELIVERING | Turn 1 |
| 4 | Start here story (opening-day inspection of the guarded mall) | DELIVERING | Turn 1 |
| 5 | Real-life analogy table (12 rows) + per-row explanations | DELIVERING | Turn 1 |
| 6 | Baby-step Console/CLI verification steps rows 1–9 (first half) + explanations | DELIVERING | Turn 1 |
| 7 | Baby-step Console/CLI verification steps rows 10–18 (second half) + explanations | PENDING | Turn 2 |
| 8 | Verification and validation checklist (bash block) + `mmdc` honesty explanation | PENDING | Turn 2 |
| 9 | Mermaid diagram 47.1 — full inspection journey (P1–P10) | PENDING | Turn 2 |
| 10 | Mermaid diagram 47.2 — network and SG verification (N1–N6) | PENDING | Turn 2 |
| 11 | Mermaid diagram 47.3 — ECS runtime, target health, logs (R1–R6) | PENDING | Turn 2 |
| 12 | Mermaid diagram 47.4 — edge JWT and 429 flow (E1–E6) | PENDING | Turn 2 |
| 13 | Mermaid diagram 47.5 — observability logs/metrics/alarms/SNS (O1–O6) | PENDING | Turn 2 |
| 14 | Mermaid diagram 47.6 — cost/residual/teardown gate (C1–C6) | PENDING | Turn 2 |
| 15 | Mermaid diagram 47.7 — operator Console/CLI/evidence sequence | PENDING | Turn 2 |
| 16 | Memory hooks for all 7 diagrams + reasoning about the full init directive | PENDING | Turn 2 |
| 17 | Console click-through section 1 — Account, Terraform state, outputs | PENDING | Turn 3 |
| 18 | Console click-through section 2 — VPC/subnets/route tables/SGs/NAT/EIP/VPC endpoints/flow logs | PENDING | Turn 3 |
| 19 | Console click-through section 3 — ECR | PENDING | Turn 3 |
| 20 | Console click-through section 4 — ECS cluster/services/tasks/logs | PENDING | Turn 3 |
| 21 | Console click-through section 5 — ALB/target groups/target health/access logs | PENDING | Turn 3 |
| 22 | Console click-through section 6 — RDS PostgreSQL/Aurora | PENDING | Turn 3 |
| 23 | Console click-through section 7 — DynamoDB catalog | PENDING | Turn 3 |
| 24 | Console click-through section 8 — S3 buckets | PENDING | Turn 3 |
| 25 | Console click-through section 9 — KMS, Secrets Manager, SSM | PENDING | Turn 3 |
| 26 | Console click-through section 10 — API Gateway/VPC link/JWT/WAF/CloudFront/ACM/Route53 | PENDING | Turn 3 |
| 27 | Console click-through section 11 — CloudWatch Logs Insights/metrics/alarms/dashboard/SNS/X-Ray | PENDING | Turn 3 |
| 28 | External prerequisites table (14 rows) with per-row explanation | PENDING | Turn 4 |
| 29 | Path-prefix contract (audit-corrected `/v1/...` paths) | PENDING | Turn 4 |
| 30 | Keycloak token template (safe token acquisition) | PENDING | Turn 4 |
| 31 | Smoke HTTP section A — Full edge profile | PENDING | Turn 4 |
| 32 | Smoke HTTP section B — Public ALB minimal profile | PENDING | Turn 4 |
| 33 | Smoke HTTP section C — Rate limit/429 checks (both options) | PENDING | Turn 4 |
| 34 | Troubleshooting matrix (12 rows) with per-row explanations | PENDING | Turn 4 |
| 35 | Evidence, cost and teardown gate | PENDING | Turn 5 |
| 36 | File tree (reference 47 local artifacts) | PENDING | Turn 5 |
| 37 | Complete file-purpose table (6 rows) + "what breaks if deleted" table | PENDING | Turn 5 |
| 38 | Applied changes and exact locations (line-accurate audit) | PENDING | Turn 5 |
| 39 | Dependencies and configurations | PENDING | Turn 5 |
| 40 | File 1: `platform/aws-console-verification/README.md` (verbatim + line-by-line) | PENDING | Turn 5 |
| 41 | File 2: `platform/aws-console-verification/evidence-template.md` (verbatim + line-by-line) | PENDING | Turn 5 |
| 42 | File 3: `platform/aws-console-verification/readonly-stack-checks.sh` (verbatim + line-by-line) | PENDING | Turn 6 |
| 43 | File 4: `platform/aws-console-verification/validate_console_bundle.py` (verbatim + line-by-line) | PENDING | Turn 6 |
| 44 | File 5: `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` (updated) | PENDING | Turn 6 |
| 45 | Production impact, choices, pros/cons | PENDING | Turn 6 |
| 46 | Warnings — what NOT to do (6 bullets) | PENDING | Turn 6 |
| 47 | Validation commands and actual evidence | PENDING | Turn 6 |
| 48 | Honest limitations / deferred items | PENDING | Turn 6 |
| 49 | Next flow (reference 48 pointer) | PENDING | Turn 6 |
| 50 | Turn record / chat transcript (learner request + assistant final response) | PENDING | Turn 6 |
| 51 | Post-creation audit correction (four readiness issues) | PENDING | Turn 6 |

**Why this checklist exists:** it is the mechanical proof that nothing is narrowed. If a row stays PENDING beyond its scheduled turn, flag it. Rows 40–44 (five files) each need their own space — File 3 (`readonly-stack-checks.sh`) and File 4 (`validate_console_bundle.py`) are each around 100–150 lines and will not be abbreviated or summarised.

---

# 47 — AWS Console Clickthrough, Stack View, Test Logs, Metrics and Dashboards Full Reference

> **Reference order:** 47 of creation log
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/47-AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS_FULL_REFERENCE.md`
> **Service/scope:** AWS Console + read-only AWS CLI verification guide for the deployed Terraform stack from references 44/45/46, plus a local read-only verification bundle and evidence template under `platform/aws-console-verification/`.
> **Slice:** Post-deployment verification/visualization guide. It does not create infrastructure; it explains click-by-click Console navigation, equivalent read-only CLI checks, normal-vs-error states, HTTP/JWT/429 smoke checks, CloudWatch logs/metrics/alarms/dashboard and Budgets/Cost residual verification.
> **Document status:** REFERENCE CREATED — guide + local bundle created and offline-validated; **NO AWS Console click, AWS CLI call, Terraform plan/apply, curl smoke test or cloud resource verification was executed in this turn**
> **Applied in actual repository:** LOCAL DOCUMENTATION/BUNDLE YES (offline-validated); AWS STACK VERIFICATION NOT EXECUTED / NOT VERIFIED
> **Predecessor reference:** `46-AWS_TERRAFORM_RUNTIME_INGRESS_CONFLUENT_OBSERVABILITY_FULL_REFERENCE.md`
> **Successor in follow-up queue:** `48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md`

### Added explanation of the title block (line by line)

**Title line** — names the reference number (`47`) and the exact scope. A learner should remember: "Reference 47 = inspection day, not building day." The 46 references built the mall; 47 walks through it.

**Reference order** — the 47th creation-log entry. Prevents confusion when many Terraform/verification references exist.

**Document file path** — the exact workspace-relative path. The filename includes the topic keywords `AWS_CONSOLE_CLICKTHROUGH_STACK_VIEW_TEST_LOGS_METRICS_DASHBOARDS`. This is the pattern the whole library uses: reference number + underscores between topic words + `FULL_REFERENCE.md`.

**Service/scope** — tells a reader, at a glance:
- This is a **Console + read-only CLI verification guide**. Not a provisioning guide.
- It relies on **references 44/45/46 being already deployed**. It does not create anything.
- It has two parts: the **documentation** in `docs/` and the **bundle** in `platform/aws-console-verification/`. The bundle is a set of helper files a learner runs locally or against AWS.

**Slice** — the scope boundary. It is a **post-deployment verification/visualization** slice. It explicitly says "It does not create infrastructure." This is critical honesty: a reader cannot expect reference 47 to fix a broken deployment; only reference 46's approved apply can do that.

**Document status** — the honesty stamp. It says "REFERENCE CREATED — guide + local bundle created and offline-validated" AND "**NO AWS Console click, AWS CLI call, Terraform plan/apply, curl smoke test or cloud resource verification was executed in this turn**." A 5-year-old version: "We wrote the checklist and tested the checklist itself. We have not walked the real mall yet."

**Applied in actual repository** — separates "the files are in the repo" from "AWS has been verified." Local documentation is yes. AWS stack verification is **not executed / not verified**.

**Predecessor reference** — pointer to reference 46. Reference 47 depends on it: the resources 47 inspects were created by reference 46.

**Successor in follow-up queue** — pointer to reference 48 (Observability visualization: Grafana/Prometheus/ELK per-service dashboards). This keeps the learning path linear: inspect the stack in 47, then build richer dashboards in 48.

---

## Clear classification

- **IMPLEMENTED IN THIS SLICE (local documentation/bundle only):**
  - This complete AWS Console click-through + CLI verification reference covering identity/account guard, Terraform state/outputs view, VPC/subnets/route tables/security groups/NAT gateway/Elastic IP/VPC endpoints/flow logs, ECR repositories/images, ECS cluster/services/tasks/logs, ALB/target groups/target health/access logs, RDS PostgreSQL/Aurora view, DynamoDB table/GSI/streams/PITR, S3 buckets, KMS, Secrets Manager/SSM metadata, API Gateway HTTP API/VPC link/JWT authorizer/stage throttles, CloudFront/WAF/Route 53/ACM, CloudWatch Logs Insights/metrics/alarms/dashboard/SNS, X-Ray honesty check, Budgets/Cost Explorer/residual check, smoke HTTP tests (`/health`, `/health/live`, `/health/ready`, JWT negatives/positives, 429 rate-limit checks), troubleshooting normal-vs-error guide, evidence template and teardown sign-off gate.
  - `platform/aws-console-verification/README.md`: bundle instructions and safe usage.
  - `platform/aws-console-verification/evidence-template.md`: 22-area fillable PENDING evidence template with redaction rules and sign-off.
  - `platform/aws-console-verification/readonly-stack-checks.sh`: human-run account-guarded read-only AWS CLI helper; never mutates, never prints secret values.
  - `platform/aws-console-verification/validate_console_bundle.py`: offline validator (doc topics, Mermaid blocks, `bash -n`, no-mutation guard, evidence template, exact full-file sections).
- **OPTIONAL / ENVIRONMENT-DEPENDENT:** Public ALB minimal profile, full edge API Gateway/WAF/CloudFront/RDS Multi-AZ/Aurora, X-Ray traces, ELK/OpenSearch views, ACM certificate/Route 53 custom domain, Cost Explorer availability. If a feature was not enabled/deployed, mark **N/A** in evidence, not PASS-invented.
- **NOT IN THIS SLICE:** Creating/changing/deleting AWS resources, Terraform plan/apply/destroy, image push, RDS SQL writes, starting/stopping tasks, modifying alarms/budgets, enabling GuardDuty/Config, teardown execution (reference 52), load/autoscaling stress proof (reference 60), Grafana/ELK dashboard construction (reference 48), Confluent Cloud lab (reference 62), release gate (reference 56).
- **NOT IN PRODUCTION PATH / DO NOT DO:** Running any AWS CLI command without an approved SSO profile, expected 12-digit account guard, region and human approval; clicking **Delete/Terminate/Stop/Modify/Create** in Console during verification; printing secret values/tokens; committing screenshots/account IDs/tokens/PII; treating “resource missing” as pass when the feature was supposed to be deployed; claiming live verification when commands were not actually run.
- **Removed files:** None.

### Added explanation of the classification bullets (what each bucket means in plain English)

**Why these five buckets are so important** — because "done", "optional", "not here", "never do this", and "deleted nothing" are five different promises. A reader has to be able to tell them apart at a glance. A 5-year-old version: "these are five boxes — Done, Maybe, Not Yet, Do Not Touch, and Nothing Was Trashed."

**IMPLEMENTED IN THIS SLICE (first bullet)** — the "we actually wrote this and offline-validated it" list. Every sub-bullet is a concrete deliverable:
- The **complete Console/CLI reference** is the long doc itself. It covers **identity → Terraform state → VPC → ECR → ECS → ALB → RDS → DynamoDB → S3 → KMS → edge → observability → Budgets/Cost** in a numbered chain. Each of those 12 areas is a sentence; the doc gives the actual click path and read-only CLI equivalent for each.
- The **4 bundle files** under `platform/aws-console-verification/` are:
  - `README.md` — how to use the bundle safely.
  - `evidence-template.md` — where you write down what you saw (22 rows, PASS/FAIL/N/A).
  - `readonly-stack-checks.sh` — one script that runs all the read-only CLI checks with an **account guard** (refuses to run if `aws sts get-caller-identity` returns a different account than `EXPECTED_ACCOUNT_ID`).
  - `validate_console_bundle.py` — a local offline validator that **does not call AWS**; it checks the doc and bundle for internal consistency.
- **Why list all 12 areas** — a reader scanning the classification should see exactly what is covered and what is not. If the list is vague, the reader might assume coverage that does not exist.

**OPTIONAL / ENVIRONMENT-DEPENDENT (second bullet)** — the "if you did not turn this on, mark it N/A, do not fake it" list:
- **Public ALB** — reference 46 has `enable_public_alb` false by default. If the learner never enabled it, there is no public ALB to check. Mark N/A.
- **Full edge** — reference 46's `enable_edge_full_profile` is false by default. No API Gateway, no WAF, no CloudFront. Mark N/A.
- **Multi-AZ/Aurora** — RDS Multi-AZ is false by default in reference 46. Aurora is not even created by reference 46's default; it is a future option. Mark N/A.
- **X-Ray, ELK/OpenSearch** — reference 46 does not provision these. Mark N/A with an honest note ("not deployed by reference 46").
- **ACM cert / Route 53 custom domain** — not created by reference 46. Mark N/A unless separately added.
- **Cost Explorer availability** — Cost Explorer is an account-level setting that may not be enabled. If it is not enabled, the Cost Explorer CLI returns an error; record the error and move on. Mark "Cost Explorer: not enabled" rather than "PASS".

**NOT IN THIS SLICE (third bullet)** — the honesty fence:
- Reference 47 does **not create/change/delete** any AWS resource. That is reference 46 (apply) and reference 52 (destroy).
- Reference 47 does **not run Terraform apply/destroy** or `terraform plan` against AWS. `terraform output` **read** is allowed (it reads local state). `terraform plan`/`apply` against AWS is a different reference.
- Reference 47 does **not push images** (reference 46 step 6).
- Reference 47 does **not write RDS SQL** (reference 46 step 5).
- Reference 47 does **not start/stop tasks** — those would be mutations.
- Reference 47 does **not modify alarms/budgets** — those are reference 46 provisioning changes.
- Reference 47 does **not enable GuardDuty/Config** — those are reference 44 account setup.
- Reference 47 does **not execute teardown** — that is reference 52.
- Reference 47 does **not run load/stress proof** — that is reference 60.
- Reference 47 does **not build Grafana/ELK dashboards** — that is reference 48.
- Reference 47 does **not run Confluent Cloud lab** — that is reference 62.
- Reference 47 does **not add CI/CD release gate automation** — that is reference 56.

**NOT IN PRODUCTION PATH / DO NOT DO (fourth bullet)** — the "these are the ways a learner can break verification" list:
- **Without approved SSO profile** — the script and Console clickthrough assume an approved SSO role. If a learner runs with personal long-lived keys, they might hit the wrong account or cause confusion in evidence.
- **Without 12-digit account guard** — `aws sts get-caller-identity` returns the account ID; the script compares to `EXPECTED_ACCOUNT_ID`. If you do not set `EXPECTED_ACCOUNT_ID`, the script refuses to run. Reason: it is too easy to run in the wrong account otherwise.
- **Without approved region** — the verification commands include `--region "$AWS_REGION"`. A learner in `us-west-2` when the stack is `us-east-1` would see "no VPCs" and might misreport.
- **Without human approval** — verification of a real account requires approval. The doc is a guide; the run is a real act.
- **Clicking Delete/Terminate/Stop/Modify/Create during verification** — those are **mutating** actions. A learner clicking "Terminate" on an ECS task by accident during "verification" would destroy evidence and state.
- **Printing secret values/tokens** — the doc never says "print the token", the script never prints secret values. But a human clicking around in Console might accidentally click "Retrieve secret value". The warning says: do not.
- **Committing screenshots/account IDs/tokens/PII** — a learner might want to attach a screenshot of the AWS Console as evidence. If the screenshot contains an account ID or a resource ARN with a customer-identifying string, it is PII-adjacent. The warning says: redact before committing; put screenshots in secure ignored storage.
- **Treating "resource missing" as pass when feature was supposed to be deployed** — e.g., if the learner intended to enable the full edge profile, but the WAF is missing, "resource missing" is a **FAIL**, not a "looks fine". A 5-year-old version: "if you were supposed to bring your homework, missing homework is not a passing grade."
- **Claiming live verification when commands were not actually run** — the single biggest honesty risk. If a learner pastes the doc's commands into a report but never ran them, that is over-claiming. The evidence template has a PENDING status per row; a row that says PENDING is not verified.

**Removed files: None (fifth bullet)** — the "nothing was deleted" promise. Reference 47 is additive: 4 new files in `platform/aws-console-verification/`, 1 new doc, 1 updated SERVICE_REFERENCE_MAP.md. Nothing from references 44/45/46 was deleted. A 5-year-old version: "nothing was thrown out of the toy box."

---

## 👶 BEGINNER ORIENTATION — Read this first if you are new to AWS verification (added for this upgraded edition)

> **Why this section is added here:** the original reference 47 does not have a beginner-orientation section, but reference 43's upgraded edition does. Adding one here matches that pattern and makes reference 47 readable by a learner who is not yet fluent in AWS terminology. This section is **new content** for this upgraded edition — it does not replace any original line.

**One-sentence version a 10-year-old can repeat:**

> "We wrote a detailed checklist and helper scripts for walking through the AWS Console and running read-only AWS CLI checks, so that when the mall (reference 46) is finally opened, we can prove every green light is real without clicking anything dangerous."

**The 5-year-old bedtime story:**

After the workers moved in (reference 46 opened the mall), the district inspector comes on **opening day**. The inspector does not build anything. She carries two clipboards:
- **Clipboard A — what she sees**: she walks the mall and looks at every door, sign, key safe, and CCTV camera. (This is the **AWS Console**.)
- **Clipboard B — what she asks the machine**: she speaks into a small walkie-talkie and asks "what does the machine think?" (This is the **AWS CLI**, read-only.)

Before she starts, she checks her own badge says she belongs to the right mall (the **account guard**). If not, she stops.

Then she walks through the mall one area at a time:
1. **Front door** — is this the right mall?
2. **Filing cabinet in the office** — is the master plan (Terraform state) locked in a safe box?
3. **Fences and gates** — are the walls where the blueprint says?
4. **Parcel warehouses** — did the right toy boxes arrive (ECR images)?
5. **Shops and workers** — are all 8 shops open and are workers doing their jobs (ECS services/tasks)?
6. **Reception desk and health board** — is the desk forwarding to the right shop, and is every shop's "we are open" board green (ALB/target health)?
7. **Inventory rooms** — are the record rooms (RDS, DynamoDB, S3) locked, encrypted, and stocked?
8. **Key safes** — do the safes exist and are they locked (KMS, Secrets Manager)?
9. **Airport checkpoint** — if the mall has one, is the wristband checker working, is the crowd counter firing at the right thresholds?
10. **CCTV room** — are the cameras rolling, are the alarm bells ringing, is the wall of screens showing what we expect?
11. **Ring the doorbell a few times** — send 3–5 small requests to prove the doors open when they should and stop when they should not.
12. **Check the electricity meter** — is the bill what we agreed? Are any lights left on by accident?

At the end, she fills out her **clipboard template** (evidence template) row by row with what she actually saw, marks PASS/FAIL/N/A, signs it, and files it. If anything is FAIL, she notes the row and does **not** claim the mall passed inspection.

**The inspector never touches anything she is not allowed to touch.** No Delete. No Terminate. No Modify. No Create. Read-only means read-only — she can look, ask, and ring the doorbell (a health GET), but she cannot change the state of the mall.

**Why an adult engineer cares (honest "why"):**

1. **You cannot prove what you did not check.** A 46-reference Terraform apply can look successful in the console but have hidden problems — a task stuck in `PENDING`, a target group with zero healthy targets, an alarm in `INSUFFICIENT_DATA`, a budget alert not firing. Verification is how you catch those.
2. **"Looks green" is not "is green".** A green ECS service can have a task that is failing health checks. A green ALB can have unhealthy targets. A green CloudWatch alarm can be "no data" (which reads as OK in some UIs but means "nothing is being measured"). Reference 47 teaches a learner to look at **specific** rows and columns, not just the color.
3. **Read-only means no accidents.** Every mutation is one wrong click away. The bundle and the guide are explicitly designed to be read-only. If you follow the guide exactly, you cannot accidentally delete your VPC or terminate your RDS.
4. **Evidence beats opinion.** A screenshot is not evidence. An evidence template filled with observed values, checked against an expected-result column, is evidence. Reference 47 gives you that template.
5. **Cost discipline.** A "verify the stack" step is where most lab bills come from. A learner runs the smoke test, forgets that the ALB is still running, forgets the NAT gateway, forgets the CloudFront distribution, and the bill climbs. Reference 47's cost/residual section catches those.

**What this document does NOT do (brutal honesty, same as reference 43's beginner orientation):**

- It does **not execute** any AWS Console click, AWS CLI call, live HTTP test, or Terraform apply. The document and the bundle are **offline-validated only**.
- It does **not create** any resource. All provisioning is reference 44 (account setup), 45 (base), 46 (runtime).
- It does **not repair** anything. If a row is FAIL, the fix lives in reference 46 (re-apply), reference 52 (teardown), or an ADR-approved change — not in reference 47.
- It does **not** deploy Grafana, ELK, Prometheus, or X-Ray. Those are reference 48.
- It does **not** implement CI/CD release gates. That is reference 56.
- It does **not** implement load testing or SLO proofs. That is reference 60.
- It does **not** claim that the `readonly-stack-checks.sh` script has been executed against a real AWS account. It has been `bash -n` syntax checked and statically guarded against mutations. Its first real run may need small adjustments (SSO permission names, region-specific output shapes, optional resources absent). The doc says so.
- It does **not** claim X-Ray or ELK exists when reference 46 did not deploy them. A learner who claims "we have ELK" after reference 47 is over-claiming.

**How to read this document (map of sections):**

1. **Start here — story + analogy table** (this turn and Turn 2) — the big picture.
2. **Baby-step verification steps 1–18** — the numbered sequence. Each row has What to do / Why / How to verify.
3. **Verification checklist** — the one-line bash commands that run offline.
4. **Mermaid diagrams 47.1–47.7** — the visual flows.
5. **Console click-through sections 1–11** — the deep dive per area, with Console path + CLI + normal vs error.
6. **External prerequisites table** — what must exist before live smoke can pass.
7. **Path-prefix contract** — the audit-corrected `/v1/...` paths.
8. **Keycloak token template** — how to get an approved test token safely.
9. **Smoke HTTP/JWT/429 commands** — the actual curl commands (only after deployment).
10. **Troubleshooting matrix** — symptom → likely cause → fix reference.
11. **Evidence / cost / teardown gate** — how to record what you saw and check the bill.
12. **Bundle files (files 1–4)** — the actual scripts.
13. **Production impact + warnings** — what NOT to do.
14. **Validation evidence** — what was actually executed during reference 47 authoring.
15. **Honest limitations** — what is explicitly not done.

If you can retell the story (steps 1–12 above), you understand the structure of reference 47. Everything else is detail — important detail, but detail.

**The 5 golden rules of this reference:**

1. **Verify only — never mutate.** Read-only means read-only.
2. **Account guard first.** Check `aws sts get-caller-identity` equals `EXPECTED_ACCOUNT_ID` before running anything.
3. **Never print or paste secrets.** No `get-secret-value`, no tokens in evidence, no raw state.
4. **N/A is not PASS.** If a feature was not deployed, mark N/A. Do not fake it.
5. **No claim without a run.** A PENDING evidence row is not verified.

---

## Start here — real-life analogy, why it matters, and numbered visual map (reference 47)

**Story in plain words (opening-day inspection of the guarded mall):** References 44–46 built the safe school district office, drew the mall blueprint and opened the shops. Reference 47 is **inspection day**. You walk through the mall with two clipboards: one for what you *see* in the AWS Console (clicking menus, reading green/amber/red badges) and one for what you *ask* the read-only CLI to report. You first check the front door badge (account/SSO identity), then the architect’s fireproof plan cabinet (Terraform state in S3 + KMS), then the fences and gates (VPC, subnets, route tables, security groups, NAT, Elastic IPs, VPC endpoints), then the locked parcel warehouses (ECR images), then the shops and workers (ECS services/tasks/logs), then the private reception desk and target health board (ALB/target groups/target health/access logs), then the inventory rooms (RDS PostgreSQL, DynamoDB table/GSI/streams, S3 buckets), then the key safes and secret cupboards (KMS, Secrets Manager metadata only), then the airport checkpoint (API Gateway/JWT/WAF/CloudFront/ACM/Route 53), then the CCTV room (CloudWatch Logs Insights, metrics, alarms, dashboard, SNS, X-Ray status), then you ring the doorbell with a few careful requests (health, JWT success/failure, small approved 429 test), and finally you check the electricity meter (Budgets/Cost Explorer) and look for lights left on (residual check). You write only what you actually observed in the evidence template and sign it. **Nothing is created, modified or deleted during inspection**; fixing or destroying belongs to its own approved step/reference 52.

### Added explanation of the story (walking through each numbered beat)

**Why this story is useful even for a technical reader** — because reference 47's actual content is 11 Console sections × 4–6 sub-checks each plus 18 numbered steps. Without a "you are walking the mall" thread, a reader loses the plot. Each beat of the story maps to a section of the doc.

- **"Ref 44–46 built the mall"** — 44 = account/identity/billing approval; 45 = VPC/RDS/DynamoDB/S3/ECR/ECR base; 46 = ECS/runtime/ingress/edge/observability. Reference 47 depends on all three having succeeded.
- **"Two clipboards"** — Console and CLI. Both are read-only. Console is visual (click to see green/red); CLI is textual (describe/list/get). The doc gives both paths for every area so a learner can use whichever they prefer, and cross-check.
- **"Front door badge"** — `aws sts get-caller-identity`. If it does not return the account you expect, you are looking at the wrong mall. Stop. The script enforces this.
- **"Fireproof plan cabinet"** — Terraform state in S3 with KMS encryption + versioning + public-access-block + TLS-only policy. This is the source of truth for what the resources *should* look like. Without it, you are inspecting a ghost town.
- **"Fences and gates"** — VPC, subnets, route tables, security groups, NAT, EIP, VPC endpoints. This is where most security incidents live: a misconfigured SG opening RDS to 0.0.0.0/0, a subnet with `map_public_ip_on_launch=true`, a NAT gateway left on with a surprise hourly bill.
- **"Parcel warehouses"** — ECR repositories. The task definitions pull images by tag/digest from here. If the image is missing, ECS cannot start. `ImagePullBackOff` is the classic error.
- **"Shops and workers"** — ECS cluster, services, tasks. Are all 8 services running? Are tasks in private subnets with no public IP? Are they logging JSON without secrets?
- **"Reception desk and health board"** — ALB listener rules, target groups, target health `/health/live`. This is where "traffic reaches the right shop" gets proven. Target health `healthy` for 1/1 is the green light.
- **"Inventory rooms"** — RDS (private, encrypted, 7 databases), DynamoDB (PK/SK, GSI1, PITR, stream), S3 (versioned, encrypted, public-blocked, lifecycle). All read-only checks; no query that writes.
- **"Key safes"** — KMS key (rotation enabled), Secrets Manager containers (metadata only, no secret values). "Never click Retrieve secret value" is a hard rule.
- **"Airport checkpoint"** — API Gateway HTTP API + VPC link + JWT authorizer + WAF + CloudFront + ACM + Route 53. Only if the full edge profile was enabled in reference 46.
- **"CCTV room"** — CloudWatch Logs Insights, metrics, alarms (43 with ALB or 27 without), dashboard `tf-aws-dev-runtime`, SNS subscription, X-Ray honest status.
- **"Ring the doorbell"** — 3–5 small curl tests: `/health` 200, no-token 401/403, valid-token 200. Optionally a small approved 429 burst.
- **"Electricity meter"** — Budgets + Cost Explorer + residual check. Are any NAT gateways, EIPs, ALBs, CloudFront distributions, or Fargate tasks left on after verification? (Billing data lags hours.)
- **"Sign the clipboard"** — evidence template, 22 rows, PASS/FAIL/N/A, sign-off. A PENDING row is not verified.

**Why "Nothing is created, modified or deleted during inspection"** — because the doc is called "verification", not "troubleshooting". If you find a FAIL, you stop and fix via the appropriate reference (46 re-apply, or 52 teardown, or an ADR-approved change). You do not fix it in the middle of verification.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What you do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Front-door badge check | IAM Identity Center SSO role, `aws sts get-caller-identity`, `EXPECTED_ACCOUNT_ID` guard | Confirms you inspect the approved account/role, not personal/prod. | Wrong account changes/reads or false evidence. |
| Architect’s fireproof cabinet | Terraform S3 state bucket, KMS key, outputs (`terraform output`) | Confirms encrypted/versioned/locked state and expected outputs/ARNs. | You inspect stale/unknown resources; lose drift/rollback evidence. |
| Fences, gates and door guards | VPC, public/private subnets, route tables, security groups, NAT gateway, Elastic IP, VPC endpoints, flow logs | Verifies private-by-default topology and exact ingress/egress. | Public DB/task, missing egress, surprise NAT/EIP bill, open admin ports. |
| Locked parcel warehouses | ECR repositories/images, immutable tags, digest, scan-on-push | Confirms the exact images task definitions pull. | ECS starts wrong/old image or fails ImagePullBackOff. |
| Shops, workers and daily logbook | ECS cluster/services/tasks, desired/running counts, private IPs, CloudWatch log groups | Confirms all 8 services are running healthy and logging JSON. | Silent crash loops, missing tasks, secrets/PII leaking in logs. |
| Reception desk and health board | ALB listeners/rules, target groups, target health `/health/live`, ALB access logs S3 bucket | Confirms traffic reaches healthy private targets and is logged privately. | Users get 404/502/503; unhealthy targets stay hidden. |
| Inventory rooms | RDS PostgreSQL/Aurora, DynamoDB table/GSI/streams/PITR, S3 buckets | Confirms private encrypted databases, correct table/GSI/stream, bucket protections. | Data loss, public storage, broken catalog queries/streams. |
| Key safes and secret cupboards | KMS key/alias/rotation/policy, Secrets Manager metadata, optional SSM parameters | Confirms encryption and secret containers without ever reading secret values. | Unencrypted data or accidental secret disclosure in evidence. |
| Airport checkpoint | API Gateway HTTP API, VPC link, JWT authorizer, stage throttles, WAF 429 rules, CloudFront/ACM/Route 53 | Confirms private backend integration, JWT checks, throttling and HTTPS edge. | Unauthenticated access, abuse bypass, broken DNS/TLS. |
| CCTV and alarm bell | CloudWatch Logs Insights, metrics, alarms, dashboard, SNS topic, X-Ray honesty check | Confirms detection, dashboards and notification path. | Outages discovered by users; no evidence for incidents. |
| Doorbell tests | `curl` `/health`, `/health/live`, `/health/ready`, JWT 401/403/200, approved 429 checks | Proves real request behavior from the user side. | "Looks green in console" but requests actually fail. |
| Electricity meter and lights-out check | Budgets/Cost Explorer/residual check, stop smoke traffic, scale to 0 before teardown | Prevents unexpected ongoing cost and orphaned billable resources. | Surprise bill, leftover ALB/NAT/CloudFront/Fargate. |
| Inspection clipboard | `evidence-template.md` with observed redacted result, PASS/FAIL/N/A, sign-off | Creates honest auditable verification evidence. | "Tested" claims with no actual outputs or wrong environment. |

### Added row-by-row explanation (5-year-old / layman version)

- **Front-door badge check:** "Before touching anything, you look at your own visitor badge and say 'yes, this is the right school.'" That is `aws sts get-caller-identity` compared to `EXPECTED_ACCOUNT_ID`. If the badge says a different school, you go home. Skipping it means you might inspect someone else's mall and write the wrong evidence.
- **Architect's fireproof cabinet:** "The master plan is kept in a locked box that only the office can open." That is Terraform state in S3 with KMS encryption, versioning, public-access-block, and TLS-only policy. It is the source of truth for what *should* exist. Skipping it means you do not know if what you are looking at is the real plan or an old copy.
- **Fences, gates and door guards:** "You walk the perimeter and check every gate." VPC, subnets, route tables, security groups, NAT, EIP, VPC endpoints, flow logs. This is where security bugs live: an open SG, a public subnet with auto-assign-IP on, a NAT gateway left on. Skipping it means a public database or a surprise bill.
- **Locked parcel warehouses:** "The toy boxes must have arrived in the right boxes." ECR repos and images. The task definitions pull exact tags/digests. Skipping it means ECS cannot start; the classic `ImagePullBackOff`.
- **Shops, workers and daily logbook:** "Eight shops, all open, workers at their posts, and the day log written in a normal way." ECS cluster/services/tasks plus logs. Skipping it means crash loops and leaked secrets go unnoticed.
- **Reception desk and health board:** "The desk forwards to the right shop; the shop's 'we are open' sign is green." ALB listener rules, target groups, target health, access logs. Skipping it means 404/502/503 for users while everything looks "green".
- **Inventory rooms:** "The record rooms are locked, encrypted, and stocked with the right boxes." RDS, DynamoDB, S3. Skipping it means data loss, public storage, broken GSI queries, or a missing stream.
- **Key safes and secret cupboards:** "The key safes exist and the secret notes are in the right boxes." KMS key + rotation, Secrets Manager containers (metadata only). Skipping it means unencrypted data or an accidental secret paste into evidence.
- **Airport checkpoint:** "If the mall has an airport-style checkpoint, the wristband checker is working and the crowd counter is calibrated." API Gateway + VPC link + JWT + WAF + CloudFront. Skipping it means unauthenticated access or an abuse bypass.
- **CCTV and alarm bell:** "The cameras are rolling, the alarm bell is wired, the screens are showing live pictures." CloudWatch Logs Insights + metrics + alarms + SNS + dashboard. Skipping it means outages are discovered by users first.
- **Doorbell tests:** "You ring the doorbell a few times to prove the door opens when it should and stops when it should not." Health GET, JWT negatives/positives, small 429 burst. Skipping it means "looks green" but real requests fail.
- **Electricity meter and lights-out check:** "You check the bill and look for lights left on by mistake." Budgets, Cost Explorer, residual resources. Skipping it means a surprise bill from a NAT gateway, ALB, CloudFront, or Fargate task still running.
- **Inspection clipboard:** "You write down what you actually saw, row by row, and sign it." Evidence template with PASS/FAIL/N/A. Skipping it means no audit trail — just "we tested" claims.

---

### Baby-step Console/CLI verification steps — what to do, why, and how to verify

> **Read first:** Do not run any AWS step until reference 44 approval is signed, reference 45 bootstrap/base and reference 46 chosen runtime profile are actually deployed, and you have an approved SSO profile/region/expected account ID. All commands below are **read-only** (`describe`, `list`, `get`, `head`, `tail`, `filter-log-events`, `curl` GET/health reads, small approved rate test). Never use Console Delete/Stop/Modify/Create while inspecting. Fill `platform/aws-console-verification/evidence-template.md` with redacted observations.

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 1 | Open AWS Console in an approved browser profile, sign in through IAM Identity Center (SSO), choose the approved account and role, pick the approved region (default example `us-east-1`). In terminal export `AWS_PROFILE=course-dev AWS_REGION=us-east-1 EXPECTED_ACCOUNT_ID=<12-digit-approved-account>` and run `aws sts get-caller-identity --profile "$AWS_PROFILE" --region "$AWS_REGION" --query '{Account:Account,Arn:Arn,UserId:UserId}' --output table`. | Confirms who/where you are before reading anything; prevents inspecting wrong account. | Console top-right shows approved account/role/region; CLI Account equals `EXPECTED_ACCOUNT_ID`; ARN is an assumed-role SSO role (not root, no long-lived IAM access key). |
| 2 | Run offline validator first (no AWS call): `cd 04_APPLICATION/ecommerce-platform && python3 platform/aws-console-verification/validate_console_bundle.py && bash -n platform/aws-console-verification/readonly-stack-checks.sh`. | Proves the guide/bundle/script/Mermaid/full-file sections are internally consistent before you rely on them. | Prints `OK: reference 47 local bundle validated...`; `bash -n` exits 0. |
| 3 | Check Terraform state/outputs read-only: Console → S3 → `ecommerce-bootstrap-tfstate-<account>` → Properties (versioning, default encryption SSE-KMS, public access block) and Permissions (bucket policy TLS/KMS deny); Console → KMS → Customer managed keys → `alias/tf-aws-dev-platform` (rotation enabled). In `05_INFRASTRUCTURE/terraform/environments/aws-dev` run `terraform output` (read-only) and record only non-sensitive outputs; `terraform state list \| head` optionally. | Confirms state is encrypted/versioned/locked and outputs match what you inspect. | State bucket versioning Enabled, SSE-KMS enabled, block public access all true, policy denies non-TLS; KMS rotation Enabled; outputs show expected VPC/subnet/ALB/edge flags. **CloudFormation → Stacks** should show no stack for this Terraform stack (Terraform owns infra via S3 state, not CloudFormation); a stack named like this would be unexpected drift/ownership confusion — record N/A/explain if any unrelated stacks exist. |
| 4 | Run the read-only CLI helper with approved profile: `AWS_PROFILE=course-dev AWS_REGION=us-east-1 EXPECTED_ACCOUNT_ID=<account> ./platform/aws-console-verification/readonly-stack-checks.sh \| tee /tmp/aws-console-verification-evidence.txt`; redirect output securely/redacted. | Gives consistent read-only evidence for all areas; account guard aborts on mismatch. | Script prints sections 0–13, warnings only for intentionally absent optional resources (e.g. public ALB/edge/CloudFront), exits 0; no mutating command exists in script. |
| 5 | Network Console click path: **VPC → Your VPCs** (`tf-aws-dev-vpc`, CIDR default `10.20.0.0/16`), **Subnets** (2 public `tf-aws-dev-public-1/2`, 2 private `tf-aws-dev-private-1/2`; auto-assign public IPv4 **No**), **Route tables** (public has `0.0.0.0/0` → IGW; private has NAT route only if `enable_nat_gateway=true`), **Security groups**, **Endpoints** (S3 + DynamoDB gateway always; interface endpoints only if enabled), **NAT gateways**, **Elastic IPs**, **Flow logs** (if enabled). CLI equivalent is in script section 1. | Proves traffic topology, least-privilege SG rules, and cost switches match the approved profile. | Public subnets route to IGW; private subnets have no auto public IP; ALB SG 80/443 from approved CIDRs; internal ALB SG 80 from VPC CIDR only; ECS SG 8080 from ALB SGs only; RDS SG 5432 from ECS SG only and no `0.0.0.0/0` DB ingress; NAT/EIP count matches approval (0 by default); flow logs enabled. |
| 6 | ECR Console: **ECR → Repositories** → `tf-aws-dev/<service>` for the 8 services; open each → Images; verify tag mutability `IMMUTABLE`, scan-on-push enabled, encryption KMS, latest image digest pushed date/tag. CLI equivalent script section 2. | Confirms task definitions have real immutable images to pull. | 8 repos exist; each has at least one approved image tag/digest; no unexpected public repository policy. If an image is missing, ECS task will fail with ImagePullBackOff — record FAIL, do not mark runtime healthy. |
| 7 | ECS Console: **ECS → Clusters → `tf-aws-dev-cluster` → Services** (8 services: catalog, order, inventory, payment, invoice, audit, notification, analytics) and **Tasks**. Open a service → Configuration/Events/Tags; open a task → Configuration shows private subnet/security group and **no public IP**. CLI equivalent script section 3. | Confirms tasks run privately with desired/running counts, circuit breaker, and correct task definition revision. | All 8 services ACTIVE; desired/running counts match approval (after scale-up); no pending/crash loop; task ENI has private IP only; deployment circuit breaker rollback configured. Services may show events/warnings during initial startup — correlate logs before declaring failure. |
| 8 | CloudWatch Logs Console: **CloudWatch → Log groups → `/aws/ecs/tf-aws-dev/<service>`** → latest log stream; use **Logs Insights** with query `fields @timestamp, @message \| filter @message like /ERROR\|Exception\|Started\|Tomcat\|Netty/ \| sort @timestamp desc \| limit 50` (run for each service or across log groups). CLI equivalent script section 3 and doc commands. | Confirms JSON logs, startup status, correlation/trace fields, and no secrets/PII; distinguishes normal startup warnings from real errors. | Log streams exist with recent events; logs are JSON with service/level/message/correlation fields; no plaintext tokens/passwords; no repeated crash/restart pattern. A single startup INFO line is normal; recurring ERROR/Exception/health failure is an error. |
| 9 | ALB Console: **EC2 → Load balancers** → `tf-aws-dev-internal` (Scheme **internal**) and optional `tf-aws-dev-public` (Scheme **internet-facing** only if approved); **Listeners/Rules**: internal HTTP 80 with `/health` fixed 200 + `/v1/products*`, `/v1/orders*`, `/v1/inventory*`, `/v1/payments*`, `/v1/invoices*`, `/v1/audit/records*`, `/v1/notifications*`, `/v1/analytics*` (actual controller prefixes; ALB does not rewrite paths) forwards; public HTTP 80 redirect 301 + HTTPS 443 TLS13 policy + same service rules. **Target groups** → `tf-aws-dev-<service>` → **Targets**: target health **healthy** for `/health/live` returning 200; check target port 8080. **S3 → `tf-aws-dev-alb-logs-<account>`** for access log objects when traffic exists. CLI equivalent script section 4. | Confirms routing, TLS, health and private access logs. | Internal ALB is internal and not internet reachable; public ALB only if approved with ACM cert; targets healthy 1/1 per service; target health reason healthy; access-log bucket versioned/SSE-KMS/public-blocked/TLS-only; `/health` on internal listener returns 200 fixed JSON. |

### Added explanation of baby-step rows 1–9

- **Step 1 — Confirm account and identity first:** This is the "check your badge before entering the school" step. Signing in through IAM Identity Center (SSO) with an approved profile ensures you are not running with a personal long-lived access key or a root user. The `aws sts get-caller-identity` output should show: `Account = EXPECTED_ACCOUNT_ID` (the 12-digit account you are allowed to inspect); `Arn = arn:aws:sts::<account>:assumed-role/AWSReservedSSO_<role>/<user>` (an assumed-role ARN, not `arn:aws:iam::<account>:root` and not `arn:aws:iam::<account>:user/...` — those would mean you are logged in wrong); `UserId` is the assumed-role session name. If any of these are wrong, **stop and fix**. Do not proceed with the wrong account. A 5-year-old version: "if your badge says a different school, you go home and get the right badge."

- **Step 2 — Run the offline validator before touching AWS:** This is the "test your checklist before using the checklist" step. `validate_console_bundle.py` runs locally, does not call AWS, and checks 5 things: (1) the doc contains at least 6 Mermaid diagrams with valid starts; (2) the doc contains all required topics (30+ keywords like "VPC", "ECS", "ALB", "JWT", "429", "residual", "reference 52", etc.); (3) the `readonly-stack-checks.sh` script passes `bash -n` (shell syntax check) and contains no mutating AWS calls; (4) `evidence-template.md` contains the required tokens; (5) the "### File N: `path`" sections in the doc match the actual workspace files (character-for-character after rstrip). **Why this matters:** if any of these fail, the doc and the bundle disagree, and a learner who follows the doc will not match the files. Better to fail locally in 10 seconds than to discover the mismatch at 3 AM during a real verification. A 5-year-old version: "you check that every crayon in the box matches the picture on the box before you start drawing."

- **Step 3 — Check the Terraform state bucket and KMS:** This is the "make sure the master plan is locked in a safe box" step. `terraform output` (from the environment root, read-only) is the easiest way to confirm the stack's expected outputs (VPC id, subnet ids, ALB ARN, cluster name, etc.). The S3 state bucket (`ecommerce-bootstrap-tfstate-<account>`) must be: **versioning Enabled** (so every state version is retained); **SSE-KMS encrypted** (so the state file is not readable by other accounts); **public access block all 4 settings true** (so nobody can accidentally expose it); **bucket policy denies non-TLS** (so requests must use HTTPS). The KMS key (`alias/tf-aws-dev-platform`) must have **rotation Enabled** (so the key material is rotated annually). **Why CloudFormation is mentioned:** a learner might look for the stack in CloudFormation because "stack" sounds like CloudFormation. Reference 45/46 uses Terraform, not CloudFormation. The doc says "CloudFormation → Stacks should show **no stack** for this Terraform stack" — if a CloudFormation stack exists, it would mean someone created parallel resources (drift) or an unexpected ownership confusion. Record `N/A` if no CloudFormation stack exists (which is the expected result). A 5-year-old version: "you check the master plan is in a locked box and the lock is the right key."

- **Step 4 — Run the read-only CLI helper:** This is "the walkie-talkie asks the machine all the questions at once". `readonly-stack-checks.sh` runs a sequence of **read-only** AWS CLI commands (`describe-*`, `list-*`, `get-*`, `head-bucket`). It starts with an **account guard**: it runs `aws sts get-caller-identity` and if the returned account does not equal `EXPECTED_ACCOUNT_ID`, it **aborts with exit 1**. It then prints 14 sections (0 through 13): identity, network, ECR, ECS/logs, ALB, RDS, DynamoDB, S3, KMS, Secrets, API Gateway, WAF/CloudFront/ACM, CloudWatch/SNS, Budgets/Cost Explorer. Each section is separated by a `====` divider and titled. The output is human-readable text; the doc suggests `tee /tmp/aws-console-verification-evidence.txt` so you can copy the relevant bits into the evidence template. **Never mutate:** the script does not contain any `create-*`, `delete-*`, `put-*`, `update-*`, `start-*`, `stop-*`, `run-*`, `attach-*`, `detach-*`, `terminate-*`, or `execute-command` calls. The offline validator (Step 2) statically asserts this. A 5-year-old version: "one button asks all the safe questions; it refuses to ask dangerous ones."

- **Step 5 — Network Console click path:** This is "walk the fences and gates". The doc gives the exact Console path (`VPC → Your VPCs → tf-aws-dev-vpc` etc.) and the CLI equivalent (script section 1). The **expected** state is:
  - **VPC `tf-aws-dev-vpc`** exists with CIDR (default `10.20.0.0/16`).
  - **2 public subnets** (`tf-aws-dev-public-1`, `tf-aws-dev-public-2`) with **auto-assign public IPv4 = No**. Reason: even public subnets should not auto-assign IPs; only resources you explicitly place there (like a public ALB) should have public IPs.
  - **2 private subnets** (`tf-aws-dev-private-1`, `tf-aws-dev-private-2`) with **auto-assign public IPv4 = No**.
  - **Public route table** has `0.0.0.0/0 → IGW` (internet gateway). Private route table has NAT route **only if `enable_nat_gateway=true`**; otherwise no route to internet.
  - **Security groups**: ALB SG allows 80/443 from approved CIDRs (e.g., `0.0.0.0/0` for lab); internal ALB SG allows 80 from VPC CIDR only; ECS SG allows 8080 from ALB SGs only; RDS SG allows 5432 from ECS SG only (never `0.0.0.0/0`).
  - **VPC endpoints**: S3 and DynamoDB **gateway endpoints** always exist (free, per reference 45); interface endpoints exist **only if `enable_interface_endpoints=true`** (paid).
  - **NAT gateways and Elastic IPs**: count 0 by default; enabled only if approved (cost).
  - **Flow logs**: `/aws/vpc/tf-aws-dev/flow-logs` exists if `enable_flow_logs=true` (default true).
  - **What goes wrong:** a public DB (RDS SG with `0.0.0.0/0`), a missing S3/DynamoDB gateway endpoint (private tasks cannot reach those services without NAT), a NAT gateway left on unexpectedly (surprise bill), an ECS task with a public IP (security incident). A 5-year-old version: "you check every gate is where the map says and only opens the right way."

- **Step 6 — ECR repositories and images:** This is "are the toy boxes here with the right labels?" ECR is the container registry. The task definitions in reference 46 pull images by tag/digest from here. For each of the 8 services (`catalog`, `order`, `inventory`, `payment`, `invoice`, `audit`, `notification`, `analytics`):
  - Repository exists with name `tf-aws-dev/<service>`.
  - **Tag mutability = IMMUTABLE**. Reason: reference 45 created repos as immutable; you cannot overwrite an existing tag. If you push a new image, use a new tag or digest.
  - **Scan on push = Enabled**. Reason: AWS scans the image for known vulnerabilities on push. Findings are informational but a `HIGH`/`CRITICAL` finding warrants review.
  - **Encryption = KMS** with the platform key. Reason: images are stored encrypted.
  - At least one image exists with a tag matching `runtime_image_tags`/`runtime_image_overrides` (from reference 46's tfvars). If no image exists, ECS tasks fail with `CannotPullContainerError` or `ImagePullBackOff`.
  - **What goes wrong:** missing image = ECS fails to start; wrong tag = task definition pulls old/wrong code; mutable tag policy = you cannot prove which code is running. A 5-year-old version: "the toy box has the right name on it, and the toys inside are the ones we asked for."

- **Step 7 — ECS services and tasks:** This is "are the shops open, are the workers at their posts?" ECS cluster `tf-aws-dev-cluster` should have:
  - **8 services**: catalog, order, inventory, payment, invoice, audit, notification, analytics — all ACTIVE.
  - **Desired count vs Running count**: match. If desired=1, running=1 (or more if autoscaled). If desired=1, running=0, the task is failing to start.
  - **Pending count**: 0 after startup. Pending > 0 for a long time means the task cannot be placed (no capacity, no subnet IPs, no image).
  - **Task configuration**: each task shows the private subnet, the ECS security group, and **public IP disabled**. If a task has a public IP, this is a security FAIL — investigate why (misconfigured network configuration).
  - **Task definition revision**: matches the current Terraform-applied revision (from reference 46). If the revision number jumped unexpectedly, someone deployed a different image.
  - **Deployment circuit breaker**: configured with rollback. If a deployment fails, ECS rolls back to the previous task definition. This is why a bad image or bad config does not stay broken forever.
  - **What goes wrong:** service stuck in `PENDING`, tasks crash-looping, tasks with public IP, wrong task definition revision. A 5-year-old version: "you count the shops are open and the workers are all wearing the right badge."

- **Step 8 — CloudWatch logs:** This is "is the day log written in a normal way, without secrets?" For each service, the log group `/aws/ecs/tf-aws-dev/<service>` should have:
  - Recent log streams (from the current task).
  - JSON-formatted log lines with fields like `timestamp`, `level`, `message`, `service`, `correlationId`, `traceId` (depending on service).
  - Startup lines like `Started Application in 12.3 seconds` or `Tomcat started on port 8080` — normal INFO-level lines.
  - **No plaintext tokens, passwords, or customer PII** in the logs. This is the security check. If you find a token in the logs, it is a security FAIL. The Vault lab (reference 43) checks this; reference 47's check is a second witness.
  - **No repeated crash/restart pattern**: the same task ID appearing multiple times with `ERROR`, `Exception`, `OutOfMemoryError`, or `health check failed` means the service is unhealthy. A **single** startup WARNING (e.g., a deprecation notice) is normal; a **recurring** ERROR is not.
  - **Logs Insights query**: the doc gives a query like `fields @timestamp, @message | filter @message like /ERROR|Exception|Started|Tomcat|Netty/ | sort @timestamp desc | limit 50`. This is a quick filter to surface both startup success lines and error lines for a service. Run it across all 8 log groups to compare.
  - **What goes wrong:** no log streams (task not logging — egress or IAM issue), repeated ERROR lines (real problem), secrets in logs (security incident), no INFO-level startup line (service has not started yet or is stuck). A 5-year-old version: "the diary has today's date and normal entries; no one wrote their password on the page."

- **Step 9 — ALB, target groups, target health, and access logs:** This is "the reception desk forwards to the right shop, and the shop's open sign is green." The ALB checks are the most nuanced because reference 47's own audit correction is here:
  - **Internal ALB** (`tf-aws-dev-internal`): scheme **internal** (not internet-facing). This is the private reception desk. It is not reachable from the internet.
  - **Public ALB** (`tf-aws-dev-public`): scheme **internet-facing**, but only if `enable_public_alb=true` was explicitly approved in reference 46. If not enabled, this is N/A.
  - **Listeners** on internal ALB:
    - HTTP 80 listener with default fixed 404, plus rule `priority 5` for `/health` returning fixed 200 JSON `{"status":"ok","surface":"internal-alb"}`, plus 8 service rules (`priority 10–17`) for `/v1/products*`, `/v1/orders*`, `/v1/inventory*`, `/v1/payments*`, `/v1/invoices*`, `/v1/audit/records*`, `/v1/notifications*`, `/v1/analytics*` forwarding to matching target groups.
    - **The audit correction is critical here**: earlier drafts used `/api/<service>/*` paths, but ALB does not rewrite paths. Services listen on `/v1/...`. So the rules must match `/v1/...`. If you see `/api/...` in the rules, the apply was from before the audit correction and should be re-applied.
  - **Listeners** on public ALB (if enabled):
    - HTTP 80 listener with default 301 redirect to HTTPS.
    - HTTPS 443 listener with TLS 13 policy (`ELBSecurityPolicy-TLS13-1-2-2021-06`) and ACM certificate ARN.
    - Same 8 service rules as internal ALB.
  - **Target groups** (`tf-aws-dev-<service>`):
    - Protocol HTTP, port 8080, target type `ip` (Fargate registers by IP), health check path `/health/live`, interval 15s, timeout 5s, healthy threshold 2, unhealthy threshold 3.
    - **Targets** tab: each service should have at least 1 target with status **`healthy`**, and the reason `Target.ResponseCodeMismatch` or `Target.Timeout` would be an error.
    - **Port**: 8080. If the target is registered on a different port, health check will fail.
  - **Access logs**: S3 bucket `tf-aws-dev-alb-logs-<account>` with `alb-logs/AWSLogs/<account>/...` objects. These appear only after traffic. The bucket should be versioned, SSE-KMS encrypted, public-access-blocked, TLS-only policy, lifecycle-managed.
  - **What goes wrong:** target unhealthy (app not started, wrong port, SG mismatch, wrong health check path), internal ALB scheme showing `internet-facing` (misconfig — never), public ALB present when not approved (security/cost error), HTTPS listener missing TLS13 policy (security error), no access logs (security/forensics error), `/health` on internal listener returning 404 (rule missing), `/api/...` paths in rules (apply predates audit correction). A 5-year-old version: "the reception desk knows the right shop name, the shop's open sign is green, and the desk writes every visitor into the security log."

---

**End of Turn 1 of 6.**

**Next turn (Turn 2 of 6) will continue with:**
- Baby-step rows 10–18 (second half) with the same depth of explanation
- Verification and validation checklist (bash block) + `mmdc` honesty explanation
- All **7 Mermaid diagrams (47.1 through 47.7)** preserved verbatim with their full init directive (no node/edge/label deletion) + memory hooks for each diagram + explanation of the reasoning behind the full init directive (so if your renderer errors, you know exactly where to look)
- Note on why the diagrams are preserved with the original `%%{init: ...}%%` block intact (because you asked me not to narrow; if your renderer errors, share the exact error text and diagram name and I will diagnose without deleting any content)

Nothing from the original reference 47 has been removed or shortened in Turn 1. The coverage checklist at the top tracks every section and its turn.
# UPGRADED REFERENCE 47 — TURN 2 OF 6

Continuation from Turn 1 (baby-step rows 1–9 delivered). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`.

**Mermaid note for this turn:** all seven Mermaid diagrams (47.1 through 47.7) are reproduced **verbatim** with their full original `%%{init: ...}%%` directive, all classDef styles, all node labels, all edges, all participants, all notes. I have **not** simplified or removed anything from inside the ````mermaid` fences. If your renderer errors, please paste the exact error text and diagram name (e.g., "47.1 flowchart") — I will then diagnose the specific line (often the `htmlLabels:true` flag, a label containing `{`/`}`, or a colon in a sequence message) **without deleting any node, edge, label, or note**. Removing content to "fix" a rendering error would violate your no-deletion rule and would not be an honest fix.

---

### Baby-step Console/CLI verification steps — continued (rows 10–18)

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---|---|---|---|
| 10 | RDS Console: **RDS → Databases → `tf-aws-dev-postgres`** → Connectivity & security (Publicly accessible **No**, VPC/private subnets/SG `tf-aws-dev-rds-postgres`), Configuration (engine PostgreSQL, class, storage encrypted KMS, backup retention, Multi-AZ as approved, deletion protection/skip final snapshot as approved), Maintenance & backups. For the disposable lab, use **RDS → Query Editor** with the RDS-managed secret (read-only SQL `SELECT datname FROM pg_database ORDER BY datname;`) to confirm 7 service databases exist (`orders`, `inventory`, `payments`, `invoices`, `audit`, `notifications`, `analytics`). CLI equivalent script section 5. | Confirms private encrypted DB, backup/teardown flags, and that the manual DB bootstrap SQL actually ran. | Publicly accessible false; Storage encrypted true; KMS key is platform key; status Available; 7 service databases listed (plus default `postgres`/`ecommerce` if present). Missing service DB is a FAIL even if RDS is Available — ECS tasks will fail Flyway/JDBC startup. |
| 11 | DynamoDB Console: **DynamoDB → Tables → `tf-aws-dev-catalog`** → Indexes (GSI1; hash `GSI1PK`, range `GSI1SK`, ALL projection), Capacity (On-demand/PAY_PER_REQUEST), Backups → Point-in-time recovery Enabled, Exports/streams → Streams enabled `NEW_AND_OLD_IMAGES`. CLI equivalent script section 6. | Confirms the catalog table matches service code and outbox/stream needs. | Table ACTIVE, PK/SK and GSI1 keys match, PITR enabled, KMS encryption enabled, stream enabled with `NEW_AND_OLD_IMAGES`, deletion protection only if approved. |
| 12 | S3 Console: **S3 → Buckets** → `tf-aws-dev-invoice-documents-<account>`, `tf-aws-dev-audit-archive-<account>`, `tf-aws-dev-flink-checkpoints-<account>`, `tf-aws-dev-alb-logs-<account>` (if ALB enabled): Properties → Bucket Versioning Enabled, Default encryption SSE-KMS, Block Public Access all settings ON, Object Ownership Bucket owner enforced; Permissions → Block public access + TLS-only bucket policy; Management → Lifecycle rule expiry/multipart abort. Do not click Upload/Delete. CLI equivalent script section 7. | Confirms data/document buckets are private, encrypted, versioned and lifecycle-managed. | All listed protections true; no public ACL/policy; lifecycle active; object listing optional/approved only (may contain synthetic documents, still do not paste content into evidence). |
| 13 | KMS + Secrets Manager Console: **KMS → Customer managed keys** → `alias/tf-aws-dev-platform`: Key policy allows account root + CloudWatch Logs/S3/DynamoDB use; Key rotation Enabled; alias matches. **Secrets Manager → Secrets** → `tf-aws-dev/payment-webhook-secret`, `tf-aws-dev/notification-receipt-secret` (and RDS-managed secret from RDS console `Master user secret`): verify names/ARNs/KMS/rotation metadata only. Never click “Retrieve secret value” during evidence collection and never paste values. Optional **Systems Manager → Parameter Store** only if you created non-secret parameters; none are required by reference 46 Terraform by default. CLI equivalent script sections 8–9. | Confirms encryption and secret containers without exposing secrets. | KMS key Enabled + rotation Enabled; secret containers exist with expected KMS key and no accidental deletion scheduled; no secret values appear in terminal output/evidence. |
| 14 | Edge Console (only if full edge profile enabled): **API Gateway → APIs → `tf-aws-dev-edge-http-api`** → Routes (`ANY /v1/{proxy+}` Authorization JWT; `GET /health` Authorization NONE), Authorizers (`keycloak-jwt` JWT with approved issuer/audience), Integrations (HTTP_PROXY VPC link to internal ALB listener), VPC links (`tf-aws-dev-edge-vpc-link` Available), Stages (`$default`, auto-deploy, throttling rate/burst, access log group `/aws/apigateway/tf-aws-dev-edge/access-logs`). **WAF & Shield → Web ACLs → `tf-aws-dev-edge-waf`** → Rules: global rate rule 2000/300s + critical `/v1/payments` rule 200/300s both custom response 429; managed common rules; Associated resources includes API Gateway stage ARN. **CloudFront → Distributions** if enabled: origin is API Gateway execute-api domain, viewer protocol redirect-to-https, origin protocol https-only, CachingDisabled cache policy, default certificate unless custom domain approved. **ACM → Certificates** (public ALB cert approved/ISSUED if public ALB enabled) and **Route 53 → Hosted zones** (only if custom domain exists; none required by default Terraform). CLI equivalent script sections 10–11. | Confirms edge privacy, JWT gate, throttling/WAF 429 rules, TLS and optional CDN behavior without exposing ALB publicly. | VPC link integration is private; `/api/{proxy+}` requires JWT; `/health` NONE; WAF global+critical rules return 429; WAF associated with stage; CloudFront HTTPS-only/no caching if enabled; public ALB absent unless approved; no public DB/admin routes. |
| 15 | Observability Console: **CloudWatch → Dashboards → `tf-aws-dev-runtime`** (ECS CPU/memory, ALB 5xx if ALB, log errors, DynamoDB throttles/errors, RDS CPU/memory/connections widgets); **CloudWatch → Alarms → All alarms** filter `tf-aws-dev` (43 with ALB, 27 without ALB); **SNS → Topics → `tf-aws-dev-runtime-alarms`** and Subscriptions (email PendingConfirmation until you click confirm in inbox); **CloudWatch → Logs → Metric filters** `/aws/ecs/tf-aws-dev/<service>` pattern `ERROR`; **CloudWatch → Metrics** namespaces `AWS/ECS`, `AWS/ApplicationELB` (if ALB), `AWS/RDS`, `AWS/DynamoDB`, `Ecommerce/Logs`. **X-Ray → Service map/Traces**: only populated if an approved OTel/X-Ray collector layer exists; reference 46 Terraform does not deploy X-Ray collector/OpenSearch/ELK, so mark N/A with honest note if no traces. CLI equivalent script section 12. | Confirms monitoring/alarm/notification path and keeps X-Ray/ELK claims honest. | Dashboard renders panels; alarm count matches 43/27; alarm states are OK/INSUFFICIENT_DATA (explain no traffic) not unexpected ALARM; SNS subscription confirmed if email configured; metric filters 8; logs show correlation IDs; X-Ray/ELK marked N/A unless separately deployed. |
| 16 | Run HTTP smoke checks using doc section “Smoke HTTP, JWT and 429 checks”: first `GET $EDGE_URL/health` (if full edge) expecting 200; `curl -i "$EDGE_URL/api/catalog/<approved-path>"` without token expecting 401/403; with valid approved Keycloak token expecting service response (200/400/404 as endpoint semantics, not 401/403/5xx); wrong-audience token rejected; public ALB profile `curl -k?` no — use proper TLS verification `curl -i https://<public-alb-dns>/api/catalog/<approved-path> -H "Authorization: Bearer $TOKEN"`; `curl -i http://<public-alb-dns>/...` expecting 301 HTTPS. Then run the small approved burst for **429** (`rate_limited`) on `/v1/payments/<approved-payment-id>` or stage throttle; record count/status/body; stop immediately. | Proves real request path, auth enforcement, TLS redirect and rate-limit response contract. | `/health` 200; no token/wrong token 401/403; valid token not 401/403/5xx; HTTP→HTTPS 301; approved burst yields HTTP 429 JSON containing `rate_limited`; service logs not overloaded; no secrets in curl output. This is live verification and must be actually run before marking PASS; reference 47 authoring turn did not execute it. |
| 17 | Budgets/Cost Explorer/residual: **Billing and Cost Management → Budgets** (approved budget + alerts), **Cost Explorer** (daily service costs for EC2/ECS/ALB/NAT/RDS/DynamoDB/S3/CloudFront/WAF/API Gateway/CloudWatch/Secrets Manager/KMS), **Billing → Cost allocation tags** (env/owner/purpose/expiry/iac-owner/data-class/cost-center). If pausing, scale ECS desired count to 0 only with approval (not during read-only evidence unless that is your approved action), then check residual: no unintended NAT gateway/Elastic IP/public ALB/CloudFront/API Gateway/WAF/interface endpoints; RDS/S3/logs/KMS/Secrets deletion windows understood. CLI equivalent script sections 13/residual notes. | Confirms cost guardrails and catches unexpected billable leftovers; prepares reference 52 teardown. | Budget exists and notifications configured; costs match approved resources; no unexpected billable NAT/EIP/ALB/CloudFront/API Gateway while supposed to be off; residual list recorded with owner/teardown date; billing lag acknowledged (cost data can lag hours). |
| 18 | Fill `platform/aws-console-verification/evidence-template.md` (copy to secure ignored location), mark each of 22 rows PASS/FAIL/N/A with redacted observation + command/Console path, record overall result, sign-off, evidence storage and teardown follow-up date. If any FAIL: record exact row, do not claim verified; use troubleshooting matrix and fix only through approved references (e.g. reference 46 apply/DB SQL/images/secrets/egress) before re-verifying. | Creates honest auditable evidence and clear next action. | Every row has state PASS/FAIL/N/A (no blank PENDING for claimed verification); overall result honest; no secret values/tokens/account-sensitive data committed; teardown owner/date recorded. |

### Added explanation of baby-step rows 10–18

- **Step 10 — RDS PostgreSQL inspection:** This is "the record room is locked, encrypted, and stocked with the right shelves." Read-only checks:
  - **Publicly accessible = No**. This is the single most important safety property for the DB. If it says Yes, this is a security FAIL. A public RDS instance with a weak password is a common breach cause.
  - **Storage encrypted = true**, KMS key = platform key. Data at rest is encrypted.
  - **Status = Available**. If `Creating`/`Modifying`/`Backing-up`, wait (this is transient). If `Failed`/`Incompatible-network`/`Storage-full`/`Inaccessible-encryption-credentials`, this is a FAIL — investigate.
  - **Backup retention** matches approval (default 1 day for disposable lab; production should be higher). **Multi-AZ** matches approval (default false in lab; production should be true).
  - **Deletion protection** matches approval (default false in lab for clean teardown; production should be true). **Skip final snapshot** matches approval (default true in lab; production should be false to keep a backup).
  - **RDS → Query Editor** (or an approved private psql route): `SELECT datname FROM pg_database ORDER BY datname;` should show **7 service databases** (`orders`, `inventory`, `payments`, `invoices`, `audit`, `notifications`, `analytics`) plus the default `postgres` and `ecommerce` (the initial `rds_db_name`). Missing service DBs = FAIL even if RDS is Available. Reason: the reference 46 ECS tasks expect these DBs; if they do not exist, Flyway/JDBC startup fails with `FATAL: database "..." does not exist`. The fix is to run reference 46's `bootstrap-service-databases.sql` as the RDS master user.
  - **What goes wrong:** Publicly accessible=true (security FAIL); Storage encrypted=false (FAIL); status not Available (transient or FAIL); missing service DBs (FAIL — ECS tasks will crash-loop). A 5-year-old version: "the record room door is locked from the outside, the shelves are inside, and the right folders are on the shelves."

- **Step 11 — DynamoDB catalog table:** This is "the catalog shelf is set up the way the shop expects."
  - **Table ACTIVE**.
  - **PK string, SK string** — matches what the catalog service code expects.
  - **GSI1** with hash `GSI1PK`, range `GSI1SK`, projection `ALL` — the catalog's secondary index for category/status queries. Missing GSI1 = catalog queries fail.
  - **Capacity mode = On-demand** (`PAY_PER_REQUEST`) — reason: no capacity planning needed; scales automatically. **Provisioned** would require setting read/write capacity units; if the code is provisioned and under-provisioned, you get throttles.
  - **Backups → Point-in-time recovery Enabled** — you can restore to any point in the last 35 days. Cheap; catches data corruption.
  - **Streams enabled with `NEW_AND_OLD_IMAGES`** — the catalog's stream emits both old and new item images on every change. Reason: future outbox / CDC consumers need old + new to detect changes. Missing stream = broken outbox assumption.
  - **Encryption KMS** with platform key.
  - **Deletion protection** only if approved (default false in lab).
  - **What goes wrong:** GSI1 missing (catalog query errors); PITR disabled (no restore capability); stream disabled (no CDC; outbox breaks); KMS disabled or not set; table status not ACTIVE (transient). A 5-year-old version: "the catalog shelf has the right labels, there's a helper shelf (GSI) for finding things quickly, and the shelf writes a record whenever a book is added or removed."

- **Step 12 — S3 buckets:** This is "the record cabinets are locked, encrypted, and have an expiry rule."
  - **Bucket list**: `tf-aws-dev-invoice-documents-<account>`, `tf-aws-dev-audit-archive-<account>`, `tf-aws-dev-flink-checkpoints-<account>`, and `tf-aws-dev-alb-logs-<account>` (only if ALB enabled).
  - **Versioning Enabled** — older versions of objects are kept. Reason: protects against accidental overwrite/delete; useful for audit.
  - **SSE-KMS** with platform key — objects encrypted at rest.
  - **Block Public Access all 4 settings true** — the bucket cannot be made public even if the bucket policy tries. If any of the 4 settings is false, this is a security FAIL. The 4 settings are: `BlockPublicAcls`, `IgnorePublicAcls`, `BlockPublicPolicy`, `RestrictPublicBuckets`.
  - **Object Ownership Bucket owner enforced** — ACLs are disabled. Reason: ACLs are legacy and can leak. Disabling them removes a class of misconfiguration.
  - **Lifecycle rules**: expiration after N days (e.g., 90 for invoice-documents, 365 for audit-archive, 30 for flink-checkpoints); abort incomplete multipart after 7 days. Reason: without lifecycle, S3 grows forever and costs money; incomplete multipart uploads cost storage silently.
  - **Bucket policy**: TLS-only deny (`DenyInsecureTransport`); for `alb-logs` also allow the ELB log delivery service. No wildcard public principal.
  - **Do not click Upload/Delete** — this is verification, not mutation. Only list objects if approved, and even then never paste object content (may contain synthetic customer data) into evidence.
  - **What goes wrong:** PublicAccessBlock false (security FAIL); encryption not KMS (or AES256 instead of KMS); lifecycle missing (unbounded cost); versioning disabled (no rollback); `alb-logs` bucket missing when ALB is enabled (ALB access logs will fail to write; ALB will still serve traffic but forensics is lost); `alb-logs` bucket present when ALB is not enabled (cost leftover from an earlier apply). A 5-year-old version: "the filing cabinet is locked, the drawer has a version of every paper, old papers are cleared after a while, and no stranger can open the drawer."

- **Step 13 — KMS and Secrets Manager:** This is "the key safes and the secret cupboards exist and are locked." Read-only only:
  - **KMS key** `alias/tf-aws-dev-platform`: **Enabled = true**, **Key rotation Enabled = true**. The key policy allows the account root plus service-level use (CloudWatch Logs, S3, DynamoDB). Reason: without rotation, key material is fixed forever; with rotation, the key material rotates every year (AWS-managed) and re-encryption happens transparently.
  - **Secrets Manager containers**:
    - `tf-aws-dev/payment-webhook-secret` — the reference 46 placeholder for the payment webhook secret.
    - `tf-aws-dev/notification-receipt-secret` — the reference 46 placeholder for the notification receipt secret.
    - **The RDS-managed secret** (name begins `rds!db-...`, referenced from RDS console) — the DB master credential, auto-generated by RDS.
  - For each secret, check metadata only: **Name/ARN**, **KMS key**, **Rotation enabled** (for placeholder secrets, rotation is optional — the values were populated manually outside Terraform; for the RDS-managed secret, rotation is managed by RDS), **DeletedDate** (must be empty; if set, deletion is scheduled — a warning).
  - **Never click "Retrieve secret value"** — that would show the plaintext secret in the Console. If you need to prove the secret has a value, do it outside evidence (e.g., `describe-secret` does not print the value; `get-secret-value` does — the script does not call it).
  - **Systems Manager → Parameter Store** — only if you created approved non-secret parameters. Reference 46 Terraform does not create any Parameter Store parameters by default. Mark N/A unless you added them.
  - **What goes wrong:** KMS disabled or rotation off (weak key management); secret deletion scheduled (unexpected `DeletedDate` — restore or re-create via approved reference 46 apply); accidental `get-secret-value` call printed to terminal (security incident — the value is now in shell history / terminal buffer); SSM parameter expected but missing (misconfigured reference 46 apply). A 5-year-old version: "the key safe has a lock that turns every year; the secret cupboards have the right labels; you never open the cupboard just to look inside."

- **Step 14 — Edge (API Gateway, VPC link, JWT authorizer, WAF, CloudFront, ACM, Route 53):** This is "the airport checkpoint is wired correctly." Only relevant if `enable_edge_full_profile=true` was approved in reference 46:
  - **API Gateway HTTP API** `tf-aws-dev-edge-http-api`: exists; protocol HTTP.
  - **Routes**: `ANY /v1/{proxy+}` with **Authorization JWT**; `GET /health` with **Authorization NONE**. The audit correction changed the route from `/api/{proxy+}` to `/v1/{proxy+}` so the path forwarded to the internal ALB matches the real controller paths. If you see `/api/...`, the apply predates the audit correction — re-apply reference 46.
  - **Authorizers**: `keycloak-jwt` with type **JWT**, issuer `https://<keycloak>/realms/<realm>`, audience `ecommerce-api` (or the approved `keycloak_audience`).
  - **Integrations**: HTTP_PROXY VPC link to the internal ALB listener. **VPC link** `tf-aws-dev-edge-vpc-link` must be **Available**. If `Pending` or `Failed`, the edge cannot reach the internal ALB.
  - **Stage** `$default` with auto-deploy; default route throttling rate/burst matches approved variables; access log group `/aws/apigateway/tf-aws-dev-edge/access-logs`.
  - **WAF `tf-aws-dev-edge-waf`** (scope Regional):
    - Global per-IP rate rule: limit `waf_rate_limit` (default 2000) / `waf_evaluation_window_sec` (default 300s), custom response 429.
    - Critical route rate rule: prefix `/v1/payments` (default; audit-corrected), limit `critical_waf_rate_limit` (default 200) / 300s, custom response 429.
    - Managed common rules: `AWSManagedRulesCommonRuleSet` (enabled by default).
    - **Associated AWS resources** includes the API Gateway stage ARN. If not associated, WAF exists but does nothing.
  - **CloudFront** (if `enable_cloudfront=true`):
    - Distribution origin = API Gateway execute-api domain (HTTPS only).
    - Viewer protocol = redirect-to-https.
    - Cache policy = `CachingDisabled` (UUID `4135ea2d-...`); origin request policy = `AllViewer` (`216adef6-...`). Reason: API responses must never be cached; the Authorization header must be forwarded.
    - Default CloudFront certificate unless a custom domain + ACM cert is attached (reference 46 does not attach a custom domain).
    - Status `Deployed` (initial deployment takes ~15 minutes).
  - **ACM** (Certificate Manager): if public ALB is enabled, the certificate ARN in the same region must be **ISSUED**. If `PENDING_VALIDATION`, follow DNS validation instructions. CloudFront default cert needs no ACM.
  - **Route 53**: only if you created a custom domain; reference 46 Terraform does not create a hosted zone or DNS records by default. Mark N/A.
  - **What goes wrong:** route is `/api/...` instead of `/v1/...` (apply predates audit correction); VPC link Pending/Failed; JWT authorizer not JWT type; WAF rate rules missing or response not 429; WAF not associated with the stage; CloudFront cache policy not CachingDisabled (would leak data); ACM cert PENDING_VALIDATION or expired; Route 53 empty (expected). A 5-year-old version: "the airport checkpoint has the right sign (wristband check), the wristband checker knows the right issuer, the crowd counter has the right limits, the WAF sign says 429, and the CloudFront CDN in front of it does not remember requests."

- **Step 15 — Observability (CloudWatch, SNS, X-Ray):** This is "the CCTV room is wired and the alarm bell is connected." Checks:
  - **CloudWatch dashboard** `tf-aws-dev-runtime` — should render with panels: ECS CPU, ECS memory, ALB target 5xx (if ALB), log error counts, DynamoDB throttles/system errors, RDS CPU/memory/connections. If the dashboard is missing, the observability module was not applied.
  - **CloudWatch alarms** with prefix `tf-aws-dev` — count must match:
    - **43 alarms** when an ALB is enabled (8 log error + 8 ALB target 5xx + 8 ALB unhealthy hosts + 8 ECS CPU + 8 ECS memory + 1 RDS CPU + 1 RDS free storage + 1 DynamoDB throttles).
    - **27 alarms** when no ALB is enabled (8 log error + 8 ECS CPU + 8 ECS memory + 1 RDS CPU + 1 RDS free storage + 1 DynamoDB throttles).
    - Alarm **states**: `OK` (normal — the metric is below threshold), `INSUFFICIENT_DATA` (no traffic yet — normal for a fresh deploy, but note it in evidence), `ALARM` (a threshold was crossed — investigate; may be transient during startup).
  - **SNS topic** `tf-aws-dev-runtime-alarms` exists. **Subscriptions**: if `alarm_email` was set, one email subscription exists with status **`PendingConfirmation`** until the recipient clicks the link in their inbox. `PendingConfirmation` is normal; it becomes `Confirmed` after the click. Do not paste the recipient email address into evidence.
  - **Metric filters**: 8 filters, one per service, on `/aws/ecs/tf-aws-dev/<service>`, pattern `ERROR`. If fewer than 8, some service's log group is missing or the filter was not created.
  - **CloudWatch Metrics** namespaces: `AWS/ECS`, `AWS/ApplicationELB` (if ALB), `AWS/RDS`, `AWS/DynamoDB`, `Ecommerce/Logs` — all should have datapoints after traffic.
  - **X-Ray** — reference 46 Terraform does **not** deploy X-Ray collector, OpenSearch, or ELK. If you see no traces in X-Ray, that is **expected** — mark `N/A` in evidence. Do not claim "we have X-Ray" or "we have ELK" based on reference 47. Reference 48 is the visualisation/observability reference that may add these.
  - **What goes wrong:** dashboard missing; alarm count wrong (27 when ALB enabled → the observability module does not see the ALB; 43 when ALB disabled → alarams attached to nonexistent ALB); alarm in `ALARM` state (real problem — investigate logs/metrics); SNS subscription still `PendingConfirmation` after a long time (recipient missed the email — ask them to check spam or re-confirm); metric filters missing (log error alarms will have no data); X-Ray/ELK claimed as "deployed" when only OTel endpoint injection exists (over-claiming). A 5-year-old version: "the CCTV screens show live pictures; the alarm bell is wired; the receiver has not yet pressed the 'I hear the bell' button; the fancy analytics screen (X-Ray) is not here yet — we will build it later."

- **Step 16 — Live HTTP smoke checks:** This is "ring the doorbell a few times." Only after reference 46 is approved and deployed:
  - **Full edge** (if enabled):
    - `GET $EDGE_URL/health` — should return 200 with body `{"status":"ok","surface":"internal-alb"}`. This proves the path: API Gateway → VPC link → internal ALB → fixed 200 response.
    - `GET $EDGE_URL/v1/products?limit=1` **without token** — should return 401/403. If it returns 200, the JWT authorizer is not enforcing (security FAIL).
    - Same request **with a valid approved Keycloak token** — should return 200 (or a business error 400/404 if the endpoint semantics expect that), but not 401/403/5xx. If 401, the token is wrong (issuer/audience mismatch); if 403 from WAF, the rate rule may have blocked (check WAF sampled requests); if 404, the path rule or controller prefix is wrong (verify `/v1/products`, not `/api/products`).
    - Same request **with a wrong-audience token** — should return 401/403. Proves the audience check.
  - **Public ALB minimal profile** (if enabled):
    - `curl -i http://<public-alb-dns>/v1/products?limit=1` — should return 301 to HTTPS.
    - `curl -i https://<public-alb-dns>/v1/products?limit=1 -H "Authorization: Bearer $TOKEN"` — should return 200 (do not use `curl -k` — that would hide TLS errors).
  - **Rate limit / 429 checks** (only with approval and small bounded loop):
    - Test 1 (API Gateway throttle): rapid burst of ~160 requests at default settings (burst limit 100) — expect 429 from API Gateway. Body format is AWS-generated.
    - Test 2 (WAF critical route): a paced burst of ~220 requests to `/v1/payments/<approved-payment-id>` at ~25 rps (with `sleep 0.04`) — after 200 requests in 300s, WAF critical rule returns 429 with JSON `{"error":"rate_limited","message":"Too many requests"}`. See the doc's "Smoke HTTP" section C for the two options (either lower API Gateway burst limit via approved config OR pace below API Gateway rate). If you blast too fast, API Gateway throttle fires before WAF, and you will see API Gateway's 429 not WAF's.
  - **What goes wrong:** `/health` 404 (internal ALB `/health` rule missing) / 502/503 (VPC link Pending or target unhealthy); no-token 200 (authorizer missing — security FAIL); valid token 401 (issuer/audience mismatch; check Keycloak client config); valid token 404 (path is `/api/...` vs `/v1/...` mismatch); valid token 5xx (backend error — check service logs); HTTP 200 instead of 301 on public ALB (redirect rule missing); 429 missing during burst (WAF not associated or burst too slow); 403 instead of 429 (WAF custom response not applied); secrets in curl output (STOP — redact). A 5-year-old version: "you ring the doorbell without a wristband — the guard says no. With a valid wristband — the shop opens. With the wrong wristband — the guard says no. With too many rings in a short time — the crowd counter says 429 'come back later'."

- **Step 17 — Budgets, Cost Explorer, residual:** This is "check the electricity meter and look for lights left on." Checks:
  - **Billing and Cost Management → Budgets**: an approved budget exists with alerts. If no budget was created in reference 44, this is a process gap — the reference 44 checklist should have created one.
  - **Cost Explorer**: daily service costs over an approved date range. Look at EC2 (for NAT/EIP), ECS/Fargate, ALB, RDS, DynamoDB, S3, CloudFront, WAF, API Gateway, CloudWatch, Secrets Manager, KMS. Each should match expected (zero if feature not enabled; small if feature enabled with light traffic). Cost data lags hours — do not expect instant numbers.
  - **Billing → Cost allocation tags**: the 7 tags (`env`, `owner`, `purpose`, `expiry`, `iac-owner`, `data-class`, `cost-center`) should be activated in Billing so they appear in cost reports. If not activated, costs are not grouped by these tags. This is a one-time account setting (reference 44 does it); reference 47 checks it is done.
  - **Residual check**: scan for unexpected billable resources:
    - NAT gateway — expected 0 by default. If 1 and you did not enable `enable_nat_gateway=true`, this is a leftover; investigate.
    - Elastic IP — expected 0 by default. Same.
    - Public ALB — expected 0 unless approved. If present unapproved, this is a security/cost error.
    - CloudFront distribution — expected 0 unless edge+CloudFront was enabled. If present unapproved, investigate.
    - API Gateway — expected 0 unless edge was enabled.
    - WAF — expected 0 unless edge was enabled.
    - Interface endpoints — expected 0 unless approved.
    - Fargate tasks — running while you are not using them means charges. If pausing, scale ECS to 0 with approval (not during read-only evidence unless it is the approved action).
  - **Residual list**: record findings (name, type, current state, why it exists, who will clean it up, teardown date). Reference 52 will execute teardown; reference 47's job is to **find** leftovers, not clean them.
  - **What goes wrong:** no budget (process gap); Cost Explorer not enabled (account setting — record error and move on); unexpected NAT/EIP/ALB/CloudFront (real cost); residual Fargate tasks running (hourly burn); cost data "zero" because Cost Explorer has not synced yet (normal; retry after hours). A 5-year-old version: "the bill is what we agreed; no lamps are left on by accident; anything we did not plan for is written down for later cleanup."

- **Step 18 — Fill the evidence template:** This is "write what you actually saw and sign." The template:
  - **Copy** `evidence-template.md` to a secure, ignored location (e.g., `~/evidence/ref47-<date>.md` — do not commit it).
  - **Metadata block**: date UTC, operator, approved account ID, approved region, AWS SSO profile used, reference 44/45/46 status (checkboxes), runtime profile applied, desired counts and image tags/digests, budget/teardown owner and expiry, reference 52 runbook reviewed (checkbox).
  - **22-row table**: one row per verification area. Each row has: `#`, `Verification area`, `Console path or CLI command used`, `Observed result (redacted)`, `Expected result`, `Status PASS/FAIL/N/A`, `Notes/follow-up`.
  - **Fill every row**: mark PASS (matches expected), FAIL (does not match), N/A (feature not deployed). **No blank PENDING for claimed verification.** PENDING is allowed while you are still verifying (before the sign-off), but the sign-off section makes clear whether the overall result is PASS or FAIL.
  - **Sign-off section**: `Overall result: PASS / FAIL / PARTIAL` (list failed rows); `Unexpected findings / security concerns`; `Cleanup/teardown follow-up date`; `Evidence storage location (secure/redacted)`.
  - **Redaction rules**: never paste tokens, secret values, customer PII, raw Terraform state, unrestricted screenshots, or unredacted account IDs if your policy forbids. Use `<account>` or the last 4 digits. Redact email addresses from SNS subscriptions.
  - **If any row is FAIL**: record the exact row, mark it FAIL, do not claim verified. Use the troubleshooting matrix to identify the likely cause. Fix only through approved references (46 re-apply, 52 teardown, or an ADR-approved change). Re-verify after fix.
  - **What goes wrong:** rows left PENDING but overall signed as PASS (over-claiming); no metadata block (cannot tell who/where/when); screenshot instead of observed values (screenshot is not auditable); FAIL rows hidden (dishonest); teardown date not recorded (resources linger). A 5-year-old version: "you fill in every row of the inspection sheet, mark each one Pass or Fail or N/A, sign the bottom, and file it where only the school can see it."

---

### Verification and validation checklist (local, actually executed while creating reference 47)

```bash
cd 04_APPLICATION/ecommerce-platform
python3 platform/aws-console-verification/validate_console_bundle.py
bash -n platform/aws-console-verification/readonly-stack-checks.sh
# NOT RUN here (requires approved deployed stack):
# AWS_PROFILE=course-dev AWS_REGION=us-east-1 EXPECTED_ACCOUNT_ID=<account> ./platform/aws-console-verification/readonly-stack-checks.sh
```

**Honest status:** this reference authoring turn executed only the offline validator, `bash -n`, Mermaid rendering and secret scan. **No AWS Console click, AWS CLI call, live HTTP/JWT/429 test, Budgets/Cost Explorer query or teardown was executed; no AWS account/credentials used; no cloud resource created or modified.**

### Added explanation of the verification checklist

**Why a bash block instead of prose:** it is copy-paste-runnable. A learner can paste these three lines into a terminal and know immediately whether the local bundle is consistent. The bash block has:
- `cd 04_APPLICATION/ecommerce-platform` — move to the app root, where the bundle lives.
- `python3 platform/aws-console-verification/validate_console_bundle.py` — the offline validator. It checks the doc contains 7 Mermaid diagrams, contains all required topic keywords, the script is syntactically valid (`bash -n` internally), the script has no mutating calls, the evidence template has all required sections, and the doc's "### File N:" sections match the actual workspace files. If any check fails, it prints `FAIL: ...` and exits 1. If all pass, it prints `OK: reference 47 local bundle validated: ...`.
- `bash -n platform/aws-console-verification/readonly-stack-checks.sh` — shell syntax check. If the script has a syntax error (missing `fi`, unbalanced `if`/`then`, etc.), `bash -n` fails. If valid, exits 0 silently.
- The **commented-out** line is the actual AWS run — commented because this reference authoring turn did **not** execute it. It is shown as a template so a learner knows the exact invocation once approved.

**Why "Honest status" paragraph follows:** because the three commands above include one that is commented out. A reader might think the commented command was run. The paragraph says plainly: only offline validator + `bash -n` were executed. No AWS call, no Console click, no curl smoke, no Budgets/Cost Explorer query, no teardown. This is the same honesty shape as reference 46's ending ("NO terraform plan/apply against AWS was executed") — a status stamp with a clear list of what was and was not executed.

**Why `mmdc` is mentioned in the honest status (via the "Mermaid rendering" phrase):** the reference 46 doc says "All Mermaid diagrams in this doc rendered with `mmdc` (validated 6/6 after fix pass)." Reference 47's honest status line lists "Mermaid rendering" among what was executed. `mmdc` is the Mermaid CLI renderer; it validates syntax (not content). "6/6 after fix pass" means the diagrams needed one round of iteration until all rendered; the doc does not claim the original seven rendered on first try. The same may be true of reference 47's seven diagrams (the validation evidence in Turn 6 will state how many rendered). A learner should remember: **`mmdc` proves the diagram parses, not that the described steps were executed.**

**Why no `terraform output` or AWS CLI command is shown here:** because reference 47's scope is offline validation only. The commands a learner runs *after* approval are in the walkthrough steps above (step 3, step 4) and in the CLI reference sections. The bash block above is the **local** offline sanity check.

**What would break if the validator were not run:** a learner might paste the doc's commands and find that `readonly-stack-checks.sh` fails `bash -n` (syntax error) or contains a mutating command by mistake, or that the doc claims a file exists that does not. Better to catch at local validation time.

---

### Mermaid visual diagrams (high-contrast numbered, renderable)

> **Render preservation note:** all seven Mermaid diagrams below are reproduced **verbatim** from the reference 47 attachment, with their original `%%{init: ...}%%` directive intact (including `"htmlLabels":true`, `"curve":"basis"`, `"nodeSpacing":55`, `"rankSpacing":65`, `"padding":15`, `"clusterBkg":"#F5F7FA"`, `"clusterBorder":"#90A4AE"`). All `classDef` styles, all node labels, all edges, all participants, all notes are preserved. Nothing has been simplified or removed inside the ````mermaid` fences.
>
> **If your renderer errors:** please paste the exact error message and the diagram number (e.g., "47.1 flowchart"). Common causes in this style are:
> - The `"flowchart":{"htmlLabels":true,...}` block inside the init directive; some older Mermaid versions do not accept `htmlLabels` in the init block, only in the `flowchart` top-level declaration. This is a **syntax** issue, not a content issue.
> - Node labels with `{` and `}` (e.g., `/v1/{proxy+}`). Some renderers require HTML-escaped entities (`&#123;` and `&#125;`) inside labels.
> - Sequence diagram messages with a colon inside the message text (e.g., "Read KV path ... secret/..."). The message text is fine after the first colon, but some older parsers choke.
> - `Note over App,DB: Service ready without DB_URL/DB_USERNAME/DB_PASSWORD env` — the comma separator is standard; the colon after the participants is required.
>
> I will **not** "fix" any of these by deleting nodes, edges, labels, or notes. If a fix is needed, it will be a **syntax-only** change (e.g., moving `htmlLabels` out of init) with the resulting rendered diagram containing every original element. I will list any such change explicitly.

### Diagram 47.1 — Full inspection journey from account guard to evidence sign-off

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
P1["1. Confirm account region profile budget and approval"]:::security
    P2["2. Inspect Terraform state outputs in S3 and KMS"]:::step
    P3["3. Inspect network VPC subnets routes SGs endpoints NAT EIP"]:::data
    P4["4. Inspect ECR images ECS services tasks logs"]:::step
    P5["5. Inspect ALB target groups health and access logs"]:::security
    P6["6. Inspect RDS DynamoDB S3 KMS Secrets Manager"]:::data
    P7["7. Inspect API Gateway CloudFront WAF ACM Route 53"]:::security
    P8["8. Inspect CloudWatch dashboard alarms SNS X-Ray status"]:::verify
    P9["9. Run health JWT and 429 smoke checks"]:::verify
    P10["10. Check Budgets Cost Explorer residual then sign evidence"]:::verify
    P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7 --> P8 --> P9 --> P10
```

**How to remember diagram 47.1:** this is the whole journey in one line. Say the 10 boxes out loud, one per finger: **account / state / network / images+runtime / ALB / data / edge / observability / smoke / cost+sign**. That is the exact order of the baby-step table. If you remember only one thing about reference 47, remember: **P1 to P10, in order**. The line is continuous because each step depends on the previous: you cannot inspect the ALB if you have not confirmed the account; you cannot inspect target health if you have not confirmed images exist; you cannot sign evidence if you did not inspect cost.

### Diagram 47.2 — Network and security-group verification flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
N1["1. VPC tf-aws-dev-vpc exists with DNS support and hostnames"]:::data
    N2["2. Two public subnets and two private subnets map public IP false"]:::security
    N3["3. Public route table has IGW default route private routes NAT only if approved"]:::step
    N4["4. S3 and DynamoDB gateway endpoints attached to private route tables"]:::data
    N5["5. Security groups allow only ALB paths ECS 8080 RDS 5432 from ECS"]:::security
    N6["6. No public DB ingress no public task IP flow logs enabled"]:::verify
    N1 --> N2 --> N3 --> N4 --> N5 --> N6
```

**How to remember diagram 47.2:** this is the **network checklist** in 6 steps: VPC → subnets → routes → endpoints → security groups → the "no public anything" test. The last box (N6) is the **failure detector**: "no public DB ingress, no public task IP, flow logs enabled". If any of those three is not true, you have a real finding. The chain is linear because you cannot check subnets before VPC, cannot check routes before subnets, cannot check SG before routes (routes give you the mental map of what the SGs are protecting), and cannot run the "no public anything" check before checking SGs (because it is what the SGs are supposed to enforce). Remember the 6 words: **VPC, subnets, routes, endpoints, SGs, no-public**.

### Diagram 47.3 — ECS runtime, target health and logs verification flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
R1["1. ECS cluster tf-aws-dev-cluster Container Insights enabled"]:::step
    R2["2. Eight services desired and running counts match approved values"]:::data
    R3["3. Tasks in private subnets with assign_public_ip false"]:::security
    R4["4. Target groups report healthy for /health/live"]:::verify
    R5["5. Service logs show JSON startup and no secrets"]:::data
    R6["6. Deployment circuit breaker and autoscaling policies present"]:::security
    R1 --> R2 --> R3 --> R4 --> R5 --> R6
```

**How to remember diagram 47.3:** this is the **runtime stack from inside out**: cluster → services → tasks → target health → logs → circuit breaker. Notice the color coding: box 3 is orange (security — the **most important**: no public IP on tasks), box 4 is purple (verify — this is where the green "we are open" light comes from), box 5 is green (data — logs are the evidence when something is wrong), box 6 is orange (security — circuit breaker is the safety net that catches bad deployments). **If only one box could be remembered, remember box 3:** tasks in private subnets with `assign_public_ip=false`. That is the single most important safety property of reference 46's runtime, and reference 47's job is to confirm it. If box 3 is FALSE (public IP allowed), you have a critical security finding.

### Diagram 47.4 — Edge JWT and rate-limit/429 verification flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
E1["1. Health route GET /health has authorization NONE"]:::data
    E2["2. Route ANY /api/{proxy+} requires JWT authorizer"]:::security
    E3["3. Missing or wrong token rejected before ECS"]:::warn
    E4["4. Valid Keycloak token reaches expected service path"]:::verify
    E5["5. Burst above stage throttle returns HTTP 429"]:::warn
    E6["6. Burst above WAF rate rule returns HTTP 429 JSON rate_limited"]:::warn
    E1 --> E2 --> E3 --> E4
    E2 --> E5 --> E6
```

**How to remember diagram 47.4:** this is the **edge flow with a fork**: the main line (E1→E2→E3→E4) is the "does auth work" flow; the branch (E2→E5→E6) is the "does throttling work" flow. Notice the label in E2 says `ANY /api/{proxy+}` — **this is the original pre-audit-correction label preserved verbatim in the diagram**. The doc's smoke commands (Turn 4) use `/v1/{proxy+}` because of the audit correction. If you are inspecting a **recent apply**, the actual route is `ANY /v1/{proxy+}`. The diagram's text was not updated by the audit correction, but the smoke commands were. Honest note: **the diagram is slightly stale relative to the smoke commands.** A learner should treat the smoke commands (Turn 4) as authoritative for the path. I have not changed the diagram because your rule says do not remove/narrow. If you want the diagram label updated, that is a **content** change, not a syntax fix — I will flag it and wait for your say-so.

**Second memory hook for E6:** the body text `{"error":"rate_limited",...}` is what the WAF custom response produces. The offline test in reference 46's `verify_runtime_contracts.py` proved this contract locally (a Python HTTP server returned 200 then 429 with that JSON). Reference 47's live burst test confirms it against the real WAF.

### Diagram 47.5 — Observability logs, metrics, alarms, SNS and dashboard flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
O1["1. Log groups /aws/ecs/tf-aws-dev/service contain JSON logs"]:::data
    O2["2. Logs Insights queries find startup errors correlationId traceId"]:::step
    O3["3. Metric filters per service emit Ecommerce/Logs errors"]:::data
    O4["4. Alarms exist 43 with ALB or 27 without ALB"]:::security
    O5["5. SNS runtime-alarms topic and confirmed email subscription"]:::security
    O6["6. Dashboard tf-aws-dev-runtime shows ECS ALB RDS DynamoDB panels"]:::verify
    O1 --> O2 --> O3 --> O4 --> O5 --> O6
```

**How to remember diagram 47.5:** this is the **sensors-to-screens** flow. Logs flow into Logs Insights (O1→O2); logs also flow into metric filters (O3) that produce custom metrics; those feed alarms (O4); alarms publish to SNS (O5); metrics are drawn on the dashboard (O6). The **numbers to memorise**: **8** log groups (one per service), **43** alarms with ALB, **27** alarms without ALB, **8** metric filters, **1** dashboard, **1** SNS topic. If any of these counts is off, something is missing. The two-state remark in O4 ("43 with ALB or 27 without") is the single most confusing thing to remember; the easiest way is: **43 - 27 = 16 = (8 ALB 5xx + 8 unhealthy hosts)**. The extra 16 alarms are the ALB ones.

### Diagram 47.6 — Cost, residual and teardown gate

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
C1["1. Stop smoke traffic and scale ECS to approved paused count"]:::step
    C2["2. Check Budgets alarms Cost Explorer expected vs actual"]:::data
    C3["3. Check residual ALB NAT EIP interface endpoints CloudFront API WAF"]:::warn
    C4["4. Check RDS snapshots S3 versions logs KMS secrets deletion windows"]:::warn
    C5["5. Record residual findings and billing lag caveat"]:::verify
    C6["6. Teardown only with reference 52 approval and destroy plan"]:::security
    C1 --> C2 --> C3 --> C4 --> C5 --> C6
```

**How to remember diagram 47.6:** this is the **"clean up after yourself"** flow. Box 1 says **stop smoke traffic and pause ECS**. Why pause? Because Fargate tasks charge per-second; leaving them running while you check the bill costs money. Boxes 3 and 4 are the **residual check** (warn-colored because they are the ones you most often forget to check). Box 6 is the **teardown gate** (red because it's the irreversible step, and it requires reference 52 approval — never run destroy from within reference 47's flow). The **mantra**: "**stop → check bill → check leftovers → check deletion windows → record → only then teardown**". That ordering is why C1 comes before C2 before C3 before C4 before C5 before C6.

### Diagram 47.7 — Operator Console/CLI/evidence sequence (no cloud call by this turn)

```mermaid
%%{init: {"theme":"base","themeVariables":{"actorBkg":"#E3F2FD","actorTextColor":"#0D47A1","actorBorder":"#1565C0","signalColor":"#37474F","signalTextColor":"#1B5E20","labelBoxBkgColor":"#FFF3E0","labelBoxBorderColor":"#E65100","labelTextColor":"#BF360C","noteBkgColor":"#E8F5E9","noteTextColor":"#1B5E20","noteBorderColor":"#2E7D32"}} }%%
sequenceDiagram
    autonumber
    participant Op as Operator
    participant Con as AWS Console
    participant Cli as AWS CLI read-only
    participant Ev as evidence-template
    Op->>Con: Sign in with approved SSO role and check account
    Op->>Cli: Run readonly-stack-checks.sh with expected account guard
    Cli-->>Op: Print redacted describe and list evidence
    Op->>Con: Click through VPC ECS ALB RDS DynamoDB S3 KMS edge observability
    Con-->>Op: Observe expected green and warning states
    Op->>Op: Run curl health JWT and approved 429 checks
    Op->>Ev: Record observed result PASS FAIL or N/A
    Note over Op,Ev: No cloud call is executed by reference 47 authoring turn
```

**How to remember diagram 47.7:** this is the **conversation between four actors**: Operator (you), Console (visual), CLI (text), evidence-template (the clipboard). Look at the arrows in order:
1. Operator → Console: sign in with SSO.
2. Operator → CLI: run `readonly-stack-checks.sh` (with account guard).
3. CLI → Operator: print the read-only evidence.
4. Operator → Console: click through the areas.
5. Console → Operator: observed states.
6. Operator → Operator: run curl smoke.
7. Operator → Evidence: record PASS/FAIL/N/A.
8. Note: no cloud call in this reference authoring turn.

**The most important line is the note at the bottom** — the honesty stamp. Everything above it describes what a **learner** will do after approval. The note reminds everyone that **this authoring turn** did not run any of it. A 5-year-old version: "the teacher wrote a script for the class play. The script is on paper. The play has not been performed yet."

**Memory hook for the two actors that never talk directly** — Console and CLI: notice there is **no arrow between `Con` and `Cli`**. The operator is the messenger between them. That is because the CLI does not read the Console's state directly; the operator reads both and cross-checks. If someone says "I compared Console and CLI", they mean "I read both and they agree". This is why evidence-template records **both** the Console path and the CLI command used.

---

**End of Turn 2 of 6.**

**Next turn (Turn 3 of 6) will continue with:**
- **Console click-through section 1 — Account, Terraform state, outputs** — the full text (Console click path, read-only CLI commands, Normal vs error) preserved verbatim + line-by-line explanation
- **Console click-through section 2 — VPC/subnets/route tables/SGs/NAT gateway/Elastic IP/VPC endpoints/flow logs** — same depth
- **Console click-through section 3 — ECR** — same depth
- **Console click-through section 4 — ECS cluster/services/tasks/logs** — same depth
- **Console click-through section 5 — ALB/target groups/target health/access logs** — same depth
- **Console click-through section 6 — RDS PostgreSQL/Aurora** — same depth (may spill to Turn 4 if length is high; I will say so explicitly rather than abbreviate)

No original line from reference 47 has been removed in Turns 1–2. The coverage checklist at the top of Turn 1 tracks every section and its turn. Files 1–5 will be delivered in Turns 5–6 with full line-by-line explanations.

# UPGRADED REFERENCE 47 — TURN 3 OF 6

Continuation from Turn 2 (baby-step rows 10–18, verification checklist, all seven Mermaid diagrams 47.1–47.7 with memory hooks). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`. No Mermaid diagrams appear in this turn, so no Mermaid parse risk here; the seven diagrams were already delivered verbatim in Turn 2.

---

## Console click-through and CLI reference by area

### Added explanation of what this section is (before section 1)

The "Console click-through and CLI reference by area" is the **deep reference** that the 18-step baby guide points to. The baby-step table gives you *what* to do; this section gives you the *how* — exact Console paths, exact CLI commands, and, for each area, a **Normal vs error** summary telling you what to do if you see the wrong thing. A 5-year-old version: "the baby steps are the instruction card; this section is the picture dictionary you open when you are stuck on a specific page."

The section is numbered **1 through 11** — one per area — and each area follows the same three-part shape:
1. **Console click path** — the human-navigable menus.
2. **Read-only CLI** — the copy-paste alternative for each check (some areas have more than one command; some just say "script section N" because the command lives in `readonly-stack-checks.sh`).
3. **Normal vs error** — the "here's what good looks like, here's what bad looks like" sentence.

The area order matches the baby-step order: **state → network → ECR → ECS → ALB → RDS → DynamoDB → S3 → KMS/Secrets → edge → observability**. This is the same order as the Mermaid diagram 47.1 (P2 through P8).

**Why each area has BOTH Console and CLI:** because a learner without Console access (or with only a terminal) can use the CLI, and a learner without CLI can use Console. The two paths are *equivalent* — the Console click and the CLI command hit the same AWS API under the hood. If they disagree, that is a bug worth investigating (usually a caching or permission difference). The evidence template's "Console path or CLI command used" column lets the learner record which they used.

**Why "Normal vs error" is a separate line per area rather than a big table:** because a learner reads the "Normal vs error" **right after** doing the check. If it were a single big table at the end, they would have to flip back and forth. The inline placement means the check and the interpretation are adjacent. Reference 47 also has a separate **Troubleshooting matrix** near the end of the doc (Turn 4 will cover that) — the matrix cross-references these inline "Normal vs error" lines by symptom.

---

### 1. Account, Terraform state and outputs

**Console click path:** AWS Console top-right account menu → verify account name/ID (approved) → Identity and Access Management / IAM Identity Center → Users → your user → AWS accounts → approved account → role; region selector top-right → approved region. **S3** → `ecommerce-bootstrap-tfstate-<account>` → Properties/Permissions; **KMS** → Customer managed keys → `alias/tf-aws-dev-platform`; **EC2/Terraform outputs** are local/terraform-state only (no Console page unless you read state via S3 object; do not browse/download raw state because it can contain sensitive values).

**Read-only CLI:**
```bash
export AWS_PROFILE=course-dev
export AWS_REGION=us-east-1
export EXPECTED_ACCOUNT_ID=REPLACE_WITH_12_DIGIT_APPROVED_ACCOUNT
aws sts get-caller-identity --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query '{Account:Account,Arn:Arn,UserId:UserId}' --output table
aws s3api get-bucket-versioning --bucket "ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}" --profile "$AWS_PROFILE" --region "$AWS_REGION"
aws s3api get-bucket-encryption --bucket "ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}" --profile "$AWS_PROFILE" --region "$AWS_REGION"
aws s3api get-public-access-block --bucket "ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}" --profile "$AWS_PROFILE" --region "$AWS_REGION"
aws kms describe-key --key-id alias/tf-aws-dev-platform --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'KeyMetadata.{Arn:Arn,Enabled:Enabled,KeyState:KeyState,DeletionDate:DeletionDate}' --output table
# Run from 05_INFRASTRUCTURE/terraform/environments/aws-dev with approved backend.hcl (read-only):
terraform output
# Optional read-only state listing (never paste raw state/secrets into evidence):
terraform state list | head -40
```
**Normal vs error:** assumed-role SSO ARN for approved account = normal; root ARN or personal account = STOP. State bucket versioning Enabled/SSE-KMS/public-blocked = normal; access denied may mean your SSO role lacks read permission (record as blocked, do not broaden permissions casually). Raw state may contain sensitive values — never paste.

#### Added explanation of Section 1 (line by line, then why)

**Console click path lines:**
- **"AWS Console top-right account menu → verify account name/ID (approved)"** — the account name and 12-digit account ID appear in the top-right dropdown in the AWS Console. The learner confirms this is the approved account (from reference 44's checklist), not a personal account. If the top-right shows a different account, **stop** — do not click through other menus.
- **"Identity and Access Management / IAM Identity Center → Users → your user → AWS accounts → approved account → role"** — this is the path to confirm the SSO role the learner is assuming. IAM Identity Center is the modern AWS SSO replacement for IAM users. The learner sees their assigned role (e.g., `AWSReservedSSO_CourseAdmin_<hash>`). Reason this matters: `aws sts get-caller-identity` in the CLI should return an ARN with `assumed-role/AWSReservedSSO_<role>/<user>`. If the ARN instead shows `user/...` or `root`, the learner is using the wrong credential type.
- **"region selector top-right → approved region"** — the region selector next to the account menu. The learner picks the approved region (e.g., `us-east-1`). Reason: resources are region-scoped. Inspecting the wrong region would show "nothing exists" and lead to false evidence.
- **"S3 → `ecommerce-bootstrap-tfstate-<account>` → Properties/Permissions"** — this is the Terraform state bucket from reference 45. The name includes the account ID (e.g., `ecommerce-bootstrap-tfstate-111122223333`) because S3 bucket names are global; including the account avoids collisions.
- **"KMS → Customer managed keys → `alias/tf-aws-dev-platform`"** — the KMS key that encrypts the state bucket and (optionally) other resources. The alias makes it human-findable; the underlying key ID is what matters.
- **"EC2/Terraform outputs are local/terraform-state only (no Console page unless you read state via S3 object; do not browse/download raw state because it can contain sensitive values)"** — the Terraform outputs live in the state file in S3 (and are readable via `terraform output` from the environment root). The Console does not have a "Terraform outputs" page. **Why "do not browse/download raw state":** the state file can contain plaintext values (e.g., the RDS-managed secret ARN, sometimes partial secret values). Downloading it and pasting it into evidence would leak sensitive data. The learner should use `terraform output` (which shows only outputs, not raw state) or record specific field names from the Console without pasting values.

**CLI commands lines:**
- **`export AWS_PROFILE=course-dev`** — the SSO profile to use. The profile name depends on your setup (`aws configure sso` creates a named profile). `course-dev` is the example in the docs.
- **`export AWS_REGION=us-east-1`** — the region.
- **`export EXPECTED_ACCOUNT_ID=REPLACE_WITH_12_DIGIT_APPROVED_ACCOUNT`** — the 12-digit account ID used by the guard in `readonly-stack-checks.sh`. **`REPLACE_WITH_...`** — placeholder; a learner MUST replace it. If left as-is, the guard compares `"REPLACE_WITH_..."` to the actual account ID and aborts with "account mismatch" (safe — no checks run).
- **`aws sts get-caller-identity --profile "$AWS_PROFILE" --region "$AWS_REGION" --query '{Account:Account,Arn:Arn,UserId:UserId}' --output table`** — the "who am I" query. The `--query` uses JMESPath to project three fields (`Account`, `Arn`, `UserId`) into a table. **Why this specific format:** it's compact and shows exactly the fields you need to verify. The `--output table` makes it readable.
- **`aws s3api get-bucket-versioning --bucket "ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}" --profile "$AWS_PROFILE" --region "$AWS_REGION"`** — checks if the state bucket has versioning enabled. Expected: `"Status": "Enabled"`. **Why this matters:** without versioning, an overwritten state file is lost forever.
- **`aws s3api get-bucket-encryption --bucket "ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}" ...`** — checks the default encryption. Expected: `SSEKMS` with a `KMSMasterKeyID` matching the platform key. **Why:** without encryption, the state file (which contains sensitive values) is plaintext-readable to anyone with S3 access.
- **`aws s3api get-public-access-block --bucket "ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}" ...`** — checks the four public-access-block settings. Expected: all four `true`. **Why:** without all four, an accidental bucket policy could make the state bucket public.
- **`aws kms describe-key --key-id alias/tf-aws-dev-platform ... --query 'KeyMetadata.{Arn:Arn,Enabled:Enabled,KeyState:KeyState,DeletionDate:DeletionDate}' --output table`** — checks the KMS key state. Expected: `Enabled: true`, `KeyState: Enabled`, `DeletionDate: null`. **Why:** if the key is disabled or pending deletion, downstream resources (S3, DynamoDB, RDS) will fail to decrypt at rest — a real outage.
- **`terraform output`** — read-only: prints the state file's outputs (VPC ID, subnet IDs, ALB ARN, etc.) to stdout. **Why read-only:** `terraform output` does not change state; it just reads. It is safe. **Why "from 05_INFRASTRUCTURE/terraform/environments/aws-dev with approved backend.hcl":** the environment root is where the state backend config lives; running from anywhere else would fail to find the backend. **Why "approved backend.hcl":** the `backend.hcl` file (not committed to Git) contains the state bucket name and region. Without it, `terraform init` would prompt for them.
- **`terraform state list | head -40`** — optional read-only list of resources in state. **Why "optional":** it can be very long (many resources). `head -40` truncates. **Why "never paste raw state/secrets into evidence":** `terraform state list` only shows resource addresses (e.g., `module.ecs_runtime.aws_ecs_service.service["catalog"]`), not secret values. But `terraform state show <resource>` would show sensitive values. The warning is about `state show`, not `state list`. Pasting the `state list` output (addresses) is safe; the warning is to prevent pasting `state show` output.

**"Normal vs error" lines:**
- **"assumed-role SSO ARN for approved account = normal; root ARN or personal account = STOP."** — The STS response for an SSO user looks like `arn:aws:sts::111122223333:assumed-role/AWSReservedSSO_CourseAdmin_<hash>/<user>@example.com`. If it shows `arn:aws:iam::111122223333:root`, the learner is logged in as the root user (catastrophically wrong — root has unrestricted access). If it shows a personal account, the learner is inspecting the wrong environment. **STOP** = do not proceed with any other command.
- **"State bucket versioning Enabled/SSE-KMS/public-blocked = normal; access denied may mean your SSO role lacks read permission (record as blocked, do not broaden permissions casually)."** — If `get-bucket-versioning` returns `AccessDenied`, the role lacks `s3:GetBucketVersioning`. This is a legitimate finding — record it in evidence, but **do not** fix it by adding permissions to the SSO role from within reference 47. Permission changes belong to reference 44 (account setup). **Why "do not broaden permissions casually":** least-privilege is a security property; adding permissions to unblock yourself defeats it.
- **"Raw state may contain sensitive values — never paste."** — The state file contains the RDS-managed secret ARN (not the secret value itself, which is in Secrets Manager), but also possibly Terraform expressions that were evaluated to sensitive values. Pasting raw state into an evidence doc would leak those. Use `terraform output` (which is curated by the Terraform config to only expose safe outputs) instead.

**Why this section is numbered "1." and placed first:** because every other section depends on it. If you are in the wrong account, every subsequent check is meaningless (looking at the wrong VPC, the wrong ECS cluster, the wrong ALB). The account guard + state bucket + KMS checks are the "are you in the right place" gate. A 5-year-old version: "before you walk into the school, check the sign at the door says the right school's name, and check the office door is locked."

---

### 2. VPC, subnets, route tables, security groups, NAT gateway, Elastic IP, VPC endpoints, flow logs

**Console click path:** **VPC → Your VPCs** → select `tf-aws-dev-vpc` → Details (CIDR, DNS hostnames/support enabled) → Resource map (visual topology). **VPC → Subnets** → verify 2 public + 2 private, AZs, auto-assign public IPv4 = No. **VPC → Route tables** → public route table has IGW default route, private route tables associated to private subnets, NAT route only if NAT approved. **VPC → Security groups** → open each SG → Inbound rules / Outbound rules:
- `tf-aws-dev-alb`: HTTPS 443 (and HTTP 80 if redirect enabled) from approved `alb_https_ingress_cidrs`.
- `tf-aws-dev-internal-alb`: HTTP 80 from VPC CIDR only; egress 8080 to ECS SG only.
- `tf-aws-dev-ecs-services`: 8080 from ALB SG and internal ALB SG only; egress 5432 to RDS SG + HTTPS 443 egress (for AWS APIs via NAT/interface endpoints).
- `tf-aws-dev-rds-postgres`: 5432 from ECS SG only; no public CIDR; no egress.
- `tf-aws-dev-vpc-endpoints`: HTTPS 443 from VPC CIDR only.
**VPC → Endpoints** → S3 + DynamoDB gateway endpoints attached to private route tables; optional interface endpoints only if approved. **VPC → NAT gateways / Elastic IPs** → count 0 by default; only approved paid egress. **VPC → Flow logs** → `/aws/vpc/tf-aws-dev/flow-logs` capture ALL if enabled.

**CLI (read-only):** script section 1, or individual commands:
```bash
aws ec2 describe-vpcs --filters 'Name=tag:Name,Values=tf-aws-dev-vpc' --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws ec2 describe-subnets --filters 'Name=tag:Name,Values=tf-aws-dev-*' --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'Subnets[].{Name:Tags[?Key==`Name`].Value|[0],Cidr:CidrBlock,AZ:AvailabilityZone,PublicIp:MapPublicIpOnLaunch}' --output table
aws ec2 describe-security-groups --filters 'Name=group-name,Values=tf-aws-dev-*' --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws ec2 describe-vpc-endpoints --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'VpcEndpoints[?starts_with(Tags[?Key==`Name`].Value|[0], `tf-aws-dev`)].{Name:Tags[?Key==`Name`].Value|[0],Type:VpcEndpointType,Service:ServiceName,State:State}' --output table
aws ec2 describe-nat-gateways --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws ec2 describe-addresses --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
```
**Normal vs error:** no NAT/EIP/interface endpoints while disabled = normal (cost guard); missing S3/DynamoDB gateway endpoints = error (free baseline); RDS SG with `0.0.0.0/0` on 5432 = security error; public subnet auto-assign IP true = error; ECS task public IP = error. NAT/EIP present only with approved NAT profile; interface endpoints count 6 only when approved.

#### Added explanation of Section 2 (line by line, then why)

**Console click path — VPC → Your VPCs:**
- **"select `tf-aws-dev-vpc` → Details (CIDR, DNS hostnames/support enabled) → Resource map (visual topology)"** — The VPC details page shows the CIDR (`10.20.0.0/16` by default), DNS support (`enabled`), DNS hostnames (`enabled`). **Why DNS is important:** Cloud Map private DNS (`ecom.internal`) requires DNS resolution in the VPC. If DNS hostnames are disabled, service discovery does not work. **Why "Resource map":** AWS shows a graphical diagram of the VPC's subnets, route tables, IGW, and attached resources. This is the closest thing to a "network diagram" in the Console; useful as a sanity check but not evidence by itself (screenshots are not accepted; observed field values are).

**Console click path — VPC → Subnets:**
- **"verify 2 public + 2 private, AZs, auto-assign public IPv4 = No"** — Reference 45 creates 2 public subnets (in 2 AZs) and 2 private subnets (in 2 AZs). The table column `Auto-assign public IPv4` shows `No` for both sets. **Why No even for public:** the subnet does not need to auto-assign public IPs; only explicitly placed resources (like a public ALB) get public IPs (via EIP or via ALB's own IP). Auto-assigning public IPs on every EC2 launch is a common "convenience" that becomes a security hole; reference 45 disables it.

**Console click path — VPC → Route tables:**
- **"public route table has IGW default route, private route tables associated to private subnets, NAT route only if NAT approved"** — Public route table has a route `0.0.0.0/0 → igw-xxxx`. Private route tables have a route `0.0.0.0/0 → nat-xxxx` only when `enable_nat_gateway=true`. **Why only if approved:** NAT gateway charges per hour (~$32/month for one) plus data processing. Reference 45 defaults it to false. If you see a NAT route in a private route table, but you did not approve NAT, that is a leftover cost item (investigate via section 13/cost).

**Console click path — VPC → Security groups (four bullets):**
- **"`tf-aws-dev-alb`: HTTPS 443 (and HTTP 80 if redirect enabled) from approved `alb_https_ingress_cidrs`"** — The public ALB SG. Inbound 443 from approved CIDRs (default `0.0.0.0/0` for lab). Inbound 80 only if `alb_http_redirect_enabled=true` — this is to receive the redirect trigger. **Why only from approved CIDRs:** in production this should be a corporate egress range, not `0.0.0.0/0`. The default is `0.0.0.0/0` in the lab for convenience; reference 46's tfvars example has a comment reminding to tighten.
- **"`tf-aws-dev-internal-alb`: HTTP 80 from VPC CIDR only; egress 8080 to ECS SG only"** — The internal ALB SG. Inbound 80 from VPC CIDR (`10.20.0.0/16` by default). **Why:** only callers inside the VPC (API Gateway VPC link, internal services) can reach the internal ALB. **Why egress 8080 to ECS SG only:** the internal ALB forwards traffic only to ECS tasks. If this egress rule is missing, the internal ALB cannot reach ECS (target health fails). If it points to a CIDR instead of a SG reference, it would allow egress to any host on 8080 — a looser rule than needed.
- **"`tf-aws-dev-ecs-services`: 8080 from ALB SG and internal ALB SG only; egress 5432 to RDS SG + HTTPS 443 egress"** — The ECS SG. Inbound 8080 from both ALB SGs (public and internal). **Why both:** if only public ALB is enabled, ECS needs to accept from public ALB only; if both are enabled, it needs to accept from both. The SG rules allow from both SGs regardless of whether the ALBs are enabled — because SGs themselves exist always (reference 45 creates them). Egress 5432 to RDS SG (Postgres) and HTTPS 443 to `0.0.0.0/0` (for AWS APIs via NAT/interface endpoints, or external services like Keycloak/Kafka). **Why HTTPS broad:** ECS tasks need to reach AWS APIs (ECR, CloudWatch Logs, Secrets Manager) and external endpoints; HTTPS is the standard secure outbound. Port 443 only; no other ports allowed outbound.
- **"`tf-aws-dev-rds-postgres`: 5432 from ECS SG only; no public CIDR; no egress"** — The RDS SG. Inbound 5432 from ECS SG reference only. **Why no public CIDR:** RDS accepts connections only from ECS tasks; the internet cannot reach the database. **Why no egress:** RDS does not initiate outbound connections (no need to allow any egress). **What goes wrong:** a `0.0.0.0/0` on 5432 in this SG is a **critical security finding**. That would expose the database to the internet.
- **"`tf-aws-dev-vpc-endpoints`: HTTPS 443 from VPC CIDR only"** — The VPC endpoint SG. Inbound 443 from VPC CIDR. **Why:** interface VPC endpoints are ENIs inside the VPC; they need to accept traffic from the VPC's CIDR. If this SG allows `0.0.0.0/0`, it would let internet traffic reach the endpoint ENIs (which is likely harmless because the endpoints are private, but the rule is still too broad).

**Console click path — VPC → Endpoints:**
- **"S3 + DynamoDB gateway endpoints attached to private route tables; optional interface endpoints only if approved"** — **Gateway endpoints** are free and always created by reference 45. They let private-subnet resources reach S3 and DynamoDB without NAT (which would cost money). **Interface endpoints** are paid (per-hour + per-data-processed) and are opt-in (`enable_interface_endpoints=true` in reference 45). If you see interface endpoints present but `enable_interface_endpoints=false`, that is a leftover cost item.

**Console click path — VPC → NAT gateways / Elastic IPs:**
- **"count 0 by default; only approved paid egress"** — NAT gateways and Elastic IPs are 0 by default. If you see any, they were enabled by the operator. **Why cost-sensitive:** NAT gateway charges per-hour + per-GB processed; Elastic IP charges per-hour when not attached to a running instance. Both are classic "surprise bill" items.

**Console click path — VPC → Flow logs:**
- **"`/aws/vpc/tf-aws-dev/flow-logs` capture ALL if enabled"** — VPC Flow Logs capture network traffic metadata (source IP, dest IP, port, accept/reject). Reference 45 creates this if `enable_flow_logs=true` (default true). **Why it matters:** flow logs are the audit trail for network-layer incidents. Without them, you cannot answer "what traffic hit the VPC at 3 AM?" The Log Group name follows the pattern `/aws/vpc/tf-aws-dev/flow-logs`. `capture ALL` means accept + reject traffic are logged (not just reject).

**CLI commands (6 commands) — line by line:**
- **`aws ec2 describe-vpcs --filters 'Name=tag:Name,Values=tf-aws-dev-vpc' ...`** — Finds the VPC by name tag. Returns one VPC if it exists. **The filter syntax** `Name=tag:Name,Values=tf-aws-dev-vpc` matches the tag `Name` with value `tf-aws-dev-vpc`. **`--output table`** for readability.
- **`aws ec2 describe-subnets --filters 'Name=tag:Name,Values=tf-aws-dev-*' ... --query 'Subnets[].{Name:Tags[?Key==\`Name\`].Value|[0],Cidr:CidrBlock,AZ:AvailabilityZone,PublicIp:MapPublicIpOnLaunch}'`** — Finds all subnets whose name tag starts with `tf-aws-dev-`. The `--query` extracts 4 fields: `Name` (from the tags), `Cidr`, `AZ`, `PublicIp`. **The `Tags[?Key==\`Name\`].Value|[0]` JMESPath trick:** the `Tags` array is a list of `{Key,Value}` objects; `[?Key==\`Name\`]` filters to just the Name tag; `.Value|[0]` takes the first (only) value. If the subnet has no Name tag, this returns null. **Why `PublicIp`:** confirms `MapPublicIpOnLaunch` is false.
- **`aws ec2 describe-security-groups --filters 'Name=group-name,Values=tf-aws-dev-*' ...`** — Finds all SGs whose group name starts with `tf-aws-dev-`. Returns the full SG definition including all ingress/egress rules. **Why full output:** because you need to inspect the specific rules per SG, and the query does not filter rules. A learner should visually inspect (or grep) for `0.0.0.0/0` on port 5432, `0.0.0.0/0` on 80/443 for the ALB SGs, etc.
- **`aws ec2 describe-vpc-endpoints ... --query 'VpcEndpoints[?starts_with(Tags[?Key==\`Name\`].Value|[0], \`tf-aws-dev\`)].{Name:Tags[?Key==\`Name\`].Value|[0],Type:VpcEndpointType,Service:ServiceName,State:State}'`** — Finds VPC endpoints whose Name tag starts with `tf-aws-dev`. **The `starts_with(...)` JMESPath function** filters to those endpoints. **`Type:VpcEndpointType`** distinguishes `Gateway` (S3, DynamoDB) from `Interface` (paid). **`Service:ServiceName`** shows the AWS service (e.g., `com.amazonaws.us-east-1.s3`). **`State:State`** should be `available`.
- **`aws ec2 describe-nat-gateways ...`** — Lists NAT gateways in the region. Expected: empty list. **Why check:** even a stopped or pending NAT gateway bills per-hour. If a NAT gateway exists but `enable_nat_gateway=false` in tfvars, this is leftover from a previous apply — investigate.
- **`aws ec2 describe-addresses ...`** — Lists Elastic IPs allocated to the account. Expected: empty or only those attached to running resources. **Why check:** an unattached Elastic IP bills per-hour.

**"Normal vs error" lines (5 clauses):**
- **"no NAT/EIP/interface endpoints while disabled = normal (cost guard)"** — The default state is zero of all three. This is the "cost guard is working" state.
- **"missing S3/DynamoDB gateway endpoints = error (free baseline)"** — These gateway endpoints are free and should always exist (created by reference 45 regardless of `enable_nat_gateway`). If they are missing, private-subnet resources cannot reach S3/DynamoDB without NAT, which either fails (no NAT) or costs money (NAT enabled). Either way, a finding.
- **"RDS SG with `0.0.0.0/0` on 5432 = security error"** — **The single most important network check.** If the RDS SG has an ingress rule with `0.0.0.0/0` on port 5432, the database is reachable from the internet (subject to the RDS instance's publicly_accessible flag and subnet placement — but even then, a public CIDR on the SG is a serious risk). Record as FAIL.
- **"public subnet auto-assign IP true = error"** — If `MapPublicIpOnLaunch` is `true` on a public subnet, every EC2 launch in that subnet gets a public IP. Reference 45 disables this. If it is true, it is a config drift from the expected Terraform state — investigate why.
- **"ECS task public IP = error"** — If any ECS task's ENI has a public IP (visible in Task → Configuration → Network → Public IP), the task is directly reachable from the internet. Reference 46 sets `assign_public_ip=false`; if you see a public IP, it is a **critical security finding**.
- **"NAT/EIP present only with approved NAT profile; interface endpoints count 6 only when approved"** — If you approved NAT, one NAT gateway (with `single_nat_gateway=true`) is expected. If you approved interface endpoints, six (the default set) are expected. Any deviation is a finding.

**Why this section is numbered "2." and comes right after section 1:** because the network is the boundary of everything. If the network is wrong, the ECS/ALB/RDS checks below will look odd for unrelated reasons. This section is the "is the topology what we promised" gate. A 5-year-old version: "before you check the shops, you check the fences and gates are where the blueprint says."

---

### 3. ECR repositories and images

**Console click path:** **Elastic Container Registry → Repositories** → `tf-aws-dev/catalog`, `order`, `inventory`, `payment`, `invoice`, `audit`, `notification`, `analytics`; each → Images → tag/digest/pushed date/scan findings; Details → Tag mutability `IMMUTABLE`, scan on push `Enabled`, encryption `KMS` with platform key.

**CLI (read-only):**
```bash
for svc in catalog order inventory payment invoice audit notification analytics; do
  aws ecr describe-repositories --repository-names "tf-aws-dev/$svc" --profile "$AWS_PROFILE" --region "$AWS_REGION" \
    --query 'repositories[].{Name:repositoryName,TagMutability:imageTagMutability,ScanOnPush:imageScanningConfiguration.scanOnPush}' --output table
  aws ecr describe-images --repository-name "tf-aws-dev/$svc" --profile "$AWS_PROFILE" --region "$AWS_REGION" \
    --query 'reverse(sort_by(imageDetails,&imagePushedAt))[:1].{Tags:imageTags,Digest:imageDigest,PushedAt:imagePushedAt}' --output table
done
```
**Normal vs error:** 8 repos and configured image tags/digests = normal; zero images or tag mismatch with Terraform `runtime_image_tags`/`runtime_image_overrides` = error (ECS ImagePullBackOff); mutable tags or scan disabled = security/runtime config error; scan findings `HIGH/CRITICAL` require review before release.

#### Added explanation of Section 3 (line by line, then why)

**Console click path lines:**
- **"Elastic Container Registry → Repositories"** — the ECR service in the Console. The repositories are named `tf-aws-dev/<service>` (e.g., `tf-aws-dev/catalog`). Reference 45 creates 8 repos — one per business service. BFF is not in the list (mentioned in reference 46's warnings as not in scope). **Why 8:** reference 45's service list has 8 services.
- **"each → Images → tag/digest/pushed date/scan findings"** — the Images tab of each repo shows the list of images. Each image has a tag (or `<none>` if untagged), a digest (`sha256:...`), pushed date, size, and any scan findings. **Why digest matters:** the digest is the content hash; two images with different tags may have the same digest (retagging). **Why scan findings matter:** a `HIGH` or `CRITICAL` finding indicates a known vulnerability in the image's dependencies. In a production release, this would block; in a lab, it warrants review and a note in evidence.
- **"Details → Tag mutability `IMMUTABLE`, scan on push `Enabled`, encryption `KMS` with platform key"** — the Details tab shows: `Tag mutability = IMMUTABLE` (you cannot overwrite an existing tag — reference 45 sets this); `Scan on push = Enabled` (AWS scans the image for vulnerabilities on push); `Encryption = KMS` (image layers are encrypted at rest using the platform KMS key). **Why immutable:** tag reuse means you cannot tell which code is running from the tag alone; immutability forces unique tags or digests. **Why scan on push:** the only way to know an image has a vulnerability before it reaches production.

**CLI commands (the loop):**
- **`for svc in catalog order inventory payment invoice audit notification analytics; do ... done`** — loops over the 8 services. **Why a loop:** the 8 repos follow the same naming pattern; the loop is shorter than 8 separate command blocks and reduces copy-paste errors.
- **`aws ecr describe-repositories --repository-names "tf-aws-dev/$svc" ... --query 'repositories[].{Name:repositoryName,TagMutability:imageTagMutability,ScanOnPush:imageScanningConfiguration.scanOnPush}' --output table`** — describes the repo. **`--repository-names`** (plural) accepts up to 100 names in one call; here only one, but the query returns `repositories[]` (a list). The query extracts `Name`, `TagMutability`, `ScanOnPush`. **`--output table`** — a readable table per service.
- **`aws ecr describe-images --repository-name "tf-aws-dev/$svc" ... --query 'reverse(sort_by(imageDetails,&imagePushedAt))[:1].{Tags:imageTags,Digest:imageDigest,PushedAt:imagePushedAt}' --output table`** — describes images and shows the **most recent** one. **The JMESPath expression:** `sort_by(imageDetails, &imagePushedAt)` sorts the images by push date ascending; `reverse(...)` flips to descending; `[:1]` takes the first (most recent) one. **Why "most recent":** you want to see the image a new task would pull if the tag is `latest` — but for immutable repos, you want to see **any** image's digest to confirm it was pushed. The query focuses on the most recent as a quick sanity check.
- **`--query '...{Tags:imageTags,Digest:imageDigest,PushedAt:imagePushedAt}'`** — extracts 3 fields: `Tags` (list of tag strings; may be empty if untagged), `Digest` (`sha256:...`), `PushedAt` (ISO-8601 timestamp). **Why 3 fields:** tag (human reference), digest (content hash), pushed date (when it was uploaded). **What "no images" looks like:** the `--query` returns an empty array, which prints as `None` or an empty table.

**"Normal vs error" lines:**
- **"8 repos and configured image tags/digests = normal"** — all 8 repos exist with at least one image, and the tag/digest matches what reference 46's `runtime_image_tags` or `runtime_image_overrides` specifies. **Why "configured":** the Terraform config in reference 46 specifies which tag each service pulls. If the repo has a `v1` image but the task definition expects `v2`, the ECS task will pull `v2` and fail (or pull a stale `v2` from a different push). Matching is essential.
- **"zero images or tag mismatch with Terraform `runtime_image_tags`/`runtime_image_overrides` = error (ECS ImagePullBackOff)"** — If a repo is empty, or if the Terraform config expects a tag that does not exist in the repo, the ECS task cannot pull the image. **The specific error in ECS:** `ImagePullBackOff` or `CannotPullContainerError`. **What to do:** record FAIL, do not mark runtime healthy. Fix by pushing the missing image tag/digest (reference 46 step 6) and re-verifying.
- **"mutable tags or scan disabled = security/runtime config error"** — If `TagMutability` is `MUTABLE` (it should be `IMMUTABLE`), the repo allows tag reuse. This breaks the "prove which code is running" property. If `ScanOnPush` is `Disabled`, vulnerabilities are not detected. **What to do:** record as FAIL (security/config); a re-apply of reference 45 would reset the mutability to `IMMUTABLE`. (Immutability cannot be toggled back after images exist without deleting them; this is a known drift risk.)
- **"scan findings `HIGH/CRITICAL` require review before release"** — If ECR's vulnerability scan reports `HIGH` or `CRITICAL` findings for an image, that image has known vulnerable dependencies. **Why "before release":** a vulnerable image is not a runtime failure (ECS will still pull it), but it is a security concern. In a production release, HIGH/CRITICAL findings typically block deployment. In a lab, they should be recorded and reviewed; a fix is a newer base image or dependency update.

**Why this section is numbered "3." and comes after the network:** because ECR is the next "does the runtime have what it needs" gate after the network. ECS tasks pull from ECR; if ECR has no image, ECS fails regardless of everything else. This is why the baby-step step 6 comes before step 7 (ECS). A 5-year-old version: "before you check the workers in the shops, you check the toy boxes have arrived in the locked warehouses."

---

### 4. ECS cluster, services, tasks and logs

**Console click path:** **ECS → Clusters → `tf-aws-dev-cluster`** → Cluster configuration (Container Insights enabled) → Services tab (8 services) → select each → Configuration/Deployments/Events/Tags; check desired/running/pending, task definition revision, deployment circuit breaker. Tasks tab → select task → Configuration → Network (private subnet, ECS SG, public IP **Disabled**), Containers → log link. **CloudWatch → Log groups → `/aws/ecs/tf-aws-dev/<service>`** → latest stream; **Logs Insights** query example:
```sql
fields @timestamp, @message
| filter @message like /ERROR|Exception|Started|Tomcat|Netty|health/
| sort @timestamp desc
| limit 50
```
**CLI (read-only):**
```bash
aws ecs describe-clusters --clusters tf-aws-dev-cluster --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws ecs describe-services --cluster tf-aws-dev-cluster --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --services catalog order inventory payment invoice audit notification analytics \
  --query 'services[].{Name:serviceName,Status:status,Desired:desiredCount,Running:runningCount,Pending:pendingCount,TaskDef:taskDefinition}' --output table
aws ecs list-tasks --cluster tf-aws-dev-cluster --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
# Replace with the actual task ARN from list-tasks:
# aws ecs describe-tasks --cluster tf-aws-dev-cluster --tasks <task-arn> --profile "$AWS_PROFILE" --region "$AWS_REGION" \
#   --query 'tasks[].{LastStatus:lastStatus,Health:healthStatus,Subnet:attachments[?type==`ElasticNetworkInterface`].details[?name==`subnetId`].value|[0][0],PublicIp:attachments[?type==`ElasticNetworkInterface`].details[?name==`publicIpv4Address`].value|[0][0]}' --output json
aws logs describe-log-streams --log-group-name /aws/ecs/tf-aws-dev/catalog --order-by LastEventTime --descending --max-items 3 --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
```
**Normal vs error:** desired=running with 1/1 per service and Container Insights enabled = normal; `ImagePullBackOff`/`CannotPullContainerError` = image/ECR/egress/IAM issue; task stops with DB connection/SQL error = RDS database bootstrap/secret/network issue; repeated restart/health check failure = app startup/config issue (Kafka/OAuth/DB/secret); task public IP not empty = security error; logs containing passwords/tokens = security issue (redact and investigate); `PENDING` long time = capacity/egress/image pull; missing log stream = task not starting or logging permission/egress issue.

#### Added explanation of Section 4 (line by line, then why)

**Console click path — ECS → Clusters → `tf-aws-dev-cluster`:**
- **"Cluster configuration (Container Insights enabled)"** — The cluster overview shows whether Container Insights is enabled. Reference 46 sets `container_insights = true` by default. **Why:** Container Insights gives you per-service CPU, memory, and network metrics; without it, you cannot alarm on ECS utilization (the alarms in reference 46 would show `INSUFFICIENT_DATA`).
- **"Services tab (8 services)"** — Lists the 8 services (`catalog`, `order`, `inventory`, `payment`, `invoice`, `audit`, `notification`, `analytics`). If fewer than 8, some services are missing from the apply — a finding.
- **"select each → Configuration/Deployments/Events/Tags; check desired/running/pending, task definition revision, deployment circuit breaker"** — For each service, the Configuration tab shows:
  - **Desired count** — what Terraform (or autoscaling) wants.
  - **Running count** — what is currently running.
  - **Pending count** — tasks that are being placed (transient) or stuck (finding).
  - **Task definition revision** — which revision (`tf-aws-dev-catalog:5` etc.) the service is running. The revision number is incremented on each `aws ecs update-service --task-definition ...`. A jump without a corresponding apply is unexpected drift.
  - **Deployment circuit breaker** — should show "Rollback enabled". **Why:** if a deployment fails to become healthy, ECS rolls back to the previous task definition automatically. Without rollback, a bad deployment leaves the service broken until manual intervention.
  - **Events** — recent ECS service events (e.g., `"has started 1 tasks: task ..."`, `"was unable to place a task because no container instance met all of its requirements"`). **Why read Events:** they are the fastest way to find why a task is failing (`ImagePullBackOff`, no subnet IPs, IAM issue).
  - **Tags** — the service tags (including `Name`). Reference 46 propagates tags; cost attribution uses them.

**Console click path — Tasks tab:**
- **"select task → Configuration → Network (private subnet, ECS SG, public IP **Disabled**)"** — The task's Network section shows:
  - **Subnet IDs** — should be private subnets (`tf-aws-dev-private-1`, `tf-aws-dev-private-2`). If public subnet, **security finding**.
  - **Security group** — `tf-aws-dev-ecs-services`. If a different SG, investigate.
  - **Public IP** — `Disabled`. **The single most important ECS safety property.** If `Enabled`, the task is directly reachable from the internet. Reference 46 sets `assign_public_ip=false` on the service; if you see `Enabled` here, something is wrong with the apply or the service config.

**Console click path — CloudWatch → Log groups → `/aws/ecs/tf-aws-dev/<service>`:**
- **"latest stream"** — The most recent log stream in the log group. Each task creates its own stream (with prefix `catalog` etc. and a task-specific suffix). The latest stream shows the current task's logs.
- **"Logs Insights query example: `fields @timestamp, @message | filter @message like /ERROR|Exception|Started|Tomcat|Netty|health/ | sort @timestamp desc | limit 50`"** — A Logs Insights query that surfaces:
  - `ERROR` — error lines (any service).
  - `Exception` — Java exceptions.
  - `Started` — Spring Boot `Started Application in N seconds`.
  - `Tomcat` — `Tomcat started on port 8080`.
  - `Netty` — Reactor Netty startup (for reactive services).
  - `health` — health check lines.
  - Sorted by timestamp descending (newest first), limited to 50 lines.
  **Why this specific pattern:** it catches both the "did it start" INFO lines and the "did it error" ERROR lines in one query. Run it for each service (or across all log groups via Logs Insights multi-log-group search).

**CLI commands — line by line:**
- **`aws ecs describe-clusters --clusters tf-aws-dev-cluster ... --output table`** — describes the cluster (status, settings including Container Insights). Expected: `status: ACTIVE`, `settings: [{name: "containerInsights", value: "enabled"}]`.
- **`aws ecs describe-services --cluster tf-aws-dev-cluster --services catalog order ... --query 'services[].{Name:serviceName,Status:status,Desired:desiredCount,Running:runningCount,Pending:pendingCount,TaskDef:taskDefinition}' --output table`** — describes all 8 services in one call. **Why one call:** the `--services` flag accepts up to 10 names; 8 fits in one call (faster and more atomic than 8 separate calls). **The query** extracts 6 fields per service: `Name`, `Status` (`ACTIVE`/`DRAINING`/`INACTIVE`), `Desired`, `Running`, `Pending`, `TaskDef` (ARN). **`--output table`** — readable table with one row per service.
- **`aws ecs list-tasks --cluster tf-aws-dev-cluster ... --output table`** — lists all task ARNs in the cluster. **Why "list":** `describe-tasks` requires specific task ARNs. The pattern is: `list-tasks` to get ARNs, then `describe-tasks` per ARN. **Why the commented-out describe-tasks example:** because you need to replace `<task-arn>` with an actual ARN from `list-tasks`. The doc comments the command so it does not run as-is (with a literal `<task-arn>` placeholder, it would fail with a "task not found" error).
- **`aws ecs describe-tasks ... --query 'tasks[].{LastStatus:lastStatus,Health:healthStatus,Subnet:attachments[?type==\`ElasticNetworkInterface\`].details[?name==\`subnetId\`].value|[0][0],PublicIp:attachments[?type==\`ElasticNetworkInterface\`].details[?name==\`publicIpv4Address\`].value|[0][0]}' --output json`** — describes the specific task. **The nested JMESPath:**
  - `attachments[?type==\`ElasticNetworkInterface\`]` — filters the attachments to the ENI (the task can have multiple attachments: ENI, volumes, etc.).
  - `.details[?name==\`subnetId\`].value|[0][0]` — extracts the `subnetId` value from the ENI's details. **Why `|[0][0]`:** the filter returns an array of `{name, value}` objects; `[0]` gets the first object; `[0]` on the value array gets the first value. This is verbose JMESPath for "the first matching value".
  - Same for `publicIpv4Address` — confirms the task's public IP (should be `null` or empty).
  - `LastStatus` — `RUNNING` expected.
  - `Health` — `UNKNOWN` (for Fargate, health is via the target group's health check, not ECS's; so `UNKNOWN` is normal for Fargate tasks).
  **Why `--output json` rather than `table`:** the nested structure (arrays of objects) does not render well in a table; JSON is more readable for the task detail view.
- **`aws logs describe-log-streams --log-group-name /aws/ecs/tf-aws-dev/catalog --order-by LastEventTime --descending --max-items 3 ... --output table`** — lists the 3 most recent log streams in the catalog service's log group. **`--order-by LastEventTime --descending`** sorts by most recent event; `--max-items 3` limits to 3. **Why 3:** enough to see the current task's stream plus the previous 2 (in case the task recently restarted). **What "no streams" looks like:** empty result. If the log group exists but has no streams, the task either never started or cannot write logs (egress/IAM issue).

**"Normal vs error" lines:**
- **"desired=running with 1/1 per service and Container Insights enabled = normal"** — Each service has `Desired == Running` (e.g., 1/1) and cluster has Container Insights `enabled`.
- **"`ImagePullBackOff`/`CannotPullContainerError` = image/ECR/egress/IAM issue"** — The task cannot pull its image. Causes: image tag not in ECR (section 3), no egress to ECR (NAT/interface endpoint missing), or execution role lacks `ecr:GetAuthorizationToken`/`ecr:BatchGetImage`. **Fix reference:** reference 46 (push image or enable egress or fix IAM).
- **"task stops with DB connection/SQL error = RDS database bootstrap/secret/network issue"** — The task starts but fails to connect to RDS or Flyway fails. Causes: missing per-service databases (section 6 — RDS Query Editor check), wrong secret (Secrets Manager value wrong), wrong network (RDS SG missing ECS SG ingress, or ECS SG missing RDS egress). **Fix reference:** reference 46 (run `bootstrap-service-databases.sql`, fix secret, fix SG via re-apply).
- **"repeated restart/health check failure = app startup/config issue (Kafka/OAuth/DB/secret)"** — The task starts, fails a health check, ECS restarts it, and the pattern repeats. Causes: Kafka unreachable (no egress, wrong bootstrap servers), OAuth issuer unreachable (no egress, wrong URL), DB connection refused, secret missing. **Fix reference:** reference 46 (fix the missing prerequisite via approved re-apply).
- **"task public IP not empty = security error"** — If `publicIpv4Address` is set on any task, **critical FAIL**. Investigate the service's `network_configuration.assign_public_ip` — it should be `false`.
- **"logs containing passwords/tokens = security issue (redact and investigate)"** — If a log line contains a password, token, or secret value, **critical FAIL**. **What to do:** redact the line in evidence (do not paste the token), then investigate why the application logged a secret (probably a debug log left on, or a startup exception that includes the credential). **Fix reference:** application code change (not reference 47).
- **"`PENDING` long time = capacity/egress/image pull"** — If `Pending` is non-zero for more than a few minutes, the task cannot be placed or started. Common causes: image pull slow/failing, subnet IPs exhausted, ECS capacity unavailable (Fargate quota), network issue. Check service Events and task Stopped Reason.
- **"missing log stream = task not starting or logging permission/egress issue"** — If the log group exists but has no streams for a running task, the task cannot write logs. Causes: IAM execution role lacks `logs:CreateLogStream`/`logs:PutLogEvents`, or no egress to CloudWatch Logs (private subnet without NAT/interface endpoint). **Why this matters:** without logs, you are blind to application errors.

**Why this section is numbered "4." and comes after ECR:** because ECS is the first place the images are actually used. If ECR is good but ECS tasks are unhealthy, the problem is in ECS placement/config/app startup. This is the "shops are open, workers at their posts" check. A 5-year-old version: "you count the shops are open, the workers are in the right rooms (private subnets), and they are writing their diary in normal language (logs with no secrets)."

---

### 5. ALB, target groups, target health and access logs

**Console click path:** **EC2 → Load balancers** → `tf-aws-dev-internal` → Details (Scheme internal, VPC, subnets private, SG `tf-aws-dev-internal-alb`, HTTP2 enabled, drop invalid headers true), Listeners (HTTP 80), Rules (`/health` fixed 200; `/v1/products*` ... `/v1/analytics*` forward to matching target groups); optional `tf-aws-dev-public` (Scheme internet-facing, HTTPS 443 TLS13 policy, HTTP 80 redirect 301, ACM cert approved). **EC2 → Target groups** → `tf-aws-dev-<service>` → Details (Protocol HTTP, port 8080, target type ip, health check path `/health/live`, interval 15, timeout 5, healthy 2, unhealthy 3) → Targets tab (healthy targets with private IP:8080; reason `Target.ResponseCodeMismatch` or `Target.Timeout` = error). **Targets → Health status** must be `healthy`. **S3 → `tf-aws-dev-alb-logs-<account>/alb-logs/AWSLogs/<account>/...`** → objects appear only after traffic; verify bucket versioning/SSE-KMS/public-access-block/TLS-only policy.

**CLI (read-only):**
```bash
aws elbv2 describe-load-balancers --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query "LoadBalancers[?starts_with(LoadBalancerName, 'tf-aws-dev')].{Name:LoadBalancerName,Scheme:Scheme,DNS:DNSName,State:State.Code}" --output table
aws elbv2 describe-target-groups --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query "TargetGroups[?starts_with(TargetGroupName, 'tf-aws-dev')].{Name:TargetGroupName,Port:Port,HealthPath:HealthCheckPath}" --output table
for tg in $(aws elbv2 describe-target-groups --profile "$AWS_PROFILE" --region "$AWS_REGION" --query "TargetGroups[?starts_with(TargetGroupName, 'tf-aws-dev')].TargetGroupArn" --output text); do
  aws elbv2 describe-target-health --target-group-arn "$tg" --profile "$AWS_PROFILE" --region "$AWS_REGION" \
    --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table
done
```
**Normal vs error:** internal ALB scheme is `internal`; 8 target groups (plus health rule) and targets healthy = normal; `unused`/`draining` during deployment = temporary; `unhealthy` with `Target.Timeout`/`Target.ResponseCodeMismatch` = app not ready/security group/port/path mismatch; public ALB present when not approved = security/cost error; HTTPS listener missing TLS13 policy or ACM cert = error; no access log objects with zero traffic = normal; missing bucket/policy = error.

#### Added explanation of Section 5 (line by line, then why)

**Console click path — EC2 → Load balancers → `tf-aws-dev-internal`:**
- **"Details (Scheme internal, VPC, subnets private, SG `tf-aws-dev-internal-alb`, HTTP2 enabled, drop invalid headers true)"** — The Details tab shows:
  - **Scheme: `internal`** — this is the most important field. `internal` means the ALB has private IPs only; the internet cannot reach it. If it shows `internet-facing`, the internal ALB was misconfigured (or you are looking at the public ALB by mistake).
  - **VPC** — `tf-aws-dev-vpc`.
  - **Availability zones / subnets** — should be the private subnets (`tf-aws-dev-private-1`, `tf-aws-dev-private-2`).
  - **Security groups** — `tf-aws-dev-internal-alb`. If a different SG, investigate.
  - **HTTP2 enabled** — `Enabled` (for performance).
  - **Drop invalid headers** — `Enabled` (prevents HTTP header smuggling attacks; reference 46 sets `drop_invalid_header_fields = true`).
- **"Listeners (HTTP 80)"** — The internal ALB has one listener on port 80. **Why HTTP not HTTPS on internal ALB:** the internal ALB is only reachable inside the VPC (via VPC link or internal services); the traffic is not crossing the internet, so TLS is not strictly required. (Some setups would still use TLS internally, but reference 46 uses HTTP internally.)
- **"Rules (`/health` fixed 200; `/v1/products*` ... `/v1/analytics*` forward to matching target groups)"** — The listener rules:
  - **Priority 5: `/health`** — fixed response 200, JSON body `{"status":"ok","surface":"internal-alb"}`. **Why a fixed response:** `/health` here is a diagnostic for the ALB itself, not a real service health check. The fixed 200 means "the ALB is up and the rule is wired". It does not prove any ECS service is up.
  - **Priorities 10–17: `/v1/products*`, `/v1/orders*`, `/v1/inventory*`, `/v1/payments*`, `/v1/invoices*`, `/v1/audit/records*`, `/v1/notifications*`, `/v1/analytics*`** — each forwards to the matching target group. **The audit correction is critical here:** the original rules used `/api/<service>/*`, but ALB does not rewrite paths, and services listen on `/v1/...`. So the rules must be `/v1/...` (real controller paths). If you see `/api/...`, the apply predates the audit correction.
- **"optional `tf-aws-dev-public` (Scheme internet-facing, HTTPS 443 TLS13 policy, HTTP 80 redirect 301, ACM cert approved)"** — Only present if `enable_public_alb=true`. Details:
  - **Scheme: `internet-facing`** — the ALB has public IPs, reachable from the internet (subject to SG rules).
  - **HTTPS 443 listener** — TLS policy `ELBSecurityPolicy-TLS13-1-2-2021-06` (TLS 1.3 + TLS 1.2 only), ACM certificate ARN from the same region.
  - **HTTP 80 listener** — default action 301 redirect to HTTPS. **Why 301:** permanent redirect; browsers will use HTTPS directly next time.
  - **ACM cert** — the cert must be `ISSUED` (not `PENDING_VALIDATION`, not `EXPIRED`).

**Console click path — EC2 → Target groups:**
- **"`tf-aws-dev-<service>` → Details (Protocol HTTP, port 8080, target type ip, health check path `/health/live`, interval 15, timeout 5, healthy 2, unhealthy 3)"** — The target group config:
  - **Protocol HTTP, port 8080** — the ALB forwards HTTP to ECS on port 8080. **Why HTTP internally:** the ALB terminates any public TLS; internal traffic is on the private network, protected by the SG rules.
  - **Target type `ip`** — required for Fargate. ECS tasks register their private IPs directly with the target group. (The alternative is `instance`, which is for EC2.)
  - **Health check path `/health/live`** — the ALB health check hits this path on each target. **Why `/health/live`:** Spring Boot Actuator's liveness check. A 200 means the process is up.
  - **Interval 15s, timeout 5s, healthy threshold 2, unhealthy threshold 3** — the ALB probes every 15s, considers a target healthy after 2 consecutive 200s, and unhealthy after 3 consecutive failures. **Why these numbers:** 15s is a reasonable balance between responsiveness and load; 5s timeout is generous for a health endpoint; 2/3 thresholds avoid flapping on a single slow response.
- **"Targets tab (healthy targets with private IP:8080; reason `Target.ResponseCodeMismatch` or `Target.Timeout` = error)"** — The Targets tab lists each registered target with its state (`healthy`, `unhealthy`, `unused`, `draining`, `initial`, `draining`). For healthy targets, it shows the target IP:8080. **The `Reason` field** explains why an unhealthy target is unhealthy:
  - `Target.ResponseCodeMismatch` — health check returned a non-200 (e.g., 500, 404). The app is running but the health path returns the wrong status.
  - `Target.Timeout` — the health check timed out (app is stuck, or SG blocks).
  - `Target.NotRegistered` — target not registered (should not happen if the ECS service registered it).
  - `Target.InvalidState` — target in a state that cannot be health checked (e.g., draining).
  - `Target.HealthCheckDisabled` — health check disabled (should not happen).
  - `Elb.RegistrationInProgress` — initial registration (transient).
- **"Targets → Health status must be `healthy`"** — The green `healthy` status is the goal. If any target is `unhealthy`/`draining`/`unused`, record it. A single `unhealthy` during a rolling deployment is transient; a persistent `unhealthy` is a FAIL.

**Console click path — S3 → `tf-aws-dev-alb-logs-<account>/alb-logs/AWSLogs/<account>/...`:**
- **"objects appear only after traffic; verify bucket versioning/SSE-KMS/public-access-block/TLS-only policy"** — ALB access logs are written to S3 by the ELB service. **Why "only after traffic":** S3 objects appear after the ALB has received and logged requests. A fresh deployment with zero traffic has an empty prefix. **The bucket properties** (versioning, SSE-KMS encryption, public-access-block, TLS-only policy) should match the standard for all S3 buckets in reference 45 (same hardening). **Why verify:** the log bucket holds request-level forensic data (source IP, path, status). It must be private and encrypted.

**CLI commands — line by line:**
- **`aws elbv2 describe-load-balancers ... --query "LoadBalancers[?starts_with(LoadBalancerName, 'tf-aws-dev')].{Name:LoadBalancerName,Scheme:Scheme,DNS:DNSName,State:State.Code}" --output table`** — Finds all ALBs whose name starts with `tf-aws-dev`. **Why `starts_with`:** ALB names have a length limit (32 chars), so `tf-aws-dev-internal` is the name; a prefix filter catches all. **`Scheme`** shows `internal` or `internet-facing` — the most important field. **`DNS`** shows the DNS name (e.g., `internal-tf-aws-dev-internal-1234567890.us-east-1.elb.amazonaws.com`). **`State.Code`** shows `active` (normal) or `provisioning` (transient) or `failed` (investigate).
- **`aws elbv2 describe-target-groups ... --query "TargetGroups[?starts_with(TargetGroupName, 'tf-aws-dev')].{Name:TargetGroupName,Port:Port,HealthPath:HealthCheckPath}" --output table`** — Finds all target groups whose name starts with `tf-aws-dev` (8 of them). **Why "plus health rule":** the health check path `/health` is a listener rule on the ALB, not a target group. So the target group list is 8; the rule list has 8 service rules + 1 health rule (9 rules total on each listener). **`HealthPath`** — `/health/live` for all 8.
- **`for tg in $(aws elbv2 describe-target-groups ... --query "TargetGroups[?starts_with(TargetGroupName, 'tf-aws-dev')].TargetGroupArn" --output text); do ... done`** — Loops over the 8 target group ARNs. **`--output text`** returns the ARNs as a space-separated string; `$(...)` captures it; `for tg in ...` splits by whitespace. Each iteration describes target health for one target group.
- **`aws elbv2 describe-target-health --target-group-arn "$tg" ... --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason}' --output table`** — Describes the targets in the group. **The query extracts 4 fields:**
  - `Target:Target.Id` — the target's IP (e.g., `10.20.20.15`).
  - `Port:Target.Port` — the port (8080).
  - `State:TargetHealth.State` — `healthy`, `unhealthy`, `unused`, `draining`, `initial`, `draining`.
  - `Reason:TargetHealth.Reason` — the reason code (e.g., `Target.ResponseCodeMismatch`, `Target.Timeout`).
  **`--output table`** — readable table per target group. A learner should read the `State` column: all should be `healthy`.

**"Normal vs error" lines:**
- **"internal ALB scheme is `internal`; 8 target groups (plus health rule) and targets healthy = normal"** — The internal ALB has scheme `internal`; the 8 target groups exist; each has 1 healthy target (or more if scaled).
- **"`unused`/`draining` during deployment = temporary"** — During a rolling deployment (a new task definition is being rolled out), old targets become `draining` (ALB drains connections) and new targets are `initial` then `healthy`. This is transient — wait a few minutes.
- **"`unhealthy` with `Target.Timeout`/`Target.ResponseCodeMismatch` = app not ready/security group/port/path mismatch"** — Persistent `unhealthy` means:
  - `Target.Timeout` — the app is not responding. Causes: app not started, wrong port, SG blocks the ALB.
  - `Target.ResponseCodeMismatch` — the app responded, but the health check path returns wrong status. Causes: wrong health path (e.g., the app's `/health/live` returns 503 because a dependency is down), or the app does not have a `/health/live` endpoint.
- **"public ALB present when not approved = security/cost error"** — If `enable_public_alb=false` in reference 46 but you see a `tf-aws-dev-public` ALB, this is a leftover from a previous apply or an unexpected creation — investigate.
- **"HTTPS listener missing TLS13 policy or ACM cert = error"** — On the public ALB HTTPS listener, the TLS policy should be `ELBSecurityPolicy-TLS13-1-2-2021-06` (or the value of `public_tls_policy`). If a different policy (e.g., `ELBSecurityPolicy-2016-08` which allows TLS 1.0), security finding. If the listener has no ACM cert ARN, the listener would fail to serve traffic (AWS requires a cert on HTTPS listeners).
- **"no access log objects with zero traffic = normal; missing bucket/policy = error"** — An empty `alb-logs` bucket with no traffic is normal (nothing has hit the ALB yet). A missing bucket (when `enable_alb_access_logs=true` and any ALB is enabled) is an error — the ALB has `access_logs` block referencing this bucket; without it, logs would fail to deliver (or the ALB would refuse to write). Missing TLS-only policy on the bucket is a security error.

**Why this section is numbered "5." and comes after ECS:** because ALB is where "traffic reaches the right service" is proven. If ECS tasks are healthy but target health is `unhealthy`, the ALB is calling them wrong (wrong port, wrong path, wrong SG). This is the "reception desk forwards to the right shop" check. A 5-year-old version: "the reception desk knows the right shop name, the shop's open sign is green, and the desk writes every visitor into the security log."

---

### 6. RDS PostgreSQL / Aurora view

**Console click path:** **RDS → Databases** → `tf-aws-dev-postgres` (or Aurora cluster if a future approved profile created one; reference 45/46 default is single RDS PostgreSQL) → Connectivity & security (Endpoint, port 5432, VPC, subnet group `tf-aws-dev-rds-subnets`, SG `tf-aws-dev-rds-postgres`, Publicly accessible **No**, Master user secret link to Secrets Manager ARN); Configuration (Engine PostgreSQL, engine version approved, instance class, storage encrypted, KMS key, Multi-AZ, backup retention, deletion protection, auto minor upgrade); Monitoring/Maintenance & backups; Tags. **RDS → Query Editor** (if enabled in approved region/engine) → connect with database `postgres` or `ecommerce` and RDS-managed secret → run read-only `SELECT datname FROM pg_database ORDER BY datname;`. If Query Editor is unavailable, use the approved VPC-internal psql route from reference 46; never make RDS public.

**CLI (read-only):**
```bash
aws rds describe-db-instances --db-instance-identifier tf-aws-dev-postgres --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'DBInstances[].{Id:DBInstanceIdentifier,Engine:Engine,Version:EngineVersion,Status:DBInstanceStatus,Public:PubliclyAccessible,Encrypted:StorageEncrypted,KmsKey:KmsKeyId,MultiAZ:MultiAZ,BackupDays:BackupRetentionPeriod,Endpoint:Endpoint.Address,Port:Endpoint.Port,MasterSecretArn:MasterUserSecret.SecretArn}' --output table
# Aurora check (empty/N/A unless an approved Aurora profile exists):
aws rds describe-db-clusters --profile "$AWS_PROFILE" --region "$AWS_REGION" --query 'DBClusters[].{Id:DBClusterIdentifier,Engine:Engine,Status:Status}' --output table
```
**Normal vs error:** `Available`, `PubliclyAccessible=false`, `StorageEncrypted=true`, KMS key platform key, backups as approved = normal; `PubliclyAccessible=true` = security error; `StorageEncrypted=false` = error; status `Creating/Modifying/Backing-up` = temporary; `Failed/Incompatible-network` = investigate; missing 7 service databases = FAIL (run reference 46 manual SQL bootstrap through approved path); secret ARN missing = RDS managed secret issue.

#### Added explanation of Section 6 (line by line, then why)

**Console click path — RDS → Databases → `tf-aws-dev-postgres`:**
- **"Connectivity & security (Endpoint, port 5432, VPC, subnet group `tf-aws-dev-rds-subnets`, SG `tf-aws-dev-rds-postgres`, Publicly accessible **No**, Master user secret link to Secrets Manager ARN)"** — The Connectivity & security tab shows:
  - **Endpoint** — the RDS hostname (e.g., `tf-aws-dev-postgres.abc123.us-east-1.rds.amazonaws.com`). The ECS task definitions reference this endpoint (via `rds_endpoint` in reference 46's variables).
  - **Port 5432** — the PostgreSQL port.
  - **VPC** — `tf-aws-dev-vpc`.
  - **Subnet group** — `tf-aws-dev-rds-subnets` (the private subnets).
  - **Security group** — `tf-aws-dev-rds-postgres` (the RDS SG, which accepts only from ECS SG on 5432).
  - **Publicly accessible: No** — **the single most important field.** If it shows `Yes`, **critical security FAIL**. A public RDS instance is reachable from the internet (subject to the SG, but even then it is a serious risk).
  - **Master user secret link** — a link to the Secrets Manager secret ARN that holds the master password (name begins `rds!db-...`). **Why not show the password:** RDS auto-generates the password and stores it in Secrets Manager. The Console does not display the password; you must retrieve it from Secrets Manager (which reference 47 forbids for evidence).
- **"Configuration (Engine PostgreSQL, engine version approved, instance class, storage encrypted, KMS key, Multi-AZ, backup retention, deletion protection, auto minor upgrade)"** — The Configuration tab shows:
  - **Engine PostgreSQL** — the engine type.
  - **Engine version** — e.g., `16.4`. Must match the approved version.
  - **Instance class** — e.g., `db.t4g.micro` (reference 46 default).
  - **Storage encrypted** — **`Yes`** is the safe default. If `No`, security FAIL.
  - **KMS key** — the platform KMS key (reference 45's key). If a different key, investigate.
  - **Multi-AZ** — reference 46 default is `false`; production should be `true`. Match approval.
  - **Backup retention** — e.g., 1 day (reference 46 default) or higher.
  - **Deletion protection** — reference 46 default is `false` (for clean teardown); production should be `true`.
  - **Auto minor upgrade** — whether RDS automatically upgrades the minor engine version during maintenance windows. For a lab, usually `false` (so upgrades are controlled); production may prefer `true`.
- **"Monitoring/Maintenance & backups; Tags"** — Monitoring shows CloudWatch metrics (CPU, connections, storage); Maintenance & backups shows the next maintenance window and backup window; Tags shows the resource tags. **Why check tags:** the `Name`, `expiry`, `owner` tags matter for cost attribution and teardown tracking.
- **"RDS → Query Editor (if enabled in approved region/engine) → connect with database `postgres` or `ecommerce` and RDS-managed secret → run read-only `SELECT datname FROM pg_database ORDER BY datname;`"** — RDS Query Editor is a browser-based SQL tool. It requires:
  - The RDS instance to be in a supported engine version (PostgreSQL 16+ supports it).
  - The caller's IAM role to have the right permissions.
  - The database to be reachable from the Query Editor's network (which is AWS's internal network — the query editor connects via IAM auth, not a public network).
  - **The exact query:** `SELECT datname FROM pg_database ORDER BY datname;` — lists all databases. Expected to show:
    - `postgres` (maintenance DB, always present).
    - `ecommerce` (initial `rds_db_name` from reference 45, created at RDS creation).
    - `orders`, `inventory`, `payments`, `invoices`, `audit`, `notifications`, `analytics` (7 service DBs, created by reference 46's `bootstrap-service-databases.sql`).
  - **What "missing service DBs" looks like:** the query returns only `postgres` and `ecommerce` — the 7 service DBs are missing. **Why this is a FAIL:** the ECS tasks' `DB_URL` points to these DBs; Flyway/JDBC fails with `FATAL: database "..." does not exist`. **Fix reference:** reference 46 step 5 (run `bootstrap-service-databases.sql` via approved VPC-internal psql).
- **"If Query Editor is unavailable, use the approved VPC-internal psql route from reference 46; never make RDS public."** — If Query Editor does not work (engine/region/permissions), the alternative is an approved psql session from inside the VPC (e.g., from a bastion or via ECS Exec to a task — but ECS Exec is a mutation-adjacent action requiring approval). **"Never make RDS public"** — do not toggle `PubliclyAccessible` to `true` to use Query Editor. That would be a **critical security regression** to save 5 minutes of inconvenience.

**CLI commands — line by line:**
- **`aws rds describe-db-instances --db-instance-identifier tf-aws-dev-postgres ... --query 'DBInstances[].{Id:...,Engine:...,Version:...,Status:...,Public:PubliclyAccessible,Encrypted:StorageEncrypted,KmsKey:KmsKeyId,MultiAZ:MultiAZ,BackupDays:BackupRetentionPeriod,Endpoint:Endpoint.Address,Port:Endpoint.Port,MasterSecretArn:MasterUserSecret.SecretArn}' --output table`** — Describes the RDS instance. **The 12 fields** extract the important properties:
  - `Id`, `Engine`, `Version`, `Status` — identity and health.
  - `Public` (from `PubliclyAccessible`) — must be `false`.
  - `Encrypted` (from `StorageEncrypted`) — must be `true`.
  - `KmsKey` — the KMS key ARN.
  - `MultiAZ` — `true`/`false` per approval.
  - `BackupDays` — backup retention days.
  - `Endpoint` — the RDS hostname.
  - `Port` — `5432`.
  - `MasterSecretArn` — the ARN of the RDS-managed secret in Secrets Manager.
  **`--output table`** — readable.
- **`aws rds describe-db-clusters ... --query 'DBClusters[].{Id:DBClusterIdentifier,Engine:Engine,Status:Status}' --output table`** — Describes Aurora clusters (if any). **Why commented as "Aurora check":** reference 45/46 default is a single RDS instance; Aurora is a future option. If the query returns empty, no Aurora exists — record N/A. **Why include the command anyway:** for future references that may switch to Aurora, the command is already there.

**"Normal vs error" lines:**
- **"`Available`, `PubliclyAccessible=false`, `StorageEncrypted=true`, KMS key platform key, backups as approved = normal"** — All the safe defaults.
- **"`PubliclyAccessible=true` = security error"** — The DB is reachable from the internet. **Critical FAIL.** Fix is reference 46 apply (set `publicly_accessible = false` — but note that RDS in a private subnet cannot be public even if `PubliclyAccessible=true`; still, the flag should be false).
- **"`StorageEncrypted=false` = error"** — Data at rest is not encrypted. **Security FAIL.**
- **"status `Creating/Modifying/Backing-up` = temporary"** — Transient states during provisioning or maintenance. Wait and re-check. `Modifying` during a Terraform apply is normal.
- **"`Failed/Incompatible-network` = investigate"** — Real problems. `Failed` means the instance creation failed (check Events). `Incompatible-network` means the subnet group/SG configuration prevents creation (e.g., no subnet IPs, SG rule conflict).
- **"missing 7 service databases = FAIL (run reference 46 manual SQL bootstrap through approved path)"** — The 7 service DBs (`orders`, `inventory`, `payments`, `invoices`, `audit`, `notifications`, `analytics`) must exist. If not, the ECS tasks' `DB_URL` will fail. **Fix reference:** reference 46 step 5.
- **"secret ARN missing = RDS managed secret issue"** — If `MasterSecretArn` is empty or null, RDS did not create the managed secret. This happens if `manage_master_user_password` was not set to `true` (reference 45 sets it to true). Without the secret, ECS tasks cannot inject `DB_USERNAME`/`DB_PASSWORD`. **Fix:** re-apply reference 45/46 with `manage_master_user_password = true`.

**Why this section is numbered "6." and comes after ALB:** because RDS is the most consequential data store. If RDS is public, encrypted-off, or missing service DBs, ECS tasks cannot start properly or the data is at risk. This is the "inventory room is locked and stocked" check. A 5-year-old version: "the record room door is locked from the outside, the shelves are inside, and the right folders are on the shelves."

---

**End of Turn 3 of 6.**

**Next turn (Turn 4 of 6) will continue with:**
- **Console click-through section 7 — DynamoDB catalog table** — full original text + line-by-line explanation
- **Console click-through section 8 — S3 buckets** — full original text + line-by-line explanation
- **Console click-through section 9 — KMS, Secrets Manager, SSM** — full original text + line-by-line explanation
- **Console click-through section 10 — API Gateway/VPC link/JWT/WAF/CloudFront/ACM/Route53** — full original text + line-by-line explanation
- **Console click-through section 11 — CloudWatch Logs Insights/metrics/alarms/dashboard/SNS/X-Ray** — full original text + line-by-line explanation
- **External prerequisites table (14 rows)** — preserved verbatim with per-row explanation
- **Path-prefix contract (audit-corrected `/v1/...` paths)** — preserved verbatim with explanation
- **Keycloak token template** — preserved verbatim with line-by-line explanation
- **Smoke HTTP section A, B, C** — preserved verbatim with line-by-line explanation (may spill to Turn 5; I will say so explicitly rather than abbreviate)

No original line from reference 47 has been removed in Turns 1–3. The coverage checklist at the top of Turn 1 tracks every section and its turn. Files 1–5 (README.md, evidence-template.md, readonly-stack-checks.sh, validate_console_bundle.py, SERVICE_REFERENCE_MAP.md) will be delivered in Turns 5–6 with full line-by-line explanations.
# UPGRADED REFERENCE 47 — TURN 4 OF 6

Continuation from Turn 3 (sections 1–6 delivered). No original line is removed; explanations are added after original blocks. No outer markdown wrapper — copy this directly into your `.md`. No Mermaid diagrams appear in this turn, so no Mermaid parse risk; the seven diagrams were delivered verbatim in Turn 2.

**Scope note:** this turn covers sections 7–11, the external prerequisites table, the path-prefix contract, the Keycloak token template, and the smoke HTTP section A. **Smoke HTTP sections B and C, the troubleshooting matrix, and the evidence/cost/teardown gate will be delivered in Turn 5** if this turn's output reaches its limit — I will say so explicitly at the end rather than abbreviating.

---

### 7. DynamoDB catalog table

**Console click path:** **DynamoDB → Tables → `tf-aws-dev-catalog`** → Overview (Table status Active, Partition key PK string, Sort key SK string, Table class Standard, Capacity mode On-demand, Stream details Enabled/New and old images); Indexes tab (GSI1: partition GSI1PK, sort GSI1SK, projection ALL); Backups tab (Point-in-time recovery Enabled, earliest restore date); Additional settings (Encryption KMS platform key, deletion protection as approved); Monitor tab for consumed capacity/throttles.

**CLI (read-only):**
```bash
aws dynamodb describe-table --table-name tf-aws-dev-catalog --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'Table.{Name:TableName,Status:TableStatus,Billing:BillingModeSummary.BillingMode,Keys:KeySchema,GSI:GlobalSecondaryIndexes[].{Name:IndexName,Keys:KeySchema,Projection:Projection.ProjectionType},StreamEnabled:StreamSpecification.StreamEnabled,StreamView:StreamSpecification.StreamViewType,SSE:SSEDescription.Status}' --output json
aws dynamodb describe-continuous-backups --table-name tf-aws-dev-catalog --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.{Status:PointInTimeRecoveryStatus,Earliest:PointInTimeRecoveryAvailableTime}' --output table
```
**Normal vs error:** Active + PK/SK + GSI1 + PITR Enabled + stream Enabled `NEW_AND_OLD_IMAGES` + KMS = normal; status Creating/Updating = temporary; stream disabled or GSI missing = error (catalog queries/outbox assumptions broken); request throttles on on-demand may indicate hot partition or quota issue (reference 60).

#### Added explanation of Section 7 (line by line, then why)

**Console click path — DynamoDB → Tables → `tf-aws-dev-catalog`:**
- **"Overview (Table status Active, Partition key PK string, Sort key SK string, Table class Standard, Capacity mode On-demand, Stream details Enabled/New and old images)"** — the Overview tab shows:
  - **Table status Active** — the table is ready. If `Creating`/`Updating`, wait (transient). If `Deleting`, something is wrong (someone issued a delete; investigate).
  - **Partition key PK (string), Sort key SK (string)** — the composite primary key. `PK` is the partition (hash) key; `SK` is the sort (range) key. **Why composite:** the catalog's main access pattern is "list items by category" (`PK = CATEGORY#<cat>`, `SK = PRODUCT#<id>`). A composite key enables efficient range queries within a partition. If PK/SK are missing (only one key), the schema does not match what the catalog service code expects — the service would fail to query.
  - **Table class Standard** — the default DynamoDB table class. `Standard` is the right choice for a lab. (There is also `Standard-Infrequent Access`, which is cheaper for rarely-read data — not used here.)
  - **Capacity mode On-demand** — `PAY_PER_REQUEST`. **Why on-demand:** no capacity planning; scales automatically with traffic; costs per-request. Provisioned capacity would require setting RCU/WCU and would throttle if under-provisioned. For a lab, on-demand is simpler and safer.
  - **Stream details Enabled, New and old images** — the DynamoDB Stream is turned on, and the stream records both the previous and the new item on each change (`NEW_AND_OLD_IMAGES`). **Why `NEW_AND_OLD_IMAGES` (not `NEW_IMAGE` only):** outbox/CDC consumers need to detect what changed (old value vs new value). Without the old image, you cannot tell what was removed in an update. This is a design assumption baked into reference 46's runtime; the catalog's stream is used for future CDC.
- **"Indexes tab (GSI1: partition GSI1PK, sort GSI1SK, projection ALL)"** — the global secondary index `GSI1`:
  - **Partition key `GSI1PK`, sort key `GSI1SK`** — the secondary key pair. Names like `GSI1PK`/`GSI1SK` are DynamoDB's convention for GSI keys (the actual values are derived from the primary attributes in the application code).
  - **Projection ALL** — every attribute of the primary item is projected into the index. **Why ALL:** the catalog queries via GSI1 need all attributes (e.g., product name, price, stock) without a second `GetItem` call. Projection `KEYS_ONLY` or `INCLUDE` would require a fetch-back, doubling latency.
  - **Why GSI1 matters:** the catalog service's secondary access patterns (e.g., "list products by category" or "list products by status") depend on this index. Missing GSI1 = those queries fail with `ValidationException: The table does not have the specified index: GSI1`.
- **"Backups tab (Point-in-time recovery Enabled, earliest restore date)"** — PITR lets you restore the table to any second in the last 35 days. **Why:** protects against accidental `DeleteItem`, application bug that corrupts data, or a bad migration. PITR is a small continuous-backup cost. **Why check the earliest restore date:** a fresh table has a recent earliest date (e.g., today); an older table has a date up to 35 days ago. Either is normal.
- **"Additional settings (Encryption KMS platform key, deletion protection as approved)"** — Encryption at rest with the platform KMS key (reference 45's key). Deletion protection matches approval (default false in lab for clean teardown; production should be true).
- **"Monitor tab for consumed capacity/throttles"** — read-only metrics for the table. On on-demand tables, a burst of traffic causes throttles if the request rate exceeds the account-level quota — these would appear here. **Why check:** throttles are the "capacity exhausted" signal; on-demand should not throttle except under extreme load.

**CLI commands — line by line:**
- **`aws dynamodb describe-table --table-name tf-aws-dev-catalog ... --query 'Table.{Name:TableName,Status:TableStatus,Billing:BillingModeSummary.BillingMode,Keys:KeySchema,GSI:GlobalSecondaryIndexes[].{Name:IndexName,Keys:KeySchema,Projection:Projection.ProjectionType},StreamEnabled:StreamSpecification.StreamEnabled,StreamView:StreamSpecification.StreamViewType,SSE:SSEDescription.Status}' --output json`** — describes the table. **The query extracts 8 groups of fields:**
  - `Name`, `Status`, `Billing` — identity, state, billing mode.
  - `Keys` — the full `KeySchema` (list of `{AttributeName, KeyType}` objects). Shows both PK and SK with their types.
  - `GSI` — list of secondary indexes with their `IndexName`, `KeySchema`, and `ProjectionType`. If GSI1 is present, it appears in this list.
  - `StreamEnabled`, `StreamView` — the stream flag and view type (`NEW_AND_OLD_IMAGES` expected).
  - `SSE:SSEDescription.Status` — KMS status (`ENABLED`/`DISABLED`).
  **Why `--output json`:** the nested structure (arrays of objects for Keys and GSI) does not render well in `--output table` (long lists get truncated or wrap weirdly). JSON is easier to read for nested data.
- **`aws dynamodb describe-continuous-backups --table-name tf-aws-dev-catalog ... --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.{Status:PointInTimeRecoveryStatus,Earliest:PointInTimeRecoveryAvailableTime}' --output table`** — checks PITR status. **The query extracts 2 fields:** `Status` (should be `ENABLED`) and `Earliest` (the earliest restore point). **Why separate command:** PITR status is not part of `describe-table` — it is a separate API (`describe-continuous-backups`). The doc runs both.

**"Normal vs error" lines:**
- **"Active + PK/SK + GSI1 + PITR Enabled + stream Enabled `NEW_AND_OLD_IMAGES` + KMS = normal"** — the six-property checklist for a healthy catalog table.
- **"status Creating/Updating = temporary"** — during a Terraform apply or an AWS-internal update, the status changes. Wait a few minutes and re-check.
- **"stream disabled or GSI missing = error (catalog queries/outbox assumptions broken)"** — if `StreamEnabled=false` or `GSI1` is not in the index list, the catalog service will either fail (missing GSI on a query) or silently lose events (no stream). **Fix reference:** reference 46 apply would recreate the table with the correct config (but if the table already exists with a different schema, the apply would need an import + schema fix, or a destroy+recreate for the lab).
- **"request throttles on on-demand may indicate hot partition or quota issue (reference 60)"** — on-demand tables throttle only if you exceed the account quota (e.g., 40,000 RCU/WCU per table) or if a single partition gets too hot (DynamoDB partitions are keyed by PK; all items with the same PK compete for the partition's throughput). **Why reference 60:** load testing and SLO proof are reference 60's job — not reference 47's.

**Why this section is numbered "7." and comes after RDS:** because RDS is the primary relational store, and DynamoDB is the secondary key-value store. Both need to be checked before ECS tasks are expected to be healthy. The catalog service depends on DynamoDB; a missing GSI or stream would cause catalog requests to fail (5xx) or outbox events to be lost. A 5-year-old version: "the catalog shelf has the right labels, there's a helper shelf (GSI) for finding things quickly, and the shelf writes a record whenever a book is added or removed."

---

### 8. S3 buckets

**Console click path:** **S3 → Buckets** → `tf-aws-dev-invoice-documents-<account>`, `tf-aws-dev-audit-archive-<account>`, `tf-aws-dev-flink-checkpoints-<account>`, `tf-aws-dev-alb-logs-<account>` → Properties (Bucket Versioning Enabled, Default encryption SSE-KMS with platform key + bucket key, Block Public Access all ON, Static website hosting Disabled), Permissions (Block public access ON; Bucket policy only TLS deny + ALB log delivery for logs bucket; no wildcard public Principal; Object Ownership Bucket owner enforced), Management (Lifecycle rule expiry + abort incomplete multipart), Tags. Do not open/download sensitive objects; list object count only if needed and approved.

**CLI (read-only):**
```bash
for bucket in "tf-aws-dev-invoice-documents-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-audit-archive-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-flink-checkpoints-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-alb-logs-${EXPECTED_ACCOUNT_ID}"; do
  echo "--- $bucket ---"
  aws s3api head-bucket --bucket "$bucket" --profile "$AWS_PROFILE" --region "$AWS_REGION" && echo "exists"
  aws s3api get-bucket-versioning --bucket "$bucket" --profile "$AWS_PROFILE" --region "$AWS_REGION"
  aws s3api get-bucket-encryption --bucket "$bucket" --profile "$AWS_PROFILE" --region "$AWS_REGION"
  aws s3api get-public-access-block --bucket "$bucket" --profile "$AWS_PROFILE" --region "$AWS_REGION"
done
```
**Normal vs error:** all four buckets if ALB enabled (three base buckets always) exist/private/encrypted/versioned/lifecycle = normal; `alb-logs` bucket absent when no ALB = normal (ingress module creates it only when ALB enabled); lifecycle missing/PublicAccessBlock false/encryption AES256 instead of KMS = error; 403/access denied may mean SSO permission gap (record blocked, do not change policy to investigate).

#### Added explanation of Section 8 (line by line, then why)

**Console click path — S3 → Buckets → the four named buckets:**
- **`tf-aws-dev-invoice-documents-<account>`** — the invoice document bucket (PDF invoices, receipts). Named with the account ID suffix because S3 bucket names are globally unique. Reference 45's `buckets` variable creates it.
- **`tf-aws-dev-audit-archive-<account>`** — the audit archive bucket. Stores audit log archives. Same naming pattern.
- **`tf-aws-dev-flink-checkpoints-<account>`** — the Flink checkpoints bucket. Reserved for future Flink streaming job state. Same naming pattern.
- **`tf-aws-dev-alb-logs-<account>`** — the ALB access logs bucket. **Only created by reference 46's ingress module when at least one ALB is enabled** (the `aws_s3_bucket.alb_logs` resource has `count = local.access_logs_enabled ? 1 : 0` where `access_logs_enabled = var.enable_alb_access_logs && any_alb_enabled`). If you have no ALB, this bucket does not exist — record N/A.

**Properties tab (per bucket):**
- **"Bucket Versioning Enabled"** — every object version is retained. Reason: protects against accidental overwrite/delete; useful for audit (e.g., invoice documents should not be overwritable without a version history). If versioning is `Suspended`, that is a drift from reference 45's config.
- **"Default encryption SSE-KMS with platform key + bucket key"** — objects are encrypted at rest with the platform KMS key. The "bucket key" is the S3 Bucket Key feature (reduces KMS API calls by caching the data key at the bucket level). Both settings are set by reference 45. If encryption is `AES256` (S3-managed) instead of `aws:kms`, that is a drift — the platform key is the expected value.
- **"Block Public Access all ON"** — the four block-public settings are all enabled. Reference 45 sets `block_public_acls=true`, `block_public_policy=true`, `ignore_public_acls=true`, `restrict_public_buckets=true`. If any is `false`, security finding.
- **"Static website hosting Disabled"** — none of these buckets serves a website. Static website hosting is disabled. If enabled, that is unexpected — investigate (someone manually enabled it, or a misconfigured apply).

**Permissions tab (per bucket):**
- **"Block public access ON"** — same four settings as Properties; the Permissions tab shows the account-level or bucket-level block state.
- **"Bucket policy only TLS deny + ALB log delivery for logs bucket; no wildcard public Principal"** — the bucket policy contains:
  - `DenyInsecureTransport` (denies any request where `aws:SecureTransport` is `false` — HTTPS only).
  - For `alb-logs` specifically, `AllowAlbAccessLogDelivery` (allows the ELB log delivery service principal to `s3:PutObject` under the log prefix, with the `aws:SourceAccount` condition).
  - **No wildcard public Principal** — there should be no statement like `Principal: "*"` with `Effect: Allow`. If one exists, security finding.
  - **Why the ALB log delivery is only on the logs bucket:** it is the only bucket that receives logs from an AWS service. The other three buckets are application-owned and should not accept external writes.
- **"Object Ownership Bucket owner enforced"** — ACLs are disabled entirely. Reference 45 sets `BucketOwnerEnforced`. This removes a class of misconfiguration (ACL grants).

**Management tab (per bucket):**
- **"Lifecycle rule expiry + abort incomplete multipart"** — the lifecycle rule expires objects after N days and aborts incomplete multipart uploads after 7 days. The expiration days vary per bucket: `invoice-documents` = 90, `audit-archive` = 365, `flink-checkpoints` = 30, `alb-logs` = 30 (default from `access_logs_retention_days`). **Why per-bucket:** different data has different retention needs. Invoices must be kept longer than checkpoints. Without lifecycle, buckets grow forever and cost money.

**Tags tab:** the reference 45 tags (env, owner, purpose, expiry, iac-owner, data-class, cost-center). Used for cost attribution and teardown tracking.

**"Do not open/download sensitive objects; list object count only if needed and approved."** — S3 objects may contain sensitive invoice PDFs or audit data. Opening an object in the Console downloads it to your browser (not visible to AWS, but visible to anyone watching your screen or browser history). Listing object counts is a `ListObjects` call (safe metadata); downloading is a `GetObject` call (potentially sensitive). The warning says: even if you list, never paste object content into evidence.

**CLI commands — line by line:**
- **`for bucket in "tf-aws-dev-invoice-documents-${EXPECTED_ACCOUNT_ID}" ...; do ... done`** — loops over the four bucket names. Note the **account ID is interpolated** (`${EXPECTED_ACCOUNT_ID}`), so the bucket names are exact for this account.
- **`echo "--- $bucket ---"`** — prints a separator so the output is readable.
- **`aws s3api head-bucket --bucket "$bucket" ... && echo "exists"`** — `head-bucket` is a HEAD request to the bucket. If the bucket exists, it returns 200 and prints nothing; if it does not exist, it returns 404. The `&& echo "exists"` prints "exists" on 200. **Why `head-bucket` first:** a non-existent bucket would make the subsequent `get-bucket-*` calls fail with 404 — checking existence first avoids a cascade of errors.
- **`aws s3api get-bucket-versioning --bucket "$bucket" ...`** — checks versioning status (`Status: Enabled` expected). **Why `s3api` not `s3`:** `s3api` exposes low-level bucket API; `s3` is the higher-level file-like API. The settings we need (`get-bucket-versioning`, `get-bucket-encryption`, `get-public-access-block`) are `s3api`-only.
- **`aws s3api get-bucket-encryption ...`** — checks the default encryption (SSE-KMS with the platform key). **What "no encryption" looks like:** the response is `ServerSideEncryptionConfigurationNotFoundError` — the bucket has no default encryption set. That is a finding (reference 45 sets SSE-KMS explicitly).
- **`aws s3api get-public-access-block ...`** — checks the four public-access-block settings. **What a partial block looks like:** the response has four booleans; one or more `false` means the block is incomplete. All four should be `true`.

**"Normal vs error" lines:**
- **"all four buckets if ALB enabled (three base buckets always) exist/private/encrypted/versioned/lifecycle = normal"** — the healthy state: all four buckets exist (or the three base buckets if no ALB), all have versioning/encryption/public-block/lifecycle.
- **"`alb-logs` bucket absent when no ALB = normal (ingress module creates it only when ALB enabled)"** — if `enable_internal_alb=false` and `enable_public_alb=false`, `alb_logs` has `count=0`, so the bucket does not exist. This is expected.
- **"lifecycle missing/PublicAccessBlock false/encryption AES256 instead of KMS = error"** — each is a drift from reference 45's config. **Fix reference:** reference 45 re-apply. (In practice, a lifecycle rule missing might be a Terraform state drift; a PublicAccessBlock false might be a manual Console change — investigate.)
- **"403/access denied may mean SSO permission gap (record blocked, do not change policy to investigate)"** — if `head-bucket` returns `AccessDenied` (403) instead of 404, the SSO role lacks `s3:ListBucket`/`s3:GetBucket*` permissions. **Why record as "blocked" not as "FAIL":** the bucket might be fine; you just cannot read it with this role. A permission gap is a reference 44 finding, not a reference 47 finding. Do not add permissions to the SSO role from reference 47.

**Why this section is numbered "8." and comes after DynamoDB:** S3 is the third data store. The invoice, audit, and (future) Flink services depend on these buckets. The ALB log bucket is for forensics. Checking them confirms data is private, encrypted, versioned, and lifecycle-managed. A 5-year-old version: "the filing cabinet is locked, the drawer has a version of every paper, old papers are cleared after a while, and no stranger can open the drawer."

---

### 9. KMS, Secrets Manager and SSM

**Console click path:** **KMS → Customer managed keys** → `alias/tf-aws-dev-platform` → Key policy (account root + logs/S3/DynamoDB service statements), Key rotation Enabled, Aliases; **Secrets Manager → Secrets** → `tf-aws-dev/payment-webhook-secret`, `tf-aws-dev/notification-receipt-secret`, RDS-managed secret (name begins `rds!db-...` referenced from RDS console) → Overview: ARN, KMS key, rotation status, deletion protection/recovery window; **never** click Retrieve secret value during evidence collection. **Systems Manager → Parameter Store** → N/A unless you created approved non-secret parameters (none required by default Terraform).

**CLI (read-only):**
```bash
aws kms describe-key --key-id alias/tf-aws-dev-platform --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws kms get-key-rotation-status --key-id alias/tf-aws-dev-platform --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws secretsmanager describe-secret --secret-id tf-aws-dev/payment-webhook-secret --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query '{Name:Name,ARN:ARN,KmsKeyId:KmsKeyId,RotationEnabled:RotationEnabled,DeletedDate:DeletedDate}' --output table
aws secretsmanager describe-secret --secret-id tf-aws-dev/notification-receipt-secret --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query '{Name:Name,ARN:ARN,KmsKeyId:KmsKeyId,RotationEnabled:RotationEnabled,DeletedDate:DeletedDate}' --output table
```
**Normal vs error:** KMS Enabled + rotation true; secret containers exist with platform KMS key and no DeletedDate = normal; rotation false for placeholder secret = expected unless you configured rotation (note it); accidental deletion scheduled = warning; any command printing secret value = STOP and redact.

#### Added explanation of Section 9 (line by line, then why)

**Console click path — KMS:**
- **"KMS → Customer managed keys → `alias/tf-aws-dev-platform`"** — the platform KMS key created by reference 45. The alias is the human-readable name; the underlying key ID is what resources reference. **Why "customer managed":** AWS-managed keys (like `aws/s3`, `aws/rds`) are free but you cannot rotate them or control the policy. Customer-managed keys cost $1/month per key but give full control.
- **"Key policy (account root + logs/S3/DynamoDB service statements)"** — the key policy allows the account root full control plus specific AWS services (CloudWatch Logs for log group encryption, S3 for state bucket encryption, DynamoDB for table encryption). **Why service statements:** a KMS key used by a service (e.g., S3 to encrypt objects) needs the service principal allowed in the key policy; otherwise S3 cannot use the key to encrypt/decrypt on your behalf. **What "missing service statement" looks like:** S3/DynamoDB operations fail with "KMS key is not authorized" errors.
- **"Key rotation Enabled"** — AWS rotates the key material every year. **Why:** limit the impact of a leaked key material; AWS re-encrypts data transparently. A key with rotation off has fixed material — a compromise is permanent until manually rotated.
- **"Aliases"** — the friendly alias `alias/tf-aws-dev-platform`. **Why alias:** resource ARNs reference the key ID (a UUID); humans search by alias. Resources can reference the alias, but this is optional (some prefer key ID directly).

**Console click path — Secrets Manager:**
- **"`tf-aws-dev/payment-webhook-secret`"** — the placeholder secret for the payment service's webhook signing key. Reference 45/46 creates the **container** (the secret entry with a name and KMS key); the **value** is populated separately by the operator outside Terraform (e.g., via `aws secretsmanager put-secret-value`). The container is what Terraform creates; the value is what the operator puts in.
- **"`tf-aws-dev/notification-receipt-secret`"** — same pattern for the notification service's receipt-signing key.
- **"RDS-managed secret (name begins `rds!db-...` referenced from RDS console)"** — RDS creates this secret automatically when `manage_master_user_password=true`. The name starts with `rds!db-` followed by a UUID. **Why its name is not in the reference 46 doc:** RDS generates the suffix; Terraform reads the ARN from the RDS resource's `master_user_secret_arn` attribute and passes it to ECS tasks. The name is deterministic per RDS instance but not known until apply.
- **"Overview: ARN, KMS key, rotation status, deletion protection/recovery window"** — the Overview tab shows:
  - **ARN** — the secret's ARN (used by ECS task definitions).
  - **KMS key** — the platform KMS key (reference 45) or an AWS-managed key. Reference 45 sets the platform key.
  - **Rotation status** — for the placeholder secrets, rotation is usually disabled (the operator manages the value outside Terraform). For the RDS-managed secret, rotation is managed by RDS. **Why check rotation for placeholders:** if rotation is enabled and the rotation Lambda was never configured, rotation would fail silently. Reference 46 leaves rotation off; if you see it on, that is a manual change — record it.
  - **Deletion protection / recovery window** — if the secret is scheduled for deletion, `DeletedDate` is set (e.g., 7 days from now) and recovery is possible during that window. **Why "no DeletedDate = normal":** if a secret has a `DeletedDate`, someone scheduled a deletion; the secret will vanish after the window and break any task that references it.
- **"never click Retrieve secret value during evidence collection"** — the Console has a "Retrieve secret value" button that shows the plaintext secret. Clicking it brings the secret into your browser, and from there it can end up in screenshots, clipboard, or browser history. **Why this is a hard rule:** the whole point of `describe-secret` (the CLI equivalent) is that it returns **metadata** only, not the value. Using the value-reading API breaks the "no secrets in evidence" rule.

**Console click path — Systems Manager:**
- **"Systems Manager → Parameter Store → N/A unless you created approved non-secret parameters (none required by default Terraform)"** — SSM Parameter Store is a separate secrets/parameters service. Reference 45/46 Terraform does **not** create any SSM parameters by default (secrets are in Secrets Manager, not Parameter Store). **Why "N/A unless you created":** some setups use Parameter Store for non-secret config (e.g., feature flags). Reference 47's default is to skip SSM entirely; a learner who added parameters should check them separately.

**CLI commands — line by line:**
- **`aws kms describe-key --key-id alias/tf-aws-dev-platform ... --output table`** — describes the KMS key. **`--key-id alias/...`** accepts an alias (AWS resolves it to the key ID). Returns `KeyMetadata` including `KeyId`, `Arn`, `Enabled`, `KeyState`, `DeletionDate`, `Description`. **What to look for:** `Enabled: true`, `KeyState: Enabled`, `DeletionDate: null` (no scheduled deletion).
- **`aws kms get-key-rotation-status --key-id alias/tf-aws-dev-platform ... --output table`** — checks rotation status. Returns `KeyRotationEnabled: true` (or `false`). **Why a separate command:** rotation status is not part of `describe-key`; it is a separate API. A key can be Enabled with rotation disabled (which is a finding for a platform key).
- **`aws secretsmanager describe-secret --secret-id tf-aws-dev/payment-webhook-secret ... --query '{Name:Name,ARN:ARN,KmsKeyId:KmsKeyId,RotationEnabled:RotationEnabled,DeletedDate:DeletedDate}' --output table`** — describes the secret container. **The query extracts 5 fields:** `Name`, `ARN`, `KmsKeyId`, `RotationEnabled`, `DeletedDate`. **Why not `get-secret-value`:** `describe-secret` returns metadata only; `get-secret-value` returns the plaintext value. The doc uses `describe-secret` exclusively to avoid exposing the value. **What "DeletedDate" set looks like:** `DeletedDate` is an ISO timestamp; if it is present, the secret is scheduled to be deleted after the recovery window (usually 7 days). That is a warning, not an error — but a warning that a pending deletion exists (someone scheduled it — maybe accidentally).
- **Same command for `tf-aws-dev/notification-receipt-secret`** — the second placeholder secret.

**"Normal vs error" lines:**
- **"KMS Enabled + rotation true"** — the healthy KMS state.
- **"secret containers exist with platform KMS key and no DeletedDate = normal"** — the healthy Secrets Manager state.
- **"rotation false for placeholder secret = expected unless you configured rotation (note it)"** — placeholder secrets typically have rotation disabled. If you see `RotationEnabled: false`, that is the expected default. If you configured rotation and it is still false, that is a finding.
- **"accidental deletion scheduled = warning"** — if `DeletedDate` is set on a secret that should exist, someone scheduled its deletion. Recovery is possible during the window (via `restore-secret`). This is a reference 46 fix, not a reference 47 fix.
- **"any command printing secret value = STOP and redact"** — if a command accidentally printed a secret value (e.g., `get-secret-value` was run by mistake), **stop and redact** any evidence that contains it. The value is now in your terminal history and possibly logs; treat it as compromised and plan to rotate.

**Why this section is numbered "9." and comes after S3:** KMS and Secrets Manager are the "key safes" — they protect the data in sections 5–8 and the credentials in section 4. If the KMS key is disabled or a secret is deleted, every resource that depends on them breaks. This is the "the safes are locked and the keys are in the right boxes" check. A 5-year-old version: "the key safe has a lock that turns every year; the secret cupboards have the right labels; you never open the cupboard just to look inside."

---

### 10. API Gateway, VPC link, JWT authorizer, WAF, CloudFront, ACM and Route 53

**Console click path (only if full edge profile enabled):** **API Gateway → APIs → `tf-aws-dev-edge-http-api`** → Routes: `ANY /v1/{proxy+}` Authorization JWT + `GET /health` Authorization NONE; Authorizers: `keycloak-jwt` JWT with issuer `https://<keycloak>/realms/<realm>` and audience `ecommerce-api`; Integrations: HTTP_PROXY to internal ALB listener via VPC link; VPC links: `tf-aws-dev-edge-vpc-link` status Available; Stages: `$default` auto-deploy, default route throttling rate/burst approved values, access log destination `/aws/apigateway/tf-aws-dev-edge/access-logs`. **WAF & Shield → Web ACLs → `tf-aws-dev-edge-waf`** (scope Regional) → Rules: global per-IP rate rule (`waf_rate_limit`/300s) custom response 429 JSON, critical route rule prefix `/v1/payments` (`critical_waf_rate_limit`/300s) custom 429 JSON, managed common rules; Associated AWS resources includes stage ARN. **CloudFront → Distributions** (if enabled): origin domain `*.execute-api.<region>.amazonaws.com` HTTPS-only, viewer protocol redirect-to-https, cache policy CachingDisabled, origin request policy AllViewer, default CloudFront cert; **ACM → Certificates** (public ALB cert ISSUED in same region if public ALB enabled; CloudFront default cert needs no ACM); **Route 53 → Hosted zones** (only if you created a custom domain; none required by Terraform by default).

**CLI (read-only):**
```bash
API_ID=$(aws apigatewayv2 get-apis --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query "Items[?Name=='tf-aws-dev-edge-http-api'].ApiId | [0]" --output text)
echo "API_ID=${API_ID:-NOT_ENABLED}"
if [ -n "$API_ID" ] && [ "$API_ID" != "None" ]; then
  aws apigatewayv2 get-routes --api-id "$API_ID" --profile "$AWS_PROFILE" --region "$AWS_REGION" \
    --query 'Items[].{Route:RouteKey,Auth:AuthorizationType,Target:Target}' --output table
  aws apigatewayv2 get-authorizers --api-id "$API_ID" --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
  aws apigatewayv2 get-stages --api-id "$API_ID" --profile "$AWS_PROFILE" --region "$AWS_REGION" \
    --query 'Items[].{Stage:StageName,AutoDeploy:AutoDeploy,Rate:DefaultRouteSettings.ThrottlingRateLimit,Burst:DefaultRouteSettings.ThrottlingBurstLimit}' --output table
fi
aws wafv2 list-web-acls --scope REGIONAL --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query "WebACLs[?Name=='tf-aws-dev-edge-waf'].{Name:Name,Id:Id,Arn:ARN}" --output table
aws cloudfront list-distributions --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'DistributionList.Items[].{Id:Id,Domain:DomainName,Status:Status,Enabled:Enabled,Comment:Comment}' --output table
aws acm list-certificates --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'CertificateSummaryList[].{Domain:DomainName,Status:Status,Arn:CertificateArn}' --output table
aws route53 list-hosted-zones --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'HostedZones[].{Name:Name,Id:Id,Private:Config.PrivateZone}' --output table
```
**Normal vs error:** `API_ID=NOT_ENABLED` when full edge profile was not enabled/approved = normal N/A; route `ANY /v1/{proxy+}` Authorization `JWT` and `/health` `NONE` = normal; route JWT missing = security error; VPC link not Available = error; WAF missing/rate rules missing/response not 429 = security error; CloudFront Distribution Status Deployed/Enabled with HTTPS-only/comment = normal (first deploy can take minutes); ACM cert PENDING_VALIDATION = follow DNS validation, not ready; Route 53 empty = normal (no custom domain in default). WAFv2 Console is under **WAF & Shield** in many accounts and may be labeled **AWS WAF**.

#### Added explanation of Section 10 (line by line, then why)

**Console click path — API Gateway:**
- **"API Gateway → APIs → `tf-aws-dev-edge-http-api`"** — the HTTP API created by reference 46's edge module. **Only exists if `enable_edge_full_profile=true`.** If the flag was false, this API does not exist — record N/A.
- **"Routes: `ANY /v1/{proxy+}` Authorization JWT + `GET /health` Authorization NONE"** — the two routes:
  - **`ANY /v1/{proxy+}`** with **Authorization JWT** — the main route. All HTTP methods under `/v1/...` require a JWT. **The audit correction is critical:** earlier drafts used `/api/{proxy+}`; the current route is `/v1/{proxy+}` to match the services' real controller prefixes. If you see `/api/...`, the apply predates the audit correction.
  - **`GET /health`** with **Authorization NONE** — the unauthenticated health route. This forwards to the internal ALB's fixed 200 response. **Why NONE:** health checks must work without a token.
- **"Authorizers: `keycloak-jwt` JWT with issuer `https://<keycloak>/realms/<realm>` and audience `ecommerce-api`"** — the JWT authorizer:
  - **Type JWT** — API Gateway validates the JWT signature against the issuer's JWKS endpoint.
  - **Issuer** — the Keycloak realm URL (e.g., `https://keycloak.example.com/realms/ecommerce`). API Gateway compares the token's `iss` claim to this value.
  - **Audience** — `ecommerce-api` (default `keycloak_audience`). API Gateway compares the token's `aud` claim to this list.
- **"Integrations: HTTP_PROXY to internal ALB listener via VPC link"** — the integration type is `HTTP_PROXY` via the VPC link. **Why HTTP_PROXY (not AWS_PROXY):** HTTP_PROXY forwards the request path/method/headers/body to an HTTP endpoint (the internal ALB listener). AWS_PROXY is for Lambda integrations. **Why VPC link:** the internal ALB is in private subnets; API Gateway is a regional service outside the VPC. The VPC link is the private bridge between them.
- **"VPC links: `tf-aws-dev-edge-vpc-link` status Available"** — the VPC link resource. **Status must be `Available`.** If `Pending`, the link is being created (transient). If `Failed`, the integration cannot reach the internal ALB (target group / SG issue).
- **"Stages: `$default` auto-deploy, default route throttling rate/burst approved values, access log destination `/aws/apigateway/tf-aws-dev-edge/access-logs`"** — the default stage:
  - **`$default`** — the magic stage name for HTTP API. Unlike REST API (which requires a named stage like `prod`), HTTP API auto-creates `$default` and deploys automatically.
  - **Auto-deploy** — changes to routes/integrations are deployed immediately.
  - **Throttling rate/burst** — the approved values (default 50 rps / 100 burst). Visible in the Stage details.
  - **Access log destination** — the CloudWatch log group that receives access logs. Name: `/aws/apigateway/tf-aws-dev-edge/access-logs`.

**Console click path — WAF:**
- **"WAF & Shield → Web ACLs → `tf-aws-dev-edge-waf` (scope Regional)"** — the WAF Web ACL:
  - **Scope Regional** — attached to a regional service (API Gateway HTTP API). The alternative is `CLOUDFRONT` scope (attached to a CloudFront distribution). Reference 46 uses Regional because the API Gateway stage is regional.
  - **Console location note at the end:** in many accounts the Console menu is `WAF & Shield`; in some it is labeled `AWS WAF`. Both are the same service.
- **"Rules: global per-IP rate rule (`waf_rate_limit`/300s) custom response 429 JSON, critical route rule prefix `/v1/payments` (`critical_waf_rate_limit`/300s) custom 429 JSON, managed common rules"** — three rule groups:
  - **Global per-IP rate rule** — priority 1. Limits any IP to `waf_rate_limit` requests per `waf_evaluation_window_sec` (default 2000 / 300s). Custom response: 429 JSON `{"error":"rate_limited","message":"Too many requests"}`.
  - **Critical route rate rule** — priority 2. Applies to paths starting with `/v1/payments` (audit-corrected prefix). Limit: `critical_waf_rate_limit` (default 200) per 300s. Same 429 JSON.
  - **Managed common rules** — priority 3 (if `enable_waf_managed_rules=true`, default true). `AWSManagedRulesCommonRuleSet`: AWS-maintained common attack patterns (SQL injection, XSS, etc.).
- **"Associated AWS resources includes stage ARN"** — the WAF is associated with the API Gateway stage. **Why check:** without the association, the WAF exists but does not evaluate requests. The association is done via `aws_wafv2_web_acl_association.edge_stage`. If the WAF is missing from the stage's association, WAF is inert — a security finding.

**Console click path — CloudFront:**
- **"CloudFront → Distributions (if enabled): origin domain `*.execute-api.<region>.amazonaws.com` HTTPS-only, viewer protocol redirect-to-https, cache policy CachingDisabled, origin request policy AllViewer, default CloudFront cert"** — the CloudFront distribution (if `enable_cloudfront=true`):
  - **Origin domain** — the API Gateway endpoint (`<api-id>.execute-api.<region>.amazonaws.com`). CloudFront fetches from this origin.
  - **HTTPS-only origin** — CloudFront talks to the API Gateway over HTTPS. No plaintext origin traffic.
  - **Viewer protocol redirect-to-https** — viewers hitting CloudFront over HTTP are redirected to HTTPS.
  - **Cache policy CachingDisabled** — API responses are never cached at CloudFront. **Why:** each response may be unique per user; caching would leak data across users or serve stale responses.
  - **Origin request policy AllViewer** — CloudFront forwards all viewer headers (including `Authorization`) to the origin. **Why:** the JWT header must reach the API Gateway authorizer.
  - **Default CloudFront cert** — the `*.cloudfront.net` certificate. **Why:** reference 46 does not attach a custom domain + ACM cert to CloudFront. Custom domain requires DNS + ACM + a CNAME record; not part of reference 46.

**Console click path — ACM:**
- **"ACM → Certificates (public ALB cert ISSUED in same region if public ALB enabled; CloudFront default cert needs no ACM)"** — Certificate Manager:
  - **Public ALB cert** — if `enable_public_alb=true`, the ACM cert ARN in the same region must be **ISSUED**. If `PENDING_VALIDATION`, follow the DNS validation instructions (AWS issues a challenge record that must be added to DNS); the listener will fail to serve HTTPS until issuance.
  - **CloudFront default cert** — no ACM cert needed for the default `*.cloudfront.net` domain. ACM certs for custom CloudFront domains must be in `us-east-1` (not the region where CloudFront is global). Reference 46 does not attach custom CloudFront domains.

**Console click path — Route 53:**
- **"Route 53 → Hosted zones (only if you created a custom domain; none required by Terraform by default)"** — reference 46 Terraform does not create a Route 53 hosted zone or DNS records. If you created a custom domain separately (e.g., `api.example.com`), a hosted zone exists and DNS records point to the ALB or CloudFront. Otherwise, Route 53 is empty (or has unrelated zones from other work) — N/A.

**CLI commands — line by line:**
- **`API_ID=$(aws apigatewayv2 get-apis ... --query "Items[?Name=='tf-aws-dev-edge-http-api'].ApiId | [0]" --output text)`** — finds the API ID by name. **The JMESPath expression:** `Items[?Name=='tf-aws-dev-edge-http-api']` filters to the named API; `.ApiId` extracts the ID; `| [0]` takes the first (only) result. **Why assign to `API_ID`:** the subsequent commands need the ID; capturing it once avoids repeating the query.
- **`echo "API_ID=${API_ID:-NOT_ENABLED}"`** — prints the API ID, or `NOT_ENABLED` if empty. **Why "NOT_ENABLED" instead of empty:** so a reader knows the edge is not deployed (expected N/A) vs an error in the query.
- **`if [ -n "$API_ID" ] && [ "$API_ID" != "None" ]; then ... fi`** — if the API exists (non-empty, not the string `None` from `--output text`), run the queries. **Why check both:** `--output text` returns `None` (literal) when the filter returns empty; the query returns empty string when the CLI fails differently. Checking both is defensive.
- **`aws apigatewayv2 get-routes --api-id "$API_ID" ... --query 'Items[].{Route:RouteKey,Auth:AuthorizationType,Target:Target}' --output table`** — lists the routes. **The query extracts 3 fields per route:** `Route` (e.g., `ANY /v1/{proxy+}`), `Auth` (`JWT` or `NONE`), `Target` (the integration ID, prefixed with `integrations/`). **What to verify:** `ANY /v1/{proxy+}` with `Auth=JWT`; `GET /health` with `Auth=NONE`. If you see `/api/...`, the apply predates the audit correction.
- **`aws apigatewayv2 get-authorizers --api-id "$API_ID" ... --output table`** — lists the authorizers. **Not queried** (uses `--output table` directly) — the full authorizer object is large. The reader looks for `keycloak-jwt` with type `JWT` and the correct issuer/audience.
- **`aws apigatewayv2 get-stages --api-id "$API_ID" ... --query 'Items[].{Stage:StageName,AutoDeploy:AutoDeploy,Rate:DefaultRouteSettings.ThrottlingRateLimit,Burst:DefaultRouteSettings.ThrottlingBurstLimit}' --output table`** — lists stages with their throttle settings. **The query extracts:** stage name (`$default`), auto-deploy flag, rate limit, burst limit.
- **`aws wafv2 list-web-acls --scope REGIONAL ... --query "WebACLs[?Name=='tf-aws-dev-edge-waf'].{Name:Name,Id:Id,Arn:ARN}" --output table`** — finds the WAF Web ACL by name. **`--scope REGIONAL`** because the WAF is attached to API Gateway (regional service). **If empty:** WAF not deployed; edge is not fully configured.
- **`aws cloudfront list-distributions ... --query 'DistributionList.Items[].{Id:Id,Domain:DomainName,Status:Status,Enabled:Enabled,Comment:Comment}' --output table`** — lists all CloudFront distributions. **The query extracts 5 fields:** ID, domain name (`d1234.cloudfront.net`), status (`Deployed`/`InProgress`), enabled flag, comment. **If empty:** CloudFront not deployed (edge+CloudFront was not enabled, or it is still creating — first deploy takes ~15 minutes).
- **`aws acm list-certificates ... --query 'CertificateSummaryList[].{Domain:DomainName,Status:Status,Arn:CertificateArn}' --output table`** — lists ACM certificates in the region. **The query extracts 3 fields:** domain, status (`ISSUED`/`PENDING_VALIDATION`/`EXPIRED`), ARN. **If empty:** no public ALB cert was requested (or it is in a different region — ACM for CloudFront is us-east-1 only).
- **`aws route53 list-hosted-zones ... --query 'HostedZones[].{Name:Name,Id:Id,Private:Config.PrivateZone}' --output table`** — lists Route 53 hosted zones. **The query extracts:** zone name, ID, private flag. **If empty:** no custom domain; expected by default.

**"Normal vs error" lines:**
- **"`API_ID=NOT_ENABLED` when full edge profile was not enabled/approved = normal N/A"** — if `enable_edge_full_profile=false`, the API does not exist. The script prints `API_ID=NOT_ENABLED` so a reader knows it is expected.
- **"route `ANY /v1/{proxy+}` Authorization `JWT` and `/health` `NONE` = normal"** — the expected route config.
- **"route JWT missing = security error"** — if the main route has `AuthorizationType=NONE`, unauthenticated requests reach the backend. Critical FAIL.
- **"VPC link not Available = error"** — if the VPC link is `Pending` or `Failed`, the integration cannot reach the internal ALB. `Failed` usually means an SG/subnet issue.
- **"WAF missing/rate rules missing/response not 429 = security error"** — if the WAF ACL is missing, or the rate rules are missing, or the custom response is not 429, the rate-limiting contract is broken. **Fix reference:** reference 46 apply.
- **"CloudFront Distribution Status Deployed/Enabled with HTTPS-only/comment = normal (first deploy can take minutes)"** — CloudFront distributions take 10–20 minutes to deploy globally (each edge location fetches the distribution config). `InProgress` right after apply is normal.
- **"ACM cert PENDING_VALIDATION = follow DNS validation, not ready"** — the cert is not issued yet. The HTTPS listener would fail to serve traffic until `ISSUED`. Follow the DNS validation instructions (add a CNAME record to your DNS).
- **"Route 53 empty = normal (no custom domain in default)"** — reference 46 does not create a custom domain. Route 53 being empty is expected.
- **"WAFv2 Console is under `WAF & Shield` in many accounts and may be labeled `AWS WAF`"** — the Console menu path varies. Both lead to the same service.

**Why this section is numbered "10." and comes after KMS/Secrets:** the edge is the outermost layer. It is checked after the inner layers (network, runtime, data) because the edge depends on all of them. If the edge is broken but the inner layers are healthy, the fix is at the edge (reference 46 edge module). If the edge is healthy but the inner layers are broken, requests will pass the edge and fail inside. A 5-year-old version: "the airport checkpoint has the right sign (wristband check), the wristband checker knows the right issuer, the crowd counter has the right limits, the WAF sign says 429, and the CloudFront CDN in front of it does not remember requests."

---

### 11. CloudWatch Logs Insights, metrics, alarms, dashboard, SNS and X-Ray

**Console click path:** **CloudWatch → Dashboards → `tf-aws-dev-runtime`** → review all widgets. **CloudWatch → Alarms → All alarms** → filter `tf-aws-dev` (names for log errors, ALB target 5xx, unhealthy hosts, ECS CPU/memory, RDS CPU/free storage, DynamoDB throttles). **CloudWatch → Logs → Log groups** → `/aws/ecs/tf-aws-dev/<service>`; **Logs Insights** example queries:
```sql
fields @timestamp, @message
| filter @message like /ERROR/
| stats count() by bin(5m)
```
```sql
fields @timestamp, @message
| filter @message like /traceId|correlationId|spanId/
| sort @timestamp desc
| limit 20
```
**CloudWatch → Logs → Metric filters** per service; **CloudWatch → Metrics → All metrics** namespaces `AWS/ECS` (CPUUtilization/MemoryUtilization per ClusterName/ServiceName), `AWS/ApplicationELB` (HTTPCode_Target_5XX_Count, UnHealthyHostCount, RequestCountPerTarget), `AWS/RDS`, `AWS/DynamoDB`, `Ecommerce/Logs`. **SNS → Topics → `tf-aws-dev-runtime-alarms`** → Subscriptions (email status PendingConfirmation until confirmed in inbox). **X-Ray → Service map/Traces** (and **CloudWatch → Application Signals** if present): populated only if a collector/tracing layer emits traces; reference 46 does not deploy X-Ray/OpenSearch/ELK, so mark N/A with honest note if no traces. For ELK/Kibana consult local stack reference 39/48; no managed ELK/OpenSearch exists in reference 46 Terraform.

**CLI (read-only):**
```bash
aws cloudwatch describe-alarms --alarm-name-prefix tf-aws-dev --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Metric:MetricName,Namespace:Namespace,Threshold:Threshold}' --output table
aws cloudwatch get-dashboard --dashboard-name tf-aws-dev-runtime --profile "$AWS_PROFILE" --region "$AWS_REGION" --query 'DashboardName' --output text
aws logs describe-metric-filters --log-group-name /aws/ecs/tf-aws-dev/catalog --profile "$AWS_PROFILE" --region "$AWS_REGION" --output table
aws logs filter-log-events --log-group-name /aws/ecs/tf-aws-dev/catalog --filter-pattern 'ERROR' --max-items 20 --profile "$AWS_PROFILE" --region "$AWS_REGION" \
  --query 'events[].{Timestamp:timestamp,Message:message}' --output json
aws sns list-topics --profile "$AWS_PROFILE" --region "$AWS_REGION" --query "Topics[?contains(TopicArn, 'tf-aws-dev-runtime-alarms')].TopicArn" --output table
aws xray get-service-graph --start-time "$(date -u -v-1H +%s 2>/dev/null || date -u -d '1 hour ago' +%s)" --end-time "$(date -u +%s)" --profile "$AWS_PROFILE" --region "$AWS_REGION" 2>/dev/null || echo "XRAY=N/A_OR_NOT_ENABLED"
```
**Normal vs error:** dashboard present and widgets render; alarm count 43 with ALB or 27 without ALB; alarm state OK or INSUFFICIENT_DATA with explanation (no traffic yet) = normal; unexpected ALARM = investigate metric/log; SNS email PendingConfirmation = normal until owner clicks confirm; metric filters 8 one per service; no log streams/errors = check ECS task/egress/IAM logs permissions; X-Ray/ELK empty/N/A = expected unless separately approved/deployed; do not claim X-Ray/ELK works without actual traces/index.

#### Added explanation of Section 11 (line by line, then why)

**Console click path — CloudWatch Dashboards:**
- **"CloudWatch → Dashboards → `tf-aws-dev-runtime` → review all widgets"** — the CloudWatch dashboard created by reference 46's observability module. **Widgets:**
  - ECS CPU utilization (8 services).
  - ECS memory utilization (8 services).
  - ALB target 5xx (8 services, only if ALB enabled).
  - Application ERROR log lines (8 services).
  - DynamoDB catalog throttles and system errors.
  - RDS PostgreSQL CPU, memory, connections.
  **If a widget shows `No data`:** the corresponding metric has no datapoints (no traffic yet, or the resource is not emitting metrics). This is normal for a fresh deployment but should be noted in evidence.

**Console click path — CloudWatch Alarms:**
- **"CloudWatch → Alarms → All alarms → filter `tf-aws-dev` (names for log errors, ALB target 5xx, unhealthy hosts, ECS CPU/memory, RDS CPU/free storage, DynamoDB throttles)"** — the alarms created by the observability module. **The count:**
  - **43 alarms with ALB enabled** = 8 log error + 8 ALB target 5xx + 8 ALB unhealthy hosts + 8 ECS CPU + 8 ECS memory + 1 RDS CPU + 1 RDS free storage + 1 DynamoDB throttles.
  - **27 alarms without ALB** = 8 log error + 8 ECS CPU + 8 ECS memory + 1 RDS CPU + 1 RDS free storage + 1 DynamoDB throttles.
  **Why the 43 vs 27:** the ALB-specific alarms (target 5xx and unhealthy hosts) are created only when `enable_alb_alarms = local.runtime_any_alb_enabled` (true when an ALB exists). Without an ALB, those 16 alarms do not exist. **Alarm states:** `OK` (metric below threshold), `INSUFFICIENT_DATA` (metric has no data — normal for a fresh deployment), `ALARM` (threshold crossed — investigate logs/metrics).

**Console click path — CloudWatch Logs:**
- **"CloudWatch → Logs → Log groups → `/aws/ecs/tf-aws-dev/<service>`"** — the 8 log groups created by reference 45's logs module. **Each contains:**
  - Log streams (one per task).
  - Log events (JSON-formatted application logs).
- **"Logs Insights example queries:"**
  - First query: `fields @timestamp, @message | filter @message like /ERROR/ | stats count() by bin(5m)` — counts ERROR lines in 5-minute bins. Useful for spotting error spikes.
  - Second query: `fields @timestamp, @message | filter @message like /traceId|correlationId|spanId/ | sort @timestamp desc | limit 20` — shows recent lines with correlation/trace IDs. Useful for tracing a request through logs.
  **Why Logs Insights:** it is a SQL-like query engine over CloudWatch Logs. Faster than `filter-log-events` for large log groups.

**Console click path — CloudWatch Metric filters:**
- **"CloudWatch → Logs → Metric filters per service"** — the 8 metric filters created by the observability module, one per service, pattern `ERROR`. **Each filter** watches its service's log group and emits a custom metric (`<service>-errors` in namespace `Ecommerce/Logs`) when a line matches `ERROR`. **Why metric filters:** the raw log line is not a metric; the filter turns it into one so alarms can fire on it.

**Console click path — CloudWatch Metrics:**
- **"CloudWatch → Metrics → All metrics namespaces `AWS/ECS` (CPUUtilization/MemoryUtilization per ClusterName/ServiceName), `AWS/ApplicationELB` (HTTPCode_Target_5XX_Count, UnHealthyHostCount, RequestCountPerTarget), `AWS/RDS`, `AWS/DynamoDB`, `Ecommerce/Logs`"** — the metric namespaces used by the alarms and dashboard:
  - `AWS/ECS` — Container Insights metrics (CPU, memory per service).
  - `AWS/ApplicationELB` — ALB metrics (5xx, unhealthy hosts, request counts per target group). **Only populated when an ALB exists.**
  - `AWS/RDS` — RDS metrics (CPU, free storage, connections).
  - `AWS/DynamoDB` — DynamoDB metrics (throttles, system errors).
  - `Ecommerce/Logs` — custom metric namespace from the log metric filters.

**Console click path — SNS:**
- **"SNS → Topics → `tf-aws-dev-runtime-alarms` → Subscriptions (email status PendingConfirmation until confirmed in inbox)"** — the SNS topic created by the observability module. **If `alarm_email` was set** (in reference 46's tfvars), one email subscription exists with status `PendingConfirmation`. **Why PendingConfirmation:** SNS email subscriptions require the recipient to click a confirmation link in the email. Until then, the subscription is created but does not deliver. **If `alarm_email` was not set:** no subscription; the topic exists but has no subscribers (alarms publish to it, but nobody receives notifications).

**Console click path — X-Ray:**
- **"X-Ray → Service map/Traces (and CloudWatch → Application Signals if present): populated only if a collector/tracing layer emits traces; reference 46 does not deploy X-Ray/OpenSearch/ELK, so mark N/A with honest note if no traces"** — X-Ray shows distributed traces if an application emits them (via the X-Ray SDK or an OTel collector forwarding to X-Ray). **Reference 46 does not deploy** an X-Ray collector, X-Ray daemon, or OpenSearch/ELK. The ECS task definitions inject `OTEL_EXPORTER_OTLP_TRACES_ENDPOINT` if set (via `otel_exporter_otlp_traces_endpoint`), but if that is empty, no trace data is emitted. **Mark N/A** unless you separately deployed a collector.

**Console click path — ELK/Kibana:**
- **"For ELK/Kibana consult local stack reference 39/48; no managed ELK/OpenSearch exists in reference 46 Terraform"** — reference 46 does not create an OpenSearch domain or ELK stack. If you have a local ELK stack (reference 39) or a later visualization reference (reference 48), that is where ELK lives. For reference 47's scope, ELK is N/A.

**CLI commands — line by line:**
- **`aws cloudwatch describe-alarms --alarm-name-prefix tf-aws-dev ... --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Metric:MetricName,Namespace:Namespace,Threshold:Threshold}' --output table`** — lists all alarms whose name starts with `tf-aws-dev`. **The query extracts 5 fields per alarm:** `Name`, `State` (`OK`/`ALARM`/`INSUFFICIENT_DATA`), `Metric`, `Namespace`, `Threshold`. **Why `--alarm-name-prefix`:** the observability module names alarms `tf-aws-dev-<service>-<type>` (e.g., `tf-aws-dev-catalog-log-errors`). The prefix catches all.
- **`aws cloudwatch get-dashboard --dashboard-name tf-aws-dev-runtime ... --query 'DashboardName' --output text`** — checks the dashboard exists. **The `--query 'DashboardName'`** returns just the name (expected `tf-aws-dev-runtime`). **What "missing" looks like:** `ResourceNotFound` error → the observability module was not applied (or the dashboard was deleted).
- **`aws logs describe-metric-filters --log-group-name /aws/ecs/tf-aws-dev/catalog ... --output table`** — lists the metric filters on the catalog log group. **Why check catalog only:** it is a representative sample; other services' filters are similar. **What to look for:** `filterPattern: ERROR`, and one filter per service. The `describe-metric-filters` call returns one filter for the catalog log group (the `<service>-error-lines` filter created by the observability module).
- **`aws logs filter-log-events --log-group-name /aws/ecs/tf-aws-dev/catalog --filter-pattern 'ERROR' --max-items 20 ... --query 'events[].{Timestamp:timestamp,Message:message}' --output json`** — pulls the most recent 20 log events matching `ERROR`. **`--filter-pattern 'ERROR'`** matches lines containing ERROR. **The query extracts:** `Timestamp` (epoch ms), `Message` (the log line). **Why "events" not "the log itself":** this is a filtered read — you only see ERROR lines. **If empty:** no errors in the log group (a good sign). **If many ERROR lines:** investigate — that is what the log-error alarm is for.
- **`aws sns list-topics ... --query "Topics[?contains(TopicArn, 'tf-aws-dev-runtime-alarms')].TopicArn" --output table`** — finds the SNS topic by name. **The `contains` filter** matches the topic ARN string. **If empty:** SNS topic not deployed (observability module was not applied).
- **`aws xray get-service-graph --start-time "$(date -u -v-1H +%s 2>/dev/null || date -u -d '1 hour ago' +%s)" --end-time "$(date -u +%s)" ... 2>/dev/null || echo "XRAY=N/A_OR_NOT_ENABLED"`** — fetches the X-Ray service graph for the last hour. **The date command trick:** `-v-1H` is BSD/macOS date syntax; `-d '1 hour ago'` is GNU/Linux date syntax. The `2>/dev/null || ...` handles the case where neither works (the command fails and prints the N/A note). **Why the fallback:** X-Ray may not be enabled in the account or may have no data. The `|| echo "XRAY=N/A_OR_NOT_ENABLED"` prints a clear N/A result instead of an error.
- **"Normal vs error" lines:**
  - **"dashboard present and widgets render; alarm count 43 with ALB or 27 without ALB"** — the healthy observability state.
  - **"alarm state OK or INSUFFICIENT_DATA with explanation (no traffic yet) = normal"** — fresh deploy = no traffic = INSUFFICIENT_DATA. Not an error.
  - **"unexpected ALARM = investigate metric/log"** — if an alarm is in `ALARM` state during verification, something crossed the threshold. Look at the metric and the corresponding log. It could be transient (a startup spike) or a real issue.
  - **"SNS email PendingConfirmation = normal until owner clicks confirm"** — SNS email subscriptions need manual confirmation. If the owner has not confirmed yet, `PendingConfirmation` is normal.
  - **"metric filters 8 one per service"** — count should be 8.
  - **"no log streams/errors = check ECS task/egress/IAM logs permissions"** — if the log group has no streams, the task is not writing logs (egress issue or IAM role lacks `logs:CreateLogStream`/`logs:PutLogEvents`).
  - **"X-Ray/ELK empty/N/A = expected unless separately approved/deployed"** — reference 46 does not deploy them. Empty is normal.
  - **"do not claim X-Ray/ELK works without actual traces/index"** — the honesty rule. Do not write "X-Ray working" in evidence unless you actually see trace data.

**Why this section is numbered "11." and is the last Console section:** observability is the "see everything" layer. It is checked last because it reflects all the other layers (ECS, ALB, RDS, DynamoDB) via their metrics. If an alarm is firing, it points back to one of the earlier areas. A 5-year-old version: "the CCTV screens show live pictures; the alarm bell is wired; the receiver has not yet pressed the 'I hear the bell' button; the fancy analytics screen (X-Ray) is not here yet — we will build it later."

---

## External prerequisites that must exist before live smoke can pass (no skip, no assume)

| Prerequisite | What must exist (outside reference 47 read-only checks) | If missing, expected result |
|---|---|---|
| Approved AWS account/region/SSO role | Reference 44 checklist signed, SSO profile/role, budget/teardown owner; `EXPECTED_ACCOUNT_ID` matches | Account guard aborts; do not continue |
| Terraform state/bootstrap | Reference 45 bootstrap S3 state bucket/KMS applied; `backend.hcl` configured | Environment resources not found; inspect with references 45/46 only after approval |
| Base + runtime applied | Reference 46 `enable_runtime=true` (and chosen internal ALB/public ALB/full edge flags) applied with approved plan | No ECS services/ALB/edge to verify (N/A only if intentionally not deployed) |
| Images | 8 ECR repos `tf-aws-dev/<service>` have immutable images matching `runtime_image_tags`/`runtime_image_overrides` | ECS ImagePullBackOff; target unhealthy; smoke fails |
| RDS SQL bootstrap | `bootstrap-service-databases.sql` run as RDS master; 7 DBs exist | DB services fail startup/Flyway; logs show JDBC/SQL errors |
| Secrets values | `tf-aws-dev/payment-webhook-secret`, `tf-aws-dev/notification-receipt-secret` populated outside Terraform; RDS managed secret available; any extra provider secrets defined | Payment/notification/RDS clients fail; logs show secret/auth errors |
| Keycloak issuer/audience/scopes | Approved realm issuer, audience `ecommerce-api` (or approved `keycloak_audience`), client/user test token; audience mapper/scopes configured; client secrets created outside Terraform | 401/403 in smoke; token endpoint `invalid_client` |
| Service-to-service Keycloak client secrets | Create Secrets Manager secrets outside Terraform and map ARNs in `terraform.tfvars` (ignored) using `runtime_extra_service_secrets`; never put secret values in tfvars/state. Example shape (replace ARNs): `runtime_extra_service_secrets = { order = { SAGA_INVENTORY_CLIENT_SECRET = "arn:aws:secretsmanager:<region>:<account>:secret:<name>", SAGA_PAYMENT_CLIENT_SECRET = "arn:aws:secretsmanager:<region>:<account>:secret:<name>" }, invoice = { INVOICE_ORDER_CLIENT_SECRET = "arn:aws:secretsmanager:<region>:<account>:secret:<name>" } }` (use `:json-key::` suffix only if secret stores JSON key; plain string secret uses full ARN) | Order checkout saga/invoice order-reference fail OAuth client auth; logs show 401/token errors |
| Kafka/Confluent bootstrap | Approved Kafka/Confluent bootstrap endpoint and topics/schemas/ACLs ready (reference 62/61); reachable from private tasks via approved egress; `kafka_bootstrap_servers` set | Outbox relays/consumers fail; logs show Kafka connection/timeout errors; services may still start with degraded async behavior |
| Private egress | S3 + DynamoDB gateway endpoints (free) exist; NAT gateway or interface endpoints enabled with cost approval for ECR/Logs/Secrets/Keycloak/Kafka | Image pull/log/secret/Kafka failures in private tasks |
| Public ALB optional | Approved ACM certificate in same region and `enable_public_alb=true`; DNS points to ALB if custom domain used | TLS/redirect smoke N/A or fails; public ALB not created |
| Full edge optional | `enable_edge_full_profile=true`, `enable_internal_alb=true`, Keycloak issuer/audience; optional `enable_cloudfront` | Edge sections N/A or `/health`/JWT smoke fails |
| X-Ray/ELK optional | Only if separately approved/deployed (not created by reference 46 Terraform) | Mark N/A in evidence; do not claim traces/ELK exist |

#### Added explanation of the external prerequisites table

**Why this table exists at all:** because the smoke tests in section 15 ("Smoke HTTP") and the console checks in sections 1–11 can only succeed if all of these external prerequisites are in place. If one is missing, the smoke test fails for a reason that is **not** a defect in the deployed stack — it is a missing prerequisite. The table tells the learner, before running the smoke test, what to double-check. A 5-year-old version: "before you ring the doorbell, make sure the shop has shelves (RDS DB), toys (images), an address book (Kafka), and a wristband factory (Keycloak). If any is missing, the doorbell will ring but no one answers."

**Row-by-row explanation:**

- **"Approved AWS account/region/SSO role"** — the account and role must be approved in reference 44. The `EXPECTED_ACCOUNT_ID` env var must match. **If missing:** the account guard in `readonly-stack-checks.sh` aborts with exit 1. **Why this is first:** it is the "badge check" — if you are in the wrong place, everything below is meaningless.
- **"Terraform state/bootstrap"** — the S3 state bucket and KMS key from reference 45 bootstrap must exist. `backend.hcl` must be configured. **If missing:** `terraform output` and `terraform state list` (section 1) fail because they cannot find the state. The environment's resources may exist but be invisible to Terraform. **Fix:** reference 45 bootstrap apply.
- **"Base + runtime applied"** — reference 46's chosen runtime profile must actually be applied (not just planned). `enable_runtime=true` plus either `enable_internal_alb`, `enable_public_alb`, or `enable_edge_full_profile` depending on the profile. **If missing:** the Console and CLI queries return "not found" for ECS services, ALB, edge resources, etc. **Why "N/A only if intentionally not deployed":** if the learner intended to deploy the full edge but the WAF is missing, that is a FAIL; if the learner intentionally did not deploy the edge, that is N/A.
- **"Images"** — 8 ECR repos must have immutable images whose tag/digest matches `runtime_image_tags`/`runtime_image_overrides` in reference 46's tfvars. **If missing:** ECS tasks fail with `ImagePullBackOff`. **Fix:** reference 46 step 6 (build and push).
- **"RDS SQL bootstrap"** — `bootstrap-service-databases.sql` must have been run as the RDS master user. The 7 service DBs (`orders`, `inventory`, `payments`, `invoices`, `audit`, `notifications`, `analytics`) must exist. **If missing:** ECS tasks fail with `FATAL: database "..." does not exist`. **Fix:** reference 46 step 5.
- **"Secrets values"** — the placeholder secret containers (`tf-aws-dev/payment-webhook-secret`, `tf-aws-dev/notification-receipt-secret`) must have **values** populated. Reference 45/46 creates the **containers** (empty or with a placeholder); the operator must populate the values via `aws secretsmanager put-secret-value` (as documented in reference 46's step 7). The RDS-managed secret must be available (created by RDS when `manage_master_user_password=true`). Any extra provider secrets (e.g., Keycloak client secrets for saga) must be defined and mapped. **If missing:** payment/notification/RDS clients fail to start; logs show secret/auth errors. **Why "any extra provider secrets defined":** different services need different secrets; the table cannot enumerate them all, but the operator knows which secrets their service configs read (from reference 46's task definition secrets list).
- **"Keycloak issuer/audience/scopes"** — the Keycloak realm must exist with an issuer URL, a client/user whose tokens have `audience: ecommerce-api` (or the approved audience), and the scopes the services expect. The client secrets (for client-credentials flow) must be created outside Terraform and mapped. **If missing:** 401/403 in smoke tests; the token endpoint returns `invalid_client` (if the client ID/secret is wrong) or the token is rejected by the edge's JWT authorizer (if the issuer/audience is wrong). **Fix:** external Keycloak setup — reference 62 or the Keycloak lab.
- **"Service-to-service Keycloak client secrets"** — the order service calls inventory and payment (saga). The invoice service calls order. Each call needs its own Keycloak client credentials. These are **not** created by reference 46 Terraform — the operator creates Secrets Manager secrets outside Terraform and maps their ARNs in `runtime_extra_service_secrets` (a per-service map of env var name → secret ARN). **The example shape** shows the exact structure: `{ order = { SAGA_INVENTORY_CLIENT_SECRET = "arn:...", SAGA_PAYMENT_CLIENT_SECRET = "arn:..." }, invoice = { INVOICE_ORDER_CLIENT_SECRET = "arn:..." } }`. **The note about `:json-key::` suffix:** if the secret stores a JSON object with a `password` key, use `arn:aws:secretsmanager:...:secret:name:password::` to extract just that key; if the secret is a plain string, use the full ARN. **Why "never put secret values in tfvars/state":** the tfvars map contains only ARNs; the actual values live in Secrets Manager. **If missing:** order checkout saga fails with a 401 or token-fetch error; invoice creation fails to reach order.
- **"Kafka/Confluent bootstrap"** — the Kafka bootstrap endpoint must be approved and reachable from private tasks (via NAT or interface endpoints). Topics/schemas/ACLs must be ready (reference 62/61). The `kafka_bootstrap_servers` variable must be set (reference 46's task definition precondition fails if empty). **If missing:** outbox relays and consumers fail; logs show Kafka connection/timeout errors. **Why "services may still start with degraded async behavior":** some services may start even if Kafka is unreachable (they only fail when they try to produce/consume). The doc is honest about this — the services' startup does not require Kafka to be up, but their async features will not work.
- **"Private egress"** — the S3 and DynamoDB gateway endpoints (free) must exist (reference 45 always creates them). NAT gateway or interface endpoints (paid) must be enabled with cost approval so private tasks can reach ECR, CloudWatch Logs, Secrets Manager, and external Keycloak/Kafka. **If missing:** private tasks cannot pull images, write logs, read secrets, or reach Kafka — all of these fail silently (task stops) or loudly (logs show connection errors). **Why "cost approval":** NAT/interface endpoints are paid. The default is off; the operator must explicitly enable them.
- **"Public ALB optional"** — if `enable_public_alb=true`, the ACM certificate in the same region must be ISSUED, and `enable_public_alb=true` must be set. If a custom domain is used, DNS must point to the ALB. **If missing:** the public ALB HTTPS listener fails to serve; the smoke test in section A/B fails. **Why "optional":** reference 46 default is `enable_public_alb=false`. If the learner did not enable it, the smoke tests for public ALB are N/A.
- **"Full edge optional"** — if `enable_edge_full_profile=true`, `enable_internal_alb=true` must also be set (the edge's VPC link integration URI is the internal ALB listener ARN; without it the edge cannot reach the backend), and the Keycloak issuer/audience must be set. `enable_cloudfront` toggles the CloudFront distribution. **If missing:** edge sections are N/A or `/health`/JWT smoke fails (the integration fails to reach the internal ALB). **Why "optional":** reference 46 default is `enable_edge_full_profile=false`.
- **"X-Ray/ELK optional"** — reference 46 does not deploy X-Ray, OpenSearch, or ELK. If the learner separately deployed them (references 48 or others), then they exist and can be checked. **If missing (which is the default):** mark N/A in evidence. **Why this row is last:** it is the "honest N/A" row — most deployments will mark these N/A.

**Why the "If missing" column says "expected result" instead of "error":** because sometimes the "expected result" is `N/A` (when the feature was not deployed). The table uses "expected result" so both PASS-expecting and N/A-expecting rows fit the same column. A learner reading row "Public ALB optional" and seeing "expected result: N/A or fails" knows that if they intentionally did not deploy the public ALB, "N/A" is fine.

---

## Path-prefix contract (fixed after audit — no path rewrite assumed)

ALB listener rules and API Gateway HTTP API forward the request path unchanged to the service. Each service therefore exposes its real controller paths:
- catalog `/v1/products*`, order `/v1/orders*`, inventory `/v1/inventory*`, payment `/v1/payments*`, invoice `/v1/invoices*`, audit `/v1/audit/records*`, notification `/v1/notifications*`, analytics `/v1/analytics*`.
- Internal ALB `/health` is a **fixed 200 JSON response** (`{"status":"ok","surface":"internal-alb"}`) and never reaches ECS; use it to prove API Gateway → VPC link → internal ALB path.
- Target groups check each task's `/health/live` internally on port 8080; the app also exposes `/health/ready`, `/actuator/info` and `/actuator/prometheus`, but **ALB/edge do not expose `/health/ready` or `/actuator/*` by default** (no public admin/health surface). Verify readiness through target health (`healthy`), ECS task health/logs, and the service's JWT-protected `/v1/...` response; if you need a direct private readiness curl, use an approved VPC-internal diagnostic path/runbook, not a public rule.
- API Gateway routes are `GET /health` (authorization NONE → internal ALB fixed 200) and `ANY /v1/{proxy+}` (authorization JWT → same internal ALB, which then routes by service prefix). WAF critical rule prefix is `/v1/payments` default (`critical_route_prefix`).

#### Added explanation of the path-prefix contract

**Why this contract exists:** during reference 46's creation, an audit found that the ALB path rules and API Gateway route used `/api/<service>/*` while the services actually listen on `/v1/...`. Since neither ALB nor API Gateway HTTP API rewrites the path, requests to `/api/catalog/products` would reach the catalog service as `/api/catalog/products`, and the service's Spring controller (listening on `/v1/products`) would 404. The fix: use the **real controller paths** in the ALB rules and API Gateway route, so the path forwarded to the service matches what the service expects.

**Line-by-line:**

- **"ALB listener rules and API Gateway HTTP API forward the request path unchanged to the service. Each service therefore exposes its real controller paths:"** — the key insight: no path rewrite. **"Real controller paths"** — the exact paths the Spring controllers are mapped to. If the ALB rule matches `/v1/products*`, the request goes to the catalog service as `/v1/products` (or `/v1/products/123` etc.), which is exactly what the controller listens on.
- **The 8 path prefixes** — one per service:
  - `catalog` → `/v1/products*` (the catalog service's product endpoints).
  - `order` → `/v1/orders*` (order endpoints).
  - `inventory` → `/v1/inventory*` (inventory endpoints).
  - `payment` → `/v1/payments*` (payment endpoints).
  - `invoice` → `/v1/invoices*` (invoice endpoints).
  - `audit` → `/v1/audit/records*` (audit record endpoints — note the two-level path).
  - `notification` → `/v1/notifications*` (notification endpoints).
  - `analytics` → `/v1/analytics*` (analytics endpoints).
  **The trailing `*`** matches any sub-path (e.g., `/v1/products/123` matches `/v1/products*`). **Why the specific prefixes matter:** the ALB rule uses `path_pattern { values = ["${lookup(service_path_prefixes, service)}*"] }` — the `lookup` returns the specific prefix per service. If the ALB rule had `/api/...`, the service would receive `/api/...` and 404.
- **"Internal ALB `/health` is a fixed 200 JSON response (`{"status":"ok","surface":"internal-alb"}`) and never reaches ECS; use it to prove API Gateway → VPC link → internal ALB path."** — the internal ALB listener has a priority-5 rule for `/health` returning a fixed 200 JSON body `{"status":"ok","surface":"internal-alb"}`. This proves the chain works at the ALB layer: the request reached the internal ALB, the ALB returned a fixed response (no ECS involvement). If `/health` on the edge returns 200 with that body, you know the API Gateway → VPC link → internal ALB path is working. If `/health` returns 404 or 502, the chain is broken somewhere (VPC link not available, ALB listener rule missing, etc.).
- **"Target groups check each task's `/health/live` internally on port 8080"** — the ALB target group's health check hits `/health/live` on the task's port 8080. This is a separate path from the `/health` fixed 200 route. `/health/live` is a Spring Boot Actuator endpoint that returns 200 when the process is alive; the ALB uses this to decide if a target is `healthy`. **Why the target group checks `/health/live` not `/health`:** `/health/live` is the service's own liveness probe; `/health` is the ALB's diagnostic route. The two are different paths with different purposes.
- **"The app also exposes `/health/ready`, `/actuator/info` and `/actuator/prometheus`, but ALB/edge do not expose `/health/ready` or `/actuator/*` by default (no public admin/health surface)."** — the Spring Boot apps have several Actuator endpoints:
  - `/health/ready` — the readiness probe (checks if the app is ready to serve traffic, e.g., DB connectivity).
  - `/actuator/info` — build info.
  - `/actuator/prometheus` — Prometheus metrics (for reference 48's Grafana dashboards).
  **"ALB/edge do not expose"** — the ALB listener rules only forward `/v1/...` paths (plus the fixed `/health`); they do not forward `/health/ready` or `/actuator/*`. **Why "no public admin/health surface":** exposing `/actuator/prometheus` publicly would leak internal metrics; exposing `/health/ready` publicly would leak the readiness state to attackers. The health/readiness is checked by the ALB itself (which hits `/health/live`), not by external callers. If a learner needs to check readiness, they use target health (`healthy`), ECS task health/logs, or a VPC-internal diagnostic path (not a public rule).
- **"Verify readiness through target health (`healthy`), ECS task health/logs, and the service's JWT-protected `/v1/...` response; if you need a direct private readiness curl, use an approved VPC-internal diagnostic path/runbook, not a public rule."** — the three approved ways to verify readiness:
  1. **Target health** — the ALB target group's health check result. If it is `healthy`, the app's `/health/live` returned 200.
  2. **ECS task health/logs** — the task's `healthStatus` in ECS (for Fargate, `UNKNOWN`; the health is via the target group) and the logs (startup lines, exceptions).
  3. **JWT-protected `/v1/...` response** — send a real request through the edge (with a valid JWT) to a `/v1/...` endpoint. If it returns 200, the service is working.
  **"If you need a direct private readiness curl"** — sometimes you want to check `/health/ready` directly (e.g., to see if the DB connection is up). This requires a private route (e.g., a bastion host, or a debugging ECS Exec session). **"Use an approved VPC-internal diagnostic path/runbook, not a public rule"** — do not add a public ALB rule for `/health/ready`. Use an approved private diagnostic (documented in the runbook).
- **"API Gateway routes are `GET /health` (authorization NONE → internal ALB fixed 200) and `ANY /v1/{proxy+}` (authorization JWT → same internal ALB, which then routes by service prefix)."** — the two API Gateway routes:
  - `GET /health` — unauthenticated, forwards to internal ALB fixed 200. The response is `{"status":"ok","surface":"internal-alb"}`.
  - `ANY /v1/{proxy+}` — JWT-protected, forwards to internal ALB. The internal ALB then routes by path prefix to the correct target group (e.g., `/v1/products*` → catalog target group).
  **"Which then routes by service prefix"** — the ALB is the second-level router. API Gateway forwards `/v1/products?limit=1` unchanged to the internal ALB; the internal ALB matches its listener rule `path_pattern "/v1/products*"` and forwards to the catalog target group; the target group forwards to the catalog ECS task; the task handles `/v1/products?limit=1`.
- **"WAF critical rule prefix is `/v1/payments` default (`critical_route_prefix`)."** — the WAF critical-route rate rule has a `scope_down_statement` with `byte_match_statement` `search_string = critical_route_prefix` (default `/v1/payments`). Only requests whose path starts with `/v1/payments` are subject to the tighter WAF rate limit (200 per 300s by default). **Why the audit correction changed this from `/api/payment/`:** the original WAF rule matched `/api/payment/`, but the actual request path is `/v1/payments/...`. If the WAF rule still matched `/api/payment/`, it would not block any payment requests (they would 404 at the ALB before reaching WAF's critical rule). The fix: `critical_route_prefix` default changed to `/v1/payments`.

**Why this contract is a separate section instead of being scattered:** because it is the single most important **cross-cutting** property of the deployment. It affects the ALB (listener rules), the API Gateway (route key), and the WAF (critical rule). Having it in one place lets a learner verify all three consistently. A 5-year-old version: "all the signposts in the mall must use the same shop names — the reception desk, the airport checkpoint, and the crowd counter all have to know the shop is called `/v1/payments`, not `/api/payment`."

---

## Obtain an approved Keycloak test token safely (template — NOT executed while creating this guide)

Use an approved Keycloak test client/user and keep secrets in shell variables from your secure approved source; never paste token/secret into evidence. Example for client-credentials token (replace placeholders; optional claim decode prints only safe metadata):
```bash
TOKEN_ENDPOINT="https://<approved-keycloak-host>/realms/<approved-realm>/protocol/openid-connect/token"
CLIENT_ID="<approved-test-client-id>"
CLIENT_SECRET="<approved-test-client-secret-from-secure-store>"
TOKEN="$(curl -sS -X POST "$TOKEN_ENDPOINT" \
  -H 'Content-Type: application/x-www-form-urlencoded' \
  --data-urlencode "grant_type=client_credentials" \
  --data-urlencode "client_id=$CLIENT_ID" \
  --data-urlencode "client_secret=$CLIENT_SECRET" \
  | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')"
if [ -z "$TOKEN" ]; then echo "FAILED to obtain token (check client/secret/audience)" >&2; fi
python3 - "$TOKEN" <<'PY'
import base64, json, sys
token=sys.argv[1]
payload=token.split('.')[1]
payload += '=' * (-len(payload) % 4)
claims=json.loads(base64.urlsafe_b64decode(payload))
print({k: claims.get(k) for k in ['iss','aud','azp','scope','exp']})
PY
unset CLIENT_SECRET
```
For a user/password test token, use `grant_type=password` with an approved test user (never real customer credentials); for BFF/browser flows use reference 40 flow. If Keycloak returns `invalid_client`/`unauthorized_client`, verify the client exists, secret matches, service account/client roles and audience mapper are configured in Keycloak (external prerequisite, reference 46 step 7/62).

#### Added explanation of the Keycloak token template (line by line)

**Why this template exists:** the smoke tests in section A/B need a valid JWT to prove the "valid token reaches the service" case. The token must be obtained from Keycloak (the OAuth2/OIDC issuer). This template shows the **client-credentials** flow (client ID + secret → token), which is the simplest for a test. It is a **template** — it was not executed during reference 47 authoring. A learner runs it after approval, with real Keycloak credentials.

**Line-by-line:**

- **`TOKEN_ENDPOINT="https://<approved-keycloak-host>/realms/<approved-realm>/protocol/openid-connect/token"`** — the Keycloak token endpoint URL. **The path pattern is standard:** `https://<host>/realms/<realm>/protocol/openid-connect/token`. Every Keycloak realm exposes this endpoint. **`<approved-keycloak-host>` and `<approved-realm>`** are placeholders the learner replaces.
- **`CLIENT_ID="<approved-test-client-id>"`** — the OAuth2 client ID. Must be a client that exists in the Keycloak realm and has the right roles/scopes. **Why a "test" client:** do not use a production client's ID; the test client should have minimal privileges.
- **`CLIENT_SECRET="<approved-test-client-secret-from-secure-store>"`** — the client secret. **"from-secure-store"** — the learner retrieves it from a secure store (e.g., their password manager or the approved Secrets Manager entry), not from the doc. The doc never contains the actual secret.
- **`TOKEN="$(curl -sS -X POST "$TOKEN_ENDPOINT" -H 'Content-Type: application/x-www-form-urlencoded' --data-urlencode "grant_type=client_credentials" --data-urlencode "client_id=$CLIENT_ID" --data-urlencode "client_secret=$CLIENT_SECRET" | python3 -c 'import json,sys; print(json.load(sys.stdin).get("access_token",""))')"`** — the token request:
  - **`-X POST`** — HTTP POST (the token endpoint requires POST).
  - **`-H 'Content-Type: application/x-www-form-urlencoded'`** — OAuth2 token endpoints require form-encoded body.
  - **`--data-urlencode "grant_type=client_credentials"`** — the grant type. `client_credentials` means "I am the client; give me a token for my service account". The alternative is `password` (user credentials) or `authorization_code` (browser flow).
  - **`--data-urlencode "client_id=$CLIENT_ID"`** and **`"client_secret=$CLIENT_SECRET"`** — the client's credentials. The `--data-urlencode` flag URL-encodes the values (important if the secret contains `+`, `/`, `=`).
  - **The pipeline into `python3`:** the curl output is JSON; the python one-liner parses it with `json.load`, extracts the `access_token` field, and prints it. **`"$(...)"`** captures the printed token into the `TOKEN` variable. **Why not use `jq`:** `jq` is not always installed; Python 3 is more portable. The one-liner is a pure-stdlib fallback.
- **`if [ -z "$TOKEN" ]; then echo "FAILED to obtain token (check client/secret/audience)" >&2; fi`** — checks if the token is empty. **If empty:** the token request failed (bad client ID, bad secret, wrong realm, network issue). **The `>&2`** sends the message to stderr (not stdout), so a learner piping the output of this script into a file does not accidentally include the error message in the "token" file. **Why "audience" in the error message:** a common failure mode is "the client exists but the token does not include the right audience" (the client is missing an audience mapper). The error message hints at that.
- **The Python claim-decode block:**
  - **`import base64, json, sys`** — imports for JWT decoding (base64url) and JSON parsing.
  - **`token=sys.argv[1]`** — the token passed as the first command-line argument (from `"$TOKEN"`).
  - **`payload=token.split('.')[1]`** — the JWT has three dot-separated parts: header (`.0`), payload (`.1`), signature (`.2`). We decode the payload (the claims).
  - **`payload += '=' * (-len(payload) % 4)`** — base64url padding. JWT payloads are base64url-encoded **without** padding; `base64.urlsafe_b64decode` requires padding to be a multiple of 4. This line adds the correct number of `=` characters. **The math:** `(-len(payload) % 4)` — if the payload length mod 4 is 0, adds 0; if 1, adds 3; if 2, adds 2; if 3, adds 1. This is the standard JWT padding trick.
  - **`claims=json.loads(base64.urlsafe_b64decode(payload))`** — decodes the payload to a JSON object (the claims).
  - **`print({k: claims.get(k) for k in ['iss','aud','azp','scope','exp']})`** — prints a dict with **only the safe metadata claims**:
    - `iss` — issuer (should match the Keycloak realm URL).
    - `aud` — audience (should include `ecommerce-api` or the approved audience).
    - `azp` — authorized party (the client ID that requested the token).
    - `scope` — the granted scopes (should include the scopes the service expects).
    - `exp` — expiration time (Unix epoch; should be in the future).
    **Why only these 5:** they are safe to print (no PII, no secrets). The full claims may include email, user ID, or other identifying info — not printed.
- **`unset CLIENT_SECRET`** — removes the client secret from the shell environment. **Why:** the secret is in `$CLIENT_SECRET`; if the learner later runs a command that dumps the environment (`env`, `printenv`), the secret would be visible. Unsetting it after use is defense-in-depth.

**The two closing paragraphs:**
- **"For a user/password test token, use `grant_type=password` with an approved test user (never real customer credentials); for BFF/browser flows use reference 40 flow."** — the alternatives:
  - **`grant_type=password`** — user credentials flow. Use an **approved test user**, not a real customer. **Why "never real customer credentials":** using real customer credentials in a test script (a) requires knowing the password (bad practice), (b) puts the password in your shell history, (c) risks credential leak. Test users are disposable.
  - **"BFF/browser flows"** — the `authorization_code` grant (user logs in via browser, gets a code, exchanges for token). Reference 40 covers the BFF/browser flow.
- **"If Keycloak returns `invalid_client`/`unauthorized_client`, verify the client exists, secret matches, service account/client roles and audience mapper are configured in Keycloak (external prerequisite, reference 46 step 7/62)."** — the common Keycloak errors:
  - **`invalid_client`** — the client ID does not exist, or the client is disabled, or the secret is wrong.
  - **`unauthorized_client`** — the client exists but does not have permission for the requested grant type (e.g., a public client cannot use `client_credentials`).
  - **"service account/client roles"** — a `client_credentials` client must have a "service account" enabled in Keycloak (the service account is the "user" that the client acts as). It also needs "client roles" for the scopes it will request.
  - **"audience mapper"** — a Keycloak client must have an "audience mapper" configured to include `ecommerce-api` in the `aud` claim of tokens. Without it, the edge's JWT authorizer rejects the token ("invalid audience").
  - **"external prerequisite, reference 46 step 7/62"** — the Keycloak client/role/mapper setup is external to Terraform. Reference 46 step 7 covers the setup; reference 62 (Confluent Cloud lab) may have a similar Keycloak setup. **This is not something reference 47 fixes** — it is a prerequisite.

**Why this template is in reference 47:** because the smoke tests need a token, and the token must be obtained safely (without leaking the secret into evidence or shell history). The template shows the safe way. A 5-year-old version: "to enter the mall, you need a wristband from the wristband factory. Here is the note that says how to ask for one without writing down the factory's secret password on your hand."

---

## Smoke HTTP, JWT and 429 checks (live commands — NOT executed while creating this guide)

> Run only after approved deployment and with an approved test user/token in an approved environment. Prefer read-only GET endpoints; do not create/delete business data. Replace `<approved-payment-id>` with a safe read path/id or any path under `/v1/payments` for WAF testing (WAF blocks before app). Keep requests small; stop burst tests immediately. Never paste tokens into evidence/logs.

### A. Full edge profile (API Gateway HTTP API + VPC link v2 + internal ALB)

```bash
EDGE_URL="$(cd 05_INFRASTRUCTURE/terraform/environments/aws-dev && terraform output -raw edge_api_invoke_url)"
EDGE_URL="${EDGE_URL%/}"
case "$EDGE_URL" in https://*.execute-api.*.amazonaws.com) echo "edge url shape OK";; *) echo "check edge_api_invoke_url";; esac
# 1) Unauthenticated health through API GW -> VPC link -> internal ALB fixed 200:
curl -sS -i "$EDGE_URL/health"
# 2) Missing token must be rejected by JWT authorizer (401/403), not reach backend:
curl -sS -i "$EDGE_URL/v1/products?limit=1" | head -n 20
# 3) With an approved Keycloak token for correct audience:
TOKEN="<approved-access-token>"
curl -sS -i "$EDGE_URL/v1/products?limit=1" -H "Authorization: Bearer $TOKEN" | head -n 30
# 4) Wrong-audience or expired/invalid token must be rejected (401/403):
BAD_TOKEN="<approved-wrong-audience-or-expired-test-token>"
curl -sS -i "$EDGE_URL/v1/products?limit=1" -H "Authorization: Bearer $BAD_TOKEN" | head -n 20
unset TOKEN BAD_TOKEN
```
**Expected:** `/health` 200 JSON `{"status":"ok","surface":"internal-alb"}`; no token 401/403; valid token reaches catalog (`GET /v1/products?limit=1` returns a product page JSON 200 or an application error only if catalog dependencies are misconfigured; 401/403/5xx is not success); wrong audience 401/403; response does not leak stack traces/tokens. **Errors:** `/health` 404/502/503 = internal ALB rule/target health/VPC link issue; no-token 200 = authorizer route missing (security FAIL); valid token 401 = issuer/audience/token mismatch; valid token 404 = path/route/controller mismatch (check you used `/v1/products`, not `/api/...`); 403 from WAF = rate/IP/managed rule block (inspect WAF sampled requests).

#### Added explanation of Smoke HTTP Section A (line by line, then why)

**Why section A is the main smoke test:** it is the one that exercises the **full edge profile** path — API Gateway → VPC link → internal ALB → ECS task. If this works end-to-end, the deployment is functionally proven. If it fails at any step, the error message tells you which layer failed. A 5-year-old version: "you ring the doorbell four times: once without a wristband (should say no), once with a valid wristband (should say yes), once with a fake wristband (should say no), and once at the 'we are open' sign (should say yes)."

**Line-by-line:**

- **`EDGE_URL="$(cd 05_INFRASTRUCTURE/terraform/environments/aws-dev && terraform output -raw edge_api_invoke_url)"`** — reads the `edge_api_invoke_url` output from the Terraform environment root. **`terraform output -raw`** — the `-raw` flag prints just the value (no quotes, no key), which is what you want to assign to a variable. **`$(cd ... && terraform output ...)`** — runs `terraform output` from the correct directory (where the backend config lives). **Why `raw`:** the default output format is `"key" = "value"`; `-raw` gives just the value.
- **`EDGE_URL="${EDGE_URL%/}"`** — strips a trailing slash from the URL. **Why:** the URL from `terraform output` might end with `/` (it usually does, since the stage invoke URL is `https://<api-id>.execute-api.<region>.amazonaws.com/<stage>/`). Stripping it ensures `$EDGE_URL/health` becomes `https://.../health`, not `https://...//health`. **The `${VAR%/}`** is bash parameter expansion: "remove the pattern `%` (a single trailing `/`) from the end". If no trailing slash, it is a no-op.
- **`case "$EDGE_URL" in https://*.execute-api.*.amazonaws.com) echo "edge url shape OK";; *) echo "check edge_api_invoke_url";; esac`** — sanity check the URL shape. **The pattern** `https://*.execute-api.*.amazonaws.com` matches the API Gateway endpoint format (`<api-id>.execute-api.<region>.amazonaws.com`). If it matches, print "edge url shape OK"; else print "check edge_api_invoke_url". **Why this check:** if the URL is malformed (e.g., missing protocol, wrong shape), the curl requests would fail with confusing errors. Catching it upfront makes debugging easier. **What "check edge_api_invoke_url" means:** the URL is not the expected shape — maybe `enable_edge_full_profile=false` (so the output is null), or the apply failed, or the output is from a different environment.
- **`# 1) Unauthenticated health through API GW -> VPC link -> internal ALB fixed 200:`** — comment naming the purpose of the first test.
- **`curl -sS -i "$EDGE_URL/health"`** — the first test: `GET /health` without any token. **`-sS`** — silent but show errors (`-s` silent, `-S` show errors — this combo prints nothing on success, prints errors on failure). **`-i`** — include response headers in output. **`"$EDGE_URL/health"`** — the URL with `/health` appended. **Expected output:** `HTTP/2 200` then headers, then the JSON body `{"status":"ok","surface":"internal-alb"}`. **Why "unauth":** the `/health` route has authorization `NONE`. If it returned 401/403, the route would be misconfigured (the authorizer is blocking it).
- **`# 2) Missing token must be rejected by JWT authorizer (401/403), not reach backend:`** — comment.
- **`curl -sS -i "$EDGE_URL/v1/products?limit=1" | head -n 20`** — the second test: `GET /v1/products?limit=1` **without** a token. **Expected:** HTTP 401 or 403 (from the JWT authorizer). **Why `| head -n 20`:** limits output to 20 lines (headers + start of body). **Why 401 vs 403:** 401 = unauthorized (no valid token); 403 = forbidden (valid token but not authorized). For a missing token, 401 is typical. **If 200:** the JWT authorizer is not enforcing — **critical security FAIL**. **If 404:** the `/v1/products` route is not defined (check the route key on the edge). **If 502/503:** the API Gateway could not reach the internal ALB (VPC link or ALB issue).
- **`# 3) With an approved Keycloak token for correct audience:`** — comment.
- **`TOKEN="<approved-access-token>"`** — placeholder for the valid token. **`<approved-access-token>`** — the learner pastes a real token here (from section "Obtain an approved Keycloak test token"). **Why the placeholder:** the doc never contains the actual token; the learner fills it in.
- **`curl -sS -i "$EDGE_URL/v1/products?limit=1" -H "Authorization: Bearer $TOKEN" | head -n 30`** — the third test: same request **with** the token in the `Authorization` header. **The header format `Authorization: Bearer $TOKEN`** — the standard OAuth2 bearer token format. **Expected:** HTTP 200 with a product page JSON response. **What "a product page JSON response" looks like:** depends on the catalog service's DTO. For the default seed data, something like `{"items": [...], "total": N, "limit": 1, "offset": 0}`. **What is not success:** 401 (token rejected — wrong issuer/audience or expired), 403 (token valid but not authorized — wrong scope or WAF block), 404 (path mismatch — check `/v1/products` vs `/api/...`), 5xx (backend error — check service logs). **Why `head -n 30`:** product pages can be large; 30 lines is enough to see the status and the start of the response.
- **`# 4) Wrong-audience or expired/invalid token must be rejected (401/403):`** — comment.
- **`BAD_TOKEN="<approved-wrong-audience-or-expired-test-token>"`** — placeholder for an invalid token. **`<approved-wrong-audience-or-expired-test-token>`** — a token from a different Keycloak client (wrong audience), or an expired token, or a garbage string. **Why "approved":** using a token from a different client in the same Keycloak realm is the standard way to test the audience check. A learner needs to create this token from a different client (or wait for a token to expire).
- **`curl -sS -i "$EDGE_URL/v1/products?limit=1" -H "Authorization: Bearer $BAD_TOKEN" | head -n 20`** — the fourth test: same request **with** the invalid token. **Expected:** HTTP 401 or 403 (from the JWT authorizer). **If 200:** the audience check is not working — **critical security FAIL** (a token from any client could access the API). **If 401/403:** the audience check works.
- **`unset TOKEN BAD_TOKEN`** — removes the tokens from the shell. **Why:** the tokens are in `$TOKEN` and `$BAD_TOKEN`; a later `env` command would expose them. Defense-in-depth.

**"Expected" lines:**
- **"`/health` 200 JSON `{"status":"ok","surface":"internal-alb"}`"** — the fixed 200 from the internal ALB `/health` rule.
- **"no token 401/403"** — the JWT authorizer rejects unauthenticated requests.
- **"valid token reaches catalog (`GET /v1/products?limit=1` returns a product page JSON 200 or an application error only if catalog dependencies are misconfigured; 401/403/5xx is not success)"** — the valid token path. **"Application error"** means a business-logic error (e.g., 400 invalid query param), not an auth failure or server error. **401/403/5xx is not success** — these are failures (auth or backend). **Why "catalog dependencies misconfigured":** even a valid token might return 500 if the catalog's DynamoDB call fails (e.g., the table is missing). The smoke test is testing the auth path; a backend dependency error is a separate finding from a different area (DynamoDB or IAM).
- **"wrong audience 401/403"** — the audience check works.
- **"response does not leak stack traces/tokens"** — the response body should not contain a stack trace (which reveals internals), a token (which would be a leak), or a password. **Why this check:** a backend misconfiguration might return a Spring Boot error page with a stack trace; that leaks implementation details. A well-configured Spring Boot returns a minimal error DTO. A leaked token in the response would be a catastrophic security issue.

**"Errors" lines:**
- **"`/health` 404/502/503 = internal ALB rule/target health/VPC link issue"** — a 404 means the internal ALB's `/health` rule is missing (check the ALB listener rules); 502/503 means the VPC link cannot reach the internal ALB (VPC link not available) or the ALB is misconfigured.
- **"no-token 200 = authorizer route missing (security FAIL)"** — the main route should be JWT-protected. If a request without a token returns 200, the authorizer is not enforcing. Critical FAIL.
- **"valid token 401 = issuer/audience/token mismatch"** — the token is rejected. Causes: issuer URL mismatch (Keycloak realm URL does not match the authorizer's issuer), audience mismatch (`aud` claim does not include `ecommerce-api`), expired token, or invalid signature (Keycloak's JWKS endpoint not reachable by API Gateway).
- **"valid token 404 = path/route/controller mismatch (check you used `/v1/products`, not `/api/...`)"** — the token is valid but the path does not exist. The most common cause is using `/api/products` (the pre-audit-correction path) instead of `/v1/products`. **Fix:** use the correct path.
- **"403 from WAF = rate/IP/managed rule block (inspect WAF sampled requests)"** — a 403 (not 429) from the edge could be a WAF block (managed rules blocked the request, or IP blocklist). **Why 403 not 429:** the WAF rate rule returns 429 (`rate_limited` JSON); the managed common rules return 403 (default block response). **"Inspect WAF sampled requests"** — the WAF Console → Web ACL → Sampled requests shows the recent blocked requests and which rule blocked them. **What "managed rule block" looks like:** the request triggered `AWSManagedRulesCommonRuleSet` (e.g., a URL with suspicious characters). **Fix:** check the request payload — is it intentionally malformed? If not, the rule might be over-aggressive.

**Why section A stops here (and B/C are in Turn 5):** section A covers the full edge profile; section B covers the public ALB profile (a different path); section C covers the rate-limit tests (which are interactive and only run with approval). Each is a distinct sub-section with its own commands and expectations. To keep this turn's output manageable, sections B and C will be delivered in Turn 5.

---

**End of Turn 4 of 6.**

**Next turn (Turn 5 of 6) will continue with:**
- **Smoke HTTP section B — Public ALB minimal profile** — full original text + line-by-line explanation
- **Smoke HTTP section C — Rate limit / 429 checks (both options)** — full original text + line-by-line explanation
- **Troubleshooting matrix (12 rows)** — full original text + per-row explanation
- **Evidence, cost and teardown gate** — full original text + line-by-line explanation
- **File tree (reference 47 local artifacts)** — full original text + explanation
- **Complete file-purpose table (6 rows)** + "what breaks if deleted" table
- **Applied changes and exact locations (line-accurate audit)** — full original text + explanation
- **Dependencies and configurations** — full original text + explanation

No original line from reference 47 has been removed in Turns 1–4. The coverage checklist at the top of Turn 1 tracks every section and its turn. Files 1–5 will be delivered in Turn 6 with full line-by-line explanations.