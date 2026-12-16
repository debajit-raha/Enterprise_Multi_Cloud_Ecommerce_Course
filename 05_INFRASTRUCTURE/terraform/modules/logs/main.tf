resource "aws_cloudwatch_log_group" "service" {
  for_each          = toset(var.log_group_names)
  name              = "/aws/ecs/${var.name_prefix}/${each.value}"
  retention_in_days = var.retention_days
  kms_key_id        = var.kms_key_arn != "" ? var.kms_key_arn : null
  tags              = merge(var.tags, { Name = "${var.name_prefix}-${each.value}-logs", service = each.value })
}
