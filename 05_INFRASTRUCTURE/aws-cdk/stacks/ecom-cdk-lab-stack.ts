import * as cdk from 'aws-cdk-lib';
import * as cloudwatch from 'aws-cdk-lib/aws-cloudwatch';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as elbv2 from 'aws-cdk-lib/aws-elasticloadbalancingv2';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as logs from 'aws-cdk-lib/aws-logs';
import { Construct } from 'constructs';
import { LAB_VPC_CIDR, LabConfig } from './lab-config';

export interface EcomCdkLabStackProps extends cdk.StackProps {
  readonly labConfig: LabConfig;
}

/**
 * ADR-0010 isolated CDK lab: one self-contained stack owning its own VPC (2 AZs),
 * ECR repository, ECS Fargate catalogue service/task role, ALB, DynamoDB table,
 * CloudWatch log group and one log-error alarm. It shares nothing with Terraform.
 */
export class EcomCdkLabStack extends cdk.Stack {
  public readonly vpc: ec2.Vpc;
  public readonly repository: ecr.Repository;
  public readonly table: dynamodb.Table;
  public readonly logGroup: logs.LogGroup;
  public readonly cluster: ecs.Cluster;
  public readonly service: ecs.FargateService;
  public readonly loadBalancer: elbv2.ApplicationLoadBalancer;

  constructor(scope: Construct, id: string, props: EcomCdkLabStackProps) {
    const { labConfig, ...stackProps } = props;
    super(scope, id, stackProps);
    const prefix = labConfig.prefix;

    for (const [key, value] of Object.entries(labConfig.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.vpc = new ec2.Vpc(this, 'LabVpc', {
      vpcName: `${prefix}-vpc`,
      ipAddresses: ec2.IpAddresses.cidr(LAB_VPC_CIDR),
      maxAzs: 2,
      natGateways: 1,
      enableDnsHostnames: true,
      enableDnsSupport: true,
      subnetConfiguration: [
        {
          name: `${prefix}-public`,
          subnetType: ec2.SubnetType.PUBLIC,
          cidrMask: 24,
          mapPublicIpOnLaunch: false,
        },
        {
          name: `${prefix}-private`,
          subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS,
          cidrMask: 24,
        },
      ],
    });

    this.vpc.addGatewayEndpoint('DynamoDbGatewayEndpoint', {
      service: ec2.GatewayVpcEndpointAwsService.DYNAMODB,
      subnets: [{ subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS }],
    });
    this.vpc.addGatewayEndpoint('S3GatewayEndpoint', {
      service: ec2.GatewayVpcEndpointAwsService.S3,
      subnets: [{ subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS }],
    });

    const albSecurityGroup = new ec2.SecurityGroup(this, 'AlbSecurityGroup', {
      vpc: this.vpc,
      securityGroupName: `${prefix}-alb-sg`,
      description: 'CDK lab ALB: public HTTP listener to the lab catalogue service only',
      allowAllOutbound: false,
    });
    albSecurityGroup.addIngressRule(
      ec2.Peer.anyIpv4(),
      ec2.Port.tcp(80),
      'Lab HTTP listener on port 80 (synthetic lab only; no TLS certificate in this minimal stack)',
    );

    const serviceSecurityGroup = new ec2.SecurityGroup(this, 'CatalogServiceSecurityGroup', {
      vpc: this.vpc,
      securityGroupName: `${prefix}-catalog-sg`,
      description: 'CDK lab catalogue task: ingress only from the lab ALB; HTTPS and DNS egress only',
      allowAllOutbound: false,
    });
    serviceSecurityGroup.addIngressRule(
      albSecurityGroup,
      ec2.Port.tcp(8080),
      'Catalogue traffic from the lab ALB only',
    );
    albSecurityGroup.addEgressRule(
      serviceSecurityGroup,
      ec2.Port.tcp(8080),
      'ALB to catalogue target only',
    );
    serviceSecurityGroup.addEgressRule(
      ec2.Peer.anyIpv4(),
      ec2.Port.tcp(443),
      'HTTPS to AWS APIs through the lab NAT gateway / gateway endpoints',
    );
    serviceSecurityGroup.addEgressRule(
      ec2.Peer.ipv4(LAB_VPC_CIDR),
      ec2.Port.udp(53),
      'DNS UDP to the VPC resolver',
    );
    serviceSecurityGroup.addEgressRule(
      ec2.Peer.ipv4(LAB_VPC_CIDR),
      ec2.Port.tcp(53),
      'DNS TCP to the VPC resolver',
    );

    this.repository = new ecr.Repository(this, 'CatalogRepository', {
      repositoryName: `${prefix}-catalog`,
      imageScanOnPush: true,
      imageTagMutability: ecr.TagMutability.IMMUTABLE,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      emptyOnDelete: true,
      lifecycleRules: [
        {
          rulePriority: 1,
          description: 'Expire untagged images after seven days',
          tagStatus: ecr.TagStatus.UNTAGGED,
          maxImageAge: cdk.Duration.days(7),
        },
        {
          rulePriority: 2,
          description: 'Retain only the five most recent images',
          tagStatus: ecr.TagStatus.ANY,
          maxImageCount: 5,
        },
      ],
    });

    this.logGroup = new logs.LogGroup(this, 'CatalogLogGroup', {
      logGroupName: `/aws/ecs/${prefix}/catalog-service`,
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    const errorMetricFilter = new logs.MetricFilter(this, 'CatalogErrorMetricFilter', {
      logGroup: this.logGroup,
      filterPattern: logs.FilterPattern.literal('ERROR'),
      metricNamespace: 'Ecommerce/Logs',
      metricName: 'catalog-service-errors',
      metricValue: '1',
      defaultValue: 0,
      unit: cloudwatch.Unit.COUNT,
    });

    new cloudwatch.Alarm(this, 'CatalogErrorAlarm', {
      alarmName: `${prefix}-catalog-errors`,
      alarmDescription:
        'CDK lab catalogue task logged ERROR lines; inspect the lab log group (no notification topic exists in this minimal stack)',
      metric: errorMetricFilter.metric({
        statistic: 'Sum',
        period: cdk.Duration.minutes(5),
      }),
      threshold: 1,
      evaluationPeriods: 1,
      comparisonOperator: cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
      treatMissingData: cloudwatch.TreatMissingData.NOT_BREACHING,
    });

    this.table = new dynamodb.Table(this, 'CatalogTable', {
      tableName: `${prefix}-catalog-table`,
      partitionKey: { name: 'PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'SK', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      encryption: dynamodb.TableEncryption.AWS_MANAGED,
      pointInTimeRecoverySpecification: { pointInTimeRecoveryEnabled: true },
      stream: dynamodb.StreamViewType.NEW_AND_OLD_IMAGES,
      deletionProtection: false,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.table.addGlobalSecondaryIndex({
      indexName: 'GSI1',
      partitionKey: { name: 'GSI1PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'GSI1SK', type: dynamodb.AttributeType.STRING },
      projectionType: dynamodb.ProjectionType.ALL,
    });

    const executionRole = new iam.Role(this, 'CatalogExecutionRole', {
      roleName: `${prefix}-catalog-execution-role`,
      assumedBy: new iam.ServicePrincipal('ecs-tasks.amazonaws.com'),
      description: 'CDK lab catalogue task execution role: pull image from the lab ECR repo and write lab logs only',
    });

    const taskRole = new iam.Role(this, 'CatalogTaskRole', {
      roleName: `${prefix}-catalog-task-role`,
      assumedBy: new iam.ServicePrincipal('ecs-tasks.amazonaws.com'),
      description: 'CDK lab catalogue task role: DynamoDB access to the lab catalogue table and its GSI only',
      inlinePolicies: {
        CatalogDynamoDbAccess: new iam.PolicyDocument({
          statements: [
            new iam.PolicyStatement({
              sid: 'CatalogDynamoDbAccess',
              actions: [
                'dynamodb:GetItem',
                'dynamodb:PutItem',
                'dynamodb:UpdateItem',
                'dynamodb:DeleteItem',
                'dynamodb:Query',
                'dynamodb:Scan',
                'dynamodb:ConditionCheckItem',
                'dynamodb:TransactWriteItems',
                'dynamodb:TransactGetItems',
                'dynamodb:DescribeTable',
              ],
              resources: [this.table.tableArn, `${this.table.tableArn}/index/*`],
            }),
          ],
        }),
      },
    });

    this.cluster = new ecs.Cluster(this, 'LabCluster', {
      clusterName: `${prefix}-cluster`,
      vpc: this.vpc,
      containerInsightsV2: ecs.ContainerInsights.ENABLED,
      enableFargateCapacityProviders: true,
    });

    const taskDefinition = new ecs.FargateTaskDefinition(this, 'CatalogTaskDefinition', {
      family: `${prefix}-catalog`,
      cpu: 512,
      memoryLimitMiB: 1024,
      runtimePlatform: {
        cpuArchitecture: ecs.CpuArchitecture.X86_64,
        operatingSystemFamily: ecs.OperatingSystemFamily.LINUX,
      },
      executionRole,
      taskRole,
    });

    taskDefinition.addContainer('catalog', {
      containerName: 'catalog-service',
      image: ecs.ContainerImage.fromEcrRepository(this.repository, labConfig.imageTag),
      essential: true,
      user: '10001',
      stopTimeout: cdk.Duration.seconds(30),
      portMappings: [{ containerPort: 8080, protocol: ecs.Protocol.TCP }],
      environment: {
        // The catalogue's application.yml defaults are local-only. A single space is a
        // deliberate blank override: CatalogDynamoDbConfig.hasText() treats it as absent,
        // selecting DefaultCredentialsProvider (ECS task role) and the regional AWS endpoint.
        CATALOG_DYNAMODB_ENDPOINT: ' ',
        CATALOG_DYNAMODB_REGION: cdk.Aws.REGION,
        CATALOG_DYNAMODB_ACCESS_KEY: ' ',
        CATALOG_DYNAMODB_SECRET_KEY: ' ',
        CATALOG_TABLE_NAME: this.table.tableName,
        CATALOG_AUTO_CREATE_TABLE: 'false',
        // Real catalogue switch controlling the @Scheduled outbox relay; event publication is
        // disabled. Outbox rows are still written to DynamoDB, but nothing is delivered.
        ECOMMERCE_OUTBOX_KAFKA_SCHEDULING_ENABLED: 'false',
        KAFKA_BOOTSTRAP_SERVERS: '127.0.0.1:19092',
        // No identity provider is deployed in this minimal ADR-0010 stack. Health endpoints stay
        // public; JWT-protected product APIs need an external issuer reachable over the lab NAT.
        OAUTH_ISSUER_URI: labConfig.oauthIssuerUri,
        OAUTH_AUDIENCE: 'catalog-service',
      },
      logging: new ecs.AwsLogDriver({
        streamPrefix: 'catalog',
        mode: ecs.AwsLogDriverMode.NON_BLOCKING,
        maxBufferSize: cdk.Size.mebibytes(25),
        logGroup: this.logGroup,
      }),
    });

    this.service = new ecs.FargateService(this, 'CatalogService', {
      serviceName: `${prefix}-catalog-service`,
      cluster: this.cluster,
      taskDefinition,
      desiredCount: labConfig.desiredCount,
      assignPublicIp: false,
      vpcSubnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      securityGroups: [serviceSecurityGroup],
      minHealthyPercent: 0,
      maxHealthyPercent: 100,
      healthCheckGracePeriod: cdk.Duration.seconds(60),
      circuitBreaker: { enable: true, rollback: true },
      enableExecuteCommand: false,
      enableECSManagedTags: true,
      propagateTags: ecs.PropagatedTagSource.SERVICE,
    });

    this.loadBalancer = new elbv2.ApplicationLoadBalancer(this, 'CatalogAlb', {
      loadBalancerName: `${prefix}-alb`,
      vpc: this.vpc,
      internetFacing: true,
      vpcSubnets: { subnetType: ec2.SubnetType.PUBLIC },
      securityGroup: albSecurityGroup,
      http2Enabled: true,
      idleTimeout: cdk.Duration.seconds(60),
      dropInvalidHeaderFields: true,
      deletionProtection: false,
    });

    const listener = this.loadBalancer.addListener('HttpListener', {
      port: 80,
      protocol: elbv2.ApplicationProtocol.HTTP,
      open: false,
    });
    listener.addTargets('CatalogTargets', {
      targetGroupName: `${prefix}-catalog-tg`,
      protocol: elbv2.ApplicationProtocol.HTTP,
      port: 8080,
      targets: [this.service],
      deregistrationDelay: cdk.Duration.seconds(30),
      healthCheck: {
        path: '/health/ready',
        protocol: elbv2.Protocol.HTTP,
        interval: cdk.Duration.seconds(15),
        timeout: cdk.Duration.seconds(5),
        healthyThresholdCount: 2,
        unhealthyThresholdCount: 3,
      },
    });

    new cdk.CfnOutput(this, 'LabPrefix', {
      value: prefix,
      description: 'Ownership prefix for every resource in this isolated CDK lab stack',
    });
    new cdk.CfnOutput(this, 'AlbDnsName', {
      value: this.loadBalancer.loadBalancerDnsName,
      description: 'Public DNS name of the lab ALB (HTTP only; synthetic lab)',
    });
    new cdk.CfnOutput(this, 'CatalogRepositoryUri', {
      value: this.repository.repositoryUri,
      description: 'ECR repository URI for the catalogue image',
    });
    new cdk.CfnOutput(this, 'CatalogTableName', {
      value: this.table.tableName,
      description: 'DynamoDB catalogue table owned by this CDK lab stack',
    });
    new cdk.CfnOutput(this, 'CatalogLogGroupName', {
      value: this.logGroup.logGroupName,
      description: 'CloudWatch log group for the lab catalogue task',
    });
    new cdk.CfnOutput(this, 'CatalogErrorAlarmName', {
      value: `${prefix}-catalog-errors`,
      description: 'CloudWatch alarm name for catalogue ERROR log lines',
    });
  }
}
