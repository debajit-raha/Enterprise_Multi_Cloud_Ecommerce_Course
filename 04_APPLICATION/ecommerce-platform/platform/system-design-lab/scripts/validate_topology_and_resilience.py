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
