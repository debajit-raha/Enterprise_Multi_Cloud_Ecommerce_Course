#!/usr/bin/env python3
"""Offline reference-46 contract checks.

Verifies static Terraform runtime/ingress/observability safety properties and
runs a local stdlib HTTP 429 throttle-response harness. This never calls AWS.
The local 429 harness proves the response contract expected from the edge
(throttle -> 429 JSON error) without claiming a deployed AWS API/WAF test.
"""
from __future__ import annotations

import http.server
import json
import re
import threading
import urllib.error
import urllib.request
from pathlib import Path

TF = Path(__file__).resolve().parents[1]


def text(rel: str) -> str:
    return (TF / rel).read_text()


def require(pattern: str, rel: str, label: str) -> None:
    if not re.search(pattern, text(rel), re.S | re.M):
        raise SystemExit(f"FAIL: {label} not found in {rel} (pattern {pattern!r})")


def check_static() -> None:
    vars_tf = text("environments/aws-dev/variables.tf")
    for flag in [
        "enable_runtime",
        "enable_internal_alb",
        "enable_public_alb",
        "enable_edge_full_profile",
    ]:
        if not re.search(rf'variable "{flag}" \{{\s*type\s*=\s*bool\s*default\s*=\s*false', vars_tf):
            raise SystemExit(f"FAIL: {flag} must default to false (cost/approval guard)")

    require(r"required_version\s*=\s*\">=\s*1\.10\.0\"", "environments/aws-dev/versions.tf", "Terraform >=1.10")
    require(r'backend "s3"', "environments/aws-dev/backend.tf", "S3 remote backend")
    require(r"use_lockfile\s*=\s*true", "environments/aws-dev/backend.tf", "S3 native state lockfile")
    require(r"allowed_account_ids\s*=\s*\[var\.aws_account_id\]", "environments/aws-dev/providers.tf", "account guard")

    runtime = text("modules/ecs-runtime/main.tf")
    require(r"assign_public_ip\s*=\s*false", "modules/ecs-runtime/main.tf", "private ECS tasks (no public IP)")
    require(r"deployment_circuit_breaker\s*\{\s*enable\s*=\s*true\s*rollback\s*=\s*true", "modules/ecs-runtime/main.tf", "circuit breaker rollback")
    require(r'resource "aws_appautoscaling_policy" "cpu_target"', "modules/ecs-runtime/main.tf", "CPU target tracking")
    require(r'resource "aws_appautoscaling_policy" "alb_request_step"', "modules/ecs-runtime/main.tf", "ALB request step scaling")
    require(r"ECSServiceAverageCPUUtilization", "modules/ecs-runtime/main.tf", "ECS CPU predefined metric")
    require(r'resource "aws_service_discovery_service"', "modules/ecs-runtime/main.tf", "Cloud Map service discovery")
    require(r"secrets\s*=\s*local\.service_secrets", "modules/ecs-runtime/main.tf", "secret injection via ECS secrets")
    if "AKIA" in runtime or "aws_secret_access_key" in runtime:
        raise SystemExit("FAIL: static AWS credentials must not appear in runtime module")

    ingress = text("modules/ingress/main.tf")
    require(r"internal\s*=\s*true", "modules/ingress/main.tf", "internal ALB in private subnets")
    require(r"drop_invalid_header_fields\s*=\s*true", "modules/ingress/main.tf", "ALB drop invalid headers")
    require(r'status_code\s*=\s*"HTTP_301"', "modules/ingress/main.tf", "HTTP -> HTTPS redirect")
    require(r"ELBSecurityPolicy-TLS13-1-2-2021-06", "modules/ingress/variables.tf", "TLS 1.3/1.2 listener policy")
    require(r'dynamic "access_logs"', "modules/ingress/main.tf", "ALB access logs")
    require(r'resource "aws_s3_bucket_public_access_block" "alb_logs"', "modules/ingress/main.tf", "ALB log bucket public-access block")
    require(r"DenyInsecureTransport", "modules/ingress/main.tf", "ALB log bucket TLS-only policy")

    edge = text("modules/edge/main.tf")
    require(r'connection_type\s*=\s*"VPC_LINK"', "modules/edge/main.tf", "API Gateway VPC link v2 integration")
    require(r'authorizer_type\s*=\s*"JWT"', "modules/edge/main.tf", "HTTP API JWT authorizer")
    require(r'authorization_type\s*=\s*"JWT"', "modules/edge/main.tf", "JWT-protected API route")
    require(r'throttling_rate_limit\s*=\s*var\.api_throttle_rate_limit', "modules/edge/main.tf", "API stage rate throttle")
    require(r'throttling_burst_limit\s*=\s*var\.api_throttle_burst_limit', "modules/edge/main.tf", "API stage burst throttle")
    require(r"rate_based_statement\s*\{", "modules/edge/main.tf", "WAF rate-based rule")
    require(r"limit\s*=\s*var\.waf_rate_limit", "modules/edge/main.tf", "WAF rate limit variable")
    require(r"response_code\s*=\s*429", "modules/edge/main.tf", "WAF custom 429 response")
    require(r'"critical-route-rate-limit"', "modules/edge/main.tf", "critical route WAF rate rule")
    require(r"scope_down_statement\s*\{", "modules/edge/main.tf", "critical route WAF scope-down statement")
    require(r"limit\s*=\s*var\.critical_waf_rate_limit", "modules/edge/main.tf", "critical route tighter WAF limit")
    require(r'custom_response_body_key\s*=\s*"rate-limited-429"', "modules/edge/main.tf", "WAF 429 JSON body key")
    require(r"AWSManagedRulesCommonRuleSet", "modules/edge/main.tf", "WAF managed common rule set")
    require(r'viewer_protocol_policy\s*=\s*"redirect-to-https"', "modules/edge/main.tf", "CloudFront HTTPS-only viewers")
    require(r"origin_protocol_policy\s*=\s*\"https-only\"", "modules/edge/main.tf", "CloudFront HTTPS-only origin")
    require(r"cache_policy_id\s*=\s*\"4135ea2d-6df8-44a3-9df3-4b7843c18a6d\"", "modules/edge/main.tf", "CloudFront CachingDisabled policy")

    obs = text("modules/observability/main.tf")
    require(r'resource "aws_cloudwatch_dashboard" "runtime"', "modules/observability/main.tf", "CloudWatch dashboard")
    require(r'resource "aws_sns_topic" "alarms"', "modules/observability/main.tf", "SNS alarm topic")
    require(r"HTTPCode_Target_5XX_Count", "modules/observability/main.tf", "ALB 5xx alarm metric")
    require(r"UnHealthyHostCount", "modules/observability/main.tf", "unhealthy host alarm metric")
    require(r"ThrottledRequests", "modules/observability/main.tf", "DynamoDB throttle metric")
    require(r"CPUUtilization", "modules/observability/main.tf", "RDS/ECS CPU metric")
    require(r'resource "aws_cloudwatch_log_metric_filter" "service_errors"', "modules/observability/main.tf", "log error metric filter")

    print("OK: static reference-46 runtime/ingress/edge/observability safety checks passed")


class LocalThrottleHandler(http.server.BaseHTTPRequestHandler):
    """Tiny local fallback limiter: 2 tokens burst, refill 1 token/sec."""

    capacity = 2.0
    tokens = 2.0
    refill_per_second = 1.0
    lock = threading.Lock()
    last = None

    def do_GET(self):  # noqa: N802 - stdlib callback name
        import time

        now = time.monotonic()
        with self.lock:
            if self.last is None:
                self.last = now
            elapsed = now - self.last
            self.last = now
            type(self).tokens = min(type(self).capacity, type(self).tokens + elapsed * type(self).refill_per_second)
            if type(self).tokens >= 1.0:
                type(self).tokens -= 1.0
                allowed = True
            else:
                allowed = False

        if allowed:
            body = b'{"ok":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            body = b'{"error":"rate_limited","message":"Too many requests"}'
            self.send_response(429)
            self.send_header("Content-Type", "application/json")
            self.send_header("Retry-After", "1")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

    def log_message(self, fmt, *args):  # keep output clean
        return


def check_local_429_harness() -> None:
    # Reset class state for a deterministic burst: first request succeeds, later burst gets 429.
    LocalThrottleHandler.tokens = LocalThrottleHandler.capacity
    LocalThrottleHandler.last = None
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), LocalThrottleHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    url = f"http://127.0.0.1:{server.server_address[1]}/v1/products"
    statuses = []
    bodies = []
    try:
        for _ in range(8):
            try:
                with urllib.request.urlopen(url, timeout=2) as response:
                    statuses.append(response.status)
                    bodies.append(response.read().decode())
            except urllib.error.HTTPError as err:
                statuses.append(err.code)
                bodies.append(err.read().decode())
    finally:
        server.shutdown()
        server.server_close()
    if 200 not in statuses or 429 not in statuses:
        raise SystemExit(f"FAIL: local throttle harness expected both 200 and 429, got {statuses}")
    if not any(json.loads(body).get("error") == "rate_limited" for body in bodies):
        raise SystemExit("FAIL: local 429 body must contain error=rate_limited")
    print(f"OK: local edge throttle contract harness returned 200 then 429 JSON (statuses={statuses})")
    print("NOTE: this is an offline response-contract harness, not an AWS API Gateway/WAF live test")


if __name__ == "__main__":
    check_static()
    check_local_429_harness()
