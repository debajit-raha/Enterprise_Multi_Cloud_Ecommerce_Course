# Compatibility Research — AWS CDK v2, CloudFormation and Maven Build Proof

- Family: AWS CDK v2 / CloudFormation and Maven build proof
- Research date: 2026-12-15
- Status: CANDIDATE — no synth/build proof yet
- Follows: Prompt 02 (one named technology family at a time)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| AWS CDK v2 getting started | https://docs.aws.amazon.com/cdk/v2/guide/getting_started.html | Install CDK CLI with `npm install -g aws-cdk` or a pinned version; local project installs use `npx aws-cdk` |
| AWS CDK prerequisites | https://docs.aws.amazon.com/cdk/v2/guide/prerequisites.html | All CDK languages require Node.js 22.x or later; active LTS recommended; TypeScript 3.8+, Java JDK 8+ and Maven 3.5+ where applicable |
| AWS CDK supported Node versions | https://docs.aws.amazon.com/cdk/v2/guide/node-versions.html | Supported Node LTS list at access date: 24.x, 22.x; 20.x support ended 2026-10-30; Node 26 not listed as supported |
| AWS CDK bootstrapping | https://docs.aws.amazon.com/cdk/v2/guide/bootstrapping.html | Each AWS environment (account/region) must be bootstrapped; bootstrap stack `CDKToolkit` creates S3 bucket, ECR repo, IAM roles via CloudFormation |
| AWS CloudFormation quotas | https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/cloudformation-limits.html | Account/region quotas apply to templates, parameters, outputs, mappings and nested stacks; verify exact quota for account/region |
| AWS CDK library release | https://github.com/aws/aws-cdk/releases/tag/v2.279.0 | Current observed `aws-cdk-lib` release v2.279.0 (2026-12-11) |
| npm `aws-cdk` | https://www.npmjs.com/package/aws-cdk | Current observed CLI package 2.1150.0; engines Node >=22.0.0 |
| npm `aws-cdk-lib` | https://www.npmjs.com/package/aws-cdk-lib | Current observed library 2.279.0; engines Node >=20.0.0 |
| npm `typescript` | https://www.npmjs.com/package/typescript | Current observed TypeScript 7.0.2; engines Node >=16.20.0; CDK requires 3.8+ |
| Node.js release index | https://nodejs.org/dist/index.json | Latest Node 24.x observed v24.24.0 LTS (Krypton) 2026-12-07; latest LTS line 26.15.0 is not listed as CDK-supported at access date |
| Apache Maven 3.10.3 release notes | https://maven.apache.org/docs/3.10.3/release-notes.html | Maven 3.10.3 requires Java 8+; CDK Java prerequisites require Maven 3.5+ |

## Candidate selection and why

| Component | Candidate | Why | Status |
|---|---|---|---|
| Node.js | `24.24.0` LTS (Krypton) | Active LTS line; explicitly in AWS CDK supported Node versions table (24.x); CDK requires 22.x or later | CANDIDATE |
| TypeScript | `7.0.2` | Current npm release; CDK requires TypeScript 3.8+; compatibility with CDK/JSII tooling needs proof | CANDIDATE |
| AWS CDK CLI (`aws-cdk`) | `2.1150.0` | Current npm package at access date; requires Node >=22 | CANDIDATE |
| AWS CDK library (`aws-cdk-lib`) | `2.279.0` | Current GitHub release and npm package at access date | CANDIDATE |
| Maven | `3.10.3` | Current Maven 3.10 patch; CDK Java prerequisite requires Maven 3.5+; local Maven is older | CANDIDATE / proof BLOCKED |

The course architecture keeps Terraform as the only platform IaC owner. The CDK v2 track is the
isolated later blueprint Part 10 track (ADR-0010), with no shared resources. CDK TypeScript is the
proposed default language for the isolated lab; the Maven build proof covers the Java CDK
comparison/build path and Java builds. Do not introduce a second Terraform/CDK ownership overlap.

## OS/architecture and prerequisites

| Tool | Requirements observed from official docs | Local proof status |
|---|---|---|
| Node.js 24.24.0 LTS | Download for macOS/Windows/Linux from nodejs.org; CDK supports Node 24.x; Node 22.x also supported | Local Node v24.7.0 (older 24 patch); npm 11.5.1; no CDK proof |
| AWS CDK CLI 2.1150.0 | Node.js >=22; install per project with `npm install aws-cdk@2.1150.0` (local) and invoke `npx aws-cdk`; global install optional | `cdk` not installed; proof BLOCKED |
| AWS CDK library 2.279.0 | Node.js >=20; TypeScript app requires `aws-cdk-lib@2.279.0` and `constructs` peer dependency; verify exact via `npm install` | No app/package proof; no synth |
| TypeScript 7.0.2 | CDK prerequisites TypeScript 3.8+; Node >=16.20; exact compatibility with ts-node/JSII/CDK must be proven | No proof |
| Maven 3.10.3 / JDK 21 LTS | CDK Java prerequisites JDK 8+ and Maven 3.5+; Java 25 candidate is already a Java-family row | Local Maven 3.9.10; no Maven build proof |

## CloudFormation constraints to preserve

1. **Bootstrap is per environment:** each AWS account/region used by CDK must be bootstrapped;
   `cdk bootstrap` creates the `CDKToolkit` CloudFormation stack with S3, ECR and IAM roles. Do not
   bootstrap or deploy in COMP-01; AWS account setup is not approved yet.
2. **CloudFormation is regional:** stacks, changes and quotas apply per account/region. Record the
   target region when account setup is approved; never assume a stack is global.
3. **Template quotas:** CloudFormation limits parameters, mappings, outputs, resources and nested
   stack operations; verify current account/region quotas before designing large stacks.
4. **Change sets and rollback:** `cdk diff` compares synthesized template to deployed stack;
   `cdk deploy` creates/updates CloudFormation stacks; failed deployments roll back according to
   stack behaviour. Inspect stack events and resources in the console during Part 10 labs.
5. **Destroy is stack-scoped:** `cdk destroy` deletes resources owned by that stack only. Retained
   resources, S3 object versions, ECR images, logs, external resources and bootstrap resources
   need explicit residual checks.
6. **Ownership isolation:** CDK stack must have its own VPC/ALB/ECR/DynamoDB/log group and tags; no
   Terraform-managed resource may be imported or shared. CDK bootstrap stack itself is separate.
7. **No cloud in COMP-01:** synth/unit tests are local only; `cdk deploy`, `cdk bootstrap` and
   `cdk destroy` require later human approval and account/region/budget.

## Licensing summary

| Component | License observed | Course note |
|---|---|---|
| AWS CDK and aws-cdk-cli repositories | Apache-2.0 | Provider/CLI libraries can be used in course examples; preserve notices |
| TypeScript | Apache-2.0 | Use pinned dev dependency |
| Maven | Apache-2.0 | Build tool license |
| Node.js | Node.js project license (MIT-style with bundled third-party notices) | Verify bundled third-party notices for distribution |
| AWS CDK bootstrap/CloudFormation resources | AWS service terms and billing apply when deployed | No AWS account or deployment in COMP-01 |

## Proof plan (not yet run)

1. Pin Node.js 24.24.0 LTS via a version manager; verify `node --version` and `npm --version`.
2. In a local proof directory only after approval, install `aws-cdk@2.1150.0` and
   `aws-cdk-lib@2.279.0` locally (do not use global unpinned CLI); commit lockfile.
3. Run `npx aws-cdk --version`; create a minimal TypeScript CDK app; run `npx aws-cdk synth` with
   no AWS credentials and no deploy; inspect synthesized CloudFormation template.
4. Add one unit assertion test (for example a stack name/tag) and save output.
5. For Maven: install/use Maven 3.10.3 with JDK 21 LTS; run a minimal Java CDK/Maven compile/test proof
   only when the Java CDK comparison track is approved; save output.
6. Record any TypeScript 7 / CDK v2 or Node 24 compatibility failures and fall back only with a
   documented decision.
7. Promote rows from `CANDIDATE` only after actual command output is saved.

## Blockers

- Local Node.js is v24.7.0 (older than candidate 24.24.0); `cdk` is not installed; no CDK synth or test.
- Maven local is 3.9.10 (candidate 3.10.3 not installed); no Maven/CDK Java build proof.
- Gradle 9.9.4 and Maven 3.10.3 are still missing for the Java family; OpenJDK distribution choice
  and Temurin install evidence remain pending.
- Docker local stack is older than candidate pins; no Compose proof run.
- Terraform local is 1.17.2 (candidate 1.17.3); OpenTofu missing; no provider init/validate/plan proof.
- No AWS account, region, budget or CDK bootstrap is approved; no cloud deployment or destroy is
  permitted in COMP-01.
- Exact CloudFormation quotas and CDK bootstrap resource costs must be verified before any AWS lab.
