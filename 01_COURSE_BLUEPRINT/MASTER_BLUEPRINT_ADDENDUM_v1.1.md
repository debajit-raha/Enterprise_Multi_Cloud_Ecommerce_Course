# Master Blueprint Addendum v1.1

**Course:** Enterprise Multi-Cloud E-commerce Engineering

**Date:** 14 December 2026

**Status:** Planning addendum; the original master blueprint is preserved unchanged.

## Why this addendum exists

A second legacy source archive, `productsservice.zip`, has now been supplied. This addendum corrects the previous source inventory and makes the instructional quality bar explicit. It does not replace or reduce the original 34-part / 734-planned-lecture-unit blueprint. It adds a verified source mapping and mandatory production rules for the instructor manuals and Udemy videos.

## 1. Updated source inventory

There are now four legacy project roots across the supplied inputs:

1. Java AWS CDK/Maven infrastructure project.
2. AuditService/Gradle.
3. InvoicesService/Gradle.
4. ProductsService/Gradle, newly supplied in `productsservice.zip`.

The original `Archive.zip` did not include ProductsService application code; the second upload now supplies it. The workspace preserves both original ZIPs unchanged and stores a clean ProductsService review snapshot, a complete file inventory and SHA-256 checksums.

## 2. ProductsService source facts

The uploaded service uses Spring Boot 3.2.0, Java 21, Gradle Wrapper 8.5, AWS SDK Java v2 BOM 2.21.15 and AWS X-Ray SDK 2.14.0. Its code has REST endpoints for list/by-code, get-by-ID, create, update and delete; DynamoDB Enhanced Async Client persistence; SNS event publishing; Log4j ThreadContext request metadata; and legacy X-Ray configuration.

Only one `@SpringBootTest` context-load test was found in the uploaded service. The source was statically inspected; the build was not run and no cloud deployment was attempted.

## 3. Important issues that the course must teach honestly

- The duplicate product-code check uses a DynamoDB Global Secondary Index pre-check and a later write. This is a race-prone check-then-write pattern, not a unique constraint. The course must demonstrate concurrent requests and design an atomic reservation/transaction approach.
- The list-all operation uses a DynamoDB scan and collects all results in memory. Teach query vs scan, pagination and continuation tokens.
- Database writes and SNS publishing are separate side effects. Teach the dual-write problem, transactional outbox, idempotency, retry and reconciliation.
- Hard-coded email addresses are embedded in event publishing/error flows. Replace with authenticated actor identity or synthetic fixtures.
- Price uses Java `float`. Teach decimal money representation, currency and rounding using a deliberately tested type/contract.
- Async AWS clients/publishers are joined from synchronous controller/repository flows. Explain blocking vs nonblocking and choose one consistent execution model.
- Completion exceptions are broadly mapped to not-found in the update path. Teach correct error taxonomy and root-cause handling.
- Request IDs and X-Ray trace context are thread-local/header based; async context propagation and cleanup need a robust design.
- Request-body validation and full automated testing are not demonstrated in the archive.
- The Dockerfile is a simple JDK-based single-stage layout; the target container needs hardened and reproducible packaging.

Exact source references and a fuller risk table are in `03_SOURCE_AUDIT/PRODUCTS_SERVICE_SOURCE_AUDIT.md`.

## 4. Build-tool decision

For this supplied codebase, use Gradle Wrapper with Groovy DSL for the three Spring Boot services because they already use Gradle. Retain Maven for the existing Java CDK project during the first modernization pass because it already uses Maven. Teach the differences clearly; do not claim one is universally superior. Pin wrappers, distribution checksums, dependency locks and verification metadata. Do not make a build-tool migration at the same time as a major Spring/AWS/X-Ray upgrade without a separate ADR and tests.

The candidate reference snapshot on 14 December 2026 is Java 25 LTS, Spring Boot 4.2.0, Gradle 9.9.4 and Maven 3.10.3, based on official release/compatibility pages. These are not yet proven compatible with all project libraries. The full build matrix must be executed before any version is marked verified.

## 5. Mandatory teaching method

Every lecture must be beginner-friendly and deeply practical:

1. Start with a short real-life story.
2. Map each story element to the actual technical component.
3. State where the analogy is not exact.
4. Define acronyms and jargon in very easy English.
5. Show exact website/download URL and installation details.
6. Show each relevant IntelliJ/console screen and click path.
7. Explain every command, flag, working directory and expected output.
8. Show complete code, not omitted fragments.
9. Identify every file added or changed, show exact before/after lines and explain why.
10. Run automated tests and show real reports.
11. Demonstrate one safe failure and recovery.
12. Explain security, cost, rollback and cleanup.
13. Include learner prediction checkpoints, an exercise and answer key.

Normal implementation sessions should aim for at least 70% practical demonstration and exercises. Do not remove engineering depth: use simple language to teach the real enterprise behavior.

## 6. Test coverage and CI/CD policy

Target 100% line and branch coverage for hand-written business/domain and security-critical decision logic, with any exception documented per file. Coverage is not a guarantee of defect-free software. Add unit, integration, contract, end-to-end, concurrency, security, performance, resilience and disaster-recovery tests. Use realistic, deterministic synthetic data and never production customer data in course downloads.

The CI/CD lessons must create real gates for build, static analysis, test, coverage, contract/schema, IaC validation, security scans, immutable artifact promotion, deployment smoke tests, rollback and operational verification. All results must be produced by the actual pipeline.

## 7. AI-agent synchronization

One orchestrator owns architecture, version manifest, course index and releases. Specialist agents own disjoint files. The workspace is the only source of truth. Every handoff records commit, exact files changed, diff, commands, actual evidence, unresolved issues and next owner. No agent may rely on hidden chat memory.

## 8. Updated immediate order

A. Full static audit of all four project roots.  
B. Human review and approval.  
C. Freeze architecture and shared API/event/data/security contracts.  
D. Verify and pin the complete compatibility matrix.  
E. Create the full lecture catalogue with stable IDs.  
F. Produce one fully recording-ready pilot lesson and obtain instructor approval for teaching style.  
G. Build one tested vertical slice: product creation -> persistence -> durable event -> Confluent -> AuditService -> dashboard.  
H. Expand every part into manuals, labs, tests, assignments and video scripts.  
I. Independent technical and teaching review.  
J. Record and release only with evidence.

## 9. Honest verification status

At this update: archive integrity was checked; source files were statically inspected; no application build/test/deployment was run. The version table is based on official documentation, not an end-to-end test. Confluent live dashboards, PQC provider implementations and cloud resources are planned curriculum work, not already deployed artifacts.
