"""Plan-only Terraform, Confluent CLI, HTTP and Console procedures.

Every command is a template for an approved operator run. Nothing in this module
executes a command, reads a credential or writes a plan/state file.
"""

from __future__ import annotations

from typing import Any

from .contracts import EXPECTED_TEARDOWN_ORDER, LabConfig

CONSOLE_NAVIGATION = [
    "Environments",
    "Cluster",
    "Topics",
    "Messages",
    "Schema",
    "Consumers",
    "ACLs",
    "Connectors",
    "Networking",
    "Billing",
]
REPLACE_TOKENS = (
    "REPLACE_WITH_APPROVED_ENVIRONMENT_ID",
    "REPLACE_WITH_APPROVED_CLUSTER_ID",
    "REPLACE_WITH_APPROVED_PLAN_PATH",
    "REPLACE_WITH_APPROVED_SCHEMA_SUBJECT",
    "REPLACE_WITH_APPROVED_NETWORK_ID",
)


def _command(step: str, command: str, note: str) -> dict[str, Any]:
    return {
        "step": step,
        "commandTemplate": command,
        "note": note,
        "executed": False,
        "status": "NOT EXECUTED",
    }


def build_plan(config: LabConfig) -> dict[str, Any]:
    terraform_commands = [
        _command(
            "bootstrap-init",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap init -input=false",
            "plan-only template; requires approved remote backend and provider download approval; NOT EXECUTED",
        ),
        _command(
            "bootstrap-validate",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap validate",
            "plan-only template after approved init; NOT EXECUTED",
        ),
        _command(
            "bootstrap-plan",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap plan -input=false -out=REPLACE_WITH_APPROVED_PLAN_PATH",
            "plan-only template with Vault-injected non-secret variables and provider env credentials; never commit plan; NOT EXECUTED",
        ),
        _command(
            "bootstrap-apply",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap apply REPLACE_WITH_APPROVED_PLAN_PATH",
            "requires written approval, injected credentials and teardown owner present; NOT EXECUTED",
        ),
        _command(
            "controlplane-init",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane init -input=false",
            "plan-only template after bootstrap outputs are supplied through approved runtime env; NOT EXECUTED",
        ),
        _command(
            "controlplane-plan",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane plan -input=false -out=REPLACE_WITH_APPROVED_PLAN_PATH",
            "reads repository topic/identity/schema contracts; provider credentials from env only; NOT EXECUTED",
        ),
        _command(
            "controlplane-apply",
            "terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane apply REPLACE_WITH_APPROVED_PLAN_PATH",
            "creates topics, subject configs, schemas, service accounts and ACL rows only after approval; NOT EXECUTED",
        ),
    ]

    cli_checks = [
        _command(
            "environment-list",
            "confluent environment list --format json",
            "redacted review after approved apply; NOT EXECUTED",
        ),
        _command(
            "cluster-list",
            "confluent kafka cluster list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --format json",
            "redacted review; NOT EXECUTED",
        ),
        _command(
            "topic-list",
            "confluent kafka topic list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID --format json",
            "expect 11 explicit lab topics; NOT EXECUTED",
        ),
        _command(
            "topic-config-review",
            "confluent kafka topic describe REPLACE_WITH_APPROVED_TOPIC --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID --format json",
            "review retention and cleanup policy for each catalog topic; NOT EXECUTED",
        ),
        _command(
            "subject-list",
            "confluent schema-registry subject list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID",
            "expect 21 subjects; NOT EXECUTED",
        ),
        _command(
            "subject-config-review",
            "confluent schema-registry subject describe REPLACE_WITH_APPROVED_SCHEMA_SUBJECT --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID",
            "confirm BACKWARD_TRANSITIVE compatibility; NOT EXECUTED",
        ),
        _command(
            "service-account-list",
            "confluent iam service-account list --format json",
            "expect 9 runtime service accounts and no Terraform-created API keys; NOT EXECUTED",
        ),
        _command(
            "acl-list",
            "confluent kafka acl list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --cluster REPLACE_WITH_APPROVED_CLUSTER_ID --format json",
            "expect 63 explicit ALLOW rows and no wildcard topics or replay identity; NOT EXECUTED",
        ),
        _command(
            "network-list",
            "confluent network list --environment REPLACE_WITH_APPROVED_ENVIRONMENT_ID --format json",
            "run only if private networking was approved; expect no resource when disabled; NOT EXECUTED",
        ),
    ]

    http_checks = [
        _command(
            "schema-subjects-http",
            'curl --fail --silent --show-error --user "$SCHEMA_REGISTRY_API_KEY:$SCHEMA_REGISTRY_API_SECRET" "$SCHEMA_REGISTRY_REST_ENDPOINT/subjects"',
            "credentials come only from Vault-injected process env; expect 21 subjects; NOT EXECUTED",
        ),
        _command(
            "schema-config-http",
            'curl --fail --silent --show-error --user "$SCHEMA_REGISTRY_API_KEY:$SCHEMA_REGISTRY_API_SECRET" "$SCHEMA_REGISTRY_REST_ENDPOINT/config"',
            "expect BACKWARD_TRANSITIVE compatibilityLevel; NOT EXECUTED",
        ),
        _command(
            "schema-breaking-probe",
            'curl --silent --show-error --output /dev/null --write-out "%{http_code}" --user "$SCHEMA_REGISTRY_API_KEY:$SCHEMA_REGISTRY_API_SECRET" -X POST -H "Content-Type: application/vnd.schemaregistry.v1+json" --data @APPROVED_BREAKING_TEST_BODY.json "$SCHEMA_REGISTRY_REST_ENDPOINT/subjects/REPLACE_WITH_APPROVED_SCHEMA_SUBJECT/versions"',
            "approved breaking probe expected HTTP 409; response and body reviewed then discarded; NOT EXECUTED",
        ),
    ]

    teardown_commands = []
    for step in config.teardown_plan.get("order", []):
        step_id = step["id"]
        if step_id == "connectors-optional":
            command = "confirm no confluent_connector resource exists; if separately approved, delete connector first (Console/CLI template, NOT EXECUTED)"
        elif step_id == "residual-check":
            command = "run approved inventory/usage review and remove temporary local evidence (NOT EXECUTED)"
        elif step_id == "network-dns-attachments":
            command = "confluent network list/describe and approved DNS/route review; delete any lab attachment/peering/network (NOT EXECUTED)"
        elif step_id == "kafka-topics":
            command = "terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane destroy -target=confluent_kafka_topic.catalog (approved destroy plan only, NOT EXECUTED)"
        elif step_id == "schema-subjects":
            command = "approved schema subject/schema destroy plan with soft-delete awareness; hard delete only with separate approval (NOT EXECUTED)"
        elif step_id == "kafka-acls":
            command = "terraform -chdir=platform/confluent-cloud-lab/terraform/controlplane destroy -target=confluent_kafka_acl.runtime (approved destroy plan only, NOT EXECUTED)"
        elif step_id == "service-accounts":
            command = "delete runtime service accounts after ACL removal; revoke out-of-band API keys and Vault leases (NOT EXECUTED)"
        elif step_id == "kafka-cluster":
            command = "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap destroy -target=confluent_kafka_cluster.primary (approved destroy plan only, NOT EXECUTED)"
        else:
            command = "terraform -chdir=platform/confluent-cloud-lab/terraform/bootstrap destroy -target=confluent_environment.lab (approved destroy plan only, NOT EXECUTED)"
        teardown_commands.append({
            "step": step["step"],
            "id": step_id,
            "commandTemplate": command,
            "operatorCheck": step["operatorCheck"],
            "executed": False,
            "status": "NOT EXECUTED",
        })

    return {
        "planVersion": 1,
        "reference": "62",
        "mode": "PLAN_ONLY",
        "executed": False,
        "cloudActions": "NOT EXECUTED",
        "provider": config.contract.get("provider"),
        "approvalGateRequiredFields": config.contract.get("approvalGate", {}).get("requiredFields", []),
        "secretInjection": {
            "source": "Vault reference 43 or approved secret manager injected into operator process environment only",
            "variablesExpectedAtApprovedRuntime": [
                "CONFLUENT_CLOUD_API_KEY",
                "CONFLUENT_CLOUD_API_SECRET",
                "KAFKA_ID",
                "KAFKA_REST_ENDPOINT",
                "KAFKA_API_KEY",
                "KAFKA_API_SECRET",
                "SCHEMA_REGISTRY_ID",
                "SCHEMA_REGISTRY_REST_ENDPOINT",
                "SCHEMA_REGISTRY_API_KEY",
                "SCHEMA_REGISTRY_API_SECRET",
            ],
            "valuesStoredInPlan": False,
        },
        "terraform": {
            "rootOrder": ["terraform/bootstrap", "terraform/controlplane"],
            "bootstrapOutputsNeededByControlplane": [
                "environment_id",
                "cluster_id",
                "cluster_rest_endpoint",
            ],
            "commands": terraform_commands,
        },
        "confluentCli": cli_checks,
        "httpSchemaChecks": http_checks,
        "consoleNavigationPath": CONSOLE_NAVIGATION,
        "consolePathText": " → ".join(CONSOLE_NAVIGATION),
        "teardownPlan": teardown_commands,
        "teardownOrder": EXPECTED_TEARDOWN_ORDER,
        "residualChecklist": config.teardown_plan.get("residualChecklist", []),
        "notes": [
            "All command entries are templates with executed=false; no shell command was run by this package.",
            "Terraform init/provider download/validate/plan/apply/destroy were NOT EXECUTED in local validation.",
            "Official tier/feature/region/pricing verification must be recorded separately before approval; no price quote is stored.",
            "Billing can lag teardown; zero cost is never claimed.",
        ],
    }


def validate_plan(config: LabConfig, plan: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    if plan.get("executed") is not False:
        errors.append("plan executed flag must be false")
    if plan.get("cloudActions") != "NOT EXECUTED":
        errors.append("plan cloudActions must be NOT EXECUTED")
    if plan.get("teardownOrder") != EXPECTED_TEARDOWN_ORDER:
        errors.append("plan teardown order mismatch")
    if plan.get("consoleNavigationPath") != CONSOLE_NAVIGATION:
        errors.append("console navigation path must have the 10 approved stages")
    if len(plan.get("approvalGateRequiredFields", [])) != 16:
        errors.append("plan must list 16 approval fields")
    if plan.get("secretInjection", {}).get("valuesStoredInPlan") is not False:
        errors.append("plan must not store credential values")
    command_sections = [
        plan.get("terraform", {}).get("commands", []),
        plan.get("confluentCli", []),
        plan.get("httpSchemaChecks", []),
        plan.get("teardownPlan", []),
    ]
    for section in command_sections:
        if not section:
            errors.append("plan command section is empty")
        for entry in section:
            if entry.get("executed") is not False or entry.get("status") != "NOT EXECUTED":
                errors.append(f"plan entry {entry.get('step', entry.get('id'))} must be NOT EXECUTED")
            command = str(entry.get("commandTemplate", ""))
            lowered = command.lower()
            if "destroy" in lowered and "controlplane" in lowered or "destroy -target=confluent_kafka_cluster" in lowered:
                if "NOT EXECUTED" not in command:
                    errors.append("destroy command template must disclose NOT EXECUTED")
    terraform_steps = [entry.get("step") for entry in plan.get("terraform", {}).get("commands", [])]
    if terraform_steps[:4] != ["bootstrap-init", "bootstrap-validate", "bootstrap-plan", "bootstrap-apply"]:
        errors.append("bootstrap Terraform plan sequence mismatch")
    if terraform_steps[4:] != ["controlplane-init", "controlplane-plan", "controlplane-apply"]:
        errors.append("controlplane Terraform plan sequence mismatch")
    teardown_steps = [entry.get("id") for entry in plan.get("teardownPlan", [])]
    if teardown_steps != EXPECTED_TEARDOWN_ORDER:
        errors.append("plan teardown command order mismatch")
    text = str(plan)
    for forbidden in ("AKIA", "-----BEGIN", "hvs.", "lkc-"):
        if forbidden in text:
            errors.append(f"plan contains forbidden credential-like literal: {forbidden}")
    if "REPLACE_WITH_APPROVED_ENVIRONMENT_ID" not in text:
        errors.append("plan must use explicit REPLACE_WITH_APPROVED_* tokens for identifiers")
    return errors
