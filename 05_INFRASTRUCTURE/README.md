# Infrastructure as Code

## Ownership
- Terraform is the primary multi-cloud IaC implementation.
- AWS CDK v2 is a separate AWS-native teaching implementation for explicitly selected resources.
- Never allow Terraform and CDK to own the same resources in one environment.
- Each environment has isolated state and resource naming.

## Required layout
```text
05_INFRASTRUCTURE/
├── terraform/
│   ├── modules/
│   └── environments/
│       ├── local/
│       ├── aws-dev/
│       ├── azure-dev/
│       └── gcp-dev/
└── aws-cdk/
    ├── app/
    └── stacks/
```

Cloud tracks are created only when approved. Avoid placeholder configurations that look deployable but are not.
