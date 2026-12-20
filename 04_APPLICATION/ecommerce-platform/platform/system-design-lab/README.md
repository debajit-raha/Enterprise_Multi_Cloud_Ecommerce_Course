# System Design Lab — Reference 60

## Scope and decision boundary

Reference `60` is a local/offline system-design lab and static repository review
for public/private topology, edge/WAF rate limiting with `429` contracts, ECS
autoscaling policy safety, RDS connection-pool planning, DynamoDB capacity and
hot-partition awareness, Kafka/outbox lag assumptions, timeouts, bounded retries
with full jitter, circuit breaking, bulkheads/backpressure, graceful drain and
release rollback controls.

It runs after the reference `46` Terraform runtime foundations and before the
reference `56` release/deployment gate. Preserved boundaries:

- **Primary runtime:** ECS Fargate with `awsvpc` tasks in private subnets and
  `assign_public_ip = false`.
- **Secret manager:** Vault reference `43` only; this lab stores no secret values.
- **Discovery/config:** Consul remains non-secret only.
- **Operator access:** advanced access follows Boundary references `58`/`59`
  only; there is no public SSH/RDP/database/admin ingress.
- **Nomad:** comparison-only; not a runtime for this platform.
- **Packer:** builds EC2 AMIs only, never Fargate images; no build here.
- **Cloud actions:** every AWS/WAF/API Gateway/ECS/RDS/DynamoDB/Kafka/canary/
  teardown action is **NOT EXECUTED** and requires separate explicit approval.

This package is teaching evidence and static review only. It makes no claim of
AWS throughput, autoscaling timing, RDS/DynamoDB/Kafka runtime behavior,
production SLOs, capacity guarantees or zero cost.

## What runs locally versus what is approval-gated

| Area | Local/offline evidence in this package | Approval-gated cloud proof (NOT EXECUTED) |
|---|---|---|
| Public/private topology | Static Terraform checks over network, security groups, ingress, ECS runtime and edge modules | AWS ENI/subnet/route table/security-group inventory and external port scan |
| Rate limiting `429` | Real `127.0.0.1` loopback token-bucket HTTP lab checking `429`, JSON body and `Retry-After` | Deployed API Gateway/WAF stage and rate-rule burst with CloudWatch metrics |
| ECS autoscaling | Deterministic policy simulation for CPU target tracking plus ALB request step scaling, cooldowns and in-flight scale-in blocking | Live Application Auto Scaling activities, ECS desired count, CPU/ALB metrics and drain events |
| RDS PostgreSQL | Static private-RDS checks plus assumption-based Hikari pool budget arithmetic | Real `max_connections`, connection saturation, read replica, Multi-AZ/failover and restore evidence |
| DynamoDB | Static table/GSI/PITR/stream checks plus assumption-based capacity/GSI/hot-partition arithmetic | Real consumed capacity, throttle, hot-key/GSI load and on-demand/provisioned decision |
| Kafka/outbox | Static outbox configuration review and partition/consumer/optimistic drain arithmetic only | Real topic partitions, consumer-group lag, relay/DLQ/replay and scaling evidence |
| Timeouts/retries/circuit | Real loopback timeout, retry-with-full-jitter and open/half-open/closed circuit scenarios plus order-service source review | Approved fault injection against deployed services and metrics/traces |
| Bulkhead/backpressure | Real loopback bounded-concurrency/queue scenario with fast `503` shedding | Approved overload test showing bounded pools and recovery |
| Graceful drain | Real loopback drain scenario: readiness `503`, liveness `200`, new work `503`, in-flight `200` | ECS deployment/scale-in drain test with ALB deregistration delay and zero dropped requests |
| Canary/blue-green/rollback | Static ECS circuit-breaker/rollback checks and documented procedure only | Approved canary/blue-green deployment, failed-revision rollback and release-gate PASS |
| Cloud lifecycle/cost | None | Approval, budget, time-box, teardown, residual check and cost review |

## Lab components

| Path | Purpose |
|---|---|
| `config/topology-contract.json` | Machine-readable public/private, edge, ECS, RDS, DynamoDB and event-plane boundary contract |
| `config/resilience-policy.json` | Local loopback policy, repository baseline values and explicit `NOT EXECUTED` production actions |
| `config/load_scenarios.json` | Bounded local scenario inputs and deterministic autoscaling samples |
| `config/checklist.json` | 16 checklist items across 11 areas pairing local evidence with `NOT EXECUTED` cloud proof |
| `fixtures/capacity_review.json` | Explicit assumption inputs for RDS pool, DynamoDB capacity and Kafka lag review |
| `src/system_design_lab/primitives.py` | Thread-safe token bucket, full-jitter retry delay, three-state circuit breaker, bounded bulkhead and percentile helper |
| `src/system_design_lab/lab_server.py` | Loopback-only backend and resilience gateway HTTP servers bound to `127.0.0.1` ephemeral ports |
| `src/system_design_lab/scenarios.py` | Real loopback scenario harness for baseline, rate burst, retry, timeout, circuit, bulkhead, drain and autoscaling simulation |
| `src/system_design_lab/autoscaling.py` | Deterministic teaching simulation of ECS CPU target tracking and ALB request step scaling |
| `src/system_design_lab/capacity.py` | Explicit RDS, DynamoDB and Kafka planning calculators (not cloud measurements) |
| `src/system_design_lab/topology.py` | Offline Terraform text checks and order-service source-gap review |
| `scripts/run_local_lab.py` | Runs the eight local scenarios and emits structured temporary evidence |
| `scripts/validate_topology_and_resilience.py` | Runs 42 static/config/source-review checks and prints recorded gaps |
| `scripts/analyze_capacity.py` | Computes the assumption-based capacity review |
| `scripts/scan_project.py` | Package text scanner for secrets, state/DB/cache residue, task markers and suppressions |
| `scripts/run-local-validation.sh` | Eight-stage local validation runner; uses temporary evidence only |
| `scripts/verify_reference_60.py` | Verifies exact doc file sections, required disclosures, 10 diagrams, package hygiene and service-map invariants |
| `tests/test_system_design_lab.py` | 19 offline unit and real-loopback integration tests |

## Local validation (executed locally/offline)

Python `3.12.12` and Terraform `1.17.2` were used. No cloud credential or cloud
API was read or called.

| Command | What it proves | Scope limit |
|---|---|---|
| `bash scripts/run-local-validation.sh` | Full eight-stage local validation gate | Local/offline only |
| `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v` | 19 unit and real-loopback tests pass | Loopback primitives and simulator only |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/run_local_lab.py --output <temp>/evidence.json` | 8/8 scenarios pass with 31 measured assertions | `127.0.0.1` synthetic traffic only |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_topology_and_resilience.py` | 42/42 static checks pass; 6 honest gaps recorded | Static text review; no Terraform plan/apply |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/analyze_capacity.py` | Assumption arithmetic matches fixture expectations | Not an RDS/DynamoDB/Kafka benchmark |
| `PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_project.py` | Package scan is clean | Teaching guardrail, not a full secret scanner |

Recorded local loopback evidence from the executed run (timings vary per run):

| Scenario | Measured local result |
|---|---|
| `baseline` | 10 requests, all `200`, `rate_allowed=10`, `rate_rejected=0` |
| `rate_limit_burst` | 40 requests at concurrency 10: 10 x `200`, 30 x `429`, JSON body `{"error":"rate_limited","message":"Too many requests"}`, `Retry-After: 1` |
| `timeout_retry_recovery` | Backend failed attempts 1–2, third attempt returned `200`; gateway attempts `3`, circuit stayed `CLOSED` |
| `downstream_timeout_bounded` | Backend delayed 200 ms under 80 ms timeout and 3 attempts: `503` `upstream_timeout` in about 262 ms (below 1500 ms assertion bound), circuit `OPEN` |
| `circuit_open_and_recovery` | Three failures opened circuit with `503` `upstream_failed`; next two calls got `503` `circuit_open` with `attempts=0`; after 150 ms one probe returned `200`, circuit `CLOSED` |
| `bulkhead_saturation` | 8 concurrent calls with max 2 active + 2 queued: 4 x `200`, 4 x `503` `bulkhead_rejected`, `Retry-After: 1`, in about 133 ms |
| `graceful_drain` | 250 ms in-flight work completed `200`; during/after drain readiness `503`, liveness `200`, new work `503` `draining`; `work_rejected_drain=1`, `in_flight_work=0` |
| `autoscaling_policy_simulation` | Simulation only: 3 scale-out and 3 scale-in events, desired series `1→2→3→4→4→4→3→3→2→1→1→1`, 1 in-flight scale-in block, 1 cooldown block, final desired `1` |

Recorded static review result: 42/42 checks passed and six honest gaps were
recorded (see below). Recorded capacity arithmetic: RDS per-service budget `9`
versus configured Hikari `10` (warning), DynamoDB provisioned `358 RCU` /
`2286 WCU` with hot-partition risk from `2.00` average writes/key/s, and Kafka
`6/6` effective consumers with `20` batches / `40.0 s` optimistic drain for a
1000-event lag target. All capacity figures are assumption-based planning
values, **not** cloud benchmarks.

## Repository baseline and honest gaps

| Gap | Finding | Status |
|---|---|---|
| `GAP-CIDR` | `aws-dev` `alb_https_ingress_cidrs` defaults to `0.0.0.0/0` for the opt-in public ALB; approved CIDRs must be supplied if used. | Static review only; not cloud verified |
| `GAP-RETRY-JITTER` | `order-service` `InventoryPaymentClient` sleeps linear `retryBackoffMs * attempt` without jitter. | Source gap recorded; not modified/deployed |
| `GAP-BULKHEAD` | No bulkhead/concurrency-queue bound or application-level incoming rate limiter was found in the order saga client. | Source gap recorded; not modified/deployed |
| `GAP-CIRCUIT-HALFOPEN` | `SimpleCircuitBreaker` opens for `circuitOpenMs` then allows calls without an explicit half-open probe state. | Source gap recorded; not modified/deployed |
| `GAP-RDS-POOL` | Configured Hikari `maximum-pool-size=10` exceeds the calculated 9-connection per-service budget for 8 services on an assumed `max_connections=100`, 5 reserved admin connections and 20% safety margin. | Assumption-based planning warning; not RDS-measured |
| `GAP-RDS-HA` | `aws-dev` defaults `multi_az=false`, `backup_retention_period=1`, `deletion_protection=false`, `skip_final_snapshot=true`; no read replica module resource. | NOT EXECUTED cloud decision |

No product service or Terraform module was edited to hide these gaps. The
local lab demonstrates correct timeout, full-jitter retry, circuit half-open
probe, bulkhead, rate-limit `429` and drain patterns for future approved fixes.

## Approval-gated cloud lab procedure (NOT EXECUTED)

Every runtime/cloud step below requires explicit approval, disposable isolated
environment, budget/time-box/owner, approved CIDRs and teardown plan; see the
reference `60` document for the full step-by-step runbook and evidence table:

1. Confirm reference `46` runtime is applied/verified in an approved isolated
   environment and preserve Vault `43`, Boundary `58`/`59`, Consul, Packer and
   Nomad decision boundaries.
2. Inject bounded load through the approved edge path and capture API Gateway
   throttle, WAF `429` JSON/body, `Retry-After` semantics and backend health.
3. Drive ECS CPU/ALB metrics under load and record target-tracking/step policy
   activities, cooldowns, scale-in with in-flight requests and circuit-breaker
   rollback evidence.
4. Verify RDS private connectivity, actual `max_connections`, Hikari pool
   behavior, read-replica/failover/restore decision, DynamoDB consumed capacity,
   GSI/hot-partition behavior and Kafka partition/consumer/lag evidence only in
   the approved observability/runtime labs.
5. Exercise canary/blue-green promotion and failed-revision rollback, then run
   reference `56` release gate only with real evidence.
6. Tear down all temporary cloud resources, check residual resources and
   billing lag; zero cost is never claimed.

## Guardrails

- No cloud credentials, state files, plans, tfvars, backend files, caches,
  databases, logs, suppressions, placeholder markers or secret values are
  stored in this package.
- The scanner and verifier treat `NOT EXECUTED`, assumption-based arithmetic
  and static review results as first-class evidence limits.
- No feature parity, cross-cloud equivalence, production SLO, capacity
  guarantee, cost guarantee or exam pass guarantee is claimed.
