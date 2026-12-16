package main

import rego.v1

# Reference 49 OPA/Conftest policy suite for Terraform HCL inputs (Rego v1 syntax).
# Run: conftest test --parser hcl2 --policy policies --all-namespaces <tf files>

deny contains msg if {
  some name, instances in input.resource.aws_db_instance
  some r in instances
  r.publicly_accessible != false
  msg := sprintf("RDS %s must set publicly_accessible = false", [name])
}

deny contains msg if {
  some name, instances in input.resource.aws_db_instance
  some r in instances
  r.storage_encrypted != true
  msg := sprintf("RDS %s must set storage_encrypted = true", [name])
}

deny contains msg if {
  some name, instances in input.resource.aws_db_instance
  some r in instances
  r.manage_master_user_password != true
  msg := sprintf("RDS %s must use manage_master_user_password = true (no password in state)", [name])
}

deny contains msg if {
  some name, blocks in input.resource.aws_s3_bucket_public_access_block
  some b in blocks
  not all_public_access_blocked(b)
  msg := sprintf("S3 public access block %s must set all four block flags true", [name])
}

all_public_access_blocked(b) if {
  b.block_public_acls == true
  b.block_public_policy == true
  b.ignore_public_acls == true
  b.restrict_public_buckets == true
}

deny contains msg if {
  some name, buckets in input.resource.aws_s3_bucket
  some b in buckets
  public_acl(b.acl)
  msg := sprintf("S3 bucket %s must not use a public ACL", [name])
}

public_acl(acl) if {
  acl == "public-read"
}

public_acl(acl) if {
  acl == "public-read-write"
}

public_acl(acl) if {
  acl == "authenticated-read"
}

deny contains msg if {
  some name, blocks in input.resource.aws_s3_bucket_server_side_encryption_configuration
  some b in blocks
  not kms_encrypted(b)
  msg := sprintf("S3 bucket encryption %s must use aws:kms", [name])
}

kms_encrypted(b) if {
  some rule in b.rule
  some d in rule.apply_server_side_encryption_by_default
  contains(d.sse_algorithm, "aws:kms")
}

deny contains msg if {
  some name, keys in input.resource.aws_kms_key
  some k in keys
  k.enable_key_rotation != true
  msg := sprintf("KMS key %s must enable_key_rotation = true", [name])
}

deny contains msg if {
  some name, tables in input.resource.aws_dynamodb_table
  some t in tables
  t.billing_mode != "PAY_PER_REQUEST"
  msg := sprintf("DynamoDB table %s must use PAY_PER_REQUEST for cost-guarded lab", [name])
}

deny contains msg if {
  some name, tables in input.resource.aws_dynamodb_table
  some t in tables
  some p in t.point_in_time_recovery
  not pitr_enabled(p.enabled)
  msg := sprintf("DynamoDB table %s must enable point-in-time recovery", [name])
}

pitr_enabled(value) if {
  value == true
}

pitr_enabled(value) if {
  is_string(value)
  contains(value, "point_in_time_recovery_enabled")
}

deny contains msg if {
  some name, tables in input.resource.aws_dynamodb_table
  some t in tables
  some s in t.server_side_encryption
  s.enabled != true
  msg := sprintf("DynamoDB table %s must enable server-side encryption", [name])
}

deny contains msg if {
  some name, rules in input.resource.aws_vpc_security_group_ingress_rule
  some r in rules
  sensitive_port_open_to_world(r)
  msg := sprintf("Security group ingress rule %s must not expose databases/admin ports to 0.0.0.0/0", [name])
}

sensitive_port_open_to_world(r) if {
  r.cidr_ipv4 == "0.0.0.0/0"
  port_overlaps(r, 5432)
}

sensitive_port_open_to_world(r) if {
  r.cidr_ipv4 == "0.0.0.0/0"
  port_overlaps(r, 3306)
}

sensitive_port_open_to_world(r) if {
  r.cidr_ipv4 == "0.0.0.0/0"
  port_overlaps(r, 22)
}

sensitive_port_open_to_world(r) if {
  r.cidr_ipv4 == "0.0.0.0/0"
  port_overlaps(r, 3389)
}

port_overlaps(r, port) if {
  to_number(r.from_port) <= port
  to_number(r.to_port) >= port
}

deny contains msg if {
  some name, sgs in input.resource.aws_security_group
  some sg in sgs
  count(sg.ingress) > 0
  msg := sprintf("Security group %s must not use inline ingress/egress blocks; use explicit rule resources", [name])
}

deny contains msg if {
  some name, routes in input.resource.aws_apigatewayv2_route
  some r in routes
  r.authorization_type == "NONE"
  r.route_key != "GET /health"
  msg := sprintf("API Gateway route %s must require JWT except GET /health", [name])
}

deny contains msg if {
  some name, acls in input.resource.aws_wafv2_web_acl
  some a in acls
  some rule in a.rule
  some action in rule.action
  some block in action.block
  some response in block.custom_response
  response.response_code != 429
  msg := sprintf("WAF %s block custom_response must return HTTP 429", [name])
}

deny contains msg if {
  some name, dists in input.resource.aws_cloudfront_distribution
  some d in dists
  some behavior in d.default_cache_behavior
  behavior.viewer_protocol_policy == "allow-all"
  msg := sprintf("CloudFront %s must redirect HTTP to HTTPS (no allow-all viewers)", [name])
}

deny contains msg if {
  some name, dists in input.resource.aws_cloudfront_distribution
  some d in dists
  some origin in d.origin
  some cfg in origin.custom_origin_config
  cfg.origin_protocol_policy != "https-only"
  msg := sprintf("CloudFront %s origin must use https-only", [name])
}

deny contains msg if {
  some tf in input.terraform
  some s3 in tf.backend.s3
  s3.encrypt != true
  msg := "S3 Terraform backend must set encrypt = true"
}

deny contains msg if {
  some tf in input.terraform
  some s3 in tf.backend.s3
  s3.use_lockfile != true
  msg := "S3 Terraform backend must set use_lockfile = true"
}
