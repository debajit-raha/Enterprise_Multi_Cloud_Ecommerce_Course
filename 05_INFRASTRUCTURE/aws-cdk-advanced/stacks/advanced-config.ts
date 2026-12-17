declare const process: { env: Record<string, string | undefined> };

export const ALLOWED_ENVIRONMENTS = ['aws-cdk-advanced'] as const;
export const DEFAULT_IMAGE_TAG = 'latest';
export const DEFAULT_OAUTH_ISSUER_URI = 'https://issuer.invalid/realms/ecommerce';
export const DEFAULT_EXPIRY = '2026-12-31';
export const ADVANCED_VPC_CIDR = '10.52.0.0/16';
export const DEFAULT_MAX_CAPACITY = 4;

export interface AdvancedConfig {
  readonly envName: string;
  readonly prefix: string;
  readonly stackPrefix: string;
  readonly imageTag: string;
  readonly oauthIssuerUri: string;
  readonly desiredCount: number;
  readonly maxCapacity: number;
  readonly tags: Record<string, string>;
}

function positiveInteger(raw: string, name: string, min: number, max: number): number {
  if (!/^\d+$/.test(raw)) {
    throw new Error(`${name} must be an integer between ${min} and ${max}`);
  }
  const value = Number(raw);
  if (value < min || value > max) {
    throw new Error(`${name} must be between ${min} and ${max}`);
  }
  return value;
}

export function resolveAdvancedConfig(env: Record<string, string | undefined>): AdvancedConfig {
  const envName = (env.CDK_ADV_ENV ?? 'aws-cdk-advanced').trim();
  if (!(ALLOWED_ENVIRONMENTS as readonly string[]).includes(envName)) {
    throw new Error(
      `CDK_ADV_ENV must be one of [${ALLOWED_ENVIRONMENTS.join(', ')}]; refusing to overlap Terraform or the reference 51 environment`,
    );
  }

  const imageTag = (env.CDK_ADV_IMAGE_TAG ?? DEFAULT_IMAGE_TAG).trim();
  if (!/^[A-Za-z0-9_][A-Za-z0-9._-]{0,127}$/.test(imageTag)) {
    throw new Error('CDK_ADV_IMAGE_TAG must be a valid ECR tag (letters, digits, dot, underscore, hyphen; 1-128 chars)');
  }

  const oauthIssuerUri = (env.CDK_ADV_OAUTH_ISSUER_URI ?? DEFAULT_OAUTH_ISSUER_URI).trim();
  if (
    !/^https:\/\/[A-Za-z0-9.-]+(?::\d+)?(?:\/.*)?$/.test(oauthIssuerUri)
    || /\/\/(localhost|127\.0\.0\.1)(?::\d+)?(?:\/|$)/.test(oauthIssuerUri)
  ) {
    throw new Error('CDK_ADV_OAUTH_ISSUER_URI must be an https:// URL and must not point at localhost or 127.0.0.1');
  }

  const expiry = (env.CDK_ADV_EXPIRY ?? DEFAULT_EXPIRY).trim();
  if (!/^\d{4}-\d{2}-\d{2}$/.test(expiry)) {
    throw new Error('CDK_ADV_EXPIRY must be the approved teardown date YYYY-MM-DD');
  }

  const desiredCount = positiveInteger(
    (env.CDK_ADV_DESIRED_COUNT ?? '1').trim(),
    'CDK_ADV_DESIRED_COUNT',
    0,
    3,
  );
  const maxCapacity = positiveInteger(
    (env.CDK_ADV_MAX_CAPACITY ?? String(DEFAULT_MAX_CAPACITY)).trim(),
    'CDK_ADV_MAX_CAPACITY',
    1,
    10,
  );
  if (maxCapacity < desiredCount) {
    throw new Error('CDK_ADV_MAX_CAPACITY must be greater than or equal to CDK_ADV_DESIRED_COUNT');
  }

  return {
    envName,
    prefix: `cdk-adv-${envName}`,
    stackPrefix: `EcomCdkAdv-${envName}`,
    imageTag,
    oauthIssuerUri,
    desiredCount,
    maxCapacity,
    tags: {
      env: envName,
      owner: 'course-platform',
      purpose: 'ecommerce-platform-aws-cdk-advanced-lab',
      expiry,
      'iac-owner': 'cdk',
      'data-class': 'synthetic',
      'cost-center': 'ecom-course',
      track: 'advanced-isolated',
    },
  };
}

export function loadAdvancedConfig(): AdvancedConfig {
  return resolveAdvancedConfig(process.env);
}
