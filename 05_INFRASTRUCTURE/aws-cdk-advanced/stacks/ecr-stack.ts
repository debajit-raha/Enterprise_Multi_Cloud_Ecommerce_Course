import * as cdk from 'aws-cdk-lib';
import * as ecr from 'aws-cdk-lib/aws-ecr';
import { Construct } from 'constructs';
import { AdvancedConfig } from './advanced-config';

export interface EcrStackProps extends cdk.StackProps {
  readonly config: AdvancedConfig;
}

export interface LabRepositories {
  readonly products: ecr.Repository;
  readonly audit: ecr.Repository;
  readonly invoices: ecr.Repository;
}

/**
 * Isolated immutable, scan-on-push, lifecycle-bounded repositories for the
 * three advanced lab services. No Terraform repository is imported or shared.
 */
export class EcrStack extends cdk.Stack {
  public readonly repositories: LabRepositories;

  constructor(scope: Construct, id: string, props: EcrStackProps) {
    const { config, ...stackProps } = props;
    super(scope, id, stackProps);

    for (const [key, value] of Object.entries(config.tags)) {
      cdk.Tags.of(this).add(key, value);
    }

    this.repositories = {
      products: this.repository('ProductsRepository', `${config.prefix}-products`),
      audit: this.repository('AuditRepository', `${config.prefix}-audit`),
      invoices: this.repository('InvoicesRepository', `${config.prefix}-invoices`),
    };
  }

  private repository(id: string, repositoryName: string): ecr.Repository {
    return new ecr.Repository(this, id, {
      repositoryName,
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
          description: 'Retain only the five most recent tagged images',
          tagStatus: ecr.TagStatus.ANY,
          maxImageCount: 5,
        },
      ],
    });
  }
}
