# Prompt 07 — AWS CDK v2 Track

Implement only the explicitly selected AWS-native resources in an isolated environment and stack that do not overlap with Terraform ownership. Pin dependencies, bootstrap account/region only after approval, synthesize and inspect templates, run tests, use `cdk diff`, then request approval before deploy. Document `cdk destroy`, retain policies, external resources, residual checks and recreation. Never imply CDK destroy removes resources outside its stack.
