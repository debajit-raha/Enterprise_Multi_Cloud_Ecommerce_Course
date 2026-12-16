#!/usr/bin/env bash
# Reference 47 read-only AWS Console/CLI verification helper.
# HUMAN-RUN ONLY after approved deployment of references 44/45/46.
# It never runs Terraform, never changes/deletes resources and never prints secret values.
set -uo pipefail

PROFILE="${AWS_PROFILE:-}"
REGION="${AWS_REGION:-}"
EXPECTED_ACCOUNT_ID="${EXPECTED_ACCOUNT_ID:-}"
REGION="${REGION:-us-east-1}"

if [[ -z "$PROFILE" || -z "$EXPECTED_ACCOUNT_ID" ]]; then
  echo "Usage: AWS_PROFILE=<sso-profile> AWS_REGION=<region> EXPECTED_ACCOUNT_ID=<12-digit-approved-account> $0" >&2
  exit 2
fi
if ! [[ "$EXPECTED_ACCOUNT_ID" =~ ^[0-9]{12}$ ]]; then
  echo "EXPECTED_ACCOUNT_ID must be 12 digits" >&2
  exit 2
fi

aws_ro() {
  aws --profile "$PROFILE" --region "$REGION" --no-cli-pager "$@"
}

section() {
  echo
  echo "=================================================================="
  echo "$1"
  echo "=================================================================="
}

section "0. Identity/account guard (read-only)"
ACTUAL_ACCOUNT_ID="$(aws_ro sts get-caller-identity --query Account --output text 2>/dev/null || true)"
if [[ "$ACTUAL_ACCOUNT_ID" == "" ]]; then
  echo "ERROR: could not read caller identity. Run aws sso login --profile $PROFILE first." >&2
  exit 1
fi
if [[ "$ACTUAL_ACCOUNT_ID" != "$EXPECTED_ACCOUNT_ID" ]]; then
  echo "ERROR: account mismatch. Expected $EXPECTED_ACCOUNT_ID but profile $PROFILE is $ACTUAL_ACCOUNT_ID. Refusing to continue." >&2
  exit 1
fi
aws_ro sts get-caller-identity --query '{Account:Account,Arn:Arn,UserId:UserId}' --output table || true

STATE_BUCKET="ecommerce-bootstrap-tfstate-${EXPECTED_ACCOUNT_ID}"
echo "--- state bucket metadata: $STATE_BUCKET ---"
aws_ro s3api head-bucket --bucket "$STATE_BUCKET" >/dev/null 2>&1 && echo "STATE_BUCKET_HEAD=OK" || echo "STATE_BUCKET_HEAD=NOT_FOUND_OR_NO_ACCESS"
aws_ro s3api get-bucket-versioning --bucket "$STATE_BUCKET" --output json || true
aws_ro s3api get-bucket-encryption --bucket "$STATE_BUCKET" --output json || true
aws_ro s3api get-public-access-block --bucket "$STATE_BUCKET" --output json || true

section "1. Network: VPC, subnets, routes, security groups, endpoints, NAT/EIP, flow logs"
VPC_ID="$(aws_ro ec2 describe-vpcs --filters 'Name=tag:Name,Values=tf-aws-dev-vpc' --query 'Vpcs[0].VpcId' --output text 2>/dev/null || true)"
echo "VPC_ID=${VPC_ID:-NOT_FOUND}"
aws_ro ec2 describe-vpcs --filters 'Name=tag:Name,Values=tf-aws-dev-vpc' --query 'Vpcs[].{VpcId:VpcId,Cidr:CidrBlock,State:State,Default:IsDefault}' --output table || true
if [[ "$VPC_ID" != "" && "$VPC_ID" != "None" ]]; then
  aws_ro ec2 describe-subnets --filters "Name=vpc-id,Values=$VPC_ID" --query 'Subnets[].{Name:Tags[?Key==`Name`].Value|[0],Cidr:CidrBlock,AZ:AvailabilityZone,MapPublicIp:MapPublicIpOnLaunch,State:State}' --output table || true
  aws_ro ec2 describe-route-tables --filters "Name=vpc-id,Values=$VPC_ID" --query 'RouteTables[].{Name:Tags[?Key==`Name`].Value|[0],Routes:Routes[].{Dest:DestinationCidrBlock,GW:GatewayId,NAT:NatGatewayId,State:State}}' --output json || true
  aws_ro ec2 describe-security-groups --filters "Name=vpc-id,Values=$VPC_ID" --query 'SecurityGroups[].{Name:GroupName,Id:GroupId,Ingress:IpPermissions,Egress:IpPermissionsEgress}' --output json || true
  aws_ro ec2 describe-vpc-endpoints --filters "Name=vpc-id,Values=$VPC_ID" --query 'VpcEndpoints[].{Id:VpcEndpointId,Type:VpcEndpointType,Service:ServiceName,State:State,Subnets:SubnetIds}' --output table || true
  aws_ro ec2 describe-nat-gateways --filter "Name=vpc-id,Values=$VPC_ID" --query 'NatGateways[].{Id:NatGatewayId,State:State,Subnet:SubnetId,PublicIp:NatGatewayAddresses[0].PublicIp}' --output table || true
  aws_ro ec2 describe-flow-logs --filter "Name=resource-id,Values=$VPC_ID" --query 'FlowLogs[].{Id:FlowLogId,Status:FlowLogStatus,Traffic:TrafficType,LogGroup:LogGroupName}' --output table || true
fi
aws_ro ec2 describe-addresses --query 'Addresses[].{PublicIp:PublicIp,AllocationId:AllocationId,AssociationId:AssociationId}' --output table || true

section "2. ECR repositories and latest image metadata"
for svc in catalog order inventory payment invoice audit notification analytics; do
  echo "--- tf-aws-dev/$svc ---"
  aws_ro ecr describe-repositories --repository-names "tf-aws-dev/$svc" --query 'repositories[].{Name:repositoryName,Uri:repositoryUri,TagMutability:imageTagMutability,ScanOnPush:imageScanningConfiguration.scanOnPush,Encryption:encryptionConfiguration.encryptionType}' --output table || true
  aws_ro ecr describe-images --repository-name "tf-aws-dev/$svc" --query 'max_by(imageDetails, &imagePushedAt).{Tags:imageTags,Digest:imageDigest,PushedAt:imagePushedAt,SizeMB:imageSizeInBytes}' --output json || true
done

section "3. ECS cluster, services, tasks and log streams"
aws_ro ecs describe-clusters --clusters tf-aws-dev-cluster --query 'clusters[].{Name:clusterName,Status:status,Arn:clusterArn,Settings:settings}' --output table || true
aws_ro ecs list-services --cluster tf-aws-dev-cluster --output table || true
aws_ro ecs describe-services --cluster tf-aws-dev-cluster --services catalog order inventory payment invoice audit notification analytics --query 'services[].{Name:serviceName,Status:status,Desired:desiredCount,Running:runningCount,Pending:pendingCount,TaskDefinition:taskDefinition,LaunchType:launchType}' --output table || true
aws_ro ecs list-tasks --cluster tf-aws-dev-cluster --output table || true
for svc in catalog order inventory payment invoice audit notification analytics; do
  echo "--- log group /aws/ecs/tf-aws-dev/$svc ---"
  aws_ro logs describe-log-streams --log-group-name "/aws/ecs/tf-aws-dev/$svc" --order-by LastEventTime --descending --max-items 3 --query 'logStreams[].{Stream:logStreamName,LastEvent:lastEventTimestamp,StoredBytes:storedBytes}' --output table || true
done

section "4. ALB, target groups and target health"
aws_ro elbv2 describe-load-balancers --query "LoadBalancers[?starts_with(LoadBalancerName, 'tf-aws-dev')].{Name:LoadBalancerName,Scheme:Scheme,Type:Type,DNS:DNSName,State:State.Code,Vpc:VpcId}" --output table || true
aws_ro elbv2 describe-target-groups --query "TargetGroups[?starts_with(TargetGroupName, 'tf-aws-dev')].{Name:TargetGroupName,Port:Port,Protocol:Protocol,TargetType:TargetType,HealthPath:HealthCheckPath,HealthyThreshold:HealthyThresholdCount,UnhealthyThreshold:UnhealthyThresholdCount}" --output table || true
for tg in $(aws_ro elbv2 describe-target-groups --query "TargetGroups[?starts_with(TargetGroupName, 'tf-aws-dev')].TargetGroupArn" --output text 2>/dev/null || true); do
  echo "--- target health $tg ---"
  aws_ro elbv2 describe-target-health --target-group-arn "$tg" --query 'TargetHealthDescriptions[].{Target:Target.Id,Port:Target.Port,State:TargetHealth.State,Reason:TargetHealth.Reason,Description:TargetHealth.Description}' --output table || true
done

section "5. RDS PostgreSQL"
aws_ro rds describe-db-instances --db-instance-identifier tf-aws-dev-postgres --query 'DBInstances[].{Id:DBInstanceIdentifier,Class:DBInstanceClass,Engine:Engine,Version:EngineVersion,Status:DBInstanceStatus,Public:PubliclyAccessible,Encrypted:StorageEncrypted,KmsKey:KmsKeyId,MultiAZ:MultiAZ,BackupDays:BackupRetentionPeriod,DeletionProtection:DeletionProtection,Endpoint:Endpoint.Address,Port:Endpoint.Port,MasterSecretArn:MasterUserSecret.SecretArn}' --output table || true

section "6. DynamoDB catalog table"
aws_ro dynamodb describe-table --table-name tf-aws-dev-catalog --query 'Table.{Name:TableName,Status:TableStatus,Billing:BillingModeSummary.BillingMode,Keys:KeySchema,GSI:GlobalSecondaryIndexes[].IndexName,StreamEnabled:StreamSpecification.StreamEnabled,StreamView:StreamSpecification.StreamViewType,SSE:SSEDescription.Status}' --output json || true
aws_ro dynamodb describe-continuous-backups --table-name tf-aws-dev-catalog --query 'ContinuousBackupsDescription.PointInTimeRecoveryDescription.{Status:PointInTimeRecoveryStatus,Earliest:PointInTimeRecoveryAvailableTime}' --output table || true

section "7. S3 buckets metadata (read-only; no object dumps)"
for bucket in "tf-aws-dev-invoice-documents-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-audit-archive-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-flink-checkpoints-${EXPECTED_ACCOUNT_ID}" "tf-aws-dev-alb-logs-${EXPECTED_ACCOUNT_ID}"; do
  echo "--- $bucket ---"
  aws_ro s3api head-bucket --bucket "$bucket" >/dev/null 2>&1 && echo "HEAD_BUCKET=OK" || echo "HEAD_BUCKET=NOT_FOUND_OR_NO_ACCESS"
  aws_ro s3api get-bucket-versioning --bucket "$bucket" --output json || true
  aws_ro s3api get-bucket-encryption --bucket "$bucket" --output json || true
  aws_ro s3api get-public-access-block --bucket "$bucket" --output json || true
  aws_ro s3api get-bucket-lifecycle-configuration --bucket "$bucket" --output json || true
done

section "8. KMS platform key and aliases"
aws_ro kms describe-key --key-id alias/tf-aws-dev-platform --query 'KeyMetadata.{KeyId:KeyId,Arn:Arn,Enabled:Enabled,Description:Description,KeyState:KeyState,DeletionDate:DeletionDate}' --output table || true
KMS_KEY_ID="$(aws_ro kms describe-key --key-id alias/tf-aws-dev-platform --query 'KeyMetadata.KeyId' --output text 2>/dev/null || true)"
if [[ "$KMS_KEY_ID" != "" && "$KMS_KEY_ID" != "None" ]]; then
  aws_ro kms get-key-rotation-status --key-id "$KMS_KEY_ID" --output table || true
fi
aws_ro kms list-aliases --query "Aliases[?starts_with(AliasName, 'alias/tf-aws-dev')].{Alias:AliasName,Target:TargetKeyId}" --output table || true

section "9. Secrets Manager metadata (never prints secret values)"
for secret in tf-aws-dev/payment-webhook-secret tf-aws-dev/notification-receipt-secret; do
  aws_ro secretsmanager describe-secret --secret-id "$secret" --query '{Name:Name,ARN:ARN,KmsKeyId:KmsKeyId,RotationEnabled:RotationEnabled,DeletedDate:DeletedDate}' --output table || true
done

section "10. API Gateway HTTP API, VPC link, authorizer, routes, stage"
API_ID="$(aws_ro apigatewayv2 get-apis --query "Items[?Name=='tf-aws-dev-edge-http-api'].ApiId | [0]" --output text 2>/dev/null || true)"
echo "API_ID=${API_ID:-NOT_ENABLED}"
if [[ "$API_ID" != "" && "$API_ID" != "None" ]]; then
  aws_ro apigatewayv2 get-api --api-id "$API_ID" --query '{Id:ApiId,Name:Name,Protocol:ProtocolType,Endpoint:ApiEndpoint}' --output table || true
  aws_ro apigatewayv2 get-vpc-links --query "Items[?Name=='tf-aws-dev-edge-vpc-link'].{Id:VpcLinkId,Name:Name,Status:VpcLinkStatus,Subnets:SubnetIds,SecurityGroups:SecurityGroupIds}" --output table || true
  aws_ro apigatewayv2 get-authorizers --api-id "$API_ID" --query 'Items[].{Name:Name,Type:AuthorizerType,Issuer:JwtConfiguration.Issuer,Audience:JwtConfiguration.Audience}' --output table || true
  aws_ro apigatewayv2 get-routes --api-id "$API_ID" --query 'Items[].{Route:RouteKey,Auth:AuthorizationType,Authorizer:AuthorizerId,Target:Target}' --output table || true
  aws_ro apigatewayv2 get-stages --api-id "$API_ID" --query 'Items[].{Stage:StageName,AutoDeploy:AutoDeploy,ThrottleRate:DefaultRouteSettings.ThrottlingRateLimit,ThrottleBurst:DefaultRouteSettings.ThrottlingBurstLimit,AccessLog:AccessLogSettings.DestinationArn}' --output table || true
fi

section "11. WAF, CloudFront and ACM (only if edge/CloudFront enabled)"
aws_ro wafv2 list-web-acls --scope REGIONAL --query "WebACLs[?Name=='tf-aws-dev-edge-waf'].{Name:Name,Id:Id,Arn:ARN}" --output table || true
aws_ro cloudfront list-distributions --query 'DistributionList.Items[].{Id:Id,Domain:DomainName,Status:Status,Enabled:Enabled,Comment:Comment,PriceClass:PriceClass}' --output table || true
aws_ro acm list-certificates --query 'CertificateSummaryList[].{Domain:DomainName,Status:Status,Arn:CertificateArn}' --output table || true
aws_ro route53 list-hosted-zones --query 'HostedZones[].{Name:Name,Id:Id,Private:Config.PrivateZone}' --output table || true

section "12. CloudWatch alarms, dashboard, metric filters, SNS"
aws_ro cloudwatch describe-alarms --alarm-name-prefix tf-aws-dev --query 'MetricAlarms[].{Name:AlarmName,State:StateValue,Metric:MetricName,Namespace:Namespace,Threshold:Threshold}' --output table || true
aws_ro cloudwatch get-dashboard --dashboard-name tf-aws-dev-runtime --query 'DashboardName' --output text 2>/dev/null || echo "DASHBOARD=NOT_FOUND"
aws_ro sns list-topics --query "Topics[?contains(TopicArn, 'tf-aws-dev-runtime-alarms')].TopicArn" --output table || true
aws_ro logs describe-metric-filters --log-group-name /aws/ecs/tf-aws-dev/catalog --query 'metricFilters[].{Name:filterName,Pattern:filterPattern}' --output table || true

section "13. Budgets and Cost Explorer (read-only; Cost Explorer may not be enabled)"
aws_ro budgets describe-budgets --account-id "$EXPECTED_ACCOUNT_ID" --query 'Budgets[].{Name:BudgetName,Limit:BudgetLimit.Amount,Unit:BudgetLimit.Unit,TimeUnit:TimeUnit}' --output table || true
START_DATE="$(date -u -v-7d +%Y-%m-%d 2>/dev/null || date -u -d '7 days ago' +%Y-%m-%d)"
END_DATE="$(date -u +%Y-%m-%d)"
aws_ro ce get-cost-and-usage --time-period "Start=$START_DATE,End=$END_DATE" --granularity DAILY --metrics UnblendedCost --query 'ResultsByTime[].{Start:TimePeriod.Start,Amount:Total.UnblendedCost.Amount,Unit:Total.UnblendedCost.Unit}' --output table || true

section "DONE — read-only checks complete; fill evidence-template.md and verify no unexpected billable resources remain"
echo "Reminder: this script made no changes. Teardown/destroy is reference 52 only after separate approval."
