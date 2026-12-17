import * as cdk from 'aws-cdk-lib';
import * as apigw from 'aws-cdk-lib/aws-apigateway';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as ecs from 'aws-cdk-lib/aws-ecs';
import * as elbv2 from 'aws-cdk-lib/aws-elasticloadbalancingv2';
import * as logs from 'aws-cdk-lib/aws-logs';
import { Construct } from 'constructs';
import { AdvancedConfig } from './advanced-config';

export interface EdgeStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
  readonly vpc: ec2.Vpc;
  readonly albSecurityGroup: ec2.SecurityGroup;
  readonly serviceSecurityGroup: ec2.SecurityGroup;
  readonly services: {
    readonly products: ecs.FargateService;
    readonly audit: ecs.FargateService;
    readonly invoices: ecs.FargateService;
  };
}

/**
 * Isolated edge stack: public ALB for lab smoke tests, internal NLB for private
 * service access, API Gateway VPC Link private integration with request
 * validation, usage plans/API keys and access logging.
 */
export class EdgeStack extends cdk.Stack {
  private readonly vpc: ec2.Vpc;
  public readonly alb: elbv2.ApplicationLoadBalancer;
  public readonly nlb: elbv2.NetworkLoadBalancer;
  public readonly restApi: apigw.RestApi;
  public readonly apiKey: apigw.IApiKey;
  public readonly apiLogGroup: logs.LogGroup;

  constructor(scope: Construct, id: string, props: EdgeStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);
    this.vpc = props.vpc;

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.alb = new elbv2.ApplicationLoadBalancer(this, 'PublicAlb', {
      loadBalancerName: `${config.prefix}-alb`,
      vpc: props.vpc,
      internetFacing: true,
      vpcSubnets: { subnetType: ec2.SubnetType.PUBLIC },
      securityGroup: props.albSecurityGroup,
      dropInvalidHeaderFields: true,
      http2Enabled: true,
      idleTimeout: cdk.Duration.seconds(60),
    });

    this.nlb = new elbv2.NetworkLoadBalancer(this, 'InternalNlb', {
      loadBalancerName: `${config.prefix}-nlb`,
      vpc: props.vpc,
      internetFacing: false,
      vpcSubnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      crossZoneEnabled: true,
    });

    const nlbProducts = this.networkTargetGroup('NlbProductsTargetGroup', 'cdk-adv-nlb-products', props.services.products);
    const nlbAudit = this.networkTargetGroup('NlbAuditTargetGroup', 'cdk-adv-nlb-audit', props.services.audit);
    const nlbInvoices = this.networkTargetGroup('NlbInvoicesTargetGroup', 'cdk-adv-nlb-invoices', props.services.invoices);

    new elbv2.NetworkListener(this, 'ProductsListener', {
      loadBalancer: this.nlb,
      port: 8081,
      protocol: elbv2.Protocol.TCP,
      defaultTargetGroups: [nlbProducts],
    });
    new elbv2.NetworkListener(this, 'AuditListener', {
      loadBalancer: this.nlb,
      port: 8082,
      protocol: elbv2.Protocol.TCP,
      defaultTargetGroups: [nlbAudit],
    });
    new elbv2.NetworkListener(this, 'InvoicesListener', {
      loadBalancer: this.nlb,
      port: 8083,
      protocol: elbv2.Protocol.TCP,
      defaultTargetGroups: [nlbInvoices],
    });

    const vpcLink = new apigw.VpcLink(this, 'NlbVpcLink', {
      vpcLinkName: `${config.prefix}-vpclink`,
      description: 'Advanced lab API Gateway private integration to the internal NLB',
      targets: [this.nlb],
    });

    this.apiLogGroup = new logs.LogGroup(this, 'ApiAccessLogGroup', {
      logGroupName: `/aws/apigateway/${config.prefix}/access`,
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });

    this.restApi = new apigw.RestApi(this, 'LabRestApi', {
      restApiName: `${config.prefix}-api`,
      description: 'Advanced isolated lab API Gateway with VPC Link private integration',
      endpointTypes: [apigw.EndpointType.REGIONAL],
      cloudWatchRole: true,
      deployOptions: {
        stageName: 'lab',
        loggingLevel: apigw.MethodLoggingLevel.INFO,
        dataTraceEnabled: false,
        metricsEnabled: true,
        tracingEnabled: true,
        throttlingBurstLimit: 50,
        throttlingRateLimit: 25,
        accessLogDestination: new apigw.LogGroupLogDestination(this.apiLogGroup),
        accessLogFormat: apigw.AccessLogFormat.jsonWithStandardFields(),
      },
      defaultCorsPreflightOptions: {
        allowOrigins: ['https://lab.invalid'],
        allowMethods: apigw.Cors.ALL_METHODS,
        allowHeaders: ['Content-Type', 'Authorization', 'X-Amz-Date', 'X-Api-Key'],
      },
    });

    const validator = this.restApi.addRequestValidator('BodyValidator', {
      requestValidatorName: 'body-and-params',
      validateRequestBody: true,
      validateRequestParameters: true,
    });

    const productModel = this.restApi.addModel('ProductModel', {
      contentType: 'application/json',
      modelName: 'ProductRequest',
      schema: {
        type: apigw.JsonSchemaType.OBJECT,
        required: ['name', 'price'],
        properties: {
          name: { type: apigw.JsonSchemaType.STRING },
          price: { type: apigw.JsonSchemaType.NUMBER },
          description: { type: apigw.JsonSchemaType.STRING },
        },
      },
    });

    const invoiceModel = this.restApi.addModel('InvoiceModel', {
      contentType: 'application/json',
      modelName: 'InvoiceRequest',
      schema: {
        type: apigw.JsonSchemaType.OBJECT,
        required: ['orderId', 'amount'],
        properties: {
          orderId: { type: apigw.JsonSchemaType.STRING },
          amount: { type: apigw.JsonSchemaType.NUMBER },
          currency: { type: apigw.JsonSchemaType.STRING },
        },
      },
    });

    const products = this.restApi.root.addResource('products');
    products.addMethod('GET', this.vpcIntegration(this.nlb, vpcLink, 8081), {
      apiKeyRequired: true,
      requestValidator: validator,
    });
    products.addMethod('POST', this.vpcIntegration(this.nlb, vpcLink, 8081), {
      apiKeyRequired: true,
      requestValidator: validator,
      requestModels: { 'application/json': productModel },
    });

    const audit = this.restApi.root.addResource('audit');
    audit.addMethod('GET', this.vpcIntegration(this.nlb, vpcLink, 8082), {
      apiKeyRequired: true,
      requestValidator: validator,
    });

    const invoices = this.restApi.root.addResource('invoices');
    invoices.addMethod('GET', this.vpcIntegration(this.nlb, vpcLink, 8083), {
      apiKeyRequired: true,
      requestValidator: validator,
    });
    invoices.addMethod('POST', this.vpcIntegration(this.nlb, vpcLink, 8083), {
      apiKeyRequired: true,
      requestValidator: validator,
      requestModels: { 'application/json': invoiceModel },
    });

    this.apiKey = this.restApi.addApiKey('LabApiKey', {
      apiKeyName: `${config.prefix}-api-key`,
      description: 'Advanced lab API key; value is generated by API Gateway and never committed',
    });
    const usagePlan = this.restApi.addUsagePlan('LabUsagePlan', {
      name: `${config.prefix}-usage-plan`,
      description: 'Advanced lab usage plan: daily quota and burst/rate throttles',
      throttle: { rateLimit: 25, burstLimit: 50 },
      quota: { limit: 1000, period: apigw.Period.DAY },
    });
    usagePlan.addApiKey(this.apiKey);
    usagePlan.addApiStage({ stage: this.restApi.deploymentStage });

    const albProducts = this.applicationTargetGroup('AlbProductsTargetGroup', 'cdk-adv-alb-products', props.services.products);
    const albAudit = this.applicationTargetGroup('AlbAuditTargetGroup', 'cdk-adv-alb-audit', props.services.audit);
    const albInvoices = this.applicationTargetGroup('AlbInvoicesTargetGroup', 'cdk-adv-alb-invoices', props.services.invoices);

    const listener = this.alb.addListener('HttpListener', {
      port: 80,
      protocol: elbv2.ApplicationProtocol.HTTP,
      defaultTargetGroups: [albProducts],
    });
    listener.addTargetGroups('AuditRule', {
      priority: 10,
      conditions: [elbv2.ListenerCondition.pathPatterns(['/audit', '/audit/*'])],
      targetGroups: [albAudit],
    });
    listener.addTargetGroups('InvoicesRule', {
      priority: 20,
      conditions: [elbv2.ListenerCondition.pathPatterns(['/invoices', '/invoices/*'])],
      targetGroups: [albInvoices],
    });

    new cdk.CfnOutput(this, 'ApiUrl', { value: this.restApi.url });
    new cdk.CfnOutput(this, 'ApiKeyId', { value: this.apiKey.keyId });
    new cdk.CfnOutput(this, 'AlbDnsName', { value: this.alb.loadBalancerDnsName });
    new cdk.CfnOutput(this, 'NlbDnsName', { value: this.nlb.loadBalancerDnsName });
    new cdk.CfnOutput(this, 'VpcLinkId', { value: vpcLink.vpcLinkId });
  }

  private vpcIntegration(
    nlb: elbv2.NetworkLoadBalancer,
    vpcLink: apigw.VpcLink,
    port: number,
  ): apigw.Integration {
    return new apigw.Integration({
      type: apigw.IntegrationType.HTTP_PROXY,
      integrationHttpMethod: 'ANY',
      uri: `http://${nlb.loadBalancerDnsName}:${port}`,
      options: {
        connectionType: apigw.ConnectionType.VPC_LINK,
        vpcLink,
        timeout: cdk.Duration.seconds(29),
      },
    });
  }

  private networkTargetGroup(
    id: string,
    targetGroupName: string,
    service: ecs.FargateService,
  ): elbv2.NetworkTargetGroup {
    const group = new elbv2.NetworkTargetGroup(this, id, {
      targetGroupName,
      vpc: this.vpc,
      port: 8080,
      protocol: elbv2.Protocol.TCP,
      targetType: elbv2.TargetType.IP,
      deregistrationDelay: cdk.Duration.seconds(30),
      healthCheck: {
        protocol: elbv2.Protocol.HTTP,
        path: '/health/ready',
        healthyThresholdCount: 2,
        unhealthyThresholdCount: 3,
        interval: cdk.Duration.seconds(30),
        timeout: cdk.Duration.seconds(5),
      },
    });
    group.addTarget(service);
    return group;
  }

  private applicationTargetGroup(
    id: string,
    targetGroupName: string,
    service: ecs.FargateService,
  ): elbv2.ApplicationTargetGroup {
    const group = new elbv2.ApplicationTargetGroup(this, id, {
      targetGroupName,
      vpc: this.vpc,
      port: 8080,
      protocol: elbv2.ApplicationProtocol.HTTP,
      targetType: elbv2.TargetType.IP,
      deregistrationDelay: cdk.Duration.seconds(30),
      healthCheck: {
        path: '/health/ready',
        protocol: elbv2.Protocol.HTTP,
        healthyThresholdCount: 2,
        unhealthyThresholdCount: 3,
        interval: cdk.Duration.seconds(30),
        timeout: cdk.Duration.seconds(5),
        healthyHttpCodes: '200',
      },
    });
    group.addTarget(service);
    return group;
  }
}
