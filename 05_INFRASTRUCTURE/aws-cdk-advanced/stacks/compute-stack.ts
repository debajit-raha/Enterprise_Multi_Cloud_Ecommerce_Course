import * as cdk from 'aws-cdk-lib';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as logs from 'aws-cdk-lib/aws-logs';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as sns from 'aws-cdk-lib/aws-sns';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';
import { AdvancedConfig } from './advanced-config';

export interface ComputeStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
  readonly vpc: ec2.Vpc;
  readonly serviceSecurityGroup: ec2.SecurityGroup;
  readonly repositories: {
    readonly products: ecr.Repository;
    readonly audit: ecr.Repository;
    readonly invoices: ecr.Repository;
  };
  readonly productsTable: dynamodb.Table;
  readonly invoicesTable: dynamodb.Table;
  readonly auditTable: dynamodb.Table;
  readonly invoiceBucket: s3.Bucket;
  readonly invoiceQueue: sqs.Queue;
  readonly invoiceDlq: sqs.Queue;
  readonly productEventsQueue: sqs.Queue;
  readonly productEventsDlq: sqs.Queue;
  readonly productFailureQueue: sqs.Queue;
  readonly productFailureDlq: sqs.Queue;
  readonly productEventsTopic: sns.Topic;
  readonly productFailureTopic: sns.Topic;
}

export interface LabServices {
  readonly products: ecs.FargateService;
  readonly audit: ecs.FargateService;
  readonly invoices: ecs.FargateService;
}

export interface LabLogGroups {
  readonly products: logs.LogGroup;
  readonly audit: logs.LogGroup;
  readonly invoices: logs.LogGroup;
}

/**
 * Isolated ECS Fargate compute stack: one cluster, three services, three task
 * definitions with X-Ray sidecars, scoped task roles, CloudWatch logs and
 * target-tracking auto scaling.
 */
export class ComputeStack extends cdk.Stack {
  public readonly cluster: ecs.Cluster;
  public readonly services: LabServices;
  public readonly logGroups: LabLogGroups;

  constructor(scope: Construct, id: string, props: ComputeStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.cluster = new ecs.Cluster(this, 'AdvancedCluster', {
      clusterName: `${config.prefix}-cluster`,
      vpc: props.vpc,
      containerInsightsV2: ecs.ContainerInsights.ENABLED,
      enableFargateCapacityProviders: true,
    });

    const productsLogs = this.logGroup('ProductsLogGroup', `${config.prefix}-products-service`);
    const auditLogs = this.logGroup('AuditLogGroup', `${config.prefix}-audit-service`);
    const invoicesLogs = this.logGroup('InvoicesLogGroup', `${config.prefix}-invoices-service`);
    this.logGroups = { products: productsLogs, audit: auditLogs, invoices: invoicesLogs };

    const productsRole = this.taskRole('ProductsTaskRole', `${config.prefix}-products-task-role`, 'Products');
    props.productsTable.grantReadWriteData(productsRole);
    props.productEventsTopic.grantPublish(productsRole);
    props.productFailureTopic.grantPublish(productsRole);
    this.grantXRay(productsRole);

    const auditRole = this.taskRole('AuditTaskRole', `${config.prefix}-audit-task-role`, 'Audit');
    props.auditTable.grantReadWriteData(auditRole);
    props.productEventsQueue.grantConsumeMessages(auditRole);
    props.productEventsDlq.grantSendMessages(auditRole);
    props.productFailureQueue.grantConsumeMessages(auditRole);
    props.productFailureDlq.grantSendMessages(auditRole);
    this.grantXRay(auditRole);

    const invoicesRole = this.taskRole('InvoicesTaskRole', `${config.prefix}-invoices-task-role`, 'Invoices');
    props.invoicesTable.grantReadWriteData(invoicesRole);
    props.invoiceQueue.grantConsumeMessages(invoicesRole);
    props.invoiceDlq.grantSendMessages(invoicesRole);
    invoicesRole.addToPolicy(
      new iam.PolicyStatement({
        sid: 'InvoiceBucketObjects',
        actions: [
          's3:GetObject',
          's3:PutObject',
          's3:DeleteObject',
          's3:AbortMultipartUpload',
          's3:ListBucket',
          's3:GetBucketLocation',
        ],
        resources: [props.invoiceBucket.bucketArn, `${props.invoiceBucket.bucketArn}/*`],
      }),
    );
    this.grantXRay(invoicesRole);

    const products = this.createService({
      id: 'ProductsService',
      serviceName: 'products',
      repository: props.repositories.products,
      taskRole: productsRole,
      logGroup: productsLogs,
      securityGroup: props.serviceSecurityGroup,
      config,
      environment: {
        CATALOG_TABLE_NAME: props.productsTable.tableName,
        CATALOG_DYNAMODB_ENDPOINT: ' ',
        CATALOG_DYNAMODB_REGION: cdk.Aws.REGION,
        CATALOG_DYNAMODB_ACCESS_KEY: ' ',
        CATALOG_DYNAMODB_SECRET_KEY: ' ',
        CATALOG_AUTO_CREATE_TABLE: 'false',
        PRODUCTS_TABLE_NAME: props.productsTable.tableName,
        INVOICE_BUCKET_NAME: props.invoiceBucket.bucketName,
        PRODUCT_EVENTS_TOPIC_ARN: props.productEventsTopic.topicArn,
        PRODUCT_FAILURE_TOPIC_ARN: props.productFailureTopic.topicArn,
        ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED: 'false',
        KAFKA_BOOTSTRAP_SERVERS: '127.0.0.1:19092',
        OAUTH_ISSUER_URI: config.oauthIssuerUri,
        OAUTH_AUDIENCE: 'catalog-service',
      },
    });

    const audit = this.createService({
      id: 'AuditService',
      serviceName: 'audit',
      repository: props.repositories.audit,
      taskRole: auditRole,
      logGroup: auditLogs,
      securityGroup: props.serviceSecurityGroup,
      config,
      environment: {
        AUDIT_TABLE_NAME: props.auditTable.tableName,
        PRODUCT_EVENTS_QUEUE_URL: props.productEventsQueue.queueUrl,
        PRODUCT_EVENTS_DLQ_URL: props.productEventsDlq.queueUrl,
        PRODUCT_FAILURE_QUEUE_URL: props.productFailureQueue.queueUrl,
        PRODUCT_FAILURE_DLQ_URL: props.productFailureDlq.queueUrl,
        ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED: 'false',
        KAFKA_BOOTSTRAP_SERVERS: '127.0.0.1:19092',
        OAUTH_ISSUER_URI: config.oauthIssuerUri,
        OAUTH_AUDIENCE: 'audit-service',
      },
    });

    const invoices = this.createService({
      id: 'InvoicesService',
      serviceName: 'invoices',
      repository: props.repositories.invoices,
      taskRole: invoicesRole,
      logGroup: invoicesLogs,
      securityGroup: props.serviceSecurityGroup,
      config,
      environment: {
        INVOICES_TABLE_NAME: props.invoicesTable.tableName,
        INVOICE_QUEUE_URL: props.invoiceQueue.queueUrl,
        INVOICE_DLQ_URL: props.invoiceDlq.queueUrl,
        INVOICE_BUCKET_NAME: props.invoiceBucket.bucketName,
        INVOICE_STORAGE_BUCKET: props.invoiceBucket.bucketName,
        ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED: 'false',
        KAFKA_BOOTSTRAP_SERVERS: '127.0.0.1:19092',
        OAUTH_ISSUER_URI: config.oauthIssuerUri,
        OAUTH_AUDIENCE: 'invoice-service',
      },
    });

    this.services = { products, audit, invoices };

    new cdk.CfnOutput(this, 'ClusterName', { value: this.cluster.clusterName });
    new cdk.CfnOutput(this, 'ProductsServiceName', { value: products.serviceName });
    new cdk.CfnOutput(this, 'AuditServiceName', { value: audit.serviceName });
    new cdk.CfnOutput(this, 'InvoicesServiceName', { value: invoices.serviceName });
  }

  private logGroup(id: string, serviceName: string): logs.LogGroup {
    return new logs.LogGroup(this, id, {
      logGroupName: `/aws/ecs/${serviceName}`,
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
  }

  private taskRole(id: string, roleName: string, label: string): iam.Role {
    return new iam.Role(this, id, {
      roleName,
      assumedBy: new iam.ServicePrincipal('ecs-tasks.amazonaws.com'),
      description: `Advanced lab ${label} task role: scoped data/messaging grants and X-Ray trace write`,
    });
  }

  private grantXRay(role: iam.Role): void {
    // X-Ray daemon actions are account-level APIs and cannot be narrowed to a
    // single resource ARN. This is the only wildcard resource besides the
    // unavoidable ECR auth-token call emitted by ContainerImage.fromEcrRepository.
    role.addToPolicy(
      new iam.PolicyStatement({
        sid: 'XRayTraceWrite',
        actions: [
          'xray:PutTraceSegments',
          'xray:PutTelemetryRecords',
          'xray:GetSamplingRules',
          'xray:GetSamplingTargets',
        ],
        resources: ['*'],
      }),
    );
  }

  private createService(args: {
    id: string;
    serviceName: string;
    repository: ecr.Repository;
    taskRole: iam.Role;
    logGroup: logs.LogGroup;
    securityGroup: ec2.SecurityGroup;
    config: AdvancedConfig;
    environment: Record<string, string>;
  }): ecs.FargateService {
    const { config } = args;
    const executionRole = new iam.Role(this, `${args.id}ExecutionRole`, {
      roleName: `${config.prefix}-${args.serviceName}-execution-role`,
      assumedBy: new iam.ServicePrincipal('ecs-tasks.amazonaws.com'),
      description: `Advanced lab ${args.serviceName} execution role: pull image and write logs only`,
    });

    const taskDefinition = new ecs.FargateTaskDefinition(this, `${args.id}TaskDefinition`, {
      family: `${config.prefix}-${args.serviceName}`,
      cpu: 512,
      memoryLimitMiB: 1024,
      runtimePlatform: {
        cpuArchitecture: ecs.CpuArchitecture.X86_64,
        operatingSystemFamily: ecs.OperatingSystemFamily.LINUX,
      },
      executionRole,
      taskRole: args.taskRole,
    });

    taskDefinition.addContainer('app', {
      containerName: `${args.serviceName}-service`,
      image: ecs.ContainerImage.fromEcrRepository(args.repository, config.imageTag),
      essential: true,
      user: '10001',
      stopTimeout: cdk.Duration.seconds(30),
      portMappings: [{ containerPort: 8080, protocol: ecs.Protocol.TCP }],
      environment: {
        ...args.environment,
        AWS_REGION: cdk.Aws.REGION,
        AWS_XRAY_DAEMON_ADDRESS: '127.0.0.1:2000',
        AWS_XRAY_CONTEXT_MISSING: 'LOG_ERROR',
        AWS_XRAY_TRACING_NAME: `${config.prefix}-${args.serviceName}`,
      },
      logging: ecs.LogDrivers.awsLogs({
        logGroup: args.logGroup,
        streamPrefix: args.serviceName,
      }),
    });

    taskDefinition.addContainer('xray-daemon', {
      containerName: 'xray-daemon',
      image: ecs.ContainerImage.fromRegistry('public.ecr.aws/xray/aws-xray-daemon:3.3.15'),
      essential: false,
      memoryReservationMiB: 64,
      environment: { AWS_REGION: cdk.Aws.REGION },
      logging: ecs.LogDrivers.awsLogs({
        logGroup: args.logGroup,
        streamPrefix: 'xray',
      }),
    });

    const service = new ecs.FargateService(this, `${args.id}`, {
      serviceName: `${config.prefix}-${args.serviceName}`,
      cluster: this.cluster,
      taskDefinition,
      desiredCount: config.desiredCount,
      assignPublicIp: false,
      securityGroups: [args.securityGroup],
      minHealthyPercent: 0,
      maxHealthyPercent: 100,
      circuitBreaker: { rollback: true },
      enableExecuteCommand: false,
    });

    if (config.desiredCount > 0) {
      const scaling = service.autoScaleTaskCount({
        minCapacity: 1,
        maxCapacity: config.maxCapacity,
      });
      scaling.scaleOnCpuUtilization(`${args.id}CpuTarget`, {
        targetUtilizationPercent: 70,
        scaleInCooldown: cdk.Duration.minutes(5),
        scaleOutCooldown: cdk.Duration.minutes(1),
      });
      scaling.scaleOnMemoryUtilization(`${args.id}MemoryTarget`, {
        targetUtilizationPercent: 80,
        scaleInCooldown: cdk.Duration.minutes(5),
        scaleOutCooldown: cdk.Duration.minutes(1),
      });
    }

    return service;
  }
}
