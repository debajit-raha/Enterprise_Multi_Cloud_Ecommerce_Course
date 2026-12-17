#!/usr/bin/env python3
"""Static guardrails for the synthesized ADR-0010 isolated CDK lab template.

This script does not contact AWS. It validates the CloudFormation template
produced by `cdk synth --output <temp dir>` against the lab's ownership,
naming, tagging, network, IAM and teardown boundaries.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

PREFIX = "cdk-aws-cdk-lab"
STACK = "EcomCdkLab-aws-cdk-lab"
VPC_CIDR = "10.42.0.0/16"
DEFAULT_ISSUER = "https://issuer.invalid/realms/ecommerce"
DEFAULT_IMAGE_TAG = "latest"
REQUIRED_TAGS = {
    "env": "aws-cdk-lab",
    "owner": "course-platform",
    "purpose": "ecommerce-platform-aws-cdk-lab",
    "expiry": "2026-12-31",
    "iac-owner": "cdk",
    "data-class": "synthetic",
    "cost-center": "ecom-course",
}
EXPECTED_COUNTS = {
    "AWS::CloudWatch::Alarm": 1,
    "AWS::DynamoDB::Table": 1,
    "AWS::EC2::EIP": 1,
    "AWS::EC2::InternetGateway": 1,
    "AWS::EC2::NatGateway": 1,
    "AWS::EC2::Route": 4,
    "AWS::EC2::RouteTable": 4,
    "AWS::EC2::SecurityGroup": 2,
    "AWS::EC2::SecurityGroupEgress": 1,
    "AWS::EC2::SecurityGroupIngress": 1,
    "AWS::EC2::Subnet": 4,
    "AWS::EC2::SubnetRouteTableAssociation": 4,
    "AWS::EC2::VPC": 1,
    "AWS::EC2::VPCEndpoint": 2,
    "AWS::EC2::VPCGatewayAttachment": 1,
    "AWS::ECR::Repository": 1,
    "AWS::ECS::Cluster": 1,
    "AWS::ECS::ClusterCapacityProviderAssociations": 1,
    "AWS::ECS::Service": 1,
    "AWS::ECS::TaskDefinition": 1,
    "AWS::ElasticLoadBalancingV2::Listener": 1,
    "AWS::ElasticLoadBalancingV2::LoadBalancer": 1,
    "AWS::ElasticLoadBalancingV2::TargetGroup": 1,
    "AWS::IAM::Policy": 1,
    "AWS::IAM::Role": 2,
    "AWS::Logs::LogGroup": 1,
    "AWS::Logs::MetricFilter": 1,
}
TAGGABLE_TYPES = {
    "AWS::CloudWatch::Alarm",
    "AWS::DynamoDB::Table",
    "AWS::EC2::EIP",
    "AWS::EC2::InternetGateway",
    "AWS::EC2::NatGateway",
    "AWS::EC2::RouteTable",
    "AWS::EC2::SecurityGroup",
    "AWS::EC2::Subnet",
    "AWS::EC2::VPC",
    "AWS::EC2::VPCEndpoint",
    "AWS::ECR::Repository",
    "AWS::ECS::Cluster",
    "AWS::ECS::Service",
    "AWS::ECS::TaskDefinition",
    "AWS::ElasticLoadBalancingV2::Listener",
    "AWS::ElasticLoadBalancingV2::LoadBalancer",
    "AWS::ElasticLoadBalancingV2::TargetGroup",
    "AWS::IAM::Role",
    "AWS::Logs::LogGroup",
}
FORBIDDEN_TYPES = {
    "AWS::ApiGateway::RestApi",
    "AWS::ApiGatewayV2::Api",
    "AWS::CloudFormation::Stack",
    "AWS::CloudMap::Namespace",
    "AWS::KMS::Key",
    "AWS::MSK::Cluster",
    "AWS::RDS::DBInstance",
    "AWS::S3::Bucket",
    "AWS::SecretsManager::Secret",
    "AWS::ServiceDiscovery::PrivateDnsNamespace",
    "AWS::SNS::Topic",
    "AWS::SQS::Queue",
    "AWS::XRay::Group",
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


def of_type(template: dict, resource_type: str) -> list[tuple[str, dict]]:
    return [
        (logical_id, resource)
        for logical_id, resource in template["Resources"].items()
        if resource["Type"] == resource_type
    ]


def exactly_one(template: dict, resource_type: str, predicate=None) -> tuple[str, dict]:
    matches = [
        (logical_id, resource)
        for logical_id, resource in of_type(template, resource_type)
        if predicate is None or predicate(logical_id, resource)
    ]
    check(len(matches) == 1, f"expected exactly one {resource_type}, found {len(matches)}")
    if not matches:
        return "", {"Type": resource_type, "Properties": {}}
    return matches[0]


def props(resource: dict) -> dict:
    return resource.get("Properties", {})


def tags_of(resource: dict) -> dict[str, str]:
    raw_tags = props(resource).get("Tags", [])
    return {tag["Key"]: tag["Value"] for tag in raw_tags if isinstance(tag, dict)}


def getatt_value(value) -> tuple[str, str] | None:
    if (
        isinstance(value, dict)
        and isinstance(value.get("Fn::GetAtt"), list)
        and len(value["Fn::GetAtt"]) == 2
    ):
        return value["Fn::GetAtt"][0], value["Fn::GetAtt"][1]
    return None


def ref_value(value) -> str | None:
    if isinstance(value, dict) and isinstance(value.get("Ref"), str):
        return value["Ref"]
    return None


def as_list(value) -> list:
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def collect_policy_statements(role: dict) -> list[dict]:
    statements: list[dict] = []
    for policy in props(role).get("Policies", []):
        statements.extend(policy.get("PolicyDocument", {}).get("Statement", []))
    return statements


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


def validate_top_level(raw: str, template: dict) -> None:
    check(
        set(template.keys()) == {"Resources", "Outputs", "Parameters", "Rules"},
        f"unexpected top-level template keys: {sorted(template.keys())}",
    )
    check(
        set(template.get("Parameters", {}).keys()) == {"BootstrapVersion"},
        "only the CDK BootstrapVersion parameter is allowed",
    )
    check(
        set(template.get("Rules", {}).keys()) == {"CheckBootstrapVersion"},
        "only the CDK bootstrap version rule is allowed",
    )
    check("AWS::CDK::Metadata" not in {r["Type"] for r in template["Resources"].values()}, "unexpected CDK metadata resource")
    check(len(template["Resources"]) == sum(EXPECTED_COUNTS.values()), "unexpected total resource count")
    check(
        len(template["Resources"]) == 42,
        "resource count must remain 42 for the minimal ADR-0010 lab",
    )

    forbidden_literals = [
        "tf-",
        "10.20.",
        '"terraform"',
        "iac-owner\": \"terraform",
        "secretsmanager",
        "Kafka::Cluster",
        "MSK::Cluster",
        "confluent",
        "Confluent",
        "nonprod-",
        "shared-vpc",
    ]
    for literal in forbidden_literals:
        check(literal not in raw, f"template contains forbidden Terraform/shared/external literal: {literal}")

    for pattern, label in [
        (r"AKIA[0-9A-Z]{16}", "AWS access key id"),
        (r"aws_secret_access_key", "AWS secret access key marker"),
        (r"-----BEGIN [A-Z ]*PRIVATE KEY-----", "private key material"),
        (r"ghp_[A-Za-z0-9]{20,}", "GitHub token"),
    ]:
        check(re.search(pattern, raw) is None, f"template contains {label}")


def validate_resource_inventory(template: dict) -> None:
    actual_counts: dict[str, int] = {}
    for resource in template["Resources"].values():
        actual_counts[resource["Type"]] = actual_counts.get(resource["Type"], 0) + 1
    check(
        actual_counts == EXPECTED_COUNTS,
        f"resource inventory differs from ADR-0010 minimal lab: {actual_counts}",
    )
    actual_types = set(actual_counts)
    check(
        actual_types.isdisjoint(FORBIDDEN_TYPES),
        f"forbidden resources present: {sorted(actual_types & FORBIDDEN_TYPES)}",
    )
    check(
        actual_types == set(EXPECTED_COUNTS),
        f"unexpected resource types present: {sorted(actual_types - set(EXPECTED_COUNTS))}",
    )


def validate_tags(template: dict, expected_tags: dict[str, str]) -> None:
    for logical_id, resource in template["Resources"].items():
        resource_type = resource["Type"]
        if resource_type not in TAGGABLE_TYPES:
            continue
        actual_tags = tags_of(resource)
        for key, value in expected_tags.items():
            check(
                actual_tags.get(key) == value,
                f"{logical_id}: tag {key} must be {value!r}, got {actual_tags.get(key)!r}",
            )
        check(
            all(actual_tags.get(key) == value for key, value in expected_tags.items()),
            f"{logical_id}: incomplete required tag set",
        )


def validate_named_resources(template: dict) -> None:
    expected = {
        "AWS::EC2::SecurityGroup": {
            "cdk-aws-cdk-lab-alb-sg",
            "cdk-aws-cdk-lab-catalog-sg",
        },
        "AWS::ECR::Repository": {"cdk-aws-cdk-lab-catalog"},
        "AWS::Logs::LogGroup": {"/aws/ecs/cdk-aws-cdk-lab/catalog-service"},
        "AWS::DynamoDB::Table": {"cdk-aws-cdk-lab-catalog-table"},
        "AWS::IAM::Role": {
            "cdk-aws-cdk-lab-catalog-execution-role",
            "cdk-aws-cdk-lab-catalog-task-role",
        },
        "AWS::ECS::Cluster": {"cdk-aws-cdk-lab-cluster"},
        "AWS::ECS::TaskDefinition": {"cdk-aws-cdk-lab-catalog"},
        "AWS::ECS::Service": {"cdk-aws-cdk-lab-catalog-service"},
        "AWS::ElasticLoadBalancingV2::LoadBalancer": {"cdk-aws-cdk-lab-alb"},
        "AWS::ElasticLoadBalancingV2::TargetGroup": {"cdk-aws-cdk-lab-catalog-tg"},
        "AWS::CloudWatch::Alarm": {"cdk-aws-cdk-lab-catalog-errors"},
    }
    for resource_type, expected_names in expected.items():
        actual_names = set()
        for logical_id, resource in of_type(template, resource_type):
            properties = props(resource)
            name = (
                properties.get("GroupName")
                or properties.get("RepositoryName")
                or properties.get("LogGroupName")
                or properties.get("TableName")
                or properties.get("RoleName")
                or properties.get("ClusterName")
                or properties.get("Family")
                or properties.get("ServiceName")
                or properties.get("Name")
                or properties.get("AlarmName")
            )
            actual_names.add(name)
            check(
                isinstance(name, str) and PREFIX in name,
                f"{logical_id}: resource name {name!r} lacks ownership prefix {PREFIX}",
            )
        check(
            actual_names == expected_names,
            f"{resource_type} names {sorted(str(n) for n in actual_names)} != {sorted(expected_names)}",
        )

    vpc_id, vpc = exactly_one(template, "AWS::EC2::VPC")
    check(tags_of(vpc).get("Name") == f"{PREFIX}-vpc", "VPC Name tag must be cdk-aws-cdk-lab-vpc")


def validate_network(template: dict) -> None:
    vpc_id, vpc = exactly_one(template, "AWS::EC2::VPC")
    check(props(vpc).get("CidrBlock") == VPC_CIDR, "VPC CIDR must be 10.42.0.0/16")
    check(props(vpc).get("EnableDnsHostnames") is True, "VPC DNS hostnames must be enabled")
    check(props(vpc).get("EnableDnsSupport") is True, "VPC DNS support must be enabled")

    public_subnets = []
    private_subnets = []
    for logical_id, subnet in of_type(template, "AWS::EC2::Subnet"):
        properties = props(subnet)
        check(
            isinstance(properties.get("CidrBlock"), str)
            and properties["CidrBlock"].startswith("10.42."),
            f"{logical_id}: subnet CIDR outside 10.42.0.0/16",
        )
        check(
            properties.get("MapPublicIpOnLaunch") is False,
            f"{logical_id}: public IP auto-assignment must be disabled",
        )
        availability_zone = properties.get("AvailabilityZone")
        selected_az = (
            availability_zone.get("Fn::Select", [None])[0]
            if isinstance(availability_zone, dict)
            else None
        )
        check(
            selected_az in (0, 1),
            f"{logical_id}: subnet must span one of the two selected AZs",
        )
        subnet_type = tags_of(subnet).get("aws-cdk:subnet-type")
        if subnet_type == "Public":
            public_subnets.append(logical_id)
        elif subnet_type == "Private":
            private_subnets.append(logical_id)
        else:
            errors.append(f"{logical_id}: unknown subnet type {subnet_type!r}")
        check(
            tags_of(subnet).get("aws-cdk:subnet-name") in {f"{PREFIX}-public", f"{PREFIX}-private"},
            f"{logical_id}: subnet name tag lacks ownership prefix",
        )
    check(len(public_subnets) == 2, "expected 2 public subnets")
    check(len(private_subnets) == 2, "expected 2 private subnets")
    public_azs = {
        props(template["Resources"][lid]).get("AvailabilityZone", {}).get("Fn::Select", [None])[0]
        for lid in public_subnets
    }
    private_azs = {
        props(template["Resources"][lid]).get("AvailabilityZone", {}).get("Fn::Select", [None])[0]
        for lid in private_subnets
    }
    check(public_azs == {0, 1}, "public subnets must cover both AZs")
    check(private_azs == {0, 1}, "private subnets must cover both AZs")

    check(len(of_type(template, "AWS::EC2::NatGateway")) == 1, "exactly one cost-guarded NAT gateway is required")
    check(len(of_type(template, "AWS::EC2::InternetGateway")) == 1, "one internet gateway is required")
    check(len(of_type(template, "AWS::EC2::VPCGatewayAttachment")) == 1, "one gateway attachment is required")
    routes = of_type(template, "AWS::EC2::Route")
    check(len(routes) == 4, "expected four VPC routes")
    nat_gateway_ids = {logical_id for logical_id, _ in of_type(template, "AWS::EC2::NatGateway")}
    igw_ids = {logical_id for logical_id, _ in of_type(template, "AWS::EC2::InternetGateway")}
    nat_routes = [r for _, r in routes if ref_value(props(r).get("NatGatewayId")) in nat_gateway_ids]
    igw_routes = [r for _, r in routes if ref_value(props(r).get("GatewayId")) in igw_ids]
    check(len(nat_routes) == 2, "both private subnets need a NAT default route")
    check(len(igw_routes) == 2, "both public subnets need an internet gateway route")
    check(
        all(props(route).get("DestinationCidrBlock") == "0.0.0.0/0" for _, route in routes),
        "all routes must be default routes",
    )

    endpoints = of_type(template, "AWS::EC2::VPCEndpoint")
    check(len(endpoints) == 2, "expected DynamoDB and S3 gateway endpoints")
    endpoint_services = []
    for logical_id, endpoint in endpoints:
        properties = props(endpoint)
        check(properties.get("VpcEndpointType") == "Gateway", f"{logical_id}: endpoint must be a Gateway endpoint")
        check(len(properties.get("RouteTableIds", [])) == 2, f"{logical_id}: endpoint must attach to both private route tables")
        check(ref_value(properties.get("VpcId")) == vpc_id, f"{logical_id}: endpoint VPC reference mismatch")
        endpoint_services.append(json.dumps(properties.get("ServiceName")))
    check(any(".dynamodb" in service for service in endpoint_services), "DynamoDB gateway endpoint missing")
    check(any(".s3" in service for service in endpoint_services), "S3 gateway endpoint missing")
    check(
        all("com.amazonaws." in service for service in endpoint_services),
        "gateway endpoints must use regional AWS service names",
    )

    alb_sg_id, alb_sg = exactly_one(template, "AWS::EC2::SecurityGroup", lambda _, r: props(r).get("GroupName") == f"{PREFIX}-alb-sg")
    service_sg_id, service_sg = exactly_one(template, "AWS::EC2::SecurityGroup", lambda _, r: props(r).get("GroupName") == f"{PREFIX}-catalog-sg")
    alb_props = props(alb_sg)
    service_props = props(service_sg)
    check(alb_props.get("SecurityGroupEgress") is None, "ALB security group must use the explicit egress rule only")
    alb_ingress = alb_props.get("SecurityGroupIngress", [])
    check(len(alb_ingress) == 1, "ALB security group needs exactly one ingress rule")
    if alb_ingress:
        rule = alb_ingress[0]
        check(rule.get("IpProtocol") == "tcp", "ALB ingress protocol must be tcp")
        check((rule.get("FromPort"), rule.get("ToPort")) == (80, 80), "ALB ingress must be HTTP 80 only")
        check(rule.get("CidrIp") == "0.0.0.0/0", "ALB ingress must be scoped to the documented lab public HTTP only")
        check(rule.get("CidrIpv6") is None, "IPv6 ingress is out of scope")
    check(service_props.get("SecurityGroupIngress") is None, "service security group must not define inline ingress")
    service_egress = service_props.get("SecurityGroupEgress", [])
    check(len(service_egress) == 3, "service security group needs exactly three egress rules")
    check(
        any(
            rule.get("IpProtocol") == "tcp"
            and (rule.get("FromPort"), rule.get("ToPort")) == (443, 443)
            and rule.get("CidrIp") == "0.0.0.0/0"
            for rule in service_egress
        ),
        "service needs HTTPS 443 egress for AWS APIs",
    )
    for protocol in ("udp", "tcp"):
        check(
            any(
                rule.get("IpProtocol") == protocol
                and (rule.get("FromPort"), rule.get("ToPort")) == (53, 53)
                and rule.get("CidrIp") == VPC_CIDR
                for rule in service_egress
            ),
            f"service needs {protocol.upper()} 53 egress to the VPC resolver",
        )
    for logical_id, resource in template["Resources"].items():
        properties = props(resource)
        if resource["Type"] in {"AWS::EC2::SecurityGroup", "AWS::EC2::SecurityGroupIngress", "AWS::EC2::SecurityGroupEgress"}:
            check(properties.get("IpProtocol") != "-1", f"{logical_id}: all-protocol security group rules are forbidden")

    egress_id, egress = exactly_one(template, "AWS::EC2::SecurityGroupEgress")
    check(getatt_value(props(egress).get("GroupId")) == (alb_sg_id, "GroupId"), "ALB egress must belong to the ALB security group")
    check(
        getatt_value(props(egress).get("DestinationSecurityGroupId")) == (service_sg_id, "GroupId"),
        "ALB egress must target the service security group",
    )
    check((props(egress).get("FromPort"), props(egress).get("ToPort")) == (8080, 8080), "ALB egress must be port 8080")
    check(props(egress).get("IpProtocol") == "tcp", "ALB egress protocol must be tcp")
    check(props(egress).get("CidrIp") is None, "ALB egress must not use a CIDR")

    ingress_id, ingress = exactly_one(template, "AWS::EC2::SecurityGroupIngress")
    check(getatt_value(props(ingress).get("GroupId")) == (service_sg_id, "GroupId"), "service ingress must belong to the service security group")
    check(
        getatt_value(props(ingress).get("SourceSecurityGroupId")) == (alb_sg_id, "GroupId"),
        "service ingress must come from the ALB security group only",
    )
    check((props(ingress).get("FromPort"), props(ingress).get("ToPort")) == (8080, 8080), "service ingress must be port 8080")
    check(props(ingress).get("IpProtocol") == "tcp", "service ingress protocol must be tcp")
    check(props(ingress).get("CidrIp") is None, "service ingress must not use a CIDR")


def validate_ecr_logs_alarm(template: dict) -> None:
    _, repository = exactly_one(template, "AWS::ECR::Repository")
    repository_props = props(repository)
    check(repository_props.get("ImageScanningConfiguration", {}).get("ScanOnPush") is True, "ECR scan on push must be enabled")
    check(repository_props.get("ImageTagMutability") == "IMMUTABLE", "ECR tags must be immutable")
    check(repository_props.get("EmptyOnDelete") is True, "ECR repository must use EmptyOnDelete for teardown")
    check(repository.get("DeletionPolicy") == "Delete", "ECR repository must be deletable")
    check(repository.get("UpdateReplacePolicy") == "Delete", "ECR replacement must delete")
    lifecycle = json.loads(repository_props.get("LifecyclePolicy", {}).get("LifecyclePolicyText", "{}"))
    rules = lifecycle.get("rules", [])
    check(len(rules) == 2, "ECR lifecycle needs two bounded retention rules")
    untagged = next((rule for rule in rules if rule.get("selection", {}).get("tagStatus") == "untagged"), None)
    any_tag = next((rule for rule in rules if rule.get("selection", {}).get("tagStatus") == "any"), None)
    check(untagged is not None, "ECR untagged image expiry rule missing")
    check(any_tag is not None, "ECR image-count retention rule missing")
    if untagged:
        check(
            untagged["selection"].get("countType") == "sinceImagePushed"
            and untagged["selection"].get("countNumber") == 7
            and untagged["selection"].get("countUnit") == "days",
            "ECR untagged images must expire after seven days",
        )
    if any_tag:
        check(
            any_tag["selection"].get("countType") == "imageCountMoreThan"
            and any_tag["selection"].get("countNumber") == 5,
            "ECR repository must retain at most five images",
        )
    if untagged and any_tag:
        check(untagged["rulePriority"] < any_tag["rulePriority"], "untagged expiry rule must run before count rule")

    log_group_id, log_group = exactly_one(template, "AWS::Logs::LogGroup")
    check(props(log_group).get("RetentionInDays") == 7, "log group must retain seven days")
    check(log_group.get("DeletionPolicy") == "Delete", "log group must be deletable")
    check(log_group.get("UpdateReplacePolicy") == "Delete", "log group replacement must delete")

    _, metric_filter = exactly_one(template, "AWS::Logs::MetricFilter")
    check(props(metric_filter).get("FilterPattern") == "ERROR", "metric filter must match ERROR")
    check(ref_value(props(metric_filter).get("LogGroupName")) == log_group_id, "metric filter must target the lab log group")
    transformations = props(metric_filter).get("MetricTransformations", [])
    check(len(transformations) == 1, "metric filter must emit exactly one metric")
    if transformations:
        metric = transformations[0]
        check(metric.get("MetricNamespace") == "Ecommerce/Logs", "metric namespace mismatch")
        check(metric.get("MetricName") == "catalog-service-errors", "metric name mismatch")
        check(metric.get("MetricValue") == "1", "metric value must be 1")
        check(metric.get("DefaultValue") == 0, "metric default must be 0")
        check(metric.get("Unit") == "Count", "metric unit must be Count")

    _, alarm = exactly_one(template, "AWS::CloudWatch::Alarm")
    alarm_props = props(alarm)
    check(alarm_props.get("Namespace") == "Ecommerce/Logs", "alarm namespace mismatch")
    check(alarm_props.get("MetricName") == "catalog-service-errors", "alarm metric mismatch")
    check(alarm_props.get("Statistic") == "Sum", "alarm statistic must be Sum")
    check(alarm_props.get("Period") == 300, "alarm period must be 300 seconds")
    check(alarm_props.get("EvaluationPeriods") == 1, "alarm evaluation periods must be 1")
    check(alarm_props.get("Threshold") == 1, "alarm threshold must be 1")
    check(alarm_props.get("ComparisonOperator") == "GreaterThanOrEqualToThreshold", "alarm comparison mismatch")
    check(alarm_props.get("TreatMissingData") == "notBreaching", "alarm missing data must be notBreaching")
    check(alarm_props.get("AlarmActions") is None, "minimal lab must not create alarm notification actions")
    check(alarm_props.get("OKActions") is None, "minimal lab must not create OK notification actions")
    check(alarm_props.get("InsufficientDataActions") is None, "minimal lab must not create insufficient-data actions")


def validate_dynamodb(template: dict) -> None:
    table_id, table = exactly_one(template, "AWS::DynamoDB::Table")
    properties = props(table)
    check(properties.get("BillingMode") == "PAY_PER_REQUEST", "table must use on-demand billing")
    check(properties.get("DeletionProtectionEnabled") is False, "table deletion protection must be off for teardown")
    check(table.get("DeletionPolicy") == "Delete", "table must be deletable")
    check(table.get("UpdateReplacePolicy") == "Delete", "table replacement must delete")
    check(properties.get("SSESpecification", {}).get("SSEEnabled") is True, "table encryption at rest must be enabled")
    check(
        properties.get("PointInTimeRecoverySpecification", {}).get("PointInTimeRecoveryEnabled") is True,
        "PITR must be enabled; destroy/residual check must account for backup deletion",
    )
    check(
        properties.get("StreamSpecification", {}).get("StreamViewType") == "NEW_AND_OLD_IMAGES",
        "table stream must be NEW_AND_OLD_IMAGES",
    )
    check(
        properties.get("KeySchema")
        == [
            {"AttributeName": "PK", "KeyType": "HASH"},
            {"AttributeName": "SK", "KeyType": "RANGE"},
        ],
        "table key schema must be PK/SK",
    )
    check(
        sorted(
            f"{attribute.get('AttributeName')}:{attribute.get('AttributeType')}"
            for attribute in properties.get("AttributeDefinitions", [])
        )
        == ["GSI1PK:S", "GSI1SK:S", "PK:S", "SK:S"],
        "attribute definitions must match PK, SK, GSI1PK and GSI1SK as strings",
    )
    gsis = properties.get("GlobalSecondaryIndexes", [])
    check(len(gsis) == 1, "expected exactly one GSI")
    if gsis:
        gsi = gsis[0]
        check(gsi.get("IndexName") == "GSI1", "GSI name must be GSI1")
        check(gsi.get("Projection", {}).get("ProjectionType") == "ALL", "GSI1 must project ALL")
        check(
            gsi.get("KeySchema")
            == [
                {"AttributeName": "GSI1PK", "KeyType": "HASH"},
                {"AttributeName": "GSI1SK", "KeyType": "RANGE"},
            ],
            "GSI1 key schema must be GSI1PK/GSI1SK",
        )
    check(properties.get("TableName") == f"{PREFIX}-catalog-table", "table name mismatch")
    check(table_id in template["Resources"], "table logical id missing")


def validate_iam(template: dict) -> None:
    execution_role_id, execution_role = exactly_one(
        template,
        "AWS::IAM::Role",
        lambda _, r: props(r).get("RoleName") == f"{PREFIX}-catalog-execution-role",
    )
    task_role_id, task_role = exactly_one(
        template,
        "AWS::IAM::Role",
        lambda _, r: props(r).get("RoleName") == f"{PREFIX}-catalog-task-role",
    )
    table_id, _ = exactly_one(template, "AWS::DynamoDB::Table")
    repository_id, _ = exactly_one(template, "AWS::ECR::Repository")
    log_group_id, _ = exactly_one(template, "AWS::Logs::LogGroup")

    for role_id, role in [(execution_role_id, execution_role), (task_role_id, task_role)]:
        properties = props(role)
        check(properties.get("ManagedPolicyArns") is None, f"{role_id}: managed policies are forbidden")
        assume = properties.get("AssumeRolePolicyDocument", {}).get("Statement", [])
        check(len(assume) == 1, f"{role_id}: expected exactly one trust statement")
        if assume:
            statement = assume[0]
            check(statement.get("Action") == "sts:AssumeRole", f"{role_id}: trust must be sts:AssumeRole")
            check(statement.get("Effect") == "Allow", f"{role_id}: trust effect must be Allow")
            check(
                statement.get("Principal") == {"Service": "ecs-tasks.amazonaws.com"},
                f"{role_id}: trust must be limited to ecs-tasks.amazonaws.com",
            )
            check(statement.get("Condition") is None, f"{role_id}: trust conditions not expected")

    check(len(props(execution_role).get("Policies", [])) == 0, "execution role should only carry the CDK default policy")
    task_inline = props(task_role).get("Policies", [])
    check(len(task_inline) == 1, "task role must carry exactly one inline policy")
    if task_inline:
        check(task_inline[0].get("PolicyName") == "CatalogDynamoDbAccess", "task inline policy name mismatch")
        task_statement = task_inline[0].get("PolicyDocument", {}).get("Statement", [])
        check(len(task_statement) == 1, "task inline policy must have one statement")
        if task_statement:
            statement = task_statement[0]
            check(statement.get("Sid") == "CatalogDynamoDbAccess", "task statement Sid mismatch")
            check(statement.get("Effect") == "Allow", "task statement effect must be Allow")
            actual_actions = sorted(as_list(statement.get("Action")))
            expected_task_actions = sorted(
                [
                    "dynamodb:GetItem",
                    "dynamodb:PutItem",
                    "dynamodb:UpdateItem",
                    "dynamodb:DeleteItem",
                    "dynamodb:Query",
                    "dynamodb:Scan",
                    "dynamodb:ConditionCheckItem",
                    "dynamodb:TransactWriteItems",
                    "dynamodb:TransactGetItems",
                    "dynamodb:DescribeTable",
                ]
            )
            check(actual_actions == expected_task_actions, f"task role actions mismatch: {actual_actions}")
            resources = as_list(statement.get("Resource"))
            check(len(resources) == 2, "task role must scope to table ARN and index ARN pattern")
            if len(resources) == 2:
                check(getatt_value(resources[0]) == (table_id, "Arn"), "task role table ARN mismatch")
                index_pattern = resources[1]
                check(
                    isinstance(index_pattern, dict)
                    and index_pattern.get("Fn::Join") == ["", [{"Fn::GetAtt": [table_id, "Arn"]}, "/index/*"]],
                    "task role index ARN pattern mismatch",
                )
            check(statement.get("NotAction") is None, "NotAction is forbidden")

    standalone = of_type(template, "AWS::IAM::Policy")
    check(len(standalone) == 1, "expected exactly one CDK-generated policy resource")
    policy_id, policy = standalone[0]
    check(ref_value(props(policy).get("Roles", [{}])[0]) == execution_role_id, "generated policy must attach only to execution role")
    statements = props(policy).get("PolicyDocument", {}).get("Statement", [])
    check(len(statements) == 3, "execution role policy must have three statements")
    all_actions: list[str] = []
    for statement in statements:
        check(statement.get("Effect") == "Allow", "all policy statements must be Allow")
        check(statement.get("NotAction") is None, "NotAction is forbidden")
        actions = as_list(statement.get("Action"))
        resources = as_list(statement.get("Resource"))
        all_actions.extend(actions)
        for action in actions:
            check(
                isinstance(action, str) and "*" not in action and "?" not in action,
                f"wildcard IAM action is forbidden: {action!r}",
            )
        if "*" in resources:
            check(
                actions == ["ecr:GetAuthorizationToken"] and resources == ["*"],
                "Resource '*' is only allowed for the unavoidable ecr:GetAuthorizationToken statement",
            )
        else:
            check(len(resources) >= 1, "policy statement must have explicit resources")
            for resource in resources:
                ok = (
                    getatt_value(resource) in {(repository_id, "Arn"), (log_group_id, "Arn")}
                    or (
                        isinstance(resource, dict)
                        and resource.get("Fn::Join") == ["", [{"Fn::GetAtt": [table_id, "Arn"]}, "/index/*"]]
                    )
                )
                check(ok, f"policy statement references unexpected resource {resource!r}")
    expected_execution_actions = sorted(
        [
            "ecr:BatchCheckLayerAvailability",
            "ecr:BatchGetImage",
            "ecr:GetAuthorizationToken",
            "ecr:GetDownloadUrlForLayer",
            "logs:CreateLogStream",
            "logs:PutLogEvents",
        ]
    )
    check(
        sorted(all_actions) == expected_execution_actions,
        f"execution role actions mismatch: {sorted(all_actions)}",
    )

    statements_by_actions = {}
    for statement in statements:
        key = tuple(sorted(as_list(statement.get("Action"))))
        statements_by_actions[key] = statement
    expected_execution = {
        ("ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"),
        ("ecr:GetAuthorizationToken",),
        ("logs:CreateLogStream", "logs:PutLogEvents"),
    }
    check(set(statements_by_actions) == expected_execution, "execution role statement grouping mismatch")
    if ("ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer") in statements_by_actions:
        statement = statements_by_actions[("ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer")]
        check(as_list(statement.get("Resource")) == [{"Fn::GetAtt": [repository_id, "Arn"]}], "ECR pull actions must target the lab repository only")
    if ("ecr:GetAuthorizationToken",) in statements_by_actions:
        statement = statements_by_actions[("ecr:GetAuthorizationToken",)]
        check(statement.get("Resource") == "*", "ECR auth token statement must use Resource *")
        check(statement.get("Condition") is None, "ECR auth token statement has no condition")
    if ("logs:CreateLogStream", "logs:PutLogEvents") in statements_by_actions:
        statement = statements_by_actions[("logs:CreateLogStream", "logs:PutLogEvents")]
        check(as_list(statement.get("Resource")) == [{"Fn::GetAtt": [log_group_id, "Arn"]}], "log actions must target the lab log group only")


def validate_ecs_alb(template: dict, image_tag: str, desired_count: int, issuer_uri: str) -> None:
    vpc_id, _ = exactly_one(template, "AWS::EC2::VPC")
    table_id, _ = exactly_one(template, "AWS::DynamoDB::Table")
    repository_id, _ = exactly_one(template, "AWS::ECR::Repository")
    log_group_id, _ = exactly_one(template, "AWS::Logs::LogGroup")
    execution_role_id, _ = exactly_one(template, "AWS::IAM::Role", lambda _, r: props(r).get("RoleName") == f"{PREFIX}-catalog-execution-role")
    task_role_id, _ = exactly_one(template, "AWS::IAM::Role", lambda _, r: props(r).get("RoleName") == f"{PREFIX}-catalog-task-role")
    alb_sg_id, _ = exactly_one(template, "AWS::EC2::SecurityGroup", lambda _, r: props(r).get("GroupName") == f"{PREFIX}-alb-sg")
    service_sg_id, _ = exactly_one(template, "AWS::EC2::SecurityGroup", lambda _, r: props(r).get("GroupName") == f"{PREFIX}-catalog-sg")

    cluster_id, cluster = exactly_one(template, "AWS::ECS::Cluster")
    cluster_props = props(cluster)
    check(cluster_props.get("ClusterName") == f"{PREFIX}-cluster", "cluster name mismatch")
    check(
        cluster_props.get("ClusterSettings") == [{"Name": "containerInsights", "Value": "enabled"}],
        "container insights must be enabled",
    )
    capacity_id, capacity = exactly_one(template, "AWS::ECS::ClusterCapacityProviderAssociations")
    check(props(capacity).get("CapacityProviders") == ["FARGATE", "FARGATE_SPOT"], "Fargate capacity providers mismatch")
    check(ref_value(props(capacity).get("Cluster")) == cluster_id, "capacity provider cluster mismatch")

    task_id, task_definition = exactly_one(template, "AWS::ECS::TaskDefinition")
    task_props = props(task_definition)
    check(task_props.get("Family") == f"{PREFIX}-catalog", "task family mismatch")
    check(task_props.get("Cpu") == "512", "task CPU must be 0.5 vCPU")
    check(task_props.get("Memory") == "1024", "task memory must be 1024 MiB")
    check(task_props.get("NetworkMode") == "awsvpc", "task network mode must be awsvpc")
    check(task_props.get("RequiresCompatibilities") == ["FARGATE"], "task compatibility must be FARGATE only")
    check(
        task_props.get("RuntimePlatform") == {"CpuArchitecture": "X86_64", "OperatingSystemFamily": "LINUX"},
        "runtime platform mismatch",
    )
    check(getatt_value(task_props.get("ExecutionRoleArn")) == (execution_role_id, "Arn"), "task execution role mismatch")
    check(getatt_value(task_props.get("TaskRoleArn")) == (task_role_id, "Arn"), "task role mismatch")

    containers = task_props.get("ContainerDefinitions", [])
    check(len(containers) == 1, "expected one container definition")
    container = containers[0] if containers else {}
    check(container.get("Name") == "catalog-service", "container name mismatch")
    check(container.get("Essential") is True, "container must be essential")
    check(container.get("User") == "10001", "container user must be 10001")
    check(container.get("StopTimeout") == 30, "container stop timeout must be 30 seconds")
    check(container.get("PortMappings") == [{"ContainerPort": 8080, "Protocol": "tcp"}], "container port must be 8080/tcp")
    image = container.get("Image")
    check(
        isinstance(image, dict)
        and image.get("Fn::Join", [None])[0] == ""
        and image["Fn::Join"][1][-1] == f":{image_tag}"
        and image["Fn::Join"][1][-2] == {"Ref": repository_id},
        f"container image must be the lab ECR repository at tag {image_tag}",
    )
    check(
        container.get("LogConfiguration")
        == {
            "LogDriver": "awslogs",
            "Options": {
                "awslogs-group": {"Ref": log_group_id},
                "awslogs-stream-prefix": "catalog",
                "awslogs-region": {"Ref": "AWS::Region"},
                "mode": "non-blocking",
                "max-buffer-size": "26214400b",
            },
        },
        "container logging configuration mismatch",
    )
    check(container.get("Secrets") is None, "container must not declare secrets in the minimal lab")
    environment = {entry["Name"]: entry["Value"] for entry in container.get("Environment", [])}
    expected_keys = {
        "CATALOG_AUTO_CREATE_TABLE",
        "CATALOG_DYNAMODB_ACCESS_KEY",
        "CATALOG_DYNAMODB_ENDPOINT",
        "CATALOG_DYNAMODB_REGION",
        "CATALOG_DYNAMODB_SECRET_KEY",
        "CATALOG_TABLE_NAME",
        "ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED",
        "KAFKA_BOOTSTRAP_SERVERS",
        "OAUTH_AUDIENCE",
        "OAUTH_ISSUER_URI",
    }
    check(set(environment) == expected_keys, f"container environment keys mismatch: {sorted(environment)}")
    check(environment.get("CATALOG_DYNAMODB_ENDPOINT") == " ", "DynamoDB endpoint must be a single-space override")
    check(environment.get("CATALOG_DYNAMODB_ACCESS_KEY") == " ", "DynamoDB access key must be a single-space override")
    check(environment.get("CATALOG_DYNAMODB_SECRET_KEY") == " ", "DynamoDB secret key must be a single-space override")
    check(environment.get("CATALOG_DYNAMODB_REGION") == {"Ref": "AWS::Region"}, "DynamoDB region must resolve to the stack region")
    check(environment.get("CATALOG_TABLE_NAME") == {"Ref": table_id}, "table name must resolve to the lab table")
    check(environment.get("CATALOG_AUTO_CREATE_TABLE") == "false", "table auto-create must be false")
    check(environment.get("ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED") == "false", "outbox Kafka scheduling must be disabled")
    check(environment.get("KAFKA_BOOTSTRAP_SERVERS") == "127.0.0.1:19092", "Kafka bootstrap must be a dead local placeholder")
    check(environment.get("OAUTH_AUDIENCE") == "catalog-service", "OAuth audience mismatch")
    check(environment.get("OAUTH_ISSUER_URI") == issuer_uri, f"OAuth issuer must equal {issuer_uri!r}")
    check("catalog.events.publisher.enabled" not in json.dumps(environment), "nonexistent publisher property must not be set")

    service_id, service = exactly_one(template, "AWS::ECS::Service")
    service_props = props(service)
    check(service_props.get("ServiceName") == f"{PREFIX}-catalog-service", "service name mismatch")
    check(service_props.get("LaunchType") == "FARGATE", "service launch type must be FARGATE")
    check(
        service_props.get("DesiredCount") == desired_count,
        f"service desired count must be {desired_count} (0 is only allowed for the documented ECR bootstrap deploy)",
    )
    check(service_props.get("EnableExecuteCommand") is False, "ECS Exec must be disabled")
    check(service_props.get("HealthCheckGracePeriodSeconds") == 60, "health check grace period must be 60 seconds")
    check(service_props.get("EnableECSManagedTags") is True, "ECS managed tags must be enabled")
    check(service_props.get("PropagateTags") == "SERVICE", "service tags must propagate to tasks")
    check(service_props.get("DeploymentController") == {"Type": "ECS"}, "deployment controller must be ECS")
    deployment = service_props.get("DeploymentConfiguration", {})
    check(
        deployment.get("DeploymentCircuitBreaker") == {"Enable": True, "Rollback": True},
        "deployment circuit breaker rollback must be enabled",
    )
    check(
        (deployment.get("MinimumHealthyPercent"), deployment.get("MaximumPercent")) == (0, 100),
        "single-task deployment must allow stop-then-start with 0/100",
    )
    check(ref_value(service_props.get("Cluster")) == cluster_id, "service cluster mismatch")
    check(ref_value(service_props.get("TaskDefinition")) == task_id, "service task definition mismatch")
    network = service_props.get("NetworkConfiguration", {}).get("AwsvpcConfiguration", {})
    check(network.get("AssignPublicIp") == "DISABLED", "service must not assign public IPs")
    check(network.get("SecurityGroups") == [{"Fn::GetAtt": [service_sg_id, "GroupId"]}], "service security group mismatch")
    subnets = network.get("Subnets", [])
    check(len(subnets) == 2, "service must run across both private subnets")
    for subnet_ref in subnets:
        subnet_id = ref_value(subnet_ref)
        check(subnet_id in template["Resources"], "service subnet reference missing")
        if subnet_id in template["Resources"]:
            subnet = template["Resources"][subnet_id]
            check(subnet["Type"] == "AWS::EC2::Subnet", "service network target must be a subnet")
            check(tags_of(subnet).get("aws-cdk:subnet-type") == "Private", "service subnet must be private")
            check(
                ref_value(props(subnet).get("VpcId")) == vpc_id,
                "service subnet must belong to the lab VPC",
            )
    load_balancers = service_props.get("LoadBalancers", [])
    check(len(load_balancers) == 1, "service must register with one target group")
    if load_balancers:
        check(load_balancers[0].get("ContainerName") == "catalog-service", "service target container mismatch")
        check(load_balancers[0].get("ContainerPort") == 8080, "service target port mismatch")

    alb_id, alb = exactly_one(template, "AWS::ElasticLoadBalancingV2::LoadBalancer")
    alb_props = props(alb)
    check(alb_props.get("Name") == f"{PREFIX}-alb", "ALB name mismatch")
    check(alb_props.get("Scheme") == "internet-facing", "ALB must be internet-facing for the lab")
    check(alb_props.get("Type") == "application", "LB type must be application")
    check(alb_props.get("SecurityGroups") == [{"Fn::GetAtt": [alb_sg_id, "GroupId"]}], "ALB security group mismatch")
    attributes = {attribute.get("Key"): attribute.get("Value") for attribute in alb_props.get("LoadBalancerAttributes", [])}
    check(attributes.get("deletion_protection.enabled") == "false", "ALB deletion protection must be off")
    check(attributes.get("routing.http2.enabled") == "true", "ALB HTTP/2 must be enabled")
    check(attributes.get("idle_timeout.timeout_seconds") == "60", "ALB idle timeout must be 60 seconds")
    check(attributes.get("routing.http.drop_invalid_header_fields.enabled") == "true", "ALB must drop invalid headers")
    check(alb_props.get("Subnets") and len(alb_props["Subnets"]) == 2, "ALB must use both public subnets")
    for subnet_ref in alb_props.get("Subnets", []):
        subnet_id = ref_value(subnet_ref)
        check(subnet_id in template["Resources"], "ALB subnet reference missing")
        if subnet_id in template["Resources"]:
            subnet = template["Resources"][subnet_id]
            check(tags_of(subnet).get("aws-cdk:subnet-type") == "Public", "ALB subnet must be public")
            check(
                ref_value(props(subnet).get("VpcId")) == vpc_id,
                "ALB subnet must belong to the lab VPC",
            )

    listener_id, listener = exactly_one(template, "AWS::ElasticLoadBalancingV2::Listener")
    listener_props = props(listener)
    check(listener_props.get("Port") == 80, "listener must be HTTP 80 only")
    check(listener_props.get("Protocol") == "HTTP", "listener protocol must be HTTP")
    check(listener_props.get("Certificates") is None, "minimal lab has no TLS certificate")
    check(listener_props.get("SslPolicy") is None, "minimal lab has no TLS policy")
    check(ref_value(listener_props.get("LoadBalancerArn")) == alb_id, "listener must bind the lab ALB")

    target_group_id, target_group = exactly_one(template, "AWS::ElasticLoadBalancingV2::TargetGroup")
    target_props = props(target_group)
    check(target_props.get("Name") == f"{PREFIX}-catalog-tg", "target group name mismatch")
    check(target_props.get("TargetType") == "ip", "target group type must be ip for Fargate")
    check(target_props.get("Protocol") == "HTTP", "target group protocol must be HTTP")
    check(target_props.get("Port") == 8080, "target group port must be 8080")
    check(target_props.get("HealthCheckPath") == "/health/ready", "health check path must be /health/ready")
    check(target_props.get("HealthCheckProtocol") == "HTTP", "health check protocol must be HTTP")
    check(target_props.get("HealthCheckIntervalSeconds") == 15, "health check interval must be 15 seconds")
    check(target_props.get("HealthCheckTimeoutSeconds") == 5, "health check timeout must be 5 seconds")
    check(target_props.get("HealthyThresholdCount") == 2, "healthy threshold must be 2")
    check(target_props.get("UnhealthyThresholdCount") == 3, "unhealthy threshold must be 3")
    target_attributes = {attribute.get("Key"): attribute.get("Value") for attribute in target_props.get("TargetGroupAttributes", [])}
    check(target_attributes.get("deregistration_delay.timeout_seconds") == "30", "deregistration delay must be 30 seconds")
    check(
        listener_props.get("DefaultActions") == [{"TargetGroupArn": {"Ref": target_group_id}, "Type": "forward"}],
        "listener must forward only to the lab target group",
    )
    check(
        service_props.get("LoadBalancers", [{}])[0].get("TargetGroupArn") == {"Ref": target_group_id},
        "service must register with the lab target group",
    )


def validate_outputs(raw: str, template: dict) -> None:
    outputs = template.get("Outputs", {})
    expected = {
        "LabPrefix",
        "AlbDnsName",
        "CatalogRepositoryUri",
        "CatalogTableName",
        "CatalogLogGroupName",
        "CatalogErrorAlarmName",
    }
    check(set(outputs) == expected, f"outputs mismatch: {sorted(outputs)}")
    if "LabPrefix" in outputs:
        check(outputs["LabPrefix"].get("Value") == PREFIX, "LabPrefix output mismatch")
    if "CatalogErrorAlarmName" in outputs:
        check(outputs["CatalogErrorAlarmName"].get("Value") == f"{PREFIX}-catalog-errors", "alarm output mismatch")
    serialized_outputs = json.dumps(outputs).lower()
    for word in ("secret", "password", "token", "privatekey", "accesskey"):
        check(word not in serialized_outputs, f"outputs must not expose {word}")


def validate_references(template: dict) -> None:
    check_references(template, template)


def main() -> int:
    if len(sys.argv) not in (2, 3):
        print("usage: validate_template.py <synthesized-template.json> [expected-image-tag]", file=sys.stderr)
        return 2
    template_path = Path(sys.argv[1])
    if not template_path.is_file():
        print(f"template not found: {template_path}", file=sys.stderr)
        return 2
    image_tag = (
        sys.argv[2]
        if len(sys.argv) == 3
        else os.environ.get("CDK_CATALOG_IMAGE_TAG", DEFAULT_IMAGE_TAG).strip()
    )
    desired_count_raw = os.environ.get("CDK_LAB_DESIRED_COUNT", "1").strip()
    issuer_uri = os.environ.get("CDK_OAUTH_ISSUER_URI", DEFAULT_ISSUER).strip()
    expiry = os.environ.get("CDK_LAB_EXPIRY", REQUIRED_TAGS["expiry"]).strip()
    if not re.match(r"^[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$", image_tag):
        print(f"invalid expected image tag: {image_tag!r}", file=sys.stderr)
        return 2
    if not re.match(r"^[01]$", desired_count_raw):
        print(f"invalid CDK_LAB_DESIRED_COUNT: {desired_count_raw!r}", file=sys.stderr)
        return 2
    desired_count = int(desired_count_raw)
    if not re.match(r"^https://[A-Za-z0-9.-]+(?::\d+)?(?:/.*)?$", issuer_uri) or re.search(
        r"//(localhost|127\.0\.0\.1)(?::\d+)?(?:/|$)", issuer_uri
    ):
        print(f"invalid CDK_OAUTH_ISSUER_URI: {issuer_uri!r}", file=sys.stderr)
        return 2
    if not re.match(r"^\d{4}-\d{2}-\d{2}$", expiry):
        print(f"invalid CDK_LAB_EXPIRY: {expiry!r}", file=sys.stderr)
        return 2
    raw = template_path.read_text(encoding="utf-8")
    try:
        template = json.loads(raw)
    except json.JSONDecodeError as error:
        print(f"template is not valid JSON: {error}", file=sys.stderr)
        return 2

    expected_tags = dict(REQUIRED_TAGS)
    expected_tags["expiry"] = expiry

    validate_top_level(raw, template)
    validate_resource_inventory(template)
    validate_tags(template, expected_tags)
    validate_named_resources(template)
    validate_network(template)
    validate_ecr_logs_alarm(template)
    validate_dynamodb(template)
    validate_iam(template)
    validate_ecs_alb(template, image_tag, desired_count, issuer_uri)
    validate_outputs(raw, template)
    validate_references(template)

    if errors:
        print(f"TEMPLATE VALIDATION FAILED ({len(errors)} problem(s)):", file=sys.stderr)
        for index, error in enumerate(errors, start=1):
            print(f"  {index:02d}. {error}", file=sys.stderr)
        return 1
    print(
        "TEMPLATE VALIDATION PASSED: "
        f"{template_path.name} has {len(template['Resources'])} resources, "
        "single isolated stack, required tags, scoped SGs/IAM, bounded ECR/logs, teardown-safe data stores."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
