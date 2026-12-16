locals {
  ecs_tasks_assume_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Action    = "sts:AssumeRole"
      Principal = { Service = "ecs-tasks.amazonaws.com" }
    }]
  })
}

locals {
  execution_role_name = "${var.name_prefix}-ecs-task-execution"
  db_services         = ["order", "inventory", "payment", "invoice", "audit", "notification", "analytics"]
  s3_services         = ["invoice", "audit"]
  secret_arn_by_service = {
    payment      = var.payment_webhook_secret_arn
    notification = var.notification_receipt_secret_arn
  }
  kms_statement = {
    Sid      = "UsePlatformKmsKey"
    Effect   = "Allow"
    Action   = ["kms:Decrypt", "kms:DescribeKey", "kms:GenerateDataKey"]
    Resource = var.kms_key_arn
  }
  db_secret_statement = {
    Sid      = "ReadRdsManagedSecret"
    Effect   = "Allow"
    Action   = ["secretsmanager:GetSecretValue"]
    Resource = var.db_secret_arn
  }
  dynamodb_statement = {
    Sid      = "CatalogDynamoDbAccess"
    Effect   = "Allow"
    Action   = ["dynamodb:GetItem", "dynamodb:PutItem", "dynamodb:UpdateItem", "dynamodb:DeleteItem", "dynamodb:Query", "dynamodb:ConditionCheckItem", "dynamodb:TransactWriteItems", "dynamodb:TransactGetItems", "dynamodb:DescribeTable"]
    Resource = [var.dynamodb_table_arn, "${var.dynamodb_table_arn}/index/*"]
  }
  s3_statements = {
    invoice = {
      Sid      = "InvoiceDocumentsBucket"
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:PutObject", "s3:DeleteObject", "s3:HeadObject", "s3:ListBucket", "s3:GetBucketLocation"]
      Resource = [var.invoice_bucket_arn, "${var.invoice_bucket_arn}/*"]
    }
    audit = {
      Sid      = "AuditArchiveBucket"
      Effect   = "Allow"
      Action   = ["s3:GetObject", "s3:PutObject", "s3:HeadObject", "s3:ListBucket", "s3:GetBucketLocation"]
      Resource = [var.audit_bucket_arn, "${var.audit_bucket_arn}/*"]
    }
  }
  task_statements = {
    for service in var.service_names : service => concat(
      [local.kms_statement],
      contains(local.db_services, service) ? [local.db_secret_statement] : [],
      service == "catalog" ? [local.dynamodb_statement] : [],
      contains(keys(local.s3_statements), service) ? [local.s3_statements[service]] : [],
      contains(keys(local.secret_arn_by_service), service) ? [{
        Sid      = "ReadProviderSecret"
        Effect   = "Allow"
        Action   = ["secretsmanager:GetSecretValue"]
        Resource = local.secret_arn_by_service[service]
      }] : []
    )
  }
}

resource "aws_iam_role" "ecs_execution" {
  name               = local.execution_role_name
  assume_role_policy = local.ecs_tasks_assume_policy
  tags               = merge(var.tags, { Name = local.execution_role_name })
}

resource "aws_iam_role_policy" "ecs_execution" {
  name = "${local.execution_role_name}-policy"
  role = aws_iam_role.ecs_execution.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid      = "EcrAuthorizationToken"
        Effect   = "Allow"
        Action   = ["ecr:GetAuthorizationToken"]
        Resource = "*"
      },
      {
        Sid      = "PullServiceImages"
        Effect   = "Allow"
        Action   = ["ecr:BatchCheckLayerAvailability", "ecr:BatchGetImage", "ecr:GetDownloadUrlForLayer"]
        Resource = values(var.ecr_repository_arns)
      },
      {
        Sid      = "WriteServiceLogs"
        Effect   = "Allow"
        Action   = ["logs:CreateLogStream", "logs:PutLogEvents"]
        Resource = [for arn in values(var.log_group_arns) : "${arn}:*"]
      },
      {
        Sid      = "InjectRuntimeSecrets"
        Effect   = "Allow"
        Action   = ["secretsmanager:GetSecretValue"]
        Resource = [var.db_secret_arn, var.payment_webhook_secret_arn, var.notification_receipt_secret_arn]
      }
    ]
  })
}

resource "aws_iam_role" "service_task" {
  for_each           = toset(var.service_names)
  name               = "${var.name_prefix}-${each.value}-task"
  assume_role_policy = local.ecs_tasks_assume_policy
  tags               = merge(var.tags, { Name = "${var.name_prefix}-${each.value}-task", service = each.value })
}

resource "aws_iam_role_policy" "service_task" {
  for_each = toset(var.service_names)
  name     = "${var.name_prefix}-${each.value}-task-policy"
  role     = aws_iam_role.service_task[each.value].id
  policy = jsonencode({
    Version   = "2012-10-17"
    Statement = local.task_statements[each.value]
  })
}
