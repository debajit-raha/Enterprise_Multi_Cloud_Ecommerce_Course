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
