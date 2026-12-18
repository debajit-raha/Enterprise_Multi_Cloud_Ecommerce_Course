# 57 — OpenShift Isolated Lab and Runtime Decision: ADR-0022, Kustomize Manifests, Offline Validator, Probe Smoke and Full Reference

> **Reference order:** numbered reference `57` in strict canonical order immediately after reference `56`; references `01`–`56` and optional `51A` remain preserved.
> **Document file:** `04_APPLICATION/ecommerce-platform/docs/57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md`
> **Service/scope:** explicit runtime decision ADR-0022 plus optional isolated OpenShift comparison lab under `05_INFRASTRUCTURE/openshift-lab/` with kustomize manifests, probe server, offline renderer/policy validator, tests, scanner and runner.
> **Decision answer:** **ECS Fargate remains the primary AWS runtime per ADR-0001/ADR-0021; OpenShift is NOT required as primary or additional production runtime. OpenShift is an optional, isolated, time-boxed comparison/teaching lab only, subject to human approval before any cluster/cloud apply. A new human-approved ADR is required to make OpenShift an additional/primary runtime.**
> **Environments:** offline render/validation and loopback probe only; **no OpenShift Local/CRC, ROSA, Kubernetes/kind/minikube cluster, Docker daemon, `oc`, kubeconfig context, cluster apply, Route/TLS/HPA/NetworkPolicy runtime test, cloud API or cloud resource was executed; all cluster/cloud actions are `NOT EXECUTED`.**
> **Document status:** **IMPLEMENTED AND VALIDATED LOCALLY/OFFLINE ON 2026-12-19.** Real offline `kubectl kustomize` rendered **17 resources** deterministic; validator passed **190+ checks**; probe loopback smoke passed `/health/live`, `/health/ready`, `/api/info`, 404 and 405; **8 tests OK**; scanner and secret-scan gates passed; reference validator confirmed **18/18 exact full-file sections**, 10 numbered Mermaid diagrams, ADR decision/lab/probe/map invariants. **Cluster/cloud apply/verify/teardown/residual are NOT EXECUTED.**
> **Applied in actual repository:** **ADR-0022, OPENSHIFT LAB MANIFESTS/PROBE/SCRIPTS/TESTS/README AND DOC CREATED AND LOCALLY/OFFLINE VALIDATED; NO OPENSHIFT/KUBERNETES/ROSA/CLOUD CLUSTER CREATED, MODIFIED OR DESTROYED; NO CLOUD COST CREATED.**
> **Predecessor reference:** `56-RELEASE_DEPLOYMENT_REPORT_GATE_AND_FINAL_AUDIT_FULL_REFERENCE.md` (local/offline release gate/workflows validated; cloud deployment/release actions NOT EXECUTED).
> **Canonical successor in numbered queue:** `58-HASHICORP_PACKER_CONSUL_BOUNDARY_NOMAD_ECOSYSTEM_LAB_FULL_REFERENCE.md` (reference `58`, not yet created).
> **Governing decisions:** `02_ARCHITECTURE/adr/ADR-0001-service-decomposition.md`, `02_ARCHITECTURE/adr/ADR-0021-hashicorp-ecosystem.md`, `02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md`, `02_ARCHITECTURE/INFRASTRUCTURE_AND_CLOUD_MAPPING.md`, `02_ARCHITECTURE/OPEN_DECISIONS_RESOLUTION.md`.
> **Future cluster/apply instruction:** when the learner later asks to apply this lab after approval/setup, follow the serial approval → runtime Secret out of band → kustomize render/apply → verify pods/probes/Route TLS/NetworkPolicy/HPA/RBAC/quotas → time-boxed teardown/residual procedure in this document, validate/test every step with real output, and update this specific `.md` only after real execution. Until then every cluster/cloud line remains **NOT EXECUTED**.

## Clear classification

- **IMPLEMENTED AND EXECUTED LOCALLY/OFFLINE IN THIS SLICE:**
  - Explicit decision ADR-0022 `02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md`: ECS Fargate remains primary runtime; OpenShift is optional, isolated, comparison/teaching-lab only; no resource/namespace/network/registry/secret/database/Kafka/IAM sharing with Terraform ECS/CDK/Azure/GCP; actual cluster/cloud apply requires human approval of cluster/account/region, budget/expiry/time-box, namespace owner, image pull, kubeconfig context and teardown/residual owner; new ADR required for any additional/primary runtime; zero cost never claimed.
  - Isolated OpenShift lab under `05_INFRASTRUCTURE/openshift-lab/`: `kustomization.yaml`, namespace, ResourceQuota + LimitRange, namespaced RBAC, three NetworkPolicies, Deployment, ClusterIP Service, TLS-edge Route, HPA v2, PDB, stdlib synthetic probe server and Kustomize ConfigMap generators.
  - Security/isolation guardrails: namespace `ecom-openshift-lab` only; required owner/purpose/expiry/iac-owner/data-class/cost-center/track/isolated-from labels; restricted Pod Security labels; single replica pinned image `python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c`; non-root/read-only rootfs/drop ALL capabilities/seccomp RuntimeDefault; no hostNetwork/hostPath/privileged; no committed Secret (out-of-band Secret ref `optional: false`); no NodePort/LoadBalancer; no ClusterRole/ClusterRoleBinding/cluster-admin/wildcards; no Secret read in observer Role; default-deny NetworkPolicy with DNS-only egress port 53 and ingress port 8080 only from `openshift-ingress`/same namespace; no ipBlock/`0.0.0.0/0`; HPA min 1/max 4 CPU 70%; PDB minAvailable 1; Route edge TLS + HTTP→HTTPS redirect with no hardcoded custom host; ResourceQuota zero NodePort/LoadBalancer/PVC and bounded CPU/memory/pods/routes/configmaps/secrets/deployments.
  - Real offline Kustomize renderer/validator `scripts/validate_lab.py`: renders 17 resources with `kubectl kustomize`, validates 190+ policy checks and optionally launches `probe_server.py` on `127.0.0.1` ephemeral port for loopback smoke.
  - 8 offline tests `tests/test_openshift_lab.py`: deterministic kustomize render/policy, no Secret/cluster RBAC, generated ConfigMap refs, security/quota/Route/HPA/PDB checks, unsafe mutation rejection (mutable tag, LoadBalancer, Secret, ClusterRole, privileged, hostPath, no TLS, wildcard RBAC), ADR decision boundary, probe loopback endpoints, YAML/no shared markers.
  - Scanner `scripts/scan_project.py`, runner `scripts/run-local-validation.sh`, validator `scripts/verify_reference_57.py`, README and this full reference with 18 exact full-file sections and 10 numbered high-contrast Mermaid diagrams.
- **EXECUTED LOCALLY/OFFLINE (proven):**
  - Python `3.12.12` + PyYAML + `kubectl kustomize` v5.8.1 offline: **17 rendered resources**, deterministic across two renders; validator **192 checks passed**, 0 errors; rendered SHA-256 recorded in local evidence.
  - Probe loopback smoke: `/health/live` 200 UP, `/health/ready` 200 UP, `/api/info` 200 synthetic, `/missing` 404 JSON, `POST /health/live` 405 JSON; no external network.
  - Tests: **8 tests OK**; scanner clean; existing secret-scan gates passed for lab and ADR directory; reference validator 18/18 exact sections, 10 Mermaid diagrams, map row `57`/pointer `58`, table widths 0 errors; `mmdc` rendered 10/10 diagrams into temporary output.
- **DOCUMENTED PROCEDURES — NOT EXECUTED AGAINST CLUSTER/CLOUD (require separate explicit approval):**
  - No OpenShift Local/CRC, ROSA, Kubernetes, kind, minikube, Docker daemon, `oc`, kubeconfig context or cluster admin call was used. `kubectl kustomize` is an offline renderer only; no `kubectl apply`/`oc apply`, `oc new-project`, Route admission, TLS certificate issuance, CNI NetworkPolicy enforcement, metrics-server/HPA scaling, SCC admission, Secret creation, image pull or cluster teardown was executed.
  - No cloud API, budget/billing check, cluster cost estimate, registry push/pull or time-boxed cluster destroy happened. No paid ROSA/managed cluster was created.
  - No full Java ecommerce services, checkout saga, Kafka/Keycloak/PostgreSQL, real catalog API, ingress/WAF, observability stack or Azure/GCP resources are part of this probe lab.
- **BRUTAL HONESTY — WHAT THIS SLICE DOES NOT PROVE:**
  - Offline kustomize/YAML validation and loopback probe smoke prove manifest structure, policy guardrails, deterministic rendering and probe endpoint behavior only; they do not prove real OpenShift admission, SCC/Pod Security enforcement, Route/TLS/redirect/certificate behavior, CNI NetworkPolicy enforcement, HPA metrics/scaling, PDB disruption behavior, quota enforcement, image pull availability, OpenShift/Kubernetes version compatibility, cluster cost or teardown.
  - The lab workload is a synthetic Python probe, not the eight Java services or full e-commerce flow. The pinned Docker Hub Python image digest was read from registry metadata at authoring time; approved cluster may require Red Hat certified images/registry pull secret/architecture verification. No feature parity or cross-cloud equivalence is claimed.
  - ADR-0022 is **PROPOSED** (human approval required before any cluster/cloud apply); it preserves ECS Fargate as primary and does not approve OpenShift as a primary or additional production runtime. Actual lab apply requires explicit human approval/time-box/budget/expiry/teardown/residual owner; zero cost is never claimed and billing lag/residual charges are disclosed.
  - No OpenShift cluster/cluster-scoped resource, external DNS/TLS, cluster monitoring, image registry/build or cloud network/security group/firewall is configured or proven. Cluster-scoped leftovers, registry images, PVCs, LoadBalancer/NodePort services, Route/DNS records, monitoring/logging data and cloud control-plane charges can remain after namespace deletion if a managed cluster is used; independent residual check is mandatory later.
  - Earlier references `01`–`56` and optional `51A` are unchanged; only map tracker is updated.
- **Removed files:** None.

## Start here

**Story in plain words (the school kitchen and the borrowed practice kitchen):** The school's main teaching kitchen is the **AWS ECS Fargate platform** owned by Terraform. It has the permanent ovens, labelled shelves, lockers, delivery door and fire plan already built and validated. A different company sells a movable kitchen system called **OpenShift/Kubernetes**. The school asks: *"Should we throw away our main kitchen and cook only there, or run two main kitchens side by side?"* The answer in **ADR-0022** is **no**: ECS Fargate stays primary; running a second production kitchen would double keys, doors, cleaning, cost and fire risk.

Instead, the school may rent a **small separate practice kitchen across town for one time-boxed comparison class** (`ecom-openshift-lab`). It has its own room key (**namespace** `ecom-openshift-lab`), its own lockers (**ServiceAccounts/RBAC**), tray limits (**ResourceQuota/LimitRange**), door rules (**NetworkPolicy**), fire-size limits (**HPA/PDB**), a sealed ingredient drawer (**runtime Secret created out of band**, never written in the recipe book), a pinned ingredient box ID (**immutable digest image**, not a reusable tag), a clearly marked serving window (**Route with TLS edge/redirect**, no custom hostname), and health bells (**startup/liveness/readiness probes**). Nothing is shared with the main kitchen or the other cloud classrooms.

**What was really rehearsed today:** The school used an offline layout renderer (`kubectl kustomize`, no cluster needed) to draw the whole practice kitchen and checked **17 pieces of equipment** against **192 safety/isolation rules**. It also started the tiny probe bell on the classroom loopback (`127.0.0.1`) and verified `/health/live`, `/health/ready`, `/api/info`, missing path `404` and write-method `405`. It ran **8 automated tests**, including trying to sneak in unsafe changes (mutable `latest` image, public `LoadBalancer`, committed Secret, cluster-wide `ClusterRole`, privileged container, hostPath mount, missing TLS, wildcard RBAC) and confirming the validator rejects every one.

**What did NOT happen:** No practice kitchen was actually rented or turned on. No OpenShift Local/CRC/ROSA/Kubernetes/kind/minikube cluster, Docker daemon, `oc`, kubeconfig context, `kubectl apply`, image pull, Secret creation, Route/TLS, NetworkPolicy runtime test, HPA scaling, quota enforcement, cluster teardown or cloud call happened. Everything cluster/cloud is **NOT EXECUTED**. The lab is optional, isolated and **not** a second main kitchen. If the school later wants OpenShift as an additional or primary runtime, that needs a **new human-approved ADR** with migration, CI/CD, security, cost, operations, rollback and teardown plan—until then ECS Fargate remains primary and no feature parity or cross-cloud equivalence is claimed. When the learner later asks to apply after approval, follow the serial cluster procedure in this document, the repository Secret must be created out of band with synthetic values, typed confirmation is required for namespace/cluster teardown, residual check includes billing lag, and **zero cost is never claimed**.

### Real-life analogy mapped to technical concepts

| Real-life thing | Technical concept here | What we do / why it helps | What goes wrong if skipped |
|---|---|---|---|
| One main kitchen stays main | ADR-0022 + ADR-0001/ADR-0021: ECS Fargate remains primary runtime | Prevents destabilising the validated platform and applied references. | A second runtime silently becomes production without migration/cost/ops plan. |
| Separate practice kitchen across town | Dedicated namespace `ecom-openshift-lab` + no shared Terraform/CDK/Azure/GCP resources | Gives clear isolation and blast-radius boundary. | Namespace/network/secret/registry collisions with primary platform. |
| Room key, lockers and visitor badge | Namespaced RBAC, ServiceAccounts with automount false, read-only observer Role | Least privilege inside lab; no cluster-admin or Secret read. | Workload or observer gets cluster-wide or secret access. |
| Tray and oven limits | ResourceQuota + LimitRange + bounded HPA/PDB | Prevents runaway CPU/memory/pods and zero NodePort/LoadBalancer/PVC. | Cluster resource exhaustion or accidental public service. |
| Door rules and no shared corridors | Default-deny NetworkPolicy + DNS-only egress + bounded port 8080 ingress | Blocks cross-namespace/internet traffic; allows only required paths. | Probe/pod reaches internet, other namespaces or sensitive services. |
| Sealed ingredient drawer created elsewhere | Runtime Secret created out of band; SecretRef optional false; no committed Secret | Keeps credentials out of Git while making required dependency explicit. | Secret committed to Git or pod silently starts without required config. |
| Sealed ingredient box ID | Pinned image `python:3.12.12-slim@sha256:f3fa...` | Reproducible immutable image reference; no `latest`. | Mutable tag changes behavior between review and deploy. |
| Health bells | startupProbe/livenessProbe `/health/live`, readinessProbe `/health/ready` | Demonstrates probes and safe rollout/rollback settings. | Broken pod receives traffic or hangs rollout. |
| Serving window with redirect | ClusterIP Service + OpenShift Route edge TLS + HTTP→HTTPS redirect | Controlled ingress with TLS/redirect and no hardcoded custom host. | Insecure/public NodePort/LoadBalancer or broken ingress. |
| Fire-size plan | HPA min1/max4 CPU70%, PDB minAvailable1 | Bounded scaling and disruption behavior. | Unbounded replicas or full outage during disruption. |
| Offline floor-plan check vs real building inspection | `kubectl kustomize` render + 192 checks + loopback probe vs actual cluster apply/smoke | Proves local design/policy honestly; real cluster behavior remains approval-gated. | Confusing offline manifests with deployed OpenShift proof. |
| Time-boxed rental and clean-up receipt | Expiry label, budget/time-box approval, teardown + residual + billing-lag disclosure | Prevents orphaned cluster/cloud cost; zero cost never claimed. | Residual cluster/load balancer/disk/log charges continue. |

### Detailed baby-step path — what to do, why, and how to verify

| Step | Do this (baby step) | Why we do it | How to verify (expected result) |
|---:|---|---|---|
| 1 | Read ADR-0022, `05_INFRASTRUCTURE/openshift-lab/README.md`, `kustomization.yaml` and all manifests. | Establishes ECS-primary/OpenShift-optional-isolated decision, resource boundary, security defaults and non-cloud limits. | ADR status PROPOSED, ECS primary unchanged; namespace only `ecom-openshift-lab`; no Secret/ClusterRole/NodePort/LoadBalancer patterns. |
| 2 | From workspace root run `bash 05_INFRASTRUCTURE/openshift-lab/scripts/run-local-validation.sh`. | One reproducible offline gate runs syntax/YAML, scanner, 8 tests, real kustomize/policy/probe, ADR/README boundary, deterministic render, secret scans and doc validator. | Exit `0`; 8 stages pass; 17 resources, 190+ checks, probe smoke passed; cluster/cloud NOT EXECUTED. |
| 3 | Run `kubectl kustomize 05_INFRASTRUCTURE/openshift-lab` to inspect rendered YAML. | Shows exact generated ConfigMap hash names and Deployment references without applying. | 17 YAML documents; namespace `ecom-openshift-lab`; `catalog-lab` Deployment/Service/Route/HPA/PDB; 3 NetworkPolicies; 2 ServiceAccounts. |
| 4 | Run `python3 05_INFRASTRUCTURE/openshift-lab/scripts/validate_lab.py --probe-smoke`. | Runs real offline kustomize render, 192 policy checks and loopback probe smoke. | `passed: true`, `errors: []`, `resource_count: 17`, `probe_smoke.passed: true`, `cloud_actions: NOT EXECUTED`, `cluster_actions: NOT EXECUTED`. |
| 5 | Run `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 05_INFRASTRUCTURE/openshift-lab/tests -p 'test_*.py' -v`. | Exercises manifest invariants, unsafe mutation rejection, ADR boundary and loopback probe. | 8 tests OK; validator rejects mutable image/LoadBalancer/Secret/ClusterRole/privileged/hostPath/no TLS/wildcard RBAC mutations. |
| 6 | Run `python3 05_INFRASTRUCTURE/openshift-lab/scripts/scan_project.py`. | Checks lab + ADR for secrets, committed Secret manifests, wildcard RBAC, state/kubeconfig files, markers and suppressions. | Scanner clean; no secret/state/committed Secret manifest. |
| 7 | Run `python3 05_INFRASTRUCTURE/openshift-lab/scripts/verify_reference_57.py`. | Proves doc exact sections, 10 Mermaid, decision/lab/probe guards, no residue and map row `57`/pointer `58`. | 18/18 exact sections; 10/10 Mermaid; map row 57/pointer 58; table widths 0 errors. |
| 8 | **Cluster/cloud only, NOT EXECUTED:** record explicit human approval of cluster type/account/region or approved local OpenShift Local/CRC context, budget/expiry/time-box, namespace owner, image pull method, kubeconfig context and teardown/residual owner. | Ensures no unapproved cluster/cost and no overlap with primary platform. | Written approval outside Git secrets; ECS primary unchanged; no shared resources; expiry/time-box/budget recorded. |
| 9 | **Cluster/cloud only, NOT EXECUTED:** create runtime Secret `ecom-openshift-lab-runtime` out of band in namespace with synthetic values; never commit Secret YAML. | Deployment references Secret with optional false; keeps secrets out of Git/ConfigMap. | Secret exists only in approved disposable cluster namespace; no Secret file in Git. |
| 10 | **Cluster/cloud only, NOT EXECUTED:** render manifests, record render digest, apply with approved kubeconfig context (`oc apply -k` or approved compatible cluster); verify pods Ready/restricted, probes, Service/Route TLS redirect, NetworkPolicy deny/allow, RBAC, quotas, HPA/PDB under bounded load if approved. | Produces real runtime evidence not possible offline. | Real evidence recorded; direct Route/Service public exposure or cross-namespace traffic absent; no cluster-admin used. |
| 11 | **Cluster/cloud only, NOT EXECUTED:** teardown via `oc delete -k`/namespace deletion with typed confirmation, remove out-of-band Secret, destroy disposable cluster if approved, run independent residual check (RBAC/quotas/routes/services/PVCs/images/builds/cluster/cloud leftovers) and record billing lag. | Prevents orphaned resources/cost and documents residual truthfully. | Residual report names owner/manual action; **zero cost never claimed**; doc 57/map updated only after real output. |

### Verification and validation checklist (executed locally/offline for reference 57)

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
python3 --version
kubectl version --client
kubectl kustomize 05_INFRASTRUCTURE/openshift-lab > /tmp/ecom-openshift-lab-rendered.yaml
bash 05_INFRASTRUCTURE/openshift-lab/scripts/run-local-validation.sh
python3 05_INFRASTRUCTURE/openshift-lab/scripts/validate_lab.py --probe-smoke
python3 -m unittest discover -s 05_INFRASTRUCTURE/openshift-lab/tests -p 'test_*.py' -v
python3 05_INFRASTRUCTURE/openshift-lab/scripts/verify_reference_57.py
```

**Honest status:** executed locally/offline on 2026-12-19 with Python `3.12.12`, PyYAML and `kubectl` client `v1.36.3` built-in Kustomize `v5.8.1`; only offline `kubectl kustomize` rendering and loopback probe smoke were used. **NO OpenShift Local/CRC, ROSA, Kubernetes/kind/minikube cluster, Docker daemon, `oc`, kubeconfig context, `kubectl apply`, Route/TLS, NetworkPolicy runtime, HPA runtime, secret creation, cloud API or cloud resource was executed; all cluster/cloud actions are NOT EXECUTED.**

### Mermaid visual diagrams (high-contrast numbered, renderable)

### Diagram 57.1 — Runtime decision flow: ECS Fargate primary, OpenShift optional isolated only

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
D1["1. Architecture baseline ADR-0001/ADR-0021: ECS Fargate is primary AWS runtime<br/>Terraform owns production-style platform"]:::security
    D2["2. Question: should OpenShift replace or accompany ECS Fargate as runtime"]:::step
    D3["3. Replace primary runtime option rejected<br/>would require new ADR and rewrite applied platform"]:::warn
    D4["4. Second production runtime option rejected<br/>doubles attack surface cost operations secrets"]:::warn
    D5["5. Optional isolated OpenShift comparison lab chosen subject to human approval<br/>ADR-0022 status PROPOSED, ECS primary unchanged"]:::data
    D6["6. Namespace ecom-openshift-lab with own labels quotas RBAC NetworkPolicies Route HPA PDB<br/>no shared Terraform/CDK/Azure/GCP resources"]:::security
    D7["7. Local/offline manifests render and probe validation allowed without cluster<br/>cluster/cloud apply NOT EXECUTED"]:::verify
    D8["8. Future OpenShift as additional/primary runtime requires new human-approved ADR<br/>migration CI/CD security cost rollback plan"]:::warn
    D9["9. Time-boxed expiry budget approval teardown residual and billing-lag warning<br/>zero cost never claimed"]:::security
    D10["10. No feature parity or cross-cloud equivalence claim<br/>synthetic probe not the full Java ecommerce platform"]:::warn
    D1 --> D2
    D2 --> D3
    D2 --> D4
    D2 --> D5 --> D6 --> D7
    D5 --> D8 --> D9 --> D10
```

### Diagram 57.2 — Isolation boundary against Terraform ECS, CDK, Azure/GCP and other namespaces

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
I1["1. Primary Terraform/ECS platform resources and state remain untouched<br/>tf-aws-dev names and env state keys are not referenced"]:::security
    I2["2. CDK reference 51 and optional 51A stacks remain separate<br/>no cdk-aws-cdk-lab or cdk-adv-aws-cdk-advanced names"]:::step
    I3["3. Azure/GCP portability slices reference 53/54 remain separate<br/>no env/azure-dev or env/gcp-dev state or cloud resource reused"]:::step
    I4["4. Namespace ecom-openshift-lab only with owner purpose expiry track labels<br/>restricted Pod Security labels enforced"]:::data
    I5["5. No Secret manifest in Git; runtime Secret created out of band<br/>Deployment secretRef ecom-openshift-lab-runtime optional false"]:::security
    I6["6. No ClusterRole/ClusterRoleBinding, no cluster-admin, no hostPath/hostNetwork/privileged"]:::security
    I7["7. No NodePort or LoadBalancer Service; ClusterIP Service plus TLS-edge Route"]:::security
    I8["8. No shared database Kafka topic Keycloak realm registry repo IAM role or secret<br/>synthetic probe has no outbound dependencies"]:::data
    I9["9. NetworkPolicy default deny blocks cross-namespace traffic<br/>only DNS egress and ingress controller/same namespace port 8080 allowed"]:::security
    I10["10. Cluster/cloud apply NOT EXECUTED; real cluster compatibility evidence required before claims"]:::warn
    I1 --> I4
    I2 --> I4
    I3 --> I4
    I4 --> I5 --> I6 --> I7 --> I8 --> I9 --> I10
```

### Diagram 57.3 — Kustomize render graph and 17 OpenShift lab resources

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
K1["1. kustomization.yaml sets namespace ecom-openshift-lab<br/>lists resources and two ConfigMap generators"]:::step
    K2["2. ConfigMap catalog-lab-config hash-suffixed<br/>synthetic config APP_ENV DATA_CLASS LAB_BOUNDARY HTTP_PORT"]:::data
    K3["3. ConfigMap catalog-lab-probe hash-suffixed from probe_server.py<br/>Kustomize rewrites Deployment env/volume references"]:::data
    K4["4. Namespace with required labels and Pod Security restricted<br/>ResourceQuota plus LimitRange bound resources"]:::security
    K5["5. ServiceAccounts catalog-lab and lab-observer plus Role/RoleBinding<br/>read-only namespaced observer permissions"]:::security
    K6["6. Three NetworkPolicies: default-deny, allow-dns-egress, allow-catalog-ingress"]:::security
    K7["7. Deployment catalog-lab single replica pinned image probes/security<br/>ClusterIP Service and OpenShift Route TLS edge redirect"]:::data
    K8["8. HPA v2 min1/max4 and PDB minAvailable1 select catalog-lab"]:::data
    K9["9. kubectl kustomize renders 17 deterministic resources offline<br/>no oc/kubectl apply or cluster connection"]:::verify
    K10["10. Validator checks 190+ invariants and rejects unsafe mutations<br/>cloud and cluster actions NOT EXECUTED"]:::warn
    K1 --> K2 --> K9
    K1 --> K3 --> K9
    K1 --> K4 --> K9
    K1 --> K5 --> K9
    K1 --> K6 --> K9
    K1 --> K7 --> K9
    K1 --> K8 --> K9 --> K10
```

### Diagram 57.4 — Deployment pod security, pinned image, probes and mounted synthetic probe script

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
P1["1. Pod serviceAccountName catalog-lab; automountServiceAccountToken false"]:::security
    P2["2. Pod securityContext runAsNonRoot true; seccompProfile RuntimeDefault"]:::security
    P3["3. Container image python:3.12.12-slim pinned with immutable sha256 digest"]:::security
    P4["4. Container securityContext allowPrivilegeEscalation false<br/>readOnlyRootFilesystem true capabilities drop ALL"]:::security
    P5["5. Command python3 /opt/lab/probe_server.py from hash-suffixed ConfigMap volume<br/>read-only root filesystem with 16Mi tmp emptyDir"]:::data
    P6["6. envFrom generated catalog-lab-config and required out-of-band runtime Secret<br/>no inline secret literal or committed Secret"]:::security
    P7["7. Requests 50m CPU 64Mi memory; limits 250m CPU 128Mi memory"]:::data
    P8["8. startupProbe/livenessProbe GET /health/live; readinessProbe GET /health/ready"]:::verify
    P9["9. RollingUpdate maxUnavailable0/maxSurge1; revisionHistoryLimit2; minReadySeconds5"]:::step
    P10["10. Real OpenShift admission/SCC/route/TLS not executed offline<br/>pinned digest/image pull verified at approved cluster apply"]:::warn
    P1 --> P2 --> P3 --> P4 --> P5 --> P6 --> P7 --> P8 --> P9 --> P10
```

### Diagram 57.5 — NetworkPolicy default deny, DNS-only egress and bounded ingress

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
N1["1. default-deny-all selects all pods with policyTypes Ingress and Egress"]:::security
    N2["2. allow-dns-egress: UDP/TCP port 53 to openshift-dns namespace"]:::data
    N3["3. allow-dns-egress: UDP/TCP port 53 to kube-system namespace for compatible clusters"]:::data
    N4["4. allow-catalog-ingress selects app.kubernetes.io/name catalog-lab<br/>policyTypes Ingress only"]:::security
    N5["5. Ingress peer openshift-ingress namespace allowed only TCP 8080"]:::data
    N6["6. Ingress same-namespace podSelector allowed only TCP 8080"]:::data
    N7["7. No ipBlock rule and no 0.0.0.0/0 wildcard present in rendered YAML"]:::security
    N8["8. No egress to internet database Kafka cloud metadata or other namespaces"]:::security
    N9["9. Offline validator checks policy structure; real CNI enforcement requires cluster"]:::warn
    N10["10. NetworkPolicy runtime deny/allow smoke test NOT EXECUTED"]:::warn
    N1 --> N2 --> N9
    N1 --> N3 --> N9
    N1 --> N4 --> N5 --> N9
    N4 --> N6 --> N9
    N7 --> N9
    N8 --> N9
    N9 --> N10
```

### Diagram 57.6 — Namespaced RBAC least privilege and ServiceAccount token isolation

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
R1["1. ServiceAccount catalog-lab exists in ecom-openshift-lab<br/>automountServiceAccountToken false; no RoleBinding needed"]:::security
    R2["2. ServiceAccount lab-observer exists in ecom-openshift-lab<br/>automountServiceAccountToken false"]:::security
    R3["3. Role lab-observer in namespace ecom-openshift-lab only"]:::security
    R4["4. Allowed read verbs get list watch only on pods services endpoints events configmaps"]:::data
    R5["5. Allowed get pods/log only for log inspection"]:::data
    R6["6. No Secrets access, no wildcard resources/verbs/apiGroups, no cluster scope"]:::security
    R7["7. RoleBinding binds Role lab-observer only to SA lab-observer in same namespace"]:::security
    R8["8. No ClusterRole or ClusterRoleBinding and no cluster-admin reference"]:::security
    R9["9. Offline validator checks RBAC structure; cluster authorization not executed"]:::warn
    R10["10. RBAC can-i checks must be run during approved cluster verification"]:::warn
    R1 --> R9
    R2 --> R3 --> R4
    R3 --> R5
    R4 --> R6
    R5 --> R6 --> R7 --> R8 --> R9 --> R10
```

### Diagram 57.7 — ResourceQuota, LimitRange, HPA and PodDisruptionBudget governance

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
Q1["1. ResourceQuota caps requests CPU2 memory2Gi limits CPU4 memory4Gi pods12"]:::data
    Q2["2. ResourceQuota sets services nodeports 0 loadbalancers 0 persistentvolumeclaims 0"]:::security
    Q3["3. ResourceQuota bounds services4 configmaps6 secrets4 routes1 deployments4"]:::data
    Q4["4. LimitRange Container default request 50m/64Mi limit 250m/128Mi max 1/512Mi"]:::data
    Q5["5. LimitRange Pod max CPU2 memory1Gi"]:::data
    Q6["6. Deployment requests 50m/64Mi limits 250m/128Mi match quota planning"]:::verify
    Q7["7. HPA v2 minReplicas1 maxReplicas4 CPU averageUtilization70"]:::data
    Q8["8. HPA scaleUp 1 pod/60s scaleDown stabilization300s 1 pod/60s"]:::step
    Q9["9. PDB minAvailable1 selects catalog-lab; tolerations not granted"]:::security
    Q10["10. Offline policy checks only; real metrics/HPA/quota behavior NOT EXECUTED"]:::warn
    Q1 --> Q2 --> Q3 --> Q6
    Q4 --> Q5 --> Q6
    Q6 --> Q7 --> Q8 --> Q10
    Q6 --> Q9 --> Q10
```

### Diagram 57.8 — ClusterIP Service, edge TLS Route and synthetic probe endpoints

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
S1["1. Service catalog-lab type ClusterIP; no nodePort; selector catalog-lab"]:::security
    S2["2. Service port 8080 targets container http port 8080"]:::data
    S3["3. Route route.openshift.io/v1 targets Service catalog-lab port http weight100"]:::data
    S4["4. Route TLS termination edge and insecureEdgeTerminationPolicy Redirect"]:::security
    S5["5. Route has no hardcoded custom host; wildcardPolicy None; expiry annotation"]:::step
    S6["6. Cluster ingress reaches only port 8080 by NetworkPolicy"]:::security
    S7["7. Probe server /health/live and /health/ready return HTTP200 JSON status UP"]:::verify
    S8["8. Probe /api/info returns synthetic isolated lab metadata"]:::verify
    S9["9. Missing path returns JSON404; POST/PUT/PATCH/DELETE return JSON405 Allow GET HEAD"]:::security
    S10["10. Local loopback probe smoke executed; real Route/TLS/cluster ingress NOT EXECUTED"]:::warn
    S1 --> S2 --> S3 --> S4 --> S5 --> S6 --> S7 --> S8 --> S9 --> S10
```

### Diagram 57.9 — Offline validation pipeline: render, policy checks, loopback probe, tests and docs

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
V1["1. Compile Python syntax; bash -n runner; parse manifest YAML files"]:::step
    V2["2. Scanner checks lab/ADR for secrets committed Secret manifests state markers suppressions wildcard RBAC"]:::security
    V3["3. Eight tests: kustomize render determinism no Secret/cluster RBAC generated refs security mutations ADR probe YAML"]:::verify
    V4["4. validate_lab runs real kubectl kustomize offline then 190+ policy checks"]:::verify
    V5["5. validate_lab --probe-smoke launches probe_server on 127.0.0.1 ephemeral port"]:::data
    V6["6. Loopback probe verifies /health/live /health/ready /api/info 404 405"]:::verify
    V7["7. ADR-0022 and README boundary/teardown/residual/cloud NOT EXECUTED checks"]:::security
    V8["8. Deterministic kustomize compare, existing secret scans on lab and ADR directory"]:::security
    V9["9. Exact reference validator: 18 sections 10 Mermaid ADR/manifests/probe/map pointer 58"]:::verify
    V10["10. No OpenShift/Kubernetes cluster Docker daemon oc/kubectl apply or cloud/network call executed"]:::warn
    V1 --> V2 --> V3 --> V4 --> V5 --> V6 --> V7 --> V8 --> V9 --> V10
```

### Diagram 57.10 — Documented approved cluster apply/verify/teardown/residual and future update protocol

```mermaid
%%{init: {"theme":"base","themeVariables":{"primaryColor":"#E3F2FD","primaryTextColor":"#0D47A1","primaryBorderColor":"#1565C0","lineColor":"#37474F","secondaryColor":"#FFF3E0","secondaryTextColor":"#BF360C","secondaryBorderColor":"#E65100","tertiaryColor":"#E8F5E9","tertiaryTextColor":"#1B5E20","tertiaryBorderColor":"#2E7D32","edgeLabelBackground":"#FFFFFF","fontFamily":"Arial","fontSize":"16px","clusterBkg":"#F5F7FA","clusterBorder":"#90A4AE"},"flowchart":{"htmlLabels":true,"curve":"basis","nodeSpacing":55,"rankSpacing":65,"padding":15}} }%%
flowchart TD
    classDef step fill:#E3F2FD,stroke:#1565C0,stroke-width:2px,color:#0D47A1,font-weight:bold;
    classDef data fill:#E8F5E9,stroke:#2E7D32,stroke-width:2px,color:#1B5E20;
    classDef security fill:#FFF3E0,stroke:#E65100,stroke-width:2px,color:#BF360C;
    classDef warn fill:#FFEBEE,stroke:#C62828,stroke-width:2px,color:#8E0000,font-weight:bold;
    classDef verify fill:#F3E5F5,stroke:#6A1B9A,stroke-width:2px,color:#4A148C;
C1["1. Human approval: cluster choice/account/region or local OpenShift Local context budget expiry time-box owner"]:::security
    C2["2. Confirm ECS Fargate primary unchanged and no shared namespace/network/registry/secret/cloud resources"]:::step
    C3["3. Create runtime Secret ecom-openshift-lab-runtime out of band with synthetic values; never commit Secret"]:::security
    C4["4. Render kustomize; apply approved namespace/resources with approved kubeconfig context only after approval"]:::step
    C5["5. Verify pods Ready restricted SCC probes Service endpoints Route TLS redirect network deny/allow RBAC quotas"]:::verify
    C6["6. Verify HPA bounds/metrics under bounded load if approved; record version compatibility and real evidence"]:::data
    C7["7. Teardown delete kustomize/namespace with typed confirmation; remove out-of-band Secret and disposable cluster if approved"]:::security
    C8["8. Independent residual check for RBAC quotas routes services PVCs images builds cluster/cloud leftovers and billing lag"]:::warn
    C9["9. Update doc 57/map row 57 only after real execution; zero cost never claimed"]:::verify
    C10["10. Cluster/cloud apply verify teardown residual NOT EXECUTED in this local turn"]:::warn
    C1 --> C2 --> C3 --> C4 --> C5 --> C6 --> C7 --> C8 --> C9 --> C10
```


## Component-by-component comparison

### Runtime decision options and justification

| Option | Decision | Pros | Cons / cost / operational impact | Rollback / teardown / warning |
|---|---|---|---|---|
| Replace ECS Fargate with OpenShift as primary runtime | **Rejected** | Single Kubernetes-style control plane | Rewrites Terraform runtime/edge/IAM/observability; invalidates applied refs 45–56; high cost/ops/learning distraction; no need for course | New ADR + full migration/CI/CD/security/cost/rollback plan required if ever revisited |
| Run OpenShift as second production-style runtime in parallel | **Rejected** | Side-by-side comparison | Doubles attack surface, clusters, registries, secrets, network, monitoring, cost and operators; violates no-overlap simplicity | Teardown/residual for two platforms; likely ghost resources/cost |
| Optional isolated OpenShift comparison lab only, ECS Fargate remains primary | **Chosen (subject to human approval for cluster apply)** | Teaches namespace/RBAC/quotas/NetworkPolicy/Route/probes/HPA/PDB without disturbing primary platform | Additional lab manifests/cluster prerequisite; managed ROSA/cloud cluster costs money; offline cannot prove cluster behavior | Namespace-only delete + residual check; zero cost never claimed |
| Ignore OpenShift entirely | Rejected | Zero work | Misses blueprint comparison/teaching objective and learner runtime decision question | Not chosen |

### Resource and security inventory (17 rendered resources)

| Resource kind | Name/count | Key configured guardrails | Proven locally | Cluster/cloud status |
|---|---|---|---|---|
| Namespace | `ecom-openshift-lab` (1) | Owner/purpose/expiry/iac-owner/data-class/cost-center/track/isolated-from labels; restricted Pod Security enforce/audit/warn | Rendered/policy checked; labels/annotations verified | **NOT EXECUTED** (no namespace created) |
| ResourceQuota | `ecom-openshift-lab-quota` (1) | CPU/memory/pods/services caps; zero NodePort/LoadBalancer/PVC; bounded routes/configmaps/secrets/deployments | Rendered/policy checked | **NOT EXECUTED** |
| LimitRange | `ecom-openshift-lab-limits` (1) | Container default 50m/64Mi limit 250m/128Mi max 1/512Mi; Pod max 2/1Gi | Rendered/policy checked | **NOT EXECUTED** |
| ServiceAccounts | `catalog-lab`, `lab-observer` (2) | `automountServiceAccountToken: false`; no static tokens | Rendered/policy checked | **NOT EXECUTED** |
| Role/RoleBinding | `lab-observer` (2) | Namespaced read-only pods/services/endpoints/events/configmaps + pods/log; no Secrets/wildcards; no cluster role | Rendered/policy checked; wildcard/cluster mutation rejected | **NOT EXECUTED** |
| NetworkPolicies | `default-deny-all`, `allow-dns-egress`, `allow-catalog-ingress` (3) | Default deny ingress/egress; DNS-only UDP/TCP 53 to openshift-dns/kube-system; ingress port 8080 from openshift-ingress/same namespace; no ipBlock | Rendered/policy checked | **NOT EXECUTED** (CNI enforcement not tested) |
| ConfigMaps | `catalog-lab-config-*`, `catalog-lab-probe-*` (2) | Synthetic non-secret config; probe script generated from file; Deployment references rewritten by kustomize | Real kustomize render checked; ConfigMap script probe loopback tested | **NOT EXECUTED** (not applied) |
| Deployment | `catalog-lab` (1) | 1 replica; pinned `python:3.12.12-slim@sha256:f3fa...`; non-root/read-only rootfs/drop ALL/seccomp; probes; resource limits; ConfigMap + required out-of-band Secret ref; rolling update | YAML/policy checked; probe script loopback tested; mutation tests reject unsafe changes | **NOT EXECUTED** |
| Service | `catalog-lab` (1) | ClusterIP only; no nodePort/LoadBalancer; port 8080 → http | Rendered/policy checked | **NOT EXECUTED** |
| Route | `catalog-lab` (1) | `route.openshift.io/v1`; edge TLS; HTTP→HTTPS redirect; no custom host; wildcardPolicy None; expiry annotation | Rendered/policy checked | **NOT EXECUTED** (Route admission/TLS not tested) |
| HPA | `catalog-lab` (1) | autoscaling/v2 min1/max4 CPU70%; scaleUp 1 pod/60s; scaleDown stabilization300s 1 pod/60s | Rendered/policy checked | **NOT EXECUTED** (metrics/HPA not tested) |
| PDB | `catalog-lab` (1) | minAvailable1 selecting catalog-lab | Rendered/policy checked | **NOT EXECUTED** |
| Synthetic probe server | `probe_server.py` (mounted via ConfigMap) | `/health/live`, `/health/ready`, `/api/info`, JSON 404/405, JSON logs; no outbound client | Real loopback subprocess smoke passed | **NOT EXECUTED** inside cluster |

### Offline validation vs approved cluster verification matrix

| Claim/check | Local/offline evidence | Real cluster/cloud evidence needed | Current status |
|---|---|---|---|
| Kustomize renders 17 resources deterministically | Real `kubectl kustomize` twice equal; hash recorded | Same manifests applied to approved cluster | Offline PASS; cluster **NOT EXECUTED** |
| Policy/isolation/security invariants | 192 checks passed; mutation tests reject 8 unsafe changes | OpenShift admission/PodSecurity/SCC actual acceptance/rejection | Offline PASS; cluster **NOT EXECUTED** |
| Probe health/info/404/405 | Loopback subprocess smoke passed | Pod readiness/probes and Route/Service smoke on approved cluster | Offline PASS; cluster **NOT EXECUTED** |
| NetworkPolicy deny/allow | Manifest structure/labels checked | CNI enforcement probes from same/other namespace and ingress controller | Offline structure only; cluster **NOT EXECUTED** |
| Route/TLS redirect | Route spec edge TLS/redirect/no host checked | Route admission, generated hostname, cert/TLS, HTTP redirect, DNS | Offline spec only; cluster **NOT EXECUTED** |
| HPA/PDB/quota/limits | Specs/bounds selectors checked | Metrics-server/HPA scaling, PDB drain behavior, quota admission | Offline spec only; cluster **NOT EXECUTED** |
| Runtime Secret | No committed Secret; optional false ref checked | Out-of-band Secret created; pod starts and consumes config | Offline spec only; cluster **NOT EXECUTED** |
| Teardown/residual/cost | Runbook/README/ADR include time-box/expiry/residual/billing lag | Namespace/cluster destroy, residual inventory, actual cost/billing check | **NOT EXECUTED** |
| ECS Fargate primary unchanged | ADR-0022, map, no shared markers/names | No primary platform mutation (local only manifest/docs) | Preserved; no cloud call |

### Serial cluster/cloud apply/verify/teardown and future documentation-update protocol (NOT EXECUTED)

| Serial step | Exact action when human later approves | Gate/verification before moving on | Documentation action after real execution | Current status |
|---:|---|---|---|---|
| 1 | Record human approval: cluster choice (OpenShift Local/CRC or approved ROSA/Kubernetes), account/region or local context, budget/expiry/time-box, namespace owner, image pull method, approved kubeconfig context, teardown/residual owner; confirm ECS Fargate remains primary and prior refs 44/45/46/52/56 gates as relevant. | Written approval outside Git secrets; expiry/budget/time-box recorded; no production/shared cluster; no shared resources. | Record approval reference/redacted cluster metadata; no secrets/kubeconfig. | **NOT EXECUTED** |
| 2 | Confirm target cluster version/API compatibility (route.openshift.io/v1, autoscaling/v2, policy/v1, Pod Security/SCC, NetworkPolicy CNI, metrics), namespace/resource collision check, and verify pinned image availability/architecture/pull method. | Version compatibility and image pull path verified; no existing `ecom-openshift-lab` namespace/shared resources. | Record actual version/compatibility/pull evidence. | **NOT EXECUTED** |
| 3 | Create runtime Secret `ecom-openshift-lab-runtime` out of band in approved namespace with synthetic non-production values; never commit Secret YAML/values. | Secret exists only in cluster; Deployment secretRef optional false satisfied; no secret in Git/logs. | Do not record secret values; record secret name/namespace only. | **NOT EXECUTED** |
| 4 | Render/kustomize, record rendered digest, apply approved manifests with approved context (`oc apply -k` or compatible); no cluster-admin. | Pods Ready, security context/SCC accepted, probes passing, Service endpoints and Route admitted with edge TLS/redirect. | Record actual apply output/resource inventory/render digest. | **NOT EXECUTED** |
| 5 | Verify smoke `/health/live`, `/health/ready`, `/api/info`, 404/405; NetworkPolicy deny/allow probes; RBAC `can-i` checks; quota/limit behavior; HPA scaling bounds under approved bounded load; PDB behavior; no public NodePort/LoadBalancer/extra namespace resources. | Real evidence captured; deny rules enforced; HPA stays 1-4; no unexpected exposure/secret read; stop on error/budget threshold. | Record actual verification outputs and deviations. | **NOT EXECUTED** |
| 6 | Teardown with typed confirmation: delete kustomize/namespace, remove out-of-band Secret and any disposable cluster if approved; preserve evidence only (no secrets/kubeconfig); run independent residual check including RBAC/quotas/routes/services/PVCs/images/builds/PDB/HPA/cluster-scoped/cloud leftovers and billing lag. | Namespace/resources gone; residual report names owner/manual action/cost/billing-lag disclosure; **zero cost never claimed**. | Update doc 57/map row 57 only after real output; keep earlier refs untouched. | **NOT EXECUTED** |

**Rule for this document:** while any row above is `NOT EXECUTED`, this file and map must say `NOT EXECUTED`. ADR-0022 remains PROPOSED for actual cluster apply; ECS Fargate remains primary. Only real approved output may update these rows, with actual commands/digests and deviations recorded truthfully. Do not rewrite earlier references `01`–`56` or optional `51A`.

## Complete file contents

### Complete file tree with status markers

```text
02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md
                                        # NEW (ref 57) explicit ECS-primary/OpenShift-optional-isolated ADR

05_INFRASTRUCTURE/openshift-lab/                       # Optional isolated OpenShift comparison lab (reference 57)
├── README.md                           # NEW (ref 57) boundary, offline checks, approved apply/teardown runbook
├── kustomization.yaml                  # NEW (ref 57) namespace, resources, ConfigMap generators
├── namespace.yaml                      # NEW (ref 57) isolated namespace + required labels/Pod Security
├── resource-governance.yaml            # NEW (ref 57) ResourceQuota + LimitRange caps
├── rbac.yaml                           # NEW (ref 57) ServiceAccounts + namespaced read-only Role/RoleBinding
├── network-policies.yaml               # NEW (ref 57) default deny + DNS egress + catalog ingress allow
├── deployment.yaml                     # NEW (ref 57) pinned synthetic probe Deployment with probes/security
├── service.yaml                        # NEW (ref 57) ClusterIP-only Service
├── route.yaml                          # NEW (ref 57) OpenShift Route edge TLS + redirect
├── hpa.yaml                            # NEW (ref 57) HPA v2 min1/max4 CPU70
├── pdb.yaml                            # NEW (ref 57) PDB minAvailable1
├── probe_server.py                     # NEW (ref 57) stdlib synthetic probe server
├── scripts/
│   ├── validate_lab.py                 # NEW (ref 57) real kustomize render + policy checks + probe smoke
│   ├── scan_project.py                 # NEW (ref 57) lab/ADR secret/state/marker/Secret-manifest scanner
│   ├── run-local-validation.sh         # NEW (ref 57) 8-stage offline validation gate
│   └── verify_reference_57.py          # NEW (ref 57) exact doc/ADR/manifests/map validator
└── tests/
    └── test_openshift_lab.py           # NEW (ref 57) 8 offline manifest/policy/ADR/probe tests

05_INFRASTRUCTURE/openshift-lab/.gitignore is intentionally omitted; no temp/db/cache files are written inside the lab.
04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md
                                        # UPDATED (tracker only in this turn; status/progress/queue/log/pointer)
04_APPLICATION/ecommerce-platform/docs/57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md
                                        # NEW (this complete reference; not self-listed as a File section)
```

### Complete file-purpose table

| # | Status | Workspace-relative full path | Purpose |
|---:|---|---|---|
| 1 | NEW | `02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md` | ADR-0022 explicit runtime decision: ECS Fargate remains primary; OpenShift is optional isolated comparison lab only; sharing forbidden; cluster apply approval/time-box/teardown/residual required; new ADR needed for additional runtime. |
| 2 | NEW | `05_INFRASTRUCTURE/openshift-lab/README.md` | OpenShift isolated lab guide: decision boundary, resource/security/quota/network/RBAC summary, offline render/validator/probe commands, documented approved cluster apply/verify/teardown/residual and honest limitations. |
| 3 | NEW | `05_INFRASTRUCTURE/openshift-lab/kustomization.yaml` | Kustomize root: namespace ecom-openshift-lab, resource list and ConfigMap generators for synthetic config + probe script. |
| 4 | NEW | `05_INFRASTRUCTURE/openshift-lab/namespace.yaml` | Dedicated namespace with owner/purpose/expiry/iac-owner/data-class/cost-center/track/isolated-from labels, restricted Pod Security labels and OpenShift annotations. |
| 5 | NEW | `05_INFRASTRUCTURE/openshift-lab/resource-governance.yaml` | ResourceQuota hard caps (CPU/memory/pods/services/zero NodePort/LoadBalancer/PVC/routes/configmaps/secrets) and LimitRange defaults/min/max. |
| 6 | NEW | `05_INFRASTRUCTURE/openshift-lab/rbac.yaml` | Two ServiceAccounts with token automount disabled, namespaced read-only observer Role (no Secrets/wildcards) and RoleBinding. |
| 7 | NEW | `05_INFRASTRUCTURE/openshift-lab/network-policies.yaml` | Default-deny ingress/egress, DNS-only egress to openshift-dns/kube-system port 53, ingress to catalog-lab port 8080 only from openshift-ingress/same namespace; no ipBlock. |
| 8 | NEW | `05_INFRASTRUCTURE/openshift-lab/deployment.yaml` | Single-replica catalog-lab synthetic probe Deployment pinned to python:3.12.12-slim sha256 digest, restricted non-root read-only rootfs, probes, resources, ConfigMap+out-of-band Secret refs. |
| 9 | NEW | `05_INFRASTRUCTURE/openshift-lab/service.yaml` | ClusterIP-only Service catalog-lab:8080 selecting catalog-lab; no NodePort/LoadBalancer. |
| 10 | NEW | `05_INFRASTRUCTURE/openshift-lab/route.yaml` | OpenShift Route route.openshift.io/v1 with edge TLS termination, HTTP→HTTPS redirect, no custom host, wildcardPolicy None and expiry annotation. |
| 11 | NEW | `05_INFRASTRUCTURE/openshift-lab/hpa.yaml` | autoscaling/v2 HPA min 1/max 4 targeting Deployment catalog-lab at CPU 70% with bounded scale up/down behavior. |
| 12 | NEW | `05_INFRASTRUCTURE/openshift-lab/pdb.yaml` | policy/v1 PodDisruptionBudget minAvailable 1 selecting catalog-lab. |
| 13 | NEW | `05_INFRASTRUCTURE/openshift-lab/probe_server.py` | Stdlib synthetic probe server: /health/live, /health/ready, /api/info, JSON 404 and 405 for writes, JSON request logs; no outbound client/cloud SDK. |
| 14 | NEW | `05_INFRASTRUCTURE/openshift-lab/scripts/validate_lab.py` | Offline real kubectl kustomize renderer + 190+ policy checks + loopback probe smoke launcher; never runs oc/kubectl apply or contacts cluster/cloud. |
| 15 | NEW | `05_INFRASTRUCTURE/openshift-lab/scripts/scan_project.py` | Offline scanner for secrets, state/kubeconfig files, markers, suppressions, wildcard RBAC and committed Secret manifests across lab + ADR. |
| 16 | NEW | `05_INFRASTRUCTURE/openshift-lab/scripts/run-local-validation.sh` | Eight-stage offline validation: syntax/YAML, scan, 8 tests, real kustomize/policy/probe validator, ADR/README boundary, deterministic render, secret scans and reference validator. |
| 17 | NEW | `05_INFRASTRUCTURE/openshift-lab/scripts/verify_reference_57.py` | Offline validator for exact doc sections/disclosures/Mermaid, ADR decision, lab manifests/validator/probe guardrails, residue and map invariants. |
| 18 | NEW | `05_INFRASTRUCTURE/openshift-lab/tests/test_openshift_lab.py` | 8 offline tests: deterministic kustomize render/policy, no Secret/cluster RBAC, generated ConfigMap refs, security/quotas/route/HPA/PDB, unsafe mutations rejected, ADR boundary, loopback probe, YAML/no shared markers. |
| 19 | UPDATED | `04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md` | Tracker-only update: row `57` local/offline validated with cluster/cloud NOT EXECUTED, status/progress/queue/log/evidence and pointer `58`; existing rows `01`–`56` and `51A` preserved. |

### File 1 — `02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md` — NEW (file 1 of 18 for reference 57)

ADR-0022 explicit runtime decision: ECS Fargate remains primary; OpenShift is optional isolated comparison lab only; sharing forbidden; cluster apply approval/time-box/teardown/residual required; new ADR needed for additional runtime.

````markdown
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
````

### File 2 — `05_INFRASTRUCTURE/openshift-lab/README.md` — NEW (file 2 of 18 for reference 57)

OpenShift isolated lab guide: decision boundary, resource/security/quota/network/RBAC summary, offline render/validator/probe commands, documented approved cluster apply/verify/teardown/residual and honest limitations.

````markdown
# OpenShift Isolated Comparison Lab (Reference 57)

Optional, opt-in, isolated OpenShift comparison lab. **ECS Fargate remains the primary runtime**
per ADR-0001/ADR-0021 and `02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md`.
This lab is **not** the production platform, not a second runtime, and shares no namespace,
network, registry, secret, database, Kafka topic or IAM role with Terraform/ECS/CDK/Azure/GCP.

**Status:** manifests, probe script, offline renderer/validator and docs validated locally/offline
on 2026-12-19. **No OpenShift/ROSA/Kubernetes cluster was created/started; no `oc`/`kubectl apply`,
route, HPA or NetworkPolicy runtime test executed; all cluster/cloud actions are `NOT EXECUTED`.**
Docker daemon is not required for the offline validation; `kubectl` built-in kustomize is used to
render manifests without a cluster.

## Isolation boundary and resources

- Namespace `ecom-openshift-lab` only, with required labels/annotations:
  `app.kubernetes.io/part-of`, `ecom.lab/owner`, `purpose`, `expiry`, `iac-owner`,
  `data-class=synthetic`, `cost-center`, `track=openshift-isolated-lab`,
  `isolated-from=terraform-ecs-platform`; restricted Pod Security labels.
- `ResourceQuota` + `LimitRange`: bounded CPU/memory/pods/services, zero NodePort/LoadBalancer
  services, zero PVCs, bounded routes/deployments/configmaps/secrets.
- `rbac.yaml`: two ServiceAccounts (`catalog-lab` with token automount disabled; `lab-observer`),
  one namespaced read-only Role/RoleBinding (pods/services/endpoints/events/configmaps + pods/log),
  no Secret access, no wildcard verbs, no ClusterRole/ClusterRoleBinding.
- `network-policies.yaml`: default deny ingress/egress; DNS egress only to `openshift-dns`/`kube-system`
  on UDP/TCP 53; port 8080 ingress only from `openshift-ingress` or same namespace. No ipBlock,
  no `0.0.0.0/0`, no cross-track namespace access.
- `deployment.yaml`: synthetic probe `catalog-lab`, replicas 1, pinned image
  `python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c`,
  non-root/restricted container security context, read-only root filesystem, dropped capabilities,
  startup/liveness/readiness probes, resource requests/limits, ConfigMap script/config, and a
  runtime Secret reference (`ecom-openshift-lab-runtime`, `optional: false`) that is created out
  of band and **never committed**.
- `service.yaml`: ClusterIP only (`catalog-lab:8080`), no NodePort/LoadBalancer.
- `route.yaml`: OpenShift `Route` with edge TLS termination and HTTP→HTTPS redirect, no hardcoded
  custom host; wildcardPolicy None; expiry annotation.
- `hpa.yaml`: HPA v2 min 1/max 4, CPU averageUtilization 70, bounded scale up/down policies.
- `pdb.yaml`: PodDisruptionBudget minAvailable 1.
- `probe_server.py`: stdlib synthetic probe server mounted from ConfigMap; virtualenv-free; logs
  JSON lines; `/health/live`, `/health/ready`, `/api/info`; JSON 404 and 405 for writes.

## Offline validation and local probe smoke

```bash
cd /Users/debajitraha/Documents/python/FAANG_PREP_LATEST/AWS/project-gradle/Enterprise_Multi_Cloud_Ecommerce_Course_Workspace_v2.0
kubectl kustomize 05_INFRASTRUCTURE/openshift-lab > /tmp/ecom-openshift-lab-rendered.yaml
bash 05_INFRASTRUCTURE/openshift-lab/scripts/run-local-validation.sh
python3 05_INFRASTRUCTURE/openshift-lab/scripts/validate_lab.py
python3 -m unittest discover -s 05_INFRASTRUCTURE/openshift-lab/tests -p 'test_*.py' -v
```

The validator renders with real `kubectl kustomize`, parses YAML, checks every isolation/security/
resource/quota/RBAC/NetworkPolicy/probe/HPA/PDB/Route invariant and runs the probe script on a
temporary loopback port for health/info/404/405 evidence. Temp rendered files are removed.

## Documented approved cluster apply/verify/teardown (NOT EXECUTED)

> **STOP:** actual OpenShift/ROSA/Kubernetes lab apply needs explicit human approval of cluster
> type/account/region or local OpenShift Local/CRC context, budget/expiry/time-box, namespace
> owner, image pull method, approved kubeconfig context and teardown/residual owner. Do not point
> at production/shared clusters or use cluster-admin. No cluster/cloud command was executed here.

1. Choose an approved disposable cluster: OpenShift Local/CRC or approved managed ROSA/Kubernetes
   cluster with OpenShift `Route` API. Record its version and kubeconfig context; verify pod
   security/restricted SCC behavior and that no existing `ecom-openshift-lab` namespace/resources
   exist.
2. Create the runtime Secret out of band in `ecom-openshift-lab` with synthetic non-production
   values (e.g. `oc create secret generic ecom-openshift-lab-runtime -n ecom-openshift-lab ...`);
   never commit Secret YAML or values. If the cluster is not OpenShift, plan how the Route resource
   and pod security labels map to the approved alternative; do not silently drop TLS.
3. Apply rendered manifests with the approved context:
   `oc apply -k 05_INFRASTRUCTURE/openshift-lab` (or `kubectl apply -k` on a compatible cluster);
   record rendered YAML digest and namespace inventory.
4. Verify: pods Running/Ready with restricted security, probes passing, Service endpoints, Route
   admitted with TLS edge redirect, `curl`/`oc` smoke on `/health/live`, `/health/ready`,
   `/api/info` (synthetic), 404/405 behavior, NetworkPolicy deny/allow tests, HPA status/metrics
   under bounded load if approved, RBAC `can-i` checks, quota/limit behavior and no
   ClusterRole/Secret exposure.
5. Teardown: `oc delete -k 05_INFRASTRUCTURE/openshift-lab` or delete namespace
   `ecom-openshift-lab`, wait for pods/services/routes/PVCs to terminate, remove any out-of-band
   runtime Secret, check cluster-scoped/RBAC/registry/image/build/cloud residual resources, destroy
   the disposable cluster itself if approved, then run independent residual check and record
   owner/cost/manual action. Billing lag and residual resources mean **zero cost is never claimed**.

## Honest limitations

- Offline validation proves kustomize rendering and manifest security/isolation policy plus
  loopback probe behavior only; it does not prove real OpenShift admission, SCC enforcement,
  route/TLS, CNI NetworkPolicy implementation, metrics/HPA, cluster cost or teardown.
- The lab workload is a synthetic Python probe, not the eight Java services, checkout saga,
  Kafka/Keycloak/PostgreSQL integration, real catalog API or full e-commerce flow.
- ECS Fargate remains primary; adopting OpenShift as an additional/primary runtime requires a new
  approved ADR and substantial migration/CI/CD/security/cost plan.
- `python:3.12.12-slim` multi-arch digest is pinned from Docker Hub metadata at authoring time;
  verify registry availability/pull secret/architecture at approved apply. If cluster policy
  requires Red Hat certified images, replace via reviewed change and revalidate.
- `pod-security.kubernetes.io/*` labels and OpenShift SCC behavior may differ by version;
  compatibility evidence must be recorded during approved apply.
- No OpenShift Local/CRC/ROSA/kind/minikube cluster, Docker daemon, `oc`, cloud CLI or external
  network was used for the local validation; no cloud/paid cluster or cost was created.
````

### File 3 — `05_INFRASTRUCTURE/openshift-lab/kustomization.yaml` — NEW (file 3 of 18 for reference 57)

Kustomize root: namespace ecom-openshift-lab, resource list and ConfigMap generators for synthetic config + probe script.

````yaml
apiVersion: kustomize.config.k8s.io/v1beta1
kind: Kustomization

namespace: ecom-openshift-lab

resources:
  - namespace.yaml
  - resource-governance.yaml
  - rbac.yaml
  - network-policies.yaml
  - deployment.yaml
  - service.yaml
  - route.yaml
  - hpa.yaml
  - pdb.yaml

configMapGenerator:
  - name: catalog-lab-config
    literals:
      - APP_ENV=openshift-lab
      - DATA_CLASS=synthetic
      - LAB_BOUNDARY=isolated-openshift-namespace
      - HTTP_PORT=8080
      - OBSERVABILITY_MODE=stdout-json
      - LAB_EXPIRY=2026-12-31
      - PYTHONDONTWRITEBYTECODE=1
  - name: catalog-lab-probe
    files:
      - probe_server.py
````

### File 4 — `05_INFRASTRUCTURE/openshift-lab/namespace.yaml` — NEW (file 4 of 18 for reference 57)

Dedicated namespace with owner/purpose/expiry/iac-owner/data-class/cost-center/track/isolated-from labels, restricted Pod Security labels and OpenShift annotations.

````yaml
apiVersion: v1
kind: Namespace
metadata:
  name: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    ecom.lab/owner: course-platform
    ecom.lab/purpose: isolated-openshift-comparison-lab
    ecom.lab/expiry: "2026-12-31"
    ecom.lab/iac-owner: openshift-lab-manifests
    ecom.lab/data-class: synthetic
    ecom.lab/cost-center: ecom-course
    ecom.lab/track: openshift-isolated-lab
    ecom.lab/isolated-from: terraform-ecs-platform
    pod-security.kubernetes.io/enforce: restricted
    pod-security.kubernetes.io/audit: restricted
    pod-security.kubernetes.io/warn: restricted
  annotations:
    openshift.io/display-name: "Ecommerce OpenShift Isolated Comparison Lab"
    openshift.io/description: "Optional isolated OpenShift comparison lab; ECS Fargate remains the primary runtime. No shared resources with Terraform/ECS/CDK/Azure/GCP tracks."
````

### File 5 — `05_INFRASTRUCTURE/openshift-lab/resource-governance.yaml` — NEW (file 5 of 18 for reference 57)

ResourceQuota hard caps (CPU/memory/pods/services/zero NodePort/LoadBalancer/PVC/routes/configmaps/secrets) and LimitRange defaults/min/max.

````yaml
apiVersion: v1
kind: ResourceQuota
metadata:
  name: ecom-openshift-lab-quota
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    ecom.lab/track: openshift-isolated-lab
spec:
  hard:
    requests.cpu: "2"
    limits.cpu: "4"
    requests.memory: 2Gi
    limits.memory: 4Gi
    pods: "12"
    services: "4"
    services.nodeports: "0"
    services.loadbalancers: "0"
    persistentvolumeclaims: "0"
    count/configmaps: "6"
    count/secrets: "4"
    count/routes.route.openshift.io: "1"
    count/deployments.apps: "4"
---
apiVersion: v1
kind: LimitRange
metadata:
  name: ecom-openshift-lab-limits
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    ecom.lab/track: openshift-isolated-lab
spec:
  limits:
    - type: Container
      defaultRequest:
        cpu: 50m
        memory: 64Mi
      default:
        cpu: 250m
        memory: 128Mi
      min:
        cpu: 25m
        memory: 32Mi
      max:
        cpu: "1"
        memory: 512Mi
    - type: Pod
      max:
        cpu: "2"
        memory: 1Gi
````

### File 6 — `05_INFRASTRUCTURE/openshift-lab/rbac.yaml` — NEW (file 6 of 18 for reference 57)

Two ServiceAccounts with token automount disabled, namespaced read-only observer Role (no Secrets/wildcards) and RoleBinding.

````yaml
apiVersion: v1
kind: ServiceAccount
metadata:
  name: catalog-lab
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    app.kubernetes.io/name: catalog-lab
    ecom.lab/track: openshift-isolated-lab
automountServiceAccountToken: false
---
apiVersion: v1
kind: ServiceAccount
metadata:
  name: lab-observer
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    ecom.lab/role: observer
    ecom.lab/track: openshift-isolated-lab
automountServiceAccountToken: false
---
apiVersion: rbac.authorization.k8s.io/v1
kind: Role
metadata:
  name: lab-observer
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    ecom.lab/role: observer
    ecom.lab/track: openshift-isolated-lab
rules:
  - apiGroups: [""]
    resources: ["pods", "services", "endpoints", "events", "configmaps"]
    verbs: ["get", "list", "watch"]
  - apiGroups: [""]
    resources: ["pods/log"]
    verbs: ["get"]
---
apiVersion: rbac.authorization.k8s.io/v1
kind: RoleBinding
metadata:
  name: lab-observer
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    ecom.lab/role: observer
    ecom.lab/track: openshift-isolated-lab
subjects:
  - kind: ServiceAccount
    name: lab-observer
    namespace: ecom-openshift-lab
roleRef:
  apiGroup: rbac.authorization.k8s.io
  kind: Role
  name: lab-observer
````

### File 7 — `05_INFRASTRUCTURE/openshift-lab/network-policies.yaml` — NEW (file 7 of 18 for reference 57)

Default-deny ingress/egress, DNS-only egress to openshift-dns/kube-system port 53, ingress to catalog-lab port 8080 only from openshift-ingress/same namespace; no ipBlock.

````yaml
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: default-deny-all
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    ecom.lab/track: openshift-isolated-lab
spec:
  podSelector: {}
  policyTypes:
    - Ingress
    - Egress
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-dns-egress
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    ecom.lab/track: openshift-isolated-lab
spec:
  podSelector: {}
  policyTypes:
    - Egress
  egress:
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: openshift-dns
      ports:
        - protocol: UDP
          port: 53
        - protocol: TCP
          port: 53
    - to:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: kube-system
      ports:
        - protocol: UDP
          port: 53
        - protocol: TCP
          port: 53
---
apiVersion: networking.k8s.io/v1
kind: NetworkPolicy
metadata:
  name: allow-catalog-ingress
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    app.kubernetes.io/name: catalog-lab
    ecom.lab/track: openshift-isolated-lab
spec:
  podSelector:
    matchLabels:
      app.kubernetes.io/name: catalog-lab
  policyTypes:
    - Ingress
  ingress:
    - from:
        - namespaceSelector:
            matchLabels:
              kubernetes.io/metadata.name: openshift-ingress
        - podSelector: {}
      ports:
        - protocol: TCP
          port: 8080
````

### File 8 — `05_INFRASTRUCTURE/openshift-lab/deployment.yaml` — NEW (file 8 of 18 for reference 57)

Single-replica catalog-lab synthetic probe Deployment pinned to python:3.12.12-slim sha256 digest, restricted non-root read-only rootfs, probes, resources, ConfigMap+out-of-band Secret refs.

````yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: catalog-lab
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    app.kubernetes.io/name: catalog-lab
    app.kubernetes.io/component: comparison-lab-probe
    ecom.lab/track: openshift-isolated-lab
    ecom.lab/owner: course-platform
    ecom.lab/data-class: synthetic
  annotations:
    ecom.lab/expiry: "2026-12-31"
    ecom.lab/purpose: "Synthetic OpenShift comparison probe; not the Java catalog service and not the primary ECS runtime."
spec:
  replicas: 1
  revisionHistoryLimit: 2
  progressDeadlineSeconds: 120
  minReadySeconds: 5
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxUnavailable: 0
      maxSurge: 1
  selector:
    matchLabels:
      app.kubernetes.io/name: catalog-lab
  template:
    metadata:
      labels:
        app.kubernetes.io/part-of: ecommerce-platform
        app.kubernetes.io/name: catalog-lab
        app.kubernetes.io/component: comparison-lab-probe
        ecom.lab/track: openshift-isolated-lab
        ecom.lab/data-class: synthetic
    spec:
      serviceAccountName: catalog-lab
      automountServiceAccountToken: false
      terminationGracePeriodSeconds: 15
      securityContext:
        runAsNonRoot: true
        seccompProfile:
          type: RuntimeDefault
      containers:
        - name: catalog-lab
          image: python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c
          imagePullPolicy: IfNotPresent
          command: ["python3", "/opt/lab/probe_server.py"]
          ports:
            - name: http
              containerPort: 8080
              protocol: TCP
          envFrom:
            - configMapRef:
                name: catalog-lab-config
            - secretRef:
                name: ecom-openshift-lab-runtime
                optional: false
          resources:
            requests:
              cpu: 50m
              memory: 64Mi
            limits:
              cpu: 250m
              memory: 128Mi
          securityContext:
            allowPrivilegeEscalation: false
            readOnlyRootFilesystem: true
            runAsNonRoot: true
            capabilities:
              drop: ["ALL"]
            seccompProfile:
              type: RuntimeDefault
          startupProbe:
            httpGet:
              path: /health/live
              port: http
            failureThreshold: 30
            periodSeconds: 2
          livenessProbe:
            httpGet:
              path: /health/live
              port: http
            initialDelaySeconds: 5
            periodSeconds: 10
            timeoutSeconds: 2
            failureThreshold: 3
          readinessProbe:
            httpGet:
              path: /health/ready
              port: http
            initialDelaySeconds: 2
            periodSeconds: 5
            timeoutSeconds: 2
            failureThreshold: 3
          volumeMounts:
            - name: probe-config
              mountPath: /opt/lab
              readOnly: true
            - name: tmp
              mountPath: /tmp
      volumes:
        - name: probe-config
          configMap:
            name: catalog-lab-probe
        - name: tmp
          emptyDir:
            sizeLimit: 16Mi
````

### File 9 — `05_INFRASTRUCTURE/openshift-lab/service.yaml` — NEW (file 9 of 18 for reference 57)

ClusterIP-only Service catalog-lab:8080 selecting catalog-lab; no NodePort/LoadBalancer.

````yaml
apiVersion: v1
kind: Service
metadata:
  name: catalog-lab
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    app.kubernetes.io/name: catalog-lab
    ecom.lab/track: openshift-isolated-lab
spec:
  type: ClusterIP
  selector:
    app.kubernetes.io/name: catalog-lab
  ports:
    - name: http
      protocol: TCP
      port: 8080
      targetPort: http
````

### File 10 — `05_INFRASTRUCTURE/openshift-lab/route.yaml` — NEW (file 10 of 18 for reference 57)

OpenShift Route route.openshift.io/v1 with edge TLS termination, HTTP→HTTPS redirect, no custom host, wildcardPolicy None and expiry annotation.

````yaml
apiVersion: route.openshift.io/v1
kind: Route
metadata:
  name: catalog-lab
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    app.kubernetes.io/name: catalog-lab
    ecom.lab/track: openshift-isolated-lab
  annotations:
    ecom.lab/expiry: "2026-12-31"
    ecom.lab/tls-policy: "edge-redirect; cluster default TLS policy must be verified at approved apply time"
spec:
  to:
    kind: Service
    name: catalog-lab
    weight: 100
  port:
    targetPort: http
  tls:
    termination: edge
    insecureEdgeTerminationPolicy: Redirect
  wildcardPolicy: None
````

### File 11 — `05_INFRASTRUCTURE/openshift-lab/hpa.yaml` — NEW (file 11 of 18 for reference 57)

autoscaling/v2 HPA min 1/max 4 targeting Deployment catalog-lab at CPU 70% with bounded scale up/down behavior.

````yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: catalog-lab
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    app.kubernetes.io/name: catalog-lab
    ecom.lab/track: openshift-isolated-lab
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: catalog-lab
  minReplicas: 1
  maxReplicas: 4
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
  behavior:
    scaleUp:
      stabilizationWindowSeconds: 0
      policies:
        - type: Pods
          value: 1
          periodSeconds: 60
    scaleDown:
      stabilizationWindowSeconds: 300
      policies:
        - type: Pods
          value: 1
          periodSeconds: 60
````

### File 12 — `05_INFRASTRUCTURE/openshift-lab/pdb.yaml` — NEW (file 12 of 18 for reference 57)

policy/v1 PodDisruptionBudget minAvailable 1 selecting catalog-lab.

````yaml
apiVersion: policy/v1
kind: PodDisruptionBudget
metadata:
  name: catalog-lab
  namespace: ecom-openshift-lab
  labels:
    app.kubernetes.io/part-of: ecommerce-platform
    app.kubernetes.io/name: catalog-lab
    ecom.lab/track: openshift-isolated-lab
spec:
  minAvailable: 1
  selector:
    matchLabels:
      app.kubernetes.io/name: catalog-lab
````

### File 13 — `05_INFRASTRUCTURE/openshift-lab/probe_server.py` — NEW (file 13 of 18 for reference 57)

Stdlib synthetic probe server: /health/live, /health/ready, /api/info, JSON 404 and 405 for writes, JSON request logs; no outbound client/cloud SDK.

````python
#!/usr/bin/env python3
"""Synthetic probe server for the isolated OpenShift comparison lab.

No cloud SDK, credential or external dependency. It serves only local lab
health/info endpoints and is mounted from a ConfigMap into the lab container.
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit


class ProbeHandler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "EcomOpenShiftLabProbe/1.0"

    def log_message(self, format: str, *args: object) -> None:
        message = format % args if args else format
        print(
            json.dumps(
                {
                    "event": "http_request",
                    "message": message,
                    "timestamp": datetime.now(timezone.utc)
                    .isoformat(timespec="seconds")
                    .replace("+00:00", "Z"),
                },
                separators=(",", ":"),
            ),
            flush=True,
        )

    def _send_json(self, status: int, payload: dict[str, object], extra_headers: dict[str, str] | None = None) -> None:
        body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        if extra_headers:
            for key, value in extra_headers.items():
                self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _handle(self, method: str) -> None:
        path = urlsplit(self.path).path
        if method not in {"GET", "HEAD"}:
            self._send_json(
                405,
                {"error": "method_not_allowed", "allowed": "GET, HEAD"},
                {"Allow": "GET, HEAD"},
            )
            return
        if path in {"/health/live", "/health/ready"}:
            self._send_json(
                200,
                {
                    "status": "UP",
                    "service": "catalog-lab",
                    "environment": os.environ.get("APP_ENV", "openshift-lab"),
                    "data_class": os.environ.get("DATA_CLASS", "synthetic"),
                },
            )
            return
        if path == "/api/info":
            self._send_json(
                200,
                {
                    "service": "catalog-lab",
                    "description": "Synthetic probe for isolated OpenShift comparison lab; not the Java catalog service.",
                    "environment": os.environ.get("APP_ENV", "openshift-lab"),
                    "data_class": os.environ.get("DATA_CLASS", "synthetic"),
                    "lab_track": "openshift-isolated-lab",
                    "boundary": os.environ.get("LAB_BOUNDARY", "isolated-openshift-namespace"),
                },
            )
            return
        self._send_json(
            404,
            {
                "type": "urn:ecom:openshift-lab:not-found",
                "title": "Not found",
                "status": 404,
                "detail": "No synthetic OpenShift lab probe endpoint matches this path.",
            },
        )

    def do_GET(self) -> None:
        self._handle("GET")

    def do_HEAD(self) -> None:
        self._handle("HEAD")

    def do_POST(self) -> None:
        self._handle("POST")

    def do_PUT(self) -> None:
        self._handle("PUT")

    def do_PATCH(self) -> None:
        self._handle("PATCH")

    def do_DELETE(self) -> None:
        self._handle("DELETE")


class ProbeServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def main() -> int:
    host = os.environ.get("LAB_BIND_HOST", "0.0.0.0")
    port = int(os.environ.get("HTTP_PORT", "8080"))
    server = ProbeServer((host, port), ProbeHandler)
    actual_port = int(server.server_address[1])
    print(json.dumps({"event": "ready", "host": host, "port": actual_port}), flush=True)
    try:
        server.serve_forever(poll_interval=0.05)
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 14 — `05_INFRASTRUCTURE/openshift-lab/scripts/validate_lab.py` — NEW (file 14 of 18 for reference 57)

Offline real kubectl kustomize renderer + 190+ policy checks + loopback probe smoke launcher; never runs oc/kubectl apply or contacts cluster/cloud.

````python
#!/usr/bin/env python3
"""Offline renderer/policy validator and loopback probe smoke for reference 57.

Renders the OpenShift lab with real `kubectl kustomize` (no cluster/context or
cloud call), validates isolation/security/RBAC/NetworkPolicy/quota/Route/HPA
invariants, and optionally starts probe_server.py on 127.0.0.1 for health smoke.
Never runs `oc`/`kubectl apply`, never contacts a cluster or cloud API.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path
from typing import Any
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import yaml

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = PACKAGE_ROOT.parents[1]
NAMESPACE = "ecom-openshift-lab"
REQUIRED_LABELS = {
    "app.kubernetes.io/part-of": "ecommerce-platform",
    "ecom.lab/owner": "course-platform",
    "ecom.lab/purpose": "isolated-openshift-comparison-lab",
    "ecom.lab/expiry": "2026-12-31",
    "ecom.lab/iac-owner": "openshift-lab-manifests",
    "ecom.lab/data-class": "synthetic",
    "ecom.lab/cost-center": "ecom-course",
    "ecom.lab/track": "openshift-isolated-lab",
    "ecom.lab/isolated-from": "terraform-ecs-platform",
}
EXPECTED_KINDS = {
    "Namespace": 1,
    "ResourceQuota": 1,
    "LimitRange": 1,
    "ServiceAccount": 2,
    "Role": 1,
    "RoleBinding": 1,
    "ConfigMap": 2,
    "Deployment": 1,
    "Service": 1,
    "Route": 1,
    "HorizontalPodAutoscaler": 1,
    "PodDisruptionBudget": 1,
    "NetworkPolicy": 3,
}
FORBIDDEN_KINDS = {"Secret", "ClusterRole", "ClusterRoleBinding", "ClusterRoleBindingList", "CustomResourceDefinition"}
SHARED_MARKERS = (
    "tf-aws-dev",
    "cdk-aws-cdk-lab",
    "cdk-adv-aws-cdk-advanced",
    "env/aws-dev",
    "env/azure-dev",
    "env/gcp-dev",
    "ecom.internal",
    "ecom-e2e-",
    "ecom-openshift-lab-runtime-secret-value",
)
DIGEST_IMAGE_RE = re.compile(r"^[a-z0-9][a-z0-9./_:-]+@sha256:[0-9a-f]{64}$")


def load_documents(text: str) -> list[dict[str, Any]]:
    documents: list[dict[str, Any]] = []
    for raw in yaml.safe_load_all(text):
        if raw is None:
            continue
        if not isinstance(raw, dict):
            raise ValueError("rendered YAML document must be an object")
        documents.append(raw)
    return documents


def render_lab(lab_dir: Path = PACKAGE_ROOT, kustomize_bin: str = "kubectl") -> tuple[list[dict[str, Any]], str]:
    completed = subprocess.run(
        [kustomize_bin, "kustomize", str(lab_dir)],
        text=True,
        capture_output=True,
        check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(f"kustomize render failed: {completed.stderr.strip()[-600:]}")
    return load_documents(completed.stdout), completed.stdout


def _find(docs: list[dict[str, Any]], kind: str) -> list[dict[str, Any]]:
    return [doc for doc in docs if doc.get("kind") == kind]


def _labels(doc: dict[str, Any]) -> dict[str, Any]:
    metadata = doc.get("metadata", {})
    return metadata.get("labels", {}) if isinstance(metadata, dict) else {}


def validate_documents(docs: list[dict[str, Any]], rendered_text: str) -> dict[str, Any]:
    errors: list[str] = []
    checks: list[str] = []

    def check(condition: bool, message: str) -> None:
        if condition:
            checks.append(message)
        else:
            errors.append(message)

    kinds: dict[str, int] = {}
    for doc in docs:
        kind = str(doc.get("kind"))
        kinds[kind] = kinds.get(kind, 0) + 1
        check(kind not in FORBIDDEN_KINDS, f"forbidden cluster/secret kind absent: {kind}")
    for kind, expected_count in EXPECTED_KINDS.items():
        check(kinds.get(kind) == expected_count, f"expected {expected_count} {kind} resource(s), found {kinds.get(kind, 0)}")
    check(len(docs) == sum(EXPECTED_KINDS.values()), f"expected 17 rendered resources, found {len(docs)}")

    for marker in SHARED_MARKERS:
        check(marker not in rendered_text, f"no shared/foreign platform marker in rendered manifests: {marker}")

    namespaced_kinds = set(EXPECTED_KINDS) - {"Namespace"}
    for doc in docs:
        kind = str(doc.get("kind"))
        metadata = doc.get("metadata", {})
        name = metadata.get("name") if isinstance(metadata, dict) else None
        check(isinstance(name, str) and bool(name), f"{kind} has metadata.name")
        if kind == "Namespace":
            check(name == NAMESPACE, "namespace resource is exactly ecom-openshift-lab")
        elif kind in namespaced_kinds:
            check(metadata.get("namespace") == NAMESPACE, f"{kind}/{name} is scoped to {NAMESPACE}")
        if kind in {"Deployment", "Service", "Route", "HorizontalPodAutoscaler", "PodDisruptionBudget", "NetworkPolicy"}:
            labels = _labels(doc)
            if kind == "Deployment":
                check(labels.get("ecom.lab/track") == "openshift-isolated-lab", "Deployment has isolated track label")
                check(labels.get("ecom.lab/owner") == "course-platform", "Deployment has owner label")
                check(labels.get("ecom.lab/data-class") == "synthetic", "Deployment has synthetic data label")
                annotations = metadata.get("annotations", {})
                check(annotations.get("ecom.lab/expiry") == "2026-12-31", "Deployment has expiry annotation")
                check("primary ECS runtime" in annotations.get("ecom.lab/purpose", ""), "Deployment documents non-primary ECS boundary")

    namespace = _find(docs, "Namespace")[0]
    ns_labels = _labels(namespace)
    for key, value in REQUIRED_LABELS.items():
        check(ns_labels.get(key) == value, f"namespace required label {key}={value}")
    for level in ("enforce", "audit", "warn"):
        check(ns_labels.get(f"pod-security.kubernetes.io/{level}") == "restricted", f"namespace Pod Security {level}=restricted")
    check("OpenShift" in namespace.get("metadata", {}).get("annotations", {}).get("openshift.io/display-name", ""), "namespace has OpenShift display annotation")

    deployment = _find(docs, "Deployment")[0]
    spec = deployment.get("spec", {})
    check(spec.get("replicas") == 1, "Deployment base replicas is 1")
    pod_spec = spec.get("template", {}).get("spec", {})
    pod_meta = spec.get("template", {}).get("metadata", {})
    check(spec.get("selector", {}).get("matchLabels", {}).get("app.kubernetes.io/name") == "catalog-lab", "Deployment selector is catalog-lab")
    check(pod_meta.get("labels", {}).get("app.kubernetes.io/name") == "catalog-lab", "Deployment pod label is catalog-lab")
    check(pod_spec.get("serviceAccountName") == "catalog-lab", "Deployment uses dedicated catalog-lab ServiceAccount")
    check(pod_spec.get("automountServiceAccountToken") is False, "Deployment disables ServiceAccount token automount")
    check(pod_spec.get("hostNetwork") is not True, "Deployment does not use hostNetwork")
    check(pod_spec.get("hostPID") is not True, "Deployment does not use hostPID")
    check(pod_spec.get("hostIPC") is not True, "Deployment does not use hostIPC")
    pod_security = pod_spec.get("securityContext", {})
    check(pod_security.get("runAsNonRoot") is True, "pod securityContext runAsNonRoot true")
    check(pod_security.get("seccompProfile", {}).get("type") == "RuntimeDefault", "pod seccompProfile RuntimeDefault")
    containers = pod_spec.get("containers", [])
    check(len(containers) == 1 and containers[0].get("name") == "catalog-lab", "Deployment has single catalog-lab container")
    container = containers[0] if containers else {}
    image = str(container.get("image", ""))
    check(bool(DIGEST_IMAGE_RE.match(image)), "container image is pinned by immutable sha256 digest")
    check(":latest" not in image, "container image does not use latest tag")
    check(image.startswith("python:3.12.12-slim@sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c"), "container image pins approved Python 3.12.12-slim digest")
    check(container.get("command") == ["python3", "/opt/lab/probe_server.py"], "container runs mounted synthetic probe script")
    check(container.get("ports", [{}])[0].get("containerPort") == 8080, "container exposes HTTP port 8080")
    container_security = container.get("securityContext", {})
    for key, expected in (
        ("allowPrivilegeEscalation", False),
        ("readOnlyRootFilesystem", True),
        ("runAsNonRoot", True),
    ):
        check(container_security.get(key) is expected, f"container securityContext {key}={expected}")
    check(container_security.get("capabilities", {}).get("drop") == ["ALL"], "container drops ALL capabilities")
    check(container_security.get("seccompProfile", {}).get("type") == "RuntimeDefault", "container seccompProfile RuntimeDefault")
    check("privileged" not in container_security or container_security.get("privileged") is False, "container is not privileged")
    check(not container.get("volumeMounts", []) or all(mount.get("mountPath") != "/var/run/docker.sock" for mount in container["volumeMounts"]), "container does not mount host/docker socket")
    for volume in pod_spec.get("volumes", []):
        check("hostPath" not in volume, f"volume {volume.get('name')} is not hostPath")
    resources = container.get("resources", {})
    check(resources.get("requests", {}).get("cpu") == "50m", "container CPU request bounded")
    check(resources.get("limits", {}).get("cpu") == "250m" and resources.get("limits", {}).get("memory") == "128Mi", "container CPU/memory limits bounded")
    env_from = container.get("envFrom", [])
    config_refs = [item.get("configMapRef", {}).get("name", "") for item in env_from if isinstance(item, dict) and "configMapRef" in item]
    secret_refs = [item.get("secretRef", {}) for item in env_from if isinstance(item, dict) and "secretRef" in item]
    check(any(ref.startswith("catalog-lab-config-") for ref in config_refs), "Deployment references generated catalog-lab-config ConfigMap")
    check(len(secret_refs) == 1 and secret_refs[0].get("name") == "ecom-openshift-lab-runtime", "Deployment references out-of-band runtime Secret")
    check(secret_refs and secret_refs[0].get("optional") is False, "runtime Secret reference is required (optional false)")
    check(not container.get("env"), "Deployment has no inline env secret literals")
    probes = container.get("startupProbe"), container.get("livenessProbe"), container.get("readinessProbe")
    check(all(probe and probe.get("httpGet", {}).get("port") == "http" for probe in probes), "startup/liveness/readiness probes use HTTP port")
    check(container.get("livenessProbe", {}).get("httpGet", {}).get("path") == "/health/live", "liveness probe hits /health/live")
    check(container.get("readinessProbe", {}).get("httpGet", {}).get("path") == "/health/ready", "readiness probe hits /health/ready")
    volumes = pod_spec.get("volumes", [])
    volume_names = {volume.get("name") for volume in volumes}
    check({"probe-config", "tmp"} <= volume_names, "Deployment has probe config and tmp volumes")
    config_volume = next((volume for volume in volumes if volume.get("name") == "probe-config"), {})
    check(config_volume.get("configMap", {}).get("name", "").startswith("catalog-lab-probe-"), "probe volume references generated catalog-lab-probe ConfigMap")
    tmp_volume = next((volume for volume in volumes if volume.get("name") == "tmp"), {})
    check(tmp_volume.get("emptyDir", {}).get("sizeLimit") == "16Mi", "tmp emptyDir size bounded to 16Mi")

    configmaps = _find(docs, "ConfigMap")
    config_map = next((cm for cm in configmaps if cm.get("metadata", {}).get("name", "").startswith("catalog-lab-config-")), None)
    probe_map = next((cm for cm in configmaps if cm.get("metadata", {}).get("name", "").startswith("catalog-lab-probe-")), None)
    check(config_map is not None, "generated catalog-lab-config ConfigMap exists")
    check(probe_map is not None, "generated catalog-lab-probe ConfigMap exists")
    if config_map is not None:
        data = config_map.get("data", {})
        check(data.get("APP_ENV") == "openshift-lab" and data.get("DATA_CLASS") == "synthetic", "ConfigMap contains synthetic lab environment config")
        check(data.get("LAB_BOUNDARY") == "isolated-openshift-namespace", "ConfigMap records isolated namespace boundary")
        check(data.get("HTTP_PORT") == "8080", "ConfigMap sets HTTP_PORT 8080")
        check(data.get("PYTHONDONTWRITEBYTECODE") == "1", "ConfigMap disables bytecode writes")
        check(not any("secret" in key.lower() or "password" in key.lower() or "token" in key.lower() for key in data), "ConfigMap contains no secret-named keys")
    if probe_map is not None:
        script = probe_map.get("data", {}).get("probe_server.py", "")
        check(isinstance(script, str) and "class ProbeHandler" in script and "/health/ready" in script, "probe ConfigMap contains the probe script")
        check("http://" not in script and "https://" not in script, "probe script makes no outbound HTTP call")

    service = _find(docs, "Service")[0]
    service_spec = service.get("spec", {})
    check(service_spec.get("type") == "ClusterIP", "Service is ClusterIP only")
    check("nodePort" not in service_spec and all("nodePort" not in port for port in service_spec.get("ports", [])), "Service has no nodePort")
    check(service_spec.get("selector") == {"app.kubernetes.io/name": "catalog-lab"}, "Service selects catalog-lab only")
    check(service_spec.get("ports", [{}])[0].get("port") == 8080 and service_spec.get("ports", [{}])[0].get("targetPort") == "http", "Service exposes 8080 to http targetPort")

    route = _find(docs, "Route")[0]
    check(route.get("apiVersion") == "route.openshift.io/v1", "Route uses OpenShift route.openshift.io/v1")
    route_spec = route.get("spec", {})
    check("host" not in route_spec, "Route does not hardcode custom host")
    check(route_spec.get("wildcardPolicy") == "None", "Route wildcardPolicy None")
    check(route_spec.get("to", {}).get("kind") == "Service" and route_spec.get("to", {}).get("name") == "catalog-lab", "Route targets catalog-lab Service")
    check(route_spec.get("tls", {}).get("termination") == "edge", "Route uses edge TLS termination")
    check(route_spec.get("tls", {}).get("insecureEdgeTerminationPolicy") == "Redirect", "Route redirects insecure HTTP to HTTPS")

    hpa = _find(docs, "HorizontalPodAutoscaler")[0]
    hpa_spec = hpa.get("spec", {})
    check(hpa.get("apiVersion") == "autoscaling/v2", "HPA uses autoscaling/v2")
    check(hpa_spec.get("minReplicas") == 1 and hpa_spec.get("maxReplicas") == 4, "HPA bounds min 1 max 4")
    check(hpa_spec.get("scaleTargetRef", {}).get("kind") == "Deployment" and hpa_spec.get("scaleTargetRef", {}).get("name") == "catalog-lab", "HPA targets catalog-lab Deployment")
    metrics = hpa_spec.get("metrics", [])
    check(len(metrics) == 1 and metrics[0].get("resource", {}).get("name") == "cpu" and metrics[0].get("resource", {}).get("target", {}).get("averageUtilization") == 70, "HPA uses CPU 70 percent target")
    check(hpa_spec.get("behavior", {}).get("scaleDown", {}).get("stabilizationWindowSeconds") == 300, "HPA scaleDown stabilization 300s")

    pdb = _find(docs, "PodDisruptionBudget")[0]
    check(pdb.get("spec", {}).get("minAvailable") == 1, "PDB minAvailable is 1")
    check(pdb.get("spec", {}).get("selector", {}).get("matchLabels", {}).get("app.kubernetes.io/name") == "catalog-lab", "PDB selects catalog-lab")

    quota = _find(docs, "ResourceQuota")[0]
    hard = quota.get("spec", {}).get("hard", {})
    for key, value in (
        ("requests.cpu", "2"),
        ("limits.cpu", "4"),
        ("requests.memory", "2Gi"),
        ("limits.memory", "4Gi"),
        ("pods", "12"),
        ("services.nodeports", "0"),
        ("services.loadbalancers", "0"),
        ("persistentvolumeclaims", "0"),
        ("count/routes.route.openshift.io", "1"),
    ):
        check(hard.get(key) == value, f"ResourceQuota bound {key}={value}")
    limit_range = _find(docs, "LimitRange")[0]
    limits = limit_range.get("spec", {}).get("limits", [])
    container_limit = next((item for item in limits if item.get("type") == "Container"), {})
    check(container_limit.get("default", {}).get("cpu") == "250m" and container_limit.get("max", {}).get("memory") == "512Mi", "LimitRange bounds container CPU/memory")

    service_accounts = {sa.get("metadata", {}).get("name"): sa for sa in _find(docs, "ServiceAccount")}
    check(set(service_accounts) == {"catalog-lab", "lab-observer"}, "exactly catalog-lab and lab-observer ServiceAccounts")
    for name, sa in service_accounts.items():
        check(sa.get("automountServiceAccountToken") is False, f"ServiceAccount {name} disables token automount")
    role = _find(docs, "Role")[0]
    role_rules = role.get("rules", [])
    check(all(rule.get("apiGroups") == [""] for rule in role_rules), "Role uses only core API group")
    check(all(set(rule.get("verbs", [])) <= {"get", "list", "watch"} for rule in role_rules), "Role uses read-only verbs only")
    all_resources = [resource for rule in role_rules for resource in rule.get("resources", [])]
    check("*" not in all_resources, "Role has no wildcard resources")
    check("secrets" not in all_resources, "Role cannot read Secrets")
    check(set(all_resources) <= {"pods", "services", "endpoints", "events", "configmaps", "pods/log"}, "Role resources are bounded read-only observer set")
    binding = _find(docs, "RoleBinding")[0]
    check(binding.get("roleRef", {}).get("kind") == "Role" and binding.get("roleRef", {}).get("name") == "lab-observer", "RoleBinding references namespaced Role lab-observer")
    subjects = binding.get("subjects", [])
    check(len(subjects) == 1 and subjects[0].get("kind") == "ServiceAccount" and subjects[0].get("name") == "lab-observer" and subjects[0].get("namespace") == NAMESPACE, "RoleBinding binds only lab-observer ServiceAccount in lab namespace")

    policies = _find(docs, "NetworkPolicy")
    default_deny = next((policy for policy in policies if policy.get("metadata", {}).get("name") == "default-deny-all"), None)
    check(default_deny is not None, "default-deny-all NetworkPolicy exists")
    if default_deny is not None:
        check(default_deny.get("spec", {}).get("podSelector") == {}, "default-deny selects all pods")
        check(set(default_deny.get("spec", {}).get("policyTypes", [])) == {"Ingress", "Egress"}, "default-deny covers Ingress and Egress")
    dns_policy = next((policy for policy in policies if policy.get("metadata", {}).get("name") == "allow-dns-egress"), None)
    check(dns_policy is not None, "allow-dns-egress NetworkPolicy exists")
    if dns_policy is not None:
        egress = dns_policy.get("spec", {}).get("egress", [])
        check(len(egress) >= 1 and all(rule.get("ports") for rule in egress), "DNS egress is port-bounded")
        for rule in egress:
            for port in rule.get("ports", []):
                check(port.get("port") == 53 and port.get("protocol") in {"UDP", "TCP"}, "DNS egress allows only UDP/TCP 53")
            for target in rule.get("to", []):
                selector = target.get("namespaceSelector", {}).get("matchLabels", {})
                check(selector.get("kubernetes.io/metadata.name") in {"openshift-dns", "kube-system"}, "DNS egress targets only DNS namespaces")
    ingress_policy = next((policy for policy in policies if policy.get("metadata", {}).get("name") == "allow-catalog-ingress"), None)
    check(ingress_policy is not None, "allow-catalog-ingress NetworkPolicy exists")
    if ingress_policy is not None:
        ingress = ingress_policy.get("spec", {}).get("ingress", [])
        check(len(ingress) == 1, "catalog ingress policy has one bounded rule")
        for rule in ingress:
            check(all(port.get("port") == 8080 and port.get("protocol") == "TCP" for port in rule.get("ports", [])), "catalog ingress allows only TCP 8080")
            for peer in rule.get("from", []):
                targets = peer.get("namespaceSelector", {}).get("matchLabels", {})
                check(
                    targets.get("kubernetes.io/metadata.name") == "openshift-ingress" or peer == {"podSelector": {}},
                    "catalog ingress peer is openshift-ingress or same namespace",
                )
    check("ipBlock" not in rendered_text, "no ipBlock/0.0.0.0-allow network policy rule")

    return {
        "reference": "57",
        "lab_only": True,
        "namespace": NAMESPACE,
        "resource_count": len(docs),
        "kinds": dict(sorted(kinds.items())),
        "passed": not errors,
        "errors": errors,
        "checks_passed": len(checks),
        "checks": checks,
        "cloud_actions": "NOT EXECUTED",
        "cluster_actions": "NOT EXECUTED",
    }


def probe_smoke(script_path: Path = PACKAGE_ROOT / "probe_server.py") -> dict[str, Any]:
    env = os.environ.copy()
    env["LAB_BIND_HOST"] = "127.0.0.1"
    env["HTTP_PORT"] = "0"
    env["APP_ENV"] = "openshift-lab"
    env["DATA_CLASS"] = "synthetic"
    process = subprocess.Popen(
        [sys.executable, str(script_path)],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        env=env,
    )
    checks: list[dict[str, Any]] = []
    errors: list[str] = []
    try:
        ready_line = process.stdout.readline() if process.stdout is not None else ""
        ready = json.loads(ready_line)
        port = int(ready["port"])
        base = f"http://127.0.0.1:{port}"

        def request(path: str, method: str = "GET") -> tuple[int, dict[str, Any]]:
            req = Request(base + path, method=method, headers={"Accept": "application/json"})
            try:
                with urlopen(req, timeout=5) as response:
                    status = int(response.status)
                    body = response.read(65536)
            except HTTPError as error:
                status = int(error.code)
                body = error.read(65536)
            payload = json.loads(body.decode("utf-8"))
            return status, payload

        for path, expected_status, expected_fields in (
            ("/health/live", 200, {"status": "UP", "service": "catalog-lab", "environment": "openshift-lab"}),
            ("/health/ready", 200, {"status": "UP", "data_class": "synthetic"}),
            ("/api/info", 200, {"service": "catalog-lab", "data_class": "synthetic", "lab_track": "openshift-isolated-lab"}),
            ("/missing", 404, {"status": 404}),
        ):
            status, payload = request(path)
            matched = status == expected_status and all(payload.get(k) == v for k, v in expected_fields.items())
            checks.append({"path": path, "method": "GET", "status": status, "passed": matched})
            if not matched:
                errors.append(f"GET {path} expected {expected_status}/{expected_fields}, got {status}/{payload}")
        status, payload = request("/health/live", "POST")
        matched = status == 405 and payload.get("error") == "method_not_allowed"
        checks.append({"path": "/health/live", "method": "POST", "status": status, "passed": matched})
        if not matched:
            errors.append(f"POST /health/live expected 405 method_not_allowed, got {status}/{payload}")
    except Exception as error:
        errors.append(f"probe smoke failed: {type(error).__name__}: {error}")
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait(timeout=5)
        if process.stdout is not None:
            process.stdout.close()
        if process.stderr is not None:
            process.stderr.close()
    return {
        "probe_loopback": True,
        "bind_host": "127.0.0.1",
        "passed": not errors,
        "errors": errors,
        "checks": checks,
        "cloud_actions": "NOT EXECUTED",
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Render and validate isolated OpenShift lab manifests/probe offline")
    parser.add_argument("--lab-dir", default=str(PACKAGE_ROOT))
    parser.add_argument("--kustomize-bin", default="kubectl")
    parser.add_argument("--probe-smoke", action="store_true")
    parser.add_argument("--output", default="")
    args = parser.parse_args(argv)
    lab_dir = Path(args.lab_dir)
    try:
        docs, rendered_text = render_lab(lab_dir=lab_dir, kustomize_bin=args.kustomize_bin)
        report = validate_documents(docs, rendered_text)
        if args.probe_smoke:
            report["probe_smoke"] = probe_smoke(lab_dir / "probe_server.py")
            if not report["probe_smoke"]["passed"]:
                report["passed"] = False
                report["errors"].extend(report["probe_smoke"]["errors"])
        report["rendered_sha256"] = __import__("hashlib").sha256(rendered_text.encode("utf-8")).hexdigest()
    except Exception as error:
        report = {"reference": "57", "passed": False, "errors": [f"{type(error).__name__}: {error}"], "cloud_actions": "NOT EXECUTED", "cluster_actions": "NOT EXECUTED"}
    if args.output:
        output_path = Path(args.output)
        output_path.parent.mkdir(parents=True, exist_ok=True)
        output_path.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report.get("passed") else 1


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 15 — `05_INFRASTRUCTURE/openshift-lab/scripts/scan_project.py` — NEW (file 15 of 18 for reference 57)

Offline scanner for secrets, state/kubeconfig files, markers, suppressions, wildcard RBAC and committed Secret manifests across lab + ADR.

````python
#!/usr/bin/env python3
"""Offline secret/marker/suppression/Secret-manifest scan for reference 57.

Scans the OpenShift lab directory and ADR-0022 by default. Never contacts a
cluster, runs oc/kubectl apply, or calls a cloud API.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

LAB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = LAB_ROOT.parents[1]
ADR_PATH = WORKSPACE_ROOT / "02_ARCHITECTURE" / "adr" / "ADR-0022-openshift-optional-runtime-decision.md"
DEFAULT_ROOTS = [LAB_ROOT]
EXTRA_FILES = [ADR_PATH]
SKIP_DIRS = {".git", "__pycache__", ".pytest_cache", ".mypy_cache"}
TEXT_SUFFIXES = {
    ".py", ".json", ".md", ".sh", ".yml", ".yaml", ".txt", ".toml", ".cfg", ".ini", ".gitignore", "",
}
FORBIDDEN_NAMES = {"backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan", "kubeconfig", "config"}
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
        re.compile(r"(?i)\b(password|passwd|secret|client_secret|stringData)\s*[:=]\s*['\"][^'\"\s]{8,}['\"]"),
    ),
    ("committed Kubernetes Secret manifest", re.compile(r"^\s*kind:\s*Secret\s*$")),
    ("wildcard RBAC verb list", re.compile(r"\bverbs:\s*\[\s*['\"]?\*\s*['\"]?\s*\]")),
]
MANIFEST_ONLY_PATTERNS = [
    ("cluster-admin binding reference", re.compile("cluster-" + "admin")),
]


def main() -> int:
    roots = [Path(arg).resolve() for arg in sys.argv[1:]] if len(sys.argv) > 1 else [p.resolve() for p in DEFAULT_ROOTS]
    missing = [str(root) for root in roots if not root.is_dir()]
    if missing:
        print(f"scan root not found: {missing}", file=sys.stderr)
        return 2
    paths: list[Path] = []
    for root in roots:
        paths.extend(sorted(path for path in root.rglob("*") if path.is_file()))
    paths.extend(path for path in EXTRA_FILES if path.is_file())
    findings: list[str] = []
    scanned = 0
    self_path = Path(__file__).resolve()
    for path in sorted(set(paths)):
        relative_parts = path.relative_to(LAB_ROOT).parts if LAB_ROOT in path.parents else path.parts
        if any(part in SKIP_DIRS for part in relative_parts):
            continue
        if path.resolve() == self_path:
            continue
        if path.name in FORBIDDEN_NAMES or any(path.name.endswith(suffix) for suffix in FORBIDDEN_SUFFIXES):
            findings.append(f"{path.relative_to(WORKSPACE_ROOT)}: forbidden state/secret/plan file")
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
            if path.suffix in {".yaml", ".yml"}:
                for label, pattern in MANIFEST_ONLY_PATTERNS:
                    if pattern.search(line):
                        findings.append(f"{relative}:{line_number}: {label}")
    if findings:
        print(f"OPENSHIFT LAB SCAN FAILED ({len(findings)} finding(s)):", file=sys.stderr)
        for finding in findings:
            print(f"  {finding}", file=sys.stderr)
        return 1
    print(
        f"OPENSHIFT LAB SCAN PASSED: scanned {scanned} text files; no secrets, committed Secret manifests, "
        "state/kubeconfig files, task markers, suppressions or wildcard RBAC found."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 16 — `05_INFRASTRUCTURE/openshift-lab/scripts/run-local-validation.sh` — NEW (file 16 of 18 for reference 57)

Eight-stage offline validation: syntax/YAML, scan, 8 tests, real kustomize/policy/probe validator, ADR/README boundary, deterministic render, secret scans and reference validator.

````bash
#!/usr/bin/env bash
# Offline/local-only validation for reference 57 OpenShift decision + isolated lab.
# Real offline kustomize render + policy validator + loopback probe smoke only.
# Never runs oc/kubectl apply, starts a cluster, uses Docker/cloud credentials or calls cloud APIs.
set -euo pipefail

LAB_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
WORKSPACE_ROOT="$(cd "$LAB_DIR/../.." && pwd)"
export PYTHONDONTWRITEBYTECODE=1

TMP_ROOT="$(mktemp -d "${TMPDIR:-/tmp}/oslab57-validation.XXXXXX")"
cleanup() {
  rm -rf "$TMP_ROOT"
}
trap cleanup EXIT

echo "[1/8] Compiling Python, checking shell syntax and rendering OpenShift manifests offline with kubectl kustomize..."
python3 - "$LAB_DIR" <<'PY'
from pathlib import Path
import sys
import yaml

lab = Path(sys.argv[1])
files = sorted(path for path in lab.rglob("*.py") if "__pycache__" not in path.parts)
if not files:
    raise SystemExit("no Python files found for syntax check")
for path in files:
    compile(path.read_text(encoding="utf-8"), str(path), "exec")
yaml_files = sorted(lab.glob("*.yaml"))
if not yaml_files:
    raise SystemExit("no manifest YAML files found")
for path in yaml_files:
    docs = [doc for doc in yaml.safe_load_all(path.read_text(encoding="utf-8")) if doc is not None]
    assert docs and all(isinstance(doc, dict) for doc in docs), path
print(f"Python syntax compiled for {len(files)} files; parsed {len(yaml_files)} manifest files.")
PY
bash -n "$LAB_DIR/scripts/run-local-validation.sh"

echo "[2/8] Scanning lab manifests/scripts, tests, README and ADR-0022 for secrets/state/markers/suppressions..."
python3 "$LAB_DIR/scripts/scan_project.py"

echo "[3/8] Running offline manifest/policy/ADR/probe loopback tests..."
cd "$LAB_DIR"
python3 -m unittest discover -s tests -p 'test_*.py' -v

echo "[4/8] Rendering with real kubectl kustomize and validating isolation/security/RBAC/NetworkPolicy/Route/HPA/PDB + probe..."
python3 "$LAB_DIR/scripts/validate_lab.py" --probe-smoke --output "$TMP_ROOT/lab-report.json" > "$TMP_ROOT/lab-out.json"
python3 - "$TMP_ROOT/lab-report.json" <<'PY'
from pathlib import Path
import json
import sys

report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
assert report["passed"] is True, report["errors"]
assert report["reference"] == "57" and report["lab_only"] is True
assert report["namespace"] == "ecom-openshift-lab"
assert report["resource_count"] == 17
assert report["cloud_actions"] == "NOT EXECUTED"
assert report["cluster_actions"] == "NOT EXECUTED"
assert report["checks_passed"] >= 60
assert report["probe_smoke"]["passed"] is True
assert len(report["errors"]) == 0
print(
    f"OpenShift lab validator passed: {report['resource_count']} rendered resources, "
    f"{report['checks_passed']} policy checks, probe loopback smoke passed; cloud/cluster actions NOT EXECUTED."
)
PY

echo "[5/8] Checking ADR-0022 decision boundary and teardown/residual guidance..."
python3 - "$WORKSPACE_ROOT" <<'PY'
from pathlib import Path
import sys
root = Path(sys.argv[1])
adr = (root / "02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md").read_text(encoding="utf-8")
readme = (root / "05_INFRASTRUCTURE/openshift-lab/README.md").read_text(encoding="utf-8")
normalized = " ".join(adr.split())
for token in (
    "Status: **PROPOSED",
    "ECS Fargate remains the primary AWS runtime",
    "optional, isolated, comparison/teaching-lab only",
    "does not approve OpenShift as a primary or additional production runtime",
    "new ADR with explicit",
    "NOT EXECUTED",
    "zero cost is never claimed",
):
    assert token in normalized, f"ADR missing decision boundary: {token}"
for token in (
    "zero cost is never claimed",
    "residual",
    "teardown",
    "time-box",
    "NOT EXECUTED",
    "kubectl kustomize",
    "NetworkPolicy",
    "Route",
    "HPA",
):
    assert token in readme, f"README missing lab/teardown guidance: {token}"
print("ADR decision boundary and README apply/teardown/residual guidance checked.")
PY

echo "[6/8] Re-rendering to confirm deterministic kustomize output..."
kubectl kustomize "$LAB_DIR" > "$TMP_ROOT/rendered-a.yaml"
kubectl kustomize "$LAB_DIR" > "$TMP_ROOT/rendered-b.yaml"
cmp "$TMP_ROOT/rendered-a.yaml" "$TMP_ROOT/rendered-b.yaml"
echo "kubectl kustomize output deterministic across two offline renders."

echo "[7/8] Running existing secret-scan compatibility gates on lab and ADR directory..."
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$LAB_DIR"
python3 "$WORKSPACE_ROOT/04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py" --root "$WORKSPACE_ROOT/02_ARCHITECTURE/adr"

echo "[8/8] Validating reference 57 exact file sections, diagrams, decision/lab/manifests/docs and map..."
python3 "$LAB_DIR/scripts/verify_reference_57.py"

echo "LOCAL VALIDATION PASSED: ADR-0022 decision boundary, real offline kustomize render, 17-resource isolation/security/RBAC/NetworkPolicy/Route/HPA/PDB validator, loopback probe smoke, scanners and reference 57 doc/map validation succeeded with NO OpenShift/Kubernetes cluster, Docker, or cloud/network call."
````

### File 17 — `05_INFRASTRUCTURE/openshift-lab/scripts/verify_reference_57.py` — NEW (file 17 of 18 for reference 57)

Offline validator for exact doc sections/disclosures/Mermaid, ADR decision, lab manifests/validator/probe guardrails, residue and map invariants.

````python
#!/usr/bin/env python3
"""Offline validator for reference 57 OpenShift decision + isolated lab.

Checks exact doc sections, required headings/disclosures, 10 Mermaid diagrams,
ADR-0022 decision boundary, offline kustomize render/policy checks, probe
guardrails, clean cache/state residue and service-map row/pointer invariants.
Never runs oc/kubectl apply, starts a cluster or calls a cloud API.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

LAB_ROOT = Path(__file__).resolve().parent.parent
WORKSPACE_ROOT = LAB_ROOT.parents[1]
DOC_RELATIVE = Path(
    "04_APPLICATION/ecommerce-platform/docs/"
    "57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md"
)
DOC_PATH = WORKSPACE_ROOT / DOC_RELATIVE
MAP_PATH = WORKSPACE_ROOT / "04_APPLICATION/ecommerce-platform/docs/SERVICE_REFERENCE_MAP.md"
ADR_RELATIVE = "02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md"
ADR_PATH = WORKSPACE_ROOT / ADR_RELATIVE
LAB_REL = "05_INFRASTRUCTURE/openshift-lab"

EXPECTED_FILES = [
    ADR_RELATIVE,
    f"{LAB_REL}/README.md",
    f"{LAB_REL}/kustomization.yaml",
    f"{LAB_REL}/namespace.yaml",
    f"{LAB_REL}/resource-governance.yaml",
    f"{LAB_REL}/rbac.yaml",
    f"{LAB_REL}/network-policies.yaml",
    f"{LAB_REL}/deployment.yaml",
    f"{LAB_REL}/service.yaml",
    f"{LAB_REL}/route.yaml",
    f"{LAB_REL}/hpa.yaml",
    f"{LAB_REL}/pdb.yaml",
    f"{LAB_REL}/probe_server.py",
    f"{LAB_REL}/scripts/validate_lab.py",
    f"{LAB_REL}/scripts/scan_project.py",
    f"{LAB_REL}/scripts/run-local-validation.sh",
    f"{LAB_REL}/scripts/verify_reference_57.py",
    f"{LAB_REL}/tests/test_openshift_lab.py",
]

REQUIRED_HEADINGS = [
    "# 57 — OpenShift Isolated Lab and Runtime Decision: ADR-0022, Kustomize Manifests, Offline Validator, Probe Smoke and Full Reference",
    "## Clear classification",
    "## Start here",
    "## Component-by-component comparison",
    "## Complete file contents",
    "## Local validation evidence",
    "## Warnings, limitations and honest gap register",
    "## Cloud/cluster-only procedure (documented only, NOT EXECUTED)",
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
    "ADR-0022",
    "ECS Fargate",
    "primary runtime",
    "optional",
    "isolated",
    "OpenShift Local",
    "ROSA",
    "Kubernetes",
    "namespace",
    "Route",
    "HPA",
    "NetworkPolicy",
    "ResourceQuota",
    "LimitRange",
    "RBAC",
    "ServiceAccount",
    "ClusterIP",
    "kubectl kustomize",
    "restricted",
    "non-root",
    "read-only",
    "no committed Secret",
    "immutable digest",
    "python:3.12.12-slim",
    "sha256:f3fa41d74a768c2fce8016b98c191ae8c1bacd8f1152870a3f9f87d350920b7c",
    "time-boxed",
    "expiry",
    "budget",
    "teardown",
    "residual",
    "zero cost",
    "billing lag",
    "cluster-admin",
    "typed",
    "reference 56",
    "reference 58",
    "feature parity",
    "cross-cloud equivalence",
    "/health/live",
    "/health/ready",
    "404",
    "405",
]
REQUIRED_MERMAID_COUNT = 10


def fail(errors: list[str]) -> int:
    print(f"REFERENCE 57 VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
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
    diagram_headings = re.findall(r"^### Diagram 57\.(\d+) — ", doc, re.M)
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
    errors.extend(table_width_errors(doc, "doc 57"))
    return errors, len(sections), len(mermaid_blocks)


def validate_files_and_hygiene() -> list[str]:
    errors: list[str] = []
    expected_lab = {path[len(LAB_REL) + 1:] for path in EXPECTED_FILES if path.startswith(LAB_REL + "/")}
    actual_lab: set[str] = set()
    for path in LAB_ROOT.rglob("*"):
        relative_parts = path.relative_to(LAB_ROOT).parts
        if any(part in {"__pycache__", ".pytest_cache", ".mypy_cache"} for part in relative_parts):
            errors.append(f"cache residue in OpenShift lab: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if relative_parts and relative_parts[0] in {"rendered", "tmp", "evidence"}:
            errors.append(f"temporary residue in OpenShift lab: {path.relative_to(WORKSPACE_ROOT)}")
            continue
        if not path.is_file():
            continue
        relative = path.relative_to(LAB_ROOT).as_posix()
        actual_lab.add(relative)
        if path.suffix in {".pyc", ".pyo", ".sqlite", ".sqlite3", ".log"}:
            errors.append(f"cache/db/log residue in OpenShift lab: {relative}")
        if path.name in {"kubeconfig", "config", "backend.hcl", "terraform.tfvars", "terraform.tfstate", "terraform.tfplan"}:
            errors.append(f"state/kubeconfig/secret residue in OpenShift lab: {relative}")
    extra = sorted(actual_lab - expected_lab)
    missing = sorted(expected_lab - actual_lab)
    if missing:
        errors.append(f"missing OpenShift lab files: {missing}")
    if extra:
        errors.append(f"unexpected files in OpenShift lab: {extra}")
    if not ADR_PATH.is_file():
        errors.append(f"ADR-0022 missing: {ADR_RELATIVE}")
    return errors


def validate_decision_and_manifests() -> list[str]:
    errors: list[str] = []
    if ADR_PATH.is_file():
        adr = " ".join(ADR_PATH.read_text(encoding="utf-8").split())
        for token in (
            "Status: **PROPOSED",
            "ECS Fargate remains the primary AWS runtime",
            "optional, isolated, comparison/teaching-lab only",
            "does not approve OpenShift as a primary or additional production runtime",
            "No resource, namespace, network, image registry/repository, service account, secret",
            "new ADR with explicit",
            "NOT EXECUTED",
            "zero cost is never claimed",
            "teardown",
            "residual",
            "billing lag",
        ):
            if token not in adr:
                errors.append(f"ADR-0022 missing decision/evidence token: {token}")
    manifest_text = ""
    for filename in (
        "kustomization.yaml",
        "namespace.yaml",
        "resource-governance.yaml",
        "rbac.yaml",
        "network-policies.yaml",
        "deployment.yaml",
        "service.yaml",
        "route.yaml",
        "hpa.yaml",
        "pdb.yaml",
    ):
        path = LAB_ROOT / filename
        if path.is_file():
            manifest_text += "\n" + path.read_text(encoding="utf-8")
    for forbidden in (
        "kind: Secret",
        "kind: ClusterRole",
        "kind: ClusterRoleBinding",
        "type: LoadBalancer",
        "type: NodePort",
        "hostPath:",
        "hostNetwork: true",
        "hostPID: true",
        "hostIPC: true",
        "privileged: true",
        "0.0.0.0/0",
        "cluster-" + "admin",
        ":latest",
    ):
        if forbidden in manifest_text:
            errors.append(f"OpenShift manifests contain forbidden pattern: {forbidden}")

    probe = (LAB_ROOT / "probe_server.py").read_text(encoding="utf-8") if (LAB_ROOT / "probe_server.py").is_file() else ""
    for token in ("/health/live", "/health/ready", "/api/info", "405", "404", "class ProbeHandler", "ThreadingHTTPServer"):
        if token not in probe:
            errors.append(f"probe_server.py missing endpoint/behavior token: {token}")
    for forbidden in ("urlopen", "requests", "boto3", "http.client", "CloudExecutionBlocked"):
        if forbidden in probe:
            errors.append(f"probe_server.py contains forbidden outbound/client token: {forbidden}")

    sys.path.insert(0, str(LAB_ROOT / "scripts"))
    try:
        from validate_lab import render_lab, validate_documents
    except Exception as error:
        errors.append(f"validate_lab cannot be imported: {error}")
        return errors
    try:
        docs, rendered = render_lab()
        report = validate_documents(docs, rendered)
    except Exception as error:
        errors.append(f"offline kustomize render/validation failed: {error}")
        return errors
    if not report["passed"]:
        errors.extend(f"OpenShift lab policy: {item}" for item in report["errors"][:20])
    if report.get("resource_count") != 17:
        errors.append(f"expected 17 rendered OpenShift lab resources, got {report.get('resource_count')}")
    if report.get("namespace") != "ecom-openshift-lab":
        errors.append("rendered OpenShift lab namespace mismatch")
    if report.get("cloud_actions") != "NOT EXECUTED" or report.get("cluster_actions") != "NOT EXECUTED":
        errors.append("OpenShift lab report must keep cloud/cluster actions NOT EXECUTED")

    validator = (LAB_ROOT / "scripts" / "validate_lab.py").read_text(encoding="utf-8")
    for token in ("kubectl", "kustomize", "NetworkPolicy", "ResourceQuota", "LimitRange", "RoleBinding", "HorizontalPodAutoscaler", "PodDisruptionBudget", "Route", "DIGEST_IMAGE_RE", "probe_smoke"):
        if token not in validator:
            errors.append(f"validate_lab.py missing guardrail: {token}")
    for forbidden in ("subprocess.run([\"kubectl\", \"apply\"", "\"oc\", \"apply\"", "boto3", "import requests", "from requests"):
        if forbidden in validator:
            errors.append(f"validate_lab.py contains forbidden cluster/cloud call token: {forbidden}")

    readme = (LAB_ROOT / "README.md").read_text(encoding="utf-8")
    for token in ("ECS Fargate remains the primary runtime", "NOT EXECUTED", "teardown", "residual", "zero cost is never claimed", "time-box", "Route", "HPA", "NetworkPolicy", "kubectl kustomize"):
        if token not in readme:
            errors.append(f"OpenShift lab README missing honesty/runbook token: {token}")
    return errors


def validate_map() -> list[str]:
    errors: list[str] = []
    if not MAP_PATH.is_file():
        return [f"service reference map missing: {MAP_PATH}"]
    map_text = MAP_PATH.read_text(encoding="utf-8")
    row_57 = next(
        (
            line
            for line in map_text.splitlines()
            if line.startswith("| 57 |")
            and "57-REDHAT-OPENSHIFT_ISOLATED_LAB_AND_RUNTIME_DECISION_FULL_REFERENCE.md" in line
        ),
        "",
    )
    if not row_57:
        errors.append("service map row 57 registry entry is missing")
    else:
        if "PLANNED" in row_57 or "NOT CREATED" in row_57:
            errors.append("service map row 57 still marks reference 57 as planned/not created")
        if "NOT EXECUTED" not in row_57 and "cluster" not in row_57.lower():
            errors.append("service map row 57 must preserve honest cluster/cloud status")
    for row_number, filename in (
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
    if "reference **`58`**" not in map_text and "reference `58`" not in map_text:
        errors.append("service map does not point the next numbered move at reference 58")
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
    errors.extend(validate_files_and_hygiene())
    errors.extend(validate_decision_and_manifests())
    errors.extend(validate_map())
    if errors:
        return fail(errors)
    print(
        "REFERENCE 57 VALIDATION PASSED: "
        f"{section_count}/{len(EXPECTED_FILES)} exact full-file sections, "
        f"{diagram_count} numbered Mermaid diagrams, ADR-0022 ECS-primary/OpenShift-optional-isolated decision, "
        "17-resource offline kustomize render and isolation/security/RBAC/NetworkPolicy/quota/Route/HPA/PDB checks, "
        "probe/cloud guards, no cache/state residue, turn record at end, map row 57/rows 56/55/54/53/52/51/51A preserved and pointer 58."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
````

### File 18 — `05_INFRASTRUCTURE/openshift-lab/tests/test_openshift_lab.py` — NEW (file 18 of 18 for reference 57)

8 offline tests: deterministic kustomize render/policy, no Secret/cluster RBAC, generated ConfigMap refs, security/quotas/route/HPA/PDB, unsafe mutations rejected, ADR boundary, loopback probe, YAML/no shared markers.

````python
#!/usr/bin/env python3
"""Offline tests for reference 57 OpenShift isolated lab manifests/probe/ADR.

No OpenShift/ROSA/Kubernetes cluster, Docker daemon, `oc`, kubeconfig or cloud
API is used. Kustomize rendering is real offline `kubectl kustomize`; probe smoke
uses a temporary 127.0.0.1 loopback server.
"""

from __future__ import annotations

import copy
import importlib.util
import json
import sys
import unittest
from pathlib import Path

import yaml

LAB_ROOT = Path(__file__).resolve().parents[1]
WORKSPACE_ROOT = LAB_ROOT.parents[1]
SCRIPTS = LAB_ROOT / "scripts"
if str(SCRIPTS) not in sys.path:
    sys.path.insert(0, str(SCRIPTS))

from validate_lab import NAMESPACE, load_documents, probe_smoke, render_lab, validate_documents

ADR_PATH = WORKSPACE_ROOT / "02_ARCHITECTURE" / "adr" / "ADR-0022-openshift-optional-runtime-decision.md"


class OpenShiftLabManifestTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.raw_docs, cls.rendered_text = render_lab()
        cls.docs = cls.raw_docs
        cls.report = validate_documents(cls.docs, cls.rendered_text)

    def test_render_is_real_kustomize_deterministic_and_policy_valid(self) -> None:
        second_docs, second_text = render_lab()
        self.assertEqual(self.rendered_text, second_text)
        self.assertEqual(len(self.docs), 17)
        self.assertTrue(self.report["passed"], self.report["errors"])
        self.assertEqual(self.report["resource_count"], 17)
        self.assertEqual(self.report["namespace"], NAMESPACE)
        self.assertEqual(self.report["cloud_actions"], "NOT EXECUTED")
        self.assertEqual(self.report["cluster_actions"], "NOT EXECUTED")
        self.assertGreater(self.report["checks_passed"], 60)

    def test_no_secret_or_cluster_scoped_rbac_resources(self) -> None:
        kinds = [doc["kind"] for doc in self.docs]
        for forbidden in ("Secret", "ClusterRole", "ClusterRoleBinding", "CustomResourceDefinition"):
            self.assertNotIn(forbidden, kinds)
        names = {doc["metadata"]["name"] for doc in self.docs}
        self.assertIn(NAMESPACE, names)
        self.assertEqual(kinds.count("ServiceAccount"), 2)
        self.assertEqual(kinds.count("NetworkPolicy"), 3)
        self.assertEqual(kinds.count("ConfigMap"), 2)
        self.assertNotIn("ecom-openshift-lab-runtime", names)

    def test_generated_configmaps_replace_references_and_contain_synthetic_config(self) -> None:
        deployment = next(doc for doc in self.docs if doc["kind"] == "Deployment")
        container = deployment["spec"]["template"]["spec"]["containers"][0]
        config_refs = [
            item["configMapRef"]["name"]
            for item in container["envFrom"]
            if "configMapRef" in item
        ]
        self.assertEqual(len(config_refs), 1)
        self.assertTrue(config_refs[0].startswith("catalog-lab-config-"))
        volume_map = deployment["spec"]["template"]["spec"]["volumes"][0]["configMap"]["name"]
        self.assertTrue(volume_map.startswith("catalog-lab-probe-"))
        probe_map = next(doc for doc in self.docs if doc["metadata"]["name"] == volume_map)
        script = probe_map["data"]["probe_server.py"]
        self.assertIn("class ProbeHandler", script)
        self.assertIn("/health/ready", script)
        config_map = next(doc for doc in self.docs if doc["metadata"]["name"] == config_refs[0])
        self.assertEqual(config_map["data"]["DATA_CLASS"], "synthetic")
        self.assertEqual(config_map["data"]["LAB_BOUNDARY"], "isolated-openshift-namespace")

    def test_security_isolation_and_resource_governance_are_enforced(self) -> None:
        deployment = next(doc for doc in self.docs if doc["kind"] == "Deployment")
        pod_spec = deployment["spec"]["template"]["spec"]
        container = pod_spec["containers"][0]
        self.assertFalse(pod_spec["automountServiceAccountToken"])
        self.assertTrue(pod_spec["securityContext"]["runAsNonRoot"])
        self.assertTrue(container["securityContext"]["readOnlyRootFilesystem"])
        self.assertFalse(container["securityContext"]["allowPrivilegeEscalation"])
        self.assertEqual(container["securityContext"]["capabilities"]["drop"], ["ALL"])
        self.assertIn("@sha256:", container["image"])
        self.assertNotIn(":latest", container["image"])
        self.assertEqual(container["resources"]["limits"]["cpu"], "250m")
        service = next(doc for doc in self.docs if doc["kind"] == "Service")
        self.assertEqual(service["spec"]["type"], "ClusterIP")
        route = next(doc for doc in self.docs if doc["kind"] == "Route")
        self.assertEqual(route["spec"]["tls"]["termination"], "edge")
        self.assertEqual(route["spec"]["tls"]["insecureEdgeTerminationPolicy"], "Redirect")
        self.assertNotIn("host", route["spec"])
        namespace = next(doc for doc in self.docs if doc["kind"] == "Namespace")
        self.assertEqual(namespace["metadata"]["labels"]["pod-security.kubernetes.io/enforce"], "restricted")

    def test_validator_rejects_unsafe_mutations(self) -> None:
        mutations = []

        def mutate(mutator):
            docs = copy.deepcopy(self.docs)
            mutator(docs)
            return validate_documents(docs, self.rendered_text)

        mutations.append(
            (
                "mutable image tag",
                mutate(lambda docs: next(d for d in docs if d["kind"] == "Deployment")["spec"]["template"]["spec"]["containers"][0].__setitem__("image", "python:latest")),
            )
        )
        mutations.append(
            (
                "LoadBalancer service",
                mutate(lambda docs: next(d for d in docs if d["kind"] == "Service")["spec"].__setitem__("type", "LoadBalancer")),
            )
        )
        mutations.append(
            (
                "committed Secret",
                mutate(lambda docs: docs.append({"apiVersion": "v1", "kind": "Secret", "metadata": {"name": "bad", "namespace": NAMESPACE}})),
            )
        )
        mutations.append(
            (
                "ClusterRole",
                mutate(lambda docs: docs.append({"apiVersion": "rbac.authorization.k8s.io/v1", "kind": "ClusterRole", "metadata": {"name": "bad"}, "rules": []})),
            )
        )
        mutations.append(
            (
                "privileged container",
                mutate(lambda docs: next(d for d in docs if d["kind"] == "Deployment")["spec"]["template"]["spec"]["containers"][0]["securityContext"].__setitem__("privileged", True)),
            )
        )
        mutations.append(
            (
                "hostPath volume",
                mutate(lambda docs: next(d for d in docs if d["kind"] == "Deployment")["spec"]["template"]["spec"]["volumes"].append({"name": "host", "hostPath": {"path": "/"}})),
            )
        )
        mutations.append(
            (
                "mutable route no TLS",
                mutate(lambda docs: next(d for d in docs if d["kind"] == "Route")["spec"].pop("tls")),
            )
        )
        mutations.append(
            (
                "wildcard RBAC",
                mutate(lambda docs: next(d for d in docs if d["kind"] == "Role")["rules"].append({"apiGroups": ["*"], "resources": ["*"], "verbs": ["*"]})),
            )
        )
        for label, report in mutations:
            with self.subTest(mutation=label):
                self.assertFalse(report["passed"], label)
                self.assertTrue(report["errors"], label)

    def test_adr_keeps_ecs_fargate_primary_and_openshift_optional_isolated_only(self) -> None:
        self.assertTrue(ADR_PATH.is_file())
        adr = ADR_PATH.read_text(encoding="utf-8")
        for token in (
            "Status: **PROPOSED",
            "ECS Fargate remains the primary AWS runtime",
            "optional, isolated, comparison/teaching-lab only",
            "No resource, namespace, network, image registry/repository, service account, secret",
            "new ADR with explicit",
            "NOT EXECUTED",
            "zero cost is never claimed",
        ):
            self.assertIn(token, adr)
        normalized_adr = " ".join(adr.split())
        self.assertIn("does not approve OpenShift as a primary or additional production runtime", normalized_adr)

    def test_probe_server_loopback_health_info_404_and_405(self) -> None:
        report = probe_smoke()
        self.assertTrue(report["passed"], report["errors"])
        statuses = {(item["path"], item["method"]): item["status"] for item in report["checks"]}
        self.assertEqual(statuses[("/health/live", "GET")], 200)
        self.assertEqual(statuses[("/health/ready", "GET")], 200)
        self.assertEqual(statuses[("/api/info", "GET")], 200)
        self.assertEqual(statuses[("/missing", "GET")], 404)
        self.assertEqual(statuses[("/health/live", "POST")], 405)
        self.assertEqual(report["cloud_actions"], "NOT EXECUTED")

    def test_manifest_files_parse_as_yaml_and_no_shared_platform_markers(self) -> None:
        for path in sorted(LAB_ROOT.glob("*.yaml")):
            with self.subTest(path=path.name):
                docs = [doc for doc in yaml.safe_load_all(path.read_text(encoding="utf-8")) if doc is not None]
                self.assertTrue(docs)
                self.assertTrue(all(isinstance(doc, dict) for doc in docs))
        combined = self.rendered_text
        for marker in ("tf-aws-dev", "cdk-aws-cdk-lab", "ecom.internal", "env/aws-dev", "env/azure-dev", "env/gcp-dev"):
            self.assertNotIn(marker, combined)


if __name__ == "__main__":
    unittest.main()
````


## Local validation evidence

All commands below were executed locally/offline on 2026-12-19 on the workspace root unless marked NOT EXECUTED. Only offline `kubectl kustomize` rendering, Python/PyYAML validation, loopback probe subprocess smoke and local tests were used. No Kubernetes/OpenShift/ROSA cluster, Docker daemon, `oc`, kubeconfig context, `kubectl apply`, cloud credentials, external network or cloud API was used.

| Check | Actual local command | Actual local result | Cluster/cloud actions |
|---|---|---|---|
| Tools | `python3 --version`; `kubectl version --client` | Python `3.12.12`; `kubectl` client `v1.36.3`, built-in Kustomize `v5.8.1`; PyYAML available | None |
| Offline render | `kubectl kustomize 05_INFRASTRUCTURE/openshift-lab` | Exit 0; 17 resources; deterministic across two renders; rendered SHA-256 recorded by validator | **NOT EXECUTED** (no apply) |
| One-shot offline gate | `bash 05_INFRASTRUCTURE/openshift-lab/scripts/run-local-validation.sh` | Exit 0; all 8 stages passed (syntax/YAML, scan, 8 tests, kustomize/policy/probe validator, ADR/README boundary, deterministic render, secret scans, doc/map validator); temp files removed | **NOT EXECUTED** |
| Lab tests | `PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s 05_INFRASTRUCTURE/openshift-lab/tests -p 'test_*.py' -v` | `Ran 8 tests ... OK` | None (offline render + loopback only) |
| Renderer/validator/probe | `python3 05_INFRASTRUCTURE/openshift-lab/scripts/validate_lab.py --probe-smoke --output <temp>` | `passed: true`, `errors: []`, `resource_count: 17`, `checks_passed: 192`; probe loopback `/health/live` 200, `/health/ready` 200, `/api/info` 200, `/missing` 404, `POST /health/live` 405 all passed; `cloud_actions: NOT EXECUTED`, `cluster_actions: NOT EXECUTED` | **NOT EXECUTED** |
| Project scanner | `python3 05_INFRASTRUCTURE/openshift-lab/scripts/scan_project.py` | `OPENSHIFT LAB SCAN PASSED: scanned 17 text files; no secrets, committed Secret manifests, state/kubeconfig files, task markers, suppressions or wildcard RBAC found.` | None |
| Existing secret-scan gates | `python3 04_APPLICATION/ecommerce-platform/scripts/verify_secrets_scan.py --root 05_INFRASTRUCTURE/openshift-lab` and `--root 02_ARCHITECTURE/adr` | Both passed with canary self-test; no private keys/tokens/tfstate in scanned roots | None |
| Exact documentation validator | `python3 05_INFRASTRUCTURE/openshift-lab/scripts/verify_reference_57.py` | `REFERENCE 57 VALIDATION PASSED: 18/18 exact full-file sections, 10 numbered Mermaid diagrams, ADR-0022 ECS-primary/OpenShift-optional-isolated decision, 17-resource offline kustomize render and isolation/security/RBAC/NetworkPolicy/quota/Route/HPA/PDB checks, probe/cloud guards, no cache/state residue, turn record at end, map row 57/rows 56/55/54/53/52/51/51A preserved and pointer 58.` and `Service map table-width check: 0 errors.` | None |
| Mermaid render | `/opt/homebrew/bin/mmdc -i <temp-diagram>.mmd -o <temp>.svg` for each of 10 blocks in temporary directory | `10/10` diagrams rendered without parse errors; temp output removed | None |
| Residue check | `find`/`git status` checks for `__pycache__`, `.pyc`, temp rendered/evidence files, kubeconfig/Secret files | No cache/state/kubeconfig/Secret manifest residue in lab; no cluster resource created | None |

**Actual local evidence summary:** 17 rendered resources; validator 192 checks passed with 0 errors; probe loopback smoke 5/5 checks passed; 8 tests OK; scanner 17 text files clean; reference validator 18/18 exact sections + 10/10 Mermaid + map pointer 58 + table-width 0 errors. ADR-0022 decision boundary is preserved; honest local readiness for actual OpenShift cluster/apply remains **NOT EXECUTED**.

## Warnings, limitations and honest gap register

| # | Gap / warning | What is true now | Risk if ignored | Required action before any production/cluster claim |
|---:|---|---|---|---|
| 1 | No cluster/cloud apply or teardown executed | No OpenShift Local/CRC, ROSA, Kubernetes/kind/minikube cluster, Docker daemon, `oc`, kubeconfig, `kubectl apply`, Route/TLS, NetworkPolicy runtime, HPA, Secret creation, image pull or teardown/residual ran. | Fake OpenShift deployment evidence or surprise paid cluster cost. | Complete explicit approval → version/image/context check → out-of-band Secret → apply → verification → teardown/residual and record real output. |
| 2 | ADR-0022 is PROPOSED, ECS primary unchanged | ADR states ECS Fargate remains primary and OpenShift optional isolated comparison lab only; actual cluster apply requires human approval; additional/primary OpenShift requires new ADR. | Someone treating lab manifests as approval for second production runtime. | Human records approval/amend/reject; keep primary runtime decision unchanged unless new ADR approved. |
| 3 | Offline render is not cluster admission | `kubectl kustomize`/PyYAML validator proves policy structure and 17 resources only; no OpenShift API server/SCC/Route/CNI/quota admission. | Manifest accepted offline could fail or behave differently on cluster/version/CNI. | Verify OpenShift/Kubernetes version compatibility, SCC/Pod Security, Route/Ingress, NetworkPolicy CNI, metrics/HPA, quota/limits and image pull in approved cluster. |
| 4 | Probe is not the Java platform | Workload is synthetic Python probe; no eight Java services/checkout saga/Kafka/Keycloak/PostgreSQL/catalog API/ingress/WAF/observability. | Mistaking probe lab for full platform implementation/parity. | Keep scope label; separate approved migration/ADR/integration work before any full platform OpenShift claim. |
| 5 | Image digest supply-chain check | `python:3.12.12-slim@sha256:f3fa...` was pinned from Docker Hub metadata at authoring time; cluster may need Red Hat certified image/pull secret/architecture. | Image pull failure, policy rejection or stale/untrusted image. | Verify digest/tag/signatures/architecture and pull secret in approved cluster; replace via reviewed change and revalidate. |
| 6 | Route host/TLS policy cluster-dependent | Route omits custom host and relies on cluster default TLS policy/Ingress domain; edge TLS/redirect spec checked offline only. | TLS policy/cipher/hostname/certificate behavior differs; insecure redirect missing at runtime. | Verify Route admission, generated hostname, certificate/TLS policy, HTTP→HTTPS redirect and NetworkPolicy ingress during approved cluster apply. |
| 7 | NetworkPolicy specifics | Default deny + DNS-only egress to `openshift-dns`/`kube-system` + port 8080 ingress from `openshift-ingress`/same namespace checked offline; CNI enforcement not tested. | Over/under-blocking traffic, DNS failure or unintended cross-namespace access. | Run real allow/deny probes from allowed ingress and disallowed namespaces; adjust only via reviewed manifests. |
| 8 | RBAC/observer scope | Only namespaced read-only Role for `lab-observer`; no Secret access/wildcards/cluster roles; `kubectl auth can-i` not executed. | Unexpected permission escalation or missing observer access. | Run approved `oc auth can-i`/RBAC tests; keep no Secret/cluster-admin; verify workload SA token not needed. |
| 9 | Quota/HPA/PDB behavior | ResourceQuota/LimitRange/HPA v2/PDB specs checked offline; no metrics-server/HPA scaling/quota admission/PDB drain test. | HPA doesn't scale due missing metrics, quota rejects pod or PDB blocks drain. | Verify cluster metrics-server/HPA behavior within min1/max4 at bounded load; test quota/limit and disruption only in approved disposable cluster. |
| 10 | Runtime Secret hygiene | No Secret manifest committed; Deployment references out-of-band `ecom-openshift-lab-runtime` optional false; secret creation not executed. | Pod fail to start or secret accidentally committed/logged. | Create Secret out of band with synthetic values in approved namespace; scan Git/logs; delete Secret during teardown; never record values. |
| 11 | Teardown/residual/cost not executed | Namespace delete/disposable cluster destroy, residual inventory, registry/image/build/PVC/LoadBalancer/NodePort/Route/DNS/RBAC/quota/monitoring/cloud leftovers and billing lag are documented only. | Orphaned managed cluster/load balancers/disks/logs/registry images silently billing. | Execute typed-confirmation teardown, independent residual check and cost review; disclose billing lag; **zero cost never claimed**. |
| 12 | No feature parity/cross-cloud equivalence | OpenShift lab is isolated comparison; no parity with ECS/Terraform/Azure/GCP or production SLO claim. | Misleading architecture decisions. | Label all mappings candidate; verify real behavior per platform; keep honest non-equivalence documentation. |
| 13 | Compatibility evidence incomplete | Actual OpenShift Local/ROSA version, image pull, SCC, Route/CNI/HPA/PDB/quota evidence absent until approved apply. | Version/feature mismatch discovered late. | Record versions/compatibility/smoke/residual evidence in doc 57 only after real cluster run; update map truthfully. |
| 14 | Earlier references preserved | References `01`–`56` and optional `51A` untouched; only map tracker updated. | Scope creep/weakening applied platform. | Continue strict order at reference `58`; new numbered references and turn records. |

## Cloud/cluster-only procedure (documented only, NOT EXECUTED)

> **STOP — explicit human approval is required before any OpenShift/ROSA/Kubernetes cluster creation, `oc`/`kubectl apply`, runtime Secret creation, image pull, Route exposure, teardown or cloud billing.** This lab is optional and isolated; ECS Fargate remains primary runtime. Record cluster type/account/region or local OpenShift Local/CRC context, budget/expiry/time-box, namespace owner, image pull method, approved kubeconfig context, teardown/residual owner and stop/rollback triggers. Do not use production/shared clusters, cluster-admin, static credentials or committed Secret/kubeconfig files. **Every action in this section is NOT EXECUTED.**

### Cluster/cloud preconditions and approval gate (human-owned)

| Precondition | Required recorded value | Why it matters | Current status |
|---|---|---|---|
| Decision boundary | ECS Fargate remains primary; OpenShift optional isolated comparison lab only; no shared resources; new ADR for additional/primary runtime | Prevents lab from becoming unintended second production platform. | **NOT EXECUTED** (ADR PROPOSED) |
| Cluster/environment | Approved disposable cluster: local OpenShift Local/CRC or approved managed ROSA/Kubernetes; account/region or local context, version, approved kubeconfig context | Ensures right isolation/version and no production/shared cluster. | **NOT EXECUTED** |
| Budget/time-box | Approved budget/expiry/time-box (`expiry` label 2026-12-31 or approved change), named owner, teardown/residual owner | Controls hourly cloud/cluster cost and orphan risk. | **NOT EXECUTED** |
| Image/secret | Pinned image digest verified/available or approved replacement; runtime Secret created out of band with synthetic values; no committed Secret/kubeconfig | Ensures workload starts without leaking secrets. | **NOT EXECUTED** |
| Verification/teardown | Approved smoke/NetworkPolicy/RBAC/HPA/quota/Route-TLS checks; typed teardown confirmation; residual check/billing-lag process | Prevents exposure, broken policy or orphaned resources. | **NOT EXECUTED** |

### Documented cluster/cloud sequence (do not run without approval; NOT EXECUTED)

| Step | Cluster/cloud action | Expected real evidence if later approved | Status |
|---:|---|---|---|
| 1 | Record approval/preconditions and confirm ECS Fargate primary unchanged; verify cluster version/API compatibility and no existing `ecom-openshift-lab` resources. | Approval/version/context evidence without secrets/kubeconfig contents. | **NOT EXECUTED** |
| 2 | Create namespace/runtime Secret out of band with synthetic non-production values; never commit Secret manifest or values. | Secret exists in approved namespace only; Git/log scan clean. | **NOT EXECUTED** |
| 3 | Render kustomize, record rendered SHA-256, apply approved manifests using approved context (`oc apply -k` or compatible) without cluster-admin. | Real apply output/resource inventory/pod status. | **NOT EXECUTED** |
| 4 | Verify pods Ready/restricted SCC, probes, Service/Route TLS edge redirect, `/health/live`/`/health/ready`/`/api/info`/404/405 smoke, deny/allow NetworkPolicy, RBAC `can-i`, quotas/limits, HPA bounds under approved bounded load and PDB. | Real smoke/policy/HPA/RBAC/quota evidence and deviations; stop on error/budget threshold. | **NOT EXECUTED** |
| 5 | Teardown with typed confirmation: delete kustomize/namespace, remove out-of-band Secret, destroy disposable cluster if approved; run independent residual check for RBAC/quotas/routes/services/PVCs/images/builds/cluster/cloud leftovers and billing lag. | Real teardown/residual evidence naming owner/manual action/cost; **zero cost never claimed**. | **NOT EXECUTED** |
| 6 | Update doc 57/map row 57 only after real output exists; preserve earlier refs and keep no cluster/cloud claim without evidence. | Truthful updated evidence; no fake deployment/parity/cost claim. | **NOT EXECUTED** |

Local validation executes only offline kustomize render/validator/tests/probe smoke. The canonical next numbered local reference after this locally validated slice is `58` (HashiCorp ecosystem lab), while reference `57` actual OpenShift cluster apply/verify/teardown remains approval-gated behind the serial procedure above.

## Turn record / chat transcript

### Learner request / task (reference 57 continuation and future apply requirement)

```text
next deteailed reference and all the details ready for implementation and apply

Continue strict numbered order at reference 57 after reference 56: write the explicit runtime decision ADR first (ECS Fargate remains primary; OpenShift optional isolated comparison lab only; no shared resources; new ADR required for additional/primary runtime); implement the isolated OpenShift lab manifests/namespace/network/RBAC/registry/secrets/probes/autoscaling/NetworkPolicy/quotas/Route/PDB, offline kustomize renderer/validator, loopback probe, tests, scanner/runner and complete documentation; do not execute unapproved cluster/cloud actions; update the service reference map only after real local validation and prepare the serial cluster apply/verify/teardown/residual procedure for future execution.
```

### Assistant final response (preserved)

- Completed reference `57` locally/offline only: wrote explicit **ADR-0022** `02_ARCHITECTURE/adr/ADR-0022-openshift-optional-runtime-decision.md` keeping **ECS Fargate as primary runtime** per ADR-0001/ADR-0021 and making OpenShift an optional isolated comparison/teaching lab only; no resource/namespace/network/registry/secret/database/Kafka/IAM sharing with Terraform ECS/CDK/Azure/GCP; additional/primary OpenShift runtime requires a new human-approved ADR; cluster/cloud apply requires recorded approval, budget/expiry/time-box and teardown/residual owner; zero cost never claimed.
- Added `05_INFRASTRUCTURE/openshift-lab/` with kustomize root, isolated namespace `ecom-openshift-lab` labels/restricted Pod Security, ResourceQuota/LimitRange bounds, ServiceAccounts + namespaced read-only observer RBAC, default-deny/DNS-only/bounded ingress NetworkPolicies, pinned-digest synthetic probe Deployment with restricted non-root read-only security/probes/resources and out-of-band Secret reference, ClusterIP Service, OpenShift Route edge TLS redirect, HPA v2 min1/max4 CPU70%, PDB minAvailable1, stdlib `probe_server.py`, offline `kubectl kustomize` renderer/policy validator/probe smoke, scanner, runner, 8 tests, README and complete doc 57 with 18 exact full-file sections and 10 Mermaid diagrams.
- Executed locally/offline with Python `3.12.12`/PyYAML and `kubectl` client `v1.36.3` built-in Kustomize `v5.8.1`: real offline render of 17 resources deterministic; validator 192 checks passed with 0 errors; loopback probe smoke `/health/live`, `/health/ready`, `/api/info`, 404, 405 passed; 8 tests OK including unsafe mutation rejection; scanner clean (17 text files); secret-scan gates passed; reference validator 18/18 exact sections, 10/10 Mermaid rendered, map row `57`/pointer `58`, table widths 0 errors.
- **NOT EXECUTED:** every cluster/cloud action — no OpenShift Local/CRC, ROSA, Kubernetes/kind/minikube cluster, Docker daemon, `oc`, kubeconfig context, `kubectl apply`/`oc apply`, runtime Secret creation, image pull, Route/TLS/certificate, CNI NetworkPolicy runtime test, HPA/metrics/PDB/quota runtime test, cluster/cloud teardown or residual/cost check; no cloud resource/cost created; no APPROVED additional-runtime, feature-parity, cross-cloud-equivalence or zero-cost claim.
- Updated `SERVICE_REFERENCE_MAP.md` row `57`/tracker/queue/logs/evidence and canonical pointer to reference `58`, preserving rows `01`–`56` and `51A`. Future approved cluster apply follows doc 57 serial sequence (approval/time-box/version check → out-of-band Secret → kustomize/apply → verify probes/Route TLS/NetworkPolicy/RBAC/quota/HPA/PDB → typed teardown/residual/billing-lag evidence), updating doc 57/map only after real output exists.
