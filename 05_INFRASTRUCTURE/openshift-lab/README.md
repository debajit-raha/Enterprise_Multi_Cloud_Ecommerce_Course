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
