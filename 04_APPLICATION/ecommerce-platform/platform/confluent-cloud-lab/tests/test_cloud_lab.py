#!/usr/bin/env python3
"""Offline reference 62 tests: deterministic, no cloud/network/broker calls."""

from __future__ import annotations

import unittest
from pathlib import Path
from typing import Any

import sys

PACKAGE_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PACKAGE_ROOT / "src"))

from confluent_cloud_lab.approval import evaluate_approval, sample_complete_approval
from confluent_cloud_lab.audit import run_static_audit
from confluent_cloud_lab.contracts import (
    EXPECTED_ACLS,
    EXPECTED_SERVICE_ACCOUNTS,
    EXPECTED_SUBJECTS,
    EXPECTED_TEARDOWN_ORDER,
    EXPECTED_TOPICS,
    expected_acl_rows,
    load_config,
    validate_configs,
)
from confluent_cloud_lab.identity import (
    acl_allows,
    can_consume,
    can_produce,
    evaluate_identity,
    schema_allows,
)
from confluent_cloud_lab.network import evaluate_network, network_static_errors
from confluent_cloud_lab.planner import CONSOLE_NAVIGATION, build_plan, validate_plan
from confluent_cloud_lab.schema_gate import (
    InMemorySchemaRegistry,
    IncompatibleSchemaError,
    build_case_pair,
    check_backward_compatibility,
    evaluate_schema_gate,
)
from confluent_cloud_lab.scenarios import run_all_scenarios
from confluent_cloud_lab.secrets import scan_project
from confluent_cloud_lab.terraform_static import static_terraform_errors, teardown_order_errors


class Reference62CloudLabTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.config = load_config()
        cls.plan = build_plan(cls.config)
        cls.identity = evaluate_identity(cls.config)

    # Contracts and catalog
    def test_configs_valid(self) -> None:
        self.assertEqual(validate_configs(self.config), [])

    def test_topic_count_and_distribution(self) -> None:
        topics = self.config.topic_plan["topics"]
        self.assertEqual(len(topics), EXPECTED_TOPICS)
        self.assertEqual(sum(1 for topic in topics if topic["kind"] == "dlq"), 3)
        self.assertEqual(sum(1 for topic in topics if topic["kind"] == "event"), 8)

    def test_primary_topics_present(self) -> None:
        names = {topic["name"] for topic in self.config.topic_plan["topics"]}
        for primary in (
            "ecom.catalog.v1", "ecom.inventory.v1", "ecom.orders.v1",
            "ecom.payments.v1", "ecom.invoices.v1", "ecom.notifications.v1",
            "ecom.analytics.v1",
        ):
            self.assertIn(primary, names)

    def test_topics_match_reference_61_catalog(self) -> None:
        reference = {
            topic["name"]: topic
            for topic in self.config.reference_catalog["topics"]
        }
        for topic in self.config.topic_plan["topics"]:
            self.assertIn(topic["name"], reference)
            self.assertEqual(topic["partitions"], reference[topic["name"]]["partitions"])
            self.assertEqual(topic["retentionMs"], reference[topic["name"]]["retentionMs"])

    def test_all_topics_delete_cleanup_no_compaction(self) -> None:
        for topic in self.config.topic_plan["topics"]:
            self.assertEqual(topic["cloudConfig"]["cleanup.policy"], "delete")
            self.assertNotIn("compact", str(topic["cloudConfig"]).lower())

    def test_twenty_one_subjects_mapped(self) -> None:
        mapped = {
            subject
            for topic in self.config.topic_plan["topics"]
            for subject in topic.get("schemaSubjects", [])
        }
        contract = {
            entry["subject"] for entry in self.config.subjects_contract["subjects"]
        }
        self.assertEqual(len(contract), EXPECTED_SUBJECTS)
        self.assertEqual(mapped, contract)

    def test_no_min_insync_replicas_static_override(self) -> None:
        for topic in self.config.topic_plan["topics"]:
            self.assertNotIn("min.insync.replicas", topic["cloudConfig"])

    # Schema gate
    def test_schema_gate_all_subjects_registered(self) -> None:
        result = evaluate_schema_gate(self.config)
        self.assertEqual(result["subjectsRegistered"], 21)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["cloudActions"], "NOT EXECUTED")

    def test_schema_gate_three_compatible_five_breaking(self) -> None:
        result = evaluate_schema_gate(self.config)
        self.assertEqual(result["compatibleCount"], 3)
        self.assertEqual(result["breakingCount"], 5)

    def test_schema_gate_breaking_does_not_advance_version(self) -> None:
        result = evaluate_schema_gate(self.config)
        for case in result["cases"]:
            if case["expected"] == "BREAKING":
                self.assertTrue(case["rejected"])
                self.assertEqual(case["versionBefore"], case["versionAfter"])
            else:
                self.assertFalse(case["rejected"])
                self.assertEqual(case["versionAfter"], case["versionBefore"] + 1)

    def test_registry_rejects_incompatible_with_error(self) -> None:
        base = {
            "type": "object",
            "additionalProperties": True,
            "required": ["a"],
            "properties": {"a": {"type": "string"}},
        }
        candidate = {
            "type": "object",
            "additionalProperties": True,
            "required": ["a", "b"],
            "properties": {
                "a": {"type": "string"},
                "b": {"type": "string"},
            },
        }
        registry = InMemorySchemaRegistry("BACKWARD_TRANSITIVE")
        registry.register("sample-subject", base)
        with self.assertRaises(IncompatibleSchemaError):
            registry.register("sample-subject", candidate)
        self.assertEqual(registry.versions("sample-subject"), 1)

    def test_additive_optional_field_is_compatible(self) -> None:
        schema = {
            "type": "object",
            "properties": {"a": {"type": "string"}},
            "required": ["a"],
        }
        previous, candidate = build_case_pair(schema, "additive_optional_field")
        self.assertTrue(check_backward_compatibility(previous, candidate).compatible)

    def test_add_required_field_is_breaking(self) -> None:
        schema = {
            "type": "object",
            "properties": {"a": {"type": "string"}},
            "required": ["a"],
        }
        previous, candidate = build_case_pair(schema, "add_required_field")
        self.assertFalse(check_backward_compatibility(previous, candidate).compatible)

    def test_remove_required_field_remains_compatible(self) -> None:
        schema = {
            "type": "object",
            "additionalProperties": True,
            "properties": {"a": {"type": "string"}},
            "required": ["a"],
        }
        previous, candidate = build_case_pair(schema, "remove_required_field")
        self.assertTrue(check_backward_compatibility(previous, candidate).compatible)

    def test_forbid_additional_properties_is_breaking(self) -> None:
        schema = {
            "type": "object",
            "additionalProperties": True,
            "properties": {"a": {"type": "string"}},
            "required": ["a"],
        }
        previous, candidate = build_case_pair(schema, "forbid_additional_properties")
        self.assertFalse(check_backward_compatibility(previous, candidate).compatible)

    def test_remove_enum_value_is_breaking(self) -> None:
        schema = {
            "type": "object",
            "properties": {"a": {"type": "string"}},
            "required": ["a"],
        }
        previous, candidate = build_case_pair(schema, "remove_enum_value")
        self.assertFalse(check_backward_compatibility(previous, candidate).compatible)

    def test_change_const_is_breaking(self) -> None:
        schema = {
            "type": "object",
            "properties": {"producer": {"const": "order-service"}},
            "required": ["producer"],
        }
        previous, candidate = build_case_pair(schema, "change_const")
        self.assertFalse(check_backward_compatibility(previous, candidate).compatible)

    def test_narrow_type_is_breaking(self) -> None:
        schema = {
            "type": "object",
            "properties": {"aggregateId": {"type": "string", "minLength": 1}},
            "required": ["aggregateId"],
        }
        previous, candidate = build_case_pair(schema, "narrow_type_to_integer")
        self.assertFalse(check_backward_compatibility(previous, candidate).compatible)

    def test_widen_string_to_nullable_is_compatible(self) -> None:
        schema = {
            "type": "object",
            "properties": {"correlationId": {"type": "string", "minLength": 1}},
            "required": ["correlationId"],
        }
        previous, candidate = build_case_pair(schema, "widen_string_to_string_or_null")
        self.assertTrue(check_backward_compatibility(previous, candidate).compatible)

    # Identity and ACLs
    def test_identity_simulation_all_passed(self) -> None:
        self.assertEqual(self.identity["status"], "VERIFIED_LOCAL_IDENTITY")
        self.assertEqual(self.identity["errors"], [])
        self.assertEqual(self.identity["checksPassed"], self.identity["checksTotal"])

    def test_nine_service_accounts_sixty_three_acls(self) -> None:
        accounts = self.config.identity_plan["serviceAccounts"]
        self.assertEqual(len(accounts), EXPECTED_SERVICE_ACCOUNTS)
        self.assertEqual(len(self.config.identity_plan["acls"]), EXPECTED_ACLS)
        self.assertEqual(len(expected_acl_rows(accounts)), EXPECTED_ACLS)

    def test_producer_can_produce_owned_topic(self) -> None:
        acls = self.config.identity_plan["acls"]
        self.assertTrue(can_produce(acls, "catalog-service", "ecom.catalog.v1"))
        self.assertTrue(can_produce(acls, "audit-service", "ecom.audit.dlq.v1"))

    def test_cross_service_write_denied(self) -> None:
        acls = self.config.identity_plan["acls"]
        self.assertFalse(can_produce(acls, "catalog-service", "ecom.orders.v1"))
        self.assertFalse(can_produce(acls, "analytics-service", "ecom.audit.dlq.v1"))

    def test_consumer_grants_scoped(self) -> None:
        acls = self.config.identity_plan["acls"]
        self.assertTrue(
            can_consume(acls, "analytics-service", "ecom.orders.v1", "analytics-projection-cloud")
        )
        self.assertFalse(
            can_consume(acls, "notification-service", "ecom.orders.v1", "analytics-projection-cloud")
        )
        self.assertFalse(
            can_consume(acls, "analytics-service", "ecom.catalog.v1", "analytics-projection-cloud")
        )

    def test_wildcard_and_broad_acl_absent(self) -> None:
        acls = self.config.identity_plan["acls"]
        for row in acls:
            self.assertNotEqual(row["operation"], "ALL")
            self.assertNotEqual(row["resourceName"], "*")
            self.assertEqual(row["permission"], "ALLOW")

    def test_schema_access_scoped_to_topics(self) -> None:
        accounts = {a["key"]: a for a in self.config.identity_plan["serviceAccounts"]}
        catalog = accounts["catalog-service"]
        self.assertTrue(schema_allows(catalog, "ecom.catalog.v1-catalog.product.created.v1-value", "write"))
        self.assertFalse(schema_allows(catalog, "ecom.orders.v1-orders.order.placed.v1-value", "write"))
        self.assertFalse(schema_allows(catalog, "ecom.orders.v1-orders.order.placed.v1-value", "read"))

    def test_acls_have_no_api_keys(self) -> None:
        for account in self.config.identity_plan["serviceAccounts"]:
            self.assertFalse(account["apiKeysCreatedByTerraform"])

    def test_schema_registry_prefixed_group_only_analytics(self) -> None:
        for account in self.config.identity_plan["serviceAccounts"]:
            for group in account["consumerGroups"]:
                if group["patternType"] == "PREFIXED":
                    self.assertEqual(account["key"], "analytics-service")
                    self.assertEqual(group["resourceName"], "analytics-projection")

    # Approval gate
    def test_complete_approval_allowed_but_never_executed(self) -> None:
        decision = evaluate_approval(sample_complete_approval())
        self.assertTrue(decision.allowed)
        self.assertFalse(decision.executed)
        self.assertEqual(decision.cloud_actions, "NOT EXECUTED")

    def test_approval_missing_field_rejected(self) -> None:
        record: dict[str, Any] = sample_complete_approval()
        record.pop("teardownOwner")
        decision = evaluate_approval(record)
        self.assertFalse(decision.allowed)
        self.assertIn("teardownOwner", decision.missing)

    def test_approval_budget_and_timebox_positive(self) -> None:
        for field in ("budgetCap", "timeBoxHours"):
            record = sample_complete_approval()
            record[field] = 0
            self.assertFalse(evaluate_approval(record).allowed)

    def test_approval_requires_billing_lag_ack(self) -> None:
        record = sample_complete_approval()
        record["billingLagAcknowledged"] = False
        self.assertFalse(evaluate_approval(record).allowed)

    def test_approval_rejects_invalid_docs_date(self) -> None:
        record = sample_complete_approval()
        record["officialDocsVerifiedOn"] = "not-a-date"
        self.assertFalse(evaluate_approval(record).allowed)

    def test_approval_rejects_wildcard_replay(self) -> None:
        record = sample_complete_approval()
        record["operatorReplayDecision"] = "allow all *"
        self.assertFalse(evaluate_approval(record).allowed)

    # Private networking and connectors
    def test_private_network_default_disabled(self) -> None:
        decision = evaluate_network(None, self.config)
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.mode, "disabled")
        self.assertEqual(decision.resources, ())
        self.assertFalse(decision.executed)

    def test_privatelink_requires_verified_fields(self) -> None:
        decision = evaluate_network(
            {"privateNetworkMode": "privatelink", "cloudProvider": "AWS"}, self.config
        )
        self.assertFalse(decision.allowed)
        self.assertTrue(decision.missing)

    def test_aws_peering_complete_allowed_locally(self) -> None:
        decision = evaluate_network(
            {
                "privateNetworkMode": "peering",
                "cloudProvider": "AWS",
                "region": "sample-region",
                "tierVerified": True,
                "regionAvailabilityVerified": True,
                "dnsDecision": "approved private DNS design",
                "cidrOrCustomerNetworkReference": "10.250.0.0/16",
                "approvedBy": "sample-approver",
                "approvalReference": "sample-approval",
            },
            self.config,
        )
        self.assertTrue(decision.allowed)
        self.assertEqual(decision.resources, ("confluent_network", "confluent_peering"))
        self.assertIn("NOT EXECUTED", decision.cloud_actions)

    def test_non_aws_peering_rejected_by_template_limit(self) -> None:
        decision = evaluate_network(
            {
                "privateNetworkMode": "peering",
                "cloudProvider": "GCP",
                "region": "sample-region",
                "tierVerified": True,
                "regionAvailabilityVerified": True,
                "dnsDecision": "approved private DNS design",
                "cidrOrCustomerNetworkReference": "10.250.0.0/16",
                "approvedBy": "sample-approver",
                "approvalReference": "sample-approval",
            },
            self.config,
        )
        self.assertFalse(decision.allowed)

    def test_network_static_guardrails_clean(self) -> None:
        self.assertEqual(network_static_errors(self.config), [])

    def test_connectors_optional_disabled_by_default(self) -> None:
        self.assertTrue(self.config.contract["connectors"]["optional"])
        self.assertFalse(self.config.contract["connectors"]["enabledByDefault"])
        self.assertEqual(self.config.connector_plan["terraformResourcesIncluded"], [])

    # Terraform static and teardown
    def test_terraform_static_clean(self) -> None:
        self.assertEqual(static_terraform_errors(), [])

    def test_provider_pinned(self) -> None:
        for rel in (
            "terraform/bootstrap/versions.tf",
            "terraform/controlplane/versions.tf",
        ):
            text = (PACKAGE_ROOT / rel).read_text(encoding="utf-8")
            self.assertIn('source  = "confluentinc/confluent"', text)
            self.assertIn('version = "= 2.97.0"', text)

    def test_teardown_order_valid(self) -> None:
        self.assertEqual(teardown_order_errors(EXPECTED_TEARDOWN_ORDER), [])

    def test_teardown_inversion_rejected(self) -> None:
        inverted = list(EXPECTED_TEARDOWN_ORDER)
        inverted[1], inverted[2] = inverted[2], inverted[1]
        self.assertTrue(teardown_order_errors(inverted))

    def test_teardown_connectors_first_residual_last(self) -> None:
        self.assertEqual(EXPECTED_TEARDOWN_ORDER[0], "connectors-optional")
        self.assertEqual(EXPECTED_TEARDOWN_ORDER[-1], "residual-check")

    def test_plan_only_and_valid(self) -> None:
        self.assertEqual(validate_plan(self.config, self.plan), [])
        self.assertFalse(self.plan["executed"])
        self.assertEqual(self.plan["cloudActions"], "NOT EXECUTED")

    def test_console_navigation_ten_stages(self) -> None:
        self.assertEqual(len(CONSOLE_NAVIGATION), 10)
        self.assertEqual(self.plan["consoleNavigationPath"], CONSOLE_NAVIGATION)

    def test_plan_contains_no_secret_literals(self) -> None:
        text = str(self.plan)
        for forbidden in ("AKIA", "-----BEGIN", "hvs.", "lkc-"):
            self.assertNotIn(forbidden, text)

    def test_plan_teardown_matches_contract(self) -> None:
        ids = [entry["id"] for entry in self.plan["teardownPlan"]]
        self.assertEqual(ids, EXPECTED_TEARDOWN_ORDER)

    def test_plan_all_commands_not_executed(self) -> None:
        for section in (
            self.plan["terraform"]["commands"],
            self.plan["confluentCli"],
            self.plan["httpSchemaChecks"],
            self.plan["teardownPlan"],
        ):
            for entry in section:
                self.assertFalse(entry["executed"])
                self.assertEqual(entry["status"], "NOT EXECUTED")

    # Scanner, audit, scenarios, honesty
    def test_scanner_clean_and_scans_files(self) -> None:
        findings, scanned = scan_project([PACKAGE_ROOT])
        self.assertEqual(findings, [])
        self.assertGreater(scanned, 10)

    def test_scanner_detects_synthetic_secret(self) -> None:
        import tempfile

        with tempfile.TemporaryDirectory(prefix="ref62-test-scan-") as temp_dir:
            path = Path(temp_dir) / "sample.txt"
            fake_key = "AKIA" + "ABCDEFGHIJKLMNOP"
            path.write_text(f"aws_access_key_id = {fake_key}\n", encoding="utf-8")
            findings, _ = scan_project([Path(temp_dir)])
            self.assertTrue(any("AWS access key id" in item for item in findings))

    def test_all_scenarios_pass(self) -> None:
        result = run_all_scenarios(self.config)
        self.assertEqual(result["status"], "PASSED")
        self.assertGreaterEqual(result["scenarioCount"], 10)
        self.assertEqual(result["checksPassed"], result["checksTotal"])
        self.assertFalse(result["executed"])
        self.assertEqual(result["cloudActions"], "NOT EXECUTED")

    def test_static_audit_passes(self) -> None:
        audit = run_static_audit(self.config)
        self.assertEqual(audit["status"], "PASSED")
        self.assertEqual(audit["passedCount"], audit["checkCount"])
        self.assertFalse(audit["executed"])
        self.assertEqual(audit["cloudActions"], "NOT EXECUTED")

    def test_checklist_eighteen_items_cloud_not_executed(self) -> None:
        items = [
            item for area in self.config.checklist["areas"] for item in area["items"]
        ]
        self.assertEqual(len(items), 18)
        for item in items:
            self.assertTrue(item["cloudEvidence"].startswith("NOT EXECUTED"))

    def test_gap_register_honest(self) -> None:
        gaps = self.config.contract["recordedGaps"]
        self.assertGreaterEqual(len(gaps), 9)
        self.assertEqual(len({gap["id"] for gap in gaps}), len(gaps))
        for gap in gaps:
            self.assertTrue(gap["id"].startswith("GAP-"))
            self.assertTrue("NOT" in gap["status"] or "RECORDED" in gap["status"])

    def test_tier_rows_unverified(self) -> None:
        tiers = self.config.contract["tierVerification"]
        self.assertEqual(len(tiers), 4)
        for tier in tiers:
            self.assertFalse(tier["officialDocsVerified"])
            self.assertFalse(tier["regionAvailabilityVerified"])
            self.assertFalse(tier["pricingVerified"])
            self.assertEqual(tier["status"], "NOT EXECUTED")

    def test_no_price_quotes_or_claims(self) -> None:
        docs = self.config.contract["officialDocsVerification"]
        self.assertFalse(docs["priceQuotesStored"])
        self.assertFalse(docs["slaClaimed"])
        self.assertFalse(docs["featureParityClaimed"])
        self.assertFalse(docs["zoneAvailabilityClaimed"])


if __name__ == "__main__":
    unittest.main()
