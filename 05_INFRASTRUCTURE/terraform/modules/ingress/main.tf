locals {
  any_alb_enabled       = var.enable_internal_alb || var.enable_public_alb
  access_logs_enabled   = var.enable_alb_access_logs && local.any_alb_enabled
  access_logs_bucket    = local.access_logs_enabled ? aws_s3_bucket.alb_logs[0].bucket : null
  service_rule_priority = { for idx, service in var.service_names : service => 10 + idx }
  internal_listener_arn = var.enable_internal_alb ? aws_lb_listener.internal_http[0].arn : null
  public_https_listener = var.enable_public_alb ? aws_lb_listener.public_https[0].arn : null
}

resource "aws_s3_bucket" "alb_logs" {
  count         = local.access_logs_enabled ? 1 : 0
  bucket        = "${var.name_prefix}-alb-logs-${var.aws_account_id}"
  force_destroy = true
  tags          = merge(var.tags, { Name = "${var.name_prefix}-alb-logs", purpose = "alb-access-logs" })
}

resource "aws_s3_bucket_versioning" "alb_logs" {
  count  = local.access_logs_enabled ? 1 : 0
  bucket = aws_s3_bucket.alb_logs[0].id
  versioning_configuration { status = "Enabled" }
}

resource "aws_s3_bucket_server_side_encryption_configuration" "alb_logs" {
  count  = local.access_logs_enabled ? 1 : 0
  bucket = aws_s3_bucket.alb_logs[0].id
  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm     = var.kms_key_arn != "" ? "aws:kms" : "AES256"
      kms_master_key_id = var.kms_key_arn != "" ? var.kms_key_arn : null
    }
  }
}

resource "aws_s3_bucket_public_access_block" "alb_logs" {
  count                   = local.access_logs_enabled ? 1 : 0
  bucket                  = aws_s3_bucket.alb_logs[0].id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_ownership_controls" "alb_logs" {
  count  = local.access_logs_enabled ? 1 : 0
  bucket = aws_s3_bucket.alb_logs[0].id
  rule { object_ownership = "BucketOwnerEnforced" }
}

resource "aws_s3_bucket_lifecycle_configuration" "alb_logs" {
  count  = local.access_logs_enabled ? 1 : 0
  bucket = aws_s3_bucket.alb_logs[0].id
  rule {
    id     = "expire-alb-access-logs"
    status = "Enabled"
    filter {}
    expiration { days = var.access_logs_retention_days }
    abort_incomplete_multipart_upload { days_after_initiation = 7 }
  }
}

resource "aws_s3_bucket_policy" "alb_logs" {
  count  = local.access_logs_enabled ? 1 : 0
  bucket = aws_s3_bucket.alb_logs[0].id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid       = "DenyInsecureTransport"
        Effect    = "Deny"
        Principal = "*"
        Action    = "s3:*"
        Resource  = [aws_s3_bucket.alb_logs[0].arn, "${aws_s3_bucket.alb_logs[0].arn}/*"]
        Condition = { Bool = { "aws:SecureTransport" = "false" } }
      },
      {
        Sid       = "AllowAlbAccessLogDelivery"
        Effect    = "Allow"
        Principal = { Service = "logdelivery.elasticloadbalancing.amazonaws.com" }
        Action    = "s3:PutObject"
        Resource  = "${aws_s3_bucket.alb_logs[0].arn}/alb-logs/AWSLogs/${var.aws_account_id}/*"
        Condition = { StringEquals = { "aws:SourceAccount" = var.aws_account_id } }
      }
    ]
  })
}

resource "aws_lb_target_group" "service" {
  for_each    = toset(var.service_names)
  name        = substr("${var.name_prefix}-${each.key}", 0, 32)
  port        = var.service_port
  protocol    = "HTTP"
  target_type = "ip"
  vpc_id      = var.vpc_id

  deregistration_delay          = 30
  load_balancing_algorithm_type = "least_outstanding_requests"

  health_check {
    enabled             = true
    path                = var.health_check_path
    port                = "traffic-port"
    protocol            = "HTTP"
    matcher             = "200"
    interval            = 15
    timeout             = 5
    healthy_threshold   = 2
    unhealthy_threshold = 3
  }

  stickiness {
    enabled = false
    type    = "lb_cookie"
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-${each.key}-tg", service = each.key })
}

resource "aws_lb" "internal" {
  count              = var.enable_internal_alb ? 1 : 0
  name               = substr("${var.name_prefix}-internal", 0, 32)
  internal           = true
  load_balancer_type = "application"
  security_groups    = [var.internal_alb_security_group_id]
  subnets            = var.private_subnet_ids

  enable_deletion_protection = var.enable_deletion_protection
  drop_invalid_header_fields = true
  enable_http2               = true
  idle_timeout               = 60

  dynamic "access_logs" {
    for_each = local.access_logs_enabled ? [1] : []
    content {
      bucket  = local.access_logs_bucket
      prefix  = "internal"
      enabled = true
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-internal-alb", exposure = "private" })
}

resource "aws_lb_listener" "internal_http" {
  count             = var.enable_internal_alb ? 1 : 0
  load_balancer_arn = aws_lb.internal[0].arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type = "fixed-response"
    fixed_response {
      content_type = "text/plain"
      message_body = "Not found"
      status_code  = "404"
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-internal-http-listener" })
}

resource "aws_lb_listener_rule" "internal_health" {
  count        = var.enable_internal_alb ? 1 : 0
  listener_arn = aws_lb_listener.internal_http[0].arn
  priority     = 5

  action {
    type = "fixed-response"
    fixed_response {
      content_type = "application/json"
      message_body = "{\"status\":\"ok\",\"surface\":\"internal-alb\"}"
      status_code  = "200"
    }
  }

  condition {
    path_pattern {
      values = ["/health"]
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-internal-health-rule" })
}

resource "aws_lb_listener_rule" "internal_service" {
  for_each     = var.enable_internal_alb ? toset(var.service_names) : toset([])
  listener_arn = aws_lb_listener.internal_http[0].arn
  priority     = local.service_rule_priority[each.key]

  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.service[each.key].arn
  }

  condition {
    path_pattern {
      values = ["${lookup(var.service_path_prefixes, each.key, "/${each.key}")}*"]
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-internal-${each.key}-rule", service = each.key })
}

resource "aws_lb" "public" {
  count              = var.enable_public_alb ? 1 : 0
  name               = substr("${var.name_prefix}-public", 0, 32)
  internal           = false
  load_balancer_type = "application"
  security_groups    = [var.alb_security_group_id]
  subnets            = var.public_subnet_ids

  enable_deletion_protection = var.enable_deletion_protection
  drop_invalid_header_fields = true
  enable_http2               = true
  idle_timeout               = 60

  dynamic "access_logs" {
    for_each = local.access_logs_enabled ? [1] : []
    content {
      bucket  = local.access_logs_bucket
      prefix  = "public"
      enabled = true
    }
  }

  lifecycle {
    precondition {
      condition     = var.public_certificate_arn != "" && can(regex("^arn:aws:acm:[a-z0-9-]+:[0-9]{12}:certificate/.+", var.public_certificate_arn))
      error_message = "enable_public_alb requires an approved ACM certificate ARN in public_certificate_arn (no self-signed cert in AWS)."
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-public-alb", exposure = "internet" })
}

resource "aws_lb_listener" "public_http_redirect" {
  count             = var.enable_public_alb ? 1 : 0
  load_balancer_arn = aws_lb.public[0].arn
  port              = 80
  protocol          = "HTTP"

  default_action {
    type = "redirect"
    redirect {
      port        = "443"
      protocol    = "HTTPS"
      status_code = "HTTP_301"
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-public-http-redirect" })
}

resource "aws_lb_listener" "public_https" {
  count             = var.enable_public_alb ? 1 : 0
  load_balancer_arn = aws_lb.public[0].arn
  port              = 443
  protocol          = "HTTPS"
  ssl_policy        = var.public_tls_policy
  certificate_arn   = var.public_certificate_arn

  default_action {
    type = "fixed-response"
    fixed_response {
      content_type = "application/json"
      message_body = "{\"error\":\"not_found\"}"
      status_code  = "404"
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-public-https-listener" })
}

resource "aws_lb_listener_rule" "public_service" {
  for_each     = var.enable_public_alb ? toset(var.service_names) : toset([])
  listener_arn = aws_lb_listener.public_https[0].arn
  priority     = local.service_rule_priority[each.key]

  action {
    type             = "forward"
    target_group_arn = aws_lb_target_group.service[each.key].arn
  }

  condition {
    path_pattern {
      values = ["${lookup(var.service_path_prefixes, each.key, "/${each.key}")}*"]
    }
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-public-${each.key}-rule", service = each.key })
}
