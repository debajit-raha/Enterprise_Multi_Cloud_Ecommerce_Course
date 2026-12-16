output "table_name" { value = aws_dynamodb_table.catalog.name }
output "table_arn" { value = aws_dynamodb_table.catalog.arn }
output "stream_arn" { value = aws_dynamodb_table.catalog.stream_arn }
output "stream_enabled" { value = aws_dynamodb_table.catalog.stream_enabled }
output "point_in_time_recovery_enabled" { value = aws_dynamodb_table.catalog.point_in_time_recovery[0].enabled }
output "deletion_protection_enabled" { value = aws_dynamodb_table.catalog.deletion_protection_enabled }
output "billing_mode" { value = aws_dynamodb_table.catalog.billing_mode }
