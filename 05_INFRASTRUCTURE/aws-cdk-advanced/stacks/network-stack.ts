import * as cdk from 'aws-cdk-lib';
import * as ec2 from 'aws-cdk-lib/aws-ec2';
import * as logs from 'aws-cdk-lib/aws-logs';
import { Construct } from 'constructs';
import { ADVANCED_VPC_CIDR, AdvancedConfig } from './advanced-config';

export interface NetworkStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
}

/**
 * Advanced isolated network foundation: its own multi-AZ VPC, public/private
 * subnets, NAT, gateway/interface endpoints, flow logs and least-privilege
 * security groups. It shares nothing with Terraform or the reference 51 lab.
 */
export class NetworkStack extends cdk.Stack {
  public readonly vpc: ec2.Vpc;
  public readonly albSecurityGroup: ec2.SecurityGroup;
  public readonly serviceSecurityGroup: ec2.SecurityGroup;
  public readonly flowLogGroup: logs.LogGroup;

  constructor(scope: Construct, id: string, props: NetworkStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.vpc = new ec2.Vpc(this, 'AdvancedVpc', {
      vpcName: `${config.prefix}-vpc`,
      ipAddresses: ec2.IpAddresses.cidr(ADVANCED_VPC_CIDR),
      maxAzs: 2,
      natGateways: 1,
      enableDnsHostnames: true,
      enableDnsSupport: true,
      subnetConfiguration: [
        {
          name: `${config.prefix}-public`,
          subnetType: ec2.SubnetType.PUBLIC,
          cidrMask: 24,
          mapPublicIpOnLaunch: false,
        },
        {
          name: `${config.prefix}-private`,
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

    // PrivateLink endpoints keep ECR pulls, CloudWatch Logs and STS traffic
    // inside the VPC. SQS/SNS/S3/DynamoDB use gateway endpoints or NAT.
    this.vpc.addInterfaceEndpoint('EcrApiEndpoint', {
      service: ec2.InterfaceVpcEndpointAwsService.ECR,
      subnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      privateDnsEnabled: true,
    });
    this.vpc.addInterfaceEndpoint('EcrDockerEndpoint', {
      service: ec2.InterfaceVpcEndpointAwsService.ECR_DOCKER,
      subnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      privateDnsEnabled: true,
    });
    this.vpc.addInterfaceEndpoint('CloudWatchLogsEndpoint', {
      service: ec2.InterfaceVpcEndpointAwsService.CLOUDWATCH_LOGS,
      subnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      privateDnsEnabled: true,
    });
    this.vpc.addInterfaceEndpoint('StsEndpoint', {
      service: ec2.InterfaceVpcEndpointAwsService.STS,
      subnets: { subnetType: ec2.SubnetType.PRIVATE_WITH_EGRESS },
      privateDnsEnabled: true,
    });

    this.flowLogGroup = new logs.LogGroup(this, 'VpcFlowLogGroup', {
      logGroupName: `/aws/vpc/${config.prefix}/flow-logs`,
      retention: logs.RetentionDays.ONE_WEEK,
      removalPolicy: cdk.RemovalPolicy.DESTROY,
    });
    new ec2.FlowLog(this, 'VpcFlowLog', {
      resourceType: ec2.FlowLogResourceType.fromVpc(this.vpc),
      destination: ec2.FlowLogDestination.toCloudWatchLogs(this.flowLogGroup),
      trafficType: ec2.FlowLogTrafficType.ALL,
    });

    this.albSecurityGroup = new ec2.SecurityGroup(this, 'AlbSecurityGroup', {
      vpc: this.vpc,
      securityGroupName: `${config.prefix}-alb-sg`,
      description: 'Advanced lab public ALB: HTTP 80 ingress only; egress only to service port 8080',
      allowAllOutbound: false,
    });
    this.albSecurityGroup.addIngressRule(
      ec2.Peer.anyIpv4(),
      ec2.Port.tcp(80),
      'Lab HTTP listener on port 80 (synthetic lab only; TLS/WAF are separate optional extensions)',
    );

    this.serviceSecurityGroup = new ec2.SecurityGroup(this, 'ServiceSecurityGroup', {
      vpc: this.vpc,
      securityGroupName: `${config.prefix}-service-sg`,
      description: 'Advanced lab services: ingress only from the ALB and VPC-local NLB/API Gateway paths; HTTPS and DNS egress',
      allowAllOutbound: false,
    });
    this.serviceSecurityGroup.addIngressRule(
      this.albSecurityGroup,
      ec2.Port.tcp(8080),
      'Application traffic from the public ALB only',
    );
    this.serviceSecurityGroup.addIngressRule(
      ec2.Peer.ipv4(ADVANCED_VPC_CIDR),
      ec2.Port.tcp(8080),
      'VPC-local traffic from the internal NLB/API Gateway path and target health checks',
    );
    this.albSecurityGroup.addEgressRule(
      this.serviceSecurityGroup,
      ec2.Port.tcp(8080),
      'ALB to service targets only',
    );
    this.serviceSecurityGroup.addEgressRule(
      ec2.Peer.anyIpv4(),
      ec2.Port.tcp(443),
      'HTTPS to AWS APIs through the NAT gateway or interface endpoints',
    );
    this.serviceSecurityGroup.addEgressRule(
      ec2.Peer.ipv4(ADVANCED_VPC_CIDR),
      ec2.Port.udp(53),
      'DNS UDP to the VPC resolver',
    );
    this.serviceSecurityGroup.addEgressRule(
      ec2.Peer.ipv4(ADVANCED_VPC_CIDR),
      ec2.Port.tcp(53),
      'DNS TCP to the VPC resolver',
    );
  }
}
