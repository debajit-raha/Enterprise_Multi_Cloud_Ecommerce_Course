# AWS CDK v2 track

CDK is a separate AWS-native track. Pin dependencies and bootstrap only approved accounts/regions. `cdk diff` precedes deployment. `cdk destroy` is not assumed to remove retained resources, external SaaS resources, data backups or resources outside the stack. Verify the account, region and stack name before every destructive operation.
