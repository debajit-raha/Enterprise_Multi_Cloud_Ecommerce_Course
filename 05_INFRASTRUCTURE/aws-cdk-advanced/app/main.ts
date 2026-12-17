import * as cdk from 'aws-cdk-lib';
import { ComputeStack } from '../stacks/compute-stack';
import { DataStack } from '../stacks/data-stack';
import { EcrStack } from '../stacks/ecr-stack';
import { EdgeStack } from '../stacks/edge-stack';
import { NetworkStack } from '../stacks/network-stack';
import { ObservabilityStack } from '../stacks/observability-stack';
import { loadAdvancedConfig } from '../stacks/advanced-config';

declare const process: { env: Record<string, string | undefined> };

const app = new cdk.App();
const config = loadAdvancedConfig();

const account = (process.env.CDK_DEFAULT_ACCOUNT ?? '').trim();
const region = (process.env.CDK_DEFAULT_REGION ?? '').trim();
// Keep local synth environment-agnostic. Only pass an explicit environment when both
// account and region are present (the CDK CLI may inject a region alone).
const env = account && region ? { account, region } : undefined;

const network = new NetworkStack(app, `${config.stackPrefix}-Network`, { env, config });
const ecr = new EcrStack(app, `${config.stackPrefix}-Ecr`, { env, config });
const data = new DataStack(app, `${config.stackPrefix}-Data`, { env, config });
const compute = new ComputeStack(app, `${config.stackPrefix}-Compute`, {
  env,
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
  env,
  config,
  vpc: network.vpc,
  albSecurityGroup: network.albSecurityGroup,
  serviceSecurityGroup: network.serviceSecurityGroup,
  services: compute.services,
});
new ObservabilityStack(app, `${config.stackPrefix}-Observability`, {
  env,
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

app.synth();
