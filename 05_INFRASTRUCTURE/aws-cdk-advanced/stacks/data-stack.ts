import * as cdk from 'aws-cdk-lib';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as iam from 'aws-cdk-lib/aws-iam';
import * as kms from 'aws-cdk-lib/aws-kms';
import * as s3 from 'aws-cdk-lib/aws-s3';
import * as s3n from 'aws-cdk-lib/aws-s3-notifications';
import * as sns from 'aws-cdk-lib/aws-sns';
import * as subs from 'aws-cdk-lib/aws-sns-subscriptions';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import { Construct } from 'constructs';
import { AdvancedConfig } from './advanced-config';

export interface DataStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
}

/**
 * Advanced isolated data/messaging stack: DynamoDB tables with composite keys,
 * GSIs, streams, PITR, on-demand and provisioned/autoscaling capacity, an S3
 * invoice bucket with lifecycle and event notification, SQS queues/DLQs and
 * SNS topics with filtered SQS fan-out and subscription DLQs.
 */
export class DataStack extends cdk.Stack {
  public readonly productsTable: dynamodb.Table;
  public readonly invoicesTable: dynamodb.Table;
  public readonly auditTable: dynamodb.Table;
  public readonly invoiceBucket: s3.Bucket;
  public readonly invoiceQueue: sqs.Queue;
  public readonly invoiceDlq: sqs.Queue;
  public readonly productEventsQueue: sqs.Queue;
  public readonly productEventsDlq: sqs.Queue;
  public readonly productFailureQueue: sqs.Queue;
  public readonly productFailureDlq: sqs.Queue;
  public readonly productEventsTopic: sns.Topic;
  public readonly productFailureTopic: sns.Topic;

  constructor(scope: Construct, id: string, props: DataStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.productsTable = new dynamodb.Table(this, 'ProductsTable', {
      tableName: `${config.prefix}-products`,
      partitionKey: { name: 'PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'SK', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      encryption: dynamodb.TableEncryption.AWS_MANAGED,
      pointInTimeRecoverySpecification: { pointInTimeRecoveryEnabled: true },
      stream: dynamodb.StreamViewType.NEW_AND_OLD_IMAGES,
      deletionProtection: false,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.productsTable.addGlobalSecondaryIndex({
      indexName: 'GSI1',
      partitionKey: { name: 'GSI1PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'GSI1SK', type: dynamodb.AttributeType.STRING },
      projectionType: dynamodb.ProjectionType.ALL,
    });

    this.invoicesTable = new dynamodb.Table(this, 'InvoicesTable', {
      tableName: `${config.prefix}-invoices`,
      partitionKey: { name: 'PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'SK', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PAY_PER_REQUEST,
      encryption: dynamodb.TableEncryption.AWS_MANAGED,
      pointInTimeRecoverySpecification: { pointInTimeRecoveryEnabled: true },
      stream: dynamodb.StreamViewType.NEW_AND_OLD_IMAGES,
      deletionProtection: false,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.invoicesTable.addGlobalSecondaryIndex({
      indexName: 'GSI1',
      partitionKey: { name: 'GSI1PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'GSI1SK', type: dynamodb.AttributeType.STRING },
      projectionType: dynamodb.ProjectionType.ALL,
    });
    this.invoicesTable.addGlobalSecondaryIndex({
      indexName: 'GSI2',
      partitionKey: { name: 'GSI2PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'GSI2SK', type: dynamodb.AttributeType.STRING },
      projectionType: dynamodb.ProjectionType.KEYS_ONLY,
    });

    this.auditTable = new dynamodb.Table(this, 'AuditTable', {
      tableName: `${config.prefix}-audit`,
      partitionKey: { name: 'PK', type: dynamodb.AttributeType.STRING },
      sortKey: { name: 'SK', type: dynamodb.AttributeType.STRING },
      billingMode: dynamodb.BillingMode.PROVISIONED,
      readCapacity: 5,
      writeCapacity: 5,
      encryption: dynamodb.TableEncryption.AWS_MANAGED,
      pointInTimeRecoverySpecification: { pointInTimeRecoveryEnabled: true },
      stream: dynamodb.StreamViewType.NEW_IMAGE,
      deletionProtection: false,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.auditTable.autoScaleReadCapacity({ minCapacity: 5, maxCapacity: 50 })
      .scaleOnUtilization({ targetUtilizationPercent: 70 });
    this.auditTable.autoScaleWriteCapacity({ minCapacity: 5, maxCapacity: 50 })
      .scaleOnUtilization({ targetUtilizationPercent: 70 });

    this.invoiceDlq = new sqs.Queue(this, 'InvoiceEventsDlq', {
      queueName: `${config.prefix}-invoice-events-dlq`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      retentionPeriod: cdk.Duration.days(14),
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.invoiceQueue = new sqs.Queue(this, 'InvoiceEventsQueue', {
      queueName: `${config.prefix}-invoice-events`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      visibilityTimeout: cdk.Duration.seconds(60),
      retentionPeriod: cdk.Duration.days(4),
      receiveMessageWaitTime: cdk.Duration.seconds(20),
      deadLetterQueue: { queue: this.invoiceDlq, maxReceiveCount: 3 },
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    this.productEventsDlq = new sqs.Queue(this, 'ProductEventsDlq', {
      queueName: `${config.prefix}-product-events-dlq`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      retentionPeriod: cdk.Duration.days(14),
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.productEventsQueue = new sqs.Queue(this, 'ProductEventsQueue', {
      queueName: `${config.prefix}-product-events`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      visibilityTimeout: cdk.Duration.seconds(60),
      retentionPeriod: cdk.Duration.days(4),
      receiveMessageWaitTime: cdk.Duration.seconds(20),
      deadLetterQueue: { queue: this.productEventsDlq, maxReceiveCount: 3 },
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    this.productFailureDlq = new sqs.Queue(this, 'ProductFailureDlq', {
      queueName: `${config.prefix}-product-failure-dlq`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      retentionPeriod: cdk.Duration.days(14),
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    this.productFailureQueue = new sqs.Queue(this, 'ProductFailureQueue', {
      queueName: `${config.prefix}-product-failure`,
      encryption: sqs.QueueEncryption.SQS_MANAGED,
      visibilityTimeout: cdk.Duration.seconds(60),
      retentionPeriod: cdk.Duration.days(4),
      receiveMessageWaitTime: cdk.Duration.seconds(20),
      deadLetterQueue: { queue: this.productFailureDlq, maxReceiveCount: 3 },
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    const snsKey = kms.Alias.fromAliasName(this, 'SnsManagedKey', 'alias/aws/sns');
    this.productEventsTopic = new sns.Topic(this, 'ProductEventsTopic', {
      topicName: `${config.prefix}-product-events`,
      displayName: 'Advanced lab product events',
      masterKey: snsKey,
      enforceSSL: true,
    });
    this.productFailureTopic = new sns.Topic(this, 'ProductFailureTopic', {
      topicName: `${config.prefix}-product-failure`,
      displayName: 'Advanced lab product failure events',
      masterKey: snsKey,
      enforceSSL: true,
    });

    this.allowSnsToQueue(this.productEventsTopic, this.productEventsQueue);
    this.allowSnsToQueue(this.productFailureTopic, this.productFailureQueue);

    this.productEventsTopic.addSubscription(new subs.SqsSubscription(this.productEventsQueue, {
      rawMessageDelivery: true,
      filterPolicy: {
        eventType: sns.SubscriptionFilter.stringFilter({
          allowlist: ['ProductCreated', 'ProductUpdated', 'ProductDeleted'],
        }),
      },
      deadLetterQueue: this.productEventsDlq,
    }));

    this.productFailureTopic.addSubscription(new subs.SqsSubscription(this.productFailureQueue, {
      rawMessageDelivery: true,
      filterPolicy: {
        eventType: sns.SubscriptionFilter.stringFilter({
          allowlist: ['ProductPublishFailed', 'ProductValidationFailed'],
        }),
      },
      deadLetterQueue: this.productFailureDlq,
    }));

    this.invoiceBucket = new s3.Bucket(this, 'InvoiceBucket', {
      encryption: s3.BucketEncryption.S3_MANAGED,
      blockPublicAccess: s3.BlockPublicAccess.BLOCK_ALL,
      objectOwnership: s3.ObjectOwnership.BUCKET_OWNER_ENFORCED,
      enforceSSL: true,
      versioned: true,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
      autoDeleteObjects: true,
      cors: [
        {
          allowedMethods: [s3.HttpMethods.GET, s3.HttpMethods.PUT],
          allowedOrigins: ['https://lab.invalid'],
          allowedHeaders: ['*'],
          exposedHeaders: ['ETag'],
          maxAge: 3000,
        },
      ],
      lifecycleRules: [
        {
          id: 'abort-incomplete-multipart',
          enabled: true,
          abortIncompleteMultipartUploadAfter: cdk.Duration.days(1),
        },
        {
          id: 'expire-noncurrent-versions',
          enabled: true,
          noncurrentVersionExpiration: cdk.Duration.days(30),
        },
        {
          id: 'archive-to-infrequent-access',
          enabled: true,
          transitions: [
            {
              storageClass: s3.StorageClass.INFREQUENT_ACCESS,
              transitionAfter: cdk.Duration.days(30),
            },
          ],
        },
      ],
    });

    this.invoiceBucket.addEventNotification(
      s3.EventType.OBJECT_CREATED,
      new s3n.SqsDestination(this.invoiceQueue),
      { prefix: 'invoices/' },
    );
  }

  private allowSnsToQueue(topic: sns.Topic, queue: sqs.Queue): void {
    queue.addToResourcePolicy(
      new iam.PolicyStatement({
        sid: 'AllowSnsDelivery',
        effect: iam.Effect.ALLOW,
        principals: [new iam.ServicePrincipal('sns.amazonaws.com')],
        actions: ['sqs:SendMessage'],
        resources: [queue.queueArn],
        conditions: {
          ArnEquals: { 'aws:SourceArn': topic.topicArn },
        },
      }),
    );
  }
}
