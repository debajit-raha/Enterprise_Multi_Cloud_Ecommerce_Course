#!/usr/bin/env python3
"""Offline reference-48 validation for per-service dashboards, alerts/SLOs, Prometheus scrape and ELK/Kibana configs.
Never calls AWS; does not start containers (the shell wrapper also runs the local stack verifier)."""
from pathlib import Path
import json
import re
import yaml

ROOT = Path(__file__).resolve().parents[1]
OBS = ROOT / "platform/observability"
SERVICES = ["catalog", "order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
REQUIRED_ALERTS = {
    "ServiceTargetDown", "HttpServerErrorRateHigh", "HttpLatencyP95High",
    "SloAvailabilityErrorBudgetBurnFast", "SloAvailabilityErrorBudgetBurnSlow", "SloLatencyP95Burn",
    "JvmHeapUsageHigh", "JvmGcPauseHigh", "HikariConnectionsPending", "HikariConnectionTimeouts",
    "OutboxLagHigh", "OutboxPendingHigh", "KafkaConsumerLagHigh", "KafkaDlqMessageDetected",
    "CheckoutSagaFailureDetected", "KeycloakAuthFailureRateHigh", "FlywayPendingMigrations",
    "DynamoDbThrottleDetected", "InvoiceQuarantineDetected", "InvoiceStorageFailureDetected",
    "AuditArchiveFailureDetected", "NotificationDeliveryFailureDetected",
    "FlinkCheckpointFailureDetected", "InventoryExpiryWorkerFailureDetected",
}

def main() -> None:
    # 1. Per-service dashboards + existing 5 dashboards JSON validity/no secrets/no PII.
    dash_files = sorted((OBS / "grafana/dashboards").glob("*.json"))
    assert len(dash_files) >= 13, f"expected 13+ dashboards, found {len(dash_files)}"
    all_titles = set()
    for f in dash_files:
        data = json.loads(f.read_text())
        assert data.get("title") and isinstance(data.get("panels"), list) and data["panels"], f
        all_titles.add(data["title"])
        text = f.read_text().lower()
        for banned in ["client_secret=", "bearer ", "password=", "akia", "refresh_token="]:
            assert banned not in text, f"secret-like content {banned!r} in {f}"
    for svc in SERVICES:
        f = OBS / f"grafana/dashboards/service-{svc}.json"
        assert f.is_file(), f"missing per-service dashboard {f}"
        data = json.loads(f.read_text())
        assert data.get("uid") == f"ecom-svc-{svc}"
        exprs = "\n".join(t.get("expr", "") for p in data["panels"] for t in p.get("targets", []))
        for required in [f'service="{svc}-service"', "http_server_requests_seconds_count",
                         "http_server_requests_seconds_bucket", "jvm_memory_used_bytes",
                         "jvm_gc_pause_seconds_sum", "ecommerce_auth_failures_total",
                         "kafka_consumergroup_lag"]:
            assert required in exprs, f"{svc} dashboard missing query {required}"
        if svc != "catalog":
            for required in ["hikaricp_connections_active", "hikaricp_connections_timeout_total",
                             "ecommerce_flyway_migrations_pending", "ecommerce_outbox_pending_events",
                             "ecommerce_outbox_lag_seconds"]:
                assert required in exprs, f"{svc} dashboard missing DB/outbox query {required}"
        else:
            assert "ecommerce_dynamodb_operation_latency_seconds_bucket" in exprs
            assert "ecommerce_dynamodb_throttles_total" in exprs
        # Service-specific required panels
        specific = {
            "order": "ecommerce_checkout_saga_total",
            "inventory": "inventory_reservation_expired_total",
            "payment": "uri=~\"/v1/payments.*\"",
            "invoice": "ecommerce_invoice_quarantine_total",
            "audit": "audit_archive_verified_total",
            "notification": "ecommerce_notification_delivery_failures_total",
            "analytics": "ecommerce_flink_checkpoint_failures_total",
            "catalog": "ecommerce_dynamodb_throttles_total",
        }[svc]
        assert specific in exprs, f"{svc} dashboard missing specific query {specific}"
    assert "Ecommerce — Order Service" in all_titles

    # 2. Prometheus config: all 8 scrape jobs + otel-collector.
    prom = yaml.safe_load((OBS / "prometheus/prometheus.yml").read_text())
    jobs = {j["job_name"]: j for j in prom["scrape_configs"]}
    for svc in SERVICES:
        job = jobs.get(f"{svc}-service")
        assert job and job.get("metrics_path") == "/actuator/prometheus", f"missing scrape job {svc}"
        assert job["static_configs"][0]["targets"], f"no target for {svc}"
    assert "otel-collector" in jobs and "prometheus" in jobs

    # 3. Alerts/SLOs parse and contain required rules.
    alerts_doc = yaml.safe_load((OBS / "prometheus/alerts.yml").read_text())
    rules = [r for g in alerts_doc["groups"] for r in g["rules"]]
    names = {r["alert"] for r in rules}
    missing = REQUIRED_ALERTS - names
    assert not missing, f"missing alerts: {sorted(missing)}"
    assert len(rules) >= 24
    for r in rules:
        assert r.get("expr") and r.get("for") is not None and r.get("labels", {}).get("severity"), r["alert"]
        assert "runbook" in r.get("annotations", {}), r["alert"]

    # 4. ELK: Logstash extraction/redaction + 8 saved searches/index pattern valid NDJSON.
    logstash = (OBS / "elk/logstash.conf").read_text()
    for token in ["Bearer [REDACTED]", "[REDACTED_JWT]", "[REDACTED_EMAIL]", "[REDACTED_CARD]",
                  "access_token", "X-Amz-Signature", "[service][name]", "[traceId]", "[correlationId]",
                  "remove_field", "[app][error][stack_trace]"]:
        assert token in logstash, f"logstash missing {token}"
    assert logstash.count("{") == logstash.count("}"), "logstash braces unbalanced"
    saved_lines = (OBS / "elk/kibana-saved-objects.ndjson").read_text().strip().splitlines()
    saved = [json.loads(line) for line in saved_lines]
    types = [s["_source"]["type"] for s in saved]
    assert types.count("index-pattern") == 1 and types.count("search") >= 8, types
    assert any("ecommerce-logs-*" in s["_source"]["attributes"].get("title", "") for s in saved if s["_source"]["type"] == "index-pattern")
    for s in saved:
        if s["_source"]["type"] == "search":
            meta = json.loads(s["_source"]["attributes"]["kibanaSavedObjectMeta"]["searchSourceJSON"])
            assert meta["query"]["language"] == "kuery", s["_id"]
            assert "traceId" in s["_source"]["attributes"]["columns"] or "correlationId" in s["_source"]["attributes"]["columns"], s["_id"]
    # 5. Docs/bundle honesty markers.
    doc = (ROOT / "docs/48-OBSERVABILITY_METRICS_VISUALIZATION_GRAFANA_PROMETHEUS_ELK_PER_SERVICE_DASHBOARD_FULL_REFERENCE.md").read_text()
    for required in ["per-service", "SLO", "burn", "Kibana", "traceId", "correlationId", "redaction",
                     "HikariCP", "Flyway", "outbox", "DynamoDB", "checkout saga", "429 not claimed as live",
                     "NOT EXECUTED against AWS", "Kibana saved searches", "Grafana"]:
        assert required.lower() in doc.lower(), f"doc missing {required}"
    mermaid = re.findall(r"^```mermaid\n(.*?)\n```", doc, re.M | re.S)
    assert len(mermaid) >= 6, len(mermaid)
    print(f"OK: reference 48 visualization assets validated: {len(dash_files)} dashboards, {len(rules)} alerts, "
          f"{len(jobs)} scrape jobs, {len(saved)} Kibana saved objects, logstash redaction/extraction, {len(mermaid)} Mermaid blocks")

if __name__ == "__main__":
    main()
