locals {
  edge_enabled       = var.enable_edge
  cloudfront_enabled = var.enable_edge && var.enable_cloudfront
}

resource "aws_security_group" "vpc_link" {
  count       = local.edge_enabled ? 1 : 0
  name        = "${var.name_prefix}-edge-vpc-link"
  description = "API Gateway VPC link ENIs to internal ALB only"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-edge-vpc-link-sg" })
}

resource "aws_vpc_security_group_egress_rule" "vpc_link_to_internal_alb" {
  count             = local.edge_enabled ? 1 : 0
  security_group_id = aws_security_group.vpc_link[0].id
  description       = "HTTP to the VPC CIDR where the internal ALB lives"
  cidr_ipv4         = var.vpc_cidr
  from_port         = 80
  to_port           = 80
  ip_protocol       = "tcp"
}

resource "aws_cloudwatch_log_group" "access" {
  count             = local.edge_enabled ? 1 : 0
  name              = "/aws/apigateway/${var.name_prefix}-edge/access-logs"
  retention_in_days = var.access_log_retention_days
  kms_key_id        = var.kms_key_arn != "" ? var.kms_key_arn : null
  tags              = merge(var.tags, { Name = "${var.name_prefix}-edge-access-logs" })
}

resource "aws_apigatewayv2_api" "edge" {
  count         = local.edge_enabled ? 1 : 0
  name          = "${var.name_prefix}-edge-http-api"
  protocol_type = "HTTP"
  description   = "Private-integration HTTP API with Keycloak JWT authorizer, throttling and WAF"
  tags          = merge(var.tags, { Name = "${var.name_prefix}-edge-http-api" })
}

resource "aws_apigatewayv2_vpc_link" "edge" {
  count              = local.edge_enabled ? 1 : 0
  name               = "${var.name_prefix}-edge-vpc-link"
  subnet_ids         = var.private_subnet_ids
  security_group_ids = [aws_security_group.vpc_link[0].id]
  tags               = merge(var.tags, { Name = "${var.name_prefix}-edge-vpc-link" })
}

resource "aws_apigatewayv2_integration" "internal_alb" {
  count                  = local.edge_enabled ? 1 : 0
  api_id                 = aws_apigatewayv2_api.edge[0].id
  connection_type        = "VPC_LINK"
  connection_id          = aws_apigatewayv2_vpc_link.edge[0].id
  integration_type       = "HTTP_PROXY"
  integration_method     = "ANY"
  integration_uri        = var.internal_alb_listener_arn
  timeout_milliseconds   = 29000
  payload_format_version = "1.0"

  lifecycle {
    precondition {
      condition     = var.internal_alb_listener_arn != ""
      error_message = "enable_edge requires the internal ALB listener ARN (enable_internal_alb = true)."
    }
  }
}

resource "aws_apigatewayv2_authorizer" "keycloak_jwt" {
  count            = local.edge_enabled ? 1 : 0
  api_id           = aws_apigatewayv2_api.edge[0].id
  name             = "keycloak-jwt"
  authorizer_type  = "JWT"
  identity_sources = ["$request.header.Authorization"]

  jwt_configuration {
    issuer   = var.keycloak_issuer_uri
    audience = [var.keycloak_audience]
  }
}

resource "aws_apigatewayv2_route" "api_proxy" {
  count                = local.edge_enabled ? 1 : 0
  api_id               = aws_apigatewayv2_api.edge[0].id
  route_key            = "ANY /v1/{proxy+}"
  authorization_type   = "JWT"
  authorizer_id        = aws_apigatewayv2_authorizer.keycloak_jwt[0].id
  authorization_scopes = var.edge_required_scopes
  target               = "integrations/${aws_apigatewayv2_integration.internal_alb[0].id}"
}

resource "aws_apigatewayv2_route" "health" {
  count              = local.edge_enabled ? 1 : 0
  api_id             = aws_apigatewayv2_api.edge[0].id
  route_key          = "GET /health"
  authorization_type = "NONE"
  target             = "integrations/${aws_apigatewayv2_integration.internal_alb[0].id}"
}

resource "aws_apigatewayv2_stage" "default" {
  count       = local.edge_enabled ? 1 : 0
  api_id      = aws_apigatewayv2_api.edge[0].id
  name        = "$default"
  auto_deploy = true

  default_route_settings {
    detailed_metrics_enabled = true
    logging_level            = "INFO"
    data_trace_enabled       = false
    throttling_burst_limit   = var.api_throttle_burst_limit
    throttling_rate_limit    = var.api_throttle_rate_limit
  }

  access_log_settings {
    destination_arn = aws_cloudwatch_log_group.access[0].arn
    format = jsonencode({
      requestId          = "$context.requestId"
      routeKey           = "$context.routeKey"
      status             = "$context.status"
      responseLength     = "$context.responseLength"
      integrationStatus  = "$context.integration.status"
      integrationLatency = "$context.integration.latency"
      sourceIp           = "$context.identity.sourceIp"
      userAgent          = "$context.identity.userAgent"
    })
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-edge-default-stage" })
}

resource "aws_wafv2_web_acl" "edge" {
  count       = local.edge_enabled ? 1 : 0
  name        = "${var.name_prefix}-edge-waf"
  scope       = "REGIONAL"
  description = "Rate limit + managed baseline for HTTP API edge"

  default_action {
    allow {}
  }

  custom_response_body {
    key          = "rate-limited-429"
    content      = "{\"error\":\"rate_limited\",\"message\":\"Too many requests\"}"
    content_type = "APPLICATION_JSON"
  }

  rule {
    name     = "rate-limit-per-ip"
    priority = 1

    action {
      block {
        custom_response {
          response_code            = 429
          custom_response_body_key = "rate-limited-429"
        }
      }
    }

    statement {
      rate_based_statement {
        limit                 = var.waf_rate_limit
        evaluation_window_sec = var.waf_evaluation_window_sec
        aggregate_key_type    = "IP"
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "${var.name_prefix}-edge-rate-limit"
      sampled_requests_enabled   = true
    }
  }

  rule {
    name     = "critical-route-rate-limit"
    priority = 2

    action {
      block {
        custom_response {
          response_code            = 429
          custom_response_body_key = "rate-limited-429"
        }
      }
    }

    statement {
      rate_based_statement {
        limit                 = var.critical_waf_rate_limit
        evaluation_window_sec = var.waf_evaluation_window_sec
        aggregate_key_type    = "IP"

        scope_down_statement {
          byte_match_statement {
            search_string         = var.critical_route_prefix
            positional_constraint = "STARTS_WITH"

            field_to_match {
              uri_path {}
            }

            text_transformation {
              priority = 0
              type     = "LOWERCASE"
            }
          }
        }
      }
    }

    visibility_config {
      cloudwatch_metrics_enabled = true
      metric_name                = "${var.name_prefix}-edge-critical-rate-limit"
      sampled_requests_enabled   = true
    }
  }

  dynamic "rule" {
    for_each = var.enable_managed_common_rules ? [1] : []
    content {
      name     = "aws-managed-common-rules"
      priority = 3

      override_action {
        none {}
      }

      statement {
        managed_rule_group_statement {
          name        = "AWSManagedRulesCommonRuleSet"
          vendor_name = "AWS"
        }
      }

      visibility_config {
        cloudwatch_metrics_enabled = true
        metric_name                = "${var.name_prefix}-edge-common-rules"
        sampled_requests_enabled   = true
      }
    }
  }

  visibility_config {
    cloudwatch_metrics_enabled = true
    metric_name                = "${var.name_prefix}-edge-waf"
    sampled_requests_enabled   = true
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-edge-waf" })
}

resource "aws_wafv2_web_acl_association" "edge_stage" {
  count        = local.edge_enabled ? 1 : 0
  resource_arn = aws_apigatewayv2_stage.default[0].arn
  web_acl_arn  = aws_wafv2_web_acl.edge[0].arn
}

resource "aws_cloudfront_distribution" "edge" {
  count               = local.cloudfront_enabled ? 1 : 0
  enabled             = true
  is_ipv6_enabled     = true
  comment             = "${var.name_prefix} edge -> HTTP API -> VPC link -> internal ALB (no caching)"
  default_root_object = ""
  price_class         = "PriceClass_100"
  wait_for_deployment = false

  origin {
    domain_name = replace(aws_apigatewayv2_api.edge[0].api_endpoint, "https://", "")
    origin_id   = "http-api"

    custom_origin_config {
      http_port              = 80
      https_port             = 443
      origin_protocol_policy = "https-only"
      origin_ssl_protocols   = ["TLSv1.2"]
    }
  }

  default_cache_behavior {
    allowed_methods          = ["DELETE", "GET", "HEAD", "OPTIONS", "PATCH", "POST", "PUT"]
    cached_methods           = ["GET", "HEAD"]
    target_origin_id         = "http-api"
    viewer_protocol_policy   = "redirect-to-https"
    cache_policy_id          = "4135ea2d-6df8-44a3-9df3-4b7843c18a6d"
    origin_request_policy_id = "216adef6-5c7f-47e4-b989-5492eafa07d3"
    compress                 = true
  }

  restrictions {
    geo_restriction {
      restriction_type = "none"
    }
  }

  viewer_certificate {
    cloudfront_default_certificate = true
    minimum_protocol_version       = "TLSv1.2_2021"
  }

  tags = merge(var.tags, { Name = "${var.name_prefix}-edge-cloudfront" })
}
