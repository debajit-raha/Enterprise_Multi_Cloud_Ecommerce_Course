output "bucket_names" { value = { for key, bucket in aws_s3_bucket.bucket : key => bucket.bucket } }
output "bucket_arns" { value = { for key, bucket in aws_s3_bucket.bucket : key => bucket.arn } }
output "bucket_ids" { value = { for key, bucket in aws_s3_bucket.bucket : key => bucket.id } }
output "versioning_enabled" { value = { for key, bucket in aws_s3_bucket.bucket : key => var.buckets[key].versioning } }
output "public_access_blocked" { value = { for key, block in aws_s3_bucket_public_access_block.bucket : key => block.block_public_acls && block.block_public_policy && block.ignore_public_acls && block.restrict_public_buckets } }
