'use strict';

const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const cdk = require('aws-cdk-lib');
const { Template } = require('aws-cdk-lib/assertions');
const { resolveAdvancedConfig } = require('../dist/stacks/advanced-config');
const { NetworkStack } = require('../dist/stacks/network-stack');
const { EcrStack } = require('../dist/stacks/ecr-stack');
const { DataStack } = require('../dist/stacks/data-stack');
const { ComputeStack } = require('../dist/stacks/compute-stack');
const { EdgeStack } = require('../dist/stacks/edge-stack');
const { ObservabilityStack } = require('../dist/stacks/observability-stack');

const SNAPSHOT_PATH = path.join(__dirname, '__snapshots__', 'advanced-lab.template.snapshot.json');

function buildStacks(envOverrides = {}) {
  const app = new cdk.App();
  const config = resolveAdvancedConfig({ CDK_ADV_ENV: 'aws-cdk-advanced', ...envOverrides });
  const network = new NetworkStack(app, `${config.stackPrefix}-Network`, { config });
  const ecr = new EcrStack(app, `${config.stackPrefix}-Ecr`, { config });
  const data = new DataStack(app, `${config.stackPrefix}-Data`, { config });
  const compute = new ComputeStack(app, `${config.stackPrefix}-Compute`, {
    config,
    vpc: network.vpc,
    serviceSecurityGroup: network.serviceSecurityGroup,
    repositories: ecr.repositories,
    productsTable: data.productsTable,
    invoicesTable: data.invoicesTable,
    auditTable: data.auditTable,
    invoiceBucket: data.invoiceBucket,
    invoiceQueue: data.invoiceQueue,
    invoiceDlq: data.invoiceDlq,
    productEventsQueue: data.productEventsQueue,
    productEventsDlq: data.productEventsDlq,
    productFailureQueue: data.productFailureQueue,
    productFailureDlq: data.productFailureDlq,
    productEventsTopic: data.productEventsTopic,
    productFailureTopic: data.productFailureTopic,
  });
  const edge = new EdgeStack(app, `${config.stackPrefix}-Edge`, {
    config,
    vpc: network.vpc,
    albSecurityGroup: network.albSecurityGroup,
    serviceSecurityGroup: network.serviceSecurityGroup,
    services: compute.services,
  });
  const observability = new ObservabilityStack(app, `${config.stackPrefix}-Observability`, {
    config,
    services: compute.services,
    logGroups: compute.logGroups,
    tables: {
      products: data.productsTable,
      invoices: data.invoicesTable,
      audit: data.auditTable,
    },
    queues: {
      invoice: data.invoiceQueue,
      productEvents: data.productEventsQueue,
      productFailure: data.productFailureQueue,
    },
    dlqs: {
      invoice: data.invoiceDlq,
      productEvents: data.productEventsDlq,
      productFailure: data.productFailureDlq,
    },
    restApi: edge.restApi,
    alb: edge.alb,
  });

  const stacks = { network, ecr, data, compute, edge, observability };
  const templates = {};
  for (const [name, stack] of Object.entries(stacks)) {
    templates[name] = Template.fromStack(stack).toJSON();
  }
  return { app, config, stacks, templates };
}

function resourcesByType(template, type) {
  return Object.entries(template.Resources)
    .filter(([, resource]) => resource.Type === type)
    .map(([logicalId, resource]) => ({ logicalId, ...resource }));
}

function onlyResource(template, type, predicate = () => true) {
  const matches = resourcesByType(template, type).filter(predicate);
  assert.equal(matches.length, 1, `expected exactly one ${type}, found ${matches.length}`);
  return matches[0];
}

function allResources(templates) {
  return Object.values(templates).flatMap((template) => Object.values(template.Resources));
}

function statements(templates) {
  const result = [];
  for (const template of Object.values(templates)) {
    for (const resource of Object.values(template.Resources)) {
      if (resource.Type === 'AWS::IAM::Policy') {
        for (const statement of resource.Properties.PolicyDocument.Statement) {
          result.push({ logicalId: resource.Properties.PolicyName, statement });
        }
      }
      if (resource.Type === 'AWS::IAM::Role') {
        for (const policy of resource.Properties.Policies || []) {
          for (const statement of policy.PolicyDocument.Statement) {
            result.push({ logicalId: `${resource.Properties.RoleName || 'role'} inline`, statement });
          }
        }
      }
    }
  }
  return result;
}

function asList(value) {
  if (value === undefined) return [];
  return Array.isArray(value) ? value : [value];
}

test('advanced config defaults, tags and fail-closed validation', () => {
  const config = resolveAdvancedConfig({});
  assert.equal(config.envName, 'aws-cdk-advanced');
  assert.equal(config.prefix, 'cdk-adv-aws-cdk-advanced');
  assert.equal(config.stackPrefix, 'EcomCdkAdv-aws-cdk-advanced');
  assert.equal(config.desiredCount, 1);
  assert.equal(config.maxCapacity, 4);
  assert.equal(config.tags['iac-owner'], 'cdk');
  assert.equal(config.tags.track, 'advanced-isolated');

  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_ENV: 'aws-cdk-lab' }), /CDK_ADV_ENV/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_ENV: 'prod' }), /CDK_ADV_ENV/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_IMAGE_TAG: 'bad tag!' }), /CDK_ADV_IMAGE_TAG/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_OAUTH_ISSUER_URI: 'http://localhost:8080' }), /CDK_ADV_OAUTH_ISSUER_URI/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_EXPIRY: '31-12-2026' }), /CDK_ADV_EXPIRY/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_DESIRED_COUNT: '4' }), /CDK_ADV_DESIRED_COUNT/);
  assert.throws(() => resolveAdvancedConfig({ CDK_ADV_DESIRED_COUNT: '3', CDK_ADV_MAX_CAPACITY: '2' }), /CDK_ADV_MAX_CAPACITY/);
});

test('overrides flow into image tag, issuer, tags and desired count without changing ownership', () => {
  const { templates, config } = buildStacks({
    CDK_ADV_IMAGE_TAG: 'sha-1234abcd',
    CDK_ADV_OAUTH_ISSUER_URI: 'https://auth.example.com/realms/ecommerce',
    CDK_ADV_EXPIRY: '2027-01-15',
    CDK_ADV_DESIRED_COUNT: '0',
    CDK_ADV_MAX_CAPACITY: '2',
  });
  assert.equal(config.imageTag, 'sha-1234abcd');
  assert.equal(config.desiredCount, 0);
  const services = resourcesByType(templates.compute, 'AWS::ECS::Service');
  assert.equal(services.length, 3);
  for (const service of services) {
    assert.equal(service.Properties.DesiredCount, 0);
  }
  assert.equal(resourcesByType(templates.compute, 'AWS::ApplicationAutoScaling::ScalableTarget').length, 0);
  const serialized = JSON.stringify(templates);
  assert.match(serialized, /sha-1234abcd/);
  assert.match(serialized, /https:\/\/auth\.example\.com\/realms\/ecommerce/);
  assert.match(serialized, /2027-01-15/);
  assert.match(serialized, /iac-owner/);
});

test('network stack is an isolated two-AZ VPC with PrivateLink, endpoints and narrow security groups', () => {
  const { templates } = buildStacks();
  const template = templates.network;

  const vpc = onlyResource(template, 'AWS::EC2::VPC');
  assert.equal(vpc.Properties.CidrBlock, '10.52.0.0/16');
  assert.equal(vpc.Properties.EnableDnsHostnames, true);
  assert.equal(vpc.Properties.EnableDnsSupport, true);

  assert.equal(resourcesByType(template, 'AWS::EC2::Subnet').length, 4);
  assert.equal(resourcesByType(template, 'AWS::EC2::NatGateway').length, 1);
  assert.equal(resourcesByType(template, 'AWS::EC2::InternetGateway').length, 1);
  assert.equal(resourcesByType(template, 'AWS::EC2::VPCEndpoint').length, 6);
  assert.equal(resourcesByType(template, 'AWS::EC2::FlowLog').length, 1);
  assert.equal(resourcesByType(template, 'AWS::EC2::SecurityGroup').length, 6);

  const endpoints = resourcesByType(template, 'AWS::EC2::VPCEndpoint');
  const gatewayEndpoints = endpoints.filter((endpoint) => endpoint.Properties.VpcEndpointType === 'Gateway');
  assert.equal(gatewayEndpoints.length, 2);
  const gatewayText = JSON.stringify(gatewayEndpoints.map((endpoint) => endpoint.Properties.ServiceName));
  assert.match(gatewayText, /dynamodb/);
  assert.match(gatewayText, /s3/);
  const interfaceEndpoints = endpoints.filter((endpoint) => endpoint.Properties.VpcEndpointType === 'Interface');
  assert.equal(interfaceEndpoints.length, 4);
  for (const endpoint of endpoints) {
    assert.ok(endpoint.Properties.VpcId);
  }

  const ingress = resourcesByType(template, 'AWS::EC2::SecurityGroupIngress');
  assert.equal(ingress.length, 1);
  const albSg = onlyResource(template, 'AWS::EC2::SecurityGroup', (resource) => resource.Properties.GroupName === 'cdk-adv-aws-cdk-advanced-alb-sg');
  assert.equal(albSg.Properties.SecurityGroupIngress[0].FromPort, 80);
  assert.equal(albSg.Properties.SecurityGroupIngress[0].CidrIp, '0.0.0.0/0');
  const serviceSg = onlyResource(template, 'AWS::EC2::SecurityGroup', (resource) => resource.Properties.GroupName === 'cdk-adv-aws-cdk-advanced-service-sg');
  const serviceIngress = serviceSg.Properties.SecurityGroupIngress;
  assert.ok(serviceIngress.some((rule) => rule.FromPort === 8080 && rule.CidrIp === '10.52.0.0/16'));
  assert.ok(serviceSg.Properties.SecurityGroupEgress.some((rule) => rule.FromPort === 443));
});

test('data stack provides DynamoDB patterns, S3 invoice events, SNS fan-out, filtered SQS and DLQs', () => {
  const { templates } = buildStacks();
  const template = templates.data;

  const tables = resourcesByType(template, 'AWS::DynamoDB::Table');
  assert.equal(tables.length, 3);
  const byName = Object.fromEntries(tables.map((table) => [table.Properties.TableName, table]));
  const products = byName['cdk-adv-aws-cdk-advanced-products'];
  const invoices = byName['cdk-adv-aws-cdk-advanced-invoices'];
  const audit = byName['cdk-adv-aws-cdk-advanced-audit'];

  assert.equal(products.Properties.BillingMode, 'PAY_PER_REQUEST');
  assert.equal(products.Properties.KeySchema.length, 2);
  assert.equal(products.Properties.GlobalSecondaryIndexes.length, 1);
  assert.equal(invoices.Properties.GlobalSecondaryIndexes.length, 2);
  assert.ok(audit.Properties.BillingMode === undefined || audit.Properties.BillingMode === 'PROVISIONED');
  assert.equal(audit.Properties.ProvisionedThroughput.ReadCapacityUnits, 5);
  assert.equal(audit.Properties.ProvisionedThroughput.WriteCapacityUnits, 5);
  for (const table of tables) {
    assert.equal(table.Properties.PointInTimeRecoverySpecification.PointInTimeRecoveryEnabled, true);
    assert.ok(table.Properties.StreamSpecification.StreamViewType);
    assert.equal(table.Properties.SSESpecification.SSEEnabled, true);
  }
  assert.equal(resourcesByType(template, 'AWS::ApplicationAutoScaling::ScalableTarget').length, 2);
  assert.equal(resourcesByType(template, 'AWS::ApplicationAutoScaling::ScalingPolicy').length, 2);

  const bucket = onlyResource(template, 'AWS::S3::Bucket');
  assert.equal(bucket.Properties.PublicAccessBlockConfiguration.BlockPublicAcls, true);
  assert.equal(bucket.Properties.PublicAccessBlockConfiguration.BlockPublicPolicy, true);
  assert.equal(bucket.Properties.PublicAccessBlockConfiguration.IgnorePublicAcls, true);
  assert.equal(bucket.Properties.PublicAccessBlockConfiguration.RestrictPublicBuckets, true);
  assert.equal(bucket.Properties.BucketEncryption.ServerSideEncryptionConfiguration[0].ServerSideEncryptionByDefault.SSEAlgorithm, 'AES256');
  assert.equal(bucket.Properties.VersioningConfiguration.Status, 'Enabled');
  assert.ok(bucket.Properties.LifecycleConfiguration.Rules.length >= 3);
  const notifications = resourcesByType(template, 'Custom::S3BucketNotifications');
  assert.equal(notifications.length, 1);
  assert.ok(notifications[0].Properties.NotificationConfiguration.QueueConfigurations.length >= 1);
  assert.equal(resourcesByType(template, 'Custom::S3AutoDeleteObjects').length, 1);
  assert.ok(bucket.Properties.CorsConfiguration.CorsRules.length >= 1);
  assert.equal(bucket.Properties.AccessControl, undefined);

  const queues = resourcesByType(template, 'AWS::SQS::Queue');
  assert.equal(queues.length, 6);
  for (const queue of queues) {
    assert.ok(String(queue.Properties.QueueName).startsWith('cdk-adv-aws-cdk-advanced-'));
    assert.equal(queue.Properties.SqsManagedSseEnabled, true);
  }
  const mainQueues = queues.filter((queue) => !String(queue.Properties.QueueName).endsWith('-dlq'));
  assert.equal(mainQueues.length, 3);
  for (const queue of mainQueues) {
    assert.ok(queue.Properties.RedrivePolicy);
  }

  const topics = resourcesByType(template, 'AWS::SNS::Topic');
  assert.equal(topics.length, 2);
  for (const topic of topics) {
    assert.ok(String(topic.Properties.TopicName).startsWith('cdk-adv-aws-cdk-advanced-'));
    assert.match(JSON.stringify(topic.Properties.KmsMasterKeyId), /alias\/aws\/sns/);
  }
  const subscriptions = resourcesByType(template, 'AWS::SNS::Subscription');
  assert.equal(subscriptions.length, 2);
  for (const subscription of subscriptions) {
    assert.ok(subscription.Properties.FilterPolicy);
    assert.ok(subscription.Properties.RedrivePolicy);
    assert.equal(subscription.Properties.RawMessageDelivery, true);
  }
  assert.equal(resourcesByType(template, 'AWS::SQS::QueuePolicy').length, 5);
});

test('ECR stack has three immutable scanned lifecycle-bounded repositories', () => {
  const { templates } = buildStacks();
  const repos = resourcesByType(templates.ecr, 'AWS::ECR::Repository');
  assert.equal(repos.length, 3);
  for (const repo of repos) {
    assert.ok(String(repo.Properties.RepositoryName).startsWith('cdk-adv-aws-cdk-advanced-'));
    assert.equal(repo.Properties.ImageTagMutability, 'IMMUTABLE');
    assert.equal(repo.Properties.ImageScanningConfiguration.ScanOnPush, true);
    assert.equal(repo.Properties.EmptyOnDelete, true);
    const lifecycle = typeof repo.Properties.LifecyclePolicy.LifecyclePolicyText === 'string'
      ? JSON.parse(repo.Properties.LifecyclePolicy.LifecyclePolicyText)
      : repo.Properties.LifecyclePolicy.LifecyclePolicyText;
    assert.equal(lifecycle.rules.length, 2);
  }
});

test('compute stack has one cluster, three Fargate services, X-Ray sidecars and scoped scaling', () => {
  const { templates } = buildStacks();
  const template = templates.compute;

  assert.equal(resourcesByType(template, 'AWS::ECS::Cluster').length, 1);
  const taskDefinitions = resourcesByType(template, 'AWS::ECS::TaskDefinition');
  assert.equal(taskDefinitions.length, 3);
  for (const taskDefinition of taskDefinitions) {
    const containers = taskDefinition.Properties.ContainerDefinitions;
    assert.equal(containers.length, 2);
    const app = containers.find((container) => container.Name !== 'xray-daemon');
    const xray = containers.find((container) => container.Name === 'xray-daemon');
    assert.ok(app);
    assert.ok(xray);
    assert.match(JSON.stringify(xray.Image), /xray\/aws-xray-daemon/);
    assert.ok(app.Environment.some((entry) => entry.Name === 'AWS_XRAY_DAEMON_ADDRESS' && entry.Value === '127.0.0.1:2000'));
    assert.ok(app.Environment.some((entry) => entry.Name === 'ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED' && entry.Value === 'false'));
    assert.equal(app.PortMappings[0].ContainerPort, 8080);
    assert.equal(app.User, '10001');
  }
  const productsTask = taskDefinitions.find((taskDefinition) => String(taskDefinition.Properties.Family).endsWith('-products'));
  const productsEnv = Object.fromEntries(productsTask.Properties.ContainerDefinitions
    .find((container) => container.Name !== 'xray-daemon').Environment.map((entry) => [entry.Name, entry.Value]));
  assert.equal(productsEnv.CATALOG_TABLE_NAME.Ref !== undefined || productsEnv.CATALOG_TABLE_NAME['Fn::ImportValue'] !== undefined, true);
  assert.equal(productsEnv.CATALOG_AUTO_CREATE_TABLE, 'false');
  assert.match(JSON.stringify(productsEnv.PRODUCT_EVENTS_TOPIC_ARN), /ImportValue/);

  const services = resourcesByType(template, 'AWS::ECS::Service');
  assert.equal(services.length, 3);
  for (const service of services) {
    assert.equal(service.Properties.DesiredCount, 1);
    assert.equal(service.Properties.DeploymentConfiguration.MinimumHealthyPercent, 0);
    assert.equal(service.Properties.DeploymentConfiguration.MaximumPercent, 100);
    assert.equal(service.Properties.DeploymentConfiguration.DeploymentCircuitBreaker.Rollback, true);
    assert.equal(service.Properties.NetworkConfiguration.AwsvpcConfiguration.AssignPublicIp, 'DISABLED');
  }
  assert.equal(resourcesByType(template, 'AWS::ApplicationAutoScaling::ScalableTarget').length, 3);
  assert.equal(resourcesByType(template, 'AWS::ApplicationAutoScaling::ScalingPolicy').length, 6);
  assert.equal(resourcesByType(template, 'AWS::IAM::Role').length, 6);
  assert.equal(resourcesByType(template, 'AWS::Logs::LogGroup').length, 3);
});

test('edge stack provides public ALB, internal NLB, VPC Link, API Gateway validation, plans and access logs', () => {
  const { templates } = buildStacks();
  const template = templates.edge;

  assert.equal(resourcesByType(template, 'AWS::ElasticLoadBalancingV2::LoadBalancer').length, 2);
  const loadBalancers = resourcesByType(template, 'AWS::ElasticLoadBalancingV2::LoadBalancer');
  const alb = loadBalancers.find((lb) => lb.Properties.Type === 'application');
  const nlb = loadBalancers.find((lb) => lb.Properties.Type === 'network');
  assert.equal(alb.Properties.Scheme, 'internet-facing');
  assert.equal(nlb.Properties.Scheme, 'internal');
  assert.equal(alb.Properties.Name, 'cdk-adv-aws-cdk-advanced-alb');
  assert.equal(nlb.Properties.Name, 'cdk-adv-aws-cdk-advanced-nlb');
  assert.equal(resourcesByType(template, 'AWS::ElasticLoadBalancingV2::TargetGroup').length, 6);
  assert.equal(resourcesByType(template, 'AWS::ElasticLoadBalancingV2::Listener').length, 4);
  assert.equal(resourcesByType(template, 'AWS::ElasticLoadBalancingV2::ListenerRule').length, 2);
  for (const targetGroup of resourcesByType(template, 'AWS::ElasticLoadBalancingV2::TargetGroup')) {
    assert.equal(targetGroup.Properties.HealthCheckPath, '/health/ready');
    assert.equal(targetGroup.Properties.TargetType, 'ip');
  }

  const api = onlyResource(template, 'AWS::ApiGateway::RestApi');
  assert.equal(api.Properties.Name, 'cdk-adv-aws-cdk-advanced-api');
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::VpcLink').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::RequestValidator').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::Model').length, 2);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlan').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlan')[0].Properties.UsagePlanName, 'cdk-adv-aws-cdk-advanced-usage-plan');
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlan')[0].Properties.Quota.Limit, 1000);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlan')[0].Properties.Throttle.RateLimit, 25);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlan')[0].Properties.Throttle.BurstLimit, 50);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::ApiKey').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::ApiKey')[0].Properties.Name, 'cdk-adv-aws-cdk-advanced-api-key');
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::VpcLink')[0].Properties.Name, 'cdk-adv-aws-cdk-advanced-vpclink');
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::UsagePlanKey').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::Account').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::Stage').length, 1);
  assert.equal(resourcesByType(template, 'AWS::ApiGateway::Method').length, 9);
  assert.equal(resourcesByType(template, 'AWS::Logs::LogGroup').length, 1);

  const methods = resourcesByType(template, 'AWS::ApiGateway::Method');
  const postMethods = methods.filter((method) => method.Properties.HttpMethod === 'POST');
  assert.equal(postMethods.length, 2);
  for (const method of postMethods) {
    assert.ok(method.Properties.RequestModels);
    assert.ok(method.Properties.RequestValidatorId);
  }
  for (const method of methods.filter((entry) => entry.Properties.HttpMethod !== 'OPTIONS')) {
    assert.equal(method.Properties.ApiKeyRequired, true);
    const integration = method.Properties.Integration;
    assert.equal(integration.Type, 'HTTP_PROXY');
    assert.equal(integration.ConnectionType, 'VPC_LINK');
    assert.ok((typeof integration.Uri === 'string' && integration.Uri.includes('.elb.amazonaws.com')) || integration.Uri['Fn::Join']);
  }
  const stage = onlyResource(template, 'AWS::ApiGateway::Stage');
  assert.ok(stage.Properties.AccessLogSetting);
  assert.equal(stage.Properties.TracingEnabled, true);
  assert.equal(stage.Properties.MethodSettings[0].MetricsEnabled, true);
});

test('observability stack has dashboard, alarms, SNS routing, X-Ray and budget', () => {
  const { templates } = buildStacks();
  const template = templates.observability;

  assert.equal(resourcesByType(template, 'AWS::CloudWatch::Dashboard').length, 1);
  const alarms = resourcesByType(template, 'AWS::CloudWatch::Alarm');
  assert.equal(alarms.length, 17);
  for (const alarm of alarms) {
    assert.ok(alarm.Properties.AlarmActions.length >= 1);
    assert.equal(alarm.Properties.EvaluationPeriods, 2);
    assert.match(alarm.Properties.AlarmName, /^EcomCdkAdv-aws-cdk-advanced-Observability-/);
  }
  const topic = onlyResource(template, 'AWS::SNS::Topic');
  assert.equal(topic.Properties.TopicName, 'cdk-adv-aws-cdk-advanced-alarms');
  assert.equal(resourcesByType(template, 'AWS::XRay::Group').length, 1);
  assert.equal(resourcesByType(template, 'AWS::XRay::Group')[0].Properties.GroupName, 'cdk-adv-aws-cdk-advanced-svc');
  assert.equal(resourcesByType(template, 'AWS::XRay::SamplingRule').length, 1);
  assert.equal(resourcesByType(template, 'AWS::Budgets::Budget').length, 1);
  const budget = resourcesByType(template, 'AWS::Budgets::Budget')[0];
  assert.equal(budget.Properties.Budget.BudgetType, 'COST');
  assert.equal(budget.Properties.Budget.BudgetLimit.Amount, 25);
});

test('IAM uses explicit scoped actions; only documented AWS APIs use wildcard resources', () => {
  const { templates } = buildStacks();
  const allowedWildcardActions = new Set([
    'ecr:GetAuthorizationToken',
    'xray:PutTraceSegments',
    'xray:PutTelemetryRecords',
    'xray:GetSamplingRules',
    'xray:GetSamplingTargets',
  ]);
  const found = new Set();
  for (const { logicalId, statement } of statements(templates)) {
    const actions = asList(statement.Action);
    const resources = asList(statement.Resource);
    assert.ok(!actions.includes('*'), `statement ${logicalId} must not use Action "*"`);
    if (resources.includes('*')) {
      for (const action of actions) {
        assert.ok(allowedWildcardActions.has(action), `unexpected wildcard resource for ${action} in ${logicalId}`);
        found.add(action);
      }
    }
    for (const resource of resources) {
      if (typeof resource === 'string' && resource !== '*' && resource.includes('*')) {
        assert.ok(
          resource.endsWith('/*') || resource.endsWith('/index/*'),
          `wildcard resource must be a scoped ARN suffix in ${logicalId}: ${resource}`,
        );
      }
    }
  }
  assert.ok(found.has('ecr:GetAuthorizationToken'));
  assert.ok(found.has('xray:PutTraceSegments'));

  const managed = [];
  for (const template of Object.values(templates)) {
    for (const resource of resourcesByType(template, 'AWS::IAM::Role')) {
      for (const arn of resource.Properties.ManagedPolicyArns || []) {
        managed.push(JSON.stringify(arn));
      }
    }
  }
  assert.equal(managed.length, 3);
  assert.ok(managed.some((arn) => arn.includes('AmazonAPIGatewayPushToCloudWatchLogs')));
  assert.ok(managed.filter((arn) => arn.includes('AWSLambdaBasicExecutionRole')).length === 2);
});

test('all resources stay isolated: required tags, prefix, no Terraform/cross-track or forbidden services', () => {
  const { templates } = buildStacks();
  const serialized = JSON.stringify(templates);
  assert.doesNotMatch(serialized, /terraform/i);
  assert.doesNotMatch(serialized, /cdk-aws-cdk-lab/);
  assert.doesNotMatch(serialized, /EcomCdkLab-/);
  assert.doesNotMatch(serialized, /(^|[^a-z])tf-/);

  const forbiddenTypes = new Set([
    'AWS::CloudFormation::Stack',
    'AWS::CloudFront::Distribution',
    'AWS::ElastiCache::CacheCluster',
    'AWS::KMS::Key',
    'AWS::MSK::Cluster',
    'AWS::OpenSearchService::Domain',
    'AWS::RDS::DBInstance',
    'AWS::SecretsManager::Secret',
  ]);
  for (const resource of allResources(templates)) {
    assert.ok(!forbiddenTypes.has(resource.Type), `forbidden resource type ${resource.Type}`);
    if (resource.Properties && resource.Properties.Tags) {
      const tags = Object.fromEntries(resource.Properties.Tags.map((tag) => [tag.Key, tag.Value]));
      assert.equal(tags['iac-owner'], 'cdk', `missing iac-owner tag on ${resource.Type}`);
      assert.equal(tags['env'], 'aws-cdk-advanced');
      assert.equal(tags.track, 'advanced-isolated');
      assert.ok(!String(tags.expiry || '').startsWith('tf-'));
    }
  }
  for (const template of Object.values(templates)) {
    const imports = JSON.stringify(template).match(/"Fn::ImportValue":"([^"]+)"/g) || [];
    for (const entry of imports) {
      assert.match(entry, /EcomCdkAdv-aws-cdk-advanced-/);
    }
  }
});

test('snapshot matches committed multi-stack CloudFormation template projection', () => {
  const { templates } = buildStacks();
  const serialized = JSON.stringify(templates, null, 2) + '\n';
  if (process.env.UPDATE_SNAPSHOT === '1') {
    fs.writeFileSync(SNAPSHOT_PATH, serialized, 'utf8');
  }
  assert.ok(fs.existsSync(SNAPSHOT_PATH), 'snapshot file must exist; run npm run snapshot:update');
  const expected = fs.readFileSync(SNAPSHOT_PATH, 'utf8');
  assert.equal(serialized, expected, 'synthesized multi-stack template snapshot changed');
});
