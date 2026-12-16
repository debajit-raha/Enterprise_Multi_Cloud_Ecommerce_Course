resource "aws_db_subnet_group" "postgres" {
  name       = "${var.name_prefix}-rds-subnets"
  subnet_ids = var.subnet_ids
  tags       = merge(var.tags, { Name = "${var.name_prefix}-rds-subnet-group" })
}

resource "aws_db_instance" "postgres" {
  identifier                    = "${var.name_prefix}-postgres"
  engine                        = "postgres"
  engine_version                = var.engine_version
  instance_class                = var.instance_class
  allocated_storage             = var.allocated_storage
  storage_type                  = "gp3"
  storage_encrypted             = true
  kms_key_id                    = var.kms_key_arn
  db_name                       = var.db_name
  username                      = var.username
  manage_master_user_password   = true
  master_user_secret_kms_key_id = var.kms_key_arn
  port                          = 5432
  multi_az                      = var.multi_az
  publicly_accessible           = false
  vpc_security_group_ids        = var.security_group_ids
  db_subnet_group_name          = aws_db_subnet_group.postgres.name
  backup_retention_period       = var.backup_retention_period
  deletion_protection           = var.deletion_protection
  skip_final_snapshot           = var.skip_final_snapshot
  apply_immediately             = true
  auto_minor_version_upgrade    = true
  copy_tags_to_snapshot         = true
  performance_insights_enabled  = false
  monitoring_interval           = 0
  tags                          = merge(var.tags, { Name = "${var.name_prefix}-postgres" })
}
