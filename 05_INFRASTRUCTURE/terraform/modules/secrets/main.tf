resource "aws_secretsmanager_secret" "placeholder" {
  for_each                = toset(var.secret_names)
  name                    = "${var.name_prefix}/${each.value}"
  description             = "Placeholder secret container (no secret value stored in Terraform state) for ${each.value}"
  kms_key_id              = var.kms_key_arn
  recovery_window_in_days = var.recovery_window_in_days
  tags                    = merge(var.tags, { Name = "${var.name_prefix}-${each.value}" })
}
