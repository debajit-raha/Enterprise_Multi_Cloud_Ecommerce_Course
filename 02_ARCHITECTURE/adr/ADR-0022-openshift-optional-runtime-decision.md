# ADR-0022: OpenShift Is an Optional Isolated Comparison Lab — ECS Fargate Remains Primary Runtime

- Status: **PROPOSED — human approval required before any cluster/cloud apply; ECS Fargate remains the accepted primary runtime and this ADR does not change it.**
- Date: 2026-12-19
- Owners: Architecture owner + platform/infrastructure owner (not assigned)
- Related work packages: ARCH-01, OPS-01, INFRA-02, reference 57
- Related ADRs: ADR-0001 (service decomposition and primary runtime), ADR-0013 (local-first/disposable cloud), ADR-0021 (HashiCorp ecosystem; ECS Fargate remains primary)

## Story analogy

The school already has its main teaching kitchen with a fixed layout (the AWS ECS Fargate platform:
Terraform-owned VPC, ECR, ECS services, ALB/API Gateway, RDS/Aurora, DynamoDB, S3 and observability).
A neighbouring cooking school uses a different, movable kitchen system (OpenShift/Kubernetes). The
school may rent a **small separate practice kitchen across town for one time-boxed comparison class**
(`ecom-openshift-lab`): it has its own room key (namespace), its own lockers (namespaced RBAC), its
own tray limits (ResourceQuota/LimitRange), its own door rules (NetworkPolicy), its own ingredients
(secrets injected out of band) and its own fire-extinguisher plan (teardown/residual). It must not
move any food, knives, keys or students between the two kitchens, and the class is **not** a reason
to replace the main kitchen. If the school later decides OpenShift should become a second main
kitchen, that is a new, separately approved decision with a migration, cost, operations and
rollback plan.

## Context and problem

The blueprint and roadmap include an optional OpenShift/ROSA comparison lab (reference 57) after
the release/deployment gate. Existing architecture keeps ECS Fargate as the primary AWS runtime
(ADR-0001, ADR-0021) and states that services outside the approved production path (including
EKS/OpenShift) are `OPTIONAL COMPARISON LAB` or `DO NOT DEPLOY WITHOUT ADR`. A learner may ask
whether OpenShift should replace or accompany ECS Fargate. Without an explicit decision, a lab
could accidentally create shared namespaces, cluster-admin permissions, public services, committed
secrets or unmanaged cloud clusters that overlap the Terraform ECS platform.

## Decision drivers

- Keep ECS Fargate as the approved primary runtime and keep Terraform as the only owner of the
  production-style AWS platform.
- Provide a small, realistic, isolated OpenShift teaching lab with its own namespace, RBAC,
  registry/image digest, out-of-band secrets, probes, autoscaling, NetworkPolicies, quotas, Route
  and PDB.
- No overlap with Terraform resources, CDK labs, Azure/GCP slices or other cloud tracks.
- Cost/time safety: opt-in, time-boxed, budget/expiry approval, teardown and residual check,
  never claim zero cost.
- Strong security defaults: restricted pod security, non-root, read-only root filesystem,
  no privileged/hostPath/hostNetwork, no NodePort/LoadBalancer Service, no committed Secret,
  default-deny NetworkPolicy, least-privilege namespaced RBAC, image pinned by immutable digest.
- Honest evidence: do not claim OpenShift is implemented/deployed until a real approved cluster
  apply, smoke, autoscaling/network-policy verification and teardown/residual evidence exist.

## Options considered

1. **Replace ECS Fargate with OpenShift as the primary runtime.** Rejected: would require a new
   ADR, rewrite Terraform runtime/edge/identity/operations, invalidate applied references 45–56
   and add operational cost/complexity without learner need.
2. **Run OpenShift as a second production-style runtime in parallel.** Rejected: doubles attack
   surface, cost, Kubernetes/OpenShift operations and secret/registry/network ownership.
3. **Offer an optional isolated OpenShift comparison lab only, retaining ECS Fargate as primary.**
   **Chosen, subject to human approval of any actual cluster/cloud apply.**
4. **Ignore OpenShift completely.** Rejected: misses the blueprint comparison/teaching objective
   and the learner's runtime decision question.

## Decision

1. **ECS Fargate remains the primary AWS runtime** per ADR-0001/ADR-0021. This ADR does not approve
   OpenShift as a primary or additional production runtime, and it does not change references 45–56.
2. OpenShift is **optional, isolated, comparison/teaching-lab only**. It runs under the dedicated
   namespace `ecom-openshift-lab` with its own labels, ServiceAccounts, namespaced RBAC, quotas,
   limit range, NetworkPolicies, ResourceQuota, PDB, HPA, ClusterIP Service and TLS-edge Route.
3. No resource, namespace, network, image registry/repository, service account, secret, database,
   Kafka topic or IAM role is shared with the Terraform ECS platform, CDK isolated labs, Azure/GCP
   slices or other tracks. The lab uses a pinned synthetic probe workload image reference and a
   non-secret ConfigMap script; the runtime Secret is created out of band and never committed.
4. The lab must be applied only to an explicitly approved disposable cluster choice: OpenShift
   Local/CRC on a workstation or an approved managed ROSA/Kubernetes cluster, after recorded human
   approval of cluster/account/region, budget/expiry, namespace ownership, image pull method,
   teardown owner and time-box. Local offline manifests/kustomize/probe validation is allowed
   without cluster; cluster apply is **NOT EXECUTED** until approval.
5. If a human later wants OpenShift as an additional or primary runtime, a **new ADR with explicit
   human approval** must define architecture, migration, CI/CD, security, cost, operations,
   rollback and teardown. Until then the answer to "Is OpenShift required?" is: **No — ECS
   Fargate remains primary; OpenShift is an optional isolated lab only.**
6. The lab must carry tags/labels for `owner`, `purpose`, `expiry`, `iac-owner`, `data-class=synthetic`,
   `cost-center`, `track=openshift-isolated-lab` and be time-boxed; teardown removes the namespace
   and cluster resources (if cluster is disposable) or all namespaced resources, then performs a
   residual check including RBAC, quotas, routes, image streams/builds, PVCs, LoadBalancer/NodePort
   services, cluster-scoped leftovers, registry images and billing lag. **Zero cost is never claimed.**
7. Pinned compatibility evidence must be recorded in reference 57: chosen OpenShift/Kubernetes
   version, action/image digest, offline `kubectl kustomize` render output, validator result,
   probe loopback smoke, cluster apply/smoke/HPA/NetworkPolicy evidence only when actually run.

## Why this decision

- It preserves the approved primary architecture and applied work.
- It still teaches OpenShift namespace/RBAC/Route/probe/HPA/NetworkPolicy/security concepts in a
  bounded, reversible lab.
- It makes the "not primary runtime" and "no shared resources" boundaries explicit and testable.
- It prevents accidental cost, public exposure and cluster-scoped permission creep.

## What we give up

- The OpenShift lab does not run the eight real Java services or full checkout saga by default; it
  uses a small synthetic probe workload to teach platform behavior safely.
- Actual cluster/ROSA apply, autoscaling under load, route/TLS verification and real OpenShift
  version compatibility are not proven by offline manifests alone.
- A future decision to adopt OpenShift as an additional runtime remains open and requires a new ADR.

## When this hurts

An operator wanting to run the full ecommerce platform on OpenShift will find only a bounded probe
lab and no production manifest set. That is deliberate: expanding scope requires a new approved ADR,
real service images/config, data/Kafka/Keycloak integration, ingress/WAF/observability mapping,
CI/CD and teardown plan.

## Consequences and trade-offs

Positive: explicit runtime decision; isolated namespace/network/RBAC/quota/Route/HPA/PDB manifests;
pinned image/probe; offline real kustomize render/validation; reusable teardown/residual checklist;
no changes to primary ECS/Terraform platform.

Negative: additional lab artifacts and cluster prerequisite; OpenShift cluster resources may cost
money if managed ROSA/cloud cluster is used; compatibility evidence cannot be fully verified
offline; some OpenShift APIs (Route, SCC/Pod Security) differ from vanilla Kubernetes.

Mitigations: opt-in/local-only default; offline kustomize validation and loopback probe test;
time-box/expiry/budget approval; minimal namespace-scoped resources; no cluster-admin; no committed
secrets; teardown/residual runbook with billing-lag warning.

## Security and privacy impact

- Namespace enforces restricted Pod Security labels; pod/container security contexts are non-root,
  seccomp RuntimeDefault, drop ALL capabilities, allowPrivilegeEscalation false, readOnlyRootFilesystem.
- No hostNetwork/hostPath/privileged containers; no NodePort/LoadBalancer Service; Route uses TLS
  edge termination with HTTP→HTTPS redirect and no custom host; NetworkPolicy default denies
  ingress/egress with only DNS egress and port 8080 ingress from OpenShift ingress/same namespace.
- ServiceAccount token automount disabled for workload; separate observer Role is namespaced,
  read-only for pods/services/endpoints/events/configmaps and pods/log; no Secret read and no
  wildcard/cluster role.
- No Secret manifest is committed; runtime Secret `ecom-openshift-lab-runtime` is created out of
  band with synthetic values and referenced with `optional: false`; no secrets in ConfigMap or Git.
- No production/customer data; only synthetic probe responses and non-secret config.

## Cost and operational impact

- OpenShift Local/CRC uses local workstation CPU/RAM/disk; an approved ROSA or managed cluster
  bills hourly plus registry/load balancer/storage/logging costs and can leave cluster-scoped or
  cloud residuals if not fully destroyed.
- Lab is time-boxed by `expiry` label and approval; HPA maxReplicas is bounded to 4 and resource
  quota caps CPU/memory/pods. Teardown/residual check is mandatory; billing lag means zero cost is
  never claimed.
- No cloud/paid cluster is created or destroyed by local validation.

## Local development impact

- Offline validation requires `kubectl` kustomize support and Python/PyYAML (already used by
  reference 56); no `oc`, OpenShift Local daemon, Docker daemon, ROSA login or cloud CLI is used
  locally.
- Probe server runs locally with Python for health/endpoint smoke; manifests render via
  `kubectl kustomize` and are policy-validated offline.
- If a future approved cluster is used, image pull secret/base registry access and `oc`/kubectl
  context must be prepared by the human owner.

## Cloud deployment and teardown impact

- Before cluster apply, record approval for cluster type/account/region, expiry/time-box, budget,
  namespace ownership, image pull method, approved kubeconfig context and teardown/residual owner.
- Apply only the rendered `ecom-openshift-lab` manifests after creating the runtime Secret out of
  band; verify pods ready, probes, Route TLS redirect, NetworkPolicy deny/allow behavior, HPA
  bounds, RBAC and resource limits.
- Teardown deletes the namespace (or all lab resources), waits for termination, then checks for
  residual namespaced/cluster-scoped/cloud/registry resources and reports owner/cost/manual action;
  billing lag and residual charges are disclosed and zero cost is never claimed.

## Testing and evidence required

- Offline: `kubectl kustomize 05_INFRASTRUCTURE/openshift-lab` renders all resources; validator
  checks isolation, labels, quota/limits, RBAC, NetworkPolicies, probes, security contexts, pinned
  image digest, HPA/PDB, Route TLS, no Secret/NodePort/LoadBalancer/cluster role/no shared names.
- Real local loopback: probe server responds HTTP 200 UP on `/health/live`/`/health/ready` and
  `/api/info`, 404/405 as designed.
- Cluster/cloud only after approval: real namespace/apply status, pod readiness, Route/TLS/redirect
  smoke, NetworkPolicy deny/allow tests, metrics/HPA scale test, teardown namespace deletion and
  independent residual check — all currently **NOT EXECUTED**.

## Official references

- Workspace: `02_ARCHITECTURE/adr/ADR-0001-service-decomposition.md`,
  `02_ARCHITECTURE/adr/ADR-0021-hashicorp-ecosystem.md`, `02_ARCHITECTURE/INFRASTRUCTURE_AND_CLOUD_MAPPING.md`,
  `02_ARCHITECTURE/OPEN_DECISIONS_RESOLUTION.md`, `02_ARCHITECTURE/DECISION_LOG.md` (D-077 area).
- Reference `57` full guide and `05_INFRASTRUCTURE/openshift-lab/` manifests.
- OpenShift/Kubernetes official documentation and version compatibility must be verified at cluster
  apply time; no external URLs are asserted as verified here.
