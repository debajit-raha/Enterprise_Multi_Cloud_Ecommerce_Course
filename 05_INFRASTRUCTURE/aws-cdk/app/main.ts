import * as cdk from 'aws-cdk-lib';
import { EcomCdkLabStack } from '../stacks/ecom-cdk-lab-stack';
import { loadLabConfig } from '../stacks/lab-config';

declare const process: { env: Record<string, string | undefined> };

const app = new cdk.App();
const labConfig = loadLabConfig();

const account = (process.env.CDK_DEFAULT_ACCOUNT ?? '').trim();
const region = (process.env.CDK_DEFAULT_REGION ?? '').trim();
// The CDK CLI may inject CDK_DEFAULT_REGION even without an account. Pass an explicit
// environment only when both values are non-empty, keeping local synth environment-agnostic
// (no account/region lookup) while still allowing an explicit approved target.
const env = account && region ? { account, region } : undefined;

new EcomCdkLabStack(app, labConfig.stackName, { env, labConfig });
app.synth();
