import * as cdk from 'aws-cdk-lib';
import * as budgets from 'aws-cdk-lib/aws-budgets';
import * as cloudwatch from 'aws-cdk-lib/aws-cloudwatch';
import * as actions from 'aws-cdk-lib/aws-cloudwatch-actions';
import * as dynamodb from 'aws-cdk-lib/aws-dynamodb';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as elbv2 from 'aws-cdk-lib/aws-elasticloadbalancingv2';
import * as logs from 'aws-cdk-lib/aws-logs';
import * as sns from 'aws-cdk-lib/aws-sns';
import * as sqs from 'aws-cdk-lib/aws-sqs';
import * as xray from 'aws-cdk-lib/aws-xray';
import { Construct } from 'constructs';
import { AdvancedConfig } from './advanced-config';

export interface ObservabilityStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
  readonly services: {
    readonly products: ecs.FargateService;
    readonly audit: ecs.FargateService;
    readonly invoices: ecs.FargateService;
  };
  readonly logGroups: {
    readonly products: logs.LogGroup;
    readonly audit: logs.LogGroup;
    readonly invoices: logs.LogGroup;
  };
  readonly tables: {
    readonly products: dynamodb.Table;
    readonly invoices: dynamodb.Table;
    readonly audit: dynamodb.Table;
  };
  readonly queues: {
    readonly invoice: sqs.Queue;
    readonly productEvents: sqs.Queue;
    readonly productFailure: sqs.Queue;
  };
  readonly dlqs: {
    readonly invoice: sqs.Queue;
    readonly productEvents: sqs.Queue;
    readonly productFailure: sqs.Queue;
  };
  readonly restApi: import('aws-cdk-lib/aws-apigateway').RestApi;
  readonly alb: elbv2.ApplicationLoadBalancer;
}

/**
 * Operational visibility stack: CloudWatch dashboard, alarms routed to an SNS
 * topic, X-Ray group/sampling rule and a monthly cost budget.
 */
export class ObservabilityStack extends cdk.Stack {
  public readonly dashboard: cloudwatch.Dashboard;
  public readonly alarmTopic: sns.Topic;
  public readonly alarms: cloudwatch.Alarm[];

  constructor(scope: Construct, id: string, props: ObservabilityStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.alarmTopic = new sns.Topic(this, 'AlarmTopic', {
      topicName: `${config.prefix}-alarms`,
      displayName: 'Advanced lab operational alarms',
      enforceSSL: true,
    });
    const alarmAction = new actions.SnsAction(this.alarmTopic);

    this.dashboard = new cloudwatch.Dashboard(this, 'LabDashboard', {
      dashboardName: `${config.prefix}-operations`,
    });

    this.dashboard.addWidgets(
      new cloudwatch.GraphWidget({
        title: 'ECS CPU utilization by service',
        left: [
          props.services.products.metricCpuUtilization(),
          props.services.audit.metricCpuUtilization(),
          props.services.invoices.metricCpuUtilization(),
        ],
        width: 12,
      }),
      new cloudwatch.GraphWidget({
        title: 'ECS memory utilization by service',
        left: [
          props.services.products.metricMemoryUtilization(),
          props.services.audit.metricMemoryUtilization(),
          props.services.invoices.metricMemoryUtilization(),
        ],
        width: 12,
      }),
      new cloudwatch.GraphWidget({
        title: 'Public ALB requests and 5xx',
        left: [
          props.alb.metrics.requestCount({ statistic: 'Sum' }),
          props.alb.metrics.httpCodeElb(elbv2.HttpCodeElb.ELB_5XX_COUNT, { statistic: 'Sum' }),
        ],
        width: 12,
      }),
      new cloudwatch.GraphWidget({
        title: 'API Gateway requests, 5xx and latency',
        left: [
          props.restApi.metricCount({ statistic: 'Sum' }),
          props.restApi.metricServerError({ statistic: 'Sum' }),
          props.restApi.metricLatency({ statistic: 'p95' }),
        ],
        width: 12,
      }),
      new cloudwatch.GraphWidget({
        title: 'DynamoDB consumed read capacity',
        left: [
          props.tables.products.metricConsumedReadCapacityUnits(),
          props.tables.invoices.metricConsumedReadCapacityUnits(),
          props.tables.audit.metricConsumedReadCapacityUnits(),
        ],
        width: 12,
      }),
      new cloudwatch.GraphWidget({
        title: 'SQS oldest message age',
        left: [
          props.queues.invoice.metricApproximateAgeOfOldestMessage({ statistic: 'Maximum' }),
          props.queues.productEvents.metricApproximateAgeOfOldestMessage({ statistic: 'Maximum' }),
          props.queues.productFailure.metricApproximateAgeOfOldestMessage({ statistic: 'Maximum' }),
        ],
        width: 12,
      }),
    );

    const alarmList: cloudwatch.Alarm[] = [];

    alarmList.push(
      this.createAlarm('Alb5xxAlarm', 'Public ALB 5xx responses', props.alb.metrics.httpCodeElb(
        elbv2.HttpCodeElb.ELB_5XX_COUNT,
        { statistic: 'Sum', period: cdk.Duration.minutes(5) },
      ), 5, cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD, 'ALB returned 5 or more 5xx responses in 5 minutes'),
    );
    alarmList.push(
      this.createAlarm('Api5xxAlarm', 'API Gateway 5xx responses', props.restApi.metricServerError(
        { statistic: 'Sum', period: cdk.Duration.minutes(5) },
      ), 5, cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD, 'API Gateway returned 5 or more 5xx responses in 5 minutes'),
    );

    const services: Array<[string, ecs.FargateService]> = [
      ['Products', props.services.products],
      ['Audit', props.services.audit],
      ['Invoices', props.services.invoices],
    ];
    for (const [label, service] of services) {
      alarmList.push(
        this.createAlarm(
          `${label}CpuAlarm`,
          `${label} ECS CPU high`,
          service.metricCpuUtilization({ period: cdk.Duration.minutes(5) }),
          80,
          cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
          `${label} service CPU utilization is at or above 80% for 2 periods`,
        ),
      );
      alarmList.push(
        this.createAlarm(
          `${label}MemoryAlarm`,
          `${label} ECS memory high`,
          service.metricMemoryUtilization({ period: cdk.Duration.minutes(5) }),
          85,
          cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
          `${label} service memory utilization is at or above 85% for 2 periods`,
        ),
      );
    }

    const tables: Array<[string, dynamodb.Table]> = [
      ['Products', props.tables.products],
      ['Invoices', props.tables.invoices],
      ['Audit', props.tables.audit],
    ];
    for (const [label, table] of tables) {
      const metrics = ['GetItem', 'PutItem', 'Query', 'Scan'].map((operation) =>
        table.metricThrottledRequestsForOperation(operation, {
          statistic: 'Sum',
          period: cdk.Duration.minutes(5),
          label: `${label} ${operation} throttles`,
        }),
      );
      const expression = new cloudwatch.MathExpression({
        expression: metrics.map((_, index) => `m${index}`).join(' + '),
        usingMetrics: Object.fromEntries(metrics.map((metric, index) => [`m${index}`, metric])),
        period: cdk.Duration.minutes(5),
        label: `${label} table throttled requests`,
      });
      alarmList.push(
        this.createAlarm(
          `${label}ThrottleAlarm`,
          `${label} DynamoDB throttles`,
          expression,
          1,
          cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
          `${label} DynamoDB table reported one or more throttled requests in 5 minutes`,
        ),
      );
    }

    const queues: Array<[string, sqs.Queue]> = [
      ['Invoice', props.queues.invoice],
      ['ProductEvents', props.queues.productEvents],
      ['ProductFailure', props.queues.productFailure],
    ];
    for (const [label, queue] of queues) {
      alarmList.push(
        this.createAlarm(
          `${label}AgeAlarm`,
          `${label} SQS oldest message age`,
          queue.metricApproximateAgeOfOldestMessage({ statistic: 'Maximum', period: cdk.Duration.minutes(5) }),
          300,
          cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
          `${label} queue oldest message is at or above 300 seconds`,
        ),
      );
    }

    const dlqs: Array<[string, sqs.Queue]> = [
      ['Invoice', props.dlqs.invoice],
      ['ProductEvents', props.dlqs.productEvents],
      ['ProductFailure', props.dlqs.productFailure],
    ];
    for (const [label, queue] of dlqs) {
      alarmList.push(
        this.createAlarm(
          `${label}DlqAlarm`,
          `${label} DLQ not empty`,
          queue.metricApproximateNumberOfMessagesVisible({ statistic: 'Maximum', period: cdk.Duration.minutes(5) }),
          1,
          cloudwatch.ComparisonOperator.GREATER_THAN_OR_EQUAL_TO_THRESHOLD,
          `${label} dead-letter queue has one or more visible messages`,
        ),
      );
    }

    for (const alarm of alarmList) {
      alarm.addAlarmAction(alarmAction);
    }
    this.alarms = alarmList;

    new xray.CfnGroup(this, 'LabXRayGroup', {
      groupName: `${config.prefix}-svc`,
      filterExpression: `service("${config.prefix}-products-service") OR service("${config.prefix}-audit-service") OR service("${config.prefix}-invoices-service")`,
      insightsConfiguration: {
        insightsEnabled: true,
        notificationsEnabled: false,
      },
    });

    new xray.CfnSamplingRule(this, 'LabSamplingRule', {
      samplingRule: {
        ruleName: `${config.prefix}-default`,
        priority: 100,
        fixedRate: 0.05,
        reservoirSize: 1,
        host: '*',
        httpMethod: '*',
        urlPath: '*',
        serviceName: '*',
        serviceType: '*',
        resourceArn: '*',
        version: 1,
      },
    });

    new budgets.CfnBudget(this, 'LabMonthlyBudget', {
      budget: {
        budgetType: 'COST',
        timeUnit: 'MONTHLY',
        budgetLimit: {
          amount: 25,
          unit: 'USD',
        },
      },
    });
  }

  private createAlarm(
    id: string,
    alarmName: string,
    metric: cloudwatch.IMetric,
    threshold: number,
    comparison: cloudwatch.ComparisonOperator,
    description: string,
  ): cloudwatch.Alarm {
    const alarm = new cloudwatch.Alarm(this, id, {
      alarmName: `${this.stackName}-${id}`,
      alarmDescription: description,
      metric,
      threshold,
      evaluationPeriods: 2,
      comparisonOperator: comparison,
      treatMissingData: cloudwatch.TreatMissingData.NOT_BREACHING,
    });
    return alarm;
  }
}
