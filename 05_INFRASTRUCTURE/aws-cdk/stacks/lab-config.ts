declare const process: { env: Record<string, string | undefined> };

export const ALLOWED_ENVIRONMENTS = ['aws-cdk-lab'] as const;
export const DEFAULT_IMAGE_TAG = 'latest';
export const DEFAULT_OAUTH_ISSUER_URI = 'https://issuer.invalid/realms/ecommerce';
export const DEFAULT_EXPIRY = '2026-12-31';
export const LAB_VPC_CIDR = '10.42.0.0/16';

export interface LabConfig {
  readonly envName: string;
  readonly prefix: string;
  readonly stackName: string;
  readonly imageTag: string;
  readonly oauthIssuerUri: string;
  readonly desiredCount: number;
  readonly tags: Record<string, string>;
}

export function resolveLabConfig(env: Record<string, string | undefined>): LabConfig {
  const envName = (env.CDK_LAB_ENV ?? 'aws-cdk-lab').trim();
  if (!(ALLOWED_ENVIRONMENTS as readonly string[]).includes(envName)) {
    throw new Error(
      `CDK_LAB_ENV must be one of [${ALLOWED_ENVIRONMENTS.join(', ')}]; refusing to overlap Terraform environments`,
    );
  }

  const imageTag = (env.CDK_CATALOG_IMAGE_TAG ?? DEFAULT_IMAGE_TAG).trim();
  if (!/^[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$/.test(imageTag)) {
    throw new Error('CDK_CATALOG_IMAGE_TAG must be a valid ECR tag (letters, digits, dot, underscore, hyphen; 1-128 chars)');
  }

  const oauthIssuerUri = (env.CDK_OAUTH_ISSUER_URI ?? DEFAULT_OAUTH_ISSUER_URI).trim();
  if (
    !/^https:\/\/[A-Za-z0-9.-]+(?::\d+)?(?:\/.*)?$/.test(oauthIssuerUri)
    || /\/\/(localhost|127\.0\.0\.1)(?::\d+)?(?:\/|$)/.test(oauthIssuerUri)
  ) {
    throw new Error('CDK_OAUTH_ISSUER_URI must be an https:// URL and must not point at localhost or 127.0.0.1');
  }

  const expiry = (env.CDK_LAB_EXPIRY ?? DEFAULT_EXPIRY).trim();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(expiry)) {
    throw new Error('CDK_LAB_EXPIRY must be the approved teardown date YYYY-MM-DD');
  }

  const desiredCountRaw = (env.CDK_LAB_DESIRED_COUNT ?? '1').trim();
  if (!/^[01]$/.test(desiredCountRaw)) {
    throw new Error('CDK_LAB_DESIRED_COUNT must be 0 or 1 (0 only for the documented first-deploy ECR bootstrap; steady state is 1)');
  }
  const desiredCount = Number(desiredCountRaw);

  const prefix = `cdk-${envName}`;
  return {
    envName,
    prefix,
    stackName: `EcomCdkLab-${envName}`,
    imageTag,
    oauthIssuerUri,
    desiredCount,
    tags: {
      env: envName,
      owner: 'course-platform',
      purpose: 'ecommerce-platform-aws-cdk-lab',
      expiry,
      'iac-owner': 'cdk',
      'data-class': 'synthetic',
      'cost-center': 'ecom-course',
    },
  };
}

export function loadLabConfig(): LabConfig {
  return resolveLabConfig(process.env);
}
