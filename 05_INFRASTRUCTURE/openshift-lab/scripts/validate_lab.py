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
