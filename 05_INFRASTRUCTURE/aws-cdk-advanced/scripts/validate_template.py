#!/usr/bin/env python3
"""Static guardrails for the synthesized reference 51A advanced CDK lab.

This script does not contact AWS. It validates the six CloudFormation
templates produced by `cdk synth --output <temp dir>`: ownership isolation,
naming/tags, network paths, data/messaging/security settings, ECS/X-Ray,
edge/API Gateway, observability, IAM scope and teardown-safe configuration.
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

STACKS = {
    "EcomCdkAdv-aws-cdk-advanced-Network": 39,
    "EcomCdkAdv-aws-cdk-advanced-Ecr": 3,
    "EcomCdkAdv-aws-cdk-advanced-Data": 33,
    "EcomCdkAdv-aws-cdk-advanced-Compute": 32,
    "EcomCdkAdv-aws-cdk-advanced-Edge": 39,
    "EcomCdkAdv-aws-cdk-advanced-Observability": 23,
}
PREFIX = "cdk-adv-aws-cdk-advanced"
REQUIRED_TAGS = {
    "env": "aws-cdk-advanced",
    "owner": "course-platform",
    "purpose": "ecommerce-platform-aws-cdk-advanced-lab",
    "expiry": "2026-12-31",
    "iac-owner": "cdk",
    "data-class": "synthetic",
    "cost-center": "ecom-course",
    "track": "advanced-isolated",
}
ALLOWED_WILDCARD_ACTIONS = {
    "ecr:GetAuthorizationToken",
    "xray:PutTraceSegments",
    "xray:PutTelemetryRecords",
    "xray:GetSamplingRules",
    "xray:GetSamplingTargets",
}
ALLOWED_MANAGED_POLICIES = {
    "AmazonAPIGatewayPushToCloudWatchLogs",
    "AWSLambdaBasicExecutionRole",
}
FORBIDDEN_TYPES = {
    "AWS::CloudFront::Distribution",
    "AWS::CloudFormation::Stack",
    "AWS::ElastiCache::CacheCluster",
    "AWS::KMS::Key",
    "AWS::MSK::Cluster",
    "AWS::OpenSearchService::Domain",
    "AWS::RDS::DBInstance",
    "AWS::SecretsManager::Secret",
}
CORE_TAGGED_TYPES = {
    "AWS::DynamoDB::Table",
    "AWS::EC2::VPC",
    "AWS::ECR::Repository",
    "AWS::ECS::Cluster",
    "AWS::ECS::Service",
    "AWS::ECS::TaskDefinition",
    "AWS::ElasticLoadBalancingV2::LoadBalancer",
    "AWS::ElasticLoadBalancingV2::TargetGroup",
    "AWS::IAM::Role",
    "AWS::Logs::LogGroup",
    "AWS::S3::Bucket",
    "AWS::SNS::Topic",
    "AWS::SQS::Queue",
}
PSEUDO_PARAMETERS = {
    "AWS::AccountId",
    "AWS::Location",
    "AWS::NotificationARNs",
    "AWS::NoValue",
    "AWS::Partition",
    "AWS::Region",
    "AWS::StackId",
    "AWS::StackName",
    "AWS::URLSuffix",
}

errors: list[str] = []


def check(condition: bool, message: str) -> None:
    if not condition:
        errors.append(message)


def as_list(value) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def of_type(template: dict, resource_type: str) -> list[tuple[str, dict]]:
    return [
        (logical_id, resource)
        for logical_id, resource in template["Resources"].items()
        if resource["Type"] == resource_type
    ]


def props(resource: dict) -> dict:
    return resource.get("Properties", {})


def tags_of(resource: dict) -> dict[str, str]:
    return {
        tag.get("Key"): tag.get("Value")
        for tag in props(resource).get("Tags", [])
        if isinstance(tag, dict)
    }


def only_one(template: dict, resource_type: str, predicate=None) -> dict:
    matches = [
        resource
        for _, resource in of_type(template, resource_type)
        if predicate is None or predicate(resource)
    ]
    check(len(matches) == 1, f"expected exactly one {resource_type}, found {len(matches)}")
    return matches[0] if matches else {"Type": resource_type, "Properties": {}}


def check_references(node, template: dict, path: str = "$") -> None:
    if isinstance(node, dict):
        if "Ref" in node and len(node) == 1 and isinstance(node["Ref"], str):
            target = node["Ref"]
            check(
                target in template["Resources"]
                or target in template.get("Parameters", {})
                or target in PSEUDO_PARAMETERS,
                f"{path}: unresolved Ref {target}",
            )
        if "Fn::GetAtt" in node:
            value = node["Fn::GetAtt"]
            if isinstance(value, list) and value and isinstance(value[0], str):
                check(
                    value[0] in template["Resources"],
                    f"{path}: unresolved Fn::GetAtt resource {value[0]}",
                )
            else:
                errors.append(f"{path}: malformed Fn::GetAtt")
        for key, child in node.items():
            check_references(child, template, f"{path}.{key}")
    elif isinstance(node, list):
        for index, child in enumerate(node):
            check_references(child, template, f"{path}[{index}]")


def collect_iam_statements(templates: dict[str, dict]) -> list[tuple[str, dict]]:
    found: list[tuple[str, dict]] = []
    for stack, template in templates.items():
        for logical_id, resource in template["Resources"].items():
            if resource["Type"] == "AWS::IAM::Policy":
                for statement in props(resource).get("PolicyDocument", {}).get("Statement", []):
                    found.append((f"{stack}/{logical_id}", statement))
            if resource["Type"] == "AWS::IAM::Role":
                for policy in props(resource).get("Policies", []):
                    for statement in policy.get("PolicyDocument", {}).get("Statement", []):
                        found.append((f"{stack}/{logical_id}", statement))
    return found


def check_top_level(templates: dict[str, dict]) -> None:
    for stack, template in templates.items():
        check(
            set(template.keys()) <= {"Resources", "Outputs", "Parameters", "Rules"},
            f"{stack}: unexpected top-level keys {sorted(template.keys())}",
        )
        check(
            set(template.get("Parameters", {}).keys()) <= {"BootstrapVersion"},
            f"{stack}: unexpected parameters {sorted(template.get('Parameters', {}).keys())}",
        )
        check(
            set(template.get("Rules", {}).keys()) <= {"CheckBootstrapVersion"},
            f"{stack}: unexpected rules {sorted(template.get('Rules', {}).keys())}",
        )
        resource_types = {resource["Type"] for resource in template["Resources"].values()}
        check("AWS::CDK::Metadata" not in resource_types, f"{stack}: CDK metadata resource is forbidden")
        check(
            len(template["Resources"]) == STACKS[stack],
            f"{stack}: resource count {len(template['Resources'])} != expected {STACKS[stack]}",
        )
        check_references(template.get("Resources", {}), template, f"{stack}:Resources")
        check_references(template.get("Outputs", {}), template, f"{stack}:Outputs")


def check_ownership(templates: dict[str, dict]) -> None:
    for stack, template in templates.items():
        for logical_id, resource in template["Resources"].items():
            resource_type = resource["Type"]
            check(resource_type not in FORBIDDEN_TYPES, f"{stack}/{logical_id}: forbidden type {resource_type}")
            if resource_type == "AWS::Lambda::Function":
                check(stack.endswith("-Data"), f"{stack}/{logical_id}: Lambda only allowed for S3 custom-resource handlers")
                handler = str(props(resource).get("Handler", ""))
                check(handler == "index.handler", f"{stack}/{logical_id}: unexpected Lambda handler {handler}")
            if resource_type in CORE_TAGGED_TYPES and not logical_id.startswith(("CustomS3AutoDeleteObjects", "BucketNotifications")):
                tags = tags_of(resource)
                for key, value in REQUIRED_TAGS.items():
                    check(tags.get(key) == value, f"{stack}/{logical_id}: missing/wrong tag {key}={value!r}")
            if resource_type not in {"AWS::Lambda::Function", "Custom::S3AutoDeleteObjects", "Custom::S3BucketNotifications"}:
                text = json.dumps(resource)
                check("EcomCdkLab-" not in text, f"{stack}/{logical_id}: reference 51 stack name leaked")
                check("cdk-aws-cdk-lab" not in text, f"{stack}/{logical_id}: reference 51 prefix leaked")
                check("terraform" not in text.lower(), f"{stack}/{logical_id}: Terraform reference leaked")
                check("tf-" not in text.lower() or "utf-8" in text.lower(), f"{stack}/{logical_id}: tf- prefix leaked")
            for key in ("TableName", "RepositoryName", "TopicName", "QueueName", "RoleName", "LogGroupName"):
                value = props(resource).get(key)
                if isinstance(value, str):
                    if key == "LogGroupName":
                        check(PREFIX in value, f"{stack}/{logical_id}: {key} {value!r} must contain {PREFIX}")
                    else:
                        check(value.startswith(PREFIX), f"{stack}/{logical_id}: {key} {value!r} must start with {PREFIX}")
        for output_name, output in template.get("Outputs", {}).items():
            value = output.get("Export", {}).get("Name")
            if value is not None:
                check(
                    "EcomCdkAdv-aws-cdk-advanced-" in json.dumps(value),
                    f"{stack}: export {output_name} escapes the advanced lab",
                )


def check_iam(templates: dict[str, dict]) -> None:
    wildcard_actions: set[str] = set()
    for source, statement in collect_iam_statements(templates):
        actions = [str(action) for action in as_list(statement.get("Action"))]
        resources = as_list(statement.get("Resource"))
        check("*" not in actions, f"{source}: Action '*' is forbidden")
        for action in actions:
            check("*" not in action, f"{source}: wildcard action suffix forbidden: {action}")
        if "*" in resources:
            for action in actions:
                check(
                    action in ALLOWED_WILDCARD_ACTIONS,
                    f"{source}: Resource '*' not allowed for {action}",
                )
                wildcard_actions.add(action)
        for resource in resources:
            if isinstance(resource, str) and resource != "*" and "*" in resource:
                check(
                    resource.endswith("/*") or resource.endswith("/index/*"),
                    f"{source}: scoped wildcard resource expected, got {resource}",
                )
    check("ecr:GetAuthorizationToken" in wildcard_actions, "expected the unavoidable ECR auth-token wildcard")
    check("xray:PutTraceSegments" in wildcard_actions, "expected the X-Ray trace wildcard")

    for stack, template in templates.items():
        for logical_id, resource in template["Resources"].items():
            if resource["Type"] == "AWS::IAM::Role":
                for managed in props(resource).get("ManagedPolicyArns", []):
                    text = json.dumps(managed)
                    check(
                        any(policy in text for policy in ALLOWED_MANAGED_POLICIES),
                        f"{stack}/{logical_id}: unexpected managed policy {text}",
                    )


def check_network(template: dict) -> None:
    vpc = only_one(template, "AWS::EC2::VPC")
    check(props(vpc).get("CidrBlock") == "10.52.0.0/16", "VPC CIDR must be 10.52.0.0/16")
    check(props(vpc).get("EnableDnsHostnames") is True, "VPC DNS hostnames must be enabled")
    check(len(of_type(template, "AWS::EC2::Subnet")) == 4, "expected 4 subnets across 2 AZs")
    check(len(of_type(template, "AWS::EC2::NatGateway")) == 1, "expected exactly 1 NAT gateway")
    check(len(of_type(template, "AWS::EC2::InternetGateway")) == 1, "expected one internet gateway")
    endpoints = of_type(template, "AWS::EC2::VPCEndpoint")
    check(len(endpoints) == 6, "expected 6 VPC endpoints")
    gateway = [r for _, r in endpoints if props(r).get("VpcEndpointType") == "Gateway"]
    interface = [r for _, r in endpoints if props(r).get("VpcEndpointType") == "Interface"]
    check(len(gateway) == 2 and len(interface) == 4, "expected 2 gateway and 4 interface endpoints")
    gateway_text = json.dumps([props(r).get("ServiceName") for r in gateway])
    check("dynamodb" in gateway_text and "s3" in gateway_text, "DynamoDB and S3 gateway endpoints required")
    check(len(of_type(template, "AWS::EC2::FlowLog")) == 1, "expected one VPC flow log")
    check(len(of_type(template, "AWS::Logs::LogGroup")) == 1, "expected one flow-log group")

    groups = {props(r).get("GroupName"): r for _, r in of_type(template, "AWS::EC2::SecurityGroup")}
    alb = groups.get(f"{PREFIX}-alb-sg")
    service = groups.get(f"{PREFIX}-service-sg")
    check(alb is not None and service is not None, "expected ALB and service security groups")
    if alb and service:
        alb_ingress = props(alb).get("SecurityGroupIngress", [])
        check(len(alb_ingress) == 1, "ALB SG must have exactly one ingress rule")
        check(
            alb_ingress and alb_ingress[0].get("FromPort") == 80 and alb_ingress[0].get("CidrIp") == "0.0.0.0/0",
            "ALB SG must allow only HTTP 80 from 0.0.0.0/0",
        )
        alb_logical = next(lid for lid, r in of_type(template, "AWS::EC2::SecurityGroup") if props(r) is props(alb))
        service_logical = next(lid for lid, r in of_type(template, "AWS::EC2::SecurityGroup") if props(r) is props(service))
        standalone_egress = [
            props(r) for _, r in of_type(template, "AWS::EC2::SecurityGroupEgress")
            if props(r).get("GroupId", {}).get("Fn::GetAtt", [None])[0] == alb_logical
        ]
        check(
            len(standalone_egress) == 1 and standalone_egress[0].get("FromPort") == 8080,
            "ALB SG egress must be only a standalone rule to service port 8080",
        )
        service_ingress = list(props(service).get("SecurityGroupIngress", []))
        standalone_ingress = [
            props(r) for _, r in of_type(template, "AWS::EC2::SecurityGroupIngress")
            if props(r).get("GroupId", {}).get("Fn::GetAtt", [None])[0] == service_logical
        ]
        service_ingress.extend(standalone_ingress)
        check(len(service_ingress) == 2, "service SG must have exactly two ingress rules")
        check(
            all(rule.get("FromPort") == 8080 for rule in service_ingress),
            "service SG ingress must be only port 8080",
        )
        check(
            not any(rule.get("CidrIp") == "0.0.0.0/0" for rule in service_ingress),
            "service SG must never allow public ingress",
        )
        check(
            any(rule.get("CidrIp") == "10.52.0.0/16" for rule in service_ingress),
            "service SG must allow VPC-local NLB/API Gateway traffic",
        )
        service_egress = props(service).get("SecurityGroupEgress", [])
        check(any(rule.get("FromPort") == 443 and rule.get("CidrIp") == "0.0.0.0/0" for rule in service_egress), "service SG needs HTTPS egress via NAT/endpoints")
        check(all(rule.get("FromPort") in {443, 53} for rule in service_egress), "service SG egress must be only 443/53")


def check_data(template: dict) -> None:
    tables = {props(r).get("TableName"): r for _, r in of_type(template, "AWS::DynamoDB::Table")}
    check(len(tables) == 3, "expected 3 DynamoDB tables")
    products = tables.get(f"{PREFIX}-products")
    invoices = tables.get(f"{PREFIX}-invoices")
    audit = tables.get(f"{PREFIX}-audit")
    check(products is not None and invoices is not None and audit is not None, "missing DynamoDB table")
    if products and invoices and audit:
        check(props(products).get("BillingMode") == "PAY_PER_REQUEST", "products table must be on-demand")
        check(props(invoices).get("BillingMode") == "PAY_PER_REQUEST", "invoices table must be on-demand")
        check(props(audit).get("BillingMode", "PROVISIONED") == "PROVISIONED", "audit table must be provisioned")
        check(props(audit).get("ProvisionedThroughput", {}).get("ReadCapacityUnits") == 5, "audit table read capacity 5")
        check(len(props(products).get("GlobalSecondaryIndexes", [])) == 1, "products table GSI1")
        check(len(props(invoices).get("GlobalSecondaryIndexes", [])) == 2, "invoices table GSI1/GSI2")
        for table in (products, invoices, audit):
            check(props(table).get("PointInTimeRecoverySpecification", {}).get("PointInTimeRecoveryEnabled") is True, "PITR required")
            check(props(table).get("StreamSpecification", {}).get("StreamViewType") is not None, "streams required")
            check(props(table).get("SSESpecification", {}).get("SSEEnabled") is True, "table encryption required")
            check(len(props(table).get("KeySchema", [])) == 2, "composite key required")
    check(len(of_type(template, "AWS::ApplicationAutoScaling::ScalableTarget")) == 2, "audit table autoscaling targets")
    check(len(of_type(template, "AWS::ApplicationAutoScaling::ScalingPolicy")) == 2, "audit table scaling policies")

    bucket = only_one(template, "AWS::S3::Bucket")
    pab = props(bucket).get("PublicAccessBlockConfiguration", {})
    check(all(pab.get(key) is True for key in ("BlockPublicAcls", "BlockPublicPolicy", "IgnorePublicAcls", "RestrictPublicBuckets")), "S3 block public access must be complete")
    check(props(bucket).get("AccessControl") is None, "S3 must not use ACL access control")
    check(props(bucket).get("BucketEncryption", {}).get("ServerSideEncryptionConfiguration", [{}])[0].get("ServerSideEncryptionByDefault", {}).get("SSEAlgorithm") == "AES256", "S3 SSE-S3 encryption required")
    check(props(bucket).get("VersioningConfiguration", {}).get("Status") == "Enabled", "S3 versioning required")
    check(len(props(bucket).get("LifecycleConfiguration", {}).get("Rules", [])) >= 3, "S3 lifecycle rules required")
    check(len(props(bucket).get("CorsConfiguration", {}).get("CorsRules", [])) == 1, "S3 CORS required")
    check(len(of_type(template, "Custom::S3BucketNotifications")) == 1, "S3 event notification required")
    check(len(of_type(template, "Custom::S3AutoDeleteObjects")) == 1, "S3 auto-delete teardown helper required")
    bucket_policy = of_type(template, "AWS::S3::BucketPolicy")
    check(len(bucket_policy) == 1, "S3 enforceSSL bucket policy required")
    if bucket_policy:
        check("aws:SecureTransport" in json.dumps(props(bucket_policy[0][1])), "S3 bucket policy must enforce TLS")
    notifications = of_type(template, "Custom::S3BucketNotifications")
    if notifications:
        queue_configs = props(notifications[0][1]).get("NotificationConfiguration", {}).get("QueueConfigurations", [])
        check(len(queue_configs) == 1 and queue_configs[0].get("Filter", {}).get("Key", {}).get("FilterRules", [{}])[0].get("Value") == "invoices/", "S3 notification must filter invoices/ prefix")

    queues = {props(r).get("QueueName"): r for _, r in of_type(template, "AWS::SQS::Queue")}
    check(len(queues) == 6, "expected 6 SQS queues")
    for suffix in ("invoice-events", "product-events", "product-failure"):
        main = queues.get(f"{PREFIX}-{suffix}")
        dlq = queues.get(f"{PREFIX}-{suffix}-dlq")
        check(main is not None and dlq is not None, f"missing queue pair for {suffix}")
        if main:
            check(props(main).get("RedrivePolicy") is not None, f"{suffix} needs DLQ redrive")
            check(props(main).get("SqsManagedSseEnabled") is True, f"{suffix} needs SQS-managed encryption")
            check(props(main).get("ReceiveMessageWaitTimeSeconds") == 20, f"{suffix} needs long polling")
    for queue in queues.values():
        check(props(queue).get("SqsManagedSseEnabled") is True, "SQS managed encryption required")

    topics = {props(r).get("TopicName"): r for _, r in of_type(template, "AWS::SNS::Topic")}
    check(len(topics) == 2, "expected 2 SNS topics")
    for suffix in ("product-events", "product-failure"):
        topic = topics.get(f"{PREFIX}-{suffix}")
        check(topic is not None, f"missing SNS topic {suffix}")
        if topic:
            check("alias/aws/sns" in json.dumps(props(topic).get("KmsMasterKeyId")), "SNS topic must use AWS-managed key")
    subs = of_type(template, "AWS::SNS::Subscription")
    check(len(subs) == 2, "expected 2 SNS-to-SQS subscriptions")
    for _, subscription in subs:
        check(props(subscription).get("FilterPolicy") is not None, "SNS subscription filter policy required")
        check(props(subscription).get("RedrivePolicy") is not None, "SNS subscription DLQ required")
        check(props(subscription).get("RawMessageDelivery") is True, "SNS raw message delivery required")
    check(len(of_type(template, "AWS::SQS::QueuePolicy")) == 5, "expected 5 SQS queue policies")


def check_ecr(template: dict) -> None:
    repos = of_type(template, "AWS::ECR::Repository")
    check(len(repos) == 3, "expected 3 ECR repositories")
    for _, repo in repos:
        check(str(props(repo).get("RepositoryName", "")).startswith(PREFIX), "repo name prefix")
        check(props(repo).get("ImageTagMutability") == "IMMUTABLE", "ECR tags must be immutable")
        check(props(repo).get("ImageScanningConfiguration", {}).get("ScanOnPush") is True, "ECR scan on push required")
        check(props(repo).get("EmptyOnDelete") is True, "ECR emptyOnDelete required for teardown")
        policy = props(repo).get("LifecyclePolicy", {}).get("LifecyclePolicyText")
        check(policy is not None, "ECR lifecycle policy required")
        if isinstance(policy, str):
            rules = json.loads(policy).get("rules", [])
        else:
            rules = (policy or {}).get("rules", [])
        check(len(rules) == 2, "ECR lifecycle policy must have 2 rules")


def check_compute(template: dict) -> None:
    check(len(of_type(template, "AWS::ECS::Cluster")) == 1, "expected 1 ECS cluster")
    check(len(of_type(template, "AWS::ECS::TaskDefinition")) == 3, "expected 3 task definitions")
    check(len(of_type(template, "AWS::ECS::Service")) == 3, "expected 3 ECS services")
    task_defs = of_type(template, "AWS::ECS::TaskDefinition")
    for _, task in task_defs:
        containers = props(task).get("ContainerDefinitions", [])
        check(len(containers) == 2, "each task must have app + X-Ray sidecar")
        app = next((c for c in containers if c.get("Name") != "xray-daemon"), None)
        xray = next((c for c in containers if c.get("Name") == "xray-daemon"), None)
        check(app is not None and xray is not None, "missing app or X-Ray container")
        if app:
            env = {entry.get("Name"): entry.get("Value") for entry in app.get("Environment", [])}
            check(env.get("ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED") == "false", "event relay must be disabled")
            check(env.get("AWS_XRAY_DAEMON_ADDRESS") == "127.0.0.1:2000", "X-Ray daemon address required")
            check(app.get("User") == "10001", "container must run as non-root uid 10001")
            check(any(pm.get("ContainerPort") == 8080 for pm in app.get("PortMappings", [])), "container port 8080 required")
            check(not any("SECRET" in str(k) and str(v).strip() for k, v in env.items() if "SECRET_KEY" in str(k)), "secret env values must stay blank")
        if xray:
            check("xray/aws-xray-daemon" in json.dumps(xray.get("Image")), "X-Ray daemon sidecar image required")
    for _, service in of_type(template, "AWS::ECS::Service"):
        check(props(service).get("DesiredCount") == 1, "default desired count must be 1")
        deployment = props(service).get("DeploymentConfiguration", {})
        check(deployment.get("MinimumHealthyPercent") == 0 and deployment.get("MaximumPercent") == 100, "deployment percentages")
        check(deployment.get("DeploymentCircuitBreaker", {}).get("Rollback") is True, "circuit breaker rollback required")
        awsvpc = props(service).get("NetworkConfiguration", {}).get("AwsvpcConfiguration", {})
        check(awsvpc.get("AssignPublicIp") == "DISABLED", "tasks must not get public IPs")
    check(len(of_type(template, "AWS::ApplicationAutoScaling::ScalableTarget")) == 3, "expected 3 service scalable targets")
    check(len(of_type(template, "AWS::ApplicationAutoScaling::ScalingPolicy")) == 6, "expected 6 service scaling policies")
    check(len(of_type(template, "AWS::IAM::Role")) == 6, "expected 3 execution + 3 task roles")
    check(len(of_type(template, "AWS::IAM::Policy")) == 6, "expected 6 inline role policies")
    check(len(of_type(template, "AWS::Logs::LogGroup")) == 3, "expected 3 service log groups")


def check_edge(template: dict) -> None:
    load_balancers = of_type(template, "AWS::ElasticLoadBalancingV2::LoadBalancer")
    check(len(load_balancers) == 2, "expected ALB + NLB")
    alb = only_one(template, "AWS::ElasticLoadBalancingV2::LoadBalancer", lambda r: props(r).get("Type") == "application")
    nlb = only_one(template, "AWS::ElasticLoadBalancingV2::LoadBalancer", lambda r: props(r).get("Type") == "network")
    check(props(alb).get("Scheme") == "internet-facing", "ALB must be internet-facing")
    check(props(nlb).get("Scheme") == "internal", "NLB must be internal")
    check(props(alb).get("Name") == f"{PREFIX}-alb", "ALB name must carry the full lab prefix")
    check(props(nlb).get("Name") == f"{PREFIX}-nlb", "NLB name must carry the full lab prefix")
    target_groups = of_type(template, "AWS::ElasticLoadBalancingV2::TargetGroup")
    check(len(target_groups) == 6, "expected 3 NLB + 3 ALB target groups")
    for _, target_group in target_groups:
        check(props(target_group).get("HealthCheckPath") == "/health/ready", "target health check path")
        check(props(target_group).get("TargetType") == "ip", "target type IP")
    check(len(of_type(template, "AWS::ElasticLoadBalancingV2::Listener")) == 4, "expected 4 listeners")
    check(len(of_type(template, "AWS::ElasticLoadBalancingV2::ListenerRule")) == 2, "expected 2 ALB path rules")

    api = only_one(template, "AWS::ApiGateway::RestApi")
    check(props(api).get("Name") == f"{PREFIX}-api", "API name")
    vpc_link = only_one(template, "AWS::ApiGateway::VpcLink")
    check(props(vpc_link).get("Name") == f"{PREFIX}-vpclink", "VPC Link name must carry the full lab prefix")
    check(len(of_type(template, "AWS::ApiGateway::VpcLink")) == 1, "expected one VPC Link")
    check(len(of_type(template, "AWS::ApiGateway::RequestValidator")) == 1, "expected request validator")
    check(len(of_type(template, "AWS::ApiGateway::Model")) == 2, "expected 2 request models")
    usage_plan = only_one(template, "AWS::ApiGateway::UsagePlan")
    check(props(usage_plan).get("UsagePlanName") == f"{PREFIX}-usage-plan", "usage plan name must carry the full lab prefix")
    check(props(usage_plan).get("Throttle", {}).get("RateLimit") == 25, "usage plan rate limit must be 25")
    check(props(usage_plan).get("Throttle", {}).get("BurstLimit") == 50, "usage plan burst limit must be 50")
    check(props(usage_plan).get("Quota", {}).get("Limit") == 1000 and props(usage_plan).get("Quota", {}).get("Period") == "DAY", "usage plan daily quota must be 1000/day")
    api_key = only_one(template, "AWS::ApiGateway::ApiKey")
    check(props(api_key).get("Name") == f"{PREFIX}-api-key", "API key name must carry the full lab prefix")
    check(len(of_type(template, "AWS::ApiGateway::UsagePlanKey")) == 1, "expected usage plan key")
    check(len(of_type(template, "AWS::ApiGateway::Account")) == 1, "API Gateway CloudWatch account role required")
    check(len(of_type(template, "AWS::ApiGateway::Stage")) == 1, "expected one stage")
    methods = of_type(template, "AWS::ApiGateway::Method")
    check(len(methods) == 9, "expected 6 API methods + 3 CORS OPTIONS")
    for _, method in methods:
        if props(method).get("HttpMethod") == "OPTIONS":
            continue
        check(props(method).get("ApiKeyRequired") is True, "every non-OPTIONS method must require an API key")
        integration = props(method).get("Integration", {})
        check(integration.get("Type") == "HTTP_PROXY", "integration must be HTTP_PROXY")
        check(integration.get("ConnectionType") == "VPC_LINK", "integration must use VPC Link")
        uri = integration.get("Uri")
        check(uri is not None and ("DNSName" in json.dumps(uri) or ".elb.amazonaws.com" in json.dumps(uri)), "integration URI must target the NLB")
    for _, method in methods:
        if props(method).get("HttpMethod") == "POST":
            check(props(method).get("RequestModels") is not None, "POST needs request model validation")
            check(props(method).get("RequestValidatorId") is not None, "POST needs request validator")
    stage = only_one(template, "AWS::ApiGateway::Stage")
    check(props(stage).get("AccessLogSetting") is not None, "stage access logging required")
    check(props(stage).get("TracingEnabled") is True, "stage X-Ray tracing required")
    settings = props(stage).get("MethodSettings", [])
    check(settings and settings[0].get("MetricsEnabled") is True, "stage metrics required")
    check(len(of_type(template, "AWS::Logs::LogGroup")) == 1, "expected API access log group")


def check_observability(template: dict) -> None:
    check(len(of_type(template, "AWS::CloudWatch::Dashboard")) == 1, "expected dashboard")
    dashboard = only_one(template, "AWS::CloudWatch::Dashboard")
    body = props(dashboard).get("DashboardBody")
    check(body is not None, "dashboard body required")
    body_text = str(body)
    for title in ("ECS CPU", "ECS memory", "Public ALB", "API Gateway", "DynamoDB", "SQS"):
        check(title in body_text, f"dashboard widget missing: {title}")
    alarms = of_type(template, "AWS::CloudWatch::Alarm")
    check(len(alarms) == 17, "expected 17 CloudWatch alarms")
    topic_entries = of_type(template, "AWS::SNS::Topic")
    topic = only_one(template, "AWS::SNS::Topic")
    topic_ids = {logical_id for logical_id, _ in topic_entries}
    check(props(topic).get("TopicName") == f"{PREFIX}-alarms", "alarm topic name")
    for _, alarm in alarms:
        actions = props(alarm).get("AlarmActions", [])
        check(any(action.get("Ref") in topic_ids for action in actions), "alarm action must route to the alarm SNS topic")
        check(str(props(alarm).get("AlarmName", "")).startswith("EcomCdkAdv-aws-cdk-advanced-Observability-"), "alarm name prefix")
    group = only_one(template, "AWS::XRay::Group")
    group_name = props(group).get("GroupName", "")
    check(len(str(group_name)) <= 32 and str(group_name).startswith(PREFIX), "X-Ray group name must fit 32 chars and prefix")
    check(len(of_type(template, "AWS::XRay::SamplingRule")) == 1, "expected X-Ray sampling rule")
    budget = only_one(template, "AWS::Budgets::Budget")
    budget_props = props(budget).get("Budget", {})
    check(budget_props.get("BudgetType") == "COST" and budget_props.get("TimeUnit") == "MONTHLY", "monthly cost budget required")
    check(budget_props.get("BudgetLimit", {}).get("Amount") == 25 and budget_props.get("BudgetLimit", {}).get("Unit") == "USD", "budget limit must be 25 USD")


def validate(directory: Path) -> None:
    if not directory.is_dir():
        print(f"synth output directory not found: {directory}", file=sys.stderr)
        raise SystemExit(2)
    files = sorted(directory.glob("*.template.json"))
    templates: dict[str, dict] = {}
    for file in files:
        stack = file.name[: -len(".template.json")]
        templates[stack] = json.loads(file.read_text(encoding="utf-8"))

    check(set(templates.keys()) == set(STACKS.keys()), f"unexpected stack set: {sorted(templates.keys())}")
    if set(templates.keys()) != set(STACKS.keys()):
        return

    check_top_level(templates)
    check_ownership(templates)
    check_iam(templates)
    check_network(templates["EcomCdkAdv-aws-cdk-advanced-Network"])
    check_data(templates["EcomCdkAdv-aws-cdk-advanced-Data"])
    check_ecr(templates["EcomCdkAdv-aws-cdk-advanced-Ecr"])
    check_compute(templates["EcomCdkAdv-aws-cdk-advanced-Compute"])
    check_edge(templates["EcomCdkAdv-aws-cdk-advanced-Edge"])
    check_observability(templates["EcomCdkAdv-aws-cdk-advanced-Observability"])

    total = sum(len(template["Resources"]) for template in templates.values())
    types = Counter(
        resource["Type"]
        for template in templates.values()
        for resource in template["Resources"].values()
    )
    serialized = json.dumps(templates)
    for forbidden in ("AKIA", "ASIA", "BEGIN PRIVATE KEY", "ghp_"):
        check(forbidden not in serialized, f"template contains forbidden secret-like literal {forbidden}")
    if errors:
        print(f"TEMPLATE VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
        for index, error in enumerate(errors[:80], start=1):
            print(f"  {index:02d}. {error}", file=sys.stderr)
        if len(errors) > 80:
            print(f"  ... and {len(errors) - 80} more", file=sys.stderr)
        raise SystemExit(1)
    print(
        f"TEMPLATE VALIDATION PASSED: 6 isolated stacks, {total} resources across {len(types)} types; "
        "tags/names/ownership, network/PrivateLink, DynamoDB/S3/SQS/SNS, ECR, ECS/X-Ray/autoscaling, "
        "NLB/VPC Link/API Gateway/ALB, observability/budget, IAM scope and teardown-safe stores verified."
    )


def main() -> int:
    directory = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "cdk.out"
    validate(directory)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
