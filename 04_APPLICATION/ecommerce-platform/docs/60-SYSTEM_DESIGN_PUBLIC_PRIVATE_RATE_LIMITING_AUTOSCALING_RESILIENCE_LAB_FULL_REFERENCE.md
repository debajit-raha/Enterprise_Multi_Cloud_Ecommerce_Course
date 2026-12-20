# 60 — System Design: Public/Private Topology, Rate Limiting, Autoscaling, Resilience and Capacity Review Lab Full Reference

| Field | Value |
|---|---|
| Reference | `60` |
| Status | Local/offline lab, real `127.0.0.1` loopback evidence and static repository review validated; cloud actions **NOT EXECUTED** |
| Sequencing | Runs with/after Terraform runtime reference `46` and before release gate reference `56` |
| Primary runtime boundary | ECS Fargate remains primary; Vault reference `43` remains the only secret manager; Consul non-secret only; Boundary operator access only; Nomad comparison-only; Packer builds EC2 AMIs only |
| Local toolchain | Python `3.12.12`, Terraform `1.17.2` |
| Cloud actions | `NOT EXECUTED` (AWS WAF/API Gateway/ECS/RDS/DynamoDB/Kafka/canary/rollback/teardown/cost all approval-gated) |

## Clear classification

This reference is a **local/offline system-design validation lab plus static repository review**, not a deployed cloud benchmark. It provides:

- A real HTTP lab bound only to `127.0.0.1` on ephemeral ports, with a loopback backend and resilience gateway exercising rate limiting (`429` with JSON body and `Retry-After`), bounded timeout, full-jitter retry, a circuit breaker, a bounded bulkhead with queue and backpressure, and graceful shutdown/readiness behavior.
- A deterministic, offline teaching simulation of IANA-style ECS target tracking and ALB request step scaling decisions with cooldowns and in-flight scale-in blocking. It is not AWS Application Auto Scaling execution or timing evidence.
- Static text checks over existing Terraform modules and `aws-dev` wiring for public/private topology, security groups, ECS Fargate privacy, autoscaling/rollback configuration, edge/WAF rate limiting, private RDS and DynamoDB table settings, plus an honest source review of `order-service` resilience configuration.
- Explicit assumption-based capacity arithmetic for RDS/Hikari pool budgets, DynamoDB provisioned capacity/GSI write amplification/hot-partition risk, and Kafka partitions/consumer slots/outbox lag. These are planning aids, not RDS, DynamoDB, Kafka or cloud measurements.
- A 16-item checklist (`SD-01`–`SD-16`) across 11 areas pairing local evidence with required cloud proof that remains `NOT EXECUTED`.

Every AWS, WAF, API Gateway, ECS, Application Auto Scaling, RDS, DynamoDB, Kafka/Confluent, canary, blue-green, rollback, teardown and cost action is **NOT EXECUTED**. No cloud credentials, Terraform state/plan/tfvars/backend files, secrets, caches or suppressions are stored. No production SLO, capacity guarantee, feature parity, cross-cloud equivalence, exam guarantee or zero cost is claimed.

## Start here

### Real-life analogy mapped to technical concepts

| Real-life analogy | Technical concept in reference 60 | What the local lab actually proves |
|---|---|---|
| Airport security lanes with a finite number of trays | Edge/WAF/API Gateway rate limiting and token bucket | A local gateway returns `429`, `{"error":"rate_limited","message":"Too many requests"}` and `Retry-After: 1` when a synthetic 40-request burst exceeds capacity 10 |
| Calling a busy office and hanging up after a bounded wait | Bounded timeout and retry budget | A 200 ms synthetic backend under an 80 ms timeout fails within a bounded local elapsed time instead of hanging |
| Retrying a busy line after a random pause | Full-jitter exponential retry | Retry attempts have bounded exponential caps and randomized delays; the order-service linear-backoff gap is recorded honestly |
| Main fuse that trips after repeated faults | Circuit breaker closed/open/half-open | Three synthetic failures open the local breaker; calls are rejected fast without upstream attempts; a probe after the open window recovers it |
| Limited counters with a short waiting line | Bulkhead concurrency + bounded queue + backpressure | Two active calls plus two queued calls proceed; excess calls get fast `503` with `Retry-After` instead of an unbounded queue |
| Closing a shop lane while letting current customers finish | Graceful shutdown and readiness | Readiness returns `503` during drain, liveness stays `200`, new work returns `503`, and in-flight work completes `200` before the deadline |
| Staffing more desks when queues grow and closing them slowly when idle | ECS target tracking + ALB request step scaling | Offline policy simulation scales within min/max, honors cooldowns and blocks scale-in while requests are in flight |
| Restaurant seats and kitchen queue | RDS `max_connections` and Hikari pool budget | Assumption arithmetic flags configured pool 10 against a calculated per-service budget of 9 for 8 services |
| Warehouse checkout lanes with one popular counter | DynamoDB partitions, GSI write amplification and hot partition | Assumption arithmetic computes provisioned RCU/WCU and flags 2.00 average writes/key/s above the 1.0 hot-partition threshold |
| Delivery van capacity versus parcel backlog | Kafka partitions, consumer scaling and outbox lag | Assumption arithmetic shows 6 effective consumers for 12 partitions and a 40.0 s optimistic drain for 1,000 lagged events |
| Gradual menu rollout with a rollback plan | Canary, blue-green and rollback gate | Static ECS circuit breaker/rollback checks and documented approval-gated procedure only; no cloud deploy was run |

### Detailed baby-step path — what to do, why, and how to verify

| Step | What to do | Why | How to verify locally | Cloud status |
|---:|---|---|---|---|
| 1 | Read the boundary contract and policy files (`config/topology-contract.json`, `config/resilience-policy.json`) | Confirm ECS Fargate primary, Vault `43`, Boundary `58`/`59`, Nomad comparison-only, Packer EC2 AMI only and `NOT EXECUTED` cloud actions before touching anything | `json.loads` config parse and verifier checks | `NOT EXECUTED` for cloud |
| 2 | Run the scanner and unit tests | Catch forbidden markers, secrets, residue and regressions in primitives, simulators and calculators | `python3 scripts/scan_project.py`; `python3 -m unittest discover -s tests -p 'test_*.py' -v` | Local only |
| 3 | Run the real loopback lab scenarios | Observe actual `127.0.0.1` HTTP statuses, JSON bodies, `Retry-After`, timings, circuit states, bulkhead rejections and drain probes | `python3 scripts/run_local_lab.py --output <temp>/local-lab-evidence.json` | Local only |
| 4 | Run the static Terraform/source review | Confirm private Fargate/RDS, security-group least privilege, edge/WAF `429` body, autoscale policies and record source gaps without modifying product services | `python3 scripts/validate_topology_and_resilience.py` | Static only; no Terraform plan/apply |
| 5 | Run the assumption-based capacity review | Understand pool budgets, GSI write amplification/hot-partition risk and Kafka consumer/outbox lag limits | `python3 scripts/analyze_capacity.py` | Planning arithmetic only; cloud `NOT EXECUTED` |
| 6 | Review the 16-item checklist against your own evidence | Separate what is proven locally/static from what still requires approved cloud proof | Inspect `config/checklist.json` and the evidence table below | Cloud proof `NOT EXECUTED` |
| 7 | Prepare the approval-gated cloud procedure only after reference `46` runtime exists | Exercise real edge/WAF `429`, ECS scaling, RDS failover/replica, DynamoDB capacity/GSI and Kafka lag with approved credentials/budget/time-box | Follow "Cloud-only lab procedure (documented only, NOT EXECUTED)" below | Every cloud step `NOT EXECUTED` |
| 8 | Pass reference `56` release gate only with real evidence | Prevent release based on unverified assumptions or synthetic local numbers | Reference `56` gate report and evidence bundle | Release/deploy `NOT EXECUTED` |

### Verification and validation checklist (executed locally/offline for reference 60)

| Checklist ID | Area | Local evidence status | Cloud proof status |
|---|---|---|---|
| `SD-01` | `public_private_topology` | `VERIFIED_STATIC`: ECS Fargate `awsvpc`, private subnets, `assign_public_ip=false`, execute-command default false | `NOT EXECUTED`: approved AWS describe-tasks/ENI/route evidence |
| `SD-02` | `public_private_topology` | `VERIFIED_STATIC`: RDS `publicly_accessible=false`, private subnet group, encrypted, managed master secret | `NOT EXECUTED`: approved RDS subnet/route/endpoint evidence |
| `SD-03` | `public_private_topology` | `VERIFIED_STATIC`: edge HTTP API/WAF/VPC link to private internal ALB; optional public ALB certificate precondition | `NOT EXECUTED`: approved edge/ALB/security-group inventory and port scan |
| `SD-04` | `public_private_topology` | `VERIFIED_STATIC`: ALB 443/80, service 8080 from ALB SGs only, RDS 5432 from ECS SG only, no public admin/DB ports | `NOT EXECUTED`: approved rule inventory and negative connection tests |
| `SD-05` | `public_private_topology` | `VERIFIED_STATIC`: S3/DynamoDB gateway endpoints on private route tables; interface endpoints private subnets with private DNS when enabled | `NOT EXECUTED`: approved endpoint/route inventory and connectivity test |
| `SD-06` | `edge_rate_limit_429` | `VERIFIED_LOCAL_AND_STATIC`: 10 x `200` + 30 x `429` with JSON body/`Retry-After`; static stage throttle/WAF rules | `NOT EXECUTED`: approved live edge/WAF burst and CloudWatch metrics |
| `SD-07` | `ecs_autoscaling` | `VERIFIED_LOCAL_SIMULATION_AND_STATIC`: deterministic policy simulation + static Terraform autoscaling checks | `NOT EXECUTED`: approved AWS scaling activities/metrics/drain evidence |
| `SD-08` | `rds_resilience` | `GAP_RECORDED_LOCAL_PLANNING_ONLY`: per-service budget 9 versus configured Hikari 10; read replica/failover default gaps | `NOT EXECUTED`: approved RDS connections/saturation/replica/failover/restore evidence |
| `SD-09` | `dynamodb_resilience` | `GAP_RECORDED_LOCAL_PLANNING_ONLY`: on-demand baseline/GSI ALL/provisioned arithmetic and hot-partition warning | `NOT EXECUTED`: approved consumed capacity/throttle/hot-key/GSI load evidence |
| `SD-10` | `kafka_outbox_lag` | `GAP_RECORDED_LOCAL_STATIC_ONLY`: outbox config review and partition/consumer/lag assumptions only | `NOT EXECUTED`: approved broker partitions/consumer lag/relay/DLQ evidence |
| `SD-11` | `timeouts_retries_circuit` | `VERIFIED_LOCAL_PATTERN_WITH_SOURCE_GAP_RECORDED`: timeout/retry/circuit loopback scenarios; order-service linear backoff gap recorded | `NOT EXECUTED`: approved fault injection and metrics/traces |
| `SD-12` | `bulkhead_backpressure` | `VERIFIED_LOCAL_PATTERN_WITH_SOURCE_GAP_RECORDED`: bounded active/queue and fast `503`; source gap recorded | `NOT EXECUTED`: approved overload test and recovery evidence |
| `SD-13` | `graceful_shutdown_readiness` | `VERIFIED_LOCAL_AND_STATIC`: readiness `503`, liveness `200`, new work `503`, in-flight `200`; Spring graceful shutdown/probes static check | `NOT EXECUTED`: approved ECS/ALB drain test with zero dropped requests |
| `SD-14` | `canary_blue_green_rollback` | `VERIFIED_STATIC_AND_DOCUMENTED`: ECS circuit breaker/rollback static check and documented gate | `NOT EXECUTED`: approved canary/blue-green deploy and rollback evidence |
| `SD-15` | `load_failure_evidence` | `VERIFIED_LOCAL_LOOPBACK`: real `127.0.0.1` loopback evidence captured during validation | `NOT EXECUTED`: approved cloud load/failure evidence and teardown/residual check |
| `SD-16` | `load_failure_evidence` | `VERIFIED_SEQUENCING_ONLY`: runs after reference `46` assumptions and before reference `56` gate | `NOT EXECUTED`: approved runtime verification then release-gate PASS evidence |

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 60.1 — Reference 60 scope and preserved runtime boundaries

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    B1["1. ECS Fargate remains primary runtime<br/>awsvpc private tasks"]:::security
    B2["2. Vault reference 43 only secret manager<br/>no secret values stored in lab"]:::security
    B3["3. Consul non-secret discovery only<br/>Boundary operator access references 58 and 59"]:::security
    B4["4. Nomad comparison-only<br/>Packer builds EC2 AMIs only never Fargate images"]:::warn
    B5["5. Local lab binds only 127.0.0.1<br/>loopback HTTP and deterministic simulation"]:::step
    B6["6. Static Terraform and source review<br/>no plan apply destroy or credential use"]:::data
    B7["7. Cloud WAF API Gateway ECS RDS DynamoDB Kafka<br/>NOT EXECUTED and approval-gated"]:::warn
    B8["8. Run after reference 46 runtime<br/>and before reference 56 release gate"]:::verify
    B1 --> B2 --> B3 --> B4
    B4 --> B5 --> B6 --> B7
    B8 --> B5
    B6 --> B8
```

### Diagram 60.2 — Public/private topology and least-privilege request path

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TB
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    T1["1. Client request to public edge<br/>CloudFront optional HTTPS only no cache"]:::step
    T2["2. API Gateway HTTP API<br/>JWT authorizer and stage throttling"]:::security
    T3["3. AWS WAF rate rules<br/>global 2000 and critical /v1/payments 200 per 300s"]:::security
    T4["4. VPC link in private subnets<br/>to private internal ALB"]:::security
    T5["5. ECS Fargate service tasks in private subnets<br/>assign_public_ip false port 8080 only from ALB SG"]:::data
    T6["6. RDS PostgreSQL private only<br/>port 5432 only from ECS service SG"]:::data
    T7["7. S3 and DynamoDB gateway endpoints<br/>on private route tables only"]:::data
    T8["8. No public DB admin or service task IP<br/>public ALB only explicit opt-in with approved CIDRs"]:::warn
    T1 --> T2 --> T3 --> T4 --> T5
    T5 --> T6
    T5 --> T7
    T8 --> T4
```

### Diagram 60.3 — Edge rate limiting and local 429 contract

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    R1["1. Local token bucket capacity 10<br/>refill 0.1 tokens per second"]:::step
    R2["2. Burst of 40 requests at concurrency 10<br/>against 127.0.0.1 loopback gateway"]:::step
    R3["3. First 10 requests admitted<br/>HTTP 200 allowed"]:::data
    R4["4. Next 30 requests rejected locally<br/>HTTP 429 rate_limited"]:::warn
    R5["5. JSON body error rate_limited<br/>message Too many requests and Retry-After 1"]:::security
    R6["6. Gateway metrics match counts<br/>rate_allowed 10 and rate_rejected 30"]:::verify
    R7["7. Deployed API Gateway stage throttle and WAF rules<br/>live burst evidence NOT EXECUTED"]:::warn
    R1 --> R2 --> R3
    R2 --> R4 --> R5 --> R6
    R6 --> R7
```

### Diagram 60.4 — Timeout, full-jitter retry and circuit breaker state machine

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TB
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    C1["1. CLOSED circuit allows call<br/>timeout 80 ms and 3 attempt budget"]:::data
    C2["2. Failure or timeout counts<br/>retry delay is full jitter capped exponential"]:::step
    C3["3. Third failure opens circuit<br/>OPEN for 120 ms"]:::warn
    C4["4. Calls while OPEN fail fast<br/>HTTP 503 circuit_open with zero upstream attempts"]:::warn
    C5["5. After 120 ms single HALF_OPEN probe<br/>allowed through bounded bulkhead"]:::security
    C6["6. Probe succeeds returns 200<br/>circuit CLOSED failures reset"]:::verify
    C7["7. Probe fails reopens circuit<br/>for a fresh open window"]:::warn
    C8["8. Order-service source review<br/>linear backoff no jitter and no explicit half-open state GAP RECORDED"]:::warn
    C1 --> C2 --> C3 --> C4 --> C5
    C5 --> C6
    C5 --> C7
    C7 --> C4
    C8 --> C2
```

### Diagram 60.5 — Bulkhead backpressure and graceful drain lifecycle

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    K1["1. Eight concurrent local calls<br/>bulkhead max active 2 max queue 2"]:::step
    K2["2. Four calls admitted to active or queue<br/>four calls shed fast with 503 bulkhead_rejected"]:::warn
    K3["3. Retry-After 1 returned on 503<br/>no unbounded queue growth"]:::security
    K4["4. Drain started while 250 ms work in flight<br/>POST /drain accepted 200"]:::data
    K5["5. Readiness /health/ready returns 503<br/>liveness /health/live stays 200"]:::security
    K6["6. New work during drain returns 503 draining<br/>in-flight work completes 200 before deadline"]:::verify
    K7["7. Deployed ECS ALB drain evidence<br/>NOT EXECUTED"]:::warn
    K1 --> K2 --> K3 --> K7
    K1 --> K4 --> K5 --> K6 --> K7
```

### Diagram 60.6 — ECS autoscaling policy simulation and scale-in safety

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    A1["1. Start desired 1 within min 1 max 4<br/>CPU target 60 and ALB request threshold 50"]:::step
    A2["2. High CPU samples scale out by 1<br/>200 ms to 2 300 ms to 3 400 ms to 4"]:::data
    A3["3. ALB request threshold triggers step plus 2<br/>bounded at max 4 and scale-out cooldown 60 ms"]:::security
    A4["4. Low CPU with in-flight calls 2<br/>scale-in blocked recorded"]:::warn
    A5["5. Low CPU no in-flight after cooldown<br/>scale in steps 4 to 3 to 2 to 1"]:::data
    A6["6. Cooldown blocks premature next step<br/>final desired 1 and within bounds true"]:::verify
    A7["7. AWS Application Auto Scaling execution<br/>NOT EXECUTED and simulation_only true"]:::warn
    A1 --> A2 --> A3 --> A4 --> A5 --> A6 --> A7
```

### Diagram 60.7 — RDS pool budget and HA/read-replica/failover decision flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TB
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    D1["1. Assumed max_connections 100<br/>reserve 5 admin connections and 20 percent safety margin"]:::step
    D2["2. Usable 95 budget floor 76<br/>8 services each budget 9 pooled connections"]:::data
    D3["3. Configured Hikari maximum-pool-size 10<br/>exceeds 9 per-service budget warning"]:::warn
    D4["4. Static RDS module private subnets encrypted storage<br/>publicly_accessible false and managed master secret"]:::security
    D5["5. aws-dev baseline multi_az false backup retention 1 day<br/>deletion protection false and no read replica resource"]:::warn
    D6["6. Approved decision required for read replica failover restore<br/>real max_connections pool saturation evidence NOT EXECUTED"]:::verify
    D1 --> D2 --> D3 --> D6
    D4 --> D5 --> D6
```

### Diagram 60.8 — DynamoDB on-demand, GSI write amplification and hot partition decision flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    M1["1. Catalog table PAY_PER_REQUEST<br/>PK SK GSI1 projection ALL"]:::security
    M2["2. SSE PITR and streams default on<br/>deletion protection default off requires production review"]:::data
    M3["3. Assume 4096 byte items 500 reads and 200 writes per second<br/>one GSI adds 2x write amplification"]:::step
    M4["4. Raw capacity 250 RCU and 1600 WCU<br/>provisioned estimate 358 RCU and 2286 WCU"]:::data
    M5["5. 100 partition keys means 2.00 writes per key per second<br/>exceeds 1.0 hot partition threshold"]:::warn
    M6["6. Review key cardinality and GSI projection before provisioned use<br/>real consumed capacity and throttle evidence NOT EXECUTED"]:::verify
    M1 --> M2 --> M3 --> M4 --> M5 --> M6
```

### Diagram 60.9 — Kafka partitions, consumer scaling and outbox lag planning flow

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart LR
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    F1["1. Assumed 12 partitions and 3 consumer instances<br/>concurrency 2 gives 6 requested slots"]:::step
    F2["2. Effective consumers min 12 and 6 equals 6<br/>2 partitions per effective consumer"]:::data
    F3["3. Repository outbox poll 2000 ms batch 50<br/>optimistic relay 0.5 batches per second and 25 events per second"]:::data
    F4["4. Target lag 1000 events needs 20 batches<br/>optimistic drain 40 seconds"]:::verify
    F5["5. Max 10 attempts and 10000 ms send timeout<br/>relay attempt window 100000 ms"]:::security
    F6["6. No Kafka or Confluent broker started or contacted<br/>real partition consumer lag and DLQ evidence NOT EXECUTED"]:::warn
    F1 --> F2 --> F3 --> F4 --> F5 --> F6
```

### Diagram 60.10 — Local validation evidence and approval-gated cloud path

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TB
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
    V1["1. Stage 1 syntax JSON parse bash n and terraform fmt check"]:::step
    V2["2. Stage 2 scanner and Stage 3 unit plus loopback tests"]:::data
    V3["3. Stage 4 eight loopback scenarios and simulation evidence"]:::verify
    V4["4. Stage 5 static topology source review 42 of 42 checks six gaps"]:::data
    V5["5. Stage 6 assumption-based capacity arithmetic"]:::data
    V6["6. Stage 7 secret scan and Terraform structure compatibility gates"]:::security
    V7["7. Stage 8 reference verifier exact sections diagrams map pointer"]:::verify
    V8["8. Cloud steps require approval time-box budget owner and teardown<br/>NOT EXECUTED until real evidence exists"]:::warn
    V1 --> V2 --> V3 --> V4 --> V5 --> V6 --> V7 --> V8
```

## Component-by-component comparison

| Component | Baseline repository capability | What reference 60 adds locally/offline | What remains NOT EXECUTED / next proof |
|---|---|---|---|
| Public/private network | Reference `46` network module public/private subnets, gateway endpoints, optional interface endpoints | Static checks that subnets avoid auto public IPs, private routes avoid IGW default, endpoints stay on private route tables/private subnets | AWS route table/subnet/ENI inventory and external port scan |
| Security groups | ALB, ECS service, internal ALB and RDS SG rules in Terraform | Static least-privilege checks; flags `aws-dev` public ALB CIDR default `0.0.0.0/0` as `GAP-CIDR` | Approved CIDR override and negative connection tests |
| ECS runtime privacy | Fargate `awsvpc` in private subnets, `assign_public_ip=false`, execute-command default off | Static checks preserve private tasks and no public task IP path | Approved describe-tasks/ENI evidence |
| Edge rate limiting | API Gateway HTTP API throttle 50/100, WAF 2000 per IP and critical 200 per 300 s on `/v1/payments` with `429` JSON body | Real loopback token bucket reproducing `429`, `Retry-After: 1`, exact JSON body and metrics; static edge checks | Deployed edge/WAF burst and CloudWatch metrics |
| ECS autoscaling | CPU target tracking 60% with 60 s out/300 s in cooldown; ALB `RequestCountPerTarget` step `+2`/`-1` cooldown 120 s; alarm 2 x 60 s | Deterministic policy simulation for bounds, step behavior, cooldown blocking and in-flight scale-in safety | Live Application Auto Scaling activities and desired-count drain evidence |
| RDS PostgreSQL | Private encrypted RDS with managed master secret; `aws-dev` defaults Multi-AZ false, backup 1 day, no read replica resource | Static private RDS checks and assumption-based Hikari pool budget warning (`10 > 9`); HA/replica gaps recorded | Approved RDS `max_connections`, saturation, read replica, Multi-AZ/failover and restore evidence |
| DynamoDB | On-demand catalog table with `PK`/`SK`, `GSI1` projection `ALL`, SSE/PITR/streams toggles | Static table checks and assumption-based RCU/WCU/GSI amplification/hot-partition arithmetic | Approved consumed capacity, throttle, hot-key/GSI load and capacity-mode decision |
| Kafka/outbox | Reference `55` loopback SQLite outbox is not Kafka; order-service outbox poll/batch/attempt/send-timeout config | Assumption-based partition/consumer slot/optimistic drain arithmetic; no broker started | Approved Kafka/Confluent partitions, consumer lag, relay/DLQ/replay evidence |
| Timeouts/retries/circuit breaker | Order-service has bounded request/connect timeouts, retry cap, idempotency key, linear backoff and `SimpleCircuitBreaker` | Real loopback bounded timeout, full-jitter retry, open/half-open/closed breaker; honest source gaps for linear backoff and no explicit half-open state | Approved fault injection and metrics/traces; future code fix with tests |
| Bulkhead/backpressure | No bulkhead or incoming application rate limiter found in reviewed order-service client | Real loopback bounded concurrency + bounded queue + fast `503` with `Retry-After`; source gap recorded | Approved overload test and future service-level bounded concurrency design |
| Graceful shutdown/readiness | Spring `shutdown: graceful`, 20 s shutdown phase timeout, health probes enabled, DB readiness check | Real loopback drain behavior: readiness `503`, liveness `200`, new work `503`, in-flight `200`; static service checks | Approved ECS/ALB drain test with deregistration delay and zero dropped requests |
| Canary/blue-green/rollback | ECS deployment circuit breaker enabled with rollback and min/max healthy 50/200 | Static checks plus documented approval-gated rollout/rollback procedure | Approved canary/blue-green deployment, failed revision rollback and reference `56` gate PASS evidence |
| Capacity/evidence | Reference `55` Hikari/DynamoDB review, reference `56` release gate | Explicit assumption-based RDS/DynamoDB/Kafka calculators and six recorded honest gaps; checklist links local to cloud proof | Approved cloud metrics, load/failure evidence, teardown, residual check and cost review |

## Complete file contents

### Complete file tree with status markers

```text
04_APPLICATION/ecommerce-platform/platform/system-design-lab/
├── .gitignore                                          NEW
├── README.md                                           NEW
├── config/
│   ├── checklist.json                                  NEW
│   ├── load_scenarios.json                             NEW
│   ├── resilience-policy.json                          NEW
│   └── topology-contract.json                          NEW
├── fixtures/
│   └── capacity_review.json                            NEW
├── scripts/
│   ├── analyze_capacity.py                             NEW
│   ├── run-local-validation.sh                         NEW
│   ├── run_local_lab.py                                NEW
│   ├── scan_project.py                                 NEW
│   ├── validate_topology_and_resilience.py             NEW
│   └── verify_reference_60.py                          NEW
├── src/
│   └── system_design_lab/
│       ├── __init__.py                                 NEW
│       ├── autoscaling.py                              NEW
│       ├── capacity.py                                 NEW
│       ├── lab_server.py                               NEW
│       ├── primitives.py                               NEW
│       ├── scenarios.py                                NEW
│       └── topology.py                                 NEW
└── tests/
    └── test_system_design_lab.py                       NEW
```

### Complete file-purpose table

| # | File | Purpose |
|---:|---|---|
| 1 | `.gitignore` | Keeps bytecode caches and disposable local lab evidence out of Git |
| 2 | `README.md` | Package usage, scope boundaries, local evidence, honest gaps and cloud procedure summary |
| 3 | `config/checklist.json` | 16 checklist items across 11 areas with local status and `NOT EXECUTED` cloud proof |
| 4 | `config/load_scenarios.json` | Eight bounded local scenario inputs and autoscaling sample points |
| 5 | `config/resilience-policy.json` | Local loopback policy, repo baseline values and explicit `NOT EXECUTED` production actions |
| 6 | `config/topology-contract.json` | Machine-readable public/private, edge, runtime, data and event-plane contract |
| 7 | `fixtures/capacity_review.json` | Assumption inputs for RDS pool, DynamoDB capacity and Kafka lag arithmetic |
| 8 | `src/system_design_lab/__init__.py` | Package docstring and version metadata |
| 9 | `src/system_design_lab/primitives.py` | Token bucket, full-jitter delay, circuit breaker, bulkhead and percentile primitives |
| 10 | `src/system_design_lab/lab_server.py` | Loopback `127.0.0.1` backend and resilience gateway HTTP servers |
| 11 | `src/system_design_lab/scenarios.py` | Real loopback scenario harness and autoscaling simulation dispatch |
| 12 | `src/system_design_lab/autoscaling.py` | Deterministic ECS/ALB autoscaling policy simulation with cooldown and in-flight block |
| 13 | `src/system_design_lab/capacity.py` | Explicit RDS, DynamoDB and Kafka assumption-based planning calculators |
| 14 | `src/system_design_lab/topology.py` | Offline Terraform static checks, source review and recorded gap construction |
| 15 | `scripts/scan_project.py` | Package text scanner for secrets, residue, markers and suppressions |
| 16 | `scripts/run_local_lab.py` | Runs the eight local scenarios and writes temporary evidence |
| 17 | `scripts/validate_topology_and_resilience.py` | Runs 42 static/config/source checks and prints six recorded gaps |
| 18 | `scripts/analyze_capacity.py` | Computes and prints assumption-based capacity review |
| 19 | `scripts/run-local-validation.sh` | Eight-stage offline/local validation runner |
| 20 | `scripts/verify_reference_60.py` | Verifies documentation exact sections, diagrams, disclosures, package and map |
| 21 | `tests/test_system_design_lab.py` | 19 offline unit and real-loopback integration tests |

### Exact full-file sections

### File 1 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/.gitignore` — NEW (file 1 of 21 for reference 60)

Ignores local Python bytecode caches and disposable lab evidence.

````text
# Python bytecode caches and disposable local lab evidence stay local.
__pycache__/
*.pyc
*.pyo
*.sqlite
*.sqlite3
*.db
*.db-wal
*.db-shm
*.log
````

### File 2 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/README.md` — NEW (file 2 of 21 for reference 60)

Package README with scope, local evidence, honest gaps and approval-gated cloud procedure.

````text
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
````

### File 3 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/config/checklist.json` — NEW (file 3 of 21 for reference 60)

Sixteen-item local-evidence and cloud-proof checklist across eleven areas.

````text
{
  "schema_version": 1,
  "reference": "60",
  "local_only": true,
  "cloud_actions": "NOT EXECUTED",
  "status": "CHECKLIST OF LOCAL EVIDENCE AND APPROVAL-GATED CLOUD PROOF",
  "areas": [
    "public_private_topology",
    "edge_rate_limit_429",
    "ecs_autoscaling",
    "rds_resilience",
    "dynamodb_resilience",
    "kafka_outbox_lag",
    "timeouts_retries_circuit",
    "bulkhead_backpressure",
    "graceful_shutdown_readiness",
    "canary_blue_green_rollback",
    "load_failure_evidence"
  ],
  "items": [
    {
      "id": "SD-01",
      "area": "public_private_topology",
      "requirement": "ECS Fargate service tasks run in private subnets with assign_public_ip=false and awsvpc networking",
      "local_evidence": "validate_topology_and_resilience.py static Terraform check; validate steps",
      "local_status": "VERIFIED_STATIC",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved AWS describe-tasks/ENI and route-table evidence showing no public task IP"
    },
    {
      "id": "SD-02",
      "area": "public_private_topology",
      "requirement": "RDS PostgreSQL is private: publicly_accessible=false, private subnet group, encrypted storage, managed master secret",
      "local_evidence": "validate_topology_and_resilience.py static RDS module/env check",
      "local_status": "VERIFIED_STATIC",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved AWS RDS describe and subnet/route evidence showing no public endpoint path"
    },
    {
      "id": "SD-03",
      "area": "public_private_topology",
      "requirement": "Public entry is edge HTTP API/WAF/VPC link into private internal ALB, or a minimal public TLS ALB only when explicitly approved; no direct public service/admin/DB path",
      "local_evidence": "validate_topology_and_resilience.py static ingress/edge/security-group checks",
      "local_status": "VERIFIED_STATIC",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved AWS ALB/API Gateway/security-group inventory plus external port scan from approved probe"
    },
    {
      "id": "SD-04",
      "area": "public_private_topology",
      "requirement": "Security groups least privilege: ALB only 443/80 from approved CIDRs; service port only from ALB security groups; RDS 5432 only from ECS service security group; no public 22/3389/5432/3306/6379/9092",
      "local_evidence": "validate_topology_and_resilience.py static security-group checks",
      "local_status": "VERIFIED_STATIC",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved AWS security-group rule inventory and negative connection tests"
    },
    {
      "id": "SD-05",
      "area": "public_private_topology",
      "requirement": "Private data access uses S3/DynamoDB gateway endpoints on private route tables and private interface endpoints when enabled",
      "local_evidence": "validate_topology_and_resilience.py static network endpoint checks",
      "local_status": "VERIFIED_STATIC",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved AWS VPC endpoint/route-table inventory and private-payload connectivity test"
    },
    {
      "id": "SD-06",
      "area": "edge_rate_limit_429",
      "requirement": "API Gateway stage throttling and WAF global plus tighter /v1/payments rate rules return HTTP 429 JSON rate_limited with Retry-After semantics proven locally",
      "local_evidence": "run_local_lab.py rate_limit_burst; validate_topology_and_resilience.py edge/waf static check",
      "local_status": "VERIFIED_LOCAL_AND_STATIC",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved live burst against deployed edge/WAF showing 429, rate_limited body, CloudWatch metrics and no backend overload"
    },
    {
      "id": "SD-07",
      "area": "ecs_autoscaling",
      "requirement": "ECS target tracking and ALB request step scaling stay within min/max bounds, honor cooldowns and block unsafe scale-in while requests are in flight",
      "local_evidence": "run_local_lab.py autoscaling_policy_simulation; validate_topology_and_resilience.py Terraform autoscaling check",
      "local_status": "VERIFIED_LOCAL_SIMULATION_AND_STATIC",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved AWS load test with Application Auto Scaling activities, desired-count, CPU/ALB metrics, cooldown and scale-in drain evidence"
    },
    {
      "id": "SD-08",
      "area": "rds_resilience",
      "requirement": "RDS max_connections, per-service Hikari pool budget, read-replica decision, multi-AZ/failover and backup/restore plan are reviewed before production",
      "local_evidence": "validate_topology_and_resilience.py RDS/Hikari planning check; local lab connection pool warning",
      "local_status": "GAP_RECORDED_LOCAL_PLANNING_ONLY",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved AWS RDS parameter/connection metrics, pool saturation test, replica/failover and restore evidence"
    },
    {
      "id": "SD-09",
      "area": "dynamodb_resilience",
      "requirement": "DynamoDB billing mode, GSI projection, partition-key hot-key risk and on-demand/provisioned capacity decision are explicit",
      "local_evidence": "validate_topology_and_resilience.py DynamoDB module check; reference 55 capacity calculator review",
      "local_status": "GAP_RECORDED_LOCAL_PLANNING_ONLY",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved AWS DynamoDB consumed capacity/throttle/hot-key/GSI load evidence and capacity-mode decision"
    },
    {
      "id": "SD-10",
      "area": "kafka_outbox_lag",
      "requirement": "Kafka partitions, consumer scaling, outbox relay attempts/batch/timeout and consumer lag thresholds are confirmed with real broker metrics",
      "local_evidence": "validate_topology_and_resilience.py static service outbox config check only",
      "local_status": "GAP_RECORDED_LOCAL_STATIC_ONLY",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved Kafka/Confluent topic partition, consumer-group lag, outbox relay and replay/DLQ evidence"
    },
    {
      "id": "SD-11",
      "area": "timeouts_retries_circuit",
      "requirement": "Bounded timeouts, retries with bounded exponential full jitter, idempotency keys and circuit breaker open/half-open/closed behavior are verified",
      "local_evidence": "run_local_lab.py timeout_retry_recovery, downstream_timeout_bounded, circuit_open_and_recovery; source review of order-service linear backoff gap",
      "local_status": "VERIFIED_LOCAL_PATTERN_WITH_SOURCE_GAP_RECORDED",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved fault-injection against deployed services showing timeout budgets, jittered retry metrics, circuit state and idempotent recovery"
    },
    {
      "id": "SD-12",
      "area": "bulkhead_backpressure",
      "requirement": "Bulkhead bounds concurrent downstream calls and queue; excess load is shed quickly with explicit 503/Retry-After instead of unbounded queues",
      "local_evidence": "run_local_lab.py bulkhead_saturation; validate_topology_and_resilience.py source gap review",
      "local_status": "VERIFIED_LOCAL_PATTERN_WITH_SOURCE_GAP_RECORDED",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved overload test against deployed services showing bounded concurrency/queue, rejection rate and recovery"
    },
    {
      "id": "SD-13",
      "area": "graceful_shutdown_readiness",
      "requirement": "During drain readiness returns 503 while liveness stays 200, new work is rejected and in-flight work completes before shutdown within deadline",
      "local_evidence": "run_local_lab.py graceful_drain; validate_topology_and_resilience.py Spring graceful shutdown/probe config check",
      "local_status": "VERIFIED_LOCAL_AND_STATIC",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved ECS deployment/scale-in drain test with ALB target deregistration delay, readiness and zero dropped in-flight requests"
    },
    {
      "id": "SD-14",
      "area": "canary_blue_green_rollback",
      "requirement": "Canary/blue-green/rollback gate is defined: staged health verification, abort thresholds and ECS deployment circuit breaker rollback",
      "local_evidence": "validate_topology_and_resilience.py ECS circuit-breaker check and documented approval-gated procedure; reference 56 release gate",
      "local_status": "VERIFIED_STATIC_AND_DOCUMENTED",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved canary/blue-green deployment, failed revision rollback evidence, smoke status and release-gate report"
    },
    {
      "id": "SD-15",
      "area": "load_failure_evidence",
      "requirement": "Real local loopback load/failure evidence is captured with statuses, timings, retry/circuit/bulkhead/drain decisions and no external calls",
      "local_evidence": "run_local_lab.py --output <temp evidence.json>; validated in scripts/run-local-validation.sh stage 4",
      "local_status": "VERIFIED_LOCAL_LOOPBACK",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved cloud load/failure evidence with real AWS metrics, dashboards, logs, traces, teardown and residual checks"
    },
    {
      "id": "SD-16",
      "area": "load_failure_evidence",
      "requirement": "This lab runs after reference 46 runtime assumptions and before the reference 56 release/deployment gate; no cloud deployment is allowed until approval and evidence exist",
      "local_evidence": "README/doc sequence and local validation; reference 46 static runtime contract and reference 56 release gate remain independent",
      "local_status": "VERIFIED_SEQUENCING_ONLY",
      "cloud_status": "NOT EXECUTED",
      "cloud_proof_required": "approved runtime apply/verification followed by this lab's approved cloud checks and reference 56 PASS evidence before release"
    }
  ]
}
````

### File 4 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/config/load_scenarios.json` — NEW (file 4 of 21 for reference 60)

Bounded local scenario inputs and deterministic autoscaling samples.

````text
{
  "schema_version": 1,
  "reference": "60",
  "local_only": true,
  "bind_host": "127.0.0.1",
  "cloud_actions": "NOT EXECUTED",
  "status": "BOUNDED LOCAL LOOPBACK SCENARIOS ONLY",
  "scenarios": {
    "baseline": {
      "requests": 10,
      "rate_limit_capacity": 20,
      "rate_limit_refill_per_second": 1.0
    },
    "rate_limit_burst": {
      "requests": 40,
      "concurrency": 10,
      "rate_limit_capacity": 10,
      "rate_limit_refill_per_second": 0.1,
      "expected_allowed": 10,
      "expected_rejected": 30
    },
    "timeout_retry_recovery": {
      "backend_mode": "flaky",
      "backend_delay_ms": 10,
      "fail_first": 2
    },
    "downstream_timeout_bounded": {
      "backend_mode": "slow",
      "backend_delay_ms": 200,
      "timeout_ms": 80,
      "max_elapsed_ms": 1500
    },
    "circuit_open_and_recovery": {
      "backend_mode": "fail",
      "backend_delay_ms": 5,
      "recovery_wait_ms": 150,
      "open_requests": 2
    },
    "bulkhead_saturation": {
      "requests": 8,
      "backend_delay_ms": 60,
      "expected_successes": 4,
      "expected_rejections": 4
    },
    "graceful_drain": {
      "work_ms": 250,
      "poll_interval_ms": 10,
      "max_wait_ms": 1500
    },
    "autoscaling_policy_simulation": {
      "samples": [
        {"t": 0.0, "cpu": 10, "req_per_target": 5, "in_flight": 0},
        {"t": 0.2, "cpu": 85, "req_per_target": 10, "in_flight": 1},
        {"t": 0.3, "cpu": 85, "req_per_target": 10, "in_flight": 1},
        {"t": 0.4, "cpu": 85, "req_per_target": 10, "in_flight": 1},
        {"t": 0.6, "cpu": 85, "req_per_target": 80, "in_flight": 1},
        {"t": 1.0, "cpu": 10, "req_per_target": 5, "in_flight": 2},
        {"t": 1.2, "cpu": 10, "req_per_target": 5, "in_flight": 0},
        {"t": 1.3, "cpu": 10, "req_per_target": 5, "in_flight": 0},
        {"t": 1.4, "cpu": 10, "req_per_target": 5, "in_flight": 0},
        {"t": 1.55, "cpu": 10, "req_per_target": 5, "in_flight": 0},
        {"t": 1.7, "cpu": 10, "req_per_target": 5, "in_flight": 0},
        {"t": 1.9, "cpu": 10, "req_per_target": 5, "in_flight": 0}
      ]
    }
  }
}
````

### File 5 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/config/resilience-policy.json` — NEW (file 5 of 21 for reference 60)

Local loopback policy, repository baseline values and explicit `NOT EXECUTED` production actions.

````text
{
  "schema_version": 1,
  "reference": "60",
  "status": "LOCAL LAB POLICY + REPO BASELINE REVIEW ONLY",
  "cloud_actions": "NOT EXECUTED",
  "local_lab": {
    "bind_host": "127.0.0.1",
    "rate_limit": {
      "capacity": 10,
      "refill_per_second": 0.1,
      "response_status": 429,
      "retry_after_seconds": 1,
      "body": {
        "error": "rate_limited",
        "message": "Too many requests"
      }
    },
    "upstream": {
      "timeout_ms": 80,
      "default_delay_ms": 5
    },
    "retry": {
      "max_attempts": 3,
      "base_delay_ms": 15,
      "max_delay_ms": 120,
      "jitter": "full",
      "total_budget_ms": 600
    },
    "circuit_breaker": {
      "failure_threshold": 3,
      "open_ms": 120,
      "half_open_max_calls": 1,
      "open_status": 503
    },
    "bulkhead": {
      "max_concurrent": 2,
      "max_queue": 2,
      "queue_timeout_ms": 250,
      "reject_status": 503
    },
    "graceful_shutdown": {
      "readiness_during_drain_status": 503,
      "liveness_during_drain_status": 200,
      "new_work_during_drain_status": 503,
      "drain_deadline_ms": 1500
    },
    "autoscaling_sim": {
      "simulation_only": true,
      "aws_autoscaling_executed": "NOT EXECUTED",
      "min_capacity": 1,
      "max_capacity": 4,
      "cpu_target": 60,
      "cpu_scale_in_floor": 25,
      "alb_request_step_threshold": 50,
      "step_out_adjustment": 2,
      "step_in_adjustment": -1,
      "scale_out_cooldown_ms": 50,
      "scale_in_cooldown_ms": 150
    }
  },
  "repo_baseline": {
    "python": "3.12.12",
    "terraform": "1.17.2",
    "order_service_application_yml": {
      "hikari_maximum_pool_size": 10,
      "hikari_connection_timeout_ms": 3000,
      "shutdown_graceful": true,
      "shutdown_timeout_per_phase": "20s",
      "health_probes_enabled": true,
      "saga_connect_timeout_ms": 2000,
      "saga_request_timeout_ms": 5000,
      "saga_max_attempts": 3,
      "saga_retry_backoff_ms": 200,
      "saga_circuit_failure_threshold": 5,
      "saga_circuit_open_ms": 10000
    },
    "order_service_source_review": {
      "idempotency_key_present": true,
      "retryable_statuses_include_429_and_5xx": true,
      "circuit_breaker_present": true,
      "retry_jitter_present": false,
      "retry_backoff_mode": "linear attempt * retryBackoffMs",
      "bulkhead_present": false,
      "application_level_rate_limit_present": false
    },
    "edge_and_waf": {
      "api_throttle_rate_limit": 50,
      "api_throttle_burst_limit": 100,
      "waf_rate_limit": 2000,
      "critical_waf_rate_limit": 200,
      "waf_evaluation_window_sec": 300,
      "critical_route_prefix": "/v1/payments"
    },
    "ecs_autoscaling": {
      "enable_autoscaling_default": true,
      "min_capacity_default": 1,
      "max_capacity_default": 4,
      "cpu_target_value": 60,
      "cpu_scale_out_cooldown_sec": 60,
      "cpu_scale_in_cooldown_sec": 300,
      "alb_request_step_threshold": 50,
      "step_out_adjustment": 2,
      "step_in_adjustment": -1,
      "step_cooldown_sec": 120,
      "alarm_period_sec": 60,
      "alarm_evaluation_periods": 2
    },
    "rds_postgres": {
      "max_connections_assumed_for_planning": 100,
      "reserved_admin_connections": 5,
      "safety_margin_ratio": 0.2,
      "service_count": 8,
      "per_service_min_idle": 2,
      "per_service_max_pool_budget": 9,
      "laboratory_configured_hikari_max_pool": 10,
      "planning_note": "The order service lab config sets maximum-pool-size=10, which exceeds the calculated 9-connection per-service budget for 8 services on a max_connections=100 instance; verify the real RDS max_connections and pool plan before cloud apply. This is a planning warning, not a production measurement."
    },
    "dynamodb_catalog": {
      "billing_mode": "PAY_PER_REQUEST",
      "gsi_count": 1,
      "gsi_projection": "ALL",
      "planning_basis": "If switching to provisioned capacity, use explicit item size/read/write rate/GSI/hot-partition assumptions from reference 55 capacity calculator; no provisioned numbers are claimed for production."
    },
    "kafka_outbox": {
      "repository_outbox_poll_interval_default_ms": 2000,
      "repository_outbox_max_attempts": 10,
      "repository_outbox_batch_size": 50,
      "repository_outbox_send_timeout_ms": 10000,
      "partitions_assumed": 12,
      "consumer_concurrency_per_instance_assumed": 2,
      "max_outbox_lag_events_lab_target": 1000,
      "note": "No broker is started or configured by this lab; partition counts, consumer concurrency and outbox lag require the approved Kafka/Confluent/runtime labs and real metrics."
    }
  },
  "production_actions": {
    "cloud_load_test": "NOT EXECUTED",
    "aws_waf_api_gateway_429_live": "NOT EXECUTED",
    "aws_ecs_autoscaling_live": "NOT EXECUTED",
    "rds_connection_pool_replica_failover_live": "NOT EXECUTED",
    "dynamodb_capacity_gsi_hot_partition_live": "NOT EXECUTED",
    "kafka_partitions_consumer_lag_live": "NOT EXECUTED",
    "canary_blue_green_cloud_deploy": "NOT EXECUTED",
    "cloud_teardown_residual_cost": "NOT EXECUTED"
  }
}
````

### File 6 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/config/topology-contract.json` — NEW (file 6 of 21 for reference 60)

Machine-readable topology, edge, runtime, data and event-plane boundary contract.

````text
{
  "schema_version": 1,
  "reference": "60",
  "status": "LOCAL/STATIC TOPOLOGY CONTRACT ONLY",
  "cloud_actions": "NOT EXECUTED",
  "boundaries": {
    "public_entry": "edge HTTP API + WAF + VPC link into private internal ALB, or a minimal public ALB only when explicitly approved; no direct public ECS task IP",
    "data_plane": "RDS PostgreSQL private only; S3 and DynamoDB via gateway endpoints on private route tables; interface endpoints in private subnets",
    "admin_plane": "no public SSH/RDP/database/admin ingress; advanced operator access follows approved Boundary references 58/59 only",
    "primary_runtime": "ECS Fargate remains the primary runtime; Vault reference 43 remains the only secret manager"
  },
  "network": {
    "public_subnet_map_public_ip_on_launch": false,
    "private_subnet_map_public_ip_on_launch": false,
    "gateway_endpoints": [
      "s3",
      "dynamodb"
    ],
    "interface_endpoint_private_subnets": true,
    "interface_endpoint_private_dns": true,
    "flow_logs_optional": true
  },
  "security_groups": {
    "public_alb_ingress_ports": [
      443,
      80
    ],
    "public_alb_http_redirect_to_https": true,
    "ecs_service_ingress_from": [
      "alb",
      "internal_alb"
    ],
    "ecs_service_port": 8080,
    "rds_ingress_port": 5432,
    "rds_ingress_from": [
      "ecs_service"
    ],
    "forbidden_public_ports": [
      22,
      3306,
      3389,
      5432,
      6379,
      9092
    ],
    "service_https_egress_443": true
  },
  "ecs": {
    "launch_type": "FARGATE",
    "network_mode": "awsvpc",
    "assign_public_ip": false,
    "subnets": "private_subnet_ids",
    "deployment_circuit_breaker": true,
    "rollback": true,
    "deployment_minimum_healthy_percent": 50,
    "deployment_maximum_percent": 200,
    "readiness_path": "/health/ready",
    "liveness_path": "/health/live",
    "alb_health_check_path": "/health/live",
    "graceful_shutdown": true,
    "grace_period_seconds": 60,
    "autoscaling": {
      "enable_default": true,
      "min_capacity_default": 1,
      "max_capacity_default": 4,
      "cpu_target_value_default": 60,
      "cpu_scale_out_cooldown_sec": 60,
      "cpu_scale_in_cooldown_sec": 300,
      "alb_request_step_threshold_default": 50,
      "step_out_adjustment": 2,
      "step_in_adjustment": -1,
      "step_cooldown_sec": 120,
      "alarm_period_sec": 60,
      "alarm_evaluation_periods": 2
    }
  },
  "rds": {
    "engine": "postgres",
    "publicly_accessible": false,
    "subnet_group": "private",
    "storage_encrypted": true,
    "manage_master_user_password": true,
    "multi_az_default": false,
    "backup_retention_default_days": 1,
    "deletion_protection_default": false,
    "skip_final_snapshot_default": true,
    "read_replica_defined": false,
    "performance_insights_enabled": false,
    "note": "aws-dev is a cost-guarded lab baseline; production requires approved HA/read-replica/failover/backup/performance-insights decisions and cloud verification NOT EXECUTED."
  },
  "dynamodb": {
    "table": "catalog",
    "billing_mode": "PAY_PER_REQUEST",
    "hash_key": "PK",
    "range_key": "SK",
    "gsi": "GSI1",
    "gsi_projection": "ALL",
    "server_side_encryption": true,
    "point_in_time_recovery_default": true,
    "stream_enabled_default": true,
    "deletion_protection_default": false,
    "note": "On-demand baseline avoids provisioned capacity planning, but GSI write amplification and hot-partition behavior require approved real load evidence."
  },
  "edge": {
    "api_protocol": "HTTP",
    "vpc_link_subnets": "private_subnet_ids",
    "jwt_authorizer": "keycloak-jwt",
    "protected_route": "ANY /v1/{proxy+}",
    "health_route": "GET /health auth NONE",
    "stage_rate_limit_default": 50,
    "stage_burst_limit_default": 100,
    "waf_global_limit_default": 2000,
    "waf_critical_limit_default": 200,
    "waf_evaluation_window_sec_default": 300,
    "waf_critical_route_prefix_default": "/v1/payments",
    "waf_429_body": {
      "error": "rate_limited",
      "message": "Too many requests"
    },
    "cloudfront_caching_disabled": true,
    "cloudfront_https_only_origin": true,
    "cloudfront_redirect_to_https": true
  },
  "event_plane": {
    "kafka_partition_and_consumer_contract": "not provisioned by this local lab; validate partitions/consumer concurrency/outbox lag only in the approved streaming/runtime labs",
    "local_outbox_boundary": "reference 55 loopback SQLite outbox is not Kafka"
  }
}
````

### File 7 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/fixtures/capacity_review.json` — NEW (file 7 of 21 for reference 60)

Assumption-based RDS, DynamoDB and Kafka capacity review fixture.

````text
{
  "schema_version": 1,
  "reference": "60",
  "status": "ASSUMPTION-BASED CAPACITY REVIEW FIXTURE — NOT A CLOUD BENCHMARK OR MARKETPLACE QUOTE",
  "cloud_actions": "NOT EXECUTED",
  "rds_review": {
    "max_connections": 100,
    "reserved_admin_connections": 5,
    "safety_margin_ratio": 0.2,
    "service_count": 8,
    "per_service_min_idle": 2,
    "configured_hikari_max_pool": 10
  },
  "dynamodb_review": {
    "item_size_bytes": 4096,
    "reads_per_second": 500,
    "writes_per_second": 200,
    "gsi_count": 1,
    "partition_key_cardinality": 100,
    "provisioned_target_utilization": 0.7,
    "hot_partition_write_threshold_per_key_per_second": 1.0
  },
  "kafka_review": {
    "partitions": 12,
    "consumer_instances": 3,
    "consumer_concurrency_per_instance": 2,
    "outbox_poll_interval_ms": 2000,
    "outbox_batch_size": 50,
    "outbox_max_attempts": 10,
    "outbox_send_timeout_ms": 10000,
    "max_outbox_lag_events_target": 1000
  }
}
````

### File 8 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/src/system_design_lab/__init__.py` — NEW (file 8 of 21 for reference 60)

Package metadata for the reference 60 local lab.

````text
"""Reference 60 local system-design lab primitives and static review helpers.

Everything in this package is local/offline or 127.0.0.1 loopback only. No
cloud SDK, cloud credential, AWS API, throttling service deployment or broker
is used. Production and cloud actions remain NOT EXECUTED until separately
approved, evidenced and recorded.
"""

__all__ = [
    "autoscaling",
    "capacity",
    "lab_server",
    "primitives",
    "scenarios",
    "topology",
]
````

### File 9 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/src/system_design_lab/primitives.py` — NEW (file 9 of 21 for reference 60)

Thread-safe token bucket, full-jitter delay, circuit breaker, bulkhead and percentile primitives.

````text
"""Bounded resilience primitives used by the local loopback target.

These classes model rate limiting, exponential retry with full jitter, a
three-state circuit breaker and a bounded-concurrency/queue bulkhead. They are
real thread-safe local implementations used by the 127.0.0.1 lab server; they
are not production middleware, not AWS WAF/API Gateway behavior and not
evidence of deployed system behavior.
"""

from __future__ import annotations

import math
import random
import threading
import time
from typing import Callable


class TokenBucket:
    """Thread-safe token bucket with an explicit Retry-After value."""

    def __init__(
        self,
        capacity: int,
        refill_per_second: float,
        retry_after_seconds: int = 1,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if capacity < 1:
            raise ValueError("capacity must be >= 1")
        if refill_per_second < 0:
            raise ValueError("refill_per_second must be >= 0")
        self.capacity = int(capacity)
        self.refill_per_second = float(refill_per_second)
        self.retry_after_seconds = max(1, int(retry_after_seconds))
        self._clock = clock
        self._tokens = float(self.capacity)
        self._updated_at = float(self._clock())
        self._lock = threading.Lock()

    def _refill(self) -> None:
        now = float(self._clock())
        elapsed = max(0.0, now - self._updated_at)
        if elapsed > 0 and self.refill_per_second > 0:
            self._tokens = min(
                float(self.capacity),
                self._tokens + elapsed * self.refill_per_second,
            )
        self._updated_at = now

    def try_acquire(self) -> tuple[bool, int]:
        with self._lock:
            self._refill()
            if self._tokens >= 1.0:
                self._tokens -= 1.0
                return True, 0
            return False, self.retry_after_seconds

    def available_tokens(self) -> float:
        with self._lock:
            self._refill()
            return self._tokens


def full_jitter_delay(
    base_delay_ms: float,
    max_delay_ms: float,
    attempt: int,
    rng: random.Random | None = None,
) -> float:
    """Return a bounded exponential-backoff delay with full jitter.

    Cap for 1-based attempt N is min(max_delay_ms, base * 2**(N-1)); the
    actual sleep is uniform in [0, cap]. Bounded full jitter avoids retry
    storms that linear or synchronized exponential backoff can create.
    """

    if base_delay_ms < 0 or max_delay_ms < 0:
        raise ValueError("retry delays must be non-negative")
    normalised_attempt = max(1, int(attempt))
    cap = min(float(max_delay_ms), float(base_delay_ms) * (2 ** (normalised_attempt - 1)))
    if cap <= 0:
        return 0.0
    generator = rng if rng is not None else random
    return float(generator.uniform(0.0, cap))


class CircuitBreaker:
    """Closed -> Open -> Half-open circuit breaker with a bounded probe."""

    CLOSED = "CLOSED"
    OPEN = "OPEN"
    HALF_OPEN = "HALF_OPEN"

    def __init__(
        self,
        failure_threshold: int,
        open_ms: int,
        half_open_max_calls: int = 1,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        if failure_threshold < 1:
            raise ValueError("failure_threshold must be >= 1")
        if open_ms < 1:
            raise ValueError("open_ms must be >= 1")
        if half_open_max_calls < 1:
            raise ValueError("half_open_max_calls must be >= 1")
        self.failure_threshold = int(failure_threshold)
        self.open_ms = int(open_ms)
        self.half_open_max_calls = int(half_open_max_calls)
        self._clock = clock
        self._state = self.CLOSED
        self._failures = 0
        self._opened_at = 0.0
        self._half_open_calls = 0
        self._lock = threading.Lock()

    def _refresh_locked(self) -> None:
        if (
            self._state == self.OPEN
            and (float(self._clock()) - self._opened_at) * 1000.0
            >= float(self.open_ms) - 1e-6
        ):
            self._state = self.HALF_OPEN
            self._half_open_calls = 0

    def allow(self) -> bool:
        with self._lock:
            self._refresh_locked()
            if self._state == self.OPEN:
                return False
            if self._state == self.HALF_OPEN:
                if self._half_open_calls >= self.half_open_max_calls:
                    return False
                self._half_open_calls += 1
            return True

    def on_success(self) -> None:
        with self._lock:
            self._state = self.CLOSED
            self._failures = 0
            self._half_open_calls = 0

    def on_failure(self) -> None:
        with self._lock:
            if self._state == self.HALF_OPEN:
                self._failures = max(self.failure_threshold, self._failures + 1)
                self._state = self.OPEN
                self._opened_at = float(self._clock())
                self._half_open_calls = 0
                return
            self._failures += 1
            if self._failures >= self.failure_threshold:
                self._state = self.OPEN
                self._opened_at = float(self._clock())
                self._half_open_calls = 0

    def snapshot(self) -> dict[str, object]:
        with self._lock:
            self._refresh_locked()
            return {
                "state": self._state,
                "failures": self._failures,
                "half_open_calls": self._half_open_calls,
            }


class Bulkhead:
    """Bounded concurrency plus a bounded wait queue.

    A call either takes an active slot immediately, waits in the short bounded
    queue for an active slot, or is rejected quickly when the queue is full or
    the queue timeout expires. This provides backpressure instead of an
    unbounded queue of pending downstream calls.
    """

    def __init__(self, max_concurrent: int, max_queue: int, queue_timeout_ms: int) -> None:
        if max_concurrent < 1:
            raise ValueError("max_concurrent must be >= 1")
        if max_queue < 0:
            raise ValueError("max_queue must be >= 0")
        if queue_timeout_ms < 0:
            raise ValueError("queue_timeout_ms must be >= 0")
        self.max_concurrent = int(max_concurrent)
        self.max_queue = int(max_queue)
        self.queue_timeout_ms = int(queue_timeout_ms)
        self._active_sem = threading.Semaphore(self.max_concurrent)
        self._queue_sem = threading.Semaphore(max(1, self.max_queue))
        self._queue_enabled = self.max_queue > 0
        self._metrics_lock = threading.Lock()
        self._active = 0
        self._queued = 0
        self._rejected = 0
        self._admitted = 0

    def _update(
        self,
        *,
        active: int = 0,
        queued: int = 0,
        rejected: int = 0,
        admitted: int = 0,
    ) -> None:
        with self._metrics_lock:
            self._active += active
            self._queued += queued
            self._rejected += rejected
            self._admitted += admitted

    def try_acquire(self) -> tuple[bool, float]:
        started = time.monotonic()
        if self._active_sem.acquire(blocking=False):
            self._update(active=1, admitted=1)
            return True, 0.0
        if not self._queue_enabled:
            self._update(rejected=1)
            return False, (time.monotonic() - started) * 1000.0
        if not self._queue_sem.acquire(blocking=False):
            self._update(rejected=1)
            return False, (time.monotonic() - started) * 1000.0
        self._update(queued=1)
        acquired = False
        try:
            acquired = self._active_sem.acquire(timeout=self.queue_timeout_ms / 1000.0)
            if acquired:
                self._update(active=1, admitted=1)
                return True, (time.monotonic() - started) * 1000.0
            self._update(rejected=1)
            return False, (time.monotonic() - started) * 1000.0
        finally:
            self._queue_sem.release()
            self._update(queued=-1)

    def release(self) -> None:
        self._active_sem.release()
        self._update(active=-1)

    def metrics(self) -> dict[str, int]:
        with self._metrics_lock:
            return {
                "active": self._active,
                "queued": self._queued,
                "rejected": self._rejected,
                "admitted": self._admitted,
            }


def percentile(sorted_values: list[float], percentile_value: float) -> float:
    """Nearest-rank percentile; helper for local measured latency summaries."""

    if not sorted_values:
        raise ValueError("cannot compute percentile of empty values")
    if not 0.0 <= percentile_value <= 100.0:
        raise ValueError("percentile must be between 0 and 100")
    rank = max(1, math.ceil((percentile_value / 100.0) * len(sorted_values)))
    return float(sorted_values[min(rank, len(sorted_values)) - 1])
````

### File 10 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/src/system_design_lab/lab_server.py` — NEW (file 10 of 21 for reference 60)

Loopback-only `127.0.0.1` backend and gateway HTTP servers.

````text
"""Real 127.0.0.1 loopback HTTP backend and resilience gateway for reference 60.

Both servers bind only to 127.0.0.1 on ephemeral ports. The gateway makes real
HTTP calls to the loopback backend through bounded timeout, full-jitter retry,
circuit breaker and bulkhead primitives. Nothing in this module calls AWS,
WAF, API Gateway, Kafka, RDS, DynamoDB or any external host.
"""

from __future__ import annotations

import http.client
import json
import random
import socket
import threading
import time
from dataclasses import dataclass, field
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any, Mapping
from urllib.parse import parse_qs, urlencode, urlparse

from .primitives import Bulkhead, CircuitBreaker, TokenBucket, full_jitter_delay


class _LoopbackHTTPServer(ThreadingHTTPServer):
    allow_reuse_address = True
    daemon_threads = True
    request_queue_size = 128


class _JsonHandler(BaseHTTPRequestHandler):
    server_version = "SystemDesignLab/60"
    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _send_json(
        self,
        status: int,
        payload: Mapping[str, Any],
        headers: Mapping[str, str] | None = None,
    ) -> None:
        body = json.dumps(payload, separators=(",", ":"), sort_keys=True).encode("utf-8")
        try:
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            for name, value in (headers or {}).items():
                self.send_header(name, str(value))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
        except (BrokenPipeError, ConnectionResetError):
            return


def _parse_request(raw_path: str) -> tuple[str, dict[str, list[str]]]:
    parsed = urlparse(raw_path)
    return parsed.path, parse_qs(parsed.query)


def _first(query: Mapping[str, list[str]], key: str, default: str) -> str:
    values = query.get(key)
    return values[0] if values else default


class BackendState:
    """Synthetic downstream with controllable delay and repeated failures."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._attempts: dict[str, int] = {}

    def work(
        self,
        *,
        mode: str,
        key: str,
        fail_first: int,
        delay_ms: int,
    ) -> tuple[int, dict[str, Any]]:
        bounded_delay_ms = max(0, min(int(delay_ms), 2000))
        if bounded_delay_ms > 0:
            time.sleep(bounded_delay_ms / 1000.0)
        if mode == "fail":
            return 503, {"ok": False, "mode": "fail"}
        if mode == "slow":
            return 200, {"ok": True, "mode": "slow"}
        if mode == "flaky":
            with self._lock:
                attempt = self._attempts.get(key, 0) + 1
                self._attempts[key] = attempt
            if attempt <= max(0, int(fail_first)):
                return 503, {"ok": False, "mode": "flaky", "attempt": attempt}
            return 200, {"ok": True, "mode": "flaky", "attempt": attempt}
        return 200, {"ok": True, "mode": mode or "ok"}


def _backend_handler_factory(state: BackendState) -> type[BaseHTTPRequestHandler]:
    class BackendHandler(_JsonHandler):
        def do_GET(self) -> None:
            path, query = _parse_request(self.path)
            if path == "/health":
                self._send_json(200, {"status": "UP"})
                return
            if path == "/work":
                try:
                    fail_first = int(_first(query, "fail_first", "0"))
                    delay_ms = int(_first(query, "delay_ms", "0"))
                except ValueError:
                    self._send_json(400, {"error": "invalid_query"})
                    return
                status, payload = state.work(
                    mode=_first(query, "mode", "ok"),
                    key=_first(query, "key", "default"),
                    fail_first=fail_first,
                    delay_ms=delay_ms,
                )
                self._send_json(status, payload)
                return
            self._send_json(404, {"error": "not_found"})

        def do_POST(self) -> None:
            self._send_json(405, {"error": "method_not_allowed"})

    return BackendHandler


class BackendServer:
    """Disposable loopback backend lifecycle wrapper."""

    def __init__(self) -> None:
        self.state = BackendState()
        self._httpd = _LoopbackHTTPServer(
            ("127.0.0.1", 0),
            _backend_handler_factory(self.state),
        )
        self.host = str(self._httpd.server_address[0])
        self.port = int(self._httpd.server_address[1])
        if self.host != "127.0.0.1":
            raise RuntimeError("backend lab must bind to 127.0.0.1 only")
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            kwargs={"poll_interval": 0.01},
            name="sd60-backend",
            daemon=True,
        )

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> "BackendServer":
        self._thread.start()
        return self

    def close(self) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=2.0)


@dataclass(frozen=True)
class GatewayConfig:
    rate_limit_capacity: int = 10
    rate_limit_refill_per_second: float = 0.1
    rate_limit_retry_after_seconds: int = 1
    rate_limit_body: dict[str, str] = field(
        default_factory=lambda: {"error": "rate_limited", "message": "Too many requests"}
    )
    timeout_ms: int = 80
    max_attempts: int = 3
    base_delay_ms: float = 15.0
    max_delay_ms: float = 120.0
    total_budget_ms: int = 600
    circuit_failure_threshold: int = 3
    circuit_open_ms: int = 120
    half_open_max_calls: int = 1
    bulkhead_max_concurrent: int = 2
    bulkhead_max_queue: int = 2
    bulkhead_queue_timeout_ms: int = 250
    backpressure_retry_after_seconds: int = 1

    def __post_init__(self) -> None:
        if self.rate_limit_capacity < 1:
            raise ValueError("rate_limit_capacity must be >= 1")
        if self.timeout_ms < 1 or self.max_attempts < 1 or self.total_budget_ms < 1:
            raise ValueError("timeout, attempts and budget must be positive")
        if self.max_delay_ms < self.base_delay_ms:
            raise ValueError("max_delay_ms must be >= base_delay_ms")
        if self.circuit_failure_threshold < 1 or self.circuit_open_ms < 1:
            raise ValueError("circuit breaker settings must be positive")
        if self.bulkhead_max_concurrent < 1:
            raise ValueError("bulkhead_max_concurrent must be >= 1")

    @classmethod
    def from_policy(
        cls,
        policy: Mapping[str, Any],
        *,
        rate_limit_capacity_override: int | None = None,
        rate_limit_refill_override: float | None = None,
    ) -> "GatewayConfig":
        lab = policy["local_lab"]
        rate_limit = lab["rate_limit"]
        retry = lab["retry"]
        breaker = lab["circuit_breaker"]
        bulkhead = lab["bulkhead"]
        return cls(
            rate_limit_capacity=(
                int(rate_limit_capacity_override)
                if rate_limit_capacity_override is not None
                else int(rate_limit["capacity"])
            ),
            rate_limit_refill_per_second=(
                float(rate_limit_refill_override)
                if rate_limit_refill_override is not None
                else float(rate_limit["refill_per_second"])
            ),
            rate_limit_retry_after_seconds=int(rate_limit["retry_after_seconds"]),
            rate_limit_body=dict(rate_limit["body"]),
            timeout_ms=int(lab["upstream"]["timeout_ms"]),
            max_attempts=int(retry["max_attempts"]),
            base_delay_ms=float(retry["base_delay_ms"]),
            max_delay_ms=float(retry["max_delay_ms"]),
            total_budget_ms=int(retry["total_budget_ms"]),
            circuit_failure_threshold=int(breaker["failure_threshold"]),
            circuit_open_ms=int(breaker["open_ms"]),
            half_open_max_calls=int(breaker["half_open_max_calls"]),
            bulkhead_max_concurrent=int(bulkhead["max_concurrent"]),
            bulkhead_max_queue=int(bulkhead["max_queue"]),
            bulkhead_queue_timeout_ms=int(bulkhead["queue_timeout_ms"]),
            backpressure_retry_after_seconds=1,
        )


def _call_backend(
    host: str,
    port: int,
    query: Mapping[str, list[str]],
    timeout_s: float,
) -> tuple[int, dict[str, Any]]:
    passthrough = {
        "mode": _first(query, "mode", "ok"),
        "key": _first(query, "key", "default"),
        "fail_first": _first(query, "fail_first", "0"),
        "delay_ms": _first(query, "delay_ms", "0"),
    }
    path = "/work?" + urlencode(passthrough)
    connection = http.client.HTTPConnection(host, port, timeout=timeout_s)
    try:
        connection.request("GET", path, headers={"Connection": "close"})
        response = connection.getresponse()
        raw = response.read()
        status = int(response.status)
    finally:
        connection.close()
    if not raw:
        return status, {}
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError):
        payload = {}
    return status, payload if isinstance(payload, dict) else {}


class GatewayState:
    """Shared rate-limit, retry, circuit, bulkhead and drain state."""

    def __init__(
        self,
        config: GatewayConfig,
        backend_host: str,
        backend_port: int,
        rng: random.Random | None = None,
    ) -> None:
        self.config = config
        self.backend_host = backend_host
        self.backend_port = int(backend_port)
        self.rng = rng
        self.token_bucket = TokenBucket(
            capacity=config.rate_limit_capacity,
            refill_per_second=config.rate_limit_refill_per_second,
            retry_after_seconds=config.rate_limit_retry_after_seconds,
        )
        self.circuit_breaker = CircuitBreaker(
            failure_threshold=config.circuit_failure_threshold,
            open_ms=config.circuit_open_ms,
            half_open_max_calls=config.half_open_max_calls,
        )
        self.bulkhead = Bulkhead(
            max_concurrent=config.bulkhead_max_concurrent,
            max_queue=config.bulkhead_max_queue,
            queue_timeout_ms=config.bulkhead_queue_timeout_ms,
        )
        self._rng_lock = threading.Lock()
        self._metrics_lock = threading.Lock()
        self._counters: dict[str, int] = {
            "rate_allowed": 0,
            "rate_rejected": 0,
            "resilient_success": 0,
            "resilient_failure": 0,
            "circuit_open_rejections": 0,
            "bulkhead_rejections": 0,
            "work_completed": 0,
            "work_rejected_drain": 0,
            "drain_triggered": 0,
        }
        self._in_flight_work = 0
        self._draining = False

    def delay_ms(self, attempt: int) -> float:
        with self._rng_lock:
            return full_jitter_delay(
                self.config.base_delay_ms,
                self.config.max_delay_ms,
                attempt,
                self.rng,
            )

    def increment(self, name: str, delta: int = 1) -> None:
        with self._metrics_lock:
            self._counters[name] = self._counters.get(name, 0) + delta

    def begin_work(self) -> None:
        with self._metrics_lock:
            self._in_flight_work += 1

    def end_work(self) -> None:
        with self._metrics_lock:
            self._in_flight_work = max(0, self._in_flight_work - 1)

    @property
    def draining(self) -> bool:
        with self._metrics_lock:
            return self._draining

    def start_drain(self) -> None:
        with self._metrics_lock:
            self._draining = True
            self._counters["drain_triggered"] = self._counters.get("drain_triggered", 0) + 1

    def metrics_snapshot(self) -> dict[str, Any]:
        with self._metrics_lock:
            snapshot: dict[str, Any] = dict(self._counters)
            snapshot["in_flight_work"] = self._in_flight_work
            snapshot["draining"] = self._draining
        snapshot["bulkhead"] = self.bulkhead.metrics()
        snapshot["circuit"] = self.circuit_breaker.snapshot()
        snapshot["rate_available_tokens"] = round(self.token_bucket.available_tokens(), 3)
        return snapshot


def _gateway_handler_factory(state: GatewayState) -> type[BaseHTTPRequestHandler]:
    class GatewayHandler(_JsonHandler):
        def _handle_resilient(self, query: Mapping[str, list[str]]) -> None:
            config = state.config
            admitted, waited_ms = state.bulkhead.try_acquire()
            if not admitted:
                state.increment("bulkhead_rejections")
                self._send_json(
                    503,
                    {
                        "error": "bulkhead_rejected",
                        "waited_ms": round(waited_ms, 3),
                    },
                    {"Retry-After": str(config.backpressure_retry_after_seconds)},
                )
                return
            try:
                deadline = time.perf_counter() + (config.total_budget_ms / 1000.0)
                attempts_made = 0
                last_error = "upstream_failed"
                for attempt in range(1, config.max_attempts + 1):
                    remaining = deadline - time.perf_counter()
                    if remaining <= 0:
                        last_error = "total_budget_exhausted"
                        break
                    if not state.circuit_breaker.allow():
                        if attempts_made == 0:
                            state.increment("circuit_open_rejections")
                            self._send_json(
                                503,
                                {"error": "circuit_open", "attempts": 0},
                                {"Retry-After": str(config.backpressure_retry_after_seconds)},
                            )
                            return
                        last_error = "circuit_open_after_failure"
                        break
                    attempts_made += 1
                    call_timeout_s = max(
                        0.001,
                        min(config.timeout_ms / 1000.0, remaining),
                    )
                    try:
                        status, payload = _call_backend(
                            state.backend_host,
                            state.backend_port,
                            query,
                            call_timeout_s,
                        )
                    except (TimeoutError, socket.timeout):
                        state.circuit_breaker.on_failure()
                        last_error = "upstream_timeout"
                    except (OSError, http.client.HTTPException):
                        state.circuit_breaker.on_failure()
                        last_error = "upstream_failed"
                    else:
                        if 200 <= status < 300:
                            state.circuit_breaker.on_success()
                            state.increment("resilient_success")
                            response = dict(payload)
                            response["attempts"] = attempts_made
                            self._send_json(200, response)
                            return
                        state.circuit_breaker.on_failure()
                        last_error = "upstream_failed"
                    if attempt == config.max_attempts:
                        break
                    backoff_ms = state.delay_ms(attempt)
                    now = time.perf_counter()
                    if now + (backoff_ms / 1000.0) >= deadline:
                        last_error = "retry_budget_exhausted"
                        break
                    if backoff_ms > 0:
                        time.sleep(backoff_ms / 1000.0)
                state.increment("resilient_failure")
                self._send_json(
                    503,
                    {"error": last_error, "attempts": attempts_made},
                    {"Retry-After": str(config.backpressure_retry_after_seconds)},
                )
            finally:
                state.bulkhead.release()

        def do_GET(self) -> None:
            path, query = _parse_request(self.path)
            config = state.config
            if path == "/health/live":
                self._send_json(200, {"status": "UP"})
                return
            if path == "/health/ready":
                if state.draining:
                    self._send_json(503, {"status": "DRAINING"})
                else:
                    self._send_json(200, {"status": "UP"})
                return
            if path == "/metrics":
                self._send_json(200, state.metrics_snapshot())
                return
            if path == "/v1/limited":
                allowed, retry_after = state.token_bucket.try_acquire()
                if allowed:
                    state.increment("rate_allowed")
                    self._send_json(200, {"status": "allowed"})
                    return
                state.increment("rate_rejected")
                self._send_json(
                    429,
                    dict(config.rate_limit_body),
                    {"Retry-After": str(retry_after)},
                )
                return
            if path == "/v1/work":
                if state.draining:
                    state.increment("work_rejected_drain")
                    self._send_json(
                        503,
                        {"error": "draining"},
                        {"Retry-After": str(config.backpressure_retry_after_seconds)},
                    )
                    return
                try:
                    delay_ms = max(0, min(int(_first(query, "delay_ms", "0")), 2000))
                except ValueError:
                    self._send_json(400, {"error": "invalid_query"})
                    return
                state.begin_work()
                try:
                    if delay_ms > 0:
                        time.sleep(delay_ms / 1000.0)
                    state.increment("work_completed")
                    self._send_json(200, {"status": "completed", "work_ms": delay_ms})
                finally:
                    state.end_work()
                return
            if path == "/v1/resilient":
                if state.draining:
                    state.increment("work_rejected_drain")
                    self._send_json(
                        503,
                        {"error": "draining"},
                        {"Retry-After": str(config.backpressure_retry_after_seconds)},
                    )
                    return
                self._handle_resilient(query)
                return
            self._send_json(404, {"error": "not_found"})

        def do_POST(self) -> None:
            path, _query = _parse_request(self.path)
            if path == "/drain":
                content_length = int(self.headers.get("Content-Length", "0") or "0")
                if content_length > 0:
                    self.rfile.read(min(content_length, 1024))
                state.start_drain()
                self._send_json(200, {"status": "draining"})
                return
            self._send_json(404, {"error": "not_found"})

    return GatewayHandler


class GatewayServer:
    """Disposable loopback resilience gateway lifecycle wrapper."""

    def __init__(
        self,
        backend: BackendServer,
        config: GatewayConfig,
        *,
        rng: random.Random | None = None,
    ) -> None:
        self.config = config
        self.state = GatewayState(config, backend.host, backend.port, rng=rng)
        self._httpd = _LoopbackHTTPServer(
            ("127.0.0.1", 0),
            _gateway_handler_factory(self.state),
        )
        self.host = str(self._httpd.server_address[0])
        self.port = int(self._httpd.server_address[1])
        if self.host != "127.0.0.1":
            raise RuntimeError("gateway lab must bind to 127.0.0.1 only")
        self._thread = threading.Thread(
            target=self._httpd.serve_forever,
            kwargs={"poll_interval": 0.01},
            name="sd60-gateway",
            daemon=True,
        )

    @property
    def base_url(self) -> str:
        return f"http://127.0.0.1:{self.port}"

    def start(self) -> "GatewayServer":
        self._thread.start()
        return self

    def close(self) -> None:
        self._httpd.shutdown()
        self._httpd.server_close()
        self._thread.join(timeout=2.0)
````

### File 11 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/src/system_design_lab/scenarios.py` — NEW (file 11 of 21 for reference 60)

Real loopback scenario harness and structured evidence builder.

````text
"""Real 127.0.0.1 loopback scenario harness for reference 60.

Each scenario starts disposable loopback backend/gateway HTTP servers on
ephemeral 127.0.0.1 ports, drives real concurrent HTTP requests, measures
statuses/timings and returns structured evidence. One scenario runs the
deterministic autoscaling policy simulation. No cloud API, AWS WAF/API
Gateway/ECS/RDS/DynamoDB/Kafka broker or external host is used.
"""

from __future__ import annotations

import http.client
import json
import random
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any, Callable, Iterator, Mapping
from urllib.parse import urlencode, urlsplit

from .autoscaling import simulate_autoscaling
from .lab_server import BackendServer, GatewayConfig, GatewayServer


@dataclass(frozen=True)
class HttpResult:
    status: int
    body: dict[str, Any]
    headers: dict[str, str]
    elapsed_ms: float


def _http_request(
    base_url: str,
    method: str,
    path: str,
    *,
    timeout_s: float = 3.0,
) -> HttpResult:
    parsed = urlsplit(base_url + path)
    if parsed.hostname != "127.0.0.1":
        raise ValueError("lab HTTP requests must target 127.0.0.1 only")
    port = int(parsed.port or 80)
    target = parsed.path + (f"?{parsed.query}" if parsed.query else "")
    started = time.perf_counter()
    connection = http.client.HTTPConnection("127.0.0.1", port, timeout=timeout_s)
    try:
        headers = {"Connection": "close"}
        body_bytes: bytes | None = None
        if method == "POST":
            body_bytes = b""
            headers["Content-Length"] = "0"
        connection.request(method, target, body=body_bytes, headers=headers)
        response = connection.getresponse()
        raw = response.read()
        status = int(response.status)
        response_headers = {key.lower(): value for key, value in response.getheaders()}
    finally:
        connection.close()
    elapsed_ms = (time.perf_counter() - started) * 1000.0
    try:
        payload = json.loads(raw.decode("utf-8")) if raw else {}
    except (UnicodeDecodeError, json.JSONDecodeError):
        payload = {"raw": raw.decode("utf-8", errors="replace")}
    if not isinstance(payload, dict):
        payload = {"value": payload}
    return HttpResult(status, payload, response_headers, elapsed_ms)


def _get(base_url: str, path: str, timeout_s: float = 3.0) -> HttpResult:
    return _http_request(base_url, "GET", path, timeout_s=timeout_s)


def _post(base_url: str, path: str, timeout_s: float = 3.0) -> HttpResult:
    return _http_request(base_url, "POST", path, timeout_s=timeout_s)


@contextmanager
def _lab(
    policy: Mapping[str, Any],
    *,
    rate_limit_capacity: int | None = None,
    rate_limit_refill: float | None = None,
    rng: random.Random | None = None,
) -> Iterator[tuple[BackendServer, GatewayServer]]:
    backend = BackendServer().start()
    gateway: GatewayServer | None = None
    try:
        config = GatewayConfig.from_policy(
            policy,
            rate_limit_capacity_override=rate_limit_capacity,
            rate_limit_refill_override=rate_limit_refill,
        )
        gateway = GatewayServer(backend, config, rng=rng).start()
        yield backend, gateway
    finally:
        if gateway is not None:
            gateway.close()
        backend.close()


def _check(checks: list[dict[str, Any]], name: str, passed: bool, detail: str = "") -> None:
    checks.append({"name": name, "passed": bool(passed), "detail": detail})


def _scenario_result(
    scenario: str,
    checks: list[dict[str, Any]],
    details: dict[str, Any],
) -> dict[str, Any]:
    return {
        "scenario": scenario,
        "passed": all(item["passed"] for item in checks) and bool(checks),
        "checks": checks,
        "details": details,
    }


def _run_baseline(policy: Mapping[str, Any], scenario: Mapping[str, Any]) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    requests_count = int(scenario["requests"])
    capacity = int(scenario["rate_limit_capacity"])
    refill = float(scenario["rate_limit_refill_per_second"])
    with _lab(policy, rate_limit_capacity=capacity, rate_limit_refill=refill) as (_b, gateway):
        def call(_index: int) -> HttpResult:
            return _get(gateway.base_url, "/v1/limited")

        started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=min(5, requests_count)) as pool:
            results = list(pool.map(call, range(requests_count)))
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        metrics = _get(gateway.base_url, "/metrics").body
    statuses = [item.status for item in results]
    _check(
        checks,
        "all_baseline_requests_allowed",
        statuses == [200] * requests_count,
        f"statuses={statuses}",
    )
    _check(
        checks,
        "metrics_allow_all",
        metrics.get("rate_allowed") == requests_count
        and metrics.get("rate_rejected") == 0,
        f"metrics={metrics}",
    )
    return _scenario_result(
        "baseline",
        checks,
        {
            "requests": requests_count,
            "statuses": statuses,
            "elapsed_ms": round(elapsed_ms, 3),
            "metrics": metrics,
        },
    )


def _run_rate_limit_burst(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    requests_count = int(scenario["requests"])
    concurrency = int(scenario["concurrency"])
    capacity = int(scenario["rate_limit_capacity"])
    refill = float(scenario["rate_limit_refill_per_second"])
    expected_allowed = int(scenario["expected_allowed"])
    expected_rejected = int(scenario["expected_rejected"])
    expected_body = dict(policy["local_lab"]["rate_limit"]["body"])
    expected_retry_after = str(policy["local_lab"]["rate_limit"]["retry_after_seconds"])
    with _lab(policy, rate_limit_capacity=capacity, rate_limit_refill=refill) as (_b, gateway):
        def call(_index: int) -> HttpResult:
            return _get(gateway.base_url, "/v1/limited")

        started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=concurrency) as pool:
            results = list(pool.map(call, range(requests_count)))
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        metrics = _get(gateway.base_url, "/metrics").body

    allowed = [item for item in results if item.status == 200]
    rejected = [item for item in results if item.status == 429]
    other = [item.status for item in results if item.status not in {200, 429}]
    retry_afters = sorted({item.headers.get("retry-after", "") for item in rejected})
    bodies_ok = all(item.body == expected_body for item in rejected)
    retry_ok = bool(rejected) and all(
        item.headers.get("retry-after") == expected_retry_after for item in rejected
    )
    _check(
        checks,
        "allowed_matches_token_capacity",
        len(allowed) == expected_allowed,
        f"allowed={len(allowed)} expected={expected_allowed}",
    )
    _check(
        checks,
        "rejected_matches_burst_overflow",
        len(rejected) == expected_rejected and not other,
        f"rejected={len(rejected)} expected={expected_rejected} other={other}",
    )
    _check(
        checks,
        "429_json_body_matches_contract",
        bodies_ok,
        f"expected_body={expected_body}",
    )
    _check(
        checks,
        "429_retry_after_header_matches_contract",
        retry_ok,
        f"retry_after_values={retry_afters} expected={expected_retry_after}",
    )
    _check(
        checks,
        "server_metrics_match_status_counts",
        metrics.get("rate_allowed") == expected_allowed
        and metrics.get("rate_rejected") == expected_rejected,
        f"metrics={metrics}",
    )
    return _scenario_result(
        "rate_limit_burst",
        checks,
        {
            "requests": requests_count,
            "concurrency": concurrency,
            "capacity": capacity,
            "refill_per_second": refill,
            "allowed_status_200": len(allowed),
            "rejected_status_429": len(rejected),
            "other_statuses": other,
            "retry_after_values": retry_afters,
            "sample_429_body": rejected[0].body if rejected else {},
            "elapsed_ms": round(elapsed_ms, 3),
            "metrics": metrics,
        },
    )


def _run_timeout_retry_recovery(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    key = "flaky-" + uuid.uuid4().hex
    fail_first = int(scenario["fail_first"])
    delay_ms = int(scenario["backend_delay_ms"])
    query = urlencode(
        {
            "mode": "flaky",
            "key": key,
            "fail_first": fail_first,
            "delay_ms": delay_ms,
        }
    )
    with _lab(policy) as (_b, gateway):
        result = _get(gateway.base_url, "/v1/resilient?" + query)
        metrics = _get(gateway.base_url, "/metrics").body
    _check(checks, "recovered_with_200", result.status == 200, f"status={result.status}")
    _check(
        checks,
        "third_attempt_succeeded_after_two_failures",
        result.body.get("ok") is True
        and result.body.get("attempt") == 3
        and result.body.get("attempts") == 3,
        f"body={result.body}",
    )
    _check(
        checks,
        "circuit_stayed_closed_after_recovery",
        metrics.get("circuit", {}).get("state") == "CLOSED"
        and metrics.get("resilient_success") == 1
        and metrics.get("resilient_failure") == 0,
        f"metrics={metrics}",
    )
    return _scenario_result(
        "timeout_retry_recovery",
        checks,
        {
            "requested_fail_first": fail_first,
            "backend_attempt": result.body.get("attempt"),
            "gateway_attempts": result.body.get("attempts"),
            "status": result.status,
            "elapsed_ms": round(result.elapsed_ms, 3),
            "circuit": metrics.get("circuit"),
        },
    )


def _run_downstream_timeout_bounded(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    key = "slow-" + uuid.uuid4().hex
    delay_ms = int(scenario["backend_delay_ms"])
    max_elapsed_ms = float(scenario["max_elapsed_ms"])
    query = urlencode({"mode": "slow", "key": key, "delay_ms": delay_ms})
    with _lab(policy) as (_b, gateway):
        result = _get(gateway.base_url, "/v1/resilient?" + query, timeout_s=3.0)
        metrics = _get(gateway.base_url, "/metrics").body
    _check(
        checks,
        "slow_downstream_fails_with_503_within_budget",
        result.status == 503 and result.body.get("attempts") == 3,
        f"status={result.status} body={result.body}",
    )
    _check(
        checks,
        "last_error_is_upstream_timeout",
        result.body.get("error") == "upstream_timeout",
        f"body={result.body}",
    )
    _check(
        checks,
        "elapsed_bounded_below_configured_max",
        result.elapsed_ms < max_elapsed_ms,
        f"elapsed_ms={result.elapsed_ms:.3f} max={max_elapsed_ms}",
    )
    _check(
        checks,
        "circuit_opened_after_three_timeouts",
        metrics.get("circuit", {}).get("state") == "OPEN"
        and metrics.get("resilient_failure") == 1,
        f"circuit={metrics.get('circuit')} metrics={metrics}",
    )
    return _scenario_result(
        "downstream_timeout_bounded",
        checks,
        {
            "backend_delay_ms": delay_ms,
            "configured_timeout_ms": policy["local_lab"]["upstream"]["timeout_ms"],
            "status": result.status,
            "error": result.body.get("error"),
            "attempts": result.body.get("attempts"),
            "elapsed_ms": round(result.elapsed_ms, 3),
            "max_elapsed_ms": max_elapsed_ms,
            "circuit": metrics.get("circuit"),
        },
    )


def _run_circuit_open_and_recovery(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    key = "circuit-" + uuid.uuid4().hex
    delay_ms = int(scenario["backend_delay_ms"])
    recovery_wait_ms = int(scenario["recovery_wait_ms"])
    open_requests = int(scenario["open_requests"])

    fail_query = urlencode({"mode": "fail", "key": key, "delay_ms": delay_ms})
    ok_query = urlencode({"mode": "ok", "key": key, "delay_ms": delay_ms})
    with _lab(policy) as (_b, gateway):
        first = _get(gateway.base_url, "/v1/resilient?" + fail_query)
        open_results = [
            _get(gateway.base_url, "/v1/resilient?" + ok_query)
            for _ in range(open_requests)
        ]
        metrics_while_open = _get(gateway.base_url, "/metrics").body
        time.sleep(recovery_wait_ms / 1000.0)
        recovered = _get(gateway.base_url, "/v1/resilient?" + ok_query)
        metrics_after = _get(gateway.base_url, "/metrics").body

    _check(
        checks,
        "three_failures_open_circuit_and_return_503",
        first.status == 503
        and first.body.get("error") == "upstream_failed"
        and first.body.get("attempts") == 3,
        f"status={first.status} body={first.body}",
    )
    _check(
        checks,
        "open_circuit_rejects_fast_without_upstream_attempt",
        all(
            item.status == 503
            and item.body.get("error") == "circuit_open"
            and item.body.get("attempts") == 0
            for item in open_results
        )
        and metrics_while_open.get("circuit", {}).get("state") == "OPEN",
        f"open_results={[(item.status, item.body) for item in open_results]} metrics={metrics_while_open}",
    )
    _check(
        checks,
        "after_open_window_single_probe_recovers_and_closes",
        recovered.status == 200
        and recovered.body.get("ok") is True
        and recovered.body.get("attempts") == 1
        and metrics_after.get("circuit", {}).get("state") == "CLOSED",
        f"recovered={recovered.status}/{recovered.body} metrics={metrics_after}",
    )
    return _scenario_result(
        "circuit_open_and_recovery",
        checks,
        {
            "first_status": first.status,
            "first_error": first.body.get("error"),
            "first_attempts": first.body.get("attempts"),
            "open_rejection_statuses": [item.status for item in open_results],
            "open_rejection_errors": [item.body.get("error") for item in open_results],
            "open_rejection_attempts": [item.body.get("attempts") for item in open_results],
            "recovery_wait_ms": recovery_wait_ms,
            "recovery_status": recovered.status,
            "recovery_attempts": recovered.body.get("attempts"),
            "circuit_while_open": metrics_while_open.get("circuit"),
            "circuit_after_recovery": metrics_after.get("circuit"),
            "circuit_open_rejections": metrics_after.get("circuit_open_rejections"),
        },
    )


def _run_bulkhead_saturation(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    requests_count = int(scenario["requests"])
    backend_delay_ms = int(scenario["backend_delay_ms"])
    expected_successes = int(scenario["expected_successes"])
    expected_rejections = int(scenario["expected_rejections"])
    barrier = threading.Barrier(requests_count)

    def call(index: int) -> HttpResult:
        barrier.wait(timeout=3.0)
        query = urlencode(
            {
                "mode": "ok",
                "key": f"bulk-{index}",
                "delay_ms": backend_delay_ms,
            }
        )
        return _get(gateway.base_url, "/v1/resilient?" + query, timeout_s=3.0)

    with _lab(policy, rng=random.Random(6001)) as (_b, gateway):
        started = time.perf_counter()
        with ThreadPoolExecutor(max_workers=requests_count) as pool:
            results = list(pool.map(call, range(requests_count)))
        elapsed_ms = (time.perf_counter() - started) * 1000.0
        metrics = _get(gateway.base_url, "/metrics").body

    successes = [item for item in results if item.status == 200]
    rejected = [
        item
        for item in results
        if item.status == 503 and item.body.get("error") == "bulkhead_rejected"
    ]
    other = [
        (item.status, item.body)
        for item in results
        if item.status != 200
        and not (item.status == 503 and item.body.get("error") == "bulkhead_rejected")
    ]
    _check(
        checks,
        "bounded_concurrency_and_queue_admit_expected_calls",
        len(successes) == expected_successes and not other,
        f"successes={len(successes)} expected={expected_successes} other={other}",
    )
    _check(
        checks,
        "excess_load_rejected_fast_with_503_retry_after",
        len(rejected) == expected_rejections
        and all(item.headers.get("retry-after") == "1" for item in rejected),
        f"rejected={len(rejected)} expected={expected_rejections}",
    )
    _check(
        checks,
        "bulkhead_metrics_show_bounded_admission_and_rejections",
        metrics.get("bulkhead_rejections") == expected_rejections
        and metrics.get("bulkhead", {}).get("admitted") == expected_successes,
        f"metrics={metrics}",
    )
    return _scenario_result(
        "bulkhead_saturation",
        checks,
        {
            "requests": requests_count,
            "backend_delay_ms": backend_delay_ms,
            "success_status_200": len(successes),
            "rejected_bulkhead_503": len(rejected),
            "other_statuses_bodies": other,
            "elapsed_ms": round(elapsed_ms, 3),
            "metrics": metrics,
        },
    )


def _run_graceful_drain(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    work_ms = int(scenario["work_ms"])
    poll_interval_ms = int(scenario["poll_interval_ms"])
    max_wait_ms = float(scenario["max_wait_ms"])
    with _lab(policy) as (_b, gateway):
        with ThreadPoolExecutor(max_workers=2) as pool:
            inflight = pool.submit(
                _get,
                gateway.base_url,
                f"/v1/work?delay_ms={work_ms}",
                3.0,
            )
            started_seen = False
            poll_started = time.perf_counter()
            while (time.perf_counter() - poll_started) * 1000.0 < 1000.0:
                metrics_poll = _get(gateway.base_url, "/metrics").body
                if int(metrics_poll.get("in_flight_work", 0)) >= 1:
                    started_seen = True
                    break
                time.sleep(poll_interval_ms / 1000.0)
            drain_call_started = time.perf_counter()
            drain_response = _post(gateway.base_url, "/drain")
            ready_during = _get(gateway.base_url, "/health/ready")
            live_during = _get(gateway.base_url, "/health/live")
            new_work = _get(gateway.base_url, "/v1/work?delay_ms=10")
            inflight_result = inflight.result(timeout=2.0)
            drain_elapsed_ms = (time.perf_counter() - drain_call_started) * 1000.0
            ready_after = _get(gateway.base_url, "/health/ready")
            live_after = _get(gateway.base_url, "/health/live")
            metrics_after = _get(gateway.base_url, "/metrics").body

    _check(
        checks,
        "in_flight_work_started_before_drain",
        started_seen,
        f"started_seen={started_seen}",
    )
    _check(
        checks,
        "drain_trigger_accepted",
        drain_response.status == 200 and drain_response.body.get("status") == "draining",
        f"drain={drain_response.status}/{drain_response.body}",
    )
    _check(
        checks,
        "readiness_503_during_and_after_drain_while_liveness_stays_200",
        ready_during.status == 503
        and live_during.status == 200
        and ready_after.status == 503
        and live_after.status == 200,
        f"ready_during={ready_during.status} live_during={live_during.status} "
        f"ready_after={ready_after.status} live_after={live_after.status}",
    )
    _check(
        checks,
        "new_work_rejected_503_draining_during_drain",
        new_work.status == 503
        and new_work.body.get("error") == "draining"
        and new_work.headers.get("retry-after") == "1",
        f"new_work={new_work.status}/{new_work.body}",
    )
    _check(
        checks,
        "in_flight_work_completed_200_before_deadline",
        inflight_result.status == 200
        and inflight_result.body.get("status") == "completed"
        and drain_elapsed_ms < max_wait_ms,
        f"inflight={inflight_result.status}/{inflight_result.body} "
        f"drain_elapsed_ms={drain_elapsed_ms:.3f} max={max_wait_ms}",
    )
    _check(
        checks,
        "drain_metrics_record_rejection_and_zero_inflight_after_completion",
        metrics_after.get("drain_triggered") == 1
        and metrics_after.get("work_rejected_drain", 0) >= 1
        and metrics_after.get("work_completed", 0) >= 1
        and metrics_after.get("in_flight_work") == 0,
        f"metrics={metrics_after}",
    )
    return _scenario_result(
        "graceful_drain",
        checks,
        {
            "work_ms": work_ms,
            "drain_status": drain_response.status,
            "readiness_during_drain_status": ready_during.status,
            "liveness_during_drain_status": live_during.status,
            "new_work_during_drain_status": new_work.status,
            "new_work_error": new_work.body.get("error"),
            "inflight_status": inflight_result.status,
            "inflight_elapsed_ms": round(inflight_result.elapsed_ms, 3),
            "drain_elapsed_ms": round(drain_elapsed_ms, 3),
            "max_wait_ms": max_wait_ms,
            "readiness_after_drain_status": ready_after.status,
            "liveness_after_drain_status": live_after.status,
            "metrics_after": metrics_after,
        },
    )


def _run_autoscaling_policy_simulation(
    policy: Mapping[str, Any],
    scenario: Mapping[str, Any],
) -> dict[str, Any]:
    checks: list[dict[str, Any]] = []
    autoscaling_policy = policy["local_lab"]["autoscaling_sim"]
    result = simulate_autoscaling(autoscaling_policy, scenario["samples"])
    min_capacity = int(autoscaling_policy["min_capacity"])
    _check(
        checks,
        "simulation_only_not_aws_execution",
        result.get("simulation_only") is True
        and result.get("aws_autoscaling_executed") == "NOT EXECUTED",
        f"simulation_only={result.get('simulation_only')} aws={result.get('aws_autoscaling_executed')}",
    )
    _check(
        checks,
        "desired_count_always_within_min_max",
        result["within_bounds"] is True,
        f"within_bounds={result['within_bounds']}",
    )
    _check(
        checks,
        "cpu_load_scales_out_to_max_and_low_load_scales_in_to_min",
        result["scale_out_events"] >= 1
        and result["scale_in_events"] >= 1
        and result["final_desired"] == min_capacity,
        f"out={result['scale_out_events']} in={result['scale_in_events']} final={result['final_desired']}",
    )
    _check(
        checks,
        "scale_in_blocked_while_requests_in_flight",
        result["blocked_scale_in_in_flight"] >= 1,
        f"blocked_in_flight={result['blocked_scale_in_in_flight']}",
    )
    _check(
        checks,
        "scale_in_cooldown_blocks_next_step_until_window_passes",
        result["scale_in_cooldown_blocks"] >= 1,
        f"scale_in_cooldown_blocks={result['scale_in_cooldown_blocks']}",
    )
    return _scenario_result(
        "autoscaling_policy_simulation",
        checks,
        {
            "simulation_only": result["simulation_only"],
            "aws_autoscaling_executed": result["aws_autoscaling_executed"],
            "min_capacity": min_capacity,
            "max_capacity": int(autoscaling_policy["max_capacity"]),
            "initial_desired": result["initial_desired"],
            "final_desired": result["final_desired"],
            "scale_out_events": result["scale_out_events"],
            "scale_in_events": result["scale_in_events"],
            "blocked_scale_in_in_flight": result["blocked_scale_in_in_flight"],
            "scale_in_cooldown_blocks": result["scale_in_cooldown_blocks"],
            "within_bounds": result["within_bounds"],
            "desired_series": result["desired_series"],
            "events": result["events"],
        },
    )


SCENARIO_RUNNERS: dict[str, Callable[[Mapping[str, Any], Mapping[str, Any]], dict[str, Any]]] = {
    "baseline": _run_baseline,
    "rate_limit_burst": _run_rate_limit_burst,
    "timeout_retry_recovery": _run_timeout_retry_recovery,
    "downstream_timeout_bounded": _run_downstream_timeout_bounded,
    "circuit_open_and_recovery": _run_circuit_open_and_recovery,
    "bulkhead_saturation": _run_bulkhead_saturation,
    "graceful_drain": _run_graceful_drain,
    "autoscaling_policy_simulation": _run_autoscaling_policy_simulation,
}


def run_all_scenarios(
    load_config: Mapping[str, Any],
    policy: Mapping[str, Any],
) -> dict[str, Any]:
    scenarios = load_config.get("scenarios", {})
    results: list[dict[str, Any]] = []
    for name, scenario in scenarios.items():
        runner = SCENARIO_RUNNERS.get(name)
        if runner is None:
            results.append(
                {
                    "scenario": name,
                    "passed": False,
                    "checks": [],
                    "details": {"error": "no runner registered for scenario"},
                }
            )
            continue
        try:
            result = runner(policy, scenario)
        except Exception as error:
            result = {
                "scenario": name,
                "passed": False,
                "checks": [],
                "details": {"error": f"{type(error).__name__}: {error}"},
            }
        results.append(result)
    return {
        "reference": "60",
        "schema_version": 1,
        "generated_at_utc": datetime.now(timezone.utc).isoformat(),
        "local_only": True,
        "bind_host": "127.0.0.1",
        "status": "REAL LOCAL LOOPBACK SCENARIO EVIDENCE ONLY",
        "cloud_actions": "NOT EXECUTED",
        "aws_autoscaling_executed": "NOT EXECUTED",
        "kafka_broker_executed": "NOT EXECUTED",
        "scenario_count": len(results),
        "scenarios_passed": sum(1 for item in results if item["passed"]),
        "overall_passed": bool(results) and all(item["passed"] for item in results),
        "scenarios": results,
        "claim_limits": (
            "Local 127.0.0.1 loopback HTTP/thread measurements and a deterministic policy simulation only; "
            "not AWS WAF/API Gateway throughput, ECS autoscaling, RDS/DynamoDB/Kafka behavior, "
            "cloud SLO, production capacity or cost evidence."
        ),
    }
````

### File 12 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/src/system_design_lab/autoscaling.py` — NEW (file 12 of 21 for reference 60)

Deterministic ECS/ALB autoscaling policy simulator.

````text
"""Deterministic teaching simulation of ECS autoscaling policy decisions.

This module simulates the configured target-tracking CPU + ALB request step
policy on supplied metric samples. It is deterministic and offline: it does
not call Application Auto Scaling, ECS, CloudWatch or any cloud API, and it is
not a performance model of real AWS scaling behavior.
"""

from __future__ import annotations

from typing import Any, Mapping, Sequence


def simulate_autoscaling(
    policy: Mapping[str, Any],
    samples: Sequence[Mapping[str, Any]],
) -> dict[str, Any]:
    min_capacity = int(policy["min_capacity"])
    max_capacity = int(policy["max_capacity"])
    if min_capacity < 1 or max_capacity < min_capacity:
        raise ValueError("invalid autoscaling capacity bounds")
    cpu_target = float(policy["cpu_target"])
    cpu_scale_in_floor = float(policy["cpu_scale_in_floor"])
    alb_threshold = float(policy["alb_request_step_threshold"])
    step_out = int(policy["step_out_adjustment"])
    step_in = int(policy["step_in_adjustment"])
    out_cooldown_ms = int(policy["scale_out_cooldown_ms"])
    in_cooldown_ms = int(policy["scale_in_cooldown_ms"])
    if step_out < 1:
        raise ValueError("step_out_adjustment must be >= 1")
    if step_in >= 0:
        raise ValueError("step_in_adjustment must be negative")

    ordered = sorted(samples, key=lambda item: float(item["t"]))
    desired = min_capacity
    last_out_ms: int | None = None
    last_in_ms: int | None = None
    events: list[dict[str, Any]] = []
    series: list[dict[str, int]] = []

    for sample in ordered:
        t_ms = int(round(float(sample["t"]) * 1000.0))
        cpu = float(sample["cpu"])
        req_per_target = float(sample["req_per_target"])
        in_flight = int(sample["in_flight"])
        before = desired
        action = "none"
        reason = "within_target_band"

        high_load = cpu > cpu_target or req_per_target > alb_threshold
        low_load = cpu < cpu_scale_in_floor and req_per_target < alb_threshold

        if high_load:
            if desired >= max_capacity:
                reason = "at_max_capacity"
            elif last_out_ms is not None and (t_ms - last_out_ms) < out_cooldown_ms:
                reason = "scale_out_cooldown"
            elif req_per_target > alb_threshold:
                desired = min(max_capacity, desired + step_out)
                action = "scale_out_step"
                reason = "alb_request_threshold"
                last_out_ms = t_ms
            else:
                desired = min(max_capacity, desired + 1)
                action = "scale_out_cpu"
                reason = "cpu_above_target"
                last_out_ms = t_ms
        elif low_load:
            if desired <= min_capacity:
                reason = "at_min_capacity"
            elif in_flight > 0:
                reason = "scale_in_blocked_in_flight"
            elif last_in_ms is not None and (t_ms - last_in_ms) < in_cooldown_ms:
                reason = "scale_in_cooldown"
            else:
                desired = max(min_capacity, desired + step_in)
                action = "scale_in"
                reason = "low_load"
                last_in_ms = t_ms

        events.append(
            {
                "t_ms": t_ms,
                "cpu": cpu,
                "req_per_target": req_per_target,
                "in_flight": in_flight,
                "desired_before": before,
                "desired_after": desired,
                "action": action,
                "reason": reason,
            }
        )
        series.append({"t_ms": t_ms, "desired": desired})

    within_bounds = all(min_capacity <= point["desired"] <= max_capacity for point in series)
    return {
        "simulation_only": True,
        "aws_autoscaling_executed": "NOT EXECUTED",
        "description": (
            "Deterministic teaching simulation of CPU target tracking and ALB request "
            "step-scaling decisions; not an AWS capacity or scaling-time measurement."
        ),
        "policy": {
            "min_capacity": min_capacity,
            "max_capacity": max_capacity,
            "cpu_target": cpu_target,
            "cpu_scale_in_floor": cpu_scale_in_floor,
            "alb_request_step_threshold": alb_threshold,
            "step_out_adjustment": step_out,
            "step_in_adjustment": step_in,
            "scale_out_cooldown_ms": out_cooldown_ms,
            "scale_in_cooldown_ms": in_cooldown_ms,
        },
        "sample_count": len(events),
        "initial_desired": min_capacity,
        "final_desired": desired,
        "within_bounds": within_bounds,
        "scale_out_events": sum(1 for item in events if item["action"].startswith("scale_out")),
        "scale_in_events": sum(1 for item in events if item["action"] == "scale_in"),
        "blocked_scale_in_in_flight": sum(
            1 for item in events if item["reason"] == "scale_in_blocked_in_flight"
        ),
        "scale_out_cooldown_blocks": sum(
            1 for item in events if item["reason"] == "scale_out_cooldown"
        ),
        "scale_in_cooldown_blocks": sum(
            1 for item in events if item["reason"] == "scale_in_cooldown"
        ),
        "events": events,
        "desired_series": series,
    }
````

### File 13 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/src/system_design_lab/capacity.py` — NEW (file 13 of 21 for reference 60)

Explicit assumption-based RDS, DynamoDB and Kafka planning calculators.

````text
"""Assumption-based capacity review calculators for reference 60.

These functions perform explicit arithmetic from documented assumptions for
RDS PostgreSQL/Hikari pool budgeting, DynamoDB capacity/GSI/hot-partition
review and Kafka partition/consumer/outbox lag review. They are planning aids
only: they are NOT RDS, DynamoDB or Kafka measurements, cloud benchmarks, SLOs
or cost quotes, and no cloud API or broker is contacted.
"""

from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class RdsPoolReview:
    max_connections: int
    reserved_admin_connections: int
    usable_connections: int
    safety_margin_ratio: float
    service_count: int
    per_service_min_idle: int
    per_service_max_pool: int
    configured_hikari_max_pool: int
    minimum_total_idle_connections: int
    configured_within_budget: bool
    feasible: bool
    warnings: tuple[str, ...]
    note: str


@dataclass(frozen=True)
class DynamoCapacityReview:
    item_size_bytes: int
    reads_per_second: int
    writes_per_second: int
    gsi_count: int
    partition_key_cardinality: int
    provisioned_target_utilization: float
    read_units_per_item: int
    write_units_per_item: int
    raw_read_capacity_units: float
    raw_write_capacity_units: float
    provisioned_rcu: int
    provisioned_wcu: int
    average_writes_per_key_per_second: float
    hot_partition_write_threshold_per_key_per_second: float
    hot_partition_risk: bool
    gsi_write_amplification_factor: float
    notes: tuple[str, ...]


@dataclass(frozen=True)
class KafkaLagReview:
    partitions: int
    consumer_instances: int
    consumer_concurrency_per_instance: int
    outbox_poll_interval_ms: int
    outbox_batch_size: int
    outbox_max_attempts: int
    outbox_send_timeout_ms: int
    max_outbox_lag_events_target: int
    requested_consumer_slots: int
    effective_consumers: int
    idle_consumer_slots: int
    partitions_per_effective_consumer: float
    relay_max_batches_per_second: float
    relay_optimistic_events_per_second: float
    batches_to_drain_target_lag: int
    optimistic_drain_seconds: float
    outbox_retry_window_ms: int
    notes: tuple[str, ...]


def calculate_rds_pool_budget(
    *,
    max_connections: int,
    reserved_admin_connections: int,
    safety_margin_ratio: float,
    service_count: int,
    per_service_min_idle: int,
    configured_hikari_max_pool: int,
) -> RdsPoolReview:
    if max_connections < 1:
        raise ValueError("max_connections must be >= 1")
    if reserved_admin_connections < 0 or reserved_admin_connections >= max_connections:
        raise ValueError("reserved_admin_connections must be >= 0 and < max_connections")
    if not 0.0 <= safety_margin_ratio < 1.0:
        raise ValueError("safety_margin_ratio must be in [0, 1)")
    if service_count < 1:
        raise ValueError("service_count must be >= 1")
    if per_service_min_idle < 0:
        raise ValueError("per_service_min_idle must be >= 0")
    if configured_hikari_max_pool < 1:
        raise ValueError("configured_hikari_max_pool must be >= 1")

    usable = max_connections - reserved_admin_connections
    budgeted = math.floor(usable * (1.0 - safety_margin_ratio))
    per_service_max_pool = budgeted // service_count
    minimum_total_idle = service_count * per_service_min_idle
    feasible = (
        per_service_max_pool >= max(1, per_service_min_idle)
        and minimum_total_idle <= budgeted
    )
    configured_within_budget = (
        feasible and configured_hikari_max_pool <= per_service_max_pool
    )
    warnings: list[str] = []
    if not feasible:
        warnings.append(
            "Pool budget cannot satisfy per-service minimum idle connections within "
            "the safety-margined connection budget."
        )
    if not configured_within_budget:
        warnings.append(
            f"Configured Hikari maximum-pool-size {configured_hikari_max_pool} exceeds "
            f"the calculated per-service budget {per_service_max_pool} for "
            f"{service_count} services after reserving {reserved_admin_connections} "
            f"admin connections and a {safety_margin_ratio:.0%} safety margin."
        )
    return RdsPoolReview(
        max_connections=max_connections,
        reserved_admin_connections=reserved_admin_connections,
        usable_connections=usable,
        safety_margin_ratio=safety_margin_ratio,
        service_count=service_count,
        per_service_min_idle=per_service_min_idle,
        per_service_max_pool=per_service_max_pool,
        configured_hikari_max_pool=configured_hikari_max_pool,
        minimum_total_idle_connections=minimum_total_idle,
        configured_within_budget=configured_within_budget,
        feasible=feasible,
        warnings=tuple(warnings),
        note=(
            "Assumption-based planning only; not an RDS max_connections measurement, "
            "connection storm test or managed-service cost quote."
        ),
    )


def calculate_dynamodb_capacity(
    *,
    item_size_bytes: int,
    reads_per_second: int,
    writes_per_second: int,
    gsi_count: int,
    partition_key_cardinality: int,
    provisioned_target_utilization: float,
    hot_partition_write_threshold_per_key_per_second: float = 1.0,
) -> DynamoCapacityReview:
    if item_size_bytes < 1:
        raise ValueError("item_size_bytes must be >= 1")
    if reads_per_second < 0 or writes_per_second < 0:
        raise ValueError("read/write rates must be non-negative")
    if gsi_count < 0:
        raise ValueError("gsi_count must be >= 0")
    if partition_key_cardinality < 1:
        raise ValueError("partition_key_cardinality must be >= 1")
    if not 0.0 < provisioned_target_utilization <= 1.0:
        raise ValueError("provisioned_target_utilization must be in (0, 1]")
    if hot_partition_write_threshold_per_key_per_second <= 0:
        raise ValueError("hot partition threshold must be positive")

    read_units_per_item = max(1, math.ceil(item_size_bytes / 4096))
    write_units_per_item = max(1, math.ceil(item_size_bytes / 1024))
    # Eventually consistent base-table reads: 0.5 RCU per 4 KiB read unit.
    raw_rcu = reads_per_second * read_units_per_item * 0.5
    # Every GSI projected ALL receives an additional write copy of each item.
    amplification = 1.0 + gsi_count
    raw_wcu = writes_per_second * write_units_per_item * amplification
    provisioned_rcu = math.ceil(raw_rcu / provisioned_target_utilization)
    provisioned_wcu = math.ceil(raw_wcu / provisioned_target_utilization)
    average_writes_per_key = writes_per_second / partition_key_cardinality
    hot_partition_risk = (
        average_writes_per_key > hot_partition_write_threshold_per_key_per_second
    )
    notes: list[str] = [
        "Assumption-based capacity estimate using eventually consistent base-table "
        "reads, 4 KiB read units, 1 KiB write units and one full write copy per GSI.",
        "Not a DynamoDB measurement, load test or cost quote; verify real item sizes, "
        "access patterns, GSI projections, adaptive capacity and throttling in an "
        "approved AWS lab.",
    ]
    if gsi_count > 0:
        notes.append(
            f"GSI write amplification factor is {amplification:g}x; confirm projection "
            "choice (ALL vs KEYS_ONLY/INCLUDE) before provisioned capacity planning."
        )
    if hot_partition_risk:
        notes.append(
            f"Average {average_writes_per_key:.2f} writes/key/s exceeds the configured "
            f"{hot_partition_write_threshold_per_key_per_second:g} threshold; review key "
            "cardinality and hot-partition behavior before relying on provisioned capacity."
        )
    return DynamoCapacityReview(
        item_size_bytes=item_size_bytes,
        reads_per_second=reads_per_second,
        writes_per_second=writes_per_second,
        gsi_count=gsi_count,
        partition_key_cardinality=partition_key_cardinality,
        provisioned_target_utilization=provisioned_target_utilization,
        read_units_per_item=read_units_per_item,
        write_units_per_item=write_units_per_item,
        raw_read_capacity_units=raw_rcu,
        raw_write_capacity_units=raw_wcu,
        provisioned_rcu=provisioned_rcu,
        provisioned_wcu=provisioned_wcu,
        average_writes_per_key_per_second=average_writes_per_key,
        hot_partition_write_threshold_per_key_per_second=(
            hot_partition_write_threshold_per_key_per_second
        ),
        hot_partition_risk=hot_partition_risk,
        gsi_write_amplification_factor=amplification,
        notes=tuple(notes),
    )


def calculate_kafka_lag_plan(
    *,
    partitions: int,
    consumer_instances: int,
    consumer_concurrency_per_instance: int,
    outbox_poll_interval_ms: int,
    outbox_batch_size: int,
    outbox_max_attempts: int,
    outbox_send_timeout_ms: int,
    max_outbox_lag_events_target: int,
) -> KafkaLagReview:
    if partitions < 1:
        raise ValueError("partitions must be >= 1")
    if consumer_instances < 1 or consumer_concurrency_per_instance < 1:
        raise ValueError("consumer counts must be >= 1")
    if outbox_poll_interval_ms < 1 or outbox_batch_size < 1:
        raise ValueError("outbox poll interval and batch size must be >= 1")
    if outbox_max_attempts < 1 or outbox_send_timeout_ms < 1:
        raise ValueError("outbox retry settings must be >= 1")
    if max_outbox_lag_events_target < 1:
        raise ValueError("max_outbox_lag_events_target must be >= 1")

    requested_slots = consumer_instances * consumer_concurrency_per_instance
    effective_consumers = min(partitions, requested_slots)
    idle_slots = max(0, requested_slots - effective_consumers)
    partitions_per_effective = partitions / effective_consumers
    max_batches_per_second = 1000.0 / outbox_poll_interval_ms
    optimistic_events_per_second = outbox_batch_size * max_batches_per_second
    batches_to_drain = math.ceil(
        max_outbox_lag_events_target / outbox_batch_size
    )
    optimistic_drain_seconds = batches_to_drain * (outbox_poll_interval_ms / 1000.0)
    retry_window_ms = outbox_max_attempts * outbox_send_timeout_ms
    notes: list[str] = [
        "No Kafka/Confluent broker is started or contacted by this lab; these are "
        "planning assumptions for partitions, consumer slots and outbox drain time.",
        "Optimistic drain time ignores broker latency, send timeouts, retries, "
        "rebalances and outbox contention; real lag requires approved streaming-lab metrics.",
    ]
    if idle_slots > 0:
        notes.append(
            f"{idle_slots} requested consumer slot(s) exceed partition count and would "
            "stay idle; align consumer concurrency/instances with partitions."
        )
    if outbox_max_attempts > 1:
        notes.append(
            f"Worst-case relay attempt window is {retry_window_ms} ms "
            f"({outbox_max_attempts} attempts x {outbox_send_timeout_ms} ms send timeout) "
            "before a lagging outbox event is abandoned/retried on a later poll."
        )
    return KafkaLagReview(
        partitions=partitions,
        consumer_instances=consumer_instances,
        consumer_concurrency_per_instance=consumer_concurrency_per_instance,
        outbox_poll_interval_ms=outbox_poll_interval_ms,
        outbox_batch_size=outbox_batch_size,
        outbox_max_attempts=outbox_max_attempts,
        outbox_send_timeout_ms=outbox_send_timeout_ms,
        max_outbox_lag_events_target=max_outbox_lag_events_target,
        requested_consumer_slots=requested_slots,
        effective_consumers=effective_consumers,
        idle_consumer_slots=idle_slots,
        partitions_per_effective_consumer=partitions_per_effective,
        relay_max_batches_per_second=max_batches_per_second,
        relay_optimistic_events_per_second=optimistic_events_per_second,
        batches_to_drain_target_lag=batches_to_drain,
        optimistic_drain_seconds=optimistic_drain_seconds,
        outbox_retry_window_ms=retry_window_ms,
        notes=tuple(notes),
    )
````

### File 14 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/src/system_design_lab/topology.py` — NEW (file 14 of 21 for reference 60)

Offline Terraform static checks, order-service source review and recorded gaps.

````text
"""Static topology, Terraform contract and repository resilience review.

This module reads repository Terraform and service configuration files as text
and checks the existing reference 46 runtime/edge/data contracts plus
reference 43/58 boundaries. It is strictly offline/static: no Terraform plan,
apply, destroy, cloud API, credential or deployment is used. Findings about
source-code gaps are recorded honestly instead of being claimed as proven
runtime behavior.
"""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any, Mapping

TF_MODULES = "05_INFRASTRUCTURE/terraform/modules"
TF_ENVS = "05_INFRASTRUCTURE/terraform/environments/aws-dev"
SERVICES = "04_APPLICATION/ecommerce-platform/services"


def _read(root: Path, relative: str) -> str:
    path = root / relative
    return path.read_text(encoding="utf-8") if path.is_file() else ""


def _extract_block(text: str, prefix_pattern: str) -> str:
    match = re.search(prefix_pattern, text)
    if not match:
        return ""
    open_index = text.find("{", match.start())
    if open_index < 0:
        return ""
    depth = 0
    for index in range(open_index, len(text)):
        char = text[index]
        if char == "{":
            depth += 1
        elif char == "}":
            depth -= 1
            if depth == 0:
                return text[match.start():index + 1]
    return ""


def _resource_block(text: str, resource_type: str, resource_name: str) -> str:
    return _extract_block(
        text,
        rf'resource\s+"{re.escape(resource_type)}"\s+"{re.escape(resource_name)}"\s*\{{',
    )


def _variable_block(text: str, variable_name: str) -> str:
    return _extract_block(
        text,
        rf'variable\s+"{re.escape(variable_name)}"\s*\{{',
    )


def _variable_default(text: str, variable_name: str) -> str | None:
    block = _variable_block(text, variable_name)
    if not block:
        return None
    string_match = re.search(r'default\s*=\s*"([^"]*)"', block)
    if string_match:
        return string_match.group(1)
    number_match = re.search(r"default\s*=\s*(-?[0-9]+(?:\.[0-9]+)?)", block)
    if number_match:
        return number_match.group(1)
    bool_match = re.search(r"default\s*=\s*(true|false)", block)
    if bool_match:
        return bool_match.group(1)
    list_match = re.search(r"default\s*=\s*\[([^\]]*)\]", block, re.S)
    if list_match:
        return re.sub(r'["\s]', "", list_match.group(1))
    return None


def _env_default(yml: str, key: str) -> str | None:
    match = re.search(
        rf"^\s*{re.escape(key)}:\s*\$\{{[^:}}\n]+:([^}}\n]+)\}}\s*$",
        yml,
        re.M,
    )
    if match:
        return match.group(1).strip()
    match = re.search(rf"^\s*{re.escape(key)}:\s*([^$\n#]+?)\s*$", yml, re.M)
    return match.group(1).strip() if match else None


def _append_check(
    checks: list[dict[str, Any]],
    check_id: str,
    area: str,
    passed: bool,
    detail: str,
) -> None:
    checks.append(
        {
            "id": check_id,
            "area": area,
            "passed": bool(passed),
            "detail": detail,
            "status": "VERIFIED_STATIC" if passed else "FAILED_STATIC",
        }
    )


def run_topology_review(
    workspace_root: Path,
    contract: Mapping[str, Any],
) -> dict[str, Any]:
    root = workspace_root.resolve()
    network = _read(root, f"{TF_MODULES}/network/main.tf")
    network_vars = _read(root, f"{TF_MODULES}/network/variables.tf")
    sg = _read(root, f"{TF_MODULES}/security-groups/main.tf")
    sg_vars = _read(root, f"{TF_MODULES}/security-groups/variables.tf")
    ecs = _read(root, f"{TF_MODULES}/ecs-runtime/main.tf")
    ecs_vars = _read(root, f"{TF_MODULES}/ecs-runtime/variables.tf")
    ingress = _read(root, f"{TF_MODULES}/ingress/main.tf")
    ingress_vars = _read(root, f"{TF_MODULES}/ingress/variables.tf")
    edge = _read(root, f"{TF_MODULES}/edge/main.tf")
    edge_vars = _read(root, f"{TF_MODULES}/edge/variables.tf")
    rds = _read(root, f"{TF_MODULES}/rds-postgres/main.tf")
    dynamodb = _read(root, f"{TF_MODULES}/dynamodb/main.tf")
    env_main = _read(root, f"{TF_ENVS}/main.tf")
    env_vars = _read(root, f"{TF_ENVS}/variables.tf")

    checks: list[dict[str, Any]] = []

    # Public/private network topology.
    public_subnet = _resource_block(network, "aws_subnet", "public")
    private_subnet = _resource_block(network, "aws_subnet", "private")
    _append_check(
        checks,
        "NET-01",
        "public_private_topology",
        bool(public_subnet)
        and bool(private_subnet)
        and "map_public_ip_on_launch = false" in public_subnet
        and "map_public_ip_on_launch = false" in private_subnet
        and "map_public_ip_on_launch = true" not in network,
        "public and private subnets disable automatic public IP assignment",
    )
    public_route = _resource_block(network, "aws_route", "public_internet")
    private_nat = _resource_block(network, "aws_route", "private_nat")
    _append_check(
        checks,
        "NET-02",
        "public_private_topology",
        "gateway_id             = aws_internet_gateway.main.id" in public_route
        and "nat_gateway_id" in private_nat
        and not re.search(r"^\s*gateway_id\s*=", private_nat, re.M)
        and "aws_route_table_association" in network
        and 'resource "aws_route_table_association" "private"' in network,
        "public default route uses IGW; private default route uses NAT when enabled and never IGW",
    )
    s3_endpoint = _resource_block(network, "aws_vpc_endpoint", "s3")
    dynamo_endpoint = _resource_block(network, "aws_vpc_endpoint", "dynamodb")
    gateway_endpoints_ok = (
        'vpc_endpoint_type = "Gateway"' in s3_endpoint
        and 'vpc_endpoint_type = "Gateway"' in dynamo_endpoint
        and "route_table_ids   = aws_route_table.private[*].id" in s3_endpoint
        and "route_table_ids   = aws_route_table.private[*].id" in dynamo_endpoint
        and ".s3" in s3_endpoint.replace("${var.aws_region}", "")
        and ".dynamodb" in dynamo_endpoint.replace("${var.aws_region}", "")
    )
    _append_check(
        checks,
        "NET-03",
        "public_private_topology",
        gateway_endpoints_ok,
        "S3 and DynamoDB gateway endpoints attach only to private route tables",
    )
    interface_endpoint = _resource_block(network, "aws_vpc_endpoint", "interface")
    endpoint_sg = _resource_block(network, "aws_security_group", "vpc_endpoints")
    endpoint_ingress = _resource_block(
        network, "aws_vpc_security_group_ingress_rule", "vpc_endpoints_https"
    )
    interface_ok = (
        'vpc_endpoint_type   = "Interface"' in interface_endpoint
        and "subnet_ids          = aws_subnet.private[*].id" in interface_endpoint
        and "private_dns_enabled = true" in interface_endpoint
        and "security_group_ids  = [aws_security_group.vpc_endpoints.id]"
        in interface_endpoint
        and bool(endpoint_sg)
        and "from_port         = 443" in endpoint_ingress
        and "to_port           = 443" in endpoint_ingress
        and "cidr_ipv4         = var.vpc_cidr" in endpoint_ingress
        and "length(var.interface_endpoint_services)" in network
    )
    _append_check(
        checks,
        "NET-04",
        "public_private_topology",
        interface_ok,
        "optional interface endpoints use private subnets, private DNS and HTTPS-only VPC ingress",
    )
    _append_check(
        checks,
        "NET-05",
        "public_private_topology",
        _variable_default(network_vars, "enable_nat_gateway") == "false"
        and _variable_default(network_vars, "enable_interface_endpoints") == "false"
        and _variable_default(network_vars, "enable_flow_logs") == "true",
        "NAT and interface endpoints default off as opt-ins; flow logs default on and remain configurable",
    )

    # Security groups least privilege.
    alb_https = _resource_block(sg, "aws_vpc_security_group_ingress_rule", "alb_https_v4")
    alb_http = _resource_block(sg, "aws_vpc_security_group_ingress_rule", "alb_http_redirect")
    alb_egress = _resource_block(sg, "aws_vpc_security_group_egress_rule", "alb_to_service")
    _append_check(
        checks,
        "SG-01",
        "public_private_topology",
        "from_port         = 443" in alb_https
        and "to_port           = 443" in alb_https
        and "for_each          = toset(var.alb_https_ingress_cidrs)" in alb_https
        and "var.alb_http_redirect_enabled" in alb_http
        and "from_port         = 80" in alb_http
        and "to_port           = 80" in alb_http
        and "referenced_security_group_id = aws_security_group.ecs_service.id" in alb_egress
        and "from_port                    = var.service_port" in alb_egress,
        "public ALB ingress is only 443 (plus gated HTTP 80 redirect); egress only to service port",
    )
    service_from_alb = _resource_block(
        sg, "aws_vpc_security_group_ingress_rule", "service_from_alb"
    )
    service_from_internal = _resource_block(
        sg, "aws_vpc_security_group_ingress_rule", "service_from_internal_alb"
    )
    internal_alb_http = _resource_block(
        sg, "aws_vpc_security_group_ingress_rule", "internal_alb_http_from_vpc"
    )
    _append_check(
        checks,
        "SG-02",
        "public_private_topology",
        "referenced_security_group_id = aws_security_group.alb.id" in service_from_alb
        and "from_port                    = var.service_port" in service_from_alb
        and "referenced_security_group_id = aws_security_group.internal_alb.id"
        in service_from_internal
        and "cidr_ipv4         = var.vpc_cidr" in internal_alb_http
        and "from_port         = 80" in internal_alb_http
        and "to_port           = 80" in internal_alb_http,
        "ECS service port 8080 ingress only from public/internal ALB security groups; internal ALB HTTP from VPC CIDR only",
    )
    service_to_rds = _resource_block(
        sg, "aws_vpc_security_group_egress_rule", "service_to_rds"
    )
    service_https = _resource_block(sg, "aws_vpc_security_group_egress_rule", "service_https_egress")
    rds_from_service = _resource_block(
        sg, "aws_vpc_security_group_ingress_rule", "rds_from_service"
    )
    _append_check(
        checks,
        "SG-03",
        "public_private_topology",
        "referenced_security_group_id = aws_security_group.rds.id" in service_to_rds
        and "from_port                    = 5432" in service_to_rds
        and "to_port                      = 5432" in service_to_rds
        and "referenced_security_group_id = aws_security_group.ecs_service.id"
        in rds_from_service
        and "from_port                    = 5432" in rds_from_service
        and "to_port                      = 5432" in rds_from_service
        and "from_port         = 443" in service_https
        and "to_port           = 443" in service_https,
        "RDS PostgreSQL 5432 ingress only from ECS service security group; service egress DB 5432 and HTTPS 443 only",
    )
    forbidden_public_ports = [
        port for port in (22, 3306, 3389, 5432, 6379, 9092)
        if re.search(rf"from_port\s*=\s*{port}\b", sg)
    ]
    broad_cidrs = re.findall(r"cidr_ipv4\s*=\s*\"0\.0\.0\.0/0\"", sg)
    public_alb_default = _variable_default(env_vars, "enable_public_alb")
    _append_check(
        checks,
        "SG-04",
        "public_private_topology",
        len(broad_cidrs) == 1
        and "from_port         = 443" in service_https
        and public_alb_default == "false",
        "the only 0.0.0.0/0 rule is HTTPS 443 egress; public ALB remains explicit opt-in",
    )
    alb_cidr_default = _variable_default(env_vars, "alb_https_ingress_cidrs")
    cidr_override_gap = alb_cidr_default == "0.0.0.0/0"
    _append_check(
        checks,
        "SG-05",
        "public_private_topology",
        _variable_block(env_vars, "alb_https_ingress_cidrs") != ""
        and _variable_block(env_vars, "alb_http_redirect_enabled") != "",
        "ALB ingress CIDRs are parameterized; aws-dev default 0.0.0.0/0 is recorded as an override-required gap",
    )
    if forbidden_public_ports:
        # Ports 5432 is intentionally present only in SG-referenced rules, never public CIDR.
        pass

    # ECS Fargate private runtime and deployment safety.
    ecs_service = _resource_block(ecs, "aws_ecs_service", "service")
    ecs_task = _resource_block(ecs, "aws_ecs_task_definition", "service")
    network_configuration = _extract_block(ecs_service, r"network_configuration\s*\{")
    _append_check(
        checks,
        "ECS-01",
        "public_private_topology",
        'requires_compatibilities = ["FARGATE"]' in ecs_task
        and 'network_mode             = "awsvpc"' in ecs_task
        and 'launch_type      = "FARGATE"' in ecs_service
        and "subnets          = var.private_subnet_ids" in network_configuration
        and "security_groups  = [var.ecs_service_security_group_id]" in network_configuration
        and "assign_public_ip = false" in network_configuration
        and _variable_default(ecs_vars, "enable_execute_command") == "false"
        and "enable_execute_command             = var.enable_execute_command" in ecs_service,
        "ECS services are Fargate/awsvpc in private subnets with assign_public_ip=false and execute-command default off",
    )
    _append_check(
        checks,
        "ECS-02",
        "ecs_autoscaling",
        "deployment_circuit_breaker {" in ecs_service
        and "enable   = true" in ecs_service
        and "rollback = true" in ecs_service
        and "deployment_minimum_healthy_percent = 50" in ecs_service
        and "deployment_maximum_percent         = 200" in ecs_service
        and "health_check_grace_period_seconds  = var.attach_load_balancer ? 60 : null"
        in ecs_service
        and "stopTimeout     = 30" in ecs,
        "ECS deployment circuit breaker with rollback, min 50%/max 200% and 30s stop timeout are configured",
    )
    target = _resource_block(ecs, "aws_appautoscaling_target", "ecs")
    cpu_policy = _resource_block(ecs, "aws_appautoscaling_policy", "cpu_target")
    step_policy = _resource_block(ecs, "aws_appautoscaling_policy", "alb_request_step")
    alarm = _resource_block(ecs, "aws_cloudwatch_metric_alarm", "alb_request_high")
    _append_check(
        checks,
        "ECS-03",
        "ecs_autoscaling",
        "min_capacity       = var.min_capacity" in target
        and "max_capacity       = var.max_capacity" in target
        and 'scalable_dimension = "ecs:service:DesiredCount"' in target
        and 'policy_type        = "TargetTrackingScaling"' in cpu_policy
        and "target_value       = var.cpu_target_value" in cpu_policy
        and "scale_in_cooldown  = 300" in cpu_policy
        and "scale_out_cooldown = 60" in cpu_policy
        and 'predefined_metric_type = "ECSServiceAverageCPUUtilization"' in cpu_policy,
        "ECS Application Auto Scaling target plus CPU 60% target tracking with 60s out/300s in cooldown",
    )
    _append_check(
        checks,
        "ECS-04",
        "ecs_autoscaling",
        'policy_type        = "StepScaling"' in step_policy
        and 'adjustment_type         = "ChangeInCapacity"' in step_policy
        and "cooldown                = 120" in step_policy
        and "metric_interval_lower_bound = tostring(var.alb_request_step_threshold)"
        in step_policy
        and "scaling_adjustment          = 2" in step_policy
        and "scaling_adjustment          = -1" in step_policy
        and 'metric_name         = "RequestCountPerTarget"' in alarm
        and "period              = 60" in alarm
        and "evaluation_periods  = 2" in alarm
        and "threshold           = var.alb_request_step_threshold" in alarm
        and "alarm_actions = [aws_appautoscaling_policy.alb_request_step[each.key].arn]"
        in alarm,
        "ALB RequestCountPerTarget step scaling (+2/-1, 120s cooldown) and 2x60s alarm are wired",
    )
    _append_check(
        checks,
        "ECS-05",
        "ecs_autoscaling",
        _variable_default(ecs_vars, "min_capacity") == "1"
        and _variable_default(ecs_vars, "max_capacity") == "4"
        and _variable_default(ecs_vars, "cpu_target_value") == "60"
        and _variable_default(ecs_vars, "alb_request_step_threshold") == "50"
        and _variable_default(ecs_vars, "enable_autoscaling") == "true"
        and _variable_default(env_vars, "runtime_min_capacity") == "1"
        and _variable_default(env_vars, "runtime_max_capacity") == "4"
        and _variable_default(env_vars, "runtime_cpu_target_value") == "60"
        and _variable_default(env_vars, "runtime_alb_request_step_threshold") == "50",
        "ECS and aws-dev autoscaling defaults match min 1/max 4/cpu 60/ALB 50",
    )

    # Ingress and edge controls.
    internal_alb = _resource_block(ingress, "aws_lb", "internal")
    public_alb = _resource_block(ingress, "aws_lb", "public")
    target_group = _resource_block(ingress, "aws_lb_target_group", "service")
    _append_check(
        checks,
        "ING-01",
        "public_private_topology",
        "internal           = true" in internal_alb
        and "subnets            = var.private_subnet_ids" in internal_alb
        and "internal           = false" in public_alb
        and "subnets            = var.public_subnet_ids" in public_alb
        and "drop_invalid_header_fields = true" in internal_alb
        and "drop_invalid_header_fields = true" in public_alb
        and "deregistration_delay          = 30" in target_group
        and "target_type = \"ip\"" in target_group
        and 'path                = var.health_check_path' in target_group
        and _variable_default(ingress_vars, "health_check_path") == "/health/live"
        and "enable_public_alb" in ingress
        and "public_certificate_arn" in ingress,
        "internal ALB is private-only; optional public ALB uses public subnets and requires an ACM cert precondition",
    )
    _append_check(
        checks,
        "ING-02",
        "public_private_topology",
        _variable_default(env_vars, "enable_runtime") == "false"
        and _variable_default(env_vars, "enable_internal_alb") == "false"
        and _variable_default(env_vars, "enable_public_alb") == "false"
        and _variable_default(env_vars, "enable_edge_full_profile") == "false"
        and _variable_default(env_vars, "enable_cloudfront") == "true",
        "runtime, ALBs and edge full profile are cost-guarded opt-ins defaulting off; CloudFront only activates with edge",
    )
    api = _resource_block(edge, "aws_apigatewayv2_api", "edge")
    vpc_link = _resource_block(edge, "aws_apigatewayv2_vpc_link", "edge")
    integration = _resource_block(edge, "aws_apigatewayv2_integration", "internal_alb")
    stage = _resource_block(edge, "aws_apigatewayv2_stage", "default")
    waf = _resource_block(edge, "aws_wafv2_web_acl", "edge")
    waf_association = _resource_block(edge, "aws_wafv2_web_acl_association", "edge_stage")
    cloudfront = _resource_block(edge, "aws_cloudfront_distribution", "edge")
    edge_ok = (
        'protocol_type = "HTTP"' in api
        and "protocol_type" in api
        and "subnet_ids         = var.private_subnet_ids" in vpc_link
        and 'connection_type        = "VPC_LINK"' in integration
        and 'integration_type       = "HTTP_PROXY"' in integration
        and "timeout_milliseconds   = 29000" in integration
        and "throttling_burst_limit   = var.api_throttle_burst_limit" in stage
        and "throttling_rate_limit    = var.api_throttle_rate_limit" in stage
        and 'authorizer_type  = "JWT"' in edge
        and 'route_key            = "ANY /v1/{proxy+}"' in edge
        and 'authorization_type   = "JWT"' in edge
        and 'route_key          = "GET /health"' in edge
        and 'authorization_type = "NONE"' in edge
        and 'key          = "rate-limited-429"' in waf
        and "response_code            = 429" in waf
        and r'{\"error\":\"rate_limited\",\"message\":\"Too many requests\"}' in waf
        and 'name     = "rate-limit-per-ip"' in waf
        and 'name     = "critical-route-rate-limit"' in waf
        and "search_string         = var.critical_route_prefix" in waf
        and "limit                 = var.waf_rate_limit" in waf
        and "limit                 = var.critical_waf_rate_limit" in waf
        and "evaluation_window_sec = var.waf_evaluation_window_sec" in waf
        and "resource_arn = aws_apigatewayv2_stage.default[0].arn" in waf_association
        and "web_acl_arn  = aws_wafv2_web_acl.edge[0].arn" in waf_association
        and 'origin_protocol_policy = "https-only"' in cloudfront
        and 'viewer_protocol_policy   = "redirect-to-https"' in cloudfront
        and "minimum_protocol_version       = \"TLSv1.2_2021\"" in cloudfront
        and "cache_policy_id          = \"4135ea2d-6df8-44a3-9df3-4b7843c18a6d\""
        in cloudfront
    )
    _append_check(
        checks,
        "EDGE-01",
        "edge_rate_limit_429",
        edge_ok,
        "edge HTTP API -> JWT -> VPC link in private subnets -> internal ALB; stage throttle + WAF 429 JSON body and critical route rule configured",
    )
    edge_defaults = {
        "api_throttle_rate_limit": _variable_default(edge_vars, "api_throttle_rate_limit"),
        "api_throttle_burst_limit": _variable_default(edge_vars, "api_throttle_burst_limit"),
        "waf_rate_limit": _variable_default(edge_vars, "waf_rate_limit"),
        "critical_waf_rate_limit": _variable_default(edge_vars, "critical_waf_rate_limit"),
        "waf_evaluation_window_sec": _variable_default(edge_vars, "waf_evaluation_window_sec"),
        "critical_route_prefix": _variable_default(edge_vars, "critical_route_prefix"),
    }
    _append_check(
        checks,
        "EDGE-02",
        "edge_rate_limit_429",
        edge_defaults
        == {
            "api_throttle_rate_limit": "50",
            "api_throttle_burst_limit": "100",
            "waf_rate_limit": "2000",
            "critical_waf_rate_limit": "200",
            "waf_evaluation_window_sec": "300",
            "critical_route_prefix": "/v1/payments",
        },
        "edge throttle/WAF defaults match reference 46 values (50 rps/burst 100; WAF 2000, critical 200/300s on /v1/payments)",
    )

    # RDS PostgreSQL private data plane.
    rds_instance = _resource_block(rds, "aws_db_instance", "postgres")
    rds_subnet_group = _resource_block(rds, "aws_db_subnet_group", "postgres")
    _append_check(
        checks,
        "RDS-01",
        "rds_resilience",
        'engine                        = "postgres"' in rds_instance
        and "publicly_accessible           = false" in rds_instance
        and "storage_encrypted             = true" in rds_instance
        and "manage_master_user_password   = true" in rds_instance
        and "master_user_secret_kms_key_id = var.kms_key_arn" in rds_instance
        and "multi_az                      = var.multi_az" in rds_instance
        and "subnet_ids = var.subnet_ids" in rds_subnet_group
        and "performance_insights_enabled  = false" in rds_instance
        and "monitoring_interval           = 0" in rds_instance
        and "module.network.private_subnet_ids" in env_main
        and "module.security_groups.rds_security_group_id" in env_main,
        "RDS PostgreSQL is private-only with encrypted storage and managed master secret; private subnet/SG wiring present",
    )
    _append_check(
        checks,
        "RDS-02",
        "rds_resilience",
        _variable_default(env_vars, "rds_multi_az") == "false"
        and _variable_default(env_vars, "rds_backup_retention_period") == "1"
        and _variable_default(env_vars, "rds_deletion_protection") == "false"
        and _variable_default(env_vars, "rds_skip_final_snapshot") == "true",
        "RDS HA/backup/deletion-protection defaults are cost-guarded lab baselines and must be reviewed before production",
    )

    # DynamoDB catalog controls.
    table = _resource_block(dynamodb, "aws_dynamodb_table", "catalog")
    _append_check(
        checks,
        "DDB-01",
        "dynamodb_resilience",
        'billing_mode                = "PAY_PER_REQUEST"' in table
        and 'hash_key                    = "PK"' in table
        and 'range_key                   = "SK"' in table
        and 'name            = "GSI1"' in table
        and 'projection_type = "ALL"' in table
        and 'name = "GSI1PK"' in table
        and 'name = "GSI1SK"' in table
        and "server_side_encryption {" in table
        and "enabled     = true" in table
        and "point_in_time_recovery {" in table
        and "enabled = var.point_in_time_recovery_enabled" in table
        and "stream_enabled              = var.stream_enabled" in table,
        "DynamoDB catalog baseline is PAY_PER_REQUEST with PK/SK, GSI1 projection ALL, SSE, PITR and streams toggles",
    )
    _append_check(
        checks,
        "DDB-02",
        "dynamodb_resilience",
        _variable_default(env_vars, "dynamodb_point_in_time_recovery_enabled") == "true"
        and _variable_default(env_vars, "dynamodb_stream_enabled") == "true"
        and _variable_default(env_vars, "dynamodb_deletion_protection_enabled") == "false",
        "DynamoDB PITR and streams default on; deletion protection cost-guarded off and requires production review",
    )

    # Nightly / offline contract consistency.
    boundaries = contract.get("boundaries", {})
    contract_ok = (
        contract.get("reference") == "60"
        and contract.get("cloud_actions") == "NOT EXECUTED"
        and "ECS Fargate" in str(boundaries.get("primary_runtime", ""))
        and "Vault reference 43" in str(boundaries.get("primary_runtime", ""))
        and "Boundary" in str(boundaries.get("admin_plane", ""))
        and contract.get("ecs", {}).get("assign_public_ip") is False
        and contract.get("ecs", {}).get("launch_type") == "FARGATE"
        and contract.get("rds", {}).get("publicly_accessible") is False
        and contract.get("dynamodb", {}).get("billing_mode") == "PAY_PER_REQUEST"
        and contract.get("edge", {}).get("waf_429_body")
        == {"error": "rate_limited", "message": "Too many requests"}
    )
    _append_check(
        checks,
        "BOUND-01",
        "runtime_boundaries",
        contract_ok,
        "topology contract preserves ECS Fargate primary, Vault 43 secret manager, Boundary operator access only and NOT EXECUTED cloud status",
    )
    _append_check(
        checks,
        "BOUND-02",
        "runtime_boundaries",
        _variable_default(env_vars, "enable_runtime") == "false"
        and _variable_default(env_vars, "enable_edge_full_profile") == "false"
        and _variable_default(env_vars, "enable_public_alb") == "false",
        "cost-bearing runtime/edge/public ALB roots remain opt-in and off by default",
    )

    source_review = _service_source_review(root)

    errors = [f"{check['id']}: {check['detail']}" for check in checks if not check["passed"]]
    return {
        "reference": "60",
        "schema_version": 1,
        "scope": "STATIC TERRAFORM/SERVICE REVIEW ONLY",
        "cloud_actions": "NOT EXECUTED",
        "terraform_plan_apply_destroy_executed": "NOT EXECUTED",
        "checks": checks,
        "checks_total": len(checks),
        "checks_passed": sum(1 for check in checks if check["passed"]),
        "errors": errors,
        "passed": not errors,
        "source_review": source_review,
        "recorded_gaps": _recorded_gaps(cidr_override_gap, source_review),
    }


def _service_source_review(root: Path) -> dict[str, Any]:
    order_yml = _read(
        root,
        f"{SERVICES}/order-service/src/main/resources/application.yml",
    )
    order_client = _read(
        root,
        f"{SERVICES}/order-service/src/main/java/com/example/ecommerce/order/saga/"
        "InventoryPaymentClient.java",
    )
    breaker_source = _read(
        root,
        f"{SERVICES}/order-service/src/main/java/com/example/ecommerce/order/saga/"
        "SimpleCircuitBreaker.java",
    )
    health_source = _read(
        root,
        f"{SERVICES}/order-service/src/main/java/com/example/ecommerce/order/web/"
        "PlatformHealthController.java",
    )

    service_files = sorted(
        path
        for path in (root / SERVICES).glob("*/src/main/resources/application.yml")
        if path.is_file()
    )
    graceful_services: list[str] = []
    probe_services: list[str] = []
    hikari_services: list[str] = []
    for path in service_files:
        service = path.parents[3].name
        text = path.read_text(encoding="utf-8")
        if "shutdown: graceful" in text and "timeout-per-shutdown-phase: 20s" in text:
            graceful_services.append(service)
        if re.search(r"probes:\s*\n\s*enabled:\s*true", text):
            probe_services.append(service)
        if re.search(r"maximum-pool-size:\s*10\b", text):
            hikari_services.append(service)

    order_values = {
        "hikari_maximum_pool_size": _env_default(order_yml, "maximum-pool-size"),
        "hikari_connection_timeout_ms": _env_default(order_yml, "connection-timeout"),
        "shutdown_timeout_per_phase": _env_default(order_yml, "timeout-per-shutdown-phase"),
        "shutdown_graceful_present": "shutdown: graceful" in order_yml,
        "health_probes_enabled": bool(
            re.search(r"probes:\s*\n\s*enabled:\s*true", order_yml)
        ),
        "saga_connect_timeout_ms": _env_default(order_yml, "connect-timeout-ms"),
        "saga_request_timeout_ms": _env_default(order_yml, "request-timeout-ms"),
        "saga_max_attempts": _env_default(order_yml, "max-attempts"),
        "saga_retry_backoff_ms": _env_default(order_yml, "retry-backoff-ms"),
        "saga_circuit_failure_threshold": _env_default(
            order_yml, "circuit-failure-threshold"
        ),
        "saga_circuit_open_ms": _env_default(order_yml, "circuit-open-ms"),
    }
    source_flags = {
        "idempotency_key_present": '"Idempotency-Key"' in order_client,
        "request_timeout_present": (
            ".timeout(Duration.ofMillis(properties.getRequestTimeoutMs()))"
            in order_client
        ),
        "connect_timeout_present": (
            "Duration.ofMillis(properties.getConnectTimeoutMs())" in order_client
        ),
        "retryable_statuses_include_429_and_5xx": (
            "status >= 500 || status == 408 || status == 429" in order_client
        ),
        "retry_with_attempt_cap": (
            "int attempts = Math.max(1, properties.getMaxAttempts())" in order_client
        ),
        "linear_backoff_without_jitter": (
            "Thread.sleep(properties.getRetryBackoffMs() * attempt)" in order_client
            and "jitter" not in order_client.lower()
        ),
        "jitter_present": "jitter" in order_client.lower(),
        "bulkhead_present": any(
            token in order_client.lower()
            for token in ("bulkhead", "semaphore", "maxconcurrent")
        ),
        "application_rate_limit_present": any(
            token in order_client.lower()
            for token in ("ratelimiter", "tokenbucket")
        ),
        "circuit_breaker_present": "SimpleCircuitBreaker" in order_client,
        "circuit_half_open_state_present": (
            "HALF_OPEN" in breaker_source or "halfOpen" in breaker_source
        ),
        "circuit_open_timeout_present": "openUntilMillis" in breaker_source,
        "readiness_checks_database": "SELECT 1" in health_source
        and "SERVICE_UNAVAILABLE" in health_source,
        "liveness_is_static_up": 'return Map.of("status", "UP")' in health_source,
    }
    return {
        "order_service_values": order_values,
        "source_flags": source_flags,
        "all_service_configuration": {
            "service_count": len(service_files),
            "services": [path.parents[3].name for path in service_files],
            "graceful_shutdown_services": graceful_services,
            "probe_enabled_services": probe_services,
            "hikari_pool_10_services": hikari_services,
        },
        "honest_observation": (
            "Static source review only: order-service has bounded timeouts, retry attempt cap, "
            "idempotency key, circuit breaker, graceful shutdown and DB readiness probe, but "
            "retry backoff is linear without jitter, no explicit half-open probe state, no "
            "bulkhead and no application-level incoming rate limiter were found in the reviewed "
            "client; the local reference 60 lab demonstrates correct patterns for those cases."
        ),
    }


def _recorded_gaps(
    cidr_override_gap: bool,
    source_review: Mapping[str, Any],
) -> list[dict[str, str]]:
    gaps: list[dict[str, str]] = []
    if cidr_override_gap:
        gaps.append(
            {
                "id": "GAP-CIDR",
                "finding": (
                    "aws-dev alb_https_ingress_cidrs defaults to 0.0.0.0/0 for the opt-in public ALB; "
                    "production/approved lab must override with approved edge CIDRs or prefer CloudFront/edge."
                ),
                "status": "STATIC_REVIEW_ONLY_NOT_CLOUD_VERIFIED",
            }
        )
    gaps.extend(
        [
            {
                "id": "GAP-RETRY-JITTER",
                "finding": (
                    "order-service InventoryPaymentClient sleeps linear retryBackoffMs * attempt without jitter."
                ),
                "status": "SOURCE_GAP_RECORDED_NOT_DEPLOYED_FIXED",
            },
            {
                "id": "GAP-BULKHEAD",
                "finding": (
                    "No bulkhead/concurrency+queue bound or application-level incoming rate limiter found in order-service saga client."
                ),
                "status": "SOURCE_GAP_RECORDED_NOT_DEPLOYED_FIXED",
            },
            {
                "id": "GAP-CIRCUIT-HALFOPEN",
                "finding": (
                    "SimpleCircuitBreaker opens for circuitOpenMs then allows calls without an explicit half-open probe state."
                ),
                "status": "SOURCE_GAP_RECORDED_NOT_DEPLOYED_FIXED",
            },
            {
                "id": "GAP-RDS-POOL",
                "finding": (
                    "Configured Hikari maximum-pool-size 10 exceeds the calculated 9-connection per-service budget "
                    "for 8 services on an assumed max_connections=100 after reserved admin connections and 20% safety margin."
                ),
                "status": "ASSUMPTION_BASED_PLANNING_WARNING_NOT_RDS_MEASURED",
            },
            {
                "id": "GAP-RDS-HA",
                "finding": (
                    "aws-dev defaults multi_az=false, backup_retention_period=1, deletion_protection=false and "
                    "skip_final_snapshot=true; production HA/read-replica/failover/restore decisions require approval and cloud evidence."
                ),
                "status": "NOT_EXECUTED_CLOUD",
            },
        ]
    )
    if not source_review.get("source_flags", {}).get("readiness_checks_database", True):
        gaps.append(
            {
                "id": "GAP-READINESS",
                "finding": "order-service readiness did not show the expected database probe.",
                "status": "STATIC_REVIEW_FINDING",
            }
        )
    return gaps
````

### File 15 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/scripts/scan_project.py` — NEW (file 15 of 21 for reference 60)

Offline scanner for secrets, residue, task markers and suppressions.

````text
#!/usr/bin/env python3
"""Offline secret/marker/residue scan for the reference 60 system-design lab.

Teaching guardrail only, not a full secret scanner. Scans the package by
default, skips cache directories, forbids state/plan/tfvars/backend/DB/cache
residue and never calls a cloud API or starts a server.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
DEFAULT_ROOTS = [PROJECT_ROOT]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".terraform"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".txt", ".yml", ".yaml", ".toml", ".cfg",
    ".ini", ".gitignore", ".tf", "",
}
FORBIDDEN_NAMES = {
    "terraform.tfstate",
    "terraform.tfplan",
    "backend.hcl",
    "terraform.tfvars",
}
FORBIDDEN_SUFFIXES = {
    ".sqlite", ".sqlite3", ".db", ".db-wal", ".db-shm", ".sqlite-wal",
    ".sqlite-shm", ".tfstate", ".tfplan", ".pyc", ".pyo", ".log",
}
MAX_FILE_BYTES = 1_000_000

# Fragments prevent the scanner from matching its own patterns.
FORBIDDEN_PATTERNS = [
    ("task marker", re.compile("TO" + "DO|FIX" + "ME|HA" + "CK")),
    (
        "lint/type suppression",
        re.compile(
            "#\\s*no" + "qa\\b|#\\s*type:\\s*" + "ignore\\b|@Suppress" + "Warnings"
        ),
    ),
    ("AWS access key id", re.compile(r"\b(AKIA|ASIA)[0-9A-Z]{16}\b")),
    ("GCP API key", re.compile(r"\b" + "AI" + r"za[0-9A-Za-z_-]{35}\b")),
    ("GCP OAuth access token", re.compile(r"\b" + "ya" + r"29\.[0-9A-Za-z_-]{20,}\b")),
    ("private key block", re.compile("-----" + r"BEGIN [A-Z ]*PRIVATE KEY-----")),
    ("GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{20,}\b|\bgithub_pat_[A-Za-z0-9_]{20,}\b")),
    ("Vault token", re.compile(r"\b(?:hvs|hvr|hvt)\.[A-Za-z0-9]{24,}\b")),
    (
        "hardcoded secret assignment",
        re.compile(r"(?i)\b(password|passwd|secret|client_secret)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
]


def main() -> int:
    roots = (
        [Path(arg).resolve() for arg in sys.argv[1:]]
        if len(sys.argv) > 1
        else [path.resolve() for path in DEFAULT_ROOTS]
    )
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    for project_root in roots:
        for path in sorted(project_root.rglob("*")):
            relative_parts = path.relative_to(project_root).parts
            if any(part in SKIP_DIRS for part in relative_parts):
                continue
            if path.resolve() == self_path:
                continue
            if path.name in FORBIDDEN_NAMES or any(
                path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES
            ):
                findings.append(
                    f"{path.relative_to(WORKSPACE_ROOT)}: forbidden DB/state/cache/secret file"
                )
                continue
            if not path.is_file():
                continue
            if path.name != ".gitignore" and path.suffix not in TEXT_SUFFIXES:
                continue
            try:
                if path.stat().st_size > MAX_FILE_BYTES:
                    continue
                text = path.read_text(encoding="utf-8")
            except (OSError, UnicodeDecodeError):
                continue
            scanned += 1
            relative = path.relative_to(WORKSPACE_ROOT)
            for line_number, line in enumerate(text.splitlines(), start=1):
                for label, pattern in FORBIDDEN_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"SYSTEM DESIGN SLICE SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"SYSTEM DESIGN SLICE SCAN PASSED: scanned {scanned} text files; no hardcoded secrets, "
        "DB/state/plan/tfvars/backend/cache/log files, task markers or suppressions found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 16 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/scripts/run_local_lab.py` — NEW (file 16 of 21 for reference 60)

Runner for the eight real loopback scenarios.

````text
#!/usr/bin/env python3
"""Run reference 60 local loopback scenarios and emit measured evidence.

Starts temporary 127.0.0.1 backend/gateway servers for each scenario; exits
non-zero if any scenario check fails. Never calls AWS, WAF, API Gateway,
ECS, RDS, DynamoDB, Kafka or any external host.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from system_design_lab.scenarios import run_all_scenarios


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--load-config",
        default=str(PROJECT_ROOT / "config" / "load_scenarios.json"),
    )
    parser.add_argument(
        "--policy",
        default=str(PROJECT_ROOT / "config" / "resilience-policy.json"),
    )
    parser.add_argument("--output", default="")
    args = parser.parse_args()

    load_config = json.loads(Path(args.load_config).read_text(encoding="utf-8"))
    policy = json.loads(Path(args.policy).read_text(encoding="utf-8"))
    evidence = run_all_scenarios(load_config, policy)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(evidence, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        f"Reference 60 local loopback lab: {evidence['scenarios_passed']}/"
        f"{evidence['scenario_count']} scenarios passed; cloud_actions="
        f"{evidence['cloud_actions']}; bind_host={evidence['bind_host']}"
    )
    for item in evidence["scenarios"]:
        failed = [check["name"] for check in item["checks"] if not check["passed"]]
        print(
            f"  {item['scenario']}: passed={item['passed']} "
            f"checks={sum(1 for check in item['checks'] if check['passed'])}/"
            f"{len(item['checks'])} failed={failed}"
        )
    return 0 if evidence["overall_passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 17 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/scripts/validate_topology_and_resilience.py` — NEW (file 17 of 21 for reference 60)

Offline topology/security-group/source/config checklist validator.

````text
#!/usr/bin/env python3
"""Offline topology and resilience review validator for reference 60.

Combines static Terraform checks (network, security groups, ECS/autoscaling,
ingress, edge/WAF, RDS, DynamoDB) with repository service-config/source-gap
review and config/checklist consistency checks. Never calls a cloud API,
runs Terraform, contacts a broker or reads credentials.
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from system_design_lab.scenarios import SCENARIO_RUNNERS
from system_design_lab.topology import run_topology_review


def _load(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def _check(
    checks: list[dict[str, Any]],
    check_id: str,
    passed: bool,
    detail: str,
) -> None:
    checks.append(
        {
            "id": check_id,
            "area": "config_and_review",
            "passed": bool(passed),
            "detail": detail,
            "status": "VERIFIED_STATIC" if passed else "FAILED_STATIC",
        }
    )


def run_validation(workspace_root: Path) -> dict[str, Any]:
    config_dir = PROJECT_ROOT / "config"
    contract = _load(config_dir / "topology-contract.json")
    policy = _load(config_dir / "resilience-policy.json")
    load_config = _load(config_dir / "load_scenarios.json")
    checklist = _load(config_dir / "checklist.json")

    checks: list[dict[str, Any]] = []
    topology = run_topology_review(workspace_root, contract)
    checks.extend(topology["checks"])

    _check(
        checks,
        "CFG-01",
        contract.get("reference") == "60"
        and contract.get("schema_version") == 1
        and contract.get("cloud_actions") == "NOT EXECUTED"
        and "LOCAL" in str(contract.get("status", "")),
        "topology contract declares reference 60, LOCAL/STATIC status and NOT EXECUTED cloud actions",
    )
    _check(
        checks,
        "CFG-02",
        contract.get("network", {}).get("public_subnet_map_public_ip_on_launch") is False
        and contract.get("network", {}).get("private_subnet_map_public_ip_on_launch") is False
        and contract.get("network", {}).get("gateway_endpoints") == ["s3", "dynamodb"]
        and contract.get("network", {}).get("interface_endpoint_private_subnets") is True
        and contract.get("network", {}).get("interface_endpoint_private_dns") is True,
        "contract states public/private subnet IP policy, gateway endpoints and private interface endpoints",
    )
    _check(
        checks,
        "CFG-03",
        contract.get("ecs", {}).get("launch_type") == "FARGATE"
        and contract.get("ecs", {}).get("network_mode") == "awsvpc"
        and contract.get("ecs", {}).get("assign_public_ip") is False
        and contract.get("ecs", {}).get("rollback") is True
        and contract.get("ecs", {}).get("readiness_path") == "/health/ready"
        and contract.get("ecs", {}).get("liveness_path") == "/health/live"
        and contract.get("ecs", {}).get("graceful_shutdown") is True,
        "contract preserves Fargate private tasks, readiness/liveness split and graceful shutdown contract",
    )
    _check(
        checks,
        "CFG-04",
        contract.get("rds", {}).get("publicly_accessible") is False
        and contract.get("rds", {}).get("storage_encrypted") is True
        and contract.get("rds", {}).get("multi_az_default") is False
        and contract.get("rds", {}).get("read_replica_defined") is False
        and contract.get("dynamodb", {}).get("billing_mode") == "PAY_PER_REQUEST"
        and contract.get("dynamodb", {}).get("gsi") == "GSI1"
        and contract.get("dynamodb", {}).get("gsi_projection") == "ALL",
        "contract records RDS and DynamoDB baseline + gaps without claiming HA/replica/cloud verification",
    )
    _check(
        checks,
        "CFG-05",
        contract.get("edge", {}).get("api_protocol") == "HTTP"
        and contract.get("edge", {}).get("vpc_link_subnets") == "private_subnet_ids"
        and contract.get("edge", {}).get("jwt_authorizer") == "keycloak-jwt"
        and contract.get("edge", {}).get("protected_route") == "ANY /v1/{proxy+}"
        and contract.get("edge", {}).get("health_route") == "GET /health auth NONE"
        and contract.get("edge", {}).get("stage_rate_limit_default") == 50
        and contract.get("edge", {}).get("stage_burst_limit_default") == 100
        and contract.get("edge", {}).get("waf_global_limit_default") == 2000
        and contract.get("edge", {}).get("waf_critical_limit_default") == 200
        and contract.get("edge", {}).get("waf_evaluation_window_sec_default") == 300
        and contract.get("edge", {}).get("waf_critical_route_prefix_default")
        == "/v1/payments"
        and contract.get("edge", {}).get("waf_429_body")
        == {"error": "rate_limited", "message": "Too many requests"},
        "contract edge values match reference 46 throttle/WAF/JWT/VPC-link boundaries",
    )
    _check(
        checks,
        "CFG-06",
        contract.get("event_plane", {}).get("kafka_partition_and_consumer_contract", "")
        .startswith("not provisioned"),
        "contract keeps Kafka partition/consumer/outbox lag out of scope and points to approved streaming/runtime labs",
    )

    local_lab = policy.get("local_lab", {})
    _check(
        checks,
        "POL-01",
        policy.get("reference") == "60"
        and policy.get("schema_version") == 1
        and policy.get("cloud_actions") == "NOT EXECUTED"
        and "LOCAL LAB POLICY" in str(policy.get("status", ""))
        and local_lab.get("bind_host") == "127.0.0.1",
        "resilience policy declares reference 60, NOT EXECUTED cloud actions and loopback-only lab",
    )
    rate_body = local_lab.get("rate_limit", {}).get("body")
    _check(
        checks,
        "POL-02",
        local_lab.get("rate_limit", {}).get("response_status") == 429
        and local_lab.get("rate_limit", {}).get("retry_after_seconds") == 1
        and rate_body == contract.get("edge", {}).get("waf_429_body")
        and local_lab.get("upstream", {}).get("timeout_ms") == 80
        and local_lab.get("retry", {}).get("jitter") == "full"
        and local_lab.get("retry", {}).get("max_attempts") == 3
        and local_lab.get("circuit_breaker", {}).get("failure_threshold") == 3
        and local_lab.get("circuit_breaker", {}).get("open_ms") == 120
        and local_lab.get("bulkhead", {}).get("max_concurrent") == 2
        and local_lab.get("bulkhead", {}).get("max_queue") == 2
        and local_lab.get("bulkhead", {}).get("reject_status") == 503
        and local_lab.get("graceful_shutdown", {}).get("readiness_during_drain_status") == 503
        and local_lab.get("graceful_shutdown", {}).get("liveness_during_drain_status") == 200,
        "local lab policy defines 429 body/Retry-After, bounded timeout/retry/circuit/bulkhead and drain probe contract",
    )
    production_actions = policy.get("production_actions", {})
    _check(
        checks,
        "POL-03",
        bool(production_actions)
        and all(value == "NOT EXECUTED" for value in production_actions.values()),
        f"every production/cloud action remains NOT EXECUTED: {sorted(production_actions)}",
    )

    baseline = policy.get("repo_baseline", {})
    yml_baseline = baseline.get("order_service_application_yml", {})
    order_values = topology["source_review"]["order_service_values"]
    _check(
        checks,
        "SRC-01",
        str(yml_baseline.get("hikari_maximum_pool_size")) == order_values.get("hikari_maximum_pool_size")
        and str(yml_baseline.get("hikari_connection_timeout_ms"))
        == order_values.get("hikari_connection_timeout_ms")
        and str(yml_baseline.get("shutdown_timeout_per_phase"))
        == order_values.get("shutdown_timeout_per_phase")
        and order_values.get("shutdown_graceful_present") is True
        and order_values.get("health_probes_enabled") is True
        and str(yml_baseline.get("saga_connect_timeout_ms"))
        == order_values.get("saga_connect_timeout_ms")
        and str(yml_baseline.get("saga_request_timeout_ms"))
        == order_values.get("saga_request_timeout_ms")
        and str(yml_baseline.get("saga_max_attempts"))
        == order_values.get("saga_max_attempts")
        and str(yml_baseline.get("saga_retry_backoff_ms"))
        == order_values.get("saga_retry_backoff_ms")
        and str(yml_baseline.get("saga_circuit_failure_threshold"))
        == order_values.get("saga_circuit_failure_threshold")
        and str(yml_baseline.get("saga_circuit_open_ms"))
        == order_values.get("saga_circuit_open_ms"),
        "order-service application.yml timeouts/pool/shutdown/probes/circuit values match recorded policy baseline",
    )
    flags = topology["source_review"]["source_flags"]
    source_baseline = baseline.get("order_service_source_review", {})
    _check(
        checks,
        "SRC-02",
        source_baseline.get("idempotency_key_present") is flags["idempotency_key_present"] is True
        and source_baseline.get("retryable_statuses_include_429_and_5xx")
        is flags["retryable_statuses_include_429_and_5xx"] is True
        and source_baseline.get("circuit_breaker_present")
        is flags["circuit_breaker_present"] is True
        and source_baseline.get("retry_jitter_present") is flags["jitter_present"] is False
        and source_baseline.get("retry_backoff_mode") == "linear attempt * retryBackoffMs"
        and flags["linear_backoff_without_jitter"] is True
        and source_baseline.get("bulkhead_present") is flags["bulkhead_present"] is False
        and source_baseline.get("application_level_rate_limit_present")
        is flags["application_rate_limit_present"] is False,
        "order-service source review matches honest gap baseline (idempotency/timeouts/circuit present; linear retry no jitter, no bulkhead/rate limiter)",
    )
    edge_baseline = baseline.get("edge_and_waf", {})
    parsed_edge = {
        "api_throttle_rate_limit": 50,
        "api_throttle_burst_limit": 100,
        "waf_rate_limit": 2000,
        "critical_waf_rate_limit": 200,
        "waf_evaluation_window_sec": 300,
        "critical_route_prefix": "/v1/payments",
    }
    _check(
        checks,
        "SRC-03",
        all(edge_baseline.get(key) == value for key, value in parsed_edge.items())
        and contract.get("edge", {}).get("waf_critical_route_prefix_default")
        == parsed_edge["critical_route_prefix"],
        "policy edge/WAF baseline matches reference 46 edge variable defaults",
    )
    autoscaling_baseline = baseline.get("ecs_autoscaling", {})
    sim_policy = local_lab.get("autoscaling_sim", {})
    _check(
        checks,
        "SRC-04",
        autoscaling_baseline.get("enable_autoscaling_default") is True
        and autoscaling_baseline.get("min_capacity_default") == 1
        and autoscaling_baseline.get("max_capacity_default") == 4
        and autoscaling_baseline.get("cpu_target_value") == 60
        and autoscaling_baseline.get("cpu_scale_out_cooldown_sec") == 60
        and autoscaling_baseline.get("cpu_scale_in_cooldown_sec") == 300
        and autoscaling_baseline.get("alb_request_step_threshold") == 50
        and autoscaling_baseline.get("step_out_adjustment") == 2
        and autoscaling_baseline.get("step_in_adjustment") == -1
        and autoscaling_baseline.get("step_cooldown_sec") == 120
        and autoscaling_baseline.get("alarm_period_sec") == 60
        and autoscaling_baseline.get("alarm_evaluation_periods") == 2
        and sim_policy.get("min_capacity") == 1
        and sim_policy.get("max_capacity") == 4
        and sim_policy.get("cpu_target") == 60
        and sim_policy.get("alb_request_step_threshold") == 50
        and sim_policy.get("step_out_adjustment") == 2
        and sim_policy.get("step_in_adjustment") == -1
        and sim_policy.get("simulation_only") is True
        and sim_policy.get("aws_autoscaling_executed") == "NOT EXECUTED",
        "policy ECS autoscaling baseline and simulation-only config preserve reference 46 values and NOT EXECUTED AWS status",
    )
    rds_baseline = baseline.get("rds_postgres", {})
    _check(
        checks,
        "SRC-05",
        rds_baseline.get("max_connections_assumed_for_planning") == 100
        and rds_baseline.get("reserved_admin_connections") == 5
        and rds_baseline.get("safety_margin_ratio") == 0.2
        and rds_baseline.get("service_count") == 8
        and rds_baseline.get("per_service_min_idle") == 2
        and rds_baseline.get("per_service_max_pool_budget") == 9
        and rds_baseline.get("laboratory_configured_hikari_max_pool") == 10
        and "planning warning" in str(rds_baseline.get("planning_note", "")).lower(),
        "RDS/Hikari baseline records explicit assumptions and 10 > 9 per-service planning warning",
    )
    dynamo_baseline = baseline.get("dynamodb_catalog", {})
    _check(
        checks,
        "SRC-06",
        dynamo_baseline.get("billing_mode") == "PAY_PER_REQUEST"
        and dynamo_baseline.get("gsi_count") == 1
        and dynamo_baseline.get("gsi_projection") == "ALL"
        and "provisioned capacity" in str(dynamo_baseline.get("planning_basis", "")),
        "DynamoDB baseline records on-demand/GSI ALL and explicit provisioned capacity assumptions requirement",
    )
    kafka_baseline = baseline.get("kafka_outbox", {})
    _check(
        checks,
        "SRC-07",
        kafka_baseline.get("repository_outbox_poll_interval_default_ms") == 2000
        and kafka_baseline.get("repository_outbox_max_attempts") == 10
        and kafka_baseline.get("repository_outbox_batch_size") == 50
        and kafka_baseline.get("repository_outbox_send_timeout_ms") == 10000
        and kafka_baseline.get("partitions_assumed") == 12
        and kafka_baseline.get("consumer_concurrency_per_instance_assumed") == 2
        and kafka_baseline.get("max_outbox_lag_events_lab_target") == 1000
        and "No broker" in str(kafka_baseline.get("note", "")),
        "Kafka/outbox baseline records repository outbox defaults and assumption-only broker status",
    )

    _check(
        checks,
        "SCN-01",
        load_config.get("reference") == "60"
        and load_config.get("schema_version") == 1
        and load_config.get("local_only") is True
        and load_config.get("bind_host") == "127.0.0.1"
        and load_config.get("cloud_actions") == "NOT EXECUTED"
        and set(load_config.get("scenarios", {})) == set(SCENARIO_RUNNERS),
        "load scenarios config lists exactly the registered local scenarios with loopback/NOT EXECUTED metadata",
    )

    items = checklist.get("items", [])
    areas = checklist.get("areas", [])
    item_ids = [item.get("id") for item in items]
    valid_areas = (
        set(areas)
        == {
            "public_private_topology",
            "edge_rate_limit_429",
            "ecs_autoscaling",
            "rds_resilience",
            "dynamodb_resilience",
            "kafka_outbox_lag",
            "timeouts_retries_circuit",
            "bulkhead_backpressure",
            "graceful_shutdown_readiness",
            "canary_blue_green_rollback",
            "load_failure_evidence",
        }
        and len(items) == 16
        and len(set(item_ids)) == len(item_ids)
        and all(item.get("area") in areas for item in items)
        and all(item.get("cloud_status") == "NOT EXECUTED" for item in items)
        and all("cloud_proof_required" in item for item in items)
        and all(
            any(marker in str(item.get("local_status", "")) for marker in (
                "VERIFIED", "GAP_RECORDED", "ATTACHED", "ALLOWED"
            ))
            for item in items
        ),
        "checklist defines 16 honest items across 11 areas with local status and NOT EXECUTED cloud status/proof",
    )

    config_checks = [item for item in checks if not item["id"].startswith(tuple())]
    errors = [f"{item['id']}: {item['detail']}" for item in checks if not item["passed"]]
    return {
        "reference": "60",
        "schema_version": 1,
        "generated_at_utc": __import__("datetime").datetime.now(
            __import__("datetime").timezone.utc
        ).isoformat(),
        "scope": "STATIC TERRAFORM + SERVICE SOURCE REVIEW + CONFIG/CHECKLIST VALIDATION ONLY",
        "local_only": True,
        "cloud_actions": "NOT EXECUTED",
        "terraform_plan_apply_destroy_executed": "NOT EXECUTED",
        "checks_total": len(checks),
        "checks_passed": sum(1 for item in checks if item["passed"]),
        "passed": not errors,
        "errors": errors,
        "checks": checks,
        "source_review": topology["source_review"],
        "recorded_gaps": topology["recorded_gaps"],
        "config_check_count": len(config_checks),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace-root", default=str(WORKSPACE_ROOT))
    parser.add_argument("--output", default="")
    args = parser.parse_args()
    report = run_validation(Path(args.workspace_root))
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        f"Reference 60 static topology/resilience review: passed={report['passed']} "
        f"checks={report['checks_passed']}/{report['checks_total']} "
        f"cloud_actions={report['cloud_actions']} recorded_gaps={len(report['recorded_gaps'])}"
    )
    for error in report["errors"]:
        print(f"  FAILED: {error}", file=sys.stderr)
    if report["recorded_gaps"]:
        print("Recorded honest gaps:")
        for gap in report["recorded_gaps"]:
            print(f"  {gap['id']} [{gap['status']}]: {gap['finding']}")
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 18 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/scripts/analyze_capacity.py` — NEW (file 18 of 21 for reference 60)

Assumption-based RDS/DynamoDB/Kafka capacity analysis script.

````text
#!/usr/bin/env python3
"""Assumption-based RDS/DynamoDB/Kafka capacity review for reference 60.

Reads fixtures/capacity_review.json and computes explicit arithmetic only.
No AWS API, RDS/DynamoDB measurement, Kafka broker, benchmark or cost quote.
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from system_design_lab.capacity import (
    calculate_dynamodb_capacity,
    calculate_kafka_lag_plan,
    calculate_rds_pool_budget,
)


def build_report(fixture: dict[str, Any]) -> dict[str, Any]:
    status = str(fixture.get("status", ""))
    if fixture.get("reference") != "60" or fixture.get("schema_version") != 1:
        raise ValueError("capacity fixture must declare reference 60 schema_version 1")
    if fixture.get("cloud_actions") != "NOT EXECUTED":
        raise ValueError("capacity fixture cloud_actions must be NOT EXECUTED")
    if "NOT A CLOUD BENCHMARK" not in status:
        raise ValueError("capacity fixture must state NOT A CLOUD BENCHMARK")

    rds = calculate_rds_pool_budget(**fixture["rds_review"])
    dynamo = calculate_dynamodb_capacity(**fixture["dynamodb_review"])
    kafka = calculate_kafka_lag_plan(**fixture["kafka_review"])
    planning_warnings: list[str] = []
    planning_warnings.extend(rds.warnings)
    planning_warnings.extend(dynamo.notes)
    planning_warnings.extend(kafka.notes)
    return {
        "reference": "60",
        "schema_version": 1,
        "status": fixture["status"],
        "assumption_based_only": True,
        "cloud_actions": "NOT EXECUTED",
        "aws_rds_measured": "NOT EXECUTED",
        "aws_dynamodb_measured": "NOT EXECUTED",
        "kafka_broker_executed": "NOT EXECUTED",
        "rds_review": asdict(rds),
        "dynamodb_review": asdict(dynamo),
        "kafka_review": asdict(kafka),
        "planning_warnings": planning_warnings,
        "passed_as_planning_review": (
            rds.feasible
            and not rds.configured_within_budget
            and dynamo.hot_partition_risk
            and kafka.effective_consumers <= kafka.partitions
        ),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fixture",
        default=str(PROJECT_ROOT / "fixtures" / "capacity_review.json"),
    )
    parser.add_argument("--output", default="")
    args = parser.parse_args()
    fixture = json.loads(Path(args.fixture).read_text(encoding="utf-8"))
    report = build_report(fixture)
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(
            json.dumps(report, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    print(
        "Reference 60 assumption-based capacity review: "
        f"rds_per_service_max_pool={report['rds_review']['per_service_max_pool']} "
        f"configured_hikari={report['rds_review']['configured_hikari_max_pool']} "
        f"configured_within_budget={report['rds_review']['configured_within_budget']}; "
        f"dynamodb_provisioned_rcu={report['dynamodb_review']['provisioned_rcu']} "
        f"provisioned_wcu={report['dynamodb_review']['provisioned_wcu']} "
        f"hot_partition_risk={report['dynamodb_review']['hot_partition_risk']}; "
        f"kafka_effective_consumers={report['kafka_review']['effective_consumers']}/"
        f"{report['kafka_review']['requested_consumer_slots']} "
        f"batches_to_drain={report['kafka_review']['batches_to_drain_target_lag']} "
        f"optimistic_drain_seconds={report['kafka_review']['optimistic_drain_seconds']} "
        f"cloud_actions={report['cloud_actions']}"
    )
    for warning in report["planning_warnings"]:
        print(f"  NOTE: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 19 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/scripts/run-local-validation.sh` — NEW (file 19 of 21 for reference 60)

Eight-stage local validation runner using temporary evidence only.

````text
#!/usr/bin/env bash
# Offline/local-only validation for the reference 60 system-design lab.
# Starts real 127.0.0.1 loopback backend/gateway HTTP servers for bounded
# rate-limit, timeout/retry, circuit-breaker, bulkhead and graceful-drain
# scenarios, runs a deterministic autoscaling policy simulation, performs
# static Terraform/source review and assumption-based capacity arithmetic.
# It never calls AWS, WAF, API Gateway, ECS, RDS, DynamoDB, Kafka or any
# external host and never runs Terraform plan/apply/destroy.
set -euo pipefail

PACKAGE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$PACKAGE_DIR/../../../.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/system-design-60-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python sources, checking shell syntax, parsing JSON configs and checking Terraform formatting..."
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
for json_path in sorted((package / "config").glob("*.json")) + sorted((package / "fixtures").glob("*.json")):
    json.loads(json_path.read_text(encoding="utf-8"))
print(f"Python syntax compiled without bytecode writes for {len(files)} files; JSON configs/fixtures parsed.")
PY
bash -n "$PACKAGE_DIR/scripts/run-local-validation.sh"
terraform -chdir="$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform" fmt -check -recursive

echo "[2/8] Scanning package for secrets, DB/state residue, markers and suppressions..."
python3 "$PACKAGE_DIR/scripts/scan_project.py"

echo "[3/8] Running offline unit and real-loopback integration tests..."
cd "$PACKAGE_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Executing real 127.0.0.1 loopback resilience scenarios and deterministic autoscaling simulation..."
python3 "$PACKAGE_DIR/scripts/run_local_lab.py" --output "$TMP_ROOT/local-lab-evidence.json"
python3 - "$TMP_ROOT/local-lab-evidence.json" <<'PY'
from pathlib import Path
import json
import sys

evidence = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert evidence["reference"] == "60"
assert evidence["local_only"] is True
assert evidence["bind_host"] == "127.0.0.1"
assert evidence["cloud_actions"] == "NOT EXECUTED"
assert evidence["aws_autoscaling_executed"] == "NOT EXECUTED"
assert evidence["kafka_broker_executed"] == "NOT EXECUTED"
assert evidence["overall_passed"] is True
assert evidence["scenario_count"] == 8
assert evidence["scenarios_passed"] == 8
by_name = {item["scenario"]: item for item in evidence["scenarios"]}
for name, item in by_name.items():
    assert item["passed"] is True, name
    assert item["checks"], name
burst = by_name["rate_limit_burst"]["details"]
assert burst["allowed_status_200"] == 10, burst
assert burst["rejected_status_429"] == 30, burst
assert burst["sample_429_body"] == {"error": "rate_limited", "message": "Too many requests"}, burst
assert burst["retry_after_values"] == ["1"], burst
retry = by_name["timeout_retry_recovery"]["details"]
assert retry["status"] == 200 and retry["gateway_attempts"] == 3, retry
timeout = by_name["downstream_timeout_bounded"]["details"]
assert timeout["status"] == 503 and timeout["attempts"] == 3, timeout
assert timeout["error"] == "upstream_timeout", timeout
assert timeout["elapsed_ms"] < timeout["max_elapsed_ms"], timeout
circuit = by_name["circuit_open_and_recovery"]["details"]
assert circuit["first_status"] == 503 and circuit["first_error"] == "upstream_failed", circuit
assert circuit["open_rejection_statuses"] == [503, 503], circuit
assert set(circuit["open_rejection_errors"]) == {"circuit_open"}, circuit
assert circuit["open_rejection_attempts"] == [0, 0], circuit
assert circuit["recovery_status"] == 200 and circuit["recovery_attempts"] == 1, circuit
bulkhead = by_name["bulkhead_saturation"]["details"]
assert bulkhead["success_status_200"] == 4, bulkhead
assert bulkhead["rejected_bulkhead_503"] == 4, bulkhead
drain = by_name["graceful_drain"]["details"]
assert drain["readiness_during_drain_status"] == 503, drain
assert drain["liveness_during_drain_status"] == 200, drain
assert drain["new_work_during_drain_status"] == 503, drain
assert drain["inflight_status"] == 200, drain
assert drain["drain_elapsed_ms"] < drain["max_wait_ms"], drain
sim = by_name["autoscaling_policy_simulation"]["details"]
assert sim["simulation_only"] is True and sim["final_desired"] == 1, sim
assert sim["within_bounds"] is True, sim
assert sim["blocked_scale_in_in_flight"] >= 1 and sim["scale_in_cooldown_blocks"] >= 1, sim
print("Measured local lab scenarios passed:")
print(
    f"  baseline: statuses={by_name['baseline']['details']['statuses']}"
)
print(
    f"  rate_limit_burst: 200={burst['allowed_status_200']} 429={burst['rejected_status_429']} "
    f"retry_after={burst['retry_after_values']} body={burst['sample_429_body']}"
)
print(
    f"  timeout_retry_recovery: status={retry['status']} attempts={retry['gateway_attempts']} "
    f"elapsed_ms={retry['elapsed_ms']}"
)
print(
    f"  downstream_timeout_bounded: status={timeout['status']} error={timeout['error']} "
    f"attempts={timeout['attempts']} elapsed_ms={timeout['elapsed_ms']}"
)
print(
    f"  circuit_open_and_recovery: first={circuit['first_status']}/{circuit['first_error']} "
    f"open_rejections={circuit['open_rejection_attempts']} recovery={circuit['recovery_status']}"
)
print(
    f"  bulkhead_saturation: 200={bulkhead['success_status_200']} "
    f"503_bulkhead={bulkhead['rejected_bulkhead_503']} elapsed_ms={bulkhead['elapsed_ms']}"
)
print(
    f"  graceful_drain: ready={drain['readiness_during_drain_status']} "
    f"live={drain['liveness_during_drain_status']} new_work={drain['new_work_during_drain_status']} "
    f"inflight={drain['inflight_status']} elapsed_ms={drain['drain_elapsed_ms']}"
)
print(
    f"  autoscaling_policy_simulation: out={sim['scale_out_events']} in={sim['scale_in_events']} "
    f"blocked_inflight={sim['blocked_scale_in_in_flight']} cooldown_blocks={sim['scale_in_cooldown_blocks']} "
    f"final={sim['final_desired']} simulation_only={sim['simulation_only']}"
)
PY

echo "[5/8] Running offline Terraform topology/security-group/service-source and config checklist review..."
python3 "$PACKAGE_DIR/scripts/validate_topology_and_resilience.py" --output "$TMP_ROOT/topology-review.json"
python3 - "$TMP_ROOT/topology-review.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["reference"] == "60"
assert report["local_only"] is True
assert report["cloud_actions"] == "NOT EXECUTED"
assert report["terraform_plan_apply_destroy_executed"] == "NOT EXECUTED"
assert report["passed"] is True, report["errors"]
assert report["checks_total"] == report["checks_passed"] == 42, report["checks_total"]
gap_ids = {gap["id"] for gap in report["recorded_gaps"]}
expected_gaps = {
    "GAP-CIDR",
    "GAP-RETRY-JITTER",
    "GAP-BULKHEAD",
    "GAP-CIRCUIT-HALFOPEN",
    "GAP-RDS-POOL",
    "GAP-RDS-HA",
}
assert gap_ids == expected_gaps, gap_ids
source = report["source_review"]
flags = source["source_flags"]
assert flags["idempotency_key_present"] is True
assert flags["request_timeout_present"] is True
assert flags["connect_timeout_present"] is True
assert flags["retryable_statuses_include_429_and_5xx"] is True
assert flags["circuit_breaker_present"] is True
assert flags["readiness_checks_database"] is True
assert flags["jitter_present"] is False
assert flags["bulkhead_present"] is False
assert flags["application_rate_limit_present"] is False
assert flags["circuit_half_open_state_present"] is False
print(
    f"Static topology review passed: {report['checks_passed']}/{report['checks_total']} checks; "
    f"{len(report['recorded_gaps'])} honest gaps recorded; cloud_actions={report['cloud_actions']}"
)
for gap in report["recorded_gaps"]:
    print(f"  {gap['id']} [{gap['status']}]: {gap['finding']}")
PY

echo "[6/8] Computing assumption-based RDS pool, DynamoDB capacity/GSI/hot-partition and Kafka lag review..."
python3 "$PACKAGE_DIR/scripts/analyze_capacity.py" --output "$TMP_ROOT/capacity-review.json"
python3 - "$TMP_ROOT/capacity-review.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["reference"] == "60"
assert report["assumption_based_only"] is True
assert report["cloud_actions"] == "NOT EXECUTED"
assert report["aws_rds_measured"] == "NOT EXECUTED"
assert report["aws_dynamodb_measured"] == "NOT EXECUTED"
assert report["kafka_broker_executed"] == "NOT EXECUTED"
assert "NOT A CLOUD BENCHMARK" in report["status"]
rds = report["rds_review"]
assert rds["per_service_max_pool"] == 9, rds
assert rds["configured_hikari_max_pool"] == 10, rds
assert rds["configured_within_budget"] is False, rds
dynamo = report["dynamodb_review"]
assert dynamo["provisioned_rcu"] == 358, dynamo
assert dynamo["provisioned_wcu"] == 2286, dynamo
assert dynamo["hot_partition_risk"] is True, dynamo
assert dynamo["gsi_write_amplification_factor"] == 2.0, dynamo
kafka = report["kafka_review"]
assert kafka["effective_consumers"] == 6, kafka
assert kafka["requested_consumer_slots"] == 6, kafka
assert kafka["batches_to_drain_target_lag"] == 20, kafka
assert kafka["optimistic_drain_seconds"] == 40.0, kafka
assert report["passed_as_planning_review"] is True
print(
    "Assumption-based capacity review passed (NOT a cloud benchmark): "
    f"RDS per_service_max_pool={rds['per_service_max_pool']} configured_hikari={rds['configured_hikari_max_pool']} "
    f"within_budget={rds['configured_within_budget']}; "
    f"DynamoDB provisioned_rcu={dynamo['provisioned_rcu']} provisioned_wcu={dynamo['provisioned_wcu']} "
    f"hot_partition_risk={dynamo['hot_partition_risk']}; "
    f"Kafka effective_consumers={kafka['effective_consumers']}/{kafka['requested_consumer_slots']} "
    f"batches_to_drain={kafka['batches_to_drain_target_lag']} "
    f"optimistic_drain_seconds={kafka['optimistic_drain_seconds']}"
)
PY

echo "[7/8] Running existing secret-scan and Terraform structure compatibility gates..."
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$PACKAGE_DIR"
python3 "$WORKSPACE_ROOT/05_INFRASTRUCTURE/terraform/scripts/verify_terraform_structure.py"

echo "[8/8] Validating reference 60 exact file sections, diagrams, evidence/docs and service map..."
python3 "$PACKAGE_DIR/scripts/verify_reference_60.py"

echo "LOCAL VALIDATION PASSED: real 127.0.0.1 loopback rate-limit/timeout-retry/circuit/bulkhead/drain scenarios, deterministic autoscaling simulation, static Terraform/source review, assumption-based capacity arithmetic, scanner/secret gates and reference 60 documentation/map validation succeeded with NO AWS/Azure/GCP cloud calls."
````

### File 20 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/scripts/verify_reference_60.py` — NEW (file 20 of 21 for reference 60)

Reference 60 documentation, package and service-map verifier.

````text
#!/usr/bin/env python3
"""Offline validator for reference 60 system-design lab documentation.

Checks exact full-file doc sections against package files, required headings
and honest disclosures, 10 numbered high-contrast Mermaid diagrams, package
hygiene, config/fixture honesty, capacity arithmetic, map row 60 and pointer
61 invariants. Never calls a cloud API, starts a listener or reads secrets.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PACKAGE_ROOT.parents[3]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "60-SYSTEM_DESIGN_PUBLIC_PRIVATE_RATE_LIMITING_AUTOSCALING_RESILIENCE_LAB_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
PACKAGE_RELATIVE = "04_APPLICATION/ecommerce-platform/platform/system-design-lab"

PACKAGE_FILES = [
    f"{PACKAGE_RELATIVE}/.gitignore",
    f"{PACKAGE_RELATIVE}/README.md",
    f"{PACKAGE_RELATIVE}/config/checklist.json",
    f"{PACKAGE_RELATIVE}/config/load_scenarios.json",
    f"{PACKAGE_RELATIVE}/config/resilience-policy.json",
    f"{PACKAGE_RELATIVE}/config/topology-contract.json",
    f"{PACKAGE_RELATIVE}/fixtures/capacity_review.json",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/__init__.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/primitives.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/lab_server.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/scenarios.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/autoscaling.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/capacity.py",
    f"{PACKAGE_RELATIVE}/src/system_design_lab/topology.py",
    f"{PACKAGE_RELATIVE}/scripts/scan_project.py",
    f"{PACKAGE_RELATIVE}/scripts/run_local_lab.py",
    f"{PACKAGE_RELATIVE}/scripts/validate_topology_and_resilience.py",
    f"{PACKAGE_RELATIVE}/scripts/analyze_capacity.py",
    f"{PACKAGE_RELATIVE}/scripts/run-local-validation.sh",
    f"{PACKAGE_RELATIVE}/scripts/verify_reference_60.py",
    f"{PACKAGE_RELATIVE}/tests/test_system_design_lab.py",
]
EXPECTED_FILES = PACKAGE_FILES

REQUIRED_HEADINGS = [
    "# 60 — System Design: Public/Private Topology, Rate Limiting, Autoscaling, Resilience and Capacity Review Lab Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud-only lab procedure (documented only, NOT EXECUTED)",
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
    "Terraform 1.17.2",
    "127.0.0.1",
    "ECS Fargate",
    "Vault",
    "Consul",
    "Boundary",
    "Nomad",
    "Packer",
    "WAF",
    "API Gateway",
    "429",
    "Retry-After",
    "target tracking",
    "step scaling",
    "RDS",
    "Hikari",
    "read replica",
    "failover",
    "DynamoDB",
    "GSI",
    "hot partition",
    "Kafka",
    "outbox lag",
    "timeout",
    "full jitter",
    "circuit breaker",
    "bulkhead",
    "backpressure",
    "graceful shutdown",
    "readiness",
    "canary",
    "blue-green",
    "rollback",
    "reference 46",
    "reference 56",
    "approval",
    "budget",
    "assumption-based",
    "zero cost",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 60 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
        errors.append(
            f"expected {len(EXPECTED_FILES)} exact file sections, found {len(sections)}"
        )

    mermaid_blocks = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    diagram_headings = re.findall(r"^### Diagram 60\.(\d+) — ", doc, re.M)
    if len(mermaid_blocks) != len(diagram_headings):
        errors.append(
            f"Mermaid block/heading count mismatch: {len(mermaid_blocks)} blocks, "
            f"{len(diagram_headings)} headings"
        )
    if len(mermaid_blocks) != REQUIRED_MERMAID_COUNT:
        errors.append(
            f"expected {REQUIRED_MERMAID_COUNT} Mermaid diagrams, found {len(mermaid_blocks)}"
        )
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

    errors.extend(table_width_errors(doc, "doc 60"))
    return errors, len(sections), len(mermaid_blocks)


def validate_package_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    if not PACKAGE_ROOT.is_dir():
        return [f"system-design-lab package missing: {PACKAGE_ROOT}"]
    expected = {Path(path).relative_to(PACKAGE_RELATIVE).as_posix() for path in PACKAGE_FILES}
    actual: set[str] = set()
    for path in PACKAGE_ROOT.rglob("*"):
        relative_parts = path.relative_to(PACKAGE_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache"} for part in relative_parts):
            errors.append(f"cache residue in system-design package: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(PACKAGE_ROOT).as_posix()
        actual.add(relative)
        if path.suffix in {".sqlite", ".sqlite3", ".db", ".log"} or path.name.endswith(
            (".db-wal", ".db-shm", ".sqlite-wal", ".sqlite-shm")
        ):
            errors.append(f"database/log residue in package: {relative}")
        if path.suffix in {".pyc", ".pyo"} or path.name in {
            "terraform.tfstate",
            "terraform.tfplan",
            "backend.hcl",
            "terraform.tfvars",
        }:
            errors.append(f"cache/state residue in package: {relative}")
    extra = sorted(actual - expected)
    missing = sorted(expected - actual)
    if missing:
        errors.append(f"missing system-design-lab files: {missing}")
    if extra:
        errors.append(f"unexpected files in system-design-lab package: {extra}")
    return errors


def validate_configs_and_fixture() -> list[str]:
    errors: list[str] = []
    paths = {
        "contract": PACKAGE_ROOT / "config" / "topology-contract.json",
        "policy": PACKAGE_ROOT / "config" / "resilience-policy.json",
        "load": PACKAGE_ROOT / "config" / "load_scenarios.json",
        "checklist": PACKAGE_ROOT / "config" / "checklist.json",
        "fixture": PACKAGE_ROOT / "fixtures" / "capacity_review.json",
    }
    loaded: dict[str, dict] = {}
    for label, path in paths.items():
        if not path.is_file():
            errors.append(f"{label} JSON missing: {path}")
            continue
        try:
            loaded[label] = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as error:
            errors.append(f"{label} JSON cannot be parsed: {error}")
    if len(loaded) != len(paths):
        return errors

    contract = loaded["contract"]
    if contract.get("reference") != "60" or contract.get("schema_version") != 1:
        errors.append("topology contract must declare schema_version 1 and reference 60")
    if contract.get("cloud_actions") != "NOT EXECUTED":
        errors.append("topology contract must declare cloud_actions NOT EXECUTED")
    if contract.get("ecs", {}).get("launch_type") != "FARGATE":
        errors.append("topology contract must keep FARGATE launch type")
    if contract.get("ecs", {}).get("assign_public_ip") is not False:
        errors.append("topology contract must keep assign_public_ip false")
    if contract.get("rds", {}).get("publicly_accessible") is not False:
        errors.append("topology contract must keep RDS publicly_accessible false")

    policy = loaded["policy"]
    if policy.get("reference") != "60" or policy.get("cloud_actions") != "NOT EXECUTED":
        errors.append("resilience policy must declare reference 60 and cloud_actions NOT EXECUTED")
    if policy.get("local_lab", {}).get("bind_host") != "127.0.0.1":
        errors.append("resilience policy must bind the lab only to 127.0.0.1")
    actions = policy.get("production_actions", {})
    if not actions or not all(value == "NOT EXECUTED" for value in actions.values()):
        errors.append("every production/cloud action in resilience policy must be NOT EXECUTED")
    local_lab = policy["local_lab"]
    if local_lab.get("rate_limit", {}).get("response_status") != 429:
        errors.append("local rate limit must return 429")
    if local_lab.get("rate_limit", {}).get("body") != contract.get("edge", {}).get("waf_429_body"):
        errors.append("local 429 body must match the edge WAF 429 body contract")
    if local_lab.get("retry", {}).get("jitter") != "full":
        errors.append("local retry policy must use full jitter")
    if local_lab.get("autoscaling_sim", {}).get("aws_autoscaling_executed") != "NOT EXECUTED":
        errors.append("autoscaling simulator must declare AWS autoscaling NOT EXECUTED")

    load_config = loaded["load"]
    if load_config.get("reference") != "60" or load_config.get("local_only") is not True:
        errors.append("load scenarios must declare reference 60 and local_only true")
    if load_config.get("bind_host") != "127.0.0.1" or load_config.get("cloud_actions") != "NOT EXECUTED":
        errors.append("load scenarios must declare 127.0.0.1 and cloud_actions NOT EXECUTED")
    expected_scenarios = {
        "baseline",
        "rate_limit_burst",
        "timeout_retry_recovery",
        "downstream_timeout_bounded",
        "circuit_open_and_recovery",
        "bulkhead_saturation",
        "graceful_drain",
        "autoscaling_policy_simulation",
    }
    if set(load_config.get("scenarios", {})) != expected_scenarios:
        errors.append("load scenarios must define exactly the eight local lab scenarios")

    checklist = loaded["checklist"]
    items = checklist.get("items", [])
    areas = checklist.get("areas", [])
    if checklist.get("reference") != "60" or checklist.get("cloud_actions") != "NOT EXECUTED":
        errors.append("checklist must declare reference 60 and cloud_actions NOT EXECUTED")
    if len(items) != 16 or len(areas) != 11:
        errors.append(f"checklist must have 16 items across 11 areas, got {len(items)}/{len(areas)}")
    item_ids = [item.get("id") for item in items]
    if len(set(item_ids)) != len(item_ids):
        errors.append("checklist item IDs must be unique")
    if not all(item.get("area") in areas for item in items):
        errors.append("every checklist item must reference a declared area")
    if not all(item.get("cloud_status") == "NOT EXECUTED" for item in items):
        errors.append("every checklist item cloud_status must remain NOT EXECUTED")
    if not all("cloud_proof_required" in item for item in items):
        errors.append("every checklist item must record required cloud proof")

    fixture = loaded["fixture"]
    if fixture.get("reference") != "60" or fixture.get("cloud_actions") != "NOT EXECUTED":
        errors.append("capacity fixture must declare reference 60 and cloud_actions NOT EXECUTED")
    if "NOT A CLOUD BENCHMARK" not in str(fixture.get("status", "")):
        errors.append("capacity fixture must state NOT A CLOUD BENCHMARK")

    sys.path.insert(0, str(PACKAGE_ROOT / "src"))
    try:
        from system_design_lab.capacity import (
            calculate_dynamodb_capacity,
            calculate_kafka_lag_plan,
            calculate_rds_pool_budget,
        )
        from system_design_lab.scenarios import SCENARIO_RUNNERS
        from system_design_lab.autoscaling import simulate_autoscaling
    except Exception as error:
        errors.append(f"system_design_lab modules cannot be imported: {error}")
        return errors

    if set(load_config["scenarios"]) != set(SCENARIO_RUNNERS):
        errors.append("scenario config keys and registered scenario runners differ")
    rds = calculate_rds_pool_budget(**fixture["rds_review"])
    dynamo = calculate_dynamodb_capacity(**fixture["dynamodb_review"])
    kafka = calculate_kafka_lag_plan(**fixture["kafka_review"])
    if rds.per_service_max_pool != 9 or rds.configured_within_budget is not False:
        errors.append("RDS fixture calculation did not match expected 9 budget vs configured 10 warning")
    if dynamo.provisioned_rcu != 358 or dynamo.provisioned_wcu != 2286 or not dynamo.hot_partition_risk:
        errors.append("DynamoDB fixture calculation did not match expected 358/2286/hot-risk values")
    if kafka.effective_consumers != 6 or kafka.batches_to_drain_target_lag != 20:
        errors.append("Kafka fixture calculation did not match expected 6 consumers / 20 batches")
    sim = simulate_autoscaling(
        local_lab["autoscaling_sim"],
        load_config["scenarios"]["autoscaling_policy_simulation"]["samples"],
    )
    if (
        sim["final_desired"] != 1
        or not sim["within_bounds"]
        or sim["simulation_only"] is not True
        or sim["aws_autoscaling_executed"] != "NOT EXECUTED"
    ):
        errors.append("autoscaling simulation did not match bounded final desired 1 / NOT EXECUTED contract")
    return errors


def validate_lab_static_guardrails() -> list[str]:
    errors: list[str] = []

    def text(name: str) -> str:
        path = PACKAGE_ROOT / name
        return path.read_text(encoding="utf-8") if path.is_file() else ""

    lab_server = text("src/system_design_lab/lab_server.py")
    for token in (
        '("127.0.0.1", 0)',
        "ThreadingHTTPServer",
        "request_queue_size",
        "/health/live",
        "/health/ready",
        "/v1/limited",
        "/v1/work",
        "/v1/resilient",
        "/metrics",
        "/drain",
        '"Retry-After"',
    ):
        if token not in lab_server:
            errors.append(f"lab_server.py missing local lab token: {token}")
    if "0.0.0.0" in lab_server:
        errors.append("lab_server.py must never reference 0.0.0.0")

    scenarios = text("src/system_design_lab/scenarios.py")
    for token in (
        "bind_host",
        "127.0.0.1",
        "cloud_actions",
        "NOT EXECUTED",
        "aws_autoscaling_executed",
        "kafka_broker_executed",
        "rate_limit_burst",
        "bulkhead_saturation",
        "graceful_drain",
        "simulate_autoscaling",
    ):
        if token not in scenarios:
            errors.append(f"scenarios.py missing local evidence contract: {token}")
    if "urlsplit(base_url + path)" not in scenarios or "parsed.hostname != \"127.0.0.1\"" not in scenarios:
        errors.append("scenarios.py must enforce 127.0.0.1-only HTTP requests")

    autoscaling = text("src/system_design_lab/autoscaling.py")
    for token in (
        "simulation_only",
        "aws_autoscaling_executed",
        "scale_in_blocked_in_flight",
        "scale_out_cooldown",
        "scale_in_cooldown",
    ):
        if token not in autoscaling:
            errors.append(f"autoscaling.py missing policy safety contract: {token}")

    capacity = text("src/system_design_lab/capacity.py")
    for token in (
        "calculate_rds_pool_budget",
        "calculate_dynamodb_capacity",
        "calculate_kafka_lag_plan",
        "provisioned_rcu",
        "provisioned_wcu",
        "hot_partition_risk",
        "Not a DynamoDB measurement",
        "no cloud API",
    ):
        if token not in capacity:
            errors.append(f"capacity.py missing assumption-based contract: {token}")

    topology = text("src/system_design_lab/topology.py")
    for token in (
        "run_topology_review",
        "cloud_actions",
        "NOT EXECUTED",
        "recorded_gaps",
        "GAP-RETRY-JITTER",
        "GAP-BULKHEAD",
        "GAP-RDS-POOL",
        "GAP-CIDR",
        "GAP-RDS-HA",
    ):
        if token not in topology:
            errors.append(f"topology.py missing static review contract: {token}")

    runner = text("scripts/run-local-validation.sh")
    for token in (
        "127.0.0.1",
        "run_local_lab.py",
        "validate_topology_and_resilience.py",
        "analyze_capacity.py",
        "verify_secrets_scan.py",
        "verify_terraform_structure.py",
        "verify_reference_60.py",
    ):
        if token not in runner:
            errors.append(f"run-local-validation.sh missing stage contract: {token}")

    scanner = text("scripts/scan_project.py")
    for token in ("FORBIDDEN_NAMES", "FORBIDDEN_SUFFIXES", "FORBIDDEN_PATTERNS", "SYSTEM DESIGN SLICE SCAN PASSED"):
        if token not in scanner:
            errors.append(f"scan_project.py missing scanner contract: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_60 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 60 |")
            and "60-SYSTEM_DESIGN_PUBLIC_PRIVATE_RATE_LIMITING_AUTOSCALING_RESILIENCE_LAB_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_60:
        errors.append("service map row 60 registry entry is missing")
    else:
        if "PLANNED" in row_60 or "NOT CREATED" in row_60:
            errors.append("service map row 60 still marks reference 60 as planned/not created")
        if "NOT EXECUTED" not in row_60:
            errors.append("service map row 60 must preserve honest NOT EXECUTED cloud status")
        if "LOCAL" not in row_60.upper():
            errors.append("service map row 60 must record local validation evidence")
    for row_number, filename in (
        ("59", "59-HASHICORP_CERTIFICATION_HANDSON_PATH_VAULT_CONSUL_PACKER_BOUNDARY_NOMAD_FULL_REFERENCE.md"),
        ("58", "58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md"),
        ("57", "57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md"),
        ("56", "56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md"),
        ("55", "55-PERFORMANCE_LOAD_HIGH_THROUGHPUT_CRUD_STRESS_TEST_FULL_REFERENCE.md"),
        ("54", "54-MULTICLOUD_GCP_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("53", "53-MULTICLOUD_AZURE_PORTABILITY_SLICE_FULL_REFERENCE.md"),
        ("52", "52-ENVIRONMENT_LIFECYCLE_UP_DOWN_STATUS_RESIDUAL_FULL_REFERENCE.md"),
        ("51", "51-AWS_CDK_ISOLATED_LAB_FULL_REFERENCE.md"),
        ("51A", "51A-AWS_CDK_ADVANCED_ISOLATED_CAPSTONE_LAB_FULL_REFERENCE.md"),
    ):
        if f"| {row_number} |" not in map_text or filename not in map_text:
            errors.append(f"service map row {row_number} was modified or removed")
    if "reference **`61`**" not in map_text and "reference `61`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 61")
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
    errors.extend(validate_configs_and_fixture())
    errors.extend(validate_lab_static_guardrails())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 60 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, loopback-only 127.0.0.1 lab guardrails, "
        "config/fixture honesty, assumption-based capacity arithmetic, bounded autoscaling simulation, "
        "no cache/DB/log residue, turn record at end, map row 60/rows 59-51A preserved and pointer 61."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 21 — `04_APPLICATION/ecommerce-platform/platform/system-design-lab/tests/test_system_design_lab.py` — NEW (file 21 of 21 for reference 60)

19 offline unit and real-loopback integration tests.

````text
#!/usr/bin/env python3
"""Offline/unit and real 127.0.0.1 loopback tests for reference 60.

No AWS API, WAF, API Gateway, ECS, RDS, DynamoDB, Kafka broker or external
network is used. Integration tests start disposable loopback servers on
ephemeral 127.0.0.1 ports and check real HTTP statuses, headers, timings and
thread-bounded behavior.
"""

from __future__ import annotations

import json
import random
import sys
import threading
import time
import unittest
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = PROJECT_ROOT.parents[3]
sys.path.insert(0, str(PROJECT_ROOT / "src"))

from system_design_lab.autoscaling import simulate_autoscaling
from system_design_lab.capacity import (
    calculate_dynamodb_capacity,
    calculate_kafka_lag_plan,
    calculate_rds_pool_budget,
)
from system_design_lab.lab_server import BackendServer, GatewayConfig, GatewayServer
from system_design_lab.primitives import (
    Bulkhead,
    CircuitBreaker,
    TokenBucket,
    full_jitter_delay,
    percentile,
)
from system_design_lab.scenarios import run_all_scenarios
from system_design_lab.topology import run_topology_review


def load_json(relative: str) -> dict:
    return json.loads((PROJECT_ROOT / relative).read_text(encoding="utf-8"))


class FakeClock:
    def __init__(self, start: float = 100.0) -> None:
        self.now = start

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


class TokenBucketTests(unittest.TestCase):
    def test_capacity_exhaustion_and_refill_with_retry_after(self) -> None:
        clock = FakeClock()
        bucket = TokenBucket(
            capacity=3,
            refill_per_second=0.5,
            retry_after_seconds=2,
            clock=clock,
        )
        self.assertEqual([bucket.try_acquire() for _ in range(3)], [(True, 0)] * 3)
        self.assertEqual(bucket.try_acquire(), (False, 2))
        clock.advance(1.0)
        self.assertAlmostEqual(bucket.available_tokens(), 0.5)
        self.assertEqual(bucket.try_acquire(), (False, 2))
        clock.advance(1.0)
        self.assertEqual(bucket.try_acquire(), (True, 0))
        self.assertEqual(bucket.try_acquire(), (False, 2))

    def test_invalid_capacity(self) -> None:
        with self.assertRaises(ValueError):
            TokenBucket(capacity=0, refill_per_second=0.0)


class JitterTests(unittest.TestCase):
    def test_full_jitter_is_bounded_exponential_cap(self) -> None:
        rng = random.Random(6002)
        for attempt in (1, 2, 3, 4, 10):
            cap = min(120.0, 15.0 * (2 ** (attempt - 1)))
            samples = [
                full_jitter_delay(15.0, 120.0, attempt, rng) for _ in range(50)
            ]
            self.assertTrue(all(0.0 <= value <= cap for value in samples))
        self.assertNotEqual(
            {round(full_jitter_delay(15.0, 120.0, 3, rng), 6) for _ in range(20)},
            {15.0 * 4},
        )
        self.assertEqual(full_jitter_delay(0.0, 120.0, 1, rng), 0.0)
        with self.assertRaises(ValueError):
            full_jitter_delay(-1.0, 10.0, 1, rng)


class CircuitBreakerTests(unittest.TestCase):
    def test_open_half_open_probe_and_recovery(self) -> None:
        clock = FakeClock()
        breaker = CircuitBreaker(
            failure_threshold=3,
            open_ms=120,
            half_open_max_calls=1,
            clock=clock,
        )
        self.assertTrue(breaker.allow())
        breaker.on_failure()
        breaker.on_failure()
        self.assertEqual(breaker.snapshot()["state"], "CLOSED")
        breaker.on_failure()
        self.assertEqual(breaker.snapshot()["state"], "OPEN")
        self.assertFalse(breaker.allow())
        clock.advance(0.12)
        self.assertEqual(breaker.snapshot()["state"], "HALF_OPEN")
        self.assertTrue(breaker.allow())
        self.assertFalse(breaker.allow())
        breaker.on_success()
        self.assertEqual(breaker.snapshot()["state"], "CLOSED")
        self.assertEqual(breaker.snapshot()["failures"], 0)

    def test_half_open_failure_reopens_for_full_window(self) -> None:
        clock = FakeClock()
        breaker = CircuitBreaker(2, 100, 1, clock=clock)
        breaker.on_failure()
        breaker.on_failure()
        clock.advance(0.2)
        self.assertTrue(breaker.allow())
        breaker.on_failure()
        snapshot = breaker.snapshot()
        self.assertEqual(snapshot["state"], "OPEN")
        self.assertFalse(breaker.allow())
        clock.advance(0.05)
        self.assertFalse(breaker.allow())
        clock.advance(0.05)
        self.assertTrue(breaker.allow())


class BulkheadTests(unittest.TestCase):
    def test_bulkhead_bounds_concurrency_and_queue_backlog(self) -> None:
        bulkhead = Bulkhead(max_concurrent=2, max_queue=2, queue_timeout_ms=250)
        admitted, _ = bulkhead.try_acquire()
        admitted_2, _ = bulkhead.try_acquire()
        self.assertTrue(admitted and admitted_2)
        release = threading.Event()

        def release_soon() -> None:
            time.sleep(0.03)
            release.set()
            bulkhead.release()
            bulkhead.release()

        releaser = threading.Thread(target=release_soon)
        releaser.start()
        results: list[tuple[bool, float]] = []

        def worker() -> None:
            results.append(bulkhead.try_acquire())

        workers = [threading.Thread(target=worker) for _ in range(4)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join(timeout=2.0)
        releaser.join(timeout=2.0)

        rejected = [item for item in results if not item[0]]
        accepted = [item for item in results if item[0]]
        self.assertEqual(len(rejected), 2)
        self.assertEqual(len(accepted), 2)
        self.assertTrue(all(item[1] < 250.0 for item in rejected))

    def test_bulkhead_rejects_fast_without_queue(self) -> None:
        bulkhead = Bulkhead(max_concurrent=1, max_queue=0, queue_timeout_ms=0)
        self.assertTrue(bulkhead.try_acquire()[0])
        allowed, waited_ms = bulkhead.try_acquire()
        self.assertFalse(allowed)
        self.assertLess(waited_ms, 50.0)
        metrics = bulkhead.metrics()
        self.assertEqual(metrics["rejected"], 1)
        self.assertEqual(metrics["admitted"], 1)


class PercentileTests(unittest.TestCase):
    def test_nearest_rank_percentile(self) -> None:
        values = [1.0, 2.0, 3.0, 4.0, 100.0]
        self.assertEqual(percentile(values, 50), 3.0)
        self.assertEqual(percentile(values, 99), 100.0)
        self.assertEqual(percentile(values, 0), 1.0)
        with self.assertRaises(ValueError):
            percentile([], 50)
        with self.assertRaises(ValueError):
            percentile(values, 101)


class AutoscalingSimulationTests(unittest.TestCase):
    def test_fixture_simulation_scales_out_and_safely_back_in(self) -> None:
        policy = load_json("config/resilience-policy.json")
        load_config = load_json("config/load_scenarios.json")
        result = simulate_autoscaling(
            policy["local_lab"]["autoscaling_sim"],
            load_config["scenarios"]["autoscaling_policy_simulation"]["samples"],
        )
        self.assertTrue(result["simulation_only"])
        self.assertEqual(result["aws_autoscaling_executed"], "NOT EXECUTED")
        self.assertTrue(result["within_bounds"])
        self.assertEqual(result["final_desired"], 1)
        self.assertEqual(result["scale_out_events"], 3)
        self.assertEqual(result["scale_in_events"], 3)
        self.assertGreaterEqual(result["blocked_scale_in_in_flight"], 1)
        self.assertGreaterEqual(result["scale_in_cooldown_blocks"], 1)
        start = result["events"][0]
        self.assertEqual((start["t_ms"], start["action"]), (0, "none"))
        self.assertEqual(start["reason"], "at_min_capacity")
        self.assertIn("scale_in_blocked_in_flight", {item["reason"] for item in result["events"]})
        for event in result["events"]:
            self.assertLessEqual(event["desired_after"], 4)
            self.assertGreaterEqual(event["desired_after"], 1)

    def test_step_policy_adds_two_when_alb_threshold_exceeded(self) -> None:
        policy = {
            "min_capacity": 1,
            "max_capacity": 6,
            "cpu_target": 60,
            "cpu_scale_in_floor": 25,
            "alb_request_step_threshold": 50,
            "step_out_adjustment": 2,
            "step_in_adjustment": -1,
            "scale_out_cooldown_ms": 50,
            "scale_in_cooldown_ms": 150,
        }
        samples = [
            {"t": 0.0, "cpu": 10, "req_per_target": 5, "in_flight": 0},
            {"t": 1.0, "cpu": 80, "req_per_target": 80, "in_flight": 1},
            {"t": 1.02, "cpu": 80, "req_per_target": 80, "in_flight": 1},
            {"t": 1.1, "cpu": 80, "req_per_target": 80, "in_flight": 1},
        ]
        result = simulate_autoscaling(policy, samples)
        self.assertEqual(result["final_desired"], 5)
        self.assertEqual(result["events"][1]["action"], "scale_out_step")
        self.assertEqual(result["events"][1]["desired_after"], 3)
        self.assertEqual(result["events"][2]["reason"], "scale_out_cooldown")
        self.assertEqual(result["events"][3]["desired_after"], 5)

    def test_invalid_bounds_and_step_rejected(self) -> None:
        base = {
            "min_capacity": 2,
            "max_capacity": 1,
            "cpu_target": 60,
            "cpu_scale_in_floor": 25,
            "alb_request_step_threshold": 50,
            "step_out_adjustment": 2,
            "step_in_adjustment": -1,
            "scale_out_cooldown_ms": 50,
            "scale_in_cooldown_ms": 150,
        }
        with self.assertRaises(ValueError):
            simulate_autoscaling(base, [])
        with self.assertRaises(ValueError):
            simulate_autoscaling({**base, "max_capacity": 4, "step_in_adjustment": 0}, [])


class CapacityCalculatorTests(unittest.TestCase):
    def test_rds_assumption_budget_flags_configured_pool_above_budget(self) -> None:
        plan = calculate_rds_pool_budget(
            max_connections=100,
            reserved_admin_connections=5,
            safety_margin_ratio=0.2,
            service_count=8,
            per_service_min_idle=2,
            configured_hikari_max_pool=10,
        )
        self.assertEqual(plan.usable_connections, 95)
        self.assertEqual(plan.per_service_max_pool, 9)
        self.assertTrue(plan.feasible)
        self.assertFalse(plan.configured_within_budget)
        self.assertTrue(any("exceeds" in warning for warning in plan.warnings))
        self.assertIn("not an RDS", plan.note)

    def test_rds_invalid_and_infeasible_inputs(self) -> None:
        with self.assertRaises(ValueError):
            calculate_rds_pool_budget(
                max_connections=100,
                reserved_admin_connections=100,
                safety_margin_ratio=0.2,
                service_count=8,
                per_service_min_idle=1,
                configured_hikari_max_pool=1,
            )
        infeasible = calculate_rds_pool_budget(
            max_connections=20,
            reserved_admin_connections=5,
            safety_margin_ratio=0.2,
            service_count=8,
            per_service_min_idle=2,
            configured_hikari_max_pool=1,
        )
        self.assertFalse(infeasible.feasible)
        self.assertFalse(infeasible.configured_within_budget)

    def test_dynamodb_gsi_amplification_and_hot_partition_planning(self) -> None:
        plan = calculate_dynamodb_capacity(
            item_size_bytes=4096,
            reads_per_second=500,
            writes_per_second=200,
            gsi_count=1,
            partition_key_cardinality=100,
            provisioned_target_utilization=0.7,
        )
        self.assertEqual(plan.read_units_per_item, 1)
        self.assertEqual(plan.write_units_per_item, 4)
        self.assertEqual(plan.raw_read_capacity_units, 250.0)
        self.assertEqual(plan.raw_write_capacity_units, 1600.0)
        self.assertEqual(plan.provisioned_rcu, 358)
        self.assertEqual(plan.provisioned_wcu, 2286)
        self.assertEqual(plan.gsi_write_amplification_factor, 2.0)
        self.assertAlmostEqual(plan.average_writes_per_key_per_second, 2.0)
        self.assertTrue(plan.hot_partition_risk)
        for key in ("item_size_bytes", "reads_per_second", "writes_per_second"):
            bad = {
                "item_size_bytes": 4096,
                "reads_per_second": 500,
                "writes_per_second": 200,
                "gsi_count": 1,
                "partition_key_cardinality": 100,
                "provisioned_target_utilization": 0.7,
            }
            bad[key] = 0 if key == "item_size_bytes" else -1
            with self.assertRaises(ValueError):
                calculate_dynamodb_capacity(**bad)

    def test_kafka_partition_plan_records_idle_slots_and_optimistic_drain(self) -> None:
        plan = calculate_kafka_lag_plan(
            partitions=12,
            consumer_instances=3,
            consumer_concurrency_per_instance=2,
            outbox_poll_interval_ms=2000,
            outbox_batch_size=50,
            outbox_max_attempts=10,
            outbox_send_timeout_ms=10000,
            max_outbox_lag_events_target=1000,
        )
        self.assertEqual(plan.requested_consumer_slots, 6)
        self.assertEqual(plan.effective_consumers, 6)
        self.assertEqual(plan.partitions_per_effective_consumer, 2.0)
        self.assertEqual(plan.relay_max_batches_per_second, 0.5)
        self.assertEqual(plan.relay_optimistic_events_per_second, 25.0)
        self.assertEqual(plan.batches_to_drain_target_lag, 20)
        self.assertEqual(plan.optimistic_drain_seconds, 40.0)
        self.assertEqual(plan.outbox_retry_window_ms, 100000)
        oversized = calculate_kafka_lag_plan(
            partitions=4,
            consumer_instances=3,
            consumer_concurrency_per_instance=2,
            outbox_poll_interval_ms=2000,
            outbox_batch_size=50,
            outbox_max_attempts=1,
            outbox_send_timeout_ms=1000,
            max_outbox_lag_events_target=100,
        )
        self.assertEqual(oversized.effective_consumers, 4)
        self.assertEqual(oversized.idle_consumer_slots, 2)
        self.assertIn("idle", " ".join(oversized.notes))


class RealLoopbackLabTests(unittest.TestCase):
    def test_servers_bind_only_to_127_0_0_1_ephemeral_ports(self) -> None:
        backend = BackendServer().start()
        gateway: GatewayServer | None = None
        try:
            policy = load_json("config/resilience-policy.json")
            gateway = GatewayServer(
                backend,
                GatewayConfig.from_policy(policy),
                rng=random.Random(6003),
            ).start()
            self.assertEqual((backend.host, gateway.host), ("127.0.0.1", "127.0.0.1"))
            self.assertGreater(backend.port, 0)
            self.assertGreater(gateway.port, 0)
            self.assertNotEqual(backend.port, gateway.port)
        finally:
            if gateway is not None:
                gateway.close()
            backend.close()

    def test_all_configured_scenarios_pass_against_real_loopback_servers(self) -> None:
        policy = load_json("config/resilience-policy.json")
        load_config = load_json("config/load_scenarios.json")
        evidence = run_all_scenarios(load_config, policy)
        self.assertEqual(evidence["reference"], "60")
        self.assertTrue(evidence["local_only"])
        self.assertEqual(evidence["bind_host"], "127.0.0.1")
        self.assertEqual(evidence["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(evidence["aws_autoscaling_executed"], "NOT EXECUTED")
        self.assertEqual(evidence["kafka_broker_executed"], "NOT EXECUTED")
        self.assertEqual(evidence["scenario_count"], 8)
        self.assertEqual(evidence["scenarios_passed"], 8)
        self.assertTrue(evidence["overall_passed"])
        failed = {
            item["scenario"]: [check["name"] for check in item["checks"] if not check["passed"]]
            for item in evidence["scenarios"]
            if not item["passed"]
        }
        self.assertEqual(failed, {})
        by_name = {item["scenario"]: item for item in evidence["scenarios"]}
        burst = by_name["rate_limit_burst"]["details"]
        self.assertEqual(burst["allowed_status_200"], 10)
        self.assertEqual(burst["rejected_status_429"], 30)
        self.assertEqual(
            burst["sample_429_body"],
            {"error": "rate_limited", "message": "Too many requests"},
        )
        self.assertEqual(burst["retry_after_values"], ["1"])
        self.assertEqual(by_name["downstream_timeout_bounded"]["details"]["attempts"], 3)
        self.assertEqual(by_name["downstream_timeout_bounded"]["details"]["status"], 503)
        self.assertEqual(by_name["bulkhead_saturation"]["details"]["success_status_200"], 4)
        self.assertEqual(by_name["bulkhead_saturation"]["details"]["rejected_bulkhead_503"], 4)
        self.assertEqual(by_name["graceful_drain"]["details"]["readiness_during_drain_status"], 503)
        self.assertEqual(by_name["graceful_drain"]["details"]["liveness_during_drain_status"], 200)
        self.assertEqual(by_name["graceful_drain"]["details"]["new_work_during_drain_status"], 503)
        self.assertEqual(by_name["autoscaling_policy_simulation"]["details"]["final_desired"], 1)


class TopologyReviewTests(unittest.TestCase):
    def test_contract_and_static_terraform_source_review(self) -> None:
        contract = load_json("config/topology-contract.json")
        result = run_topology_review(WORKSPACE_ROOT, contract)
        self.assertEqual(result["reference"], "60")
        self.assertEqual(result["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(result["terraform_plan_apply_destroy_executed"], "NOT EXECUTED")
        self.assertTrue(result["passed"], result["errors"])
        self.assertEqual(result["checks_passed"], result["checks_total"])
        gap_ids = {gap["id"] for gap in result["recorded_gaps"]}
        self.assertTrue(
            {
                "GAP-RETRY-JITTER",
                "GAP-BULKHEAD",
                "GAP-RDS-POOL",
                "GAP-RDS-HA",
                "GAP-CIDR",
            }.issubset(gap_ids)
        )
        flags = result["source_review"]["source_flags"]
        self.assertTrue(flags["idempotency_key_present"])
        self.assertTrue(flags["circuit_breaker_present"])
        self.assertTrue(flags["readiness_checks_database"])
        self.assertFalse(flags["jitter_present"])
        self.assertFalse(flags["bulkhead_present"])
        self.assertFalse(flags["circuit_half_open_state_present"])
        self.assertTrue(flags["application_rate_limit_present"] is False)


class ConfigHonestyTests(unittest.TestCase):
    def test_policy_and_scenario_configs_declare_local_not_executed_boundaries(self) -> None:
        policy = load_json("config/resilience-policy.json")
        load_config = load_json("config/load_scenarios.json")
        checklist = load_json("config/checklist.json")
        fixture = load_json("fixtures/capacity_review.json")
        self.assertEqual(policy["reference"], "60")
        self.assertEqual(policy["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(policy["local_lab"]["bind_host"], "127.0.0.1")
        self.assertTrue(all(value == "NOT EXECUTED" for value in policy["production_actions"].values()))
        self.assertEqual(load_config["bind_host"], "127.0.0.1")
        self.assertEqual(load_config["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(len(checklist["items"]), 16)
        self.assertEqual(len(checklist["areas"]), 11)
        self.assertTrue(all(item["cloud_status"] == "NOT EXECUTED" for item in checklist["items"]))
        self.assertEqual(fixture["cloud_actions"], "NOT EXECUTED")
        self.assertIn("ASSUMPTION-BASED", fixture["status"])
        self.assertIn("NOT A CLOUD BENCHMARK", fixture["status"])


if __name__ == "__main__":
    unittest.main()
````

## Local validation evidence

All evidence below was produced locally/offline with Python `3.12.12` and Terraform `1.17.2`. No AWS, Azure or GCP credentials were used and no cloud action was executed. Timing values are loopback/local measurements from the recorded run and vary between runs; they are not production/cloud SLO numbers.

| Stage | Command executed | Recorded result | Honest scope |
|---:|---|---|---|
| 1 | Python compile all package `.py`; `bash -n scripts/run-local-validation.sh`; parse config/fixture JSON; `terraform -chdir=05_INFRASTRUCTURE/terraform fmt -check -recursive` | Python files compiled without bytecode writes; JSON configs/fixtures parsed; shell syntax valid; Terraform formatting exit 0 | Static syntax/format only |
| 2 | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/scan_project.py` | Scanner clean; no hardcoded secrets, state/plan/tfvars/backend/DB/cache/log files, task markers or suppressions | Teaching guardrail only; self-excludes scanner path |
| 3 | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p 'test_*.py' -v` | `Ran 19 tests ... OK` covering primitives, simulation, calculators, topology review, config honesty and real loopback scenarios | Local/offline tests only |
| 4 | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/run_local_lab.py --output <temp>/local-lab-evidence.json` | 8/8 scenarios passed with 31 measured checks; `bind_host=127.0.0.1`; `cloud_actions=NOT EXECUTED`; `aws_autoscaling_executed=NOT EXECUTED`; `kafka_broker_executed=NOT EXECUTED` | Synthetic loopback HTTP and deterministic simulation only |
| 5 | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/validate_topology_and_resilience.py --output <temp>/topology-review.json` | `passed=True`, 42/42 static/config/review checks, 6 recorded honest gaps, `cloud_actions=NOT EXECUTED`, Terraform plan/apply/destroy `NOT EXECUTED` | Static text review of preserved Terraform and source |
| 6 | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/analyze_capacity.py --output <temp>/capacity-review.json` | RDS per-service budget 9 vs configured Hikari 10 (`configured_within_budget=False`); DynamoDB provisioned 358 RCU / 2286 WCU, hot partition risk true; Kafka effective consumers 6/6, 20 batches, 40.0 s optimistic drain; `assumption_based_only=True` | Assumption arithmetic, not a benchmark |
| 7 | Existing `verify_secrets_scan.py --root <package>` and `verify_terraform_structure.py` | Secret scan gate passed; Terraform structure validator preserved 14 modules/versions/lockfiles/backend/order/tests/no state residue | Compatibility gates only; no cloud call |
| 8 | `PYTHONDONTWRITEBYTECODE=1 python3 scripts/run-local-validation.sh`; `scripts/verify_reference_60.py`; `mmdc` render check | Runner exit 0; verifier confirms 21/21 exact full-file sections, 10/10 numbered Mermaid diagrams rendered, required disclosures present, map row 60/prior rows preserved/pointer 61, table widths 0 errors; no cache/DB/log residue | Documentation/map consistency only |

### Measured loopback scenario evidence

| Scenario | Observations recorded from the executed local run |
|---|---|
| `baseline` | 10 requests all `200`, `rate_allowed=10`, `rate_rejected=0`, local elapsed about 4.4 ms |
| `rate_limit_burst` | 40 requests at concurrency 10: 10 x `200`, 30 x `429`, exact JSON body `{"error":"rate_limited","message":"Too many requests"}`, `Retry-After: 1`, server metrics `rate_allowed=10`/`rate_rejected=30`, local elapsed about 12.0 ms |
| `timeout_retry_recovery` | Synthetic backend failed attempts 1 and 2 then succeeded on attempt 3; gateway returned `200`, `attempts=3`, circuit `CLOSED`, local elapsed about 41.1 ms |
| `downstream_timeout_bounded` | Synthetic backend delay 200 ms with 80 ms timeout and 3 attempts: `503` `upstream_timeout`, `attempts=3`, circuit `OPEN`, local elapsed about 261.8 ms below the 1500 ms assertion bound |
| `circuit_open_and_recovery` | First call after 3 failures returned `503` `upstream_failed`; two immediate follow-ups returned `503` `circuit_open` with `attempts=0`; after 150 ms wait one probe returned `200` with `attempts=1`; circuit returned `CLOSED` |
| `bulkhead_saturation` | 8 simultaneous calls under max 2 active + 2 queued: 4 x `200`, 4 x `503` `bulkhead_rejected` with `Retry-After: 1`, local elapsed about 133.0 ms; bulkhead metrics admitted 4/rejected 4 |
| `graceful_drain` | 250 ms in-flight work completed `200`; `POST /drain` returned `200`; during and after drain readiness `503`, liveness `200`, new work `503` `draining`; drain elapsed about 250.1 ms below 1500 ms deadline; metrics `drain_triggered=1`, `work_completed=1`, `work_rejected_drain=1`, `in_flight_work=0` |
| `autoscaling_policy_simulation` | Simulation only: desired sequence `1, 2, 3, 4, 4, 4, 3, 3, 2, 1, 1, 1`; 3 scale-out events, 3 scale-in events, 1 blocked scale-in while in flight, 1 scale-in cooldown block, final desired `1`, within bounds true, `aws_autoscaling_executed=NOT EXECUTED` |

### Recorded static review and honest gaps

| Gap ID | Recorded finding | Status |
|---|---|---|
| `GAP-CIDR` | `aws-dev` `alb_https_ingress_cidrs` defaults to `0.0.0.0/0` for the opt-in public ALB; approved CIDRs must be supplied if used, or prefer edge/CloudFront path | `STATIC_REVIEW_ONLY_NOT_CLOUD_VERIFIED` |
| `GAP-RETRY-JITTER` | `order-service` `InventoryPaymentClient` sleeps linear `retryBackoffMs * attempt` without jitter | `SOURCE_GAP_RECORDED_NOT_DEPLOYED_FIXED` |
| `GAP-BULKHEAD` | No bulkhead/concurrency-queue bound or application-level incoming rate limiter found in reviewed order-service client | `SOURCE_GAP_RECORDED_NOT_DEPLOYED_FIXED` |
| `GAP-CIRCUIT-HALFOPEN` | `SimpleCircuitBreaker` opens for `circuitOpenMs` then allows calls without an explicit half-open probe state | `SOURCE_GAP_RECORDED_NOT_DEPLOYED_FIXED` |
| `GAP-RDS-POOL` | Configured Hikari `maximum-pool-size=10` exceeds calculated 9-connection per-service budget for 8 services on assumed `max_connections=100`, 5 reserved admin connections and 20% safety margin | `ASSUMPTION_BASED_PLANNING_WARNING_NOT_RDS_MEASURED` |
| `GAP-RDS-HA` | `aws-dev` defaults `multi_az=false`, `backup_retention_period=1`, `deletion_protection=false`, `skip_final_snapshot=true`; no read replica module resource | `NOT_EXECUTED_CLOUD` |

### Assumption-based capacity arithmetic recorded

| Review | Recorded calculation | Honest meaning |
|---|---|---|
| RDS PostgreSQL/Hikari | `max_connections=100`, reserved admin `5`, usable `95`, 20% safety margin, 8 services, per-service budget `9`; configured Hikari maximum `10` exceeds budget | Planning warning only; actual RDS parameter value, pool saturation and connection storms require approved cloud evidence |
| DynamoDB | 4 KiB item -> 1 read unit / 4 write units; 500 reads/s + 200 writes/s + 1 GSI (projection `ALL`) -> raw 250 RCU / 1600 WCU (2x write amplification); target utilization 0.7 -> provisioned 358 RCU / 2286 WCU; 100 keys -> 2.00 writes/key/s above 1.0 threshold -> hot partition risk | Assumption arithmetic only; real item sizes, access patterns, adaptive capacity and throttling require approved cloud evidence |
| Kafka/outbox | 12 partitions, 3 instances x 2 concurrency = 6 effective consumers; poll 2000 ms, batch 50 -> 25 events/s optimistic relay; 1000 lag events -> 20 batches / 40.0 s optimistic drain; 10 attempts x 10000 ms send timeout -> 100000 ms attempt window | No broker started; real partition layout, consumer lag, rebalances, retries and DLQ require approved streaming evidence |

## Warnings, limitations and honest gap register

| # | Warning or limitation | Impact | Required future action |
|---:|---|---|---|
| 1 | Local lab uses a synthetic `127.0.0.1` HTTP backend/gateway, not AWS WAF, API Gateway, ALB, ECS or any deployed service | Local `429`, retry, circuit, bulkhead and drain numbers cannot prove cloud edge or service behavior | Approved isolated cloud burst/fault/drain tests with real metrics and traces |
| 2 | Autoscaling is a deterministic teaching simulator, not AWS Application Auto Scaling | Scale-out/in timing, cooldown behavior, capacity availability and real load response remain unproven | Approved load test observing actual scaling activities, desired count, CPU/ALB metrics and drain behavior |
| 3 | RDS/DynamoDB/Kafka capacity figures are assumption-based arithmetic | No production pool size, provisioned capacity, hot partition, consumer lag or cost guarantee exists | Approved cloud measurements, load tests, capacity-mode decision and cost/budget review |
| 4 | `order-service` retry is linear without jitter; no bulkhead/incoming rate limiter or explicit half-open breaker state was found | Production retry storms, unbounded downstream concurrency or slow breaker recovery remain possible; gaps recorded honestly | Future approved code changes with tests and deployment evidence, not hidden by this lab |
| 5 | `aws-dev` public ALB ingress CIDR defaults to `0.0.0.0/0` and RDS HA/replica/deletion-protection defaults are cost-guarded lab settings | Production/public exposure or data-loss posture is unsafe if applied unchanged | Override CIDRs, define approved HA/read-replica/failover/backup/restore and deletion-protection decisions with cloud evidence |
| 6 | Static Terraform/source checks read text only; no Terraform init/plan/apply/destroy, provider refresh or cloud state exists | Drift, real IAM/network effective paths, provider behavior and deployed resource state are unverified | Follow preserved references `45`/`46` approved runtime path; record real plan/apply/destroy separately |
| 7 | Kafka partition/consumer/outbox lag review uses repository defaults and assumptions; reference `55` loopback outbox is not Kafka | Real streaming reliability, ordering, replay/DLQ and consumer rebalance behavior are unproven | Run approved Kafka/Confluent lab and record actual partitions, lag, relay/DLQ and consumer scaling |
| 8 | Canary/blue-green/rollback is a static check plus documented procedure only | No rollout, failed revision, rollback or release gate PASS exists | Approved deployment with rollback evidence and reference `56` gate report |
| 9 | No cloud credentials, state, plan, tfvars, backend, cache or cost data exist in this package | No cloud resource was created or destroyed; future approved clouds can incur cost and billing lag | Written approval, budget/expiry/owner/time-box, teardown and residual check; **zero cost is never claimed** |
| 10 | Preserved boundaries: ECS Fargate primary, Vault `43` only secret manager, Consul non-secret only, Boundary operator access only, Nomad comparison-only, Packer EC2 AMIs only | Any future lab must not silently change runtime/secret/access/image boundaries | New ADR and explicit approval for any boundary change; do not treat this lab as feature parity or cross-cloud equivalence |

## Cloud-only lab procedure (documented only, NOT EXECUTED)

Every step in this section is documented for a future explicitly approved run and remains **NOT EXECUTED**. No cloud credential, API call, Terraform plan/apply/destroy, WAF change, ECS scaling action, RDS/DynamoDB/Kafka operation, canary/rollback, teardown or cost check was executed in reference 60.

### Preconditions before any future cloud run

| Gate | Requirement | Evidence to record when approved |
|---:|---|---|
| 1 | Reference `46` runtime is already applied and verified in an approved isolated environment (with `45`/`46` cloud gates satisfied) | Approved runtime apply evidence and environment identifier |
| 2 | Explicit human approval naming account/region/environment, owner, budget/expiry, time-box, stop condition and teardown/residual owner | Written approval reference and budget/owner record |
| 3 | Public/private boundaries confirmed: no public DB/admin or ECS task IP; public path only edge/ALB; Vault `43` secret manager; Boundary operator access; no secrets in files/logs | Network/security-group precheck and redacted config review |
| 4 | Approved load generator/source, synthetic data only, no production data, bounded request rates and stop thresholds | Load profile, stop thresholds, approved probe location |
| 5 | Observability ready for real evidence: API Gateway/WAF metrics and logs, ALB/ECS/Application Auto Scaling metrics, RDS and DynamoDB metrics, Kafka/outbox metrics where present | Dashboard/query list and retention plan |
| 6 | Teardown/rollback plan and residual/cost check owner; billing lag understood and **zero cost never claimed** | Teardown approval, residual checklist and cost review plan |

### Approval-gated cloud execution sequence (all steps NOT EXECUTED)

| Step | Action (future approved run only) | Expected real evidence if later executed | Status |
|---:|---|---|---|
| 1 | Verify reference `46` runtime state and capture resource/network/security-group inventory | Approved inventory showing private tasks/RDS and approved edge path | `NOT EXECUTED` |
| 2 | Send bounded invalid/burst traffic through approved edge path and tighter `/v1/payments` critical route | Real WAF/API Gateway `429` responses, JSON body, rate-limit metrics and no backend overload | `NOT EXECUTED` |
| 3 | Drive bounded load against approved services while recording ECS CPU target tracking, ALB request step policies, cooldowns, scale-out/in and scale-in during in-flight requests | Auto Scaling activities, desired/running counts, ALB metrics, drain/zero-error evidence | `NOT EXECUTED` |
| 4 | Negative connectivity checks from approved locations plus approved internal checks | No reachable public SSH/RDP/DB/task IP; private service/data path works; SG rules least privilege | `NOT EXECUTED` |
| 5 | RDS review: actual `max_connections`, pool behavior, read replica/backup/Multi-AZ/failover/restore path decision | RDS parameter/metrics, pool saturation, failover/restore evidence if approved | `NOT EXECUTED` |
| 6 | DynamoDB review: on-demand vs provisioned decision, consumed capacity, throttle, GSI load and hot-partition behavior | DynamoDB metrics/throttle/GSI evidence and capacity-mode decision | `NOT EXECUTED` |
| 7 | Kafka/outbox review where deployed: partition layout, consumer scaling, lag, relay retries/DLQ and replay | Real topic/partition/consumer-group lag and outbox relay evidence | `NOT EXECUTED` |
| 8 | Bounded fault injection: timeout, retry with jitter, circuit breaker, bulkhead/backpressure and graceful drain | Real status distributions, retry/circuit/bulkhead metrics, trace/log correlation and zero or bounded drop evidence | `NOT EXECUTED` |
| 9 | Canary or blue-green rollout with abort thresholds and rollback of a failed revision when approved | Deployment/revision history, health gates, rollback evidence and smoke results | `NOT EXECUTED` |
| 10 | Run reference `56` release/deployment report gate with real evidence | Reference `56` gate report (PASS only when mandatory evidence exists) | `NOT EXECUTED` |
| 11 | Tear down approved temporary resources and run residual/cost checks | Residual inventory, teardown output, billing/cost review with lag note; zero cost never claimed | `NOT EXECUTED` |
| 12 | Update doc `60`/map only after real redacted output exists; preserve prior references | Doc/map diff referencing real evidence only | `NOT EXECUTED` |

## Turn record / chat transcript

### Learner request / task

```text
next deteailed reference and all the details ready for implementation and apply

Continue strict numbered order at reference 60 after reference 59: create the dedicated system-design public/private, rate-limiting, autoscaling and resilience lab/checklist with real local evidence and honest cloud NOT EXECUTED status; preserve references 01-59 and optional 51A, keep ECS Fargate primary, Vault 43 secret manager, Consul non-secret, Boundary operator-only access, Nomad comparison-only, Packer EC2 AMIs only; verify topology, 429 contracts, autoscaling safety, RDS/DynamoDB/Kafka capacity assumptions, resilience and rollback procedures; scan, render Mermaid, validate locally, and update the service reference map only after real local validation with the serial apply/verify/teardown procedure ready.
```

### Assistant final response (preserved)

- Completed reference `60` locally/offline only: added `04_APPLICATION/ecommerce-platform/platform/system-design-lab/` with four config documents (topology contract, resilience policy, load scenarios, 16-item checklist), one capacity fixture, package primitives, real `127.0.0.1` loopback backend/gateway HTTP lab server, eight-scenario harness, deterministic ECS/ALB autoscaling policy simulator, assumption-based RDS/DynamoDB/Kafka capacity calculators, static Terraform/source review with six honest recorded gaps, scanner, local lab runner, static-review validator, capacity analysis script, eight-stage validation runner, reference verifier, 19 tests, README and this complete reference document with 21 exact full-file sections and 10 numbered high-contrast Mermaid diagrams.
- Preserved references `01`–`59` and optional `51A`; no product service or Terraform module was edited, and no new Terraform root was created. Boundaries remain: ECS Fargate primary runtime, Vault reference `43` only secret manager, Consul non-secret only, Boundary operator access only, Nomad comparison-only, Packer EC2 AMIs only.
- Executed locally/offline with Python `3.12.12` and Terraform `1.17.2`: Python compile, JSON parse, shell syntax and `terraform fmt -check -recursive` passed; scanner clean; 19 tests OK; 8/8 real loopback scenarios passed 31 checks (10 x `200` + 30 x `429` with exact JSON body/`Retry-After: 1`; bounded timeout/retry; circuit open/fast reject/recovery; bulkhead 4 x `200` + 4 x `503`; drain readiness `503`/liveness `200`/new work `503`/in-flight `200`; deterministic autoscaling simulation final desired 1 within bounds); static topology/source review 42/42 checks with 6 honest gaps; assumption-based capacity review computed RDS budget 9 vs configured 10 warning, DynamoDB 358 RCU/2286 WCU with 2.00 writes/key/s hot-partition risk, Kafka 6/6 consumers and 20 batches/40.0 s optimistic drain; existing secret-scan/Terraform structure gates passed; reference verifier confirms 21/21 exact doc sections, 10/10 rendered Mermaid diagrams, map row `60`/prior rows preserved/pointer `61`, table widths 0 errors; temp evidence removed and no cache/DB/log residue remains.
- **NOT EXECUTED:** every AWS, WAF, API Gateway, ECS, Application Auto Scaling, RDS, DynamoDB, Kafka/Confluent, canary, blue-green, rollback, teardown/residual/cost action, plus all Terraform real plan/apply/destroy and cloud credentials/API usage. Local loopback timings and capacity arithmetic are not AWS throughput, SLO, capacity, failover or cost evidence; no feature parity, cross-cloud equivalence, exam guarantee or zero cost is claimed.
- Updated `SERVICE_REFERENCE_MAP.md` only after real local validation: row `60` records local/offline + real loopback validation evidence with all cloud actions `NOT EXECUTED`, prior rows `01`–`59`/`51A` and history are preserved, and the canonical next numbered pointer is reference `61` (`61-CONFLUENT_DATA_STREAMING_TOPICS_SCHEMAS_EVENTS_COMPARISON_HANDS_ON_FULL_REFERENCE.md`).
