# L03-02 — AWS SDK for Java v2 and Spring Cloud AWS Compatibility Check

- Status: **DRAFT — NOT RECORDING-READY**
- Part: 03 — Developer workstation, installation and reproducible tooling
- Course blueprint allocation: Part 03, lecture L03-02 of 18
- Prerequisites: L03-01 workstation setup checkpoint passed
- Code implemented by this lecture: **NONE** — dependency compatibility check only
- Source of truth: `03_COMPATIBILITY/RESEARCH_aws_sdk_services.md`, `COMPATIBILITY_MATRIX.csv`, `tools-versions.yaml`, `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md`

## Purpose

By the end of this lecture, a learner can explain why the AWS SDK for Java v2 version is pinned through a BOM, why Java 21 LTS is the primary runtime instead of Java 25, why Spring Cloud AWS is not used in v1, which core AWS services each adapter will call, and why region/account approval is required before any real AWS call.

## Prerequisite check

1. L03-01 is complete: `git --version`, `java -version`, `javac -version`, `docker --version`, `docker compose version` and `docker run --rm hello-world` all passed.
2. Java 21 LTS is active (`java -version` reports 21.x), or the instructor has approved a documented exception.
3. The learner can open `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv` and `tools-versions.yaml`.
4. No AWS account, access key or cloud resource is needed.

## Story

A workshop buys a matched set of machine parts from one catalogue instead of guessing one part from each shop. AWS SDK service clients are those matched parts: one BOM version aligns DynamoDB, S3 and SQS clients. The shop also has a regional catalogue: a tool may exist in one town's shop but not another, so we check the region before ordering.

## Where the analogy is not exact

The BOM is a Maven/Gradle dependency version list, not a physical box. It does not install AWS services or create resources. Spring Cloud AWS is an optional convenience layer over the SDK, not a required part of the SDK. Region availability is checked in AWS documentation and later in the approved AWS account, not guessed from a local machine.

## Technical mapping

| Concept | Real component | Decision in this course |
|---|---|---|
| Matched SDK parts | `software.amazon.awssdk:bom:2.61.0` | Pin all Java SDK service clients through this BOM |
| Runtime | Java 21 LTS | Primary candidate because AWS SDK v2 declares full support on Java 8, 11, 17 and 21 |
| Upgrade lab | Java 25 LTS | Deferred until SDK + Spring Boot + Gradle proof passes |
| Service clients | DynamoDB, S3, SQS, SNS clients | Use only clients approved by architecture; adapters keep SDK types out of domain code |
| Optional Spring layer | Spring Cloud AWS | **NOT USED** in v1; stable 4.2.x targets Spring Boot 4.0.x; 4.3.x for Boot 4.2 is prerelease at access date |
| Region | AWS region | Region must be approved; service availability varies by region |
| Credentials | AWS credential provider chain | No keys in code; no cloud calls in COMP-01 |

## Terminology

Definitions of every term and acronym are in `../GLOSSARY.md`.

- **BOM** — Bill of Materials: a dependency version list that keeps library versions aligned.
- **SDK** — Software Development Kit: client libraries for calling a service API.
- **Adapter** — A thin class that translates our domain ports to an external SDK or provider.
- **Spring Cloud AWS** — An optional Spring integration library for AWS services.
- **Region** — An AWS geographic area where services and endpoints are hosted.
- **Milestone / prerelease** — An early release not recommended as a production baseline.

## Architecture explanation

The platform uses the AWS SDK for Java v2 directly in infrastructure adapters: DynamoDB for the catalogue, S3 for invoice documents, SQS for S3 event notifications, and other service clients only where the architecture requires them. We pin one SDK BOM version, 2.61.0, observed from the official release and Maven metadata on 2026-12-15. AWS SDK documentation requires Java 8 or later and the SDK README lists full support for Java 8, 11, 17 and 21. Because this platform is Java/Spring Boot, the conservative primary runtime is Java 21 LTS, while Java 25 stays an upgrade lab. Spring Cloud AWS is not used in v1: stable 4.2.2 targets Spring Boot 4.0.x, and the 4.3.x line aligned with Spring Boot 4.2.x is a milestone at the access date. No SDK dependency is added to a project in this lecture; repository bootstrap and implementation happen later. No AWS credentials are used and no AWS API is called.

## Exact implementation steps

1. Confirm Java 21 is active:

   ```bash
   java -version
   javac -version
   ```

2. Open `03_COMPATIBILITY/RESEARCH_aws_sdk_services.md` and read the official sources table and the Java-runtime decision.
3. Open `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv` and locate rows starting with `aws-sdk-java-v2`, `aws-service-dynamodb`, `aws-service-s3`, `aws-service-sqs`, `aws-service-sns` and `spring-cloud-aws`.
4. Open `tools-versions.yaml` and locate `aws_sdk_services`.
5. Write in your notes: SDK BOM `2.61.0`, Java primary `21 LTS`, Spring Cloud AWS `NOT_SELECTED`, and list the four core service clients to verify later.
6. Confirm no AWS CLI or account is needed for this lecture; do not run an AWS SDK call.
7. Stop at the checkpoint; dependency installation and real SDK smoke tests belong to later implementation/compatibility proof after approval.

## Full code references

- `03_COMPATIBILITY/RESEARCH_aws_sdk_services.md` (exists)
- `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv` (exists)
- `tools-versions.yaml` (exists)
- `03_COMPATIBILITY/evidence/env-aws-sdk-2026-12-15.txt` (exists)
- `08_COURSE_CONTENT/COMPATIBILITY_CHECKS.md` (exists)
- Application code and build files: `NOT CREATED`

No Java source, Gradle build file or AWS client is created in this lecture.

## Updated new file tree and file structure

```text
03_COMPATIBILITY/
  RESEARCH_aws_sdk_services.md
  COMPATIBILITY_MATRIX.csv
  evidence/env-aws-sdk-2026-12-15.txt
tools-versions.yaml
08_COURSE_CONTENT/
  COMPATIBILITY_CHECKS.md
  PART_03/lectures/L03-02-aws-sdk-java-compatibility.md   ← this file
```

## Complete commands

```bash
java -version
javac -version
grep -n "aws-sdk-java-v2\|aws-service-\|spring-cloud-aws" 03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv
grep -n -A 35 "aws_sdk_services:" tools-versions.yaml
cat 03_COMPATIBILITY/RESEARCH_aws_sdk_services.md
```

## Spoken narration

In this lecture we check the AWS SDK for Java before any application code depends on it. The SDK is pinned through one BOM version, 2.61.0. We choose Java 21 LTS as the primary runtime because the AWS SDK documentation declares full support for Java 8, 11, 17 and 21, while Java 25 remains an upgrade lab until we prove it. We also decide not to use Spring Cloud AWS in the first version because the stable line targets Spring Boot 4.0.x and the line aligned with Spring Boot 4.2.x is still a milestone. The core AWS services we will call through adapters are DynamoDB, S3 and SQS, with SNS reserved for comparison labs. We do not create resources or call AWS in this lecture; we only record the compatibility constraints and keep the proof blocked until credentials, region and build tools are approved.

## On-screen action

- Show `RESEARCH_aws_sdk_services.md` sources table and Java-runtime decision.
- Show the SDK BOM row and Spring Cloud AWS `NOT_SELECTED` row in `COMPATIBILITY_MATRIX.csv`.
- Show `aws_sdk_services` section in `tools-versions.yaml`.
- Show the checkpoint questions.

## Terminal action

- Run `java -version` and `javac -version`; confirm 21.x.
- Run the grep commands to display the matrix and YAML rows.
- Do not run `aws`, `curl` to AWS APIs, or any SDK code.

## Code action

No code is added. When a later implementation Part creates the Gradle build, it will declare the SDK BOM `2.61.0` and only the service clients actually used; that change must be reviewed with a dependency lock and proof. Do not paste a dependency block into any project in this lecture.

## Expected output

`java -version` and `javac -version` report `21.x`. The matrix displays the `aws-sdk-java-v2` row at `2.61.0`, core service candidate rows, and `spring-cloud-aws` as `NOT_SELECTED`. `tools-versions.yaml` shows `aws_sdk_services` with `status: CANDIDATE`.

## Pause / checkpoint

Answer these before continuing:

1. Which BOM version aligns all AWS SDK Java v2 clients?
2. Why is Java 21 primary instead of Java 25?
3. Is Spring Cloud AWS selected for v1, and why not?
4. Name two core AWS service clients and one constraint for each.
5. Why can we not run a real SDK smoke test now?

## Troubleshooting

| Symptom or risk | What to check and do |
|---|---|
| `java -version` is still 25 or 24 | Return to L03-01, fix `JAVA_HOME`/`PATH`, reopen terminal; the SDK primary is Java 21 LTS. |
| Cannot find matrix rows | Run the exact grep command; the file is `03_COMPATIBILITY/COMPATIBILITY_MATRIX.csv`. |
| Tempted to use Spring Cloud AWS because it is convenient | Read the Spring Cloud AWS compatibility table: stable 4.2.x targets Spring Boot 4.0.x; 4.3.x for Boot 4.2 is prerelease at access date. Stay with direct SDK adapters in v1. |
| Tempted to run AWS CLI or SDK call | Stop. No AWS account/region/credentials are approved; no cloud calls in COMP-01. |
| SDK versions differ between clients | Use the BOM; never pin mismatched individual client versions. |

## Security and cost implications

- Never put AWS access keys, secrets or tokens in code, Git, notes or lecture slides.
- No AWS account, region or budget is approved; no cloud call and no cost is created here.
- Real credentials later use workload identity/provider chain; local proof must not touch a real account.
- SDK adapter boundaries keep credentials, region and PII handling reviewable.

## Test evidence

No runtime test was run. The workspace has recorded only the official-source research and environment capture (`E-COMP01-05`). Proof remains `BLOCKED` until Gradle/Maven pins are installed, a dependency-resolution/compile proof is approved, and real AWS credentials/region are approved later.

## Exercise

Write the five checkpoint answers in your own words and name one constraint for DynamoDB, S3 and SQS.

## Answer key

1. `software.amazon.awssdk:bom:2.61.0`.
2. AWS SDK Java v2 declares full support on Java 8, 11, 17 and 21; Java 25 is an upgrade lab until SDK/Spring/Gradle proof passes.
3. Not selected: architecture uses direct SDK adapters; stable 4.2.2 targets Spring Boot 4.0.x, while 4.3.x for Spring Boot 4.2 is prerelease at access date.
4. Examples: DynamoDB conditional writes/transactional limits/Streams; S3 presigned expiry/versioning/event notifications; SQS visibility timeout/DLQ.
5. No dependency/build proof, no approved AWS account/region/credentials, and COMP-01 forbids cloud calls.

## Transition

L03-03 checks Kafka, Confluent, Schema Registry, Flink and connector compatibility. Gradle wrapper and later tool installs follow in later Part 03 units. Do not move to real AWS SDK implementation until compatibility and repository bootstrap gates pass.
