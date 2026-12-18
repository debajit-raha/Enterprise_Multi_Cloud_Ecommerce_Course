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
