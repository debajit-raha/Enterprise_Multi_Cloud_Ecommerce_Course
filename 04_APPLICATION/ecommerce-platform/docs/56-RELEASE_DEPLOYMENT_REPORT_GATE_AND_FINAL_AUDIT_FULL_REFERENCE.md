# 56 — Release/Deployment Report Gate and Final Audit: Evidence Policy, CI/CD Guardrails, Immutable Digest Promotion and Full Reference

> **Reference order:** numbered reference `56` in strict canonical order immediately after reference `55`; references `01`–`55` and optional `51A` are preserved.
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md`
> **Service/scope:** release/deployment report gate, workflow audit, immutable-digest promotion/deploy/rollback helpers, post-deploy smoke verifier and GitHub Actions CI/CD workflows under `04_APPLICATION/ecommerce-platform/platform/release-gate/` and `.github/workflows/`.
> **Environments:** local/offline gate and workflow audit; **no AWS/Azure/GCP cloud call, ECR push, ECS update, OIDC login, deployment, rollback, teardown or live smoke executed**.
> **Document status:** **IMPLEMENTED AND VALIDATED LOCALLY/OFFLINE ON 2026-12-19.** Python `3.12.12` **17 tests OK**; workflow audit passed for pinned/OIDC/manual-environment/rollback policy; synthetic gate-contract PASS fixture self-test passed under explicit test-fixture mode; honest local-readiness bundle returned **FAILED / deployment_blocked true** for all 19 `NOT_EXECUTED` categories; scanner/secret gates passed; reference validator confirmed **21/21 exact full-file sections**, 10 numbered Mermaid diagrams, policy/fixtures/workflows/map invariants. **Every cloud deployment/release action is `NOT EXECUTED`.**
> **Applied in actual repository:** **LOCAL RELEASE-GATE CODE/POLICY/FIXTURES/TESTS/SCRIPTS, UPDATED CI WORKFLOW, NEW MANUAL RELEASE WORKFLOW, README AND DOC CREATED AND LOCALLY/OFFLINE VALIDATED; NO CLOUD RELEASE, DEPLOYMENT, ROLLBACK OR PIPELINE EVIDENCE EXECUTION.**
> **Predecessor reference:** `55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md` (local/real-loopback validated; all cloud/paid performance lab actions NOT EXECUTED).
> **Canonical successor in numbered queue:** `57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md` (reference `57`, not yet created).
> **Governing contracts:** `MASTER_BLUEPRINT_ADDENDUM_v1.1.md` §6 (coverage/CI-CD policy), `02_ARCHITECTURE/OPEN_DECISIONS_RESOLUTION.md` D-052 (GitHub Actions required checks + manual environment approval), D-038 SLO approval and `09_PROMPTS/12_INDEPENDENT_RELEASE_AUDIT_PROMPT.md` (audit must not self-approve; request human approval).
> **Future apply/release instruction:** when the learner later asks to complete and apply this release after AWS setup, follow the serial evidence/approval/deploy/smoke/rollback/final-report procedure in this document in order, validate and test every step with real output, and update this specific `.md` file only after real execution. Until then every cloud deployment/release line remains **NOT EXECUTED**.

## Clear classification

- **IMPLEMENTED AND EXECUTED LOCALLY/OFFLINE IN THIS SLICE:**
  - Release gate policy `config/release_gate_policy.json` with **19 mandatory categories**, partitioned into **16 pre-deploy** and **3 post-deploy** (`deployment_smoke`, `teardown_residual`, `rollback_evidence`), coverage target 100% for hand-written business/security decision logic with documented per-file exceptions, four forbidden claim flags, pinned-action and workflow guardrails.
  - Core gate `src/release_gate/gate.py`: validates `pipeline_executed` evidence, release metadata, exact required category set, duplicates/missing/unknown checks, PASS-only status, actual command/exit_code 0/RFC3339 timestamp/non-negative duration/SHA-256 evidence digest; special guards for coverage exceptions, OpenAPI/AsyncAPI/JSON Schema validation, security/IDOR/auth, chaos/failure injection, black-box, load/SLO, PQC labels, multicloud portability, immutable digest promotion, deployment smoke, teardown/residual with billing-lag disclosure, rollback evidence; reports `gate_result PASS/FAILED`, `deployment_blocked`, `human_approval_required true`, `release_approval NOT_APPROVED_BY_GATE`. It never outputs APPROVED or RELEASED.
  - Workflow audit `src/release_gate/workflow_audit.py` using PyYAML 6.0.3: external actions must be pinned to 40-character commit SHAs; no static AWS access/secret/session key variables, `pull_request_target` or write-all permissions; release workflow requires `workflow_dispatch`, OIDC `id-token: write`, protected `environment`, `aws-actions/configure-aws-credentials` with variable-backed `role-to-assume`/`aws-region`, artifact upload/download, report generation, promotion verification, deploy/rollback helper, post-deploy smoke and explicit failure rollback.
  - Updated `.github/workflows/ci.yml` with pinned checkout/setup-java/setup-python commit SHAs, least permissions, release-gate workflow audit/scanner/tests, plus existing wrapper/build/contract/saga/secret-scan checks. New `.github/workflows/release-deploy.yml` with gate job + manual protected-environment deploy job using OIDC, immutable digest, post-deploy smoke and failure rollback.
  - Evidence tooling: `scripts/run_and_record.py` executes real commands and records actual output/exit/duration/log SHA-256; `scripts/generate_deployment_report.py` emits JSON/Markdown and exits non-zero unless PASS; `scripts/verify_promotion.py` checks report/bundle digest + exact git SHA/digest/environment + non-synthetic; `scripts/deploy_release.py` default offline plan and approval-gated immutable-ECS-digest deploy/rollback helper; `scripts/verify_post_deploy.py` approved-URL GET smoke verifier.
  - Fixtures: `complete_pass_bundle.json` is explicitly `synthetic_test_fixture` for gate self-tests only and rejected as release evidence without `--allow-test-fixture`; `local_readiness_bundle.json` is honest all-19-`NOT_EXECUTED` local readiness snapshot.
  - 17 offline tests in `tests/test_release_gate.py` covering policy/stage partition, synthetic fixture restriction, PASS/FAILED/blocked, FAIL/SKIPPED/missing/duplicate, malformed evidence, coverage 100%/documented exceptions, forbidden claims/PQC/multicloud/digest/rollback, pre-deploy pending post categories, workflow audit positive/negative, real `run_and_record`, promotion consistency, fake-aws deploy/rollback, and loopback post-deploy smoke.
  - Offline guards: `scripts/scan_project.py`, `scripts/validate_workflows.py`, `scripts/run-local-validation.sh`, `scripts/verify_reference_56.py`, `README.md`, and this full reference with 21 exact full-file sections and 10 numbered high-contrast Mermaid diagrams.
- **EXECUTED LOCALLY/OFFLINE (proven):**
  - Python `3.12.12`: **17 tests OK** (including real `run_and_record` command execution, fake `aws` executable deployment/rollback orchestration, and loopback HTTP smoke test).
  - Workflow audit: **passed** for `ci.yml` + `release-deploy.yml`; all external actions pinned to verified commit SHAs; OIDC/manual environment/rollback policy validated.
  - Gate self-test: `complete_pass_bundle.json` with `--allow-test-fixture` returned **PASS** with `test_fixture_mode: true`, `human_approval_required: true`, `release_approval: NOT_APPROVED_BY_GATE`, all 19 categories PASS, workflow audit passed (synthetic contract test only — never release evidence).
  - Honest local readiness: `local_readiness_bundle.json` returned **FAILED**, `deployment_blocked: true`, all 19 categories `NOT_EXECUTED`, at least 19 blocking reasons.
  - Scanner clean (19 text files scanned across package/workflows), existing secret-scan gates passed; reference validator confirmed 21/21 exact full-file sections, 10 Mermaid diagrams, policy/fixture/workflow/deploy/smoke guards, no cache/evidence residue and map row `56`/pointer `57`; `mmdc` rendered 10/10 diagrams into temporary output.
- **DOCUMENTED PROCEDURES — NOT EXECUTED AGAINST AWS/GITHUB CLOUD (require separate explicit approval):**
  - No GitHub Actions run, workflow dispatch, artifact upload/download, GitHub protected environment reviewer approval, OIDC token exchange, AWS STS call, ECR push/pull, ECS task definition registration/update, ALB/edge smoke, rollback in cloud, teardown/residual check, budget/cost query or external network call was executed.
  - No real full Java/Gradle build, full E2E/Testcontainers suite, JaCoCo coverage gate, PQC lab, multicloud cloud lab or load/SLO cloud run was executed in this reference 56 turn; those must be recorded as real pipeline evidence using `run_and_record.py` or an equivalent approved CI pipeline before a release gate can PASS.
  - No production release was approved or released. `human_approval_required` remains true; no gate status is APPROVED or RELEASED.
- **BRUTAL HONESTY — WHAT THIS SLICE DOES NOT PROVE:**
  - Local tests with a fake `aws` executable prove the deploy/rollback helper's command construction, fail-closed approval checks, digest selection, evidence writing and rollback path logic only. They do **not** prove real AWS IAM/OIDC trust, ECS task definition validity in the real account, ECR permissions, ALB/edge health, service stability, rollback timing or cloud cost.
  - `complete_pass_bundle.json` is synthetic test data; its commands/digests are **not** executed release evidence. The real repository readiness snapshot is blocked; do not present synthetic PASS as a release.
  - CI/release workflows are static-validated locally (YAML parse, pinned SHA patterns, policy tokens/negative tests) and **not executed by GitHub Actions**. The workflows assume the app repository root is the GitHub checkout root; if the workspace root is checked out, `working-directory` must be adjusted in a reviewed change. Protected environment reviewers/variables/secrets and OIDC trust policy must be configured by a human in GitHub/AWS before use.
  - `verify_post_deploy.py` checks only explicitly supplied health URLs; it is not full user-journey/security/black-box E2E and cannot prove complete service correctness or zero cost.
  - No cloud teardown/residual execution, billing check, recovery-window check or cost evidence exists; **zero cost is never claimed**. No feature parity, cross-cloud equivalence or end-to-end quantum-safe claim is made.
  - `deploy_release.py --apply/--rollback` are implemented but only tested with a fake CLI; real cloud apply must be reviewed against actual reference 45/46 runtime stack outputs, task definition container names, account/region/budget approval and rollback target before use.
- **Removed files:** None.

## Start here

**Story in plain words (the airport departure board and the final gate agent):** Imagine a school trip at an airport. The **departure board** is the automated deployment report gate. Every required row on the board — paperwork, tickets, safety checks, baggage scan, weather clearance, emergency return plan — must show a real **PASS** backed by an actual receipt (executed command, exit code 0, time, SHA-256 digest of the command log). If even one row is **FAIL**, **SKIPPED**, **NOT_EXECUTED**, missing, duplicated or malformed, the board turns red, says **FAILED**, and the boarding bridge is locked (`deployment_blocked: true`). A row cannot be green just because someone wrote "looks fine"; the evidence must come from a real executed pipeline check.

There are two honest kinds of training tickets in the repo. The **practice ticket** (`complete_pass_bundle.json`) is stamped **synthetic_test_fixture**. It exists only so the gate's PASS logic can be tested with `--allow-test-fixture`; it is deliberately rejected as real release evidence. The **real board today** (`local_readiness_bundle.json`) honestly shows every row as `NOT_EXECUTED` because the full CI/cloud deployment evidence has not been run in this local turn. The gate returns FAILED and keeps the bridge locked, which is exactly correct.

Even when every row is green, the gate **never stamps APPROVED or RELEASED**. It prints `human_approval_required: true` and `release_approval: NOT_APPROVED_BY_GATE`. A human gate agent (GitHub protected `environment` reviewer) must still sign off. The deployment job then uses a **temporary OIDC badge** (GitHub OIDC → AWS role, no stored access/secret keys) to enter the secure area. It checks that the parcel is sealed with an **immutable digest** (`repo@sha256:...`), not a reusable mutable tag like `latest`. The deploy helper registers a task definition pointing at that exact digest, updates ECS with circuit-breaker rollback, and waits for stability. If post-deploy smoke fails, the **return belt** (rollback helper) restores the previous task definitions and writes rollback evidence. Finally the report must include all 19 categories including deployment smoke, teardown/residual (with billing-lag disclosure and `zero_cost_claimed: false`) and rollback evidence. No cloud flight has actually departed in this local turn: **every cloud deployment/release action is NOT EXECUTED**.

The **CI/CD rulebook** comes from D-052 and the addendum: GitHub Actions with required checks (format, compile, unit, component, contract, schema compatibility, Terraform fmt/validate/test/plan, policy/security scan), manual environment approval, pinned actions, OIDC federation to AWS with no static keys, immutable artifact/digest promotion, post-deploy verification and rollback. Coverage target is 100% for hand-written business/security decision logic, with documented per-file exceptions if any; skipped coverage never passes. Every claim is evidence-first: no fake cloud claims, no parity/cross-cloud equivalence claims, no zero-cost claim.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| Departure board with every required row | `release_gate_policy.json` 19 mandatory categories and PASS-only rule | Makes every required category visible and blocking. | A missing/forgotten check slips through and a broken release deploys. |
| Real receipt for every green row | Executed command, exit_code 0, timestamp, duration, evidence SHA-256 | Prevents "trust me" green rows; evidence is traceable. | Fake or unverifiable PASS claims. |
| Practice ticket marked training-only | `synthetic_test_fixture` fixture rejected without explicit self-test flag | Lets gate logic be tested without becoming release evidence. | Synthetic fixture misused as real release approval. |
| Honest red board today | `local_readiness_bundle.json` all 19 `NOT_EXECUTED` -> FAILED | Shows what has not been executed and blocks deployment. | Pretending the release is ready before pipeline/cloud evidence exists. |
| Human gate agent signature | GitHub protected `environment` manual approval + `human_approval_required: true` | Adds human review/approval beyond automated checks. | Automation silently approves/releases a risky change. |
| Temporary OIDC visitor badge | GitHub Actions `id-token: write` + `aws-actions/configure-aws-credentials` role assumption | Short-lived federated AWS credentials, no stored keys. | Long-lived static AWS keys leak or stay valid too long. |
| Sealed parcel ID | Immutable `repo@sha256:<digest>` promotion + promotion verifier | Deploys exact artifact that passed gates. | Mutable tag swaps behavior between gate and deploy. |
| Return belt | ECS circuit breaker + rollback helper + rollback evidence | Restores previous task definitions on failed deploy/smoke. | Bad release remains live with no recovery proof. |
| Clean-up and meter receipt | Teardown/residual evidence with billing-lag disclosure and zero-cost false | Records cleanup/residual truthfully. | Orphaned resources/cost or false zero-cost claim. |
| Different gates/rules across airports | No feature parity / cross-cloud equivalence / end-to-end PQC claims | Keeps scope and evidence honest. | Misleading security/portability claims. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---:|---|---|---|
| 1 | Read `config/release_gate_policy.json`, `README.md`, this document, and `.github/workflows/{ci,release-deploy}.yml`. | Establishes 19 mandatory categories, pre/post split, PASS-only rule, workflow/OIDC/approval/rollback policy and honest limits. | Policy lists 19 unique categories: 16 pre-deploy + 3 post-deploy; workflow audit tokens present. |
| 2 | From workspace root run `bash 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/run-local-validation.sh`. | One reproducible gate runs syntax, YAML parse, scanner, 17 tests, workflow audit, synthetic PASS self-test, honest blocked readiness, secret scans and doc validator. | Exit `0`; all 8 stages print pass; synthetic PASS self-test reports `test_fixture_mode: true`; local readiness reports FAILED/blocked. |
| 3 | Run `python3 .../release-gate/scripts/validate_workflows.py`. | Confirms external actions pinned to 40-char SHAs, no static AWS credentials/unsafe triggers, OIDC/protected environment/promotion/smoke/rollback wiring. | `passed: true`, `errors: []`, workflows include `ci.yml` and `release-deploy.yml`, `cloud_actions: NOT EXECUTED`. |
| 4 | Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s .../release-gate/tests -p 'test_*.py' -v`. | Exercises gate logic, coverage/claims/digest/rollback guards, workflow audit negative cases, real `run_and_record`, fake-aws deploy/rollback, loopback smoke. | 17 tests OK; no cloud/AWS calls except fake temp `aws`. |
| 5 | Run `python3 .../generate_deployment_report.py --bundle .../fixtures/complete_pass_bundle.json --stage final --allow-test-fixture --output-json /tmp/pass.json --output-markdown /tmp/pass.md`. | Proves the PASS path with explicit test-fixture mode only. | Exit `0`; `gate_result: PASS`; `deployment_blocked: false`; `test_fixture_mode: true`; `human_approval_required: true`; `release_approval: NOT_APPROVED_BY_GATE`; 19/19 PASS; workflow audit passed. |
| 6 | Run `python3 .../generate_deployment_report.py --bundle .../fixtures/local_readiness_bundle.json --stage final`. | Proves honest current readiness blocks deployment. | Exit non-zero; `gate_result: FAILED`; `deployment_blocked: true`; all 19 `NOT_EXECUTED`; >=19 blocking reasons. |
| 7 | Inspect `run_and_record.py --init` and record commands; create real bundle only from executed pipeline checks (do not edit synthetic fixture to fake real evidence). | Real pipeline evidence must contain actual commands/exit codes/log digests. | Bundle `evidence_kind: pipeline_executed`; each check command exists and exit_code 0; logs/digests match actual run. |
| 8 | Run `verify_promotion.py` with real bundle/pre-deploy report and expected exact git SHA, digest, environment. | Ensures deploy job cannot use stale/mismatched report/artifact. | `passed: true`; report stage `pre-deploy`; no test fixture mode; digest/SHA/environment match. |
| 9 | Review `deploy_release.py` default plan output and fake-aws tests; do not run `--apply` locally. | Confirms offline plan and fail-closed approval checks without cloud call. | Plan prints services/digest with `NOT_EXECUTED_BY_PLAN`; `--apply` without `RELEASE_APPROVED=1` fails before AWS call. |
| 10 | **Cloud/GitHub only, NOT EXECUTED:** configure protected environment reviewers/variables/OIDC role and run approved CI to publish `release-evidence` artifact; dispatch `release-deploy.yml` with exact SHA/digest/run ID. | Produces real evidence and controlled manual approval path. | Real gate/approval/OIDC deploy output exists only when executed; until then **NOT EXECUTED**. |
| 11 | **Cloud only, NOT EXECUTED:** after deploy runs, execute post-deploy smoke/rollback plan/teardown-residual evidence and generate final 19-category report; if any fail, roll back and report FAILED. | Completes final release evidence and honest failure handling. | Final report PASS requires all 19 categories; no APPROVED/RELEASED by gate; zero cost never claimed. |
| 12 | **Cloud only, NOT EXECUTED:** preserve evidence, run residual/cost check and update doc 56/map row 56 with real output only. | Keeps evidence truthful and traceable. | Updated doc/map reflect actual execution; otherwise remain `NOT EXECUTED`. |

### Verification and validation checklist (executed locally/offline for reference 56)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
python3 --version
bash 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/run-local-validation.sh
python3 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/validate_workflows.py
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/release-gate/tests -p 'test_*.py' -v
python3 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/verify_reference_56.py
```

**Honest status:** executed locally/offline on 2026-12-19 with Python `3.12.12`, PyYAML `6.0.3`, stdlib HTTP/fake-aws tests and loopback smoke only. **NO AWS/Azure/GCP credentials/CLI/OIDC/ECR/ECS/cloud deployment, GitHub Actions run, cloud rollback, teardown/residual or cloud smoke was executed; full pipeline evidence is NOT EXECUTED/blocked.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 56.1 — Release gate overall architecture from evidence bundle to deployment decision

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
G1["1. Approved CI or pipeline executes real commands via run_and_record<br/>writes pipeline_executed evidence bundle with actual exit codes and digests"]:::step
    G2["2. release-deploy gate job downloads release-evidence artifact<br/>checks exact checkout commit and GitHub Actions workflow audit"]:::security
    G3["3. generate_deployment_report.py loads release_gate_policy.json<br/>evaluates 16 pre-deploy categories or all 19 final categories"]:::step
    G4["4. Any FAIL, SKIPPED, NOT_EXECUTED, missing, duplicate or malformed check<br/>sets gate_result FAILED and deployment_blocked true"]:::warn
    G5["5. All required categories PASS with valid evidence digests<br/>gate_result PASS and deployment_blocked false"]:::verify
    G6["6. Report preserves human_approval_required true and release_approval NOT_APPROVED_BY_GATE<br/>gate never outputs APPROVED or RELEASED"]:::security
    G7["7. Protected GitHub environment manual approval is required before deploy job<br/>no deployment happens without human reviewer approval"]:::security
    G8["8. verify_promotion checks bundle/report digest, git SHA, immutable image digest, environment<br/>rejects synthetic fixture or mismatched evidence"]:::verify
    G9["9. OIDC AWS credentials configure deploy job with no static keys<br/>deploy_release.py applies digest with circuit-breaker rollback"]:::data
    G10["10. Post-deploy smoke, rollback and teardown/residual evidence complete final 19-category report<br/>cloud deployment/rollback NOT EXECUTED in local validation"]:::warn
    G1 --> G2 --> G3 --> G4
    G3 --> G5 --> G6 --> G7 --> G8 --> G9 --> G10
```

### Diagram 56.2 — Mandatory 19-category evidence model split into pre-deploy and post-deploy

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
M1["1. Pre-deploy static/build: format_static_analysis, compile_unit_component, coverage"]:::step
    M2["2. Pre-deploy tests: integration, contract_schema_compatibility, full_http_flow, edge"]:::data
    M3["3. Pre-deploy security/resilience: security_idor_auth, chaos_failure_injection, black_box"]:::security
    M4["4. Pre-deploy quality/evidence: load_slo, pqc_label_evidence, multicloud_portability"]:::verify
    M5["5. Pre-deploy IaC/policy/promotion: iac_fmt_validate_test_plan, security_policy_scans, immutable_image_digest_promotion"]:::security
    M6["6. Post-deploy checks: deployment_smoke, teardown_residual, rollback_evidence"]:::warn
    M7["7. Pre-deploy gate requires first 16 categories PASS<br/>post-deploy categories report POST_DEPLOY_PENDING"]:::verify
    M8["8. Final release report requires all 19 categories PASS<br/>deployment smoke/teardown/rollback cannot be skipped"]:::security
    M9["9. Coverage target 100 percent for business/security decision lines<br/>documented per-file exceptions require file, reason, approved_by, approval_reference"]:::data
    M10["10. No cloud claim: local validation proves gate logic and honest blocked readiness only<br/>real pipeline evidence and cloud actions NOT EXECUTED"]:::warn
    M1 --> M5 --> M7
    M2 --> M7
    M3 --> M7
    M4 --> M7
    M5 --> M7
    M7 --> M8 --> M10
    M6 --> M8
    M9 --> M7
```

### Diagram 56.3 — Evidence check validation and blocking rules

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
C1["1. Bundle schema_version 1 and reference 56 checked<br/>evidence_kind must be pipeline_executed for real release"]:::security
    C2["2. Synthetic test fixture rejected unless explicit allow-test-fixture self-test<br/>test_fixture_mode reported true and never valid release evidence"]:::warn
    C3["3. Release metadata requires release_id, 40-char git_sha, sha256 digest, environment, RFC3339 created_at"]:::data
    C4["4. Four false claim flags required: zero_cost_claimed, feature_parity_claimed, cross_cloud_equivalence_claimed, end_to_end_quantum_safe_claimed"]:::security
    C5["5. Each mandatory category appears exactly once in checks<br/>unknown, duplicate, missing or non-PASS categories block"]:::step
    C6["6. PASS check needs non-empty executed command, integer exit_code 0, RFC3339 timestamp, non-negative duration"]:::verify
    C7["7. Evidence digest must be 64 lowercase hex characters capturing actual command log<br/>malformed evidence blocks deployment"]:::verify
    C8["8. Blocking reasons collected; gate_result FAILED and deployment_blocked true<br/>report written JSON/Markdown and CLI exits non-zero"]:::warn
    C9["9. All required checks valid gives gate_result PASS but human_approval_required stays true<br/>gate never marks APPROVED or RELEASED"]:::security
    C10["10. Workflow audit errors are appended to blocking reasons<br/>missing pins, static credentials or missing environment block"]:::warn
    C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7 --> C8
    C7 --> C9
    C10 --> C8
```

### Diagram 56.4 — Special category guardrails: coverage, PQC, multicloud, digest, smoke and rollback

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
S1["1. coverage: numeric percent plus exceptions; below 100 needs documented per-file exceptions"]:::data
    S2["2. contract schema: validated true; security: security_checks_passed true; chaos: failure_injection_passed true"]:::verify
    S3["3. black_box and load_slo require black_box_suite_passed and slo_passed true<br/>cloud load claim needs approved-cloud-lab environment"]:::security
    S4["4. pqc_label_evidence requires end_to_end_quantum_safe_claim false and production_pq_verified_count 0"]:::warn
    S5["5. multicloud_portability requires Azure/GCP local validated true and cloud actions NOT EXECUTED"]:::verify
    S6["6. immutable promo requires immutable true, digest and git SHA match release, no latest/mutable tag"]:::security
    S7["7. deployment_smoke requires digest and environment match release and smoke_passed true"]:::data
    S8["8. teardown_residual requires owner, billing_lag_disclosed true, residual report present and zero_cost_claimed false"]:::warn
    S9["9. rollback_evidence requires plan reviewed, rollback verified and previous immutable digest or task definition differs"]:::security
    S10["10. Any missing or wrong special detail appends blocking reason and fails gate"]:::warn
    S1 --> S10
    S2 --> S10
    S3 --> S10
    S4 --> S10
    S5 --> S10
    S6 --> S10
    S7 --> S10
    S8 --> S10
    S9 --> S10
```

### Diagram 56.5 — CI workflow with pinned actions, release-gate audit and existing build/security checks

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
W1["1. push or pull_request triggers ci.yml with permissions contents read"]:::step
    W2["2. checkout pinned commit SHA v7.0.1; setup-java pinned SHA v6.3.0; setup-python pinned SHA v6.3.0"]:::security
    W3["3. Install pinned pyyaml 6.0.3 for workflow/gate audit"]:::data
    W4["4. Run validate_workflows.py, scan_project.py and release-gate unittest suite"]:::verify
    W5["5. Run verify-wrappers.sh and build-all.sh clean build for all services"]:::step
    W6["6. Validate OpenAPI/AsyncAPI/JSON Schema contracts including schema registry lab"]:::verify
    W7["7. Verify checkout saga full HTTP flow with real local dependencies"]:::data
    W8["8. Run secret scan gate forbidding private keys/tokens/tfstate"]:::security
    W9["9. No cloud deployment, static AWS credential or write-all permission in CI workflow"]:::warn
    W10["10. Workflow parsed and audited locally; GitHub Actions pipeline itself NOT EXECUTED in local turn"]:::warn
    W1 --> W2 --> W3 --> W4 --> W5 --> W6 --> W7 --> W8 --> W9 --> W10
```

### Diagram 56.6 — release-deploy workflow gate job: artifact, report and workflow audit

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
R1["1. Human dispatches workflow_dispatch with environment, git SHA, image digest and evidence run ID"]:::step
    R2["2. Gate job checks out exact commit and verifies HEAD equals input git SHA"]:::security
    R3["3. Download release-evidence artifact from approved CI run using pinned download-artifact SHA"]:::data
    R4["4. Validate workflows audit against pinned SHAs/OIDC/manual environment/rollback policy"]:::security
    R5["5. Generate pre-deploy deployment report from evidence bundle with workflow audit"]:::verify
    R6["6. Any FAIL, SKIPPED, NOT_EXECUTED, missing or malformed pre-deploy check exits non-zero and blocks deploy job"]:::warn
    R7["7. Upload report and evidence artifact pinned upload-artifact SHA"]:::data
    R8["8. Deploy job needs gate and cannot run unless gate job succeeded"]:::security
    R9["9. No static AWS credential variables; role-to-assume and aws-region come from repository variables"]:::security
    R10["10. Gate job execution and artifact download are documented only; NOT EXECUTED locally"]:::warn
    R1 --> R2 --> R3 --> R4 --> R5 --> R6
    R5 --> R7 --> R8 --> R9 --> R10
```

### Diagram 56.7 — Protected environment manual approval, OIDC and immutable digest deployment

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
D1["1. Deploy job declares protected GitHub environment for manual reviewer approval"]:::security
    D2["2. Verify promotion checks bundle/report digest, exact git SHA, image digest and environment"]:::verify
    D3["3. OIDC configure-aws-credentials uses id-token write and role-to-assume variable; no static keys"]:::security
    D4["4. deploy_release.py plan default validates promotion and prints services/digest without AWS call"]:::step
    D5["5. apply requires RELEASE_APPROVED=1 and caller account equals approved deployment account and non-root ARN"]:::security
    D6["6. describe-services and describe-task-definition capture previous task definition and image"]:::data
    D7["7. register-task-definition sets container image to registry repo at immutable sha256 digest"]:::data
    D8["8. update-service uses circuit breaker rollback and 200/100 deployment bounds; wait services-stable"]:::security
    D9["9. Success writes deployment evidence with previous/new task definitions and digest; failure triggers rollback"]:::verify
    D10["10. Local tests use fake aws executable only; real ECS/ECR/OIDC deployment NOT EXECUTED"]:::warn
    D1 --> D2 --> D3 --> D4 --> D5 --> D6 --> D7 --> D8 --> D9 --> D10
```

### Diagram 56.8 — Post-deploy smoke, rollback and final report flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
P1["1. Deploy job runs verify_post_deploy.py against approved smoke URLs from approval"]:::step
    P2["2. Smoke probe uses HTTP GET only; expects HTTP 200 and JSON status UP or ok"]:::verify
    P3["3. Smoke failure triggers rollback step and rollback evidence record"]:::warn
    P4["4. Rollback helper restores previous task definitions and waits services-stable"]:::security
    P5["5. Rollback evidence includes previous task definition/digest and rollback_verified result"]:::data
    P6["6. Deployment evidence, smoke evidence and rollback evidence uploaded as artifact always"]:::step
    P7["7. Final report requires all 19 categories PASS including deployment_smoke, teardown_residual, rollback_evidence"]:::verify
    P8["8. Teardown/residual evidence must disclose billing lag and zero_cost_claimed false"]:::warn
    P9["9. Human reviews final report; gate never marks APPROVED or RELEASED"]:::security
    P10["10. Real post-deploy smoke/rollback/teardown are NOT EXECUTED locally"]:::warn
    P1 --> P2 --> P3
    P3 --> P4 --> P5 --> P6
    P2 --> P6 --> P7 --> P8 --> P9 --> P10
```

### Diagram 56.9 — Honesty gate: synthetic self-test fixture versus real pipeline evidence and blocked readiness

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
H1["1. complete_pass_bundle.json is synthetic_test_fixture for gate-contract tests only"]:::warn
    H2["2. Without allow-test-fixture, gate rejects synthetic fixture as release evidence"]:::security
    H3["3. With explicit allow-test-fixture self-test mode, gate proves PASS logic and marks test_fixture_mode true"]:::verify
    H4["4. local_readiness_bundle.json honestly marks all 19 categories NOT_EXECUTED"]:::data
    H5["5. Gate returns FAILED, deployment_blocked true, at least 19 blocking reasons"]:::warn
    H6["6. Real pipeline bundles must be evidence_kind pipeline_executed with actual executed commands and digests"]:::security
    H7["7. Synthetic fixture never approves release and human_approval_required stays true"]:::security
    H8["8. Local validation proves both PASS self-test path and FAILED honest path"]:::verify
    H9["9. No cloud deployment, ECR push, OIDC login or rollback executed in local validation"]:::warn
    H10["10. Production deployment blocked until real pipeline evidence and human approval exist"]:::warn
    H1 --> H2
    H1 --> H3 --> H8
    H4 --> H5 --> H8
    H6 --> H10
    H7 --> H10
    H8 --> H10
    H9 --> H10
```

### Diagram 56.10 — Offline validation gate and documented cloud release/update sequence

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
V1["1. Compile Python syntax, parse JSON config/fixtures and YAML workflows, bash -n runner"]:::step
    V2["2. Scanner checks package/workflows for secrets, state files, markers, suppressions and unsafe tokens"]:::security
    V3["3. 17 tests cover gate, coverage, claims, workflow audit, real run_and_record, promotion, fake-aws deploy/rollback, loopback smoke"]:::verify
    V4["4. Workflow audit validates pinned SHAs, OIDC, protected environment, artifact promotion, smoke and rollback"]:::verify
    V5["5. Synthetic PASS fixture self-test verifies 19 PASS categories and test_fixture_mode true"]:::data
    V6["6. Honest local-readiness fixture verifies FAILED/blocked with all 19 NOT_EXECUTED"]:::warn
    V7["7. Existing secret-scan gates pass on package and workflows"]:::security
    V8["8. Exact reference validator checks 21 sections, 10 Mermaid, policy/fixtures/workflows/map pointer 57"]:::verify
    V9["9. Approved future pipeline records real evidence, protected environment approval, OIDC deploy, smoke, rollback/final report"]:::step
    V10["10. Update reference 56/map only with real evidence; never claim cloud deployment or zero cost before execution"]:::warn
    V1 --> V2 --> V3 --> V4 --> V5 --> V6 --> V7 --> V8 --> V9 --> V10
```


## Component-by-component comparison

### Policy category and evidence contract matrix

| # | Mandatory category | Stage | Required PASS details / guardrail | What local validation proves | Cloud/CI status |
|---:|---|---|---|---|---|
| 1 | `format_static_analysis` | pre-deploy | Executed command, exit 0, digest; static analysis passed | Gate accepts only complete PASS evidence; fixture tests malformed fields | **NOT EXECUTED** in real pipeline |
| 2 | `compile_unit_component` | pre-deploy | Executed build/unit/component command | Gate/PASS/FAIL logic tested; no Java/Gradle build run in ref 56 turn | **NOT EXECUTED** |
| 3 | `coverage` | pre-deploy | Numeric business/security decision coverage; target **100%**; below target requires documented per-file exceptions (file/reason/approved_by/approval_reference) | Documented exception required below 100%; malformed exceptions fail; no skipped coverage | **NOT EXECUTED** |
| 4 | `integration` | pre-deploy | Executed integration check PASS | Gate logic tested | **NOT EXECUTED** |
| 5 | `contract_schema_compatibility` | pre-deploy | `details.validated: true`; OpenAPI/AsyncAPI/JSON Schema compatibility evidence | Special detail validated; actual contract run not executed here | **NOT EXECUTED** |
| 6 | `full_http_flow` | pre-deploy | Executed full HTTP flow check | Gate logic tested | **NOT EXECUTED** |
| 7 | `edge` | pre-deploy | Executed edge/ingress/rate-limit/auth edge tests | Gate logic tested | **NOT EXECUTED** |
| 8 | `security_idor_auth` | pre-deploy | `details.security_checks_passed: true` | Special detail validated | **NOT EXECUTED** |
| 9 | `chaos_failure_injection` | pre-deploy | `details.failure_injection_passed: true` | Special detail validated | **NOT EXECUTED** |
| 10 | `black_box` | pre-deploy | `details.black_box_suite_passed: true` | Special detail validated | **NOT EXECUTED** |
| 11 | `load_slo` | pre-deploy | `details.slo_passed: true`; cloud claim needs `approved-cloud-lab` | Special detail validated; local performance lab separate | **NOT EXECUTED** for cloud |
| 12 | `pqc_label_evidence` | pre-deploy | `end_to_end_quantum_safe_claim: false`, `production_pq_verified_count: 0` | Enforces honest PQC labels | **NOT EXECUTED** |
| 13 | `multicloud_portability` | pre-deploy | Azure/GCP local validation true, cloud actions `NOT EXECUTED`, feature parity/cross-cloud equivalence false | Special detail validated | **NOT EXECUTED** for cloud |
| 14 | `iac_fmt_validate_test_plan` | pre-deploy | Terraform fmt/validate/test/plan and reviewed plan evidence | Gate logic tested; no cloud plan/apply in ref 56 turn | **NOT EXECUTED** for cloud |
| 15 | `security_policy_scans` | pre-deploy | Policy/security scan passed | Scanner and existing secret scan validate local package/workflows | **NOT EXECUTED** full repo pipeline |
| 16 | `immutable_image_digest_promotion` | pre-deploy | `immutable: true`; image/promoted digest and git SHA match release; reject latest/mutable tag | Enforced and tested against mismatch/mutable fixture | **NOT EXECUTED** ECR promotion |
| 17 | `deployment_smoke` | post-deploy | Digest + environment match release; `smoke_passed: true` | Loopback smoke verifier test only | **NOT EXECUTED** cloud smoke |
| 18 | `teardown_residual` | post-deploy | Owner, `billing_lag_disclosed: true`, residual report present, `zero_cost_claimed: false` | Enforced; zero-cost claim fails | **NOT EXECUTED** cloud teardown/residual |
| 19 | `rollback_evidence` | post-deploy | Rollback plan reviewed/verified; previous digest differs or previous task definition ARN present | Fake-aws rollback path tested; before/after digest guard tested | **NOT EXECUTED** cloud rollback |

### Gate result and fail-closed decision matrix

| Condition | Gate result | Deployment blocked? | Why |
|---|---|---|---|
| All 19 final categories PASS, valid evidence, workflows pass, real pipeline bundle | `PASS` | `false` (gate allows pipeline to proceed; human approval still required) | Every mandatory check executed and verified; gate never marks APPROVED/RELEASED. |
| All 16 pre-deploy categories PASS; post-deploy categories absent/NOT_EXECUTED | `PASS` for pre-deploy stage only | `false` for pre-deploy gate; final release report not complete | Deploy job may proceed to protected manual approval; post-deploy categories remain `POST_DEPLOY_PENDING` until final report. |
| Any category `FAIL`, `SKIPPED`, `NOT_EXECUTED`, missing or duplicate | `FAILED` | `true` | Requirement: any failed or skipped mandatory check marks report FAILED and blocks deployment. |
| Synthetic fixture without `--allow-test-fixture` | `FAILED` | `true` | Synthetic test data is never valid release evidence. |
| Synthetic fixture with `--allow-test-fixture` | `PASS` with `test_fixture_mode: true` | `false` only in explicit gate self-test; never release approval | Proves PASS logic without pretending real execution; promotion verifier rejects test fixture mode. |
| Coverage <100% with no/invalid documented exceptions | `FAILED` | `true` | Coverage target 100% for business/security decision logic; exceptions must be documented/approved per file. |
| Missing/wrong immutable digest, mutable latest tag, claim true, PQC overclaim, zero cost claim | `FAILED` | `true` | Evidence integrity/honesty guards block unsafe or false claims. |
| Workflow audit error (unpinned action/static keys/missing environment/OIDC/rollback) | `FAILED` | `true` | CI/CD workflow policy is part of release gate. |
| Malformed PASS check (empty command, non-zero exit, bad timestamp/digest/duration) | `FAILED` | `true` | A green status without real traceable evidence is invalid. |

### CI/CD workflow comparison and D-052 alignment

| Requirement (D-052 / addendum) | `ci.yml` (updated) | `release-deploy.yml` (new) | Local validation / limitation |
|---|---|---|---|
| GitHub Actions with required checks | push/PR runs wrapper/build/contracts/saga/secret scan + release-gate audit/tests | manual workflow dispatch | YAML parsed; workflow audit passed; pipeline NOT EXECUTED locally. |
| Pinned actions | checkout/setup-java/setup-python pinned 40-char SHAs | checkout/setup-python/download-artifact/upload-artifact/configure-aws-credentials pinned 40-char SHAs | Audit fails unpinned action negative test; SHAs resolved from official tags at authoring time. |
| Minimal permissions | root `contents: read` | root `contents: read`; deploy job `id-token: write`, `contents: read`, `actions: read` | Audit rejects write-all and requires id-token write on protected deploy job. |
| Manual environment approval | not needed for build | deploy job `environment: name: ${{ inputs.environment }}` | Workflow requires human-configured protected environment reviewers in GitHub; local audit requires environment; gate `human_approval_required: true`. |
| OIDC to AWS, no static keys | n/a | `id-token: write` + `aws-actions/configure-aws-credentials` role/region from vars | Audit rejects static AWS credential variables; no OIDC exchange executed locally. |
| Test/coverage/contract/schema/Terraform/policy/scans | wrapper/build/contract/saga/secret scan + release-gate tests; full evidence from approved pipeline | Gate validates pre-deploy evidence artifact, including coverage/contract/IaC/security | No full pipeline executed in this turn; local readiness bundle blocked. |
| Immutable digest promotion | workflow evidence bundle expected | promotion verifier + digest-pinned ECS task definition deployment | Fake-aws tests confirm digest and rollback command construction; no ECR/ECS cloud call. |
| Rollback and post-deploy verification | n/a | post-deploy smoke script + failure rollback step + evidence upload always | Loopback smoke and fake-aws rollback tested; cloud rollback NOT EXECUTED. |
| No fake cloud claims / no self-approval | tests only local checks | gate/pre-deploy report + human environment approval; gate never outputs APPROVED/RELEASED | Synthetic fixture rejected as real evidence; local readiness FAILED/blocked. |

### Serial cloud release and future documentation-update protocol (NOT EXECUTED)

| Serial step | Exact action when human later approves | Gate/verification before moving on | Documentation action after real execution | Current status |
|---:|---|---|---|---|
| 1 | Record human approval for release ID/scope, target AWS account/region/`aws-dev`, budget/expiry, protected GitHub environment reviewer(s), OIDC deploy role ARN/region vars, exact git SHA and immutable image digest; no static credentials. | Approval record outside Git secrets; exact SHA/digest; environment protection configured; prerequisite reference 44/45/46/52/55 gates understood. | Record approval reference/date and redacted values; never record secrets. | **NOT EXECUTED** |
| 2 | Run approved CI/full pipeline: wrapper/build, unit/component/coverage/100% exceptions, integration, contract/OpenAPI/AsyncAPI/JSON Schema, full HTTP flow, edge, security/IDOR/auth, chaos, black-box, load/SLO, PQC, multicloud, Terraform fmt/validate/test/plan, policy/security scans and promotion artifact; record each via `run_and_record.py`. | Every required check executes real command with exit 0; actual logs/digests stored; coverage exceptions documented if any; evidence bundle `pipeline_executed`; no synthetic fixtures. | Update doc evidence only from real output; no invented numbers. | **NOT EXECUTED** |
| 3 | Publish `release-evidence` artifact and dispatch `release-deploy.yml` with exact environment, git SHA, image digest and evidence run ID; human approves protected environment. | Workflow audit passes; gate job generates pre-deploy report; any FAIL/SKIPPED/NOT_EXECUTED/missing blocks deploy; manual environment reviewer approval authenticates. | Record actual gate report digest and reviewer approval reference. | **NOT EXECUTED** |
| 4 | Deploy job verifies promotion bundle/report/digest/SHA/environment, exchanges OIDC token and runs `deploy_release.py --apply` with approved account/region/cluster/registry/services; images pinned as `repo@sha256:<digest>`. | STS caller account matches approved account and is non-root; all task definitions register/update; ECS waits stable; deployment evidence saved. | Record actual task definitions/digests/deployment evidence; if failed, rollback evidence. | **NOT EXECUTED** |
| 5 | Run post-deploy smoke script against approved health URLs; on smoke/deploy failure execute rollback helper with `RELEASE_ROLLBACK_APPROVED=1` and record rollback evidence; generate final 19-category report. | All 19 categories PASS for final PASS; any failure marks FAILED; rollback verified; gate never approves/releases; human retains sign-off. | Record actual smoke/rollback/final report evidence; do not claim release until human sign-off. | **NOT EXECUTED** |
| 6 | Produce teardown/residual evidence or approved disposable teardown plan, run residual/cost check, disclose billing lag and never claim zero cost; update doc 56/map row 56 truthfully. | Residual evidence includes owner/billing-lag disclosure/zero_cost_claimed false; no cloud residue claim without independent check. | Update doc 56 evidence and map row 56 only after real output; preserve earlier refs. | **NOT EXECUTED** |

**Rule for this document:** while any row above is `NOT EXECUTED`, this file and map must say `NOT EXECUTED`. The local readiness bundle remains FAILED/blocked. Only real executed pipeline/cloud output may update these rows, with actual command outputs/digests and discovered deviations recorded truthfully. Do not rewrite earlier references `01`–`55` or optional `51A`.

## Complete file contents

### Complete file tree with status markers

```text
04_APPLICATION/ecommerce-platform/.github/workflows/
├── ci.yml                               # UPDATED (ref 56) pinned actions + release-gate tests/audit
└── release-deploy.yml                   # NEW (ref 56) gated manual OIDC deploy + rollback

04_APPLICATION/ecommerce-platform/platform/release-gate/                       # Release gate + CI/CD audit + deploy helpers (reference 56)
├── .gitignore                           # NEW (ref 56) caches/logs/local evidence ignore
├── README.md                            # NEW (ref 56) gate/workflow/runbook guide
├── config/
│   └── release_gate_policy.json         # NEW (ref 56) 19-category policy and workflow rules
├── fixtures/
│   ├── complete_pass_bundle.json        # NEW (ref 56) synthetic gate-contract fixture only
│   └── local_readiness_bundle.json      # NEW (ref 56) honest all-NOT_EXECUTED blocked snapshot
├── scripts/
│   ├── deploy_release.py                # NEW (ref 56) plan + approval-gated digest deploy/rollback
│   ├── generate_deployment_report.py    # NEW (ref 56) report CLI/blocking exit
│   ├── run_and_record.py                # NEW (ref 56) real command evidence recorder
│   ├── run-local-validation.sh          # NEW (ref 56) 8-stage offline gate
│   ├── scan_project.py                  # NEW (ref 56) package/workflow scanner
│   ├── validate_workflows.py            # NEW (ref 56) workflow audit CLI
│   ├── verify_post_deploy.py            # NEW (ref 56) approved-URL GET smoke verifier
│   ├── verify_promotion.py              # NEW (ref 56) promotion consistency verifier
│   └── verify_reference_56.py           # NEW (ref 56) exact doc/policy/workflow/map validator
├── src/
│   └── release_gate/
│       ├── __init__.py                  # NEW (ref 56) package docs/exports
│       ├── gate.py                      # NEW (ref 56) core deployment-report gate
│       ├── promotion.py                 # NEW (ref 56) promotion verification
│       └── workflow_audit.py            # NEW (ref 56) GitHub Actions policy audit
└── tests/
    └── test_release_gate.py             # NEW (ref 56) 17 offline/fake-aws/loopback tests

04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md
                                        # UPDATED (tracker only in this turn; status/progress/queue/log/pointer)
04_APPLICATION/ecommerce-platform/docs/56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md
                                        # NEW (this complete reference; not self-listed as a File section)
```

### Complete file-purpose table

| # | Status | Workspace-relative full path | Application-relative path (where under app repo) | Purpose |
|---:|---|---|---|---|
| 1 | UPDATED | `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml` | `.github/workflows/ci.yml` | Updated CI workflow: pinned commit-SHA actions, least permissions, workflow audit, release-gate tests, existing build/contract/saga/secret-scan checks; no cloud deploy. |
| 2 | NEW | `04_APPLICATION/ecommerce-platform/.github/workflows/release-deploy.yml` | `.github/workflows/release-deploy.yml` | New manual release workflow: evidence artifact download, pre-deploy gate/report, protected environment manual approval, OIDC AWS credentials (no static keys), digest promotion, ECS deploy helper, loopback/approved smoke, failure rollback and evidence upload. |
| 3 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/.gitignore` | `platform/release-gate/.gitignore` | Ignores Python caches, local logs and temporary release-evidence directories. |
| 4 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/README.md` | `platform/release-gate/README.md` | Package guide: gate policy, evidence model, workflow audit, deploy/rollback helper, local validation and document-only cloud release procedure/limitations. |
| 5 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/config/release_gate_policy.json` | `platform/release-gate/config/release_gate_policy.json` | Mandatory 19-category policy (16 pre-deploy, 3 post-deploy), 100% coverage target/exceptions, forbidden claims, pinned/OIDC/manual-environment/rollback workflow rules. |
| 6 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/fixtures/complete_pass_bundle.json` | `platform/release-gate/fixtures/complete_pass_bundle.json` | Synthetic gate-contract fixture (explicitly synthetic_test_fixture) with all 19 PASS checks and safe deployment metadata for gate self-tests only. |
| 7 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/fixtures/local_readiness_bundle.json` | `platform/release-gate/fixtures/local_readiness_bundle.json` | Honest local-readiness snapshot where all 19 categories are NOT_EXECUTED; gate must return FAILED/blocked. |
| 8 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/deploy_release.py` | `platform/release-gate/scripts/deploy_release.py` | Default offline plan; approval-gated immutable-digest ECS deployment using AWS CLI subprocess, previous task-definition capture, circuit-breaker update and rollback; manual/failure rollback evidence writer. |
| 9 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/generate_deployment_report.py` | `platform/release-gate/scripts/generate_deployment_report.py` | CLI gate/report generator: loads policy/bundle, includes workflow audit, writes JSON/Markdown and exits nonzero on FAILED/blocked. |
| 10 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/run_and_record.py` | `platform/release-gate/scripts/run_and_record.py` | Initializes pipeline_executed bundle and executes real checks, recording status/exit code/timing/log SHA-256 digest into bundle. |
| 11 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/run-local-validation.sh` | `platform/release-gate/scripts/run-local-validation.sh` | Eight-stage offline validation: syntax/YAML, scan, 17 tests, workflow audit, synthetic PASS gate self-test, honest blocked local-readiness report, secret scans and reference validator. |
| 12 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/scan_project.py` | `platform/release-gate/scripts/scan_project.py` | Offline scanner for secrets, state/plan files, task markers, suppressions, static AWS credential variables and unsafe workflow tokens across package/workflows. |
| 13 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/validate_workflows.py` | `platform/release-gate/scripts/validate_workflows.py` | CLI wrapper for workflow policy audit; emits JSON and exits nonzero on errors. |
| 14 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/verify_post_deploy.py` | `platform/release-gate/scripts/verify_post_deploy.py` | Approved-URL-only HTTP GET smoke verifier with explicit timeout and JSON evidence; no mutation calls. |
| 15 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/verify_promotion.py` | `platform/release-gate/scripts/verify_promotion.py` | Pure validation of bundle/report digest binding, expected git SHA/image digest/environment, gate PASS and non-synthetic evidence. |
| 16 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/verify_reference_56.py` | `platform/release-gate/scripts/verify_reference_56.py` | Offline validator for exact doc sections/disclosures/Mermaid, policy/fixture/workflow/deploy/smoke guardrails, residue and map invariants. |
| 17 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/src/release_gate/__init__.py` | `platform/release-gate/src/release_gate/__init__.py` | Package documentation/exports for release gate and workflow audit modules. |
| 18 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/src/release_gate/gate.py` | `platform/release-gate/src/release_gate/gate.py` | Core evidence gate: validates release metadata, all mandatory PASS checks/evidence fields, coverage exceptions, false claims, PQC/multicloud/digest/smoke/teardown/rollback details, workflows and missing/duplicate/blocked statuses; renders Markdown; never approves/releases. |
| 19 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/src/release_gate/promotion.py` | `platform/release-gate/src/release_gate/promotion.py` | Promotion verifier shared by verify_promotion and deploy helper. |
| 20 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/src/release_gate/workflow_audit.py` | `platform/release-gate/src/release_gate/workflow_audit.py` | PyYAML workflow audit for 40-char action pins, no static credentials/unsafe triggers, OIDC permissions, protected environment, artifact/report promotion, smoke and rollback. |
| 21 | NEW | `04_APPLICATION/ecommerce-platform/platform/release-gate/tests/test_release_gate.py` | `platform/release-gate/tests/test_release_gate.py` | 17 offline tests: policy/stages, PASS/FAIL/SKIP/missing/duplicate, malformed checks, coverage exceptions, claims/digest/rollback/PQC, pre-deploy pending, workflow audit positive/negative, real run_and_record, promotion, fake-aws deploy/rollback, loopback smoke. |
| 22 | UPDATED | `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | `docs/SERVICE_REFERENCE_MAP.md` | Tracker-only update: row `56` local/offline validated with cloud/deployment NOT EXECUTED, status/progress/queue/log/evidence and pointer `57`; existing rows `01`–`55` and `51A` preserved. |

### File 1 — `04_APPLICATION/ecommerce-platform/.github/workflows/ci.yml` — UPDATED (file 1 of 21 for reference 56)

Updated CI workflow: pinned commit-SHA actions, least permissions, workflow audit, release-gate tests, existing build/contract/saga/secret-scan checks; no cloud deploy.

````yaml
name: ci

on:
  push:
  pull_request:

permissions:
  contents: read

jobs:
  build:
    runs-on: ubuntu-24.04
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1
      - uses: actions/setup-java@d1374f8ac74474200d16ef8ecee22c7ae7a51880  # v6.3.0
        with:
          distribution: temurin
          java-version: '21'
      - uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1  # v6.3.0
        with:
          python-version: '3.12'
      - name: Install pinned workflow-audit dependency
        run: python3 -m pip install --disable-pip-version-check pyyaml==6.0.3
      - name: Verify release-gate policy, workflows and local tests
        run: |
          python3 platform/release-gate/scripts/validate_workflows.py
          python3 platform/release-gate/scripts/scan_project.py
          python3 -m unittest discover -s platform/release-gate/tests -p 'test_*.py' -v
      - name: Verify wrapper checksums
        run: ./scripts/verify-wrappers.sh
      - name: Build and test all services
        run: ./scripts/build-all.sh
      - name: Validate API/event contracts
        run: |
          python3 -m venv .venv-contracts
          . .venv-contracts/bin/activate
          python -m pip install --disable-pip-version-check -r contracts/requirements.txt
          ./scripts/verify-contracts.sh --with-schema-registry
      - name: Verify checkout saga full HTTP flow
        env:
          SAGA_SKIP_BUILD: '1'
        run: ./scripts/verify-checkout-saga.sh
      - name: Secret scan gate (no private keys/tokens/tfstate)
        run: python3 ./scripts/verify_secrets_scan.py --root "$PWD"
````

### File 2 — `04_APPLICATION/ecommerce-platform/.github/workflows/release-deploy.yml` — NEW (file 2 of 21 for reference 56)

New manual release workflow: evidence artifact download, pre-deploy gate/report, protected environment manual approval, OIDC AWS credentials (no static keys), digest promotion, ECS deploy helper, loopback/approved smoke, failure rollback and evidence upload.

````yaml
name: release-deploy

on:
  workflow_dispatch:
    inputs:
      environment:
        description: Approved disposable environment for this deployment
        required: true
        default: aws-dev
        type: choice
        options:
          - aws-dev
      git_sha:
        description: Exact 40-character commit SHA to release
        required: true
        type: string
      image_digest:
        description: Immutable container image digest (sha256:...)
        required: true
        type: string
      evidence_run_id:
        description: CI run ID containing the approved release-evidence artifact
        required: true
        type: string

permissions:
  contents: read

jobs:
  gate:
    runs-on: ubuntu-24.04
    permissions:
      contents: read
      actions: read
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1
      - uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1  # v6.3.0
        with:
          python-version: '3.12'
      - name: Install pinned workflow-audit dependency
        run: python3 -m pip install --disable-pip-version-check pyyaml==6.0.3
      - name: Download approved release evidence artifact
        uses: actions/download-artifact@37930b1c2abaa49bbe596cd826c3c89aef350131  # v7.0.0
        with:
          name: release-evidence
          path: release-evidence
          run-id: ${{ inputs.evidence_run_id }}
          github-token: ${{ secrets.GITHUB_TOKEN }}
      - name: Validate GitHub Actions workflows against release-gate policy
        run: python3 platform/release-gate/scripts/validate_workflows.py
      - name: Verify exact checkout commit
        run: test "$(git rev-parse HEAD)" = "${{ inputs.git_sha }}"
      - name: Generate automated pre-deploy deployment report (blocks on any failed/skipped mandatory check)
        run: |
          python3 platform/release-gate/scripts/generate_deployment_report.py \
            --bundle release-evidence/release-evidence.json \
            --stage pre-deploy \
            --output-json release-evidence/pre-deploy-report.json \
            --output-markdown release-evidence/pre-deploy-report.md
      - name: Upload gate report and evidence
        uses: actions/upload-artifact@b7c566a772e6b6bfb58ed0dc250532a479d7789f  # v6.0.0
        with:
          name: release-gate-report
          path: release-evidence/

  deploy:
    needs: gate
    runs-on: ubuntu-24.04
    environment:
      name: ${{ inputs.environment }}
      url: ${{ vars.RELEASE_SMOKE_URL }}
    permissions:
      contents: read
      actions: read
      id-token: write
    steps:
      - uses: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1  # v7.0.1
      - uses: actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1  # v6.3.0
        with:
          python-version: '3.12'
      - name: Install pinned workflow-audit dependency
        run: python3 -m pip install --disable-pip-version-check pyyaml==6.0.3
      - name: Download gate report and evidence
        uses: actions/download-artifact@37930b1c2abaa49bbe596cd826c3c89aef350131  # v7.0.0
        with:
          name: release-gate-report
          path: release-evidence
      - name: Verify promotion bundle/report/digest match (no mutable tags)
        run: |
          python3 platform/release-gate/scripts/verify_promotion.py \
            --bundle release-evidence/release-evidence.json \
            --report release-evidence/pre-deploy-report.json \
            --expected-sha "${{ inputs.git_sha }}" \
            --expected-digest "${{ inputs.image_digest }}" \
            --expected-environment "${{ inputs.environment }}"
      - name: Configure AWS credentials via GitHub OIDC (no static keys)
        uses: aws-actions/configure-aws-credentials@8df5847569e6427dd6c4fb1cf565c83acfa8afa7  # v6.0.0
        with:
          role-to-assume: ${{ vars.AWS_DEPLOY_ROLE_ARN }}
          aws-region: ${{ vars.AWS_REGION }}
          role-session-name: release-${{ inputs.git_sha }}
      - name: Deploy immutable digest to ECS with protected environment approval
        env:
          RELEASE_APPROVED: '1'
        run: |
          python3 platform/release-gate/scripts/deploy_release.py \
            --bundle release-evidence/release-evidence.json \
            --report release-evidence/pre-deploy-report.json \
            --expected-sha "${{ inputs.git_sha }}" \
            --expected-digest "${{ inputs.image_digest }}" \
            --expected-environment "${{ inputs.environment }}" \
            --evidence-dir release-evidence \
            --apply
      - name: Verify post-deploy smoke
        run: |
          python3 platform/release-gate/scripts/verify_post_deploy.py \
            --bundle release-evidence/release-evidence.json \
            --output release-evidence/post-deploy-smoke.json
      - name: Rollback on failure
        if: failure()
        env:
          RELEASE_ROLLBACK_APPROVED: '1'
        run: |
          if [ -f release-evidence/deployment-evidence.json ]; then
            python3 platform/release-gate/scripts/deploy_release.py \
              --bundle release-evidence/release-evidence.json \
              --report release-evidence/pre-deploy-report.json \
              --expected-sha "${{ inputs.git_sha }}" \
              --expected-digest "${{ inputs.image_digest }}" \
              --expected-environment "${{ inputs.environment }}" \
              --evidence-dir release-evidence \
              --rollback \
              --deployment-evidence release-evidence/deployment-evidence.json
          else
            echo "No deployment evidence exists; nothing to roll back."
          fi
      - name: Upload deployment and rollback evidence
        if: always()
        uses: actions/upload-artifact@b7c566a772e6b6bfb58ed0dc250532a479d7789f  # v6.0.0
        with:
          name: release-deploy-evidence
          path: release-evidence/
````

### File 3 — `04_APPLICATION/ecommerce-platform/platform/release-gate/.gitignore` — NEW (file 3 of 21 for reference 56)

Ignores Python caches, local logs and temporary release-evidence directories.

````text
# Local caches and temporary release evidence stay local.
__pycache__/
*.pyc
*.pyo
release-evidence/
*.log
````

### File 4 — `04_APPLICATION/ecommerce-platform/platform/release-gate/README.md` — NEW (file 4 of 21 for reference 56)

Package guide: gate policy, evidence model, workflow audit, deploy/rollback helper, local validation and document-only cloud release procedure/limitations.

````markdown
# Release / Deployment Report Gate and CI/CD Audit (Reference 56)

Automated evidence gate, GitHub Actions workflow audit, immutable-digest promotion
verification, approval-gated ECS deployment/rollback helper and post-deploy smoke
verifier. **Local/offline validated only on 2026-12-19. No AWS/Azure/GCP cloud
call, cloud deployment, ECR push, ECS update, rollback or live smoke was executed;
all cloud deployment/rollback actions are NOT EXECUTED.**

## What is implemented and locally proven

- `config/release_gate_policy.json`: 19 mandatory categories, 16 pre-deploy
  categories and 3 post-deploy categories (`deployment_smoke`, `teardown_residual`,
  `rollback_evidence`), coverage target 100% for business/security decision lines
  with documented per-file exceptions, forbidden false claims, workflow pinning and
  CI/CD safety rules.
- `src/release_gate/gate.py`: evaluates pipeline evidence; **only every required
  category PASS with real command, exit_code 0, RFC3339 timestamp, duration and
  SHA-256 evidence digest allows the gate to pass**. FAIL, SKIPPED, NOT_EXECUTED,
  missing, duplicate or malformed checks block deployment. Coverage below 100%
  fails unless documented per-file exceptions contain file/reason/approved_by/
  approval_reference. Digest/claim/PQC/multicloud/teardown/rollback invariants
  are enforced. The gate never marks APPROVED or RELEASED; `human_approval_required`
  is always true.
- `src/release_gate/workflow_audit.py`: parses workflows with PyYAML 6.x and checks
  every external action is pinned to a 40-char commit SHA, no static AWS credential
  variables or unsafe pull-request target triggers / write-all permissions, OIDC `id-token: write`,
  protected `environment` on the deploy job, OIDC role/region from repository
  variables, artifact/report promotion, post-deploy smoke and failure rollback.
- `scripts/run_and_record.py`: executes a real command, captures stdout/stderr,
  status, exit code, duration, timestamp and SHA-256 evidence digest into a
  bundle; failure records FAIL and exits non-zero so the gate blocks.
- `scripts/generate_deployment_report.py`: writes JSON/Markdown deployment report
  and exits non-zero unless gate PASS; includes workflow audit.
- `scripts/verify_promotion.py`: checks pre-deploy report PASS, bundle digest,
  exact git SHA, immutable digest and environment; rejects synthetic fixtures.
- `scripts/deploy_release.py`: default is an offline plan. `--apply` requires
  `RELEASE_APPROVED=1` and protected environment approval, matches AWS caller
  account/non-root via STS, updates task definitions to `repo@sha256:<digest>`,
  updates ECS services with circuit-breaker rollback and waits stable; failure
  triggers rollback to previous task definitions. `--rollback` requires
  `RELEASE_ROLLBACK_APPROVED=1`. Local tests use a fake `aws` executable only.
- `scripts/verify_post_deploy.py`: HTTP GET smoke against explicitly supplied
  approved health URLs; local test uses a loopback server only.
- `fixtures/complete_pass_bundle.json`: **synthetic gate-contract fixture only**
  (rejected as release evidence without explicit `--allow-test-fixture` self-test
  mode); `fixtures/local_readiness_bundle.json`: honest local snapshot where no
  pipeline/cloud release evidence is executed, so gate returns FAILED/blocked.
- `.github/workflows/ci.yml` (updated) and `.github/workflows/release-deploy.yml`
  (new): actions pinned by commit SHA, least permissions, release gate tests in CI,
  evidence artifact gate, protected environment manual approval, OIDC AWS
  credentials, immutable digest deployment, post-deploy smoke and rollback step.
  Required GitHub environment protection reviewers/secrets/variables are configured
  externally by a human before use; workflow execution is NOT EXECUTED locally.

## Run local validation

From workspace root:

```bash
bash 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/run-local-validation.sh
python3 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/validate_workflows.py
python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/release-gate/tests -p 'test_*.py' -v
```

Gate usage:

```bash
# Real gate (pipeline_executed evidence only; workflow audit included):
python3 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/generate_deployment_report.py \
  --bundle path/to/release-evidence.json --stage final \
  --output-json /tmp/deployment-report.json --output-markdown /tmp/deployment-report.md

# Pre-deploy blocking gate (16 pre-deploy categories; post-deploy pending):
python3 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/generate_deployment_report.py \
  --bundle path/to/release-evidence.json --stage pre-deploy

# Gate self-test only with synthetic fixture (never valid release evidence):
python3 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/generate_deployment_report.py \
  --bundle 04_APPLICATION/ecommerce-platform/platform/release-gate/fixtures/complete_pass_bundle.json \
  --stage final --allow-test-fixture
```

Create real evidence only through executed pipeline checks:

```bash
python3 platform/release-gate/scripts/run_and_record.py --bundle evidence/release-evidence.json --init \
  --release-id "$RELEASE_ID" --git-sha "$GIT_SHA" --image-digest "$IMAGE_DIGEST" --environment aws-dev
python3 platform/release-gate/scripts/run_and_record.py --bundle evidence/release-evidence.json \
  --category compile_unit_component --name "build/unit/component" --command "./scripts/build-all.sh"
# ...record each mandatory category from actual executed checks...
```

Local readiness report is intentionally **FAILED/blocking**: committed fixtures do
not contain executed release evidence, and no cloud deployment exists yet.

## Required evidence model

A real bundle has `schema_version: 1`, `reference: "56"`,
`evidence_kind: "pipeline_executed"`, `release` metadata (`release_id`, 40-char
`git_sha`, `sha256:` image digest, bounded environment, RFC3339 `created_at`, all
four false claim flags) and `checks` with each mandatory category once:
`category`, `status: PASS`, non-empty executed `command`, integer `exit_code: 0`,
RFC3339 `executed_at`, non-negative finite `duration_seconds`, 64-char lowercase
`evidence_digest`, optional `details`. Special details are required for coverage
(percent/exceptions), contract validation, security/chaos/black-box/load/PQC/
multicloud/IaC/promotion/smoke/teardown/rollback as enforced by `gate.py`.

Deployment metadata (`deployment.aws_account_id`, `aws_region`, `cluster`,
`registry_prefix`, `services`, `smoke_urls`) is required by the deployment helper.
The synthetic fixture uses zero account and `example.invalid` URL; the deploy
script rejects zero account for `--apply`.

## Honest limitations

- Local validation proves gate/report logic, workflow policy audit, promotion
  checks, fake-aws deployment/rollback orchestration and loopback smoke only.
  It does not prove real AWS OIDC/environment protection, ECS stability, ECR
  digest pull, ALB/edge health, rollback in cloud, or production release readiness.
- No full Java/Gradle/E2E/coverage/PQC/load evidence was executed by this
  reference 56 turn; those checks must be recorded by the real pipeline using
  `run_and_record.py` or equivalent executed evidence before a release gate can PASS.
- `fixtures/complete_pass_bundle.json` is synthetic and explicitly restricted to
  gate self-tests; it is never release approval. The gate always requires human
  approval and never outputs APPROVED/RELEASED.
- CI workflow assumes the app repository root as GitHub Actions checkout root; if
  the workspace root is the GitHub repo root, job working-directory must be set to
  `04_APPLICATION/ecommerce-platform` in a reviewed follow-up. Documented workflow
  execution remains NOT EXECUTED here.
- Post-deploy smoke checks only supplied health URLs; it is not full user-journey
  E2E. Teardown/residual evidence must disclose billing lag; zero cost is never claimed.
- Rollback/deploy scripts are approval-gated and fail closed without explicit
  approval env and promotion verification; real cloud execution, teardown and
  residual checks are NOT EXECUTED.

## Documented future apply/release sequence (NOT EXECUTED)

1. Human approves release scope, account/region/environment, budget/expiry, protected
   GitHub environment reviewers, AWS OIDC deploy role ARN/region variables and
   release SHA/digest; ensures no static credentials.
2. Approved CI/pipeline executes every mandatory pre-deploy category and records
   evidence with `run_and_record.py`; publishes `release-evidence` artifact.
3. `release-deploy.yml` gate job downloads the artifact, audits workflows and
   generates pre-deploy report; any FAIL/SKIPPED/NOT_EXECUTED/missing blocks deploy.
4. Human approves protected `environment`; deploy job verifies promotion/digest and
   uses OIDC to deploy immutable `repo@sha256:<digest>` with circuit-breaker rollback.
5. Post-deploy smoke/teardown-residual/rollback evidence is recorded; final report
   requires all 19 categories PASS. Any failure triggers rollback and FAILED report.
6. Preserve evidence, run residual/cost check, report billing lag and never claim
   zero cost; update reference 56 only after real execution output exists.
````

### File 5 — `04_APPLICATION/ecommerce-platform/platform/release-gate/config/release_gate_policy.json` — NEW (file 5 of 21 for reference 56)

Mandatory 19-category policy (16 pre-deploy, 3 post-deploy), 100% coverage target/exceptions, forbidden claims, pinned/OIDC/manual-environment/rollback workflow rules.

````json
{
  "schema_version": 1,
  "reference": "56",
  "policy_version": "1.0.0",
  "evidence_kind": "pipeline_executed",
  "mandatory_categories": [
    "format_static_analysis",
    "compile_unit_component",
    "coverage",
    "integration",
    "contract_schema_compatibility",
    "full_http_flow",
    "edge",
    "security_idor_auth",
    "chaos_failure_injection",
    "black_box",
    "load_slo",
    "pqc_label_evidence",
    "multicloud_portability",
    "iac_fmt_validate_test_plan",
    "security_policy_scans",
    "immutable_image_digest_promotion",
    "deployment_smoke",
    "teardown_residual",
    "rollback_evidence"
  ],
  "pre_deploy_categories": [
    "format_static_analysis",
    "compile_unit_component",
    "coverage",
    "integration",
    "contract_schema_compatibility",
    "full_http_flow",
    "edge",
    "security_idor_auth",
    "chaos_failure_injection",
    "black_box",
    "load_slo",
    "pqc_label_evidence",
    "multicloud_portability",
    "iac_fmt_validate_test_plan",
    "security_policy_scans",
    "immutable_image_digest_promotion"
  ],
  "post_deploy_categories": [
    "deployment_smoke",
    "teardown_residual",
    "rollback_evidence"
  ],
  "status_values": ["PASS", "FAIL", "SKIPPED", "NOT_EXECUTED"],
  "coverage": {
    "target_percent": 100.0,
    "scope": "hand-written business/domain and security-critical decision logic",
    "exception_required_fields": ["file", "reason", "approved_by", "approval_reference"]
  },
  "required_false_claims": [
    "zero_cost_claimed",
    "feature_parity_claimed",
    "cross_cloud_equivalence_claimed",
    "end_to_end_quantum_safe_claimed"
  ],
  "workflow_policy": {
    "workflow_dir": ".github/workflows",
    "required_workflows": ["ci.yml", "release-deploy.yml"],
    "pinned_action_pattern": "^[^@]+@[0-9a-f]{40}$",
    "forbidden_raw_tokens": [
      "AWS_ACCESS_KEY_ID",
      "AWS_SECRET_ACCESS_KEY",
      "AWS_SESSION_TOKEN",
      "aws-access-key-id",
      "aws-secret-access-key",
      "permissions: write-all",
      "pull_request_target"
    ],
    "release_workflow_required_tokens": [
      "workflow_dispatch",
      "id-token: write",
      "environment:",
      "aws-actions/configure-aws-credentials@",
      "role-to-assume",
      "generate_deployment_report.py",
      "verify_promotion.py",
      "deploy_release.py",
      "verify_post_deploy.py",
      "upload-artifact@",
      "download-artifact@"
    ]
  },
  "notes": [
    "PASS means every mandatory check in scope executed with exit_code 0 and valid evidence digest; FAIL, SKIPPED, NOT_EXECUTED, missing or duplicate checks block.",
    "Deployment smoke, teardown/residual and rollback evidence are post-deploy categories; final release report requires all 19 categories PASS.",
    "Human approval is always required before deployment; this gate never marks APPROVED or RELEASED.",
    "Synthetic test fixtures are accepted only with --allow-test-fixture for gate self-testing and are never valid release evidence.",
    "Coverage exceptions are allowed only as documented per-file exceptions inside a PASS coverage check; skipped coverage never passes."
  ]
}
````

### File 6 — `04_APPLICATION/ecommerce-platform/platform/release-gate/fixtures/complete_pass_bundle.json` — NEW (file 6 of 21 for reference 56)

Synthetic gate-contract fixture (explicitly synthetic_test_fixture) with all 19 PASS checks and safe deployment metadata for gate self-tests only.

````json
{
  "checks": [
    {
      "category": "format_static_analysis",
      "command": "python3 platform/release-gate/scripts/example_check.py --category format_static_analysis",
      "details": {
        "static_analysis_passed": true
      },
      "duration_seconds": 1.01,
      "evidence_digest": "f9ae54e1fcc218148b7537ed7b4ccac0069376232f23eda65f18fdf6acfa139c",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check format_static_analysis",
      "status": "PASS"
    },
    {
      "category": "compile_unit_component",
      "command": "python3 platform/release-gate/scripts/example_check.py --category compile_unit_component",
      "details": {
        "build_passed": true
      },
      "duration_seconds": 1.02,
      "evidence_digest": "89a9dcba7756e0774a2f2531ffb69ed30098ecdbd0601b7c49eafb75ec712b5a",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check compile_unit_component",
      "status": "PASS"
    },
    {
      "category": "coverage",
      "command": "python3 platform/release-gate/scripts/example_check.py --category coverage",
      "details": {
        "business_security_decision_coverage_percent": 100.0,
        "documented_exceptions": []
      },
      "duration_seconds": 1.03,
      "evidence_digest": "30f80289a072aca17c444e856e62f41c04fb4abafffc069d19ec05a6f07fc5ec",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check coverage",
      "status": "PASS"
    },
    {
      "category": "integration",
      "command": "python3 platform/release-gate/scripts/example_check.py --category integration",
      "details": {
        "integration_passed": true
      },
      "duration_seconds": 1.04,
      "evidence_digest": "be4448e2cec4382d3767003e694a07aee790b89d17b521a6a8d321bafa4ac258",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check integration",
      "status": "PASS"
    },
    {
      "category": "contract_schema_compatibility",
      "command": "python3 platform/release-gate/scripts/example_check.py --category contract_schema_compatibility",
      "details": {
        "asyncapi_count": 8,
        "json_schema_count": 21,
        "openapi_count": 8,
        "validated": true
      },
      "duration_seconds": 1.05,
      "evidence_digest": "a1f3d6f72e662a7870c955574f0d485a3c0b9c500425e72e338a487ab97d3b87",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check contract_schema_compatibility",
      "status": "PASS"
    },
    {
      "category": "full_http_flow",
      "command": "python3 platform/release-gate/scripts/example_check.py --category full_http_flow",
      "details": {
        "full_http_flow_passed": true
      },
      "duration_seconds": 1.06,
      "evidence_digest": "0ded56f961a792fd0d9ec590d2d1ee4c8ec638dac653a7e58bfd87fef7ce7ea9",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check full_http_flow",
      "status": "PASS"
    },
    {
      "category": "edge",
      "command": "python3 platform/release-gate/scripts/example_check.py --category edge",
      "details": {
        "edge_tests_passed": true
      },
      "duration_seconds": 1.07,
      "evidence_digest": "67ad5051f53fc53aaa1c54496ec17a4add083d5243a07667d6794d06d0435d78",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check edge",
      "status": "PASS"
    },
    {
      "category": "security_idor_auth",
      "command": "python3 platform/release-gate/scripts/example_check.py --category security_idor_auth",
      "details": {
        "security_checks_passed": true
      },
      "duration_seconds": 1.08,
      "evidence_digest": "847f42b12568a860a3e1ce2f5b9df959dcd7d7662ca8b933eab7a7d858329245",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check security_idor_auth",
      "status": "PASS"
    },
    {
      "category": "chaos_failure_injection",
      "command": "python3 platform/release-gate/scripts/example_check.py --category chaos_failure_injection",
      "details": {
        "failure_injection_passed": true
      },
      "duration_seconds": 1.09,
      "evidence_digest": "4982e2bf008959e4a0abc166e39951ce6cc6acf7d800f1ecb2a4ca59d195dfda",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check chaos_failure_injection",
      "status": "PASS"
    },
    {
      "category": "black_box",
      "command": "python3 platform/release-gate/scripts/example_check.py --category black_box",
      "details": {
        "black_box_suite_passed": true
      },
      "duration_seconds": 1.1,
      "evidence_digest": "0a73ca85d5f3acd820841559742cbcc7af53b132b1cd8a74ecc212c5b90b55e5",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check black_box",
      "status": "PASS"
    },
    {
      "category": "load_slo",
      "command": "python3 platform/release-gate/scripts/example_check.py --category load_slo",
      "details": {
        "cloud_claimed": false,
        "environment": "local-loopback",
        "slo_passed": true
      },
      "duration_seconds": 1.11,
      "evidence_digest": "428021f5107ddbc65ea39a323e3dc04e456f62da435415bb964cba8adde7bde5",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check load_slo",
      "status": "PASS"
    },
    {
      "category": "pqc_label_evidence",
      "command": "python3 platform/release-gate/scripts/example_check.py --category pqc_label_evidence",
      "details": {
        "end_to_end_quantum_safe_claim": false,
        "production_pq_verified_count": 0
      },
      "duration_seconds": 1.12,
      "evidence_digest": "c8996655e12a68ac8094d2bbcb27d518f090b472ce9857d84da515e280cd82d9",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check pqc_label_evidence",
      "status": "PASS"
    },
    {
      "category": "multicloud_portability",
      "command": "python3 platform/release-gate/scripts/example_check.py --category multicloud_portability",
      "details": {
        "azure_cloud_actions": "NOT EXECUTED",
        "azure_local_validated": true,
        "cross_cloud_equivalence_claimed": false,
        "feature_parity_claimed": false,
        "gcp_cloud_actions": "NOT EXECUTED",
        "gcp_local_validated": true
      },
      "duration_seconds": 1.13,
      "evidence_digest": "bdc7ab89afb2d274707084b0397b6f492879844e07e07fbc624bb434b040cfb8",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check multicloud_portability",
      "status": "PASS"
    },
    {
      "category": "iac_fmt_validate_test_plan",
      "command": "python3 platform/release-gate/scripts/example_check.py --category iac_fmt_validate_test_plan",
      "details": {
        "plan_reviewed": true,
        "terraform_validation_passed": true
      },
      "duration_seconds": 1.1400000000000001,
      "evidence_digest": "878d7acb36e557c4ba0c75aa36d273d95d4f6fb6aad45103656fb6848e42c703",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check iac_fmt_validate_test_plan",
      "status": "PASS"
    },
    {
      "category": "security_policy_scans",
      "command": "python3 platform/release-gate/scripts/example_check.py --category security_policy_scans",
      "details": {
        "scans_passed": true
      },
      "duration_seconds": 1.15,
      "evidence_digest": "94d8ccc5e7c1bc35decdb2b579117f6ef03715371a4d3c0950ba3a9d8941807f",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check security_policy_scans",
      "status": "PASS"
    },
    {
      "category": "immutable_image_digest_promotion",
      "command": "python3 platform/release-gate/scripts/example_check.py --category immutable_image_digest_promotion",
      "details": {
        "git_sha": "cccccccccccccccccccccccccccccccccccccccc",
        "image_digest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "immutable": true,
        "promoted_digest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "tag": "release-56-synthetic"
      },
      "duration_seconds": 1.16,
      "evidence_digest": "cbfdc5e86c5cec9f63575a4c952b7f74880c1e8f63d56b2bc551974c0c4bde67",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check immutable_image_digest_promotion",
      "status": "PASS"
    },
    {
      "category": "deployment_smoke",
      "command": "python3 platform/release-gate/scripts/example_check.py --category deployment_smoke",
      "details": {
        "environment": "aws-dev",
        "image_digest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
        "smoke_passed": true
      },
      "duration_seconds": 1.17,
      "evidence_digest": "d4f0c1226df12a7acc99daa978c56eeb9ba3d18bbdb7eeaa6f63ff4cc52e2136",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check deployment_smoke",
      "status": "PASS"
    },
    {
      "category": "teardown_residual",
      "command": "python3 platform/release-gate/scripts/example_check.py --category teardown_residual",
      "details": {
        "billing_lag_disclosed": true,
        "owner": "course-platform",
        "residual_report_present": true,
        "zero_cost_claimed": false
      },
      "duration_seconds": 1.18,
      "evidence_digest": "8a4522981c1ec5cc0d9c9ce433a5591e1084760f5648c64b7cb84fc6a99dc3c1",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check teardown_residual",
      "status": "PASS"
    },
    {
      "category": "rollback_evidence",
      "command": "python3 platform/release-gate/scripts/example_check.py --category rollback_evidence",
      "details": {
        "previous_image_digest": "sha256:bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb",
        "previous_task_definition_arn": "arn:aws:ecs:us-east-1:000000000000:task-definition/tf-aws-dev-catalog:1",
        "rollback_plan_reviewed": true,
        "rollback_verified": true
      },
      "duration_seconds": 1.19,
      "evidence_digest": "d2aadb22827f805e8a71326bcd110fdedb30c6fc3063733b55b135aebd4d97bd",
      "executed_at": "2026-12-19T00:00:00Z",
      "exit_code": 0,
      "name": "synthetic gate contract check rollback_evidence",
      "status": "PASS"
    }
  ],
  "deployment": {
    "aws_account_id": "000000000000",
    "aws_region": "us-east-1",
    "cluster": "tf-aws-dev-cluster",
    "registry_prefix": "000000000000.dkr.ecr.us-east-1.amazonaws.com/tf-aws-dev",
    "services": [
      {
        "container_name": "catalog-service",
        "image_repository": "catalog",
        "name": "catalog-service"
      },
      {
        "container_name": "order-service",
        "image_repository": "order",
        "name": "order-service"
      },
      {
        "container_name": "inventory-service",
        "image_repository": "inventory",
        "name": "inventory-service"
      },
      {
        "container_name": "payment-service",
        "image_repository": "payment",
        "name": "payment-service"
      },
      {
        "container_name": "invoice-service",
        "image_repository": "invoice",
        "name": "invoice-service"
      },
      {
        "container_name": "audit-service",
        "image_repository": "audit",
        "name": "audit-service"
      },
      {
        "container_name": "notification-service",
        "image_repository": "notification",
        "name": "notification-service"
      },
      {
        "container_name": "analytics-service",
        "image_repository": "analytics",
        "name": "analytics-service"
      }
    ],
    "smoke_urls": [
      "https://example.invalid/health/ready"
    ]
  },
  "evidence_kind": "synthetic_test_fixture",
  "notes": [
    "Synthetic gate-contract fixture only; never valid release evidence."
  ],
  "reference": "56",
  "release": {
    "created_at": "2026-12-19T00:00:00Z",
    "cross_cloud_equivalence_claimed": false,
    "end_to_end_quantum_safe_claimed": false,
    "environment": "aws-dev",
    "feature_parity_claimed": false,
    "git_sha": "cccccccccccccccccccccccccccccccccccccccc",
    "image_digest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "release_id": "synthetic-gate-contract-fixture-56",
    "zero_cost_claimed": false
  },
  "schema_version": 1
}
````

### File 7 — `04_APPLICATION/ecommerce-platform/platform/release-gate/fixtures/local_readiness_bundle.json` — NEW (file 7 of 21 for reference 56)

Honest local-readiness snapshot where all 19 categories are NOT_EXECUTED; gate must return FAILED/blocked.

````json
{
  "checks": [
    {
      "category": "format_static_analysis",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit format_static_analysis",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "compile_unit_component",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit compile_unit_component",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "coverage",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit coverage",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "integration",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit integration",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "contract_schema_compatibility",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit contract_schema_compatibility",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "full_http_flow",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit full_http_flow",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "edge",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit edge",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "security_idor_auth",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit security_idor_auth",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "chaos_failure_injection",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit chaos_failure_injection",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "black_box",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit black_box",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "load_slo",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit load_slo",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "pqc_label_evidence",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit pqc_label_evidence",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "multicloud_portability",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit multicloud_portability",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "iac_fmt_validate_test_plan",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit iac_fmt_validate_test_plan",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "security_policy_scans",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit security_policy_scans",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "immutable_image_digest_promotion",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit immutable_image_digest_promotion",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "deployment_smoke",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit deployment_smoke",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "teardown_residual",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit teardown_residual",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    },
    {
      "category": "rollback_evidence",
      "command": "",
      "details": {},
      "duration_seconds": 0.0,
      "evidence_digest": null,
      "executed_at": null,
      "exit_code": null,
      "name": "local readiness audit rollback_evidence",
      "notes": "Local reference 56 implementation only; full release pipeline evidence not collected in this turn.",
      "status": "NOT_EXECUTED"
    }
  ],
  "deployment": {
    "aws_account_id": "000000000000",
    "aws_region": "us-east-1",
    "cluster": "tf-aws-dev-cluster",
    "registry_prefix": "000000000000.dkr.ecr.us-east-1.amazonaws.com/tf-aws-dev",
    "services": [
      {
        "container_name": "catalog-service",
        "image_repository": "catalog",
        "name": "catalog-service"
      },
      {
        "container_name": "order-service",
        "image_repository": "order",
        "name": "order-service"
      },
      {
        "container_name": "inventory-service",
        "image_repository": "inventory",
        "name": "inventory-service"
      },
      {
        "container_name": "payment-service",
        "image_repository": "payment",
        "name": "payment-service"
      },
      {
        "container_name": "invoice-service",
        "image_repository": "invoice",
        "name": "invoice-service"
      },
      {
        "container_name": "audit-service",
        "image_repository": "audit",
        "name": "audit-service"
      },
      {
        "container_name": "notification-service",
        "image_repository": "notification",
        "name": "notification-service"
      },
      {
        "container_name": "analytics-service",
        "image_repository": "analytics",
        "name": "analytics-service"
      }
    ],
    "smoke_urls": [
      "https://example.invalid/health/ready"
    ]
  },
  "evidence_kind": "local_readiness_audit",
  "notes": [
    "Honest local readiness snapshot; cloud/CI pipeline evidence not executed."
  ],
  "reference": "56",
  "release": {
    "created_at": "2026-12-19T00:00:00Z",
    "cross_cloud_equivalence_claimed": false,
    "end_to_end_quantum_safe_claimed": false,
    "environment": "aws-dev",
    "feature_parity_claimed": false,
    "git_sha": "cccccccccccccccccccccccccccccccccccccccc",
    "image_digest": "sha256:aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
    "release_id": "local-readiness-audit-only",
    "zero_cost_claimed": false
  },
  "schema_version": 1
}
````

### File 8 — `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/deploy_release.py` — NEW (file 8 of 21 for reference 56)

Default offline plan; approval-gated immutable-digest ECS deployment using AWS CLI subprocess, previous task-definition capture, circuit-breaker update and rollback; manual/failure rollback evidence writer.

````python
#!/usr/bin/env python3
"""Immutable-digest ECS deployment/rollback helper for approved reference 56 runs.

Default mode is an offline plan: verifies release promotion evidence and prints
the target services/digest without calling AWS. `--apply` is approval-gated:
it requires RELEASE_APPROVED=1, validates caller identity against the expected
account, registers task definitions with images pinned as repo@sha256:<digest>,
updates ECS services with circuit-breaker rollback, waits for stability and
writes rollback/deployment evidence. Failure triggers rollback to previous task
definitions. Local validation tests this with a fake aws executable only; real
cloud deployment/rollback is NOT EXECUTED by local validation.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from release_gate.promotion import verify_promotion

ACCOUNT_RE = re.compile(r"^[0-9]{12}$")
REGION_RE = re.compile(r"^[a-z]{2}-[a-z]+-[0-9]$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
READ_ONLY_TASK_KEYS = {
    "taskDefinitionArn",
    "revision",
    "status",
    "requiresAttributes",
    "compatibilities",
    "registeredAt",
    "registeredBy",
    "deregisteredAt",
}


class ReleaseDeployError(RuntimeError):
    """Raised when an approved deployment/rollback precondition fails."""


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def _load_json(path: Path) -> dict[str, Any]:
    value = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(value, dict):
        raise ReleaseDeployError(f"expected JSON object: {path}")
    return value


def _deployment_configuration(bundle: dict[str, Any]) -> dict[str, Any]:
    deployment = bundle.get("deployment")
    if not isinstance(deployment, dict):
        raise ReleaseDeployError("bundle.deployment metadata is required for deployment planning")
    account = deployment.get("aws_account_id")
    region = deployment.get("aws_region")
    cluster = deployment.get("cluster")
    registry_prefix = deployment.get("registry_prefix")
    services = deployment.get("services")
    if not isinstance(account, str) or not ACCOUNT_RE.match(account):
        raise ReleaseDeployError("deployment.aws_account_id must be a 12-digit account ID")
    if not isinstance(region, str) or not REGION_RE.match(region):
        raise ReleaseDeployError("deployment.aws_region must be a region name like us-east-1")
    if not isinstance(cluster, str) or not cluster.strip():
        raise ReleaseDeployError("deployment.cluster must be non-empty")
    if not isinstance(registry_prefix, str) or not registry_prefix.strip() or registry_prefix.endswith("/"):
        raise ReleaseDeployError("deployment.registry_prefix must be non-empty without trailing slash")
    if not isinstance(services, list) or not services:
        raise ReleaseDeployError("deployment.services must be a non-empty list")
    normalized: list[dict[str, str]] = []
    seen: set[str] = set()
    for index, service in enumerate(services):
        if not isinstance(service, dict):
            raise ReleaseDeployError(f"deployment.services[{index}] must be an object")
        name = service.get("name")
        container_name = service.get("container_name")
        repository = service.get("image_repository")
        if not all(isinstance(item, str) and item.strip() for item in (name, container_name, repository)):
            raise ReleaseDeployError(
                f"deployment.services[{index}] requires name, container_name and image_repository"
            )
        if name in seen:
            raise ReleaseDeployError(f"duplicate deployment service: {name}")
        seen.add(name)
        normalized.append(
            {"name": name, "container_name": container_name, "image_repository": repository}
        )
    return {
        "aws_account_id": account,
        "aws_region": region,
        "cluster": cluster,
        "registry_prefix": registry_prefix,
        "services": normalized,
        "smoke_urls": [str(url) for url in deployment.get("smoke_urls", []) if isinstance(url, str)],
    }


def _run_aws(aws_bin: str, region: str, arguments: list[str], *, parse_json: bool = True) -> Any:
    command = [aws_bin, *arguments, "--region", region, "--output", "json"]
    completed = subprocess.run(command, text=True, capture_output=True, check=False)
    if completed.returncode != 0:
        raise ReleaseDeployError(
            f"aws command failed ({' '.join(arguments[:2])}): {completed.stderr.strip()[-400:]}"
        )
    if not parse_json:
        return completed.stdout
    output = completed.stdout.strip()
    return json.loads(output) if output else {}


def _verify_caller_identity(aws_bin: str, deployment: dict[str, Any]) -> dict[str, Any]:
    identity = _run_aws(aws_bin, deployment["aws_region"], ["sts", "get-caller-identity"])
    account = identity.get("Account")
    arn = identity.get("Arn", "")
    if account != deployment["aws_account_id"]:
        raise ReleaseDeployError("AWS caller account does not match approved deployment.aws_account_id")
    if not isinstance(arn, str) or ":root" in arn:
        raise ReleaseDeployError("AWS caller must not be the root identity")
    return identity


def _update_service(aws_bin: str, deployment: dict[str, Any], service: str, task_definition: str) -> None:
    _run_aws(
        aws_bin,
        deployment["aws_region"],
        [
            "ecs",
            "update-service",
            "--cluster",
            deployment["cluster"],
            "--service",
            service,
            "--task-definition",
            task_definition,
            "--deployment-configuration",
            "deploymentCircuitBreaker={enable=true,rollback=true},maximumPercent=200,minimumHealthyPercent=100",
        ],
    )


def _wait_stable(aws_bin: str, deployment: dict[str, Any], services: list[str]) -> None:
    _run_aws(
        aws_bin,
        deployment["aws_region"],
        ["ecs", "wait", "services-stable", "--cluster", deployment["cluster"], "--services", *services],
        parse_json=False,
    )


def _register_digest_task_definition(
    aws_bin: str,
    deployment: dict[str, Any],
    service: dict[str, str],
    image_digest: str,
) -> tuple[str, str | None, str]:
    described_services = _run_aws(
        aws_bin,
        deployment["aws_region"],
        ["ecs", "describe-services", "--cluster", deployment["cluster"], "--services", service["name"]],
    )
    service_rows = [row for row in described_services.get("services", []) if row.get("status") != "DELETED"]
    if not service_rows:
        raise ReleaseDeployError(f"ECS service not found: {service['name']}")
    previous_task_definition = service_rows[0].get("taskDefinition")
    if not isinstance(previous_task_definition, str) or not previous_task_definition:
        raise ReleaseDeployError(f"ECS service has no current task definition: {service['name']}")
    described = _run_aws(
        aws_bin,
        deployment["aws_region"],
        ["ecs", "describe-task-definition", "--task-definition", previous_task_definition],
    )
    task_definition = described.get("taskDefinition")
    if not isinstance(task_definition, dict):
        raise ReleaseDeployError(f"unexpected describe-task-definition response for {service['name']}")
    containers = task_definition.get("containerDefinitions")
    if not isinstance(containers, list):
        raise ReleaseDeployError(f"task definition has no containerDefinitions for {service['name']}")
    matching = [container for container in containers if isinstance(container, dict) and container.get("name") == service["container_name"]]
    if len(matching) != 1:
        raise ReleaseDeployError(
            f"expected exactly one container {service['container_name']} in {service['name']} task definition"
        )
    previous_image = str(matching[0].get("image", ""))
    new_task_definition = {
        key: value for key, value in task_definition.items() if key not in READ_ONLY_TASK_KEYS
    }
    new_container_definitions = []
    for container in new_task_definition["containerDefinitions"]:
        if container.get("name") == service["container_name"]:
            new_container = dict(container)
            new_container["image"] = f"{deployment['registry_prefix']}/{service['image_repository']}@{image_digest}"
            new_container_definitions.append(new_container)
        else:
            new_container_definitions.append(container)
    new_task_definition["containerDefinitions"] = new_container_definitions
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as handle:
        json.dump(new_task_definition, handle)
        input_path = handle.name
    try:
        registered = _run_aws(
            aws_bin,
            deployment["aws_region"],
            ["ecs", "register-task-definition", "--cli-input-json", f"file://{input_path}"],
        )
    finally:
        Path(input_path).unlink(missing_ok=True)
    new_arn = registered.get("taskDefinition", {}).get("taskDefinitionArn")
    if not isinstance(new_arn, str) or not new_arn:
        raise ReleaseDeployError(f"register-task-definition did not return an ARN for {service['name']}")
    previous_digest_match = re.search(r"@(sha256:[0-9a-f]{64})$", previous_image)
    previous_digest = previous_digest_match.group(1) if previous_digest_match else None
    return previous_task_definition, previous_digest, new_arn


def _write_evidence(path: Path, payload: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _rollback_services(aws_bin: str, deployment: dict[str, Any], updates: list[dict[str, Any]]) -> bool:
    success = True
    for update in reversed(updates):
        try:
            _update_service(aws_bin, deployment, update["service"], update["previous_task_definition"])
        except ReleaseDeployError:
            success = False
    try:
        _wait_stable(aws_bin, deployment, [update["service"] for update in updates])
    except ReleaseDeployError:
        success = False
    return success


def apply_release(
    bundle_path: Path,
    report_path: Path,
    *,
    expected_sha: str,
    expected_digest: str,
    expected_environment: str,
    evidence_dir: Path,
    aws_bin: str,
) -> dict[str, Any]:
    passed, summary, errors = verify_promotion(
        bundle_path,
        report_path,
        expected_sha=expected_sha,
        expected_digest=expected_digest,
        expected_environment=expected_environment,
    )
    if not passed:
        raise ReleaseDeployError("promotion verification failed: " + "; ".join(errors))
    if os.environ.get("RELEASE_APPROVED") != "1":
        raise ReleaseDeployError("RELEASE_APPROVED=1 is required for --apply (defence in depth on protected environment)")
    bundle = _load_json(bundle_path)
    deployment = _deployment_configuration(bundle)
    if deployment["aws_account_id"] == "000000000000":
        raise ReleaseDeployError("deployment.aws_account_id must be an approved real 12-digit account ID, not zero example")
    identity = _verify_caller_identity(aws_bin, deployment)
    updates: list[dict[str, Any]] = []
    try:
        for service in deployment["services"]:
            previous_task, previous_digest, new_task = _register_digest_task_definition(
                aws_bin, deployment, service, expected_digest
            )
            updates.append(
                {
                    "service": service["name"],
                    "container_name": service["container_name"],
                    "previous_task_definition": previous_task,
                    "previous_image_digest": previous_digest,
                    "new_task_definition": new_task,
                }
            )
        for update in updates:
            _update_service(aws_bin, deployment, update["service"], update["new_task_definition"])
        _wait_stable(aws_bin, deployment, [item["service"] for item in updates])
        evidence = {
            "reference": "56",
            "applied": True,
            "applied_at": utc_now(),
            "environment": expected_environment,
            "git_sha": expected_sha,
            "image_digest": expected_digest,
            "caller_identity_arn": identity.get("Arn"),
            "aws_region": deployment["aws_region"],
            "cluster": deployment["cluster"],
            "services": updates,
            "rollback_available": True,
            "bundle_digest": summary["bundle_digest"],
        }
        _write_evidence(evidence_dir / "deployment-evidence.json", evidence)
        return evidence
    except Exception as error:
        rollback_success = _rollback_services(aws_bin, deployment, updates) if updates else False
        rollback_evidence = {
            "reference": "56",
            "rollback_triggered": True,
            "trigger_error": f"{type(error).__name__}: {error}",
            "rollback_verified": rollback_success,
            "rolled_back_at": utc_now(),
            "environment": expected_environment,
            "git_sha": expected_sha,
            "image_digest": expected_digest,
            "previous_task_definitions": [
                {
                    "service": item["service"],
                    "previous_task_definition": item["previous_task_definition"],
                    "previous_image_digest": item["previous_image_digest"],
                }
                for item in updates
            ],
            "cloud_actions": "EXECUTED_BY_APPROVED_DEPLOY_SCRIPT",
        }
        _write_evidence(evidence_dir / "rollback-evidence.json", rollback_evidence)
        raise ReleaseDeployError(
            f"deployment failed and rollback_verified={rollback_success}: {error}"
        ) from error


def manual_rollback(
    deployment_evidence_path: Path,
    *,
    evidence_dir: Path,
    aws_bin: str,
) -> dict[str, Any]:
    evidence = _load_json(deployment_evidence_path)
    if evidence.get("applied") is not True:
        raise ReleaseDeployError("deployment evidence does not describe an applied release")
    if os.environ.get("RELEASE_ROLLBACK_APPROVED") != "1":
        raise ReleaseDeployError("RELEASE_ROLLBACK_APPROVED=1 is required for manual rollback")
    updates = evidence.get("services", [])
    if not isinstance(updates, list) or not updates:
        raise ReleaseDeployError("deployment evidence has no service updates to roll back")
    deployment = {
        "aws_region": str(evidence.get("aws_region", "")),
        "cluster": str(evidence.get("cluster", "")),
    }
    if not deployment["aws_region"] or not deployment["cluster"]:
        raise ReleaseDeployError("deployment evidence missing aws_region or cluster")
    rollback_success = _rollback_services(aws_bin, deployment, updates)
    rollback_evidence = {
        "reference": "56",
        "manual_rollback": True,
        "rollback_verified": rollback_success,
        "rolled_back_at": utc_now(),
        "cluster": deployment["cluster"],
        "git_sha": evidence.get("git_sha"),
        "image_digest": evidence.get("image_digest"),
        "previous_task_definitions": [
            {
                "service": item.get("service"),
                "previous_task_definition": item.get("previous_task_definition"),
                "previous_image_digest": item.get("previous_image_digest"),
            }
            for item in updates
            if isinstance(item, dict)
        ],
        "cloud_actions": "EXECUTED_BY_APPROVED_ROLLBACK_SCRIPT",
    }
    _write_evidence(evidence_dir / "rollback-evidence.json", rollback_evidence)
    if not rollback_success:
        raise ReleaseDeployError("manual rollback did not reach stable state")
    return rollback_evidence


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Immutable-digest ECS release deployment/rollback helper")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--expected-sha", required=True)
    parser.add_argument("--expected-digest", required=True)
    parser.add_argument("--expected-environment", default="aws-dev")
    parser.add_argument("--evidence-dir", default="release-evidence")
    parser.add_argument("--aws-bin", default="aws")
    parser.add_argument("--apply", action="store_true")
    parser.add_argument("--rollback", action="store_true")
    parser.add_argument("--deployment-evidence", default="")
    args = parser.parse_args(argv)
    evidence_dir = Path(args.evidence_dir)
    try:
        if args.apply and args.rollback:
            raise ReleaseDeployError("choose either --apply or --rollback, not both")
        if args.rollback:
            if not args.deployment_evidence:
                raise ReleaseDeployError("--rollback requires --deployment-evidence")
            evidence = manual_rollback(
                Path(args.deployment_evidence), evidence_dir=evidence_dir, aws_bin=args.aws_bin
            )
            print(json.dumps(evidence, indent=2, sort_keys=True))
            return 0
        passed, summary, errors = verify_promotion(
            Path(args.bundle),
            Path(args.report),
            expected_sha=args.expected_sha,
            expected_digest=args.expected_digest,
            expected_environment=args.expected_environment,
        )
        if not passed:
            raise ReleaseDeployError("promotion verification failed: " + "; ".join(errors))
        bundle = _load_json(Path(args.bundle))
        deployment = _deployment_configuration(bundle)
        plan = {
            "reference": "56",
            "mode": "apply" if args.apply else "plan",
            "cloud_actions": "NOT_EXECUTED_BY_PLAN" if not args.apply else "REQUESTED_BY_APPROVED_APPLY",
            "release": summary.get("release"),
            "deployment": deployment,
            "bundle_digest": summary["bundle_digest"],
        }
        if not args.apply:
            print(json.dumps(plan, indent=2, sort_keys=True))
            return 0
        evidence = apply_release(
            Path(args.bundle),
            Path(args.report),
            expected_sha=args.expected_sha,
            expected_digest=args.expected_digest,
            expected_environment=args.expected_environment,
            evidence_dir=evidence_dir,
            aws_bin=args.aws_bin,
        )
        print(json.dumps(evidence, indent=2, sort_keys=True))
        return 0
    except Exception as error:
        print(f"deploy_release failed: {type(error).__name__}: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 9 — `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/generate_deployment_report.py` — NEW (file 9 of 21 for reference 56)

CLI gate/report generator: loads policy/bundle, includes workflow audit, writes JSON/Markdown and exits nonzero on FAILED/blocked.

````python
#!/usr/bin/env python3
"""Generate and enforce the automated deployment/release report (reference 56).

Evaluates a pipeline evidence bundle with the mandatory policy, includes
GitHub Actions workflow audit by default, writes JSON/Markdown reports and exits
non-zero whenever any required category is FAIL/ SKIPPED / NOT_EXECUTED / missing
or the promotion/report invariants fail. Never marks APPROVED or RELEASED.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from release_gate.gate import evaluate_bundle, load_policy, render_markdown

DEFAULT_WORKFLOWS_DIR = PACKAGE_ROOT.parents[1] / ".github" / "workflows"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate automated deployment/release report gate")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--policy", default=str(PACKAGE_ROOT / "config" / "release_gate_policy.json"))
    parser.add_argument("--stage", choices=["pre-deploy", "final"], default="final")
    parser.add_argument("--workflows-dir", default=str(DEFAULT_WORKFLOWS_DIR))
    parser.add_argument("--allow-test-fixture", action="store_true")
    parser.add_argument("--output-json", default="")
    parser.add_argument("--output-markdown", default="")
    args = parser.parse_args(argv)
    try:
        policy = load_policy(args.policy)
        bundle = json.loads(Path(args.bundle).read_text(encoding="utf-8"))
        report = evaluate_bundle(
            bundle,
            policy=policy,
            stage=args.stage,
            allow_test_fixture=args.allow_test_fixture,
            workflows_dir=Path(args.workflows_dir),
        )
    except Exception as error:
        print(f"deployment report failed to evaluate: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    if args.output_json:
        output_path = Path(args.output_json)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    if args.output_markdown:
        output_path = Path(args.output_markdown)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(render_markdown(report), encoding="utf-8")
    summary = {
        "reference": report["reference"],
        "stage": report["stage"],
        "gate_result": report["gate_result"],
        "deployment_blocked": report["deployment_blocked"],
        "final_release_report": report["final_release_report"],
        "human_approval_required": report["human_approval_required"],
        "release_approval": report["release_approval"],
        "test_fixture_mode": report["test_fixture_mode"],
        "source_bundle_digest": report["source_bundle_digest"],
        "categories": {item["category"]: item["status"] for item in report["categories"]},
        "blocking_reasons": report["blocking_reasons"],
        "workflow_audit_passed": None
        if report["workflow_audit"] is None
        else report["workflow_audit"].get("passed"),
        "cloud_actions": report["cloud_actions"],
    }
    print(json.dumps(summary, indent=2, sort_keys=True))
    return 0 if report["gate_result"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 10 — `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/run_and_record.py` — NEW (file 10 of 21 for reference 56)

Initializes pipeline_executed bundle and executes real checks, recording status/exit code/timing/log SHA-256 digest into bundle.

````python
#!/usr/bin/env python3
"""Execute a real command and record its actual result into an evidence bundle.

Used by approved CI/pipeline jobs to produce pipeline_executed evidence. It does
not call any cloud API itself; the command it runs must be an approved pipeline
check. Failure still records a FAIL check and exits non-zero so the release gate
blocks deployment.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import subprocess
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from release_gate.gate import load_policy


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def initialize_bundle(
    path: Path,
    *,
    release_id: str,
    git_sha: str,
    image_digest: str,
    environment: str,
) -> dict[str, Any]:
    bundle = {
        "schema_version": 1,
        "reference": "56",
        "evidence_kind": "pipeline_executed",
        "release": {
            "release_id": release_id,
            "git_sha": git_sha,
            "image_digest": image_digest,
            "environment": environment,
            "created_at": utc_now(),
            "zero_cost_claimed": False,
            "feature_parity_claimed": False,
            "cross_cloud_equivalence_claimed": False,
            "end_to_end_quantum_safe_claimed": False,
        },
        "checks": [],
    }
    _write_bundle(path, bundle)
    return bundle


def _write_bundle(path: Path, bundle: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(json.dumps(bundle, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    os.chmod(temporary, 0o600)
    temporary.replace(path)


def record_command(
    bundle_path: Path,
    *,
    category: str,
    name: str,
    command: str,
    details: dict[str, Any] | None = None,
    evidence_dir: Path | None = None,
    timeout_seconds: float = 1800.0,
) -> tuple[dict[str, Any], int]:
    policy = load_policy()
    if category not in policy.get("mandatory_categories", []):
        raise ValueError(f"unknown mandatory category: {category}")
    if not command.strip():
        raise ValueError("command must be non-empty")
    if bundle_path.is_file():
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    else:
        raise ValueError(f"bundle must be initialized first: {bundle_path}")
    output_dir = evidence_dir if evidence_dir is not None else bundle_path.parent / "evidence"
    output_dir.mkdir(parents=True, exist_ok=True)
    started_at = utc_now()
    started = time.perf_counter()
    try:
        completed = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout_seconds,
            check=False,
        )
        returncode = int(completed.returncode)
        stdout = completed.stdout
        stderr = completed.stderr
    except subprocess.TimeoutExpired as error:
        returncode = 124
        stdout = error.stdout.decode("utf-8", errors="replace") if isinstance(error.stdout, bytes) else (error.stdout or "")
        stderr = (
            (error.stderr.decode("utf-8", errors="replace") if isinstance(error.stderr, bytes) else (error.stderr or ""))
            + f"\nTIMEOUT after {timeout_seconds} seconds"
        )
    elapsed = time.perf_counter() - started
    log_path = output_dir / f"{category}.log"
    log_text = (
        f"category: {category}\n"
        f"name: {name}\n"
        f"command: {command}\n"
        f"started_at: {started_at}\n"
        f"exit_code: {returncode}\n"
        f"duration_seconds: {elapsed:.6f}\n"
        + "--- stdout ---\n"
        + stdout
        + "\n--- stderr ---\n"
        + stderr
        + "\n"
    )
    log_path.write_text(log_text, encoding="utf-8")
    digest = hashlib.sha256(log_text.encode("utf-8")).hexdigest()
    check = {
        "category": category,
        "name": name,
        "status": "PASS" if returncode == 0 else "FAIL",
        "command": command,
        "exit_code": returncode,
        "executed_at": started_at,
        "duration_seconds": round(elapsed, 6),
        "evidence_digest": digest,
        "evidence_log": str(log_path.name),
        "details": details or {},
    }
    checks = bundle.get("checks")
    if not isinstance(checks, list):
        checks = []
    checks = [existing for existing in checks if not (isinstance(existing, dict) and existing.get("category") == category)]
    checks.append(check)
    bundle["checks"] = checks
    _write_bundle(bundle_path, bundle)
    return check, returncode


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Initialize evidence bundle or execute/record a real pipeline check")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--init", action="store_true")
    parser.add_argument("--release-id", default="")
    parser.add_argument("--git-sha", default="")
    parser.add_argument("--image-digest", default="")
    parser.add_argument("--environment", default="aws-dev")
    parser.add_argument("--category", default="")
    parser.add_argument("--name", default="")
    parser.add_argument("--command", default="")
    parser.add_argument("--details", default="", help="JSON object details for the check")
    parser.add_argument("--details-file", default="")
    parser.add_argument("--evidence-dir", default="")
    parser.add_argument("--timeout-seconds", type=float, default=1800.0)
    args = parser.parse_args(argv)
    bundle_path = Path(args.bundle)
    try:
        if args.init:
            if not args.release_id or not args.git_sha or not args.image_digest:
                print("--init requires --release-id --git-sha --image-digest", file=sys.stderr)
                return 2
            bundle = initialize_bundle(
                bundle_path,
                release_id=args.release_id,
                git_sha=args.git_sha,
                image_digest=args.image_digest,
                environment=args.environment,
            )
            print(json.dumps({"initialized": str(bundle_path), "evidence_kind": bundle["evidence_kind"], "release": bundle["release"]}, sort_keys=True))
            return 0
        if not args.category or not args.name or not args.command:
            print("recording requires --category --name --command", file=sys.stderr)
            return 2
        details: dict[str, Any] = {}
        if args.details_file:
            details = json.loads(Path(args.details_file).read_text(encoding="utf-8"))
        if args.details:
            details = json.loads(args.details)
        check, returncode = record_command(
            bundle_path,
            category=args.category,
            name=args.name,
            command=args.command,
            details=details,
            evidence_dir=Path(args.evidence_dir) if args.evidence_dir else None,
            timeout_seconds=args.timeout_seconds,
        )
        print(json.dumps(check, sort_keys=True))
        return 0 if returncode == 0 else 1
    except Exception as error:
        print(f"run_and_record failed: {type(error).__name__}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 11 — `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/run-local-validation.sh` — NEW (file 11 of 21 for reference 56)

Eight-stage offline validation: syntax/YAML, scan, 17 tests, workflow audit, synthetic PASS gate self-test, honest blocked local-readiness report, secret scans and reference validator.

````bash
#!/usr/bin/env bash
# Offline/local-only validation for reference 56 release/deployment report gate.
# Executes gate tests, workflow audit, synthetic test-fixture PASS path, honest
# local-readiness FAILED/blocked path, scanners and doc validator. Never calls
# AWS/Azure/GCP, never deploys, rolls back or modifies cloud resources.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_ROOT="$(cd "$PACKAGE_DIR/../.." && pwd)"
WORKSPACE_ROOT="$(cd "$PACKAGE_DIR/../../../.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/rgate56-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python sources, checking shell syntax and parsing config/fixtures..."
python3 - "$PACKAGE_DIR" <<'PY'
from pathlib import Path
import json
import sys

package = Path(sys.argv[1])
files = sorted(path for path in package.rglob("*.py") if "__pycache__" not in path.parts)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
for json_path in sorted(package.rglob("*.json")):
    json.loads(json_path.read_text(encoding="utf-8"))
print(f"Python syntax compiled without bytecode writes for {len(files)} files; JSON config/fixtures parsed.")
PY
bash -n "$PACKAGE_DIR/scripts/run-local-validation.sh"
python3 - "$APP_ROOT/.github/workflows" <<'PY'
from pathlib import Path
import sys
import yaml
root = Path(sys.argv[1])
files = sorted(path for path in root.iterdir() if path.suffix in {".yml", ".yaml"})
assert files, "no workflow files found"
for path in files:
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    assert isinstance(data, dict), f"workflow root must be mapping: {path}"
print(f"Parsed {len(files)} workflow YAML files.")
PY

echo "[2/8] Scanning release-gate package and workflows for secrets/state/markers/suppressions..."
python3 "$PACKAGE_DIR/scripts/scan_project.py"

echo "[3/8] Running offline release-gate, workflow-audit, fake-aws deploy/rollback and loopback smoke tests..."
cd "$PACKAGE_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Auditing GitHub Actions workflows (pinned SHAs, OIDC, manual environment, rollback/post-deploy)..."
python3 "$PACKAGE_DIR/scripts/validate_workflows.py" --output "$TMP_ROOT/workflow-audit.json" > /dev/null
python3 - "$TMP_ROOT/workflow-audit.json" <<'PY'
from pathlib import Path
import json, sys
audit = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert audit["passed"] is True, audit["errors"]
assert audit["manual_environment_approval_required"] is True
assert audit["cloud_actions"] == "NOT EXECUTED"
assert {item["file"] for item in audit["workflows"]} == {"ci.yml", "release-deploy.yml"}
print("Workflow audit passed: ci.yml + release-deploy.yml pinned/OIDC/manual-environment/rollback valid; cloud_actions=NOT EXECUTED.")
PY

echo "[5/8] Checking synthetic gate-contract PASS path in explicit test-fixture mode..."
python3 "$PACKAGE_DIR/scripts/generate_deployment_report.py" \
  --bundle "$PACKAGE_DIR/fixtures/complete_pass_bundle.json" \
  --stage final --allow-test-fixture \
  --output-json "$TMP_ROOT/pass-report.json" \
  --output-markdown "$TMP_ROOT/pass-report.md" > "$TMP_ROOT/pass-summary.json"
python3 - "$TMP_ROOT/pass-report.json" "$TMP_ROOT/pass-report.md" <<'PY'
from pathlib import Path
import json, sys
report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
markdown = Path(sys.argv[2]).read_text(encoding="utf-8")
assert report["gate_result"] == "PASS" and report["deployment_blocked"] is False
assert report["test_fixture_mode"] is True
assert report["human_approval_required"] is True
assert report["release_approval"] == "NOT_APPROVED_BY_GATE"
assert report["cloud_actions"] == "NOT EXECUTED"
assert len(report["categories"]) == 19
assert all(item["status"] == "PASS" for item in report["categories"])
assert report["workflow_audit"]["passed"] is True
assert "Deployment Report — Reference 56 — PASS" in markdown
assert "never approves/releases" in markdown
print("Synthetic gate-contract PASS path passed under explicit test-fixture mode (not release evidence; human approval required).")
PY

echo "[6/8] Checking honest local-readiness bundle returns FAILED and blocks deployment..."
set +e
python3 "$PACKAGE_DIR/scripts/generate_deployment_report.py" \
  --bundle "$PACKAGE_DIR/fixtures/local_readiness_bundle.json" \
  --stage final \
  --output-json "$TMP_ROOT/blocked-report.json" \
  --output-markdown "$TMP_ROOT/blocked-report.md" > "$TMP_ROOT/blocked-summary.json"
BLOCKED_EXIT=$?
set -e
if [[ "$BLOCKED_EXIT" -eq 0 ]]; then
  echo "local readiness bundle unexpectedly passed the release gate" >&2
  exit 1
fi
python3 - "$TMP_ROOT/blocked-report.json" <<'PY'
from pathlib import Path
import json, sys
report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["gate_result"] == "FAILED" and report["deployment_blocked"] is True
assert report["human_approval_required"] is True
assert report["release_approval"] == "NOT_APPROVED_BY_GATE"
statuses = {item["category"]: item["status"] for item in report["categories"]}
assert len(statuses) == 19 and set(statuses.values()) == {"NOT_EXECUTED"}
assert len(report["blocking_reasons"]) >= 19
print("Local readiness bundle correctly returned FAILED and blocked deployment (19 mandatory categories NOT_EXECUTED).")
PY

echo "[7/8] Running existing secret-scan compatibility gate on package and workflows..."
python3 "$APP_ROOT/scripts/verify_secrets_scan.py" --root "$PACKAGE_DIR"
python3 "$APP_ROOT/scripts/verify_secrets_scan.py" --root "$APP_ROOT/.github/workflows"

echo "[8/8] Validating reference 56 exact file sections, diagrams, policy/workflow/docs and map..."
python3 "$PACKAGE_DIR/scripts/verify_reference_56.py"

echo "LOCAL VALIDATION PASSED: release gate PASS/FAILED logic, pinned/OIDC/manual-environment workflow audit, fake-aws immutable-digest deploy/rollback helper, loopback smoke probe, scanners and reference 56 doc/map validation succeeded with NO AWS/Azure/GCP cloud calls."
````

### File 12 — `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/scan_project.py` — NEW (file 12 of 21 for reference 56)

Offline scanner for secrets, state/plan files, task markers, suppressions, static AWS credential variables and unsafe workflow tokens across package/workflows.

````python
#!/usr/bin/env python3
"""Offline secret/marker/suppression/workflow-safety scan for reference 56.

Scans the release-gate package and GitHub Actions workflow directory by default.
Never executes workflows, calls AWS or mutates release evidence.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
APP_ROOT = PROJECT_ROOT.parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_ROOTS = [PROJECT_ROOT, APP_ROOT / ".github" / "workflows"]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", "release-evidence"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".yml", ".yaml", ".txt", ".toml", ".cfg", ".ini", ".gitignore", "",
}
FORBIDDEN_NAMES = {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan"}
FORBIDDEN_SUFFIXES = {".pyc", ".pyo", ".tfstate", ".tfplan"}
MAX_FILE_BYTES = 1_000_000
FORBIDDEN_PATTERNS = [
    ("task marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK")),
    (
        "lint/type suppression",
        re.compile(
            "#\\s*no" + "qa\\b|#\\s*type:\\s*" + "ignore\\b|@ts-" + "ignore|@ts-"
            + "expect-error|@Suppress" + "Warnings"
        ),
    ),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|" + r"\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    (
        "hardcoded secret assignment",
        re.compile(r"(?i)\b(password|passwd|secret|client_secret)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
    ("static AWS credential variable", re.compile("AWS_ACCESS_KEY" + "_ID|AWS_SECRET_ACCESS" + "_KEY|AWS_SESSION" + "_TOKEN")),
    ("unsafe GitHub trigger", re.compile("pull_request" + "_target")),
    ("write-all workflow permission", re.compile("permissions:\\s*write" + "-all")),
]


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]] if len(sys.argv) > 1 else [p.resolve() for p in DEFAULT_ROOTS]
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    policy_definition_path = (PROJECT_ROOT / "config" / "release_gate_policy.json").resolve()
    for project_root in roots:
        for path in sorted(project_root.rglob("*")):
            relative_parts = path.relative_to(project_root).parts
            if any(part in SKIP_DIRS for part in relative_parts):
                continue
            if path.resolve() in {self_path, policy_definition_path}:
                continue
            if path.name in FORBIDDEN_NAMES or any(path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
                findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: forbidden state/secret/plan file")
                continue
            if not path.is_file():
                continue
            if path.name != ".gitignore" and path.suffix not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                content = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            scanned += 1
            relative = path.relative_to(WORKSPACE_ROOT)
            for line_number, line in enumerate(content.splitlines(), start=1):
                for label, pattern in FORBIDDEN_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"RELEASE-GATE SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"RELEASE-GATE SCAN PASSED: scanned {scanned} text files; no secrets, state/plan files, "
        "task markers, suppressions, static AWS credential variables or unsafe workflow tokens found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 13 — `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/validate_workflows.py` — NEW (file 13 of 21 for reference 56)

CLI wrapper for workflow policy audit; emits JSON and exits nonzero on errors.

````python
#!/usr/bin/env python3
"""Validate GitHub Actions workflows against reference 56 CI/CD policy."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from release_gate.gate import load_policy
from release_gate.workflow_audit import audit_workflows

DEFAULT_WORKFLOWS_DIR = PACKAGE_ROOT.parents[1] / ".github" / "workflows"


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Audit GitHub Actions workflows for reference 56 CI/CD policy")
    parser.add_argument("--workflows-dir", default=str(DEFAULT_WORKFLOWS_DIR))
    parser.add_argument("--policy", default=str(PACKAGE_ROOT / "config" / "release_gate_policy.json"))
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)
    policy = load_policy(args.policy)
    report = audit_workflows(Path(args.workflows_dir), policy=policy)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 14 — `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/verify_post_deploy.py` — NEW (file 14 of 21 for reference 56)

Approved-URL-only HTTP GET smoke verifier with explicit timeout and JSON evidence; no mutation calls.

````python
#!/usr/bin/env python3
"""Post-deploy smoke verifier for approved release URLs.

Calls only the explicitly supplied approved health URLs with standard-library
HTTP GET, records actual status/latency, and does not call AWS or modify any
resource. Local tests point it at a temporary loopback HTTP server; cloud URLs
are NOT EXECUTED by local validation.
"""

from __future__ import annotations

import argparse
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z")


def probe_url(url: str, timeout_seconds: float) -> dict[str, Any]:
    started = time.perf_counter()
    result: dict[str, Any] = {"url": url, "passed": False}
    try:
        request = Request(url, headers={"Accept": "application/json", "User-Agent": "ecom-release-gate/56"})
        # Explicit approved URL input only; this helper never discovers endpoints.
        with urlopen(request, timeout=timeout_seconds) as response:
            status = int(response.status)
            raw = response.read(65536)
        elapsed_ms = round((time.perf_counter() - started) * 1000.0, 3)
        result.update({"status": status, "latency_ms": elapsed_ms})
        try:
            payload = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            payload = None
        result["json_status"] = payload.get("status") if isinstance(payload, dict) else None
        result["passed"] = status == 200 and result["json_status"] in {"UP", "ok", "OK"}
        if not result["passed"]:
            result["error"] = "expected HTTP 200 with JSON status UP/ok"
    except HTTPError as error:
        result.update({"status": error.code, "error": f"HTTPError {error.code}", "latency_ms": round((time.perf_counter() - started) * 1000.0, 3)})
    except (URLError, TimeoutError, OSError) as error:
        result.update({"status": None, "error": f"{type(error).__name__}: {error}", "latency_ms": round((time.perf_counter() - started) * 1000.0, 3)})
    return result


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Post-deploy smoke probe for approved release URLs")
    parser.add_argument("--url", action="append", default=[], help="Approved health URL (repeatable)")
    parser.add_argument("--bundle", default="", help="Optional release bundle with deployment.smoke_urls")
    parser.add_argument("--timeout-seconds", type=float, default=10.0)
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)
    urls = list(args.url)
    bundle_path = Path(args.bundle) if args.bundle else None
    if bundle_path is not None and bundle_path.is_file():
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        deployment = bundle.get("deployment", {})
        if isinstance(deployment, dict):
            configured = deployment.get("smoke_urls", [])
            if isinstance(configured, list):
                urls.extend(str(item) for item in configured if isinstance(item, str))
    urls = list(dict.fromkeys(urls))
    if not urls:
        print("no smoke URLs supplied", file=sys.stderr)
        return 2
    results = [probe_url(url, args.timeout_seconds) for url in urls]
    passed = all(item["passed"] for item in results)
    payload = {
        "reference": "56",
        "checked_at": utc_now(),
        "smoke_passed": passed,
        "checks": results,
        "checks_count": len(results),
        "cloud_actions": "EXECUTED_ONLY_WHEN_CALLED_BY_APPROVED_WORKFLOW",
        "note": "Smoke probes only check the supplied approved URLs; they do not prove complete service correctness or zero cost.",
    }
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 15 — `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/verify_promotion.py` — NEW (file 15 of 21 for reference 56)

Pure validation of bundle/report digest binding, expected git SHA/image digest/environment, gate PASS and non-synthetic evidence.

````python
#!/usr/bin/env python3
"""Verify release evidence/report promotion consistency before any deployment."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
SRC_ROOT = PACKAGE_ROOT / "src"
if str(SRC_ROOT) not in sys.path:
    sys.path.insert(0, str(SRC_ROOT))

from release_gate.promotion import verify_promotion


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify release promotion consistency")
    parser.add_argument("--bundle", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--expected-sha", required=True)
    parser.add_argument("--expected-digest", required=True)
    parser.add_argument("--expected-environment", default="aws-dev")
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)
    passed, summary, errors = verify_promotion(
        Path(args.bundle),
        Path(args.report),
        expected_sha=args.expected_sha,
        expected_digest=args.expected_digest,
        expected_environment=args.expected_environment,
    )
    payload = {"passed": passed, "errors": errors, "summary": summary}
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(payload, indent=2, sort_keys=True))
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 16 — `04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/verify_reference_56.py` — NEW (file 16 of 21 for reference 56)

Offline validator for exact doc sections/disclosures/Mermaid, policy/fixture/workflow/deploy/smoke guardrails, residue and map invariants.

````python
#!/usr/bin/env python3
"""Offline validator for reference 56 release/deployment report gate.

Checks exact full-file sections, required headings/disclosures, 10 numbered
high-contrast Mermaid diagrams, policy/fixture/workflow/deploy guardrails,
clean cache/evidence residue and service-map row/pointer invariants. It never
calls a cloud API, executes a workflow or deploys/rolls back anything.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
APP_ROOT = PACKAGE_ROOT.parents[1]
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
POLICY_PATH = PACKAGE_ROOT / "config" / "release_gate_policy.json"
PASS_FIXTURE_PATH = PACKAGE_ROOT / "fixtures" / "complete_pass_bundle.json"
BLOCKED_FIXTURE_PATH = PACKAGE_ROOT / "fixtures" / "local_readiness_bundle.json"
WORKFLOWS_DIR = APP_ROOT / ".github" / "workflows"
PKG_REL = "04_APPLICATION/ecommerce-platform/platform/release-gate"
APP_REL = "04_APPLICATION/ecommerce-platform"

EXPECTED_FILES = [
    f"{APP_REL}/.github/workflows/ci.yml",
    f"{APP_REL}/.github/workflows/release-deploy.yml",
    f"{PKG_REL}/.gitignore",
    f"{PKG_REL}/README.md",
    f"{PKG_REL}/config/release_gate_policy.json",
    f"{PKG_REL}/fixtures/complete_pass_bundle.json",
    f"{PKG_REL}/fixtures/local_readiness_bundle.json",
    f"{PKG_REL}/scripts/deploy_release.py",
    f"{PKG_REL}/scripts/generate_deployment_report.py",
    f"{PKG_REL}/scripts/run_and_record.py",
    f"{PKG_REL}/scripts/run-local-validation.sh",
    f"{PKG_REL}/scripts/scan_project.py",
    f"{PKG_REL}/scripts/validate_workflows.py",
    f"{PKG_REL}/scripts/verify_post_deploy.py",
    f"{PKG_REL}/scripts/verify_promotion.py",
    f"{PKG_REL}/scripts/verify_reference_56.py",
    f"{PKG_REL}/src/release_gate/__init__.py",
    f"{PKG_REL}/src/release_gate/gate.py",
    f"{PKG_REL}/src/release_gate/promotion.py",
    f"{PKG_REL}/src/release_gate/workflow_audit.py",
    f"{PKG_REL}/tests/test_release_gate.py",
]

REQUIRED_HEADINGS = [
    "# 56 — Release/Deployment Report Gate and Final Audit: Evidence Policy, CI/CD Guardrails, Immutable Digest Promotion and Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud-only deployment/release procedure (documented only, NOT EXECUTED)",
    "## Turn record / chat transcript",
]
FILE_SECTION_PATTERN = re.compile(
    r"^### File \d+ — `(?P<path>[^`]+)`[^\n]*\n\n"
    r".*?\n\n"
    r"````[A-Za-z0-9_-]*\n"
    r"(?P<content>.*?)\n"
    r"````\n",
    re.M | re.S,
)
REQUIRED_DISCLOSURES = [
    "NOT EXECUTED",
    "local/offline",
    "Python 3.12.12",
    "D-052",
    "GitHub Actions",
    "OIDC",
    "manual environment approval",
    "immutable",
    "digest",
    "rollback",
    "deployment smoke",
    "teardown",
    "residual",
    "coverage",
    "100%",
    "business/security decision",
    "documented exceptions",
    "OpenAPI",
    "AsyncAPI",
    "JSON Schema",
    "chaos",
    "black-box",
    "load/SLO",
    "PQC",
    "multicloud",
    "Terraform fmt/validate/test/plan",
    "security",
    "policy",
    "PASS",
    "FAIL",
    "SKIPPED",
    "NOT_EXECUTED",
    "human approval",
    "APPROVED",
    "RELEASED",
    "zero cost",
    "feature parity",
    "cross-cloud equivalence",
    "reference 55",
    "reference 57",
    "budget",
    "approval",
    "typed",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 56 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
    for index, error in enumerate(errors, start=1):
        print(f"  {index:02d}. {error}", file=sys.stderr)
    return 1


def table_width_errors(text: str, label: str) -> list[str]:
    errors: list[str] = []
    in_fence = False
    in_table = False
    expected = 0
    start_line = 0
    for line_number, line in enumerate(text.splitlines(), start=1):
        if line.startswith("```"):
            in_fence = not in_fence
            in_table = False
            expected = 0
            continue
        if in_fence:
            continue
        if line.startswith("|"):
            count = line.count("|")
            if not in_table:
                in_table = True
                expected = count
                start_line = line_number
            elif count != expected:
                errors.append(
                    f"{label}:{line_number}: table starting line {start_line} has {count} "
                    f"pipe characters, expected {expected}"
                )
        else:
            in_table = False
            expected = 0
    return errors


def validate_doc() -> tuple[list[str], int, int]:
    errors: list[str] = []
    if not DOC_PATH.is_file():
        return [f"reference doc missing: {DOC_PATH}"], 0, 0
    doc = DOC_PATH.read_text(encoding="utf-8")
    for heading in REQUIRED_HEADINGS:
        if heading not in doc:
            errors.append(f"missing required heading: {heading}")
    last_turn_record = doc.rfind("## Turn record / chat transcript")
    if last_turn_record < 0:
        errors.append("turn record heading missing")
    elif doc[last_turn_record + 2:].find("\n## ") >= 0:
        errors.append("turn record must be the final H2 section of the document")

    sections = list(FILE_SECTION_PATTERN.finditer(doc))
    documented_paths = [match.group("path") for match in sections]
    if documented_paths != EXPECTED_FILES:
        errors.append(
            "full-file section list/order mismatch: "
            f"documented={documented_paths} expected={EXPECTED_FILES}"
        )
    for match in sections:
        relative = match.group("path")
        actual_path = WORKSPACE_ROOT / relative
        if not actual_path.is_file():
            errors.append(f"documented file does not exist: {relative}")
            continue
        actual = actual_path.read_text(encoding="utf-8")
        captured = match.group("content")
        if not actual.endswith("\n"):
            errors.append(f"actual file must end with newline for exact section comparison: {relative}")
            continue
        if captured + "\n" != actual:
            errors.append(f"full-file section differs from actual file: {relative}")
    if len(sections) != len(EXPECTED_FILES):
        errors.append(f"expected {len(EXPECTED_FILES)} exact file sections, found {len(sections)}")

    mermaid_blocks = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    diagram_headings = re.findall(r"^### Diagram 56\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, {len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != REQUIRED_MERMAID_COUNT:
        errors.append(f"expected {REQUIRED_MERMAID_COUNT} Mermaid diagrams, found {len(mermaid_blocks)}")
    numbered = [int(number) for number in diagram_headings]
    if numbered != list(range(1, len(mermaid_blocks) + 1)):
        errors.append(f"Mermaid diagram headings must be numbered sequentially from 1: {numbered}")
    for index, block in enumerate(mermaid_blocks, start=1):
        if "classDef" not in block:
            errors.append(f"Mermaid diagram {index} is missing high-contrast classDef styling")
        if "%%{init:" not in block:
            errors.append(f"Mermaid diagram {index} is missing the high-contrast init theme")
        flow_decl = re.search(r"^\s*(flowchart|graph)\s", block, re.M)
        class_decl = block.find("classDef")
        if not flow_decl:
            errors.append(f"Mermaid diagram {index} has no flowchart declaration")
        elif class_decl >= 0 and flow_decl.start() > class_decl:
            errors.append(f"Mermaid diagram {index} must declare flowchart before classDef")
        if not re.search(r"\b[A-Z]{1,3}\d+\b", block):
            errors.append(f"Mermaid diagram {index} has no numbered nodes")
    for phrase in REQUIRED_DISCLOSURES:
        if phrase not in doc:
            errors.append(f"missing required honest disclosure/topic: {phrase}")
    placeholder_marker = "PLACE" + "HOLDER"
    if placeholder_marker in doc:
        errors.append(f"document still contains a {placeholder_marker} marker")
    for marker in ("TO" + "DO", "FIX" + "ME", "HA" + "CK"):
        if marker in doc:
            errors.append(f"document contains forbidden task marker: {marker}")
    for suppression in ("# no" + "qa", "# type: " + "ignore", "@Suppress" + "Warnings"):
        if suppression in doc:
            errors.append(f"document contains forbidden suppression: {suppression}")
    errors.extend(table_width_errors(doc, "doc 56"))
    return errors, len(sections), len(mermaid_blocks)


def validate_package_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    expected_workspace = {relative for relative in EXPECTED_FILES}
    actual_workspace: set[str] = set()
    # Validate package tree exactly (includes .gitignore/README/config/fixtures/scripts/src/tests).
    pkg_expected = {path[len(PKG_REL) + 1:] for path in EXPECTED_FILES if path.startswith(PKG_REL + "/")}
    for path in PACKAGE_ROOT.rglob("*"):
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache"} for part in relative_parts):
            errors.append(f"cache residue in release-gate package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if relative_parts and relative_parts[0] == "release-evidence":
            errors.append(f"release-evidence residue in package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(PACKAGE_ROOT).as_posix()
        actual_workspace.add(f"{PKG_REL}/{relative}")
        if path.suffix in {".pyc", ".pyo", ".sqlite", ".sqlite3", ".db", ".log"}:
            errors.append(f"cache/db/log residue in package: {relative}")
        if path.name in {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan"}:
            errors.append(f"state/secret residue in package: {relative}")
    extra = sorted(actual_workspace - {f"{PKG_REL}/{item}" for item in pkg_expected})
    missing = sorted({f"{PKG_REL}/{item}" for item in pkg_expected} - actual_workspace)
    if missing:
        errors.append(f"missing release-gate files: {missing}")
    if extra:
        errors.append(f"unexpected files in release-gate package: {extra}")
    for workflow_relative in (
        f"{APP_REL}/.github/workflows/ci.yml",
        f"{APP_REL}/.github/workflows/release-deploy.yml",
    ):
        if not (WORKSPACE_ROOT / workflow_relative).is_file():
            errors.append(f"missing workflow: {workflow_relative}")
    if len(actual_workspace) + 2 != len(expected_workspace):
        # Exact file-set check is completed by doc section matching; this catches count drift early.
        errors.append("workflow/package file count does not match expected documented file set")
    return errors


def validate_policy_and_fixtures() -> list[str]:
    errors: list[str] = []
    try:
        policy = json.loads(POLICY_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return [f"release gate policy cannot be parsed: {error}"]
    if policy.get("schema_version") != 1 or policy.get("reference") != "56":
        errors.append("policy must declare schema_version 1 and reference 56")
    mandatory = policy.get("mandatory_categories", [])
    if len(mandatory) != 19 or len(set(mandatory)) != 19:
        errors.append("policy must define exactly 19 unique mandatory categories")
    pre = policy.get("pre_deploy_categories", [])
    post = policy.get("post_deploy_categories", [])
    if set(pre) | set(post) != set(mandatory) or set(pre) & set(post):
        errors.append("policy pre/post categories must partition mandatory categories")
    for category in (
        "format_static_analysis",
        "compile_unit_component",
        "coverage",
        "integration",
        "contract_schema_compatibility",
        "full_http_flow",
        "edge",
        "security_idor_auth",
        "chaos_failure_injection",
        "black_box",
        "load_slo",
        "pqc_label_evidence",
        "multicloud_portability",
        "iac_fmt_validate_test_plan",
        "security_policy_scans",
        "immutable_image_digest_promotion",
        "deployment_smoke",
        "teardown_residual",
        "rollback_evidence",
    ):
        if category not in mandatory:
            errors.append(f"policy missing mandatory category: {category}")
    if policy.get("coverage", {}).get("target_percent") != 100.0:
        errors.append("policy coverage target must be 100.0")
    if policy.get("required_false_claims") != [
        "zero_cost_claimed",
        "feature_parity_claimed",
        "cross_cloud_equivalence_claimed",
        "end_to_end_quantum_safe_claimed",
    ]:
        errors.append("policy required_false_claims mismatch")
    workflow_policy = policy.get("workflow_policy", {})
    if workflow_policy.get("required_workflows") != ["ci.yml", "release-deploy.yml"]:
        errors.append("policy must require ci.yml and release-deploy.yml")
    if workflow_policy.get("pinned_action_pattern") != "^[^@]+@[0-9a-f]{40}$":
        errors.append("policy must require 40-hex commit SHA action pins")
    for token in (
        "workflow_dispatch",
        "id-token: write",
        "environment:",
        "aws-actions/configure-aws-credentials@",
        "role-to-assume",
        "generate_deployment_report.py",
        "verify_promotion.py",
        "deploy_release.py",
        "verify_post_deploy.py",
        "upload-artifact@",
        "download-artifact@",
    ):
        if token not in workflow_policy.get("release_workflow_required_tokens", []):
            errors.append(f"policy missing required release workflow token: {token}")

    try:
        pass_bundle = json.loads(PASS_FIXTURE_PATH.read_text(encoding="utf-8"))
        blocked_bundle = json.loads(BLOCKED_FIXTURE_PATH.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        errors.append(f"fixture cannot be parsed: {error}")
        return errors
    if pass_bundle.get("reference") != "56" or pass_bundle.get("schema_version") != 1:
        errors.append("complete_pass_bundle must declare reference 56/schema 1")
    if pass_bundle.get("evidence_kind") != "synthetic_test_fixture":
        errors.append("complete_pass_bundle must be explicitly marked synthetic_test_fixture")
    if [check.get("category") for check in pass_bundle.get("checks", [])] != mandatory:
        errors.append("complete_pass_bundle checks must match mandatory category order")
    if any(check.get("status") != "PASS" for check in pass_bundle.get("checks", [])):
        errors.append("complete_pass_bundle all checks must be PASS for gate-contract self-test")
    release = pass_bundle.get("release", {})
    for claim in policy.get("required_false_claims", []):
        if release.get(claim) is not False:
            errors.append(f"complete_pass_bundle release.{claim} must be false")
    if blocked_bundle.get("reference") != "56" or blocked_bundle.get("evidence_kind") != "local_readiness_audit":
        errors.append("local_readiness_bundle must declare reference 56 and evidence_kind local_readiness_audit")
    if [check.get("category") for check in blocked_bundle.get("checks", [])] != mandatory:
        errors.append("local_readiness_bundle checks must match mandatory category order")
    if any(check.get("status") != "NOT_EXECUTED" for check in blocked_bundle.get("checks", [])):
        errors.append("local_readiness_bundle checks must honestly be NOT_EXECUTED")
    return errors


def validate_workflow_and_helper_static_guardrails() -> list[str]:
    errors: list[str] = []
    sys.path.insert(0, str(PACKAGE_ROOT / "src"))
    try:
        from release_gate.workflow_audit import audit_workflows
    except Exception as error:
        errors.append(f"workflow_audit cannot be imported: {error}")
    else:
        audit = audit_workflows(WORKFLOWS_DIR)
        if not audit.get("passed"):
            errors.append(f"workflow audit failed: {audit.get('errors')}")
    workflow_text = ""
    for name in ("ci.yml", "release-deploy.yml"):
        path = WORKFLOWS_DIR / name
        if path.is_file():
            workflow_text += path.read_text(encoding="utf-8") + "\n"
    for token in (
        "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
        "actions/setup-java@d1374f8ac74474200d16ef8ecee22c7ae7a51880",
        "actions/setup-python@ece7cb06caefa5fff74198d8649806c4678c61a1",
        "aws-actions/configure-aws-credentials@8df5847569e6427dd6c4fb1cf565c83acfa8afa7",
        "id-token: write",
        "environment:",
        "workflow_dispatch",
        "role-to-assume",
        "verify_post_deploy.py",
        "deploy_release.py",
        "verify_promotion.py",
        "generate_deployment_report.py",
        "if: failure()",
        "release-evidence",
    ):
        if token not in workflow_text:
            errors.append(f"workflows missing required reference 56 token: {token}")
    release_text = (WORKFLOWS_DIR / "release-deploy.yml").read_text(encoding="utf-8") if (WORKFLOWS_DIR / "release-deploy.yml").is_file() else ""
    for forbidden in ("AWS_ACCESS_KEY" + "_ID", "AWS_SECRET_ACCESS" + "_KEY", "AWS_SESSION" + "_TOKEN", "pull_request" + "_target", "permissions: write" + "-all"):
        if forbidden in workflow_text:
            errors.append(f"workflows contain forbidden static/unsafe token: {forbidden}")
    if "workflow_dispatch:" not in release_text:
        errors.append("release-deploy.yml must be manual workflow_dispatch")
    if "pull_request:" in release_text and "workflow_dispatch:" not in release_text:
        errors.append("release-deploy.yml trigger invalid")

    def text(relative: str) -> str:
        path = PACKAGE_ROOT / relative
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    gate = text("src/release_gate/gate.py")
    for token in (
        "deployment_blocked",
        "human_approval_required",
        "NOT_APPROVED_BY_GATE",
        "evidence_kind",
        "synthetic_test_fixture",
        "allow_test_fixture",
        "coverage",
        "documented_exceptions",
        "immutable_image_digest_promotion",
        "rollback_evidence",
        "teardown_residual",
        "deployment_smoke",
        "zero_cost_claimed",
        "end_to_end_quantum_safe_claim",
        "workflow_audit",
    ):
        if token not in gate:
            errors.append(f"gate.py missing contract token: {token}")
    for forbidden in ("\"release_approval\": \"APPROVED_BY_GATE\"", "status = \"APPROVED\"", "status = \"RELEASED\"", "boto3", "requests"):
        if forbidden in gate:
            errors.append(f"gate.py contains forbidden claim/client token: {forbidden}")
    promotion = text("src/release_gate/promotion.py")
    for token in ("verify_promotion", "test_fixture_mode", "source_bundle_digest", "pipeline_executed", "gate_result"):
        if token not in promotion:
            errors.append(f"promotion.py missing guardrail: {token}")
    workflow_audit = text("src/release_gate/workflow_audit.py")
    for token in ("pinned", "id-token", "role-to-assume", "environment", "aws-actions/configure-aws-credentials", "rollback", "PyYAML"):
        if token not in workflow_audit:
            errors.append(f"workflow_audit.py missing policy check: {token}")
    deploy = text("scripts/deploy_release.py")
    for token in (
        "RELEASE_APPROVED",
        "RELEASE_ROLLBACK_APPROVED",
        "get-caller-identity",
        "register-task-definition",
        "update-service",
        "wait",
        "services-stable",
        "deploymentCircuitBreaker",
        "rollback",
        "deployment-evidence.json",
        "rollback-evidence.json",
        "NOT_EXECUTED_BY_PLAN",
    ):
        if token not in deploy:
            errors.append(f"deploy_release.py missing guarded deploy/rollback token: {token}")
    if "boto3" in deploy:
        errors.append("deploy_release.py must use explicit aws CLI subprocess, not boto3")
    post = text("scripts/verify_post_deploy.py")
    for token in ("urlopen", "smoke_passed", "checks_count", "HTTP 200", "timeout"):
        if token not in post:
            errors.append(f"verify_post_deploy.py missing smoke guardrail: {token}")
    if any(method in post for method in ("POST", "PUT", "PATCH", "DELETE")):
        errors.append("verify_post_deploy.py must only perform GET smoke probes")
    recorder = text("scripts/run_and_record.py")
    for token in ("pipeline_executed", "subprocess.run", "evidence_digest", "exit_code", "status", "FAIL", "PASS"):
        if token not in recorder:
            errors.append(f"run_and_record.py missing evidence recording token: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_56 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 56 |")
            and "56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_56:
        errors.append("service map row 56 registry entry is missing")
    else:
        if "PLANNED" in row_56 or "NOT CREATED" in row_56:
            errors.append("service map row 56 still marks reference 56 as planned/not created")
        if "NOT EXECUTED" not in row_56 and "cloud" not in row_56.lower():
            errors.append("service map row 56 must preserve honest cloud deployment status")
    for row_number, filename in (
        ("55", "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md"),
        ("54", "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("53", "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("52", "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"),
        ("51", "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"),
        ("51A", "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"),
    ):
        if f"| {row_number} |" not in map_text or filename not in map_text:
            errors.append(f"service map row {row_number} was modified or removed")
    if "reference **`57`**" not in map_text and "reference `57`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 57")
    map_width_errors = table_width_errors(map_text, "SERVICE_REFERENCE_MAP.md")
    if map_width_errors:
        errors.extend(map_width_errors[:10])
    else:
        print("Service map table-width check: 0 errors.")
    return errors


def main() -> int:
    errors: list[str] = []
    doc_errors, section_count, diagram_count = validate_doc()
    errors.extend(doc_errors)
    errors.extend(validate_package_files_and_hygiene())
    errors.extend(validate_policy_and_fixtures())
    errors.extend(validate_workflow_and_helper_static_guardrails())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 56 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, policy 19-category/coverage/claims guardrails, "
        "synthetic fixture restriction, local readiness blocked fixture, workflow pin/OIDC/manual-environment/"
        "rollback audit, deploy/promotion/smoke guards, no cache/evidence residue, turn record at end, "
        "map row 56/rows 55/54/53/52/51/51A preserved and pointer 57."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 17 — `04_APPLICATION/ecommerce-platform/platform/release-gate/src/release_gate/__init__.py` — NEW (file 17 of 21 for reference 56)

Package documentation/exports for release gate and workflow audit modules.

````python
"""Release/deployment report gate, workflow audit and promotion/deploy helpers.

Reference 56. All validation is local/offline; cloud deployment and rollback
commands are approval-gated and NOT EXECUTED by local validation.
"""

__all__ = ["gate", "workflow_audit"]
````

### File 18 — `04_APPLICATION/ecommerce-platform/platform/release-gate/src/release_gate/gate.py` — NEW (file 18 of 21 for reference 56)

Core evidence gate: validates release metadata, all mandatory PASS checks/evidence fields, coverage exceptions, false claims, PQC/multicloud/digest/smoke/teardown/rollback details, workflows and missing/duplicate/blocked statuses; renders Markdown; never approves/releases.

````python
"""Automated release/deployment report gate (reference 56).

Evaluates a pipeline-executed evidence bundle against the mandatory policy.
Any FAIL, SKIPPED, NOT_EXECUTED, missing, duplicate or malformed mandatory
category marks the report FAILED and blocks deployment. This module never
calls a cloud API and never marks a release APPROVED or RELEASED.
"""

from __future__ import annotations

import hashlib
import json
import math
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Mapping

PACKAGE_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_POLICY_PATH = PACKAGE_ROOT / "config" / "release_gate_policy.json"
SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
GIT_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
DIGEST_RE = re.compile(r"^sha256:[0-9a-f]{64}$")
ENVIRONMENT_RE = re.compile(r"^[a-z][a-z0-9-]{2,31}$")
FORBIDDEN_REPORT_STATUSES = {"APPROVED", "RELEASED"}


class GateConfigurationError(ValueError):
    """Raised when the policy or bundle cannot be evaluated safely."""


def load_policy(path: Path | str | None = None) -> dict[str, Any]:
    policy_path = Path(path) if path is not None else DEFAULT_POLICY_PATH
    policy = json.loads(policy_path.read_text(encoding="utf-8"))
    if policy.get("schema_version") != 1 or policy.get("reference") != "56":
        raise GateConfigurationError("policy must declare schema_version 1 and reference 56")
    mandatory = policy.get("mandatory_categories", [])
    pre_deploy = policy.get("pre_deploy_categories", [])
    post_deploy = policy.get("post_deploy_categories", [])
    if not mandatory or len(set(mandatory)) != len(mandatory):
        raise GateConfigurationError("mandatory_categories must be a non-empty unique list")
    if set(pre_deploy) | set(post_deploy) != set(mandatory):
        raise GateConfigurationError("pre/post deploy categories must union to mandatory_categories")
    if set(pre_deploy) & set(post_deploy):
        raise GateConfigurationError("pre/post deploy categories must not overlap")
    return policy


def canonical_bundle_digest(bundle: Mapping[str, Any]) -> str:
    encoded = json.dumps(bundle, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def candidate_release_summary(bundle: Mapping[str, Any]) -> dict[str, Any]:
    release = bundle.get("release", {})
    if not isinstance(release, Mapping):
        return {}
    return {
        key: release.get(key)
        for key in (
            "release_id",
            "git_sha",
            "image_digest",
            "environment",
            "created_at",
            "zero_cost_claimed",
            "feature_parity_claimed",
            "cross_cloud_equivalence_claimed",
            "end_to_end_quantum_safe_claimed",
        )
    }


def parse_rfc3339(value: Any, label: str) -> datetime:
    if not isinstance(value, str) or not value.endswith("Z"):
        raise ValueError(f"{label} must be an RFC3339 UTC timestamp ending in Z")
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError(f"{label} must be timezone-aware")
    return parsed.astimezone(timezone.utc)


def _validate_release(bundle: Mapping[str, Any], policy: Mapping[str, Any], blocking: list[str]) -> dict[str, Any]:
    release = bundle.get("release")
    if not isinstance(release, Mapping):
        blocking.append("release metadata object is missing")
        return {}
    release_id = release.get("release_id")
    if not isinstance(release_id, str) or not release_id.strip():
        blocking.append("release.release_id must be a non-empty string")
    git_sha = release.get("git_sha")
    if not isinstance(git_sha, str) or not GIT_SHA_RE.match(git_sha):
        blocking.append("release.git_sha must be a 40-character lowercase commit SHA")
    image_digest = release.get("image_digest")
    if not isinstance(image_digest, str) or not DIGEST_RE.match(image_digest):
        blocking.append("release.image_digest must be an immutable sha256:<64 hex> digest")
    environment = release.get("environment")
    if not isinstance(environment, str) or not ENVIRONMENT_RE.match(environment):
        blocking.append("release.environment must be a bounded lowercase environment name")
    created_at = release.get("created_at")
    try:
        parse_rfc3339(created_at, "release.created_at")
    except ValueError as error:
        blocking.append(str(error))
    for claim_key in policy.get("required_false_claims", []):
        claim_value = release.get(claim_key, bundle.get(claim_key))
        if claim_value is not False:
            blocking.append(f"release.{claim_key} must be explicitly false")
    return dict(release)


def _validate_common_check(check: Mapping[str, Any], category: str, blocking: list[str]) -> dict[str, Any]:
    if check.get("status") != "PASS":
        blocking.append(f"{category} status is {check.get('status')!r}; only PASS is allowed")
    command = check.get("command")
    if not isinstance(command, str) or not command.strip():
        blocking.append(f"{category} command must be a non-empty executed command")
    exit_code = check.get("exit_code")
    if isinstance(exit_code, bool) or exit_code != 0:
        blocking.append(f"{category} exit_code must be integer 0")
    try:
        parse_rfc3339(check.get("executed_at"), f"{category}.executed_at")
    except ValueError as error:
        blocking.append(str(error))
    duration = check.get("duration_seconds")
    if isinstance(duration, bool) or not isinstance(duration, (int, float)) or not math.isfinite(duration) or duration < 0:
        blocking.append(f"{category} duration_seconds must be a non-negative finite number")
    digest = check.get("evidence_digest")
    if not isinstance(digest, str) or not SHA256_RE.match(digest):
        blocking.append(f"{category} evidence_digest must be 64 lowercase hex characters")
    details = check.get("details", {})
    if not isinstance(details, Mapping):
        blocking.append(f"{category} details must be an object when present")
        details = {}
    return dict(details)


def _validate_category_details(
    category: str,
    details: Mapping[str, Any],
    release: Mapping[str, Any],
    policy: Mapping[str, Any],
    blocking: list[str],
) -> dict[str, Any]:
    coverage_exceptions: list[dict[str, Any]] = []
    if category == "coverage":
        target = float(policy.get("coverage", {}).get("target_percent", 100.0))
        percent = details.get("business_security_decision_coverage_percent")
        if isinstance(percent, bool) or not isinstance(percent, (int, float)) or not math.isfinite(percent) or percent < 0 or percent > 100:
            blocking.append("coverage check must include numeric business_security_decision_coverage_percent between 0 and 100")
        else:
            exceptions = details.get("documented_exceptions", [])
            if not isinstance(exceptions, list):
                blocking.append("coverage documented_exceptions must be a list")
                exceptions = []
            required_fields = policy.get("coverage", {}).get("exception_required_fields", [])
            if percent < target:
                if not exceptions:
                    blocking.append(
                        f"coverage {percent}% is below target {target}% and no documented per-file exceptions exist"
                    )
                for index, exception in enumerate(exceptions):
                    if not isinstance(exception, Mapping):
                        blocking.append(f"coverage exception {index} must be an object")
                        continue
                    missing = [
                        field for field in required_fields
                        if not isinstance(exception.get(field), str) or not exception.get(field).strip()
                    ]
                    if missing:
                        blocking.append(f"coverage exception {index} missing required fields: {missing}")
                    coverage_exceptions.append(dict(exception))
            elif exceptions:
                # Documented exceptions are allowed even at 100%, but validate them if present.
                required_fields = policy.get("coverage", {}).get("exception_required_fields", [])
                for index, exception in enumerate(exceptions):
                    if not isinstance(exception, Mapping):
                        blocking.append(f"coverage exception {index} must be an object")
                        continue
                    missing = [
                        field for field in required_fields
                        if not isinstance(exception.get(field), str) or not exception.get(field).strip()
                    ]
                    if missing:
                        blocking.append(f"coverage exception {index} missing required fields: {missing}")
                    coverage_exceptions.append(dict(exception))
    elif category == "contract_schema_compatibility":
        if details.get("validated") is not True:
            blocking.append("contract_schema_compatibility details.validated must be true")
    elif category == "security_idor_auth":
        if details.get("security_checks_passed") is not True:
            blocking.append("security_idor_auth details.security_checks_passed must be true")
    elif category == "chaos_failure_injection":
        if details.get("failure_injection_passed") is not True:
            blocking.append("chaos_failure_injection details.failure_injection_passed must be true")
    elif category == "black_box":
        if details.get("black_box_suite_passed") is not True:
            blocking.append("black_box details.black_box_suite_passed must be true")
    elif category == "load_slo":
        if details.get("slo_passed") is not True:
            blocking.append("load_slo details.slo_passed must be true")
        if details.get("cloud_claimed") is True and details.get("environment") != "approved-cloud-lab":
            blocking.append("load_slo cannot claim cloud measurement without approved-cloud-lab evidence")
    elif category == "pqc_label_evidence":
        if details.get("end_to_end_quantum_safe_claim") is not False:
            blocking.append("pqc_label_evidence details.end_to_end_quantum_safe_claim must be false")
        if details.get("production_pq_verified_count") != 0:
            blocking.append("pqc_label_evidence details.production_pq_verified_count must be 0 for the course")
    elif category == "multicloud_portability":
        for key in ("feature_parity_claimed", "cross_cloud_equivalence_claimed"):
            if details.get(key, False) is not False:
                blocking.append(f"multicloud_portability details.{key} must be false")
        if details.get("azure_local_validated") is not True or details.get("gcp_local_validated") is not True:
            blocking.append("multicloud_portability details must record azure_local_validated and gcp_local_validated true")
        if details.get("azure_cloud_actions", "NOT EXECUTED") != "NOT EXECUTED":
            blocking.append("multicloud_portability azure_cloud_actions must be NOT EXECUTED in this local gate")
        if details.get("gcp_cloud_actions", "NOT EXECUTED") != "NOT EXECUTED":
            blocking.append("multicloud_portability gcp_cloud_actions must be NOT EXECUTED in this local gate")
    elif category == "immutable_image_digest_promotion":
        if details.get("immutable") is not True:
            blocking.append("immutable_image_digest_promotion details.immutable must be true")
        if details.get("image_digest") != release.get("image_digest"):
            blocking.append("immutable_image_digest_promotion image_digest must match release.image_digest")
        if details.get("promoted_digest") != release.get("image_digest"):
            blocking.append("immutable_image_digest_promotion promoted_digest must match release.image_digest")
        if details.get("git_sha") != release.get("git_sha"):
            blocking.append("immutable_image_digest_promotion git_sha must match release.git_sha")
        tag = details.get("tag")
        if isinstance(tag, str) and tag.lower() == "latest":
            blocking.append("immutable_image_digest_promotion must not promote mutable latest tag")
        if details.get("mutable_tag_promoted") is True:
            blocking.append("immutable_image_digest_promotion must not promote mutable tags")
    elif category == "deployment_smoke":
        if details.get("image_digest") != release.get("image_digest"):
            blocking.append("deployment_smoke image_digest must match release.image_digest")
        if details.get("environment") != release.get("environment"):
            blocking.append("deployment_smoke environment must match release.environment")
        if details.get("smoke_passed") is not True:
            blocking.append("deployment_smoke details.smoke_passed must be true")
    elif category == "teardown_residual":
        if not isinstance(details.get("owner"), str) or not details["owner"].strip():
            blocking.append("teardown_residual details.owner must be non-empty")
        if details.get("billing_lag_disclosed") is not True:
            blocking.append("teardown_residual details.billing_lag_disclosed must be true")
        if details.get("zero_cost_claimed") is not False:
            blocking.append("teardown_residual details.zero_cost_claimed must be false")
        if details.get("residual_report_present") is not True:
            blocking.append("teardown_residual details.residual_report_present must be true")
    elif category == "rollback_evidence":
        if details.get("rollback_plan_reviewed") is not True:
            blocking.append("rollback_evidence details.rollback_plan_reviewed must be true")
        if details.get("rollback_verified") is not True:
            blocking.append("rollback_evidence details.rollback_verified must be true")
        previous = details.get("previous_image_digest")
        previous_task_definition = details.get("previous_task_definition_arn")
        if isinstance(previous, str) and DIGEST_RE.match(previous):
            if previous == release.get("image_digest"):
                blocking.append("rollback_evidence previous_image_digest must differ from release.image_digest")
        elif not isinstance(previous_task_definition, str) or not previous_task_definition.strip():
            blocking.append(
                "rollback_evidence requires previous_image_digest (immutable sha256) or previous_task_definition_arn"
            )
    return {"coverage_exceptions": coverage_exceptions} if category == "coverage" else {}


def evaluate_bundle(
    bundle: Mapping[str, Any],
    *,
    policy: Mapping[str, Any] | None = None,
    stage: str = "final",
    allow_test_fixture: bool = False,
    workflows_dir: Path | str | None = None,
    generated_at: str | None = None,
) -> dict[str, Any]:
    """Evaluate an evidence bundle; returns a deterministic report dict."""

    active_policy = dict(policy) if policy is not None else load_policy()
    if stage not in {"pre-deploy", "final"}:
        raise GateConfigurationError("stage must be 'pre-deploy' or 'final'")
    blocking: list[str] = []
    if not isinstance(bundle, Mapping):
        raise GateConfigurationError("bundle must be a JSON object")
    if bundle.get("schema_version") != 1 or bundle.get("reference") != "56":
        blocking.append("bundle must declare schema_version 1 and reference 56")
    evidence_kind = bundle.get("evidence_kind")
    if evidence_kind == active_policy.get("evidence_kind", "pipeline_executed"):
        fixture_mode = False
    elif evidence_kind == "synthetic_test_fixture" and allow_test_fixture:
        fixture_mode = True
    else:
        fixture_mode = False
        blocking.append(
            "evidence_kind must be 'pipeline_executed'; synthetic/readiness fixtures are not valid release evidence"
        )
    release = _validate_release(bundle, active_policy, blocking)

    mandatory = list(active_policy.get("mandatory_categories", []))
    pre_deploy = list(active_policy.get("pre_deploy_categories", []))
    post_deploy = list(active_policy.get("post_deploy_categories", []))
    required = mandatory if stage == "final" else pre_deploy

    raw_checks = bundle.get("checks")
    checks_by_category: dict[str, Mapping[str, Any]] = {}
    if not isinstance(raw_checks, list) or not raw_checks:
        blocking.append("bundle.checks must be a non-empty list")
        raw_checks = []
    for index, check in enumerate(raw_checks):
        if not isinstance(check, Mapping):
            blocking.append(f"checks[{index}] must be an object")
            continue
        category = check.get("category")
        if not isinstance(category, str) or category not in mandatory:
            blocking.append(f"checks[{index}] has unknown category {category!r}")
            continue
        if category in checks_by_category:
            blocking.append(f"duplicate mandatory category check: {category}")
            continue
        checks_by_category[category] = check

    category_results: list[dict[str, Any]] = []
    coverage_exceptions: list[dict[str, Any]] = []
    for category in mandatory:
        if category not in required:
            if category in checks_by_category:
                check = checks_by_category[category]
                status = check.get("status")
                if status in {"FAIL", "SKIPPED", "NOT_EXECUTED"}:
                    category_results.append(
                        {
                            "category": category,
                            "status": status,
                            "stage_evaluated": False,
                            "note": "post-deploy evidence recorded but not required for pre-deploy gate",
                        }
                    )
                else:
                    category_results.append(
                        {
                            "category": category,
                            "status": status if isinstance(status, str) else "UNKNOWN",
                            "stage_evaluated": False,
                            "note": "post-deploy evidence recorded but final report still required",
                        }
                    )
            else:
                category_results.append(
                    {
                        "category": category,
                        "status": "POST_DEPLOY_PENDING",
                        "stage_evaluated": False,
                        "note": "post-deploy category; final report requires PASS after deployment",
                    }
                )
            continue
        if category not in checks_by_category:
            blocking.append(f"missing mandatory category: {category}")
            category_results.append({"category": category, "status": "MISSING", "stage_evaluated": True})
            continue
        check = checks_by_category[category]
        details = _validate_common_check(check, category, blocking)
        extra = _validate_category_details(category, details, release, active_policy, blocking)
        if extra.get("coverage_exceptions"):
            coverage_exceptions.extend(extra["coverage_exceptions"])
        category_results.append(
            {
                "category": category,
                "status": check.get("status"),
                "stage_evaluated": True,
                "command": check.get("command"),
                "exit_code": check.get("exit_code"),
                "evidence_digest": check.get("evidence_digest"),
            }
        )

    workflow_report: dict[str, Any] | None = None
    if workflows_dir is not None:
        from .workflow_audit import audit_workflows

        workflow_report = audit_workflows(Path(workflows_dir), policy=active_policy)
        if not workflow_report.get("passed"):
            for workflow_error in workflow_report.get("errors", []):
                blocking.append(f"workflow audit: {workflow_error}")

    gate_result = "PASS" if not blocking else "FAILED"
    if gate_result not in {"PASS", "FAILED"} or gate_result in FORBIDDEN_REPORT_STATUSES:
        raise GateConfigurationError("gate produced a forbidden release status")
    report = {
        "schema_version": 1,
        "reference": "56",
        "policy_version": active_policy.get("policy_version"),
        "stage": stage,
        "gate_result": gate_result,
        "deployment_blocked": gate_result != "PASS",
        "final_release_report": stage == "final",
        "human_approval_required": True,
        "release_approval": "NOT_APPROVED_BY_GATE",
        "test_fixture_mode": fixture_mode,
        "generated_at": generated_at
        or datetime.now(timezone.utc).isoformat(timespec="seconds").replace("+00:00", "Z"),
        "source_bundle_digest": canonical_bundle_digest(bundle),
        "release": release,
        "required_categories": required,
        "categories": category_results,
        "coverage_exceptions": coverage_exceptions,
        "blocking_reasons": blocking,
        "workflow_audit": workflow_report,
        "cloud_actions": "NOT EXECUTED",
        "notes": [
            "PASS means gate checks passed; human approval is still required before any deployment.",
            "This gate never marks APPROVED or RELEASED.",
            "Cloud deployment/teardown is not executed by this local gate.",
        ],
    }
    return report


def render_markdown(report: Mapping[str, Any]) -> str:
    lines = [
        f"# Deployment Report — Reference {report.get('reference')} — {report.get('gate_result')}",
        "",
        f"- Stage: `{report.get('stage')}`",
        f"- Gate result: **{report.get('gate_result')}**",
        f"- Deployment blocked: **{report.get('deployment_blocked')}**",
        f"- Final release report: `{report.get('final_release_report')}`",
        f"- Human approval required: `{report.get('human_approval_required')}` (gate never approves/releases)",
        f"- Release approval: `{report.get('release_approval')}`",
        f"- Test fixture mode: `{report.get('test_fixture_mode')}`",
        f"- Source bundle digest: `{report.get('source_bundle_digest')}`",
        f"- Cloud actions: `{report.get('cloud_actions')}`",
        "",
        "## Release metadata",
        "",
    ]
    release = report.get("release", {})
    for key in ("release_id", "git_sha", "image_digest", "environment", "created_at"):
        lines.append(f"- `{key}`: `{release.get(key)}`")
    lines.extend(["", "## Mandatory categories", "", "| Category | Status | Evaluated in stage | Evidence digest |", "|---|---|---|---|"])
    for item in report.get("categories", []):
        lines.append(
            f"| `{item.get('category')}` | `{item.get('status')}` | `{item.get('stage_evaluated')}` | `{item.get('evidence_digest', 'n/a')}` |"
        )
    lines.extend(["", "## Blocking reasons", ""])
    reasons = report.get("blocking_reasons", [])
    if reasons:
        for reason in reasons:
            lines.append(f"- {reason}")
    else:
        lines.append("- None")
    lines.extend(["", "## Coverage exceptions", ""])
    exceptions = report.get("coverage_exceptions", [])
    if exceptions:
        for exception in exceptions:
            lines.append(
                "- `{file}`: {reason} (approved_by={approved_by}, approval_reference={approval_reference})".format(
                    file=exception.get("file"),
                    reason=exception.get("reason"),
                    approved_by=exception.get("approved_by"),
                    approval_reference=exception.get("approval_reference"),
                )
            )
    else:
        lines.append("- None")
    lines.extend(["", "## Workflow audit", ""])
    audit = report.get("workflow_audit")
    if audit is None:
        lines.append("- Not included in this evaluation.")
    else:
        lines.append(f"- Passed: `{audit.get('passed')}`")
        for error in audit.get("errors", []):
            lines.append(f"- Error: {error}")
    lines.extend(
        [
            "",
            "> Gate result is automated evidence validation only. It never marks a release APPROVED or RELEASED; a human must review the report and approve the protected deployment environment.",
            "",
        ]
    )
    return "\n".join(lines)
````

### File 19 — `04_APPLICATION/ecommerce-platform/platform/release-gate/src/release_gate/promotion.py` — NEW (file 19 of 21 for reference 56)

Promotion verifier shared by verify_promotion and deploy helper.

````python
"""Promotion consistency checks shared by release gate/deploy scripts.

Pure local validation; never calls AWS/GCP/Azure or deploys anything.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .gate import candidate_release_summary, canonical_bundle_digest


def verify_promotion(
    bundle_path: Path,
    report_path: Path,
    *,
    expected_sha: str,
    expected_digest: str,
    expected_environment: str,
) -> tuple[bool, dict[str, Any], list[str]]:
    errors: list[str] = []
    try:
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return False, {}, [f"bundle cannot be read: {error}"]
    try:
        report = json.loads(report_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        return False, {}, [f"report cannot be read: {error}"]
    if not isinstance(bundle, dict) or not isinstance(report, dict):
        return False, {}, ["bundle and report must be JSON objects"]
    if bundle.get("evidence_kind") != "pipeline_executed":
        errors.append("bundle evidence_kind must be pipeline_executed")
    if report.get("test_fixture_mode") is not False:
        errors.append("report must not be in synthetic test fixture mode")
    if report.get("gate_result") != "PASS" or report.get("deployment_blocked") is not False:
        errors.append("pre-deploy gate report must be PASS with deployment_blocked false")
    if report.get("stage") != "pre-deploy":
        errors.append("deployment promotion requires a pre-deploy stage report")
    if report.get("human_approval_required") is not True:
        errors.append("report must preserve human_approval_required true")
    if report.get("release_approval") == "APPROVED_BY_GATE":
        errors.append("gate must never mark release approved")
    expected_bundle_digest = canonical_bundle_digest(bundle)
    if report.get("source_bundle_digest") != expected_bundle_digest:
        errors.append("report source_bundle_digest does not match bundle contents")
    release = bundle.get("release", {})
    if not isinstance(release, dict):
        errors.append("bundle release metadata missing")
        release = {}
    if release.get("git_sha") != expected_sha:
        errors.append("bundle release.git_sha does not match expected git SHA")
    if release.get("image_digest") != expected_digest:
        errors.append("bundle release.image_digest does not match expected immutable digest")
    if release.get("environment") != expected_environment:
        errors.append("bundle release.environment does not match expected environment")
    report_release = report.get("release", {})
    if not isinstance(report_release, dict):
        errors.append("report release metadata missing")
        report_release = {}
    if report_release.get("git_sha") != expected_sha:
        errors.append("report release.git_sha does not match expected git SHA")
    if report_release.get("image_digest") != expected_digest:
        errors.append("report release.image_digest does not match expected immutable digest")
    summary = {
        "promotion_verified": not errors,
        "bundle_digest": expected_bundle_digest,
        "release": candidate_release_summary(bundle),
        "cloud_actions": "NOT EXECUTED",
    }
    return not errors, summary, errors
````

### File 20 — `04_APPLICATION/ecommerce-platform/platform/release-gate/src/release_gate/workflow_audit.py` — NEW (file 20 of 21 for reference 56)

PyYAML workflow audit for 40-char action pins, no static credentials/unsafe triggers, OIDC permissions, protected environment, artifact/report promotion, smoke and rollback.

````python
"""Static GitHub Actions workflow audit for reference 56.

Checks pinned action commit SHAs, no static AWS credentials, OIDC federation,
manual protected environment usage, artifact/report promotion, post-deploy
verification and rollback wiring. It never executes a workflow or cloud call.
Uses PyYAML (6.x) for real YAML parsing plus raw-text checks for forbidden tokens.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Iterator, Mapping

from .gate import load_policy

PINNED_PATTERN = re.compile(r"^[^@]+@[0-9a-f]{40}$")


def _iter_uses(node: Any) -> Iterator[str]:
    if isinstance(node, Mapping):
        for key, value in node.items():
            if key == "uses" and isinstance(value, str):
                yield value
            else:
                yield from _iter_uses(value)
    elif isinstance(node, list):
        for item in node:
            yield from _iter_uses(item)


def _permissions_include(permissions: Any, key: str, value: str) -> bool:
    if isinstance(permissions, Mapping):
        return permissions.get(key) == value
    return False


def audit_workflows(workflows_dir: Path | str, *, policy: Mapping[str, Any] | None = None) -> dict[str, Any]:
    try:
        import yaml
    except ImportError as error:  # pragma: no cover - environment dependency guard
        raise RuntimeError("PyYAML is required for workflow audit (pin pyyaml==6.0.3)") from error
    active_policy = dict(policy) if policy is not None else load_policy()
    workflow_policy = active_policy.get("workflow_policy", {})
    root = Path(workflows_dir)
    errors: list[str] = []
    if not root.is_dir():
        return {"passed": False, "errors": [f"workflow directory missing: {root}"], "workflows": []}
    files = sorted(path for path in root.iterdir() if path.is_file() and path.suffix in {".yml", ".yaml"})
    by_name = {path.name: path for path in files}
    required = workflow_policy.get("required_workflows", [])
    for name in required:
        if name not in by_name:
            errors.append(f"missing required workflow: {name}")
    pinned_pattern = re.compile(workflow_policy.get("pinned_action_pattern", "^[^@]+@[0-9a-f]{40}$"))
    forbidden_tokens = workflow_policy.get("forbidden_raw_tokens", [])
    release_tokens = workflow_policy.get("release_workflow_required_tokens", [])
    summary: list[dict[str, Any]] = []
    for path in files:
        raw = path.read_text(encoding="utf-8")
        try:
            data = yaml.safe_load(raw)
        except yaml.YAMLError as error:
            errors.append(f"{path.name}: invalid YAML: {error}")
            continue
        if not isinstance(data, Mapping):
            errors.append(f"{path.name}: workflow root must be a mapping")
            continue
        action_refs: list[str] = []
        for ref in _iter_uses(data):
            action_refs.append(ref)
            if ref.startswith("./"):
                continue
            if not pinned_pattern.match(ref):
                errors.append(f"{path.name}: action is not pinned to a 40-char commit SHA: {ref}")
        for token in forbidden_tokens:
            if token in raw:
                errors.append(f"{path.name}: forbidden static credential/unsafe token found: {token}")
        job_entries = data.get("jobs", {})
        if not isinstance(job_entries, Mapping) or not job_entries:
            errors.append(f"{path.name}: jobs must be a non-empty mapping")
            job_entries = {}
        summary.append(
            {
                "file": path.name,
                "actions": action_refs,
                "jobs": sorted(str(name) for name in job_entries.keys()),
            }
        )

    release_path = by_name.get("release-deploy.yml")
    if release_path is not None:
        raw = release_path.read_text(encoding="utf-8")
        try:
            release_data = yaml.safe_load(raw)
        except yaml.YAMLError:
            release_data = None
        for token in release_tokens:
            if token not in raw:
                errors.append(f"release-deploy.yml missing required token: {token}")
        if "if: failure()" not in raw and "if: ${{ failure() }}" not in raw:
            errors.append("release-deploy.yml must wire explicit failure rollback step")
        if "rollback" not in raw.lower():
            errors.append("release-deploy.yml missing rollback wiring")
        if isinstance(release_data, Mapping):
            jobs = release_data.get("jobs", {})
            if isinstance(jobs, Mapping):
                has_protected_environment_job = False
                has_oidc_job = False
                has_artifact_job = False
                for job_name, job in jobs.items():
                    if not isinstance(job, Mapping):
                        continue
                    permissions = job.get("permissions", release_data.get("permissions"))
                    env_config = job.get("environment")
                    steps = job.get("steps", [])
                    uses = list(_iter_uses(steps))
                    if uses and any(ref.startswith("actions/upload-artifact@") or ref.startswith("actions/download-artifact@") for ref in uses):
                        has_artifact_job = True
                    if env_config:
                        has_protected_environment_job = True
                        if not job.get("needs"):
                            errors.append(f"release-deploy.yml job {job_name} uses environment without gate dependency")
                        if not _permissions_include(permissions, "id-token", "write") and not _permissions_include(
                            release_data.get("permissions"), "id-token", "write"
                        ):
                            errors.append(f"release-deploy.yml job {job_name} missing id-token: write permission")
                        aws_steps = [
                            step for step in steps
                            if isinstance(step, Mapping)
                            and isinstance(step.get("uses"), str)
                            and step["uses"].startswith("aws-actions/configure-aws-credentials@")
                        ]
                        if not aws_steps:
                            errors.append(f"release-deploy.yml job {job_name} missing configure-aws-credentials step")
                        for step in aws_steps:
                            with_config = step.get("with", {})
                            if not isinstance(with_config, Mapping):
                                errors.append(f"release-deploy.yml job {job_name} configure-aws-credentials must have with mapping")
                                continue
                            role = with_config.get("role-to-assume")
                            if not isinstance(role, str) or not role.startswith("${{") or not role.endswith("}}"):
                                errors.append(f"release-deploy.yml job {job_name} role-to-assume must come from repository variables/secrets")
                            region = with_config.get("aws-region")
                            if not isinstance(region, str) or not region.startswith("${{") or not region.endswith("}}"):
                                errors.append(f"release-deploy.yml job {job_name} aws-region must come from repository variables")
                            for forbidden_key in ("aws-access-key-id", "aws-secret-access-key"):
                                if forbidden_key in with_config:
                                    errors.append(f"release-deploy.yml job {job_name} must not use static {forbidden_key}")
                        has_oidc_job = True
                if not has_protected_environment_job:
                    errors.append("release-deploy.yml must contain a job with a protected GitHub environment for manual approval")
                if not has_oidc_job:
                    errors.append("release-deploy.yml must configure AWS via OIDC federation")
                if not has_artifact_job:
                    errors.append("release-deploy.yml must pass gate/deploy evidence via artifact actions")
    return {
        "passed": not errors,
        "errors": errors,
        "workflows": summary,
        "manual_environment_approval_required": True,
        "cloud_actions": "NOT EXECUTED",
    }
````

### File 21 — `04_APPLICATION/ecommerce-platform/platform/release-gate/tests/test_release_gate.py` — NEW (file 21 of 21 for reference 56)

17 offline tests: policy/stages, PASS/FAIL/SKIP/missing/duplicate, malformed checks, coverage exceptions, claims/digest/rollback/PQC, pre-deploy pending, workflow audit positive/negative, real run_and_record, promotion, fake-aws deploy/rollback, loopback smoke.

````python
#!/usr/bin/env python3
"""Offline tests for reference 56 release/deployment report gate and workflows.

No cloud SDK, credential or external network is used. Deployment/rollback
mechanics are tested with a deterministic fake `aws` executable in a temp dir;
post-deploy smoke is tested against a temporary loopback HTTP server.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import shlex
import shutil
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
APP_ROOT = PROJECT_ROOT.parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
SRC_ROOT = PROJECT_ROOT / "src"
sys.path.insert(0, str(SRC_ROOT))

from release_gate.gate import (
    GateConfigurationError,
    canonical_bundle_digest,
    evaluate_bundle,
    load_policy,
    render_markdown,
)
from release_gate.promotion import verify_promotion
from release_gate.workflow_audit import audit_workflows

POLICY_PATH = PROJECT_ROOT / "config" / "release_gate_policy.json"
PASS_FIXTURE = PROJECT_ROOT / "fixtures" / "complete_pass_bundle.json"
BLOCKED_FIXTURE = PROJECT_ROOT / "fixtures" / "local_readiness_bundle.json"
WORKFLOWS_DIR = APP_ROOT / ".github" / "workflows"


def load_json(path: Path) -> dict:
    value = json.loads(path.read_text(encoding="utf-8"))
    assert isinstance(value, dict)
    return value


def pipeline_executed_bundle() -> dict:
    bundle = copy.deepcopy(load_json(PASS_FIXTURE))
    bundle["evidence_kind"] = "pipeline_executed"
    bundle["release"]["release_id"] = "unit-test-release-56"
    bundle["deployment"]["aws_account_id"] = "123456789012"
    bundle["deployment"]["services"] = bundle["deployment"]["services"][:2]
    return bundle


def write_bundle(directory: Path, bundle: dict, name: str = "bundle.json") -> Path:
    path = directory / name
    path.write_text(json.dumps(bundle, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


class GateEvaluationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = load_policy(POLICY_PATH)
        self.pass_bundle = load_json(PASS_FIXTURE)
        self.blocked_bundle = load_json(BLOCKED_FIXTURE)

    def test_policy_has_exact_mandatory_and_stage_sets(self) -> None:
        mandatory = self.policy["mandatory_categories"]
        self.assertEqual(len(mandatory), 19)
        self.assertEqual(len(set(mandatory)), 19)
        self.assertEqual(set(self.policy["pre_deploy_categories"]) | set(self.policy["post_deploy_categories"]), set(mandatory))
        self.assertEqual(self.policy["post_deploy_categories"], ["deployment_smoke", "teardown_residual", "rollback_evidence"])
        self.assertEqual(self.policy["coverage"]["target_percent"], 100.0)
        self.assertEqual(self.policy["workflow_policy"]["required_workflows"], ["ci.yml", "release-deploy.yml"])

    def test_synthetic_pass_fixture_is_rejected_without_test_fixture_flag(self) -> None:
        report = evaluate_bundle(self.pass_bundle, policy=self.policy, stage="final", workflows_dir=WORKFLOWS_DIR)
        self.assertEqual(report["gate_result"], "FAILED")
        self.assertTrue(report["deployment_blocked"])
        self.assertTrue(any("evidence_kind" in reason for reason in report["blocking_reasons"]))

    def test_complete_pass_fixture_passes_final_gate_in_explicit_test_fixture_mode(self) -> None:
        report = evaluate_bundle(
            self.pass_bundle,
            policy=self.policy,
            stage="final",
            allow_test_fixture=True,
            workflows_dir=WORKFLOWS_DIR,
            generated_at="2026-12-19T00:00:00Z",
        )
        self.assertEqual(report["gate_result"], "PASS")
        self.assertFalse(report["deployment_blocked"])
        self.assertTrue(report["human_approval_required"])
        self.assertEqual(report["release_approval"], "NOT_APPROVED_BY_GATE")
        self.assertTrue(report["test_fixture_mode"])
        self.assertTrue(report["workflow_audit"]["passed"])
        self.assertEqual(len(report["categories"]), 19)
        self.assertEqual(report["cloud_actions"], "NOT EXECUTED")
        markdown = render_markdown(report)
        self.assertIn("Deployment Report — Reference 56 — PASS", markdown)
        self.assertIn("never approves/releases", markdown)

    def test_local_readiness_bundle_fails_and_blocks_deployment(self) -> None:
        report = evaluate_bundle(self.blocked_bundle, policy=self.policy, stage="final", workflows_dir=WORKFLOWS_DIR)
        self.assertEqual(report["gate_result"], "FAILED")
        self.assertTrue(report["deployment_blocked"])
        statuses = {item["category"]: item["status"] for item in report["categories"]}
        self.assertEqual(set(statuses.values()), {"NOT_EXECUTED"})
        self.assertGreaterEqual(len(report["blocking_reasons"]), 19)

    def test_any_failed_skipped_missing_or_duplicate_category_blocks(self) -> None:
        bundle = copy.deepcopy(self.pass_bundle)
        bundle["checks"][0]["status"] = "FAIL"
        report = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(report["gate_result"], "FAILED")
        self.assertTrue(any("only PASS is allowed" in reason for reason in report["blocking_reasons"]))
        skipped = copy.deepcopy(self.pass_bundle)
        skipped["checks"][1]["status"] = "SKIPPED"
        self.assertEqual(evaluate_bundle(skipped, policy=self.policy, allow_test_fixture=True)["gate_result"], "FAILED")
        missing = copy.deepcopy(self.pass_bundle)
        missing["checks"] = missing["checks"][:-1]
        missing_report = evaluate_bundle(missing, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(missing_report["gate_result"], "FAILED")
        self.assertTrue(any("missing mandatory category" in reason for reason in missing_report["blocking_reasons"]))
        duplicate = copy.deepcopy(self.pass_bundle)
        duplicate["checks"].append(copy.deepcopy(duplicate["checks"][0]))
        duplicate_report = evaluate_bundle(duplicate, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(duplicate_report["gate_result"], "FAILED")
        self.assertTrue(any("duplicate mandatory category" in reason for reason in duplicate_report["blocking_reasons"]))

    def test_malformed_pass_check_fields_block(self) -> None:
        cases = [
            ("command", "", "command must be a non-empty"),
            ("exit_code", 1, "exit_code must be integer 0"),
            ("executed_at", "not-a-timestamp", "RFC3339"),
            ("duration_seconds", -1, "duration_seconds"),
            ("evidence_digest", "short", "evidence_digest"),
        ]
        for field, value, expected in cases:
            with self.subTest(field=field):
                bundle = copy.deepcopy(self.pass_bundle)
                bundle["checks"][0][field] = value
                report = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
                self.assertEqual(report["gate_result"], "FAILED")
                self.assertTrue(any(expected in reason for reason in report["blocking_reasons"]), report["blocking_reasons"])

    def test_coverage_below_target_requires_documented_exceptions(self) -> None:
        bundle = copy.deepcopy(self.pass_bundle)
        coverage = next(check for check in bundle["checks"] if check["category"] == "coverage")
        coverage["details"] = {"business_security_decision_coverage_percent": 99.0, "documented_exceptions": []}
        failed = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(failed["gate_result"], "FAILED")
        self.assertTrue(any("no documented per-file exceptions" in reason for reason in failed["blocking_reasons"]))
        coverage["details"]["documented_exceptions"] = [
            {
                "file": "services/order-service/src/main/java/Example.java",
                "reason": "defensive catch branch unreachable in local synthetic lab",
                "approved_by": "course-owner",
                "approval_reference": "approved-exception-001",
            }
        ]
        passed = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(passed["gate_result"], "PASS")
        self.assertEqual(len(passed["coverage_exceptions"]), 1)
        coverage["details"]["documented_exceptions"] = [{"file": "x"}]
        malformed = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(malformed["gate_result"], "FAILED")
        self.assertTrue(any("missing required fields" in reason for reason in malformed["blocking_reasons"]))

    def test_digest_claims_and_rollback_evidence_guards(self) -> None:
        bundle = copy.deepcopy(self.pass_bundle)
        promotion = next(check for check in bundle["checks"] if check["category"] == "immutable_image_digest_promotion")
        promotion["details"]["promoted_digest"] = "sha256:" + "d" * 64
        report = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
        self.assertEqual(report["gate_result"], "FAILED")
        self.assertTrue(any("promoted_digest must match" in reason for reason in report["blocking_reasons"]))
        for key in (
            "zero_cost_claimed",
            "feature_parity_claimed",
            "cross_cloud_equivalence_claimed",
            "end_to_end_quantum_safe_claimed",
        ):
            bundle = copy.deepcopy(self.pass_bundle)
            bundle["release"][key] = True
            claim_report = evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)
            self.assertEqual(claim_report["gate_result"], "FAILED")
            self.assertTrue(any(key in reason for reason in claim_report["blocking_reasons"]))
        bundle = copy.deepcopy(self.pass_bundle)
        teardown = next(check for check in bundle["checks"] if check["category"] == "teardown_residual")
        teardown["details"]["zero_cost_claimed"] = True
        self.assertEqual(evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)["gate_result"], "FAILED")
        bundle = copy.deepcopy(self.pass_bundle)
        pqc = next(check for check in bundle["checks"] if check["category"] == "pqc_label_evidence")
        pqc["details"]["end_to_end_quantum_safe_claim"] = True
        self.assertEqual(evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)["gate_result"], "FAILED")
        bundle = copy.deepcopy(self.pass_bundle)
        rollback = next(check for check in bundle["checks"] if check["category"] == "rollback_evidence")
        rollback["details"]["previous_image_digest"] = bundle["release"]["image_digest"]
        self.assertEqual(evaluate_bundle(bundle, policy=self.policy, allow_test_fixture=True)["gate_result"], "FAILED")

    def test_pre_deploy_stage_requires_only_pre_deploy_categories_and_keeps_post_pending(self) -> None:
        bundle = copy.deepcopy(self.pass_bundle)
        bundle["checks"] = [check for check in bundle["checks"] if check["category"] in self.policy["pre_deploy_categories"]]
        report = evaluate_bundle(bundle, policy=self.policy, stage="pre-deploy", allow_test_fixture=True, workflows_dir=WORKFLOWS_DIR)
        self.assertEqual(report["gate_result"], "PASS")
        pending = [item for item in report["categories"] if item["status"] == "POST_DEPLOY_PENDING"]
        self.assertEqual(len(pending), 3)
        bundle_failed = copy.deepcopy(bundle)
        bundle_failed["checks"][0]["status"] = "FAIL"
        failed = evaluate_bundle(bundle_failed, policy=self.policy, stage="pre-deploy", allow_test_fixture=True)
        self.assertEqual(failed["gate_result"], "FAILED")

    def test_invalid_policy_reference_is_rejected(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            bad_policy = Path(tmp) / "policy.json"
            bad_policy.write_text(json.dumps({"schema_version": 1, "reference": "55"}), encoding="utf-8")
            with self.assertRaises(GateConfigurationError):
                load_policy(bad_policy)


class WorkflowAuditTests(unittest.TestCase):
    def setUp(self) -> None:
        self.policy = load_policy(POLICY_PATH)

    def test_real_workflows_are_pinned_oidc_and_manual_environment_protected(self) -> None:
        report = audit_workflows(WORKFLOWS_DIR, policy=self.policy)
        self.assertTrue(report["passed"], report["errors"])
        self.assertEqual(report["workflows"][0]["file"], "ci.yml")
        self.assertTrue(report["manual_environment_approval_required"])
        self.assertEqual(report["cloud_actions"], "NOT EXECUTED")
        self.assertIn("release-deploy.yml", [item["file"] for item in report["workflows"]])

    def test_unpinned_action_static_credentials_and_missing_release_controls_fail(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            temp_dir = Path(tmp)
            shutil.copy(WORKFLOWS_DIR / "ci.yml", temp_dir / "ci.yml")
            shutil.copy(WORKFLOWS_DIR / "release-deploy.yml", temp_dir / "release-deploy.yml")
            ci_path = temp_dir / "ci.yml"
            ci_text = ci_path.read_text(encoding="utf-8").replace(
                "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1",
                "actions/checkout@v7.0.1",
            )
            ci_path.write_text(ci_text, encoding="utf-8")
            unpinned = audit_workflows(temp_dir, policy=self.policy)
            self.assertFalse(unpinned["passed"])
            self.assertTrue(any("not pinned" in error for error in unpinned["errors"]))
            static_credential_token = "AWS_ACCESS_KEY" + "_ID"
            ci_path.write_text(
                ci_text.replace("actions/checkout@v7.0.1", "actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1")
                + f"\n# {static_credential_token}\n",
                encoding="utf-8",
            )
            static_creds = audit_workflows(temp_dir, policy=self.policy)
            self.assertFalse(static_creds["passed"])
            self.assertTrue(any("forbidden static credential" in error for error in static_creds["errors"]))
            shutil.copy(WORKFLOWS_DIR / "ci.yml", ci_path)
            release_path = temp_dir / "release-deploy.yml"
            release_text = release_path.read_text(encoding="utf-8")
            release_text = release_text.replace("environment:\n      name: ${{ inputs.environment }}", "environment: null\n      name: ${{ inputs.environment }}")
            release_path.write_text(release_text, encoding="utf-8")
            # Even if YAML still parses oddly, the audit must fail on missing protected environment/controls.
            missing_env = audit_workflows(temp_dir, policy=self.policy)
            self.assertFalse(missing_env["passed"])


class RecordingAndPromotionTests(unittest.TestCase):
    def test_run_and_record_executes_real_command_and_records_pass_or_fail(self) -> None:
        script = PROJECT_ROOT / "scripts" / "run_and_record.py"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            bundle_path = tmp_dir / "bundle.json"
            digest = "sha256:" + "a" * 64
            init = subprocess.run(
                [
                    sys.executable, str(script), "--bundle", str(bundle_path), "--init",
                    "--release-id", "test-release", "--git-sha", "c" * 40,
                    "--image-digest", digest, "--environment", "aws-dev",
                ],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(init.returncode, 0, init.stderr)
            record = subprocess.run(
                [
                    sys.executable, str(script), "--bundle", str(bundle_path),
                    "--category", "security_policy_scans", "--name", "real harmless command",
                    "--command", f"{shlex.quote(sys.executable)} -c 'print(56)'",
                ],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(record.returncode, 0, record.stderr)
            bundle = load_json(bundle_path)
            check = bundle["checks"][0]
            self.assertEqual(check["status"], "PASS")
            self.assertEqual(check["exit_code"], 0)
            self.assertRegex(check["evidence_digest"], r"^[0-9a-f]{64}$")
            self.assertTrue((tmp_dir / "evidence" / "security_policy_scans.log").is_file())
            fail = subprocess.run(
                [
                    sys.executable, str(script), "--bundle", str(bundle_path),
                    "--category", "integration", "--name", "intentional failure check",
                    "--command", f"{shlex.quote(sys.executable)} -c 'raise SystemExit(7)'",
                ],
                text=True, capture_output=True, check=False,
            )
            self.assertNotEqual(fail.returncode, 0)
            bundle = load_json(bundle_path)
            failed = next(item for item in bundle["checks"] if item["category"] == "integration")
            self.assertEqual(failed["status"], "FAIL")
            self.assertEqual(failed["exit_code"], 7)

    def test_verify_promotion_accepts_consistent_pipeline_executed_bundle_and_rejects_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            bundle = pipeline_executed_bundle()
            bundle_path = write_bundle(tmp_dir, bundle)
            report_path = tmp_dir / "report.json"
            report = evaluate_bundle(bundle, policy=load_policy(POLICY_PATH), stage="pre-deploy", workflows_dir=WORKFLOWS_DIR)
            report_path.write_text(json.dumps(report, sort_keys=True), encoding="utf-8")
            passed, summary, errors = verify_promotion(
                bundle_path, report_path,
                expected_sha=bundle["release"]["git_sha"],
                expected_digest=bundle["release"]["image_digest"],
                expected_environment="aws-dev",
            )
            self.assertTrue(passed, errors)
            self.assertEqual(summary["bundle_digest"], canonical_bundle_digest(bundle))
            wrong_digest = "sha256:" + "d" * 64
            failed, _, mismatch_errors = verify_promotion(
                bundle_path, report_path,
                expected_sha=bundle["release"]["git_sha"],
                expected_digest=wrong_digest,
                expected_environment="aws-dev",
            )
            self.assertFalse(failed)
            self.assertTrue(any("image_digest does not match" in error for error in mismatch_errors))


class DeployAndSmokeHelperTests(unittest.TestCase):
    def _fake_aws(self, directory: Path) -> tuple[Path, Path]:
        log_path = directory / "fake-aws.log"
        script = directory / "aws"
        script.write_text(
            "#!/usr/bin/env python3\n"
            "import json, os, sys\n"
            "from pathlib import Path\n"
            "args = sys.argv[1:]\n"
            "log = Path(os.environ.get('FAKE_AWS_LOG', 'fake-aws.log'))\n"
            "with log.open('a', encoding='utf-8') as handle:\n"
            "    handle.write(json.dumps(args) + '\\n')\n"
            "if args[:2] == ['sts', 'get-caller-identity']:\n"
            "    print(json.dumps({'Account': '123456789012', 'Arn': 'arn:aws:sts::123456789012:assumed-role/release/session'}))\n"
            "elif args[:2] == ['ecs', 'describe-services']:\n"
            "    svc = args[args.index('--services') + 1]\n"
            "    print(json.dumps({'services': [{'status': 'ACTIVE', 'taskDefinition': f'arn:aws:ecs:us-east-1:123456789012:task-definition/{svc}:1'}]}))\n"
            "elif args[:2] == ['ecs', 'describe-task-definition']:\n"
            "    name = args[args.index('--task-definition') + 1].split('/')[-1].split(':')[0]\n"
            "    print(json.dumps({'taskDefinition': {'taskDefinitionArn': args[args.index('--task-definition') + 1], 'revision': 1, 'status': 'ACTIVE', 'requiresAttributes': [], 'compatibilities': ['EC2','FARGATE'], 'registeredAt': '2026-12-19T00:00:00Z', 'registeredBy': 'arn:test', 'family': name, 'networkMode': 'awsvpc', 'requiresCompatibilities': ['FARGATE'], 'cpu': '256', 'memory': '512', 'containerDefinitions': [{'name': name, 'image': '000000000000.dkr.ecr.us-east-1.amazonaws.com/tf-aws-dev/' + name.replace('-service','') + '@sha256:' + 'b'*64, 'essential': True}]}}))\n"
            "elif args[:2] == ['ecs', 'register-task-definition']:\n"
            "    path = args[args.index('--cli-input-json') + 1].replace('file://', '')\n"
            "    payload = json.loads(Path(path).read_text())\n"
            "    family = payload.get('family', 'unknown')\n"
            "    print(json.dumps({'taskDefinition': {'taskDefinitionArn': f'arn:aws:ecs:us-east-1:123456789012:task-definition/{family}:2'}}))\n"
            "else:\n"
            "    print('{}')\n",
            encoding="utf-8",
        )
        os.chmod(script, 0o755)
        return script, log_path

    def test_deploy_plan_is_offline_and_apply_requires_approval(self) -> None:
        deploy_script = PROJECT_ROOT / "scripts" / "deploy_release.py"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            bundle = pipeline_executed_bundle()
            bundle_path = write_bundle(tmp_dir, bundle)
            report = evaluate_bundle(bundle, policy=load_policy(POLICY_PATH), stage="pre-deploy", workflows_dir=WORKFLOWS_DIR)
            report_path = tmp_dir / "report.json"
            report_path.write_text(json.dumps(report, sort_keys=True), encoding="utf-8")
            base = [
                sys.executable, str(deploy_script), "--bundle", str(bundle_path), "--report", str(report_path),
                "--expected-sha", bundle["release"]["git_sha"],
                "--expected-digest", bundle["release"]["image_digest"],
                "--expected-environment", "aws-dev", "--evidence-dir", str(tmp_dir / "evidence"),
            ]
            plan = subprocess.run(base, text=True, capture_output=True, check=False)
            self.assertEqual(plan.returncode, 0, plan.stderr)
            plan_payload = json.loads(plan.stdout)
            self.assertEqual(plan_payload["mode"], "plan")
            self.assertEqual(plan_payload["cloud_actions"], "NOT_EXECUTED_BY_PLAN")
            self.assertEqual(len(plan_payload["deployment"]["services"]), 2)
            env = os.environ.copy()
            env.pop("RELEASE_APPROVED", None)
            blocked = subprocess.run(base + ["--apply"], text=True, capture_output=True, check=False, env=env)
            self.assertNotEqual(blocked.returncode, 0)
            self.assertIn("RELEASE_APPROVED=1", blocked.stderr)

    def test_deploy_apply_and_rollback_with_fake_aws_executable(self) -> None:
        deploy_script = PROJECT_ROOT / "scripts" / "deploy_release.py"
        with tempfile.TemporaryDirectory() as tmp:
            tmp_dir = Path(tmp)
            fake_aws, aws_log = self._fake_aws(tmp_dir)
            bundle = pipeline_executed_bundle()
            bundle_path = write_bundle(tmp_dir, bundle)
            report = evaluate_bundle(bundle, policy=load_policy(POLICY_PATH), stage="pre-deploy", workflows_dir=WORKFLOWS_DIR)
            report_path = tmp_dir / "report.json"
            report_path.write_text(json.dumps(report, sort_keys=True), encoding="utf-8")
            env = os.environ.copy()
            env["RELEASE_APPROVED"] = "1"
            env["FAKE_AWS_LOG"] = str(aws_log)
            evidence_dir = tmp_dir / "evidence"
            base = [
                sys.executable, str(deploy_script), "--bundle", str(bundle_path), "--report", str(report_path),
                "--expected-sha", bundle["release"]["git_sha"],
                "--expected-digest", bundle["release"]["image_digest"],
                "--expected-environment", "aws-dev", "--evidence-dir", str(evidence_dir),
                "--aws-bin", str(fake_aws),
            ]
            applied = subprocess.run(base + ["--apply"], text=True, capture_output=True, check=False, env=env)
            self.assertEqual(applied.returncode, 0, applied.stderr)
            evidence = load_json(evidence_dir / "deployment-evidence.json")
            self.assertTrue(evidence["applied"])
            self.assertEqual(evidence["image_digest"], bundle["release"]["image_digest"])
            self.assertEqual(len(evidence["services"]), 2)
            calls = [json.loads(line) for line in aws_log.read_text(encoding="utf-8").splitlines()]
            self.assertTrue(any(call[:2] == ["ecs", "register-task-definition"] for call in calls))
            self.assertTrue(any(call[:2] == ["ecs", "update-service"] for call in calls))
            rollback_env = env.copy()
            rollback_env.pop("RELEASE_APPROVED", None)
            rollback_env["RELEASE_ROLLBACK_APPROVED"] = "1"
            rolled_back = subprocess.run(
                base + ["--rollback", "--deployment-evidence", str(evidence_dir / "deployment-evidence.json")],
                text=True, capture_output=True, check=False, env=rollback_env,
            )
            self.assertEqual(rolled_back.returncode, 0, rolled_back.stderr)
            rollback = load_json(evidence_dir / "rollback-evidence.json")
            self.assertTrue(rollback["rollback_verified"])
            self.assertTrue(rollback["manual_rollback"])

    def test_post_deploy_smoke_against_loopback_http_server(self) -> None:
        class Handler(BaseHTTPRequestHandler):
            def log_message(self, format: str, *args: object) -> None:
                return

            def do_GET(self) -> None:
                body = json.dumps({"status": "UP"}).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

        server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
        thread = threading.Thread(target=server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True)
        thread.start()
        try:
            url = f"http://127.0.0.1:{server.server_address[1]}/health/ready"
            output = Path(tempfile.mkdtemp(prefix="rg-smoke-")) / "smoke.json"
            result = subprocess.run(
                [
                    sys.executable, str(PROJECT_ROOT / "scripts" / "verify_post_deploy.py"),
                    "--url", url, "--output", str(output),
                ],
                text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            payload = load_json(output)
            self.assertTrue(payload["smoke_passed"])
            self.assertEqual(payload["checks_count"], 1)
            shutil.rmtree(output.parent, ignore_errors=True)
        finally:
            server.shutdown()
            thread.join(timeout=5)
            server.server_close()


if __name__ == "__main__":
    unittest.main()
````


## Local validation evidence

All commands below were executed locally/offline on 2026-12-19 on the workspace root (unless explicitly marked documented-only/NOT EXECUTED). No AWS/Azure/GCP credentials, cloud CLI, OIDC exchange, GitHub Actions run, ECR/ECS call, network deployment or cloud rollback was used. `complete_pass_bundle.json` was used only under explicit `--allow-test-fixture` self-test mode; `local_readiness_bundle.json` produced the honest FAILED/blocked result.

| Check | Actual local command | Actual local result | Cloud actions |
|---|---|---|---|
| Tool/runtime | `python3 --version`; PyYAML import | Python `3.12.12`; PyYAML `6.0.3` available | None |
| One-shot offline gate | `bash 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/run-local-validation.sh` | Exit `0`; all 8 stages passed (syntax/YAML, scan, 17 tests, workflow audit, synthetic PASS self-test, honest blocked readiness, secret scans, doc/map validator); temp files removed | **NOT EXECUTED** |
| Release-gate tests | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 04_APPLICATION/ecommerce-platform/platform/release-gate/tests -p 'test_*.py' -v` | `Ran 17 tests ... OK` including fake-aws deploy/rollback and loopback post-deploy smoke | None (fake temp aws + loopback only) |
| Workflow audit | `python3 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/validate_workflows.py` | `passed: true`, `errors: []`; `ci.yml` + `release-deploy.yml` pinned OIDC/manual-environment/rollback valid; `cloud_actions: NOT EXECUTED` | **NOT EXECUTED** |
| Synthetic PASS self-test | `python3 .../generate_deployment_report.py --bundle .../fixtures/complete_pass_bundle.json --stage final --allow-test-fixture --output-json <temp> --output-markdown <temp>` | Exit `0`; `gate_result: PASS`, `deployment_blocked: false`, `test_fixture_mode: true`, `human_approval_required: true`, `release_approval: NOT_APPROVED_BY_GATE`, 19/19 PASS, `workflow_audit_passed: true` | **NOT EXECUTED** (synthetic contract self-test only) |
| Honest local readiness | `python3 .../generate_deployment_report.py --bundle .../fixtures/local_readiness_bundle.json --stage final --output-json <temp> --output-markdown <temp>` | Exit non-zero; `gate_result: FAILED`, `deployment_blocked: true`, all 19 categories `NOT_EXECUTED`, >=19 blocking reasons | **NOT EXECUTED** |
| Project scanner | `python3 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/scan_project.py` | `RELEASE-GATE SCAN PASSED: scanned 19 text files; no secrets, state/plan files, task markers, suppressions, static AWS credential variables or unsafe workflow tokens found.` | None |
| Existing secret-scan gates | `python3 04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py --root .../platform/release-gate` and `--root .../.github/workflows` | Passed with canary self-test; no private keys/tokens/tfstate in scanned roots | None |
| Exact documentation validator | `python3 04_APPLICATION/ecommerce-platform/platform/release-gate/scripts/verify_reference_56.py` | `REFERENCE 56 VALIDATION PASSED: 21/21 exact full-file sections, 10 numbered Mermaid diagrams, policy 19-category/coverage/claims guardrails, synthetic fixture restriction, local readiness blocked fixture, workflow pin/OIDC/manual-environment/rollback audit, deploy/promotion/smoke guards, no cache/evidence residue, turn record at end, map row 56/rows 55/54/53/52/51/51A preserved and pointer 57.` and `Service map table-width check: 0 errors.` | None |
| Mermaid render | `/opt/homebrew/bin/mmdc -i <temp-diagram>.mmd -o <temp>.svg` for each of 10 blocks in temporary directory | `10/10` diagrams rendered without parse errors; temp output removed | None |
| Residue check | `find`/`git status` checks for `__pycache__`, `.pyc`, release-evidence dirs/logs/state files | No cache/evidence residue in package or workflows; no cloud state created | None |

**Actual gate outcome summary (local):** synthetic self-test PASS is explicitly `test_fixture_mode: true` and never release approval; honest local readiness is **FAILED / deployment_blocked: true** with all 19 mandatory categories `NOT_EXECUTED`. No release evidence, cloud deployment, rollback or teardown/residual was executed; human approval remains required.

## Warnings, limitations and honest gap register

| # | Gap / warning | What is true now | Risk if ignored | Required action before any production/cloud claim |
|---:|---|---|---|---|
| 1 | No cloud deployment/release executed | All AWS/GitHub cloud actions (workflow dispatch, OIDC, ECR, ECS, smoke, rollback, teardown/residual) are `NOT EXECUTED`; local readiness bundle is FAILED/blocked. | Fake release readiness or unapproved cloud action. | Complete approved pipeline evidence, protected environment approval, OIDC deploy, post-deploy smoke/rollback/residual and human sign-off; update doc only with real output. |
| 2 | Synthetic fixture not release evidence | `complete_pass_bundle.json` is `synthetic_test_fixture`; gate rejects it without `--allow-test-fixture`; promotion rejects test fixture mode. | Mistaking test fixture for approval. | Only use synthetic fixture for gate tests; real bundles must be `pipeline_executed` from actual commands. |
| 3 | Full pipeline evidence not collected in this turn | No full Java/Gradle build, JaCoCo 100% coverage report, E2E/contracts/PQC/load/cloud plan evidence was executed by reference 56. | Gate cannot legitimately PASS release today. | Run approved full pipeline, record each category with real commands/digests, document coverage exceptions if any. |
| 4 | Fake AWS tests are not cloud proof | Deploy/rollback helper tested with fake `aws` executable and temp evidence only; real OIDC, ECR, ECS task definitions, ALB/edge, wait/rollback timing not proven. | Deploy helper may fail on real account/service names/permissions or rollback timing. | Review against actual reference 45/46 runtime outputs, test approved deployment dry-run/plan, then approved apply with stop/rollback readiness. |
| 5 | Workflow execution not tested in GitHub | `ci.yml`/`release-deploy.yml` are YAML-parsed and policy-audited locally; GitHub Actions not run; protected environment reviewers/vars/OIDC trust configured externally. | Workflow may fail/variables missing or run with wrong working directory/permissions. | Configure GitHub environment protection reviewers, repository vars/secrets and AWS OIDC trust; review working-directory assumption; run approved pipeline and inspect real logs. |
| 6 | Workflow checkout root assumption | Workflows use app-relative paths (`./scripts/...`); if GitHub repo root is workspace root, working-directory must be set to `04_APPLICATION/ecommerce-platform`. | CI step path errors. | Confirm actual GitHub repository root; add reviewed `working-directory`/path adjustment if needed. |
| 7 | OIDC/Pin SHAs need supply-chain review | Actions pinned to commit SHAs resolved at authoring time; no automated SHA refresh/dependabot configured. | Stale/vulnerable action or wrong SHA. | Verify SHAs against official release tags in review; update via reviewed PR; keep workflow audit gate. |
| 8 | Rollback evidence nuance | Rollback evidence accepts previous immutable digest or previous task definition ARN; failure rollback with tag-based previous image may lack digest. | Rollback proof less precise for tag-based prior task definition. | Prefer immutable digest task definitions before release; ensure rollback evidence records exact previous task definition/digest and human verifies. |
| 9 | Post-deploy smoke is shallow | `verify_post_deploy.py` only GETs supplied health URLs expecting 200 + JSON UP/ok. | Doesn't prove full user journey, security, data integrity or SLO. | Add approved full E2E/read-only checks to pipeline evidence; never treat smoke alone as complete verification. |
| 10 | Teardown/residual and cost not cloud-executed | Local lab has no cloud cost; teardown/residual evidence in fixture is synthetic; billing lag not checked in cloud. | Claiming zero cost or leaving cloud residue. | Execute approved teardown/residual/cost check; preserve evidence and disclose billing lag; never claim zero cost. |
| 11 | Coverage exceptions process | Gate validates documented exception fields only when coverage <100; cannot judge whether exception is technically justified. | Rubber-stamped coverage exceptions. | Require real reviewer/approval reference per exception; keep target 100% for business/security decision lines; no skipped coverage. |
| 12 | No parity/cross-cloud/PQC overclaim allowed | Gate rejects forbidden false claims true and PQC overclaims; local validation is not proof of parity/equivalence/PQ safety. | Misleading architecture/security claims. | Keep labels honest and provider-specific; verify in approved labs before claims. |
| 13 | Independent final audit remains human-owned | Prompt 12 audit must not self-approve/self-release. Gate also never marks APPROVED/RELEASED. | Fake sign-off. | Human release authority reviews report, evidence and residual/cost; preserve approval record; update doc only after real execution. |
| 14 | Earlier references preserved | References `01`–`55` and optional `51A` were not rewritten; only map tracker updated. | Scope creep/overwriting validated work. | Continue strict numbered order at `57`; create new references and keep turn records. |

## Cloud-only deployment/release procedure (documented only, NOT EXECUTED)

> **STOP — explicit human approval is required before any GitHub Actions release workflow, AWS OIDC login, ECR promotion, ECS deployment, rollback, teardown or residual check.** Record the release scope/ID, exact 40-char git SHA, immutable `sha256:` image digest, approved AWS account/region/`aws-dev`, budget/expiry, named owner, protected GitHub environment reviewer(s), OIDC role ARN/region repository variables, stop/rollback triggers and teardown owner. Do not use static AWS access/secret/session key variables, production data or shared endpoints. **Every action in this section is NOT EXECUTED.**

### Cloud release preconditions and approval gate (human-owned)

| Precondition | Required recorded value | Why it matters | Current status |
|---|---|---|---|
| Release identity | Exact 40-char git SHA, immutable `sha256:` image digest, release ID, target environment `aws-dev`, approved budget/expiry | Prevents deploying wrong artifact/mutable tag or unapproved environment. | **NOT EXECUTED** |
| Protected environment | GitHub environment protection reviewers and deployment branch/tag rules; human approval after pre-deploy report PASS | Enforces manual environment approval per D-052 and prevents unattended cloud deploy. | **NOT EXECUTED** |
| OIDC identity | AWS deploy role ARN and region from repository vars; trust policy restricted to repository/environment; no static AWS keys | Short-lived federated credentials instead of stored secrets. | **NOT EXECUTED** |
| Real pipeline evidence | `release-evidence` artifact from approved CI run with `evidence_kind: pipeline_executed`, all pre-deploy categories PASS with real logs/digests, coverage exceptions if any | Gate cannot legitimately pass without executed pipeline checks. | **NOT EXECUTED** |
| Rollback/smoke/teardown | Approved smoke health URLs, previous task definitions/digests for rollback, rollback owner/trigger, teardown/residual owner and billing-lag disclosure | Enables safe rollback and honest residual/cost reporting. | **NOT EXECUTED** |

### Documented cloud release sequence (do not run without approval; NOT EXECUTED)

| Step | Cloud/GitHub action | Expected real evidence if later approved | Status |
|---:|---|---|---|
| 1 | Record approval/preconditions above; configure protected environment/OIDC vars; confirm reference 44/45/46/52/55 prerequisites as applicable. | Approval record, protected environment reviewer/rule evidence (no secrets). | **NOT EXECUTED** |
| 2 | Run approved CI/full pipeline; execute each mandatory pre-deploy category and record with `run_and_record.py`; publish `release-evidence` artifact. | Actual commands/exit 0/logs/SHA-256 digests; coverage exceptions documented; real SHA/digest/environment. | **NOT EXECUTED** |
| 3 | Dispatch `release-deploy.yml` with environment, git SHA, image digest, evidence run ID; gate job audits workflows and generates pre-deploy report. | Gate report PASS/FAILED with bundle digest; any FAIL/SKIPPED/NOT_EXECUTED/missing blocks deploy. | **NOT EXECUTED** |
| 4 | Human reviewer approves protected environment; deploy job verifies promotion then assumes AWS role via OIDC (no static keys). | Promotion verification passed; STS caller identity matches approved account/non-root. | **NOT EXECUTED** |
| 5 | `deploy_release.py --apply` checks `RELEASE_APPROVED=1`, registers task definitions pinned to `repo@sha256:<digest>`, updates ECS with circuit-breaker rollback and waits stable. | Actual task definition ARNs/digests, service update/wait results, `deployment-evidence.json`. | **NOT EXECUTED** |
| 6 | Post-deploy smoke probes approved URLs; on failure run `--rollback` with `RELEASE_ROLLBACK_APPROVED=1` and record rollback evidence; generate final 19-category report. | Real smoke results, rollback evidence if triggered, final report requiring all 19 PASS; gate never approves/releases without human sign-off. | **NOT EXECUTED** |
| 7 | Complete teardown/residual evidence, run independent residual/cost check, disclose billing lag; update reference 56/map row 56 with real outputs only. | Real residual owner/action report and cost note; **zero cost never claimed**; doc/map truthfully updated. | **NOT EXECUTED** |

Local validation executes only offline gate/workflow/fake-aws/loopback checks. The canonical next numbered local reference after this locally validated slice is `57` (OpenShift isolated lab and runtime decision), while reference `56` cloud release/deployment remains approval-gated behind the serial procedure above.

## Turn record / chat transcript

### Learner request / task (reference 56 continuation and future apply requirement)

```text
next deteailed reference and all the details ready for implementation and apply

Continue strict numbered order at reference 56 after reference 55: complete the release/deployment report gate and final audit reference locally/offline with full details, evidence policy, mandatory category PASS/FAIL gate, GitHub Actions CI/CD workflow management per D-052 (pinned actions, OIDC to AWS with no static keys, manual environment approval, immutable digest promotion, rollback and post-deploy verification), automated report generation/validation, tests and complete documentation; do not execute unapproved cloud/paid actions; update the service reference map only after real local validation and prepare the serial cloud release/apply/update procedure for future execution.
```

### Assistant final response (preserved)

- Completed reference `56` locally/offline only: added release/deployment report gate package `platform/release-gate/` with 19-category policy (16 pre-deploy + 3 post-deploy), PASS-only evidence gate validating executed command/exit code/timestamp/duration/SHA-256 digest, coverage 100% target with documented per-file exceptions, forbidden claim/PQC/multicloud/digest/smoke/teardown/rollback invariants, workflow audit (pinned 40-char action SHAs, no static AWS keys/unsafe triggers, OIDC, protected environment, artifact/report promotion, post-deploy smoke and rollback), evidence recorder, report generator, promotion verifier, immutable-digest ECS deploy/rollback helper, approved-URL GET smoke verifier, synthetic gate-contract fixture, honest all-NOT_EXECUTED local readiness fixture, scanner, validation runner, reference validator, README and complete doc 56 with 21 exact full-file sections and 10 detailed Mermaid diagrams.
- Updated `.github/workflows/ci.yml` with pinned commit-SHA actions, least permissions, release-gate workflow audit/scanner/tests and existing checks; added `.github/workflows/release-deploy.yml` with manual `workflow_dispatch`, artifact gate job, protected `environment` deploy job, OIDC AWS credentials (no static keys), promotion verification, immutable digest deploy, post-deploy smoke, failure rollback and evidence upload.
- Executed locally/offline with Python `3.12.12`/PyYAML `6.0.3`: 17 tests OK including fake-aws deploy/rollback and loopback smoke; workflow audit passed for `ci.yml` + `release-deploy.yml`; synthetic PASS self-test with explicit `--allow-test-fixture` returned PASS with `test_fixture_mode: true`, `human_approval_required: true`, `release_approval: NOT_APPROVED_BY_GATE`; honest `local_readiness_bundle.json` returned FAILED/deployment_blocked true with all 19 categories NOT_EXECUTED; scanner clean (19 text files), secret-scan gates passed; reference validator 21/21 exact sections, 10/10 Mermaid rendered, map row `56`/pointer `57`, table widths 0 errors.
- **NOT EXECUTED:** every cloud/GitHub deployment/release action — no GitHub Actions run/workflow dispatch/artifact upload, protected environment reviewer approval, OIDC exchange, AWS STS/ECR/ECS call, image push, ECS deploy/rollback, live smoke, teardown/residual, cloud cost query or full Java/Gradle/E2E/coverage/PQC/load pipeline run in this turn; no APPROVED/RELEASED status, no fake cloud/coverage/PQC/parity/cross-cloud/zero-cost claim.
- Updated `SERVICE_REFERENCE_MAP.md` row `56`/tracker/queue/logs/evidence and canonical pointer to reference `57`, preserving rows `01`–`55` and `51A`. Future approved release follows doc 56 serial sequence (approval → real pipeline evidence → pre-deploy gate report → protected manual environment approval → OIDC/promotion verification → immutable digest deploy → post-deploy smoke/rollback → final 19-category report/teardown-residual/cost evidence), with doc 56/map updated only after real output exists.
