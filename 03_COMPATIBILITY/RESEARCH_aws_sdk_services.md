# Compatibility Research — AWS SDK for Java v2, Spring Cloud AWS and Core AWS Services

- Family: AWS SDK for Java v2, Spring Cloud AWS (only if used), and core AWS services
- Research date: 2026-12-15
- Status: CANDIDATE — no dependency/build proof yet
- Follows: Prompt 02 (one named technology family at a time)

## Official sources checked (accessed 2026-12-15)

| Source | URL | What it establishes |
|---|---|---|
| AWS SDK for Java 2.x setup | https://docs.aws.amazon.com/sdk-for-java/latest/developer-guide/setup-java-buildtool.html | Requires Java 8 or later for SDK 2.x; build tool (Maven/Gradle) setup |
| AWS SDK Java v2 support policy | https://github.com/aws/aws-sdk-java-v2#maintenance-and-support-for-java-versions | Full support on LTS releases Java 8, 11, 17 and 21; individual features may require newer Java |
| AWS SDK Java v2 release | https://github.com/aws/aws-sdk-java-v2/releases/tag/2.61.0 | Current observed release 2.61.0 dated 2026-12-14 |
| Maven BOM metadata | https://repo1.maven.org/maven2/software/amazon/awssdk/bom/maven-metadata.xml | Current release `2.61.0`; metadata updated 2026-12-15 |
| AWS SDK Java v2 license | https://github.com/aws/aws-sdk-java-v2/blob/master/LICENSE.txt | Apache License 2.0 |
| Spring Cloud AWS repository | https://github.com/awspring/spring-cloud-aws | Project docs and release list |
| Spring Cloud AWS compatibility table | https://github.com/awspring/spring-cloud-aws/blob/main/README.md | Spring Cloud AWS 4.2.x supports Spring Boot 4.0.x; 4.3.x is aligned with Spring Boot 4.2.x; 4.3.0-M1 is a prerelease |
| Spring Cloud AWS releases | https://github.com/awspring/spring-cloud-aws/releases | Latest stable observed v4.2.2 (2026-11-12); latest prerelease v4.3.0-M1 (2026-12-03) |
| Spring Cloud AWS license | https://github.com/awspring/spring-cloud-aws/blob/main/LICENSE.txt | Apache License 2.0 |
| AWS service information / endpoints | https://docs.aws.amazon.com/general/latest/gr/aws-service-information.html | Service endpoints and regional availability reference |
| AWS regional services list | https://aws.amazon.com/about-aws/global-infrastructure/regional-product-services/ | Region availability varies by service; verify before deployment |

## Decision on Java runtime

The AWS SDK for Java v2 declares **full support on Java 8, 11, 17 and 21**, and its README notes
that individual features may not be supported on newer releases. Therefore the compatibility
candidate is amended:

- **Primary Java candidate: Java 21 LTS** (Temurin 21 proposed), within Spring Boot 4.2.0's
  Java 17-27 range and fully supported by AWS SDK Java v2.
- **Java 25 LTS** remains an upgrade-lab candidate; it must not be used for SDK-heavy services
  until the project proves SDK + Spring Boot + Gradle tests on Java 25.

This supersedes assigning Java 25 as primary in earlier COMP-01 notes.

## Candidate selection and rationale

| Component | Candidate | Why | Status |
|---|---|---|---|
| AWS SDK for Java v2 (BOM) | `2.61.0` | Current official release and Maven BOM at access date; Apache-2.0 | CANDIDATE |
| Java runtime for SDK | `21 LTS` | AWS SDK full support list includes Java 21; Spring Boot 4.2 and Gradle 9.9.4 support Java 21 | CANDIDATE |
| Spring Cloud AWS | **NOT USED in v1** | Architecture uses AWS SDK v2 adapters directly; Spring Cloud AWS 4.2.x targets Spring Boot 4.0.x, while 4.3.x (needed for Boot 4.2.x) is milestone-only at access date | NOT_SELECTED |
| DynamoDB client | `software.amazon.awssdk:dynamodb` via BOM 2.61.0 | Catalogue store access; conditional writes and Streams | CANDIDATE |
| S3 client | `software.amazon.awssdk:s3` via BOM 2.61.0 | Invoice document presigned URLs and object operations | CANDIDATE |
| SQS/SNS clients | `software.amazon.awssdk:sqs` / `sns` via BOM 2.61.0 | S3 event queue and notification/event comparison labs | CANDIDATE |
| Other AWS service clients | BOM 2.61.0 (KMS, Secrets Manager, CloudWatch, etc. as used) | Only add clients actually used by approved architecture | CANDIDATE |

## Why Spring Cloud AWS is not selected for v1

1. The architecture already defines explicit AWS SDK adapters for DynamoDB, S3 and queues; adding
   Spring Cloud AWS would add a second abstraction and extra magic around credentials/regions.
2. Spring Cloud AWS 4.2.2 is stable for Spring Boot 4.0.x, not 4.2.0; the 4.3.x line aligned with
   Spring Boot 4.2.x is prerelease (`4.3.0-M1` observed).
3. It is allowed only if a later ADR approves it after official compatibility proof with Spring
   Boot 4.2.0 and the AWS SDK version.

## Compatibility constraints to preserve

1. Use the AWS SDK **BOM** (`software.amazon.awssdk:bom:2.61.0`) to align all service client
   versions; do not pick mismatched individual SDK versions.
2. AWS SDK 2.x requires Java 8+; full support is declared for Java 8/11/17/21. Keep primary Java 21.
3. Spring Boot 4.2.0 supports Java 17-27; Spring Boot BOM and AWS SDK BOM both manage dependency
   versions — resolve conflicts with Gradle dependency constraints and test.
4. AWS SDK clients are region-specific: pick region explicitly per environment and do not hard-code
   credentials. Use the AWS credentials provider chain / workload identity in AWS; local tests use
   explicit synthetic/test credentials only through safe environment configuration.
5. Verify each service is available in the chosen region (Region availability differs; default
   candidate `us-east-1`, not approved yet).
6. Do not create AWS resources or call paid AWS APIs in COMP-01. Use local unit tests and static
   inspection; actual SDK smoke tests wait for later approval/credentials.
7. For DynamoDB, verify transactional write limits, conditional writes and Streams; for S3,
   presigned URL expiry and event notification; for SQS/SNS, visibility/retry/DLQ behaviour.
8. Keep an AWS SDK adapter boundary so domain code does not depend directly on SDK types; this
   supports PQC/crypto-agility review and testability.
9. HTTP client choice: SDK 2.x has sync and async clients; choose one consistent execution model
   and verify with Java 21/Spring Boot 4.2 in implementation Part 14.

## Verification plan (not yet run)

1. Pin Java 21 primary and Gradle 9.9.4 wrapper (currently blocked: Gradle 9.9.4 not installed).
2. In a local proof project only after approval, declare `software.amazon.awssdk:bom:2.61.0` and
   `software.amazon.awssdk:dynamodb`/`s3`/`sqs` with no cloud calls; run dependency resolution and
   compile a small adapter interface; save lockfile and build output.
3. Add tests with local fakes/mocks only for pure adapter mapping; do not claim integration proof.
4. When AWS account/credentials are approved later, run a real SDK call against a disposable lab
   with budget/teardown; record evidence.
5. Verify Spring Cloud AWS only if a later ADR proposes it; test with Spring Boot 4.2.0 and
   Spring Cloud AWS 4.3.x GA, not the milestone, before selection.

## Blockers

- Gradle 9.9.4 and Maven 3.10.3 not installed; OpenJDK distribution/Temurin install proof pending.
- Local Maven 3.9.10, Java 21.0.13.1 and 25.0.2 available; no SDK dependency/build proof.
- AWS CLI not found; no AWS account, region, credentials or budget approved.
- Spring Cloud AWS not selected; no Boot 4.2 GA compatibility proof for 4.3.x.
- Docker local stack older than candidates; no Compose proof.
- Terraform local 1.17.2 vs 1.17.3; OpenTofu missing; no provider proof.
- CDK/Maven local Node 24.7.0 vs 24.24.0; cdk missing; no synth/Maven proof.
- No application code, cloud call, deployment or test evidence was created in this family.
