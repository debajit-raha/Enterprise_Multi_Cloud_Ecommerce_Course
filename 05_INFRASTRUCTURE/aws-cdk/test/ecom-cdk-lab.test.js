'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const cdk = require('aws-cdk-lib');
const { Template } = require('aws-cdk-lib/assertions');
const { EcomCdkLabStack } = require('../dist/stacks/ecom-cdk-lab-stack');
const { resolveLabConfig } = require('../dist/stacks/lab-config');

const SNAPSHOT_PATH = path.join(__dirname, '__snapshots__', 'ecom-cdk-lab.template.snapshot.json');

function buildStack(envOverrides = {}) {
  const app = new cdk.App();
  const labConfig = resolveLabConfig({ CDK_LAB_ENV: 'aws-cdk-lab', ...envOverrides });
  const stack = new EcomCdkLabStack(app, labConfig.stackName, { labConfig });
  const template = Template.fromStack(stack);
  return { app, stack, labConfig, template, json: template.toJSON() };
}

function resourcesByType(json, type) {
  return Object.entries(json.Resources)
    .filter(([, resource]) => resource.Type === type)
    .map(([logicalId, resource]) => ({ logicalId, ...resource }));
}

function onlyResource(json, type, predicate = () => true) {
  const matches = resourcesByType(json, type).filter(predicate);
  assert.equal(matches.length, 1, `expected exactly one ${type}, found ${matches.length}`);
  return matches[0];
}

function tagsOf(resource) {
  const tags = resource.Properties && resource.Properties.Tags;
  assert.ok(Array.isArray(tags), `expected Tags on ${resource.logicalId}`);
  return Object.fromEntries(tags.map((tag) => [tag.Key, tag.Value]));
}

function policyStatements(json) {
  const statements = [];
  for (const policyResource of resourcesByType(json, 'AWS::IAM::Policy')) {
    statements.push(...policyResource.Properties.PolicyDocument.Statement);
  }
  for (const role of resourcesByType(json, 'AWS::IAM::Role')) {
    for (const policy of role.Properties.Policies || []) {
      statements.push(...policy.PolicyDocument.Statement);
    }
  }
  return statements;
}

const DEFAULT = buildStack();

test('lab config defaults, tags and fail-closed validation', () => {
  const config = resolveLabConfig({});
  assert.equal(config.envName, 'aws-cdk-lab');
  assert.equal(config.prefix, 'cdk-aws-cdk-lab');
  assert.equal(config.stackName, 'EcomCdkLab-aws-cdk-lab');
  assert.equal(config.imageTag, 'latest');
  assert.equal(config.oauthIssuerUri, 'https://issuer.invalid/realms/ecommerce');
  assert.equal(config.desiredCount, 1);
  assert.equal(resolveLabConfig({ CDK_LAB_DESIRED_COUNT: '0' }).desiredCount, 0);
  assert.deepEqual(config.tags, {
    env: 'aws-cdk-lab',
    owner: 'course-platform',
    purpose: 'ecommerce-platform-aws-cdk-lab',
    expiry: '2026-12-31',
    'iac-owner': 'cdk',
    'data-class': 'synthetic',
    'cost-center': 'ecom-course',
  });

  assert.throws(() => resolveLabConfig({ CDK_LAB_ENV: 'aws-dev' }), /must be one of/);
  assert.throws(() => resolveLabConfig({ CDK_CATALOG_IMAGE_TAG: 'bad tag' }), /valid ECR tag/);
  assert.throws(() => resolveLabConfig({ CDK_OAUTH_ISSUER_URI: 'http://auth.example.com' }), /https/);
  assert.throws(() => resolveLabConfig({ CDK_OAUTH_ISSUER_URI: 'https://localhost:8443/realms/x' }), /localhost/);
  assert.throws(() => resolveLabConfig({ CDK_OAUTH_ISSUER_URI: 'https://127.0.0.1/realms/x' }), /localhost/);
  assert.throws(() => resolveLabConfig({ CDK_LAB_EXPIRY: 'soon' }), /YYYY-MM-DD/);
  assert.throws(() => resolveLabConfig({ CDK_LAB_DESIRED_COUNT: '2' }), /must be 0 or 1/);
  assert.throws(() => resolveLabConfig({ CDK_LAB_DESIRED_COUNT: '-1' }), /must be 0 or 1/);
  assert.throws(() => resolveLabConfig({ CDK_LAB_DESIRED_COUNT: 'one' }), /must be 0 or 1/);
});

test('overrides flow into image tag, issuer, bootstrap desired count and tags without changing stack ownership', () => {
  const { json } = buildStack({
    CDK_CATALOG_IMAGE_TAG: 'sha-1234abcd',
    CDK_OAUTH_ISSUER_URI: 'https://auth.example.com/realms/ecommerce',
    CDK_LAB_EXPIRY: '2026-12-20',
    CDK_LAB_DESIRED_COUNT: '0',
  });
  const serviceForBootstrap = onlyResource(json, 'AWS::ECS::Service');
  assert.equal(serviceForBootstrap.Properties.DesiredCount, 0);
  const taskDefinition = onlyResource(json, 'AWS::ECS::TaskDefinition');
  const container = taskDefinition.Properties.ContainerDefinitions[0];
  assert.ok(JSON.stringify(container.Image).includes('sha-1234abcd'));
  const env = Object.fromEntries(container.Environment.map((entry) => [entry.Name, entry.Value]));
  assert.equal(env.OAUTH_ISSUER_URI, 'https://auth.example.com/realms/ecommerce');
  const vpc = onlyResource(json, 'AWS::EC2::VPC');
  assert.equal(tagsOf(vpc).expiry, '2026-12-20');
  assert.equal(tagsOf(vpc)['iac-owner'], 'cdk');
});

test('single isolated ADR-0010 stack with only allowed resource types', () => {
  const allowedTypes = new Set([
    'AWS::CloudWatch::Alarm',
    'AWS::DynamoDB::Table',
    'AWS::EC2::EIP',
    'AWS::EC2::InternetGateway',
    'AWS::EC2::NatGateway',
    'AWS::EC2::Route',
    'AWS::EC2::RouteTable',
    'AWS::EC2::SecurityGroup',
    'AWS::EC2::SecurityGroupEgress',
    'AWS::EC2::SecurityGroupIngress',
    'AWS::EC2::Subnet',
    'AWS::EC2::SubnetRouteTableAssociation',
    'AWS::EC2::VPC',
    'AWS::EC2::VPCEndpoint',
    'AWS::EC2::VPCGatewayAttachment',
    'AWS::ECR::Repository',
    'AWS::ECS::Cluster',
    'AWS::ECS::ClusterCapacityProviderAssociations',
    'AWS::ECS::Service',
    'AWS::ECS::TaskDefinition',
    'AWS::ElasticLoadBalancingV2::Listener',
    'AWS::ElasticLoadBalancingV2::LoadBalancer',
    'AWS::ElasticLoadBalancingV2::TargetGroup',
    'AWS::IAM::Policy',
    'AWS::IAM::Role',
    'AWS::Logs::LogGroup',
    'AWS::Logs::MetricFilter',
  ]);
  const actualTypes = new Set(Object.values(DEFAULT.json.Resources).map((resource) => resource.Type));
  assert.deepEqual([...actualTypes].sort(), [...allowedTypes].sort());

  const serialized = JSON.stringify(DEFAULT.json);
  assert.ok(!serialized.includes('tf-'));
  assert.ok(!serialized.includes('"Value":"terraform"'));
  assert.ok(!serialized.includes('10.20.'));

  assert.equal(Object.keys(DEFAULT.json.Resources).length, 42);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::EC2::VPC').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::EC2::Subnet').length, 4);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::EC2::NatGateway').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ECR::Repository').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ECS::Cluster').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ECS::TaskDefinition').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ECS::Service').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::LoadBalancer').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::Listener').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::TargetGroup').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::DynamoDB::Table').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::Logs::LogGroup').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::Logs::MetricFilter').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::CloudWatch::Alarm').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::IAM::Role').length, 2);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::IAM::Policy').length, 1);
  assert.equal(resourcesByType(DEFAULT.json, 'AWS::EC2::VPCEndpoint').length, 2);
  for (const forbidden of [
    'AWS::MSK::Cluster',
    'AWS::S3::Bucket',
    'AWS::RDS::DBInstance',
    'AWS::SNS::Topic',
    'AWS::SQS::Queue',
    'AWS::ApiGateway::RestApi',
    'AWS::ApiGatewayV2::Api',
    'AWS::XRay::Group',
    'AWS::KMS::Key',
    'AWS::SecretsManager::Secret',
    'AWS::CloudFormation::Stack',
  ]) {
    assert.equal(resourcesByType(DEFAULT.json, forbidden).length, 0, `${forbidden} must not exist`);
  }
});

test('VPC, two-AZ subnets, NAT, gateway endpoints and security groups are isolated', () => {
  const vpc = onlyResource(DEFAULT.json, 'AWS::EC2::VPC');
  assert.equal(vpc.Properties.CidrBlock, '10.42.0.0/16');
  assert.equal(vpc.Properties.EnableDnsHostnames, true);
  assert.equal(vpc.Properties.EnableDnsSupport, true);
  assert.equal(tagsOf(vpc).Name, 'cdk-aws-cdk-lab-vpc');
  assert.deepEqual(tagsOf(vpc), {
    'cost-center': 'ecom-course',
    'data-class': 'synthetic',
    env: 'aws-cdk-lab',
    expiry: '2026-12-31',
    'iac-owner': 'cdk',
    Name: 'cdk-aws-cdk-lab-vpc',
    owner: 'course-platform',
    purpose: 'ecommerce-platform-aws-cdk-lab',
  });

  const subnets = resourcesByType(DEFAULT.json, 'AWS::EC2::Subnet');
  assert.equal(subnets.length, 4);
  for (const subnet of subnets) {
    assert.equal(subnet.Properties.MapPublicIpOnLaunch, false);
    assert.ok(subnet.Properties.CidrBlock.startsWith('10.42.'));
    const az = subnet.Properties.AvailabilityZone['Fn::Select'][0];
    assert.ok(az === 0 || az === 1);
    assert.equal(tagsOf(subnet)['iac-owner'], 'cdk');
  }
  assert.equal(subnets.filter((subnet) => tagsOf(subnet)['aws-cdk:subnet-type'] === 'Public').length, 2);
  assert.equal(subnets.filter((subnet) => tagsOf(subnet)['aws-cdk:subnet-type'] === 'Private').length, 2);

  const endpoints = resourcesByType(DEFAULT.json, 'AWS::EC2::VPCEndpoint');
  assert.equal(endpoints.length, 2);
  for (const endpoint of endpoints) {
    assert.equal(endpoint.Properties.VpcEndpointType, 'Gateway');
    assert.equal(endpoint.Properties.RouteTableIds.length, 2);
  }
  const endpointServices = endpoints.map((endpoint) =>
    JSON.stringify(endpoint.Properties.ServiceName));
  assert.ok(endpointServices.some((service) => service.includes('.dynamodb')));
  assert.ok(endpointServices.some((service) => service.includes('.s3')));

  const albSg = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroup', (res) =>
    res.Properties.GroupName === 'cdk-aws-cdk-lab-alb-sg');
  assert.equal(albSg.Properties.SecurityGroupIngress.length, 1);
  assert.equal(albSg.Properties.SecurityGroupIngress[0].FromPort, 80);
  assert.equal(albSg.Properties.SecurityGroupIngress[0].ToPort, 80);
  assert.equal(albSg.Properties.SecurityGroupIngress[0].CidrIp, '0.0.0.0/0');
  assert.equal(albSg.Properties.SecurityGroupEgress, undefined);

  const serviceSg = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroup', (res) =>
    res.Properties.GroupName === 'cdk-aws-cdk-lab-catalog-sg');
  assert.equal(serviceSg.Properties.SecurityGroupIngress, undefined);
  assert.equal(serviceSg.Properties.SecurityGroupEgress.length, 3);
  const egress = serviceSg.Properties.SecurityGroupEgress;
  assert.ok(egress.some((rule) => rule.IpProtocol === 'tcp' && rule.FromPort === 443 && rule.ToPort === 443 && rule.CidrIp === '0.0.0.0/0'));
  assert.ok(egress.some((rule) => rule.IpProtocol === 'udp' && rule.FromPort === 53 && rule.CidrIp === '10.42.0.0/16'));
  assert.ok(egress.some((rule) => rule.IpProtocol === 'tcp' && rule.FromPort === 53 && rule.CidrIp === '10.42.0.0/16'));
  assert.ok(!egress.some((rule) => rule.IpProtocol === '-1'));

  const albEgress = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroupEgress');
  assert.equal(albEgress.Properties.FromPort, 8080);
  assert.equal(albEgress.Properties.ToPort, 8080);
  assert.deepEqual(albEgress.Properties.DestinationSecurityGroupId, {
    'Fn::GetAtt': [serviceSg.logicalId, 'GroupId'],
  });
  assert.deepEqual(albEgress.Properties.GroupId, {
    'Fn::GetAtt': [albSg.logicalId, 'GroupId'],
  });

  const serviceIngress = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroupIngress');
  assert.equal(serviceIngress.Properties.FromPort, 8080);
  assert.equal(serviceIngress.Properties.ToPort, 8080);
  assert.equal(serviceIngress.Properties.CidrIp, undefined);
  assert.deepEqual(serviceIngress.Properties.SourceSecurityGroupId, {
    'Fn::GetAtt': [albSg.logicalId, 'GroupId'],
  });
  assert.deepEqual(serviceIngress.Properties.GroupId, {
    'Fn::GetAtt': [serviceSg.logicalId, 'GroupId'],
  });
});

test('ECR repository is immutable, scanned, lifecycle-bounded and deletable', () => {
  const repository = onlyResource(DEFAULT.json, 'AWS::ECR::Repository');
  assert.equal(repository.Properties.RepositoryName, 'cdk-aws-cdk-lab-catalog');
  assert.equal(repository.Properties.ImageScanningConfiguration.ScanOnPush, true);
  assert.equal(repository.Properties.ImageTagMutability, 'IMMUTABLE');
  assert.equal(repository.Properties.EmptyOnDelete, true);
  assert.equal(repository.DeletionPolicy, 'Delete');
  assert.equal(repository.UpdateReplacePolicy, 'Delete');
  assert.equal(tagsOf(repository)['iac-owner'], 'cdk');

  const lifecycle = JSON.parse(repository.Properties.LifecyclePolicy.LifecyclePolicyText);
  assert.equal(lifecycle.rules.length, 2);
  const untaggedRule = lifecycle.rules.find((rule) => rule.selection.tagStatus === 'untagged');
  assert.equal(untaggedRule.selection.countType, 'sinceImagePushed');
  assert.equal(untaggedRule.selection.countNumber, 7);
  assert.equal(untaggedRule.selection.countUnit, 'days');
  const anyRule = lifecycle.rules.find((rule) => rule.selection.tagStatus === 'any');
  assert.equal(anyRule.selection.countType, 'imageCountMoreThan');
  assert.equal(anyRule.selection.countNumber, 5);
  assert.ok(anyRule.rulePriority > untaggedRule.rulePriority);
});

test('DynamoDB catalogue table matches the service schema and stays destroyable', () => {
  const table = onlyResource(DEFAULT.json, 'AWS::DynamoDB::Table');
  assert.equal(table.Properties.TableName, 'cdk-aws-cdk-lab-catalog-table');
  assert.equal(table.Properties.BillingMode, 'PAY_PER_REQUEST');
  assert.equal(table.Properties.DeletionProtectionEnabled, false);
  assert.equal(table.DeletionPolicy, 'Delete');
  assert.equal(table.UpdateReplacePolicy, 'Delete');
  assert.equal(table.Properties.SSESpecification.SSEEnabled, true);
  assert.equal(table.Properties.PointInTimeRecoverySpecification.PointInTimeRecoveryEnabled, true);
  assert.equal(table.Properties.StreamSpecification.StreamViewType, 'NEW_AND_OLD_IMAGES');
  assert.deepEqual(table.Properties.KeySchema, [
    { AttributeName: 'PK', KeyType: 'HASH' },
    { AttributeName: 'SK', KeyType: 'RANGE' },
  ]);
  assert.deepEqual(
    table.Properties.AttributeDefinitions.map((attribute) => `${attribute.AttributeName}:${attribute.AttributeType}`).sort(),
    ['GSI1PK:S', 'GSI1SK:S', 'PK:S', 'SK:S'],
  );
  assert.equal(table.Properties.GlobalSecondaryIndexes.length, 1);
  const gsi = table.Properties.GlobalSecondaryIndexes[0];
  assert.equal(gsi.IndexName, 'GSI1');
  assert.equal(gsi.Projection.ProjectionType, 'ALL');
  assert.deepEqual(gsi.KeySchema, [
    { AttributeName: 'GSI1PK', KeyType: 'HASH' },
    { AttributeName: 'GSI1SK', KeyType: 'RANGE' },
  ]);
  assert.equal(tagsOf(table)['iac-owner'], 'cdk');
});

test('log group, ERROR metric filter and single alarm have no notification topic', () => {
  const logGroup = onlyResource(DEFAULT.json, 'AWS::Logs::LogGroup');
  assert.equal(logGroup.Properties.LogGroupName, '/aws/ecs/cdk-aws-cdk-lab/catalog-service');
  assert.equal(logGroup.Properties.RetentionInDays, 7);
  assert.equal(logGroup.DeletionPolicy, 'Delete');
  assert.equal(logGroup.UpdateReplacePolicy, 'Delete');
  assert.equal(tagsOf(logGroup)['iac-owner'], 'cdk');

  const filter = onlyResource(DEFAULT.json, 'AWS::Logs::MetricFilter');
  assert.equal(filter.Properties.FilterPattern, 'ERROR');
  assert.deepEqual(filter.Properties.LogGroupName, { Ref: logGroup.logicalId });
  assert.deepEqual(filter.Properties.MetricTransformations, [
    {
      DefaultValue: 0,
      MetricName: 'catalog-service-errors',
      MetricNamespace: 'Ecommerce/Logs',
      MetricValue: '1',
      Unit: 'Count',
    },
  ]);

  const alarm = onlyResource(DEFAULT.json, 'AWS::CloudWatch::Alarm');
  assert.equal(alarm.Properties.AlarmName, 'cdk-aws-cdk-lab-catalog-errors');
  assert.equal(alarm.Properties.Namespace, 'Ecommerce/Logs');
  assert.equal(alarm.Properties.MetricName, 'catalog-service-errors');
  assert.equal(alarm.Properties.Statistic, 'Sum');
  assert.equal(alarm.Properties.Period, 300);
  assert.equal(alarm.Properties.EvaluationPeriods, 1);
  assert.equal(alarm.Properties.Threshold, 1);
  assert.equal(alarm.Properties.ComparisonOperator, 'GreaterThanOrEqualToThreshold');
  assert.equal(alarm.Properties.TreatMissingData, 'notBreaching');
  assert.equal(alarm.Properties.AlarmActions, undefined);
  assert.equal(alarm.Properties.OKActions, undefined);
  assert.equal(tagsOf(alarm)['iac-owner'], 'cdk');
});

test('IAM roles use explicit scoped policies with only the unavoidable ECR auth-token wildcard', () => {
  const roles = resourcesByType(DEFAULT.json, 'AWS::IAM::Role');
  assert.equal(roles.length, 2);
  const executionRole = onlyResource(DEFAULT.json, 'AWS::IAM::Role', (res) =>
    res.Properties.RoleName === 'cdk-aws-cdk-lab-catalog-execution-role');
  const taskRole = onlyResource(DEFAULT.json, 'AWS::IAM::Role', (res) =>
    res.Properties.RoleName === 'cdk-aws-cdk-lab-catalog-task-role');
  for (const role of [executionRole, taskRole]) {
    assert.equal(role.Properties.ManagedPolicyArns, undefined);
    assert.deepEqual(role.Properties.AssumeRolePolicyDocument.Statement, [
      {
        Action: 'sts:AssumeRole',
        Effect: 'Allow',
        Principal: { Service: 'ecs-tasks.amazonaws.com' },
      },
    ]);
    assert.equal(tagsOf(role)['iac-owner'], 'cdk');
  }

  const statements = policyStatements(DEFAULT.json);
  assert.equal(statements.length, 4);

  const allActions = [];
  for (const statement of statements) {
    assert.equal(statement.Effect, 'Allow');
    assert.equal(statement.NotAction, undefined);
    const actions = Array.isArray(statement.Action) ? statement.Action : [statement.Action];
    allActions.push(...actions);
    for (const action of actions) {
      assert.ok(!action.includes('*'), `wildcard action forbidden: ${action}`);
      assert.notEqual(action, '*');
    }
    const resources = Array.isArray(statement.Resource) ? statement.Resource : [statement.Resource];
    const isAuthToken = actions.length === 1 && actions[0] === 'ecr:GetAuthorizationToken';
    if (resources.some((resource) => resource === '*')) {
      assert.ok(isAuthToken, 'only ecr:GetAuthorizationToken may use Resource *');
      assert.deepEqual(resources, ['*']);
    }
  }
  assert.deepEqual(allActions.sort(), [
    'dynamodb:ConditionCheckItem',
    'dynamodb:DeleteItem',
    'dynamodb:DescribeTable',
    'dynamodb:GetItem',
    'dynamodb:PutItem',
    'dynamodb:Query',
    'dynamodb:Scan',
    'dynamodb:TransactGetItems',
    'dynamodb:TransactWriteItems',
    'dynamodb:UpdateItem',
    'ecr:BatchCheckLayerAvailability',
    'ecr:BatchGetImage',
    'ecr:GetAuthorizationToken',
    'ecr:GetDownloadUrlForLayer',
    'logs:CreateLogStream',
    'logs:PutLogEvents',
  ]);

  const taskStatement = taskRole.Properties.Policies[0].PolicyDocument.Statement[0];
  assert.equal(taskRole.Properties.Policies.length, 1);
  assert.equal(taskStatement.Sid, 'CatalogDynamoDbAccess');
  assert.equal(taskRole.Properties.Policies[0].PolicyName, 'CatalogDynamoDbAccess');
  assert.equal(taskStatement.Resource.length, 2);
  assert.deepEqual(taskStatement.Resource[0], {
    'Fn::GetAtt': [onlyResource(DEFAULT.json, 'AWS::DynamoDB::Table').logicalId, 'Arn'],
  });
  const indexArn = JSON.stringify(taskStatement.Resource[1]);
  assert.ok(indexArn.includes('CatalogTable'));
  assert.ok(indexArn.includes('/index/*'));
  assert.ok(!JSON.stringify(taskStatement.Resource).includes('"*"'));
});

test('ECS cluster, task definition, catalogue container env and service are scoped', () => {
  const cluster = onlyResource(DEFAULT.json, 'AWS::ECS::Cluster');
  assert.equal(cluster.Properties.ClusterName, 'cdk-aws-cdk-lab-cluster');
  assert.deepEqual(cluster.Properties.ClusterSettings, [
    { Name: 'containerInsights', Value: 'enabled' },
  ]);
  const capacityProvider = onlyResource(DEFAULT.json, 'AWS::ECS::ClusterCapacityProviderAssociations');
  assert.deepEqual(capacityProvider.Properties.CapacityProviders, ['FARGATE', 'FARGATE_SPOT']);
  assert.deepEqual(capacityProvider.Properties.Cluster, { Ref: cluster.logicalId });

  const taskDefinition = onlyResource(DEFAULT.json, 'AWS::ECS::TaskDefinition');
  assert.equal(taskDefinition.Properties.Family, 'cdk-aws-cdk-lab-catalog');
  assert.equal(taskDefinition.Properties.Cpu, '512');
  assert.equal(taskDefinition.Properties.Memory, '1024');
  assert.equal(taskDefinition.Properties.NetworkMode, 'awsvpc');
  assert.deepEqual(taskDefinition.Properties.RequiresCompatibilities, ['FARGATE']);
  assert.deepEqual(taskDefinition.Properties.RuntimePlatform, {
    CpuArchitecture: 'X86_64',
    OperatingSystemFamily: 'LINUX',
  });
  const executionRole = onlyResource(DEFAULT.json, 'AWS::IAM::Role', (res) =>
    res.Properties.RoleName === 'cdk-aws-cdk-lab-catalog-execution-role');
  const taskRole = onlyResource(DEFAULT.json, 'AWS::IAM::Role', (res) =>
    res.Properties.RoleName === 'cdk-aws-cdk-lab-catalog-task-role');
  assert.deepEqual(taskDefinition.Properties.ExecutionRoleArn, {
    'Fn::GetAtt': [executionRole.logicalId, 'Arn'],
  });
  assert.deepEqual(taskDefinition.Properties.TaskRoleArn, {
    'Fn::GetAtt': [taskRole.logicalId, 'Arn'],
  });

  const containers = taskDefinition.Properties.ContainerDefinitions;
  assert.equal(containers.length, 1);
  const container = containers[0];
  assert.equal(container.Name, 'catalog-service');
  assert.equal(container.Essential, true);
  assert.equal(container.User, '10001');
  assert.equal(container.StopTimeout, 30);
  assert.deepEqual(container.PortMappings, [{ ContainerPort: 8080, Protocol: 'tcp' }]);
  assert.ok(JSON.stringify(container.Image).includes('CatalogRepository'));
  assert.equal(container.Image['Fn::Join'][1].slice(-1)[0], ':latest');

  assert.equal(container.LogConfiguration.LogDriver, 'awslogs');
  assert.deepEqual(container.LogConfiguration.Options, {
    'awslogs-group': { Ref: onlyResource(DEFAULT.json, 'AWS::Logs::LogGroup').logicalId },
    'awslogs-stream-prefix': 'catalog',
    'awslogs-region': { Ref: 'AWS::Region' },
    mode: 'non-blocking',
    'max-buffer-size': '26214400b',
  });

  const env = Object.fromEntries(container.Environment.map((entry) => [entry.Name, entry.Value]));
  assert.deepEqual(Object.keys(env).sort(), [
    'CATALOG_AUTO_CREATE_TABLE',
    'CATALOG_DYNAMODB_ACCESS_KEY',
    'CATALOG_DYNAMODB_ENDPOINT',
    'CATALOG_DYNAMODB_REGION',
    'CATALOG_DYNAMODB_SECRET_KEY',
    'CATALOG_TABLE_NAME',
    'ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED',
    'KAFKA_BOOTSTRAP_SERVERS',
    'OAUTH_AUDIENCE',
    'OAUTH_ISSUER_URI',
  ]);
  assert.equal(env.CATALOG_DYNAMODB_ENDPOINT.trim(), '');
  assert.equal(env.CATALOG_DYNAMODB_ACCESS_KEY.trim(), '');
  assert.equal(env.CATALOG_DYNAMODB_SECRET_KEY.trim(), '');
  assert.deepEqual(env.CATALOG_DYNAMODB_REGION, { Ref: 'AWS::Region' });
  assert.deepEqual(env.CATALOG_TABLE_NAME, {
    Ref: onlyResource(DEFAULT.json, 'AWS::DynamoDB::Table').logicalId,
  });
  assert.equal(env.CATALOG_AUTO_CREATE_TABLE, 'false');
  assert.equal(env.ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED, 'false');
  assert.equal(env.KAFKA_BOOTSTRAP_SERVERS, '127.0.0.1:19092');
  assert.equal(env.OAUTH_AUDIENCE, 'catalog-service');
  assert.equal(env.OAUTH_ISSUER_URI, 'https://issuer.invalid/realms/ecommerce');
  assert.ok(!Object.keys(env).some((name) => name.includes('catalog.events.publisher.enabled')));
  assert.ok(!Object.keys(env).some((name) => name.includes('CATALOG_EVENTS_PUBLISHER')));

  const service = onlyResource(DEFAULT.json, 'AWS::ECS::Service');
  assert.equal(service.Properties.ServiceName, 'cdk-aws-cdk-lab-catalog-service');
  assert.equal(service.Properties.LaunchType, 'FARGATE');
  assert.equal(service.Properties.DesiredCount, 1);
  assert.equal(service.Properties.EnableExecuteCommand, false);
  assert.equal(service.Properties.HealthCheckGracePeriodSeconds, 60);
  assert.equal(service.Properties.EnableECSManagedTags, true);
  assert.equal(service.Properties.PropagateTags, 'SERVICE');
  assert.deepEqual(service.Properties.DeploymentConfiguration.DeploymentCircuitBreaker, { Enable: true, Rollback: true });
  assert.equal(service.Properties.DeploymentConfiguration.MaximumPercent, 100);
  assert.equal(service.Properties.DeploymentConfiguration.MinimumHealthyPercent, 0);
  assert.equal(service.Properties.NetworkConfiguration.AwsvpcConfiguration.AssignPublicIp, 'DISABLED');
  const serviceSg = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroup', (res) =>
    res.Properties.GroupName === 'cdk-aws-cdk-lab-catalog-sg');
  assert.deepEqual(service.Properties.NetworkConfiguration.AwsvpcConfiguration.SecurityGroups, [
    { 'Fn::GetAtt': [serviceSg.logicalId, 'GroupId'] },
  ]);
  assert.equal(service.Properties.NetworkConfiguration.AwsvpcConfiguration.Subnets.length, 2);
  for (const subnetRef of service.Properties.NetworkConfiguration.AwsvpcConfiguration.Subnets) {
    assert.deepEqual(subnetRef, { Ref: subnetRef.Ref });
    const subnet = DEFAULT.json.Resources[subnetRef.Ref];
    assert.equal(subnet.Type, 'AWS::EC2::Subnet');
    assert.equal(tagsOf({ logicalId: subnetRef.Ref, ...subnet })['aws-cdk:subnet-type'], 'Private');
  }
  assert.deepEqual(service.Properties.Cluster, { Ref: cluster.logicalId });
  assert.deepEqual(service.Properties.TaskDefinition, { Ref: taskDefinition.logicalId });
  assert.equal(service.Properties.LoadBalancers.length, 1);
  assert.equal(service.Properties.LoadBalancers[0].ContainerName, 'catalog-service');
  assert.equal(service.Properties.LoadBalancers[0].ContainerPort, 8080);
});

test('ALB is public HTTP only for the lab with target health check /health/ready', () => {
  const alb = onlyResource(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::LoadBalancer');
  assert.equal(alb.Properties.Name, 'cdk-aws-cdk-lab-alb');
  assert.equal(alb.Properties.Scheme, 'internet-facing');
  assert.equal(alb.Properties.Type, 'application');
  const attributes = Object.fromEntries(alb.Properties.LoadBalancerAttributes.map((attribute) =>
    [attribute.Key, attribute.Value]));
  assert.equal(attributes['deletion_protection.enabled'], 'false');
  assert.equal(attributes['routing.http2.enabled'], 'true');
  assert.equal(attributes['idle_timeout.timeout_seconds'], '60');
  assert.equal(attributes['routing.http.drop_invalid_header_fields.enabled'], 'true');

  const albSg = onlyResource(DEFAULT.json, 'AWS::EC2::SecurityGroup', (res) =>
    res.Properties.GroupName === 'cdk-aws-cdk-lab-alb-sg');
  assert.deepEqual(alb.Properties.SecurityGroups, [
    { 'Fn::GetAtt': [albSg.logicalId, 'GroupId'] },
  ]);
  assert.equal(alb.Properties.Subnets.length, 2);
  for (const subnetRef of alb.Properties.Subnets) {
    const subnet = DEFAULT.json.Resources[subnetRef.Ref];
    assert.equal(subnet.Type, 'AWS::EC2::Subnet');
    assert.equal(tagsOf({ logicalId: subnetRef.Ref, ...subnet })['aws-cdk:subnet-type'], 'Public');
  }

  const listener = onlyResource(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::Listener');
  assert.equal(listener.Properties.Port, 80);
  assert.equal(listener.Properties.Protocol, 'HTTP');
  assert.equal(listener.Properties.Certificates, undefined);
  assert.deepEqual(listener.Properties.LoadBalancerArn, { Ref: alb.logicalId });
  const targetGroup = onlyResource(DEFAULT.json, 'AWS::ElasticLoadBalancingV2::TargetGroup');
  assert.equal(targetGroup.Properties.Name, 'cdk-aws-cdk-lab-catalog-tg');
  assert.equal(targetGroup.Properties.TargetType, 'ip');
  assert.equal(targetGroup.Properties.Protocol, 'HTTP');
  assert.equal(targetGroup.Properties.Port, 8080);
  assert.equal(targetGroup.Properties.HealthCheckPath, '/health/ready');
  assert.equal(targetGroup.Properties.HealthCheckProtocol, 'HTTP');
  assert.equal(targetGroup.Properties.HealthCheckIntervalSeconds, 15);
  assert.equal(targetGroup.Properties.HealthCheckTimeoutSeconds, 5);
  assert.equal(targetGroup.Properties.HealthyThresholdCount, 2);
  assert.equal(targetGroup.Properties.UnhealthyThresholdCount, 3);
  assert.deepEqual(listener.Properties.DefaultActions, [
    { TargetGroupArn: { Ref: targetGroup.logicalId }, Type: 'forward' },
  ]);
  const tgAttributes = Object.fromEntries(targetGroup.Properties.TargetGroupAttributes.map((attribute) =>
    [attribute.Key, attribute.Value]));
  assert.equal(tgAttributes['deregistration_delay.timeout_seconds'], '30');
  const service = onlyResource(DEFAULT.json, 'AWS::ECS::Service');
  assert.deepEqual(service.Properties.LoadBalancers[0].TargetGroupArn, { Ref: targetGroup.logicalId });
});

test('stack outputs expose only non-secret lab endpoints and identifiers', () => {
  const outputs = DEFAULT.json.Outputs;
  assert.deepEqual(Object.keys(outputs).sort(), [
    'AlbDnsName',
    'CatalogErrorAlarmName',
    'CatalogLogGroupName',
    'CatalogRepositoryUri',
    'CatalogTableName',
    'LabPrefix',
  ]);
  assert.equal(outputs.LabPrefix.Value, 'cdk-aws-cdk-lab');
  assert.equal(outputs.CatalogErrorAlarmName.Value, 'cdk-aws-cdk-lab-catalog-errors');
  assert.ok(!JSON.stringify(outputs).toLowerCase().includes('secret'));
  assert.ok(!JSON.stringify(outputs).toLowerCase().includes('password'));
});

test('snapshot matches committed CloudFormation template projection', () => {
  const actual = `${JSON.stringify(DEFAULT.json, null, 2)}\n`;
  if (process.env.UPDATE_SNAPSHOT === '1') {
    fs.mkdirSync(path.dirname(SNAPSHOT_PATH), { recursive: true });
    fs.writeFileSync(SNAPSHOT_PATH, actual, 'utf8');
    return;
  }
  assert.ok(fs.existsSync(SNAPSHOT_PATH), 'snapshot missing; run npm run snapshot:update');
  const expected = fs.readFileSync(SNAPSHOT_PATH, 'utf8');
  assert.equal(actual, expected);
});
