resource "aws_security_group" "alb" {
  name        = "${var.name_prefix}-alb"
  description = "Public ALB ingress; no database/admin ports"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-alb-sg" })
}

resource "aws_security_group" "internal_alb" {
  name        = "${var.name_prefix}-internal-alb"
  description = "Private internal ALB ingress from VPC/API Gateway VPC link only"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-internal-alb-sg" })
}

resource "aws_security_group" "ecs_service" {
  name        = "${var.name_prefix}-ecs-services"
  description = "ECS tasks in private subnets: ingress from ALB only"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-ecs-services-sg" })
}

resource "aws_security_group" "rds" {
  name        = "${var.name_prefix}-rds-postgres"
  description = "PostgreSQL only from ECS service security group; no public access"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-rds-sg" })
}

resource "aws_vpc_security_group_ingress_rule" "alb_https_v4" {
  for_each          = toset(var.alb_https_ingress_cidrs)
  security_group_id = aws_security_group.alb.id
  description       = "HTTPS from approved edge CIDR ${each.value}"
  cidr_ipv4         = each.value
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "alb_http_redirect" {
  count             = var.alb_http_redirect_enabled ? 1 : 0
  security_group_id = aws_security_group.alb.id
  description       = "HTTP redirect to HTTPS from approved edge clients"
  cidr_ipv4         = var.alb_https_ingress_cidrs[0]
  from_port         = 80
  to_port           = 80
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "internal_alb_http_from_vpc" {
  security_group_id = aws_security_group.internal_alb.id
  description       = "HTTP from VPC CIDR (private API Gateway VPC link / internal callers)"
  cidr_ipv4         = var.vpc_cidr
  from_port         = 80
  to_port           = 80
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "internal_alb_to_service" {
  security_group_id            = aws_security_group.internal_alb.id
  description                  = "Forward only to ECS service port"
  referenced_security_group_id = aws_security_group.ecs_service.id
  from_port                    = var.service_port
  to_port                      = var.service_port
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "alb_to_service" {
  security_group_id            = aws_security_group.alb.id
  description                  = "Forward only to ECS service port"
  referenced_security_group_id = aws_security_group.ecs_service.id
  from_port                    = var.service_port
  to_port                      = var.service_port
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "service_from_alb" {
  security_group_id            = aws_security_group.ecs_service.id
  description                  = "Service traffic from ALB security group only"
  referenced_security_group_id = aws_security_group.alb.id
  from_port                    = var.service_port
  to_port                      = var.service_port
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "service_from_internal_alb" {
  security_group_id            = aws_security_group.ecs_service.id
  description                  = "Service traffic from internal ALB security group only"
  referenced_security_group_id = aws_security_group.internal_alb.id
  from_port                    = var.service_port
  to_port                      = var.service_port
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "service_to_rds" {
  security_group_id            = aws_security_group.ecs_service.id
  description                  = "PostgreSQL to RDS security group only"
  referenced_security_group_id = aws_security_group.rds.id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "service_https_egress" {
  security_group_id = aws_security_group.ecs_service.id
  description       = "HTTPS egress for AWS APIs via NAT or interface endpoints"
  cidr_ipv4         = "0.0.0.0/0"
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "rds_from_service" {
  security_group_id            = aws_security_group.rds.id
  description                  = "PostgreSQL from ECS tasks only"
  referenced_security_group_id = aws_security_group.ecs_service.id
  from_port                    = 5432
  to_port                      = 5432
  ip_protocol                  = "tcp"
}
