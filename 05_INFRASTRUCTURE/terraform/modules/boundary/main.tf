resource "aws_security_group" "boundary" {
  name        = "${var.name_prefix}-boundary"
  description = "Private Boundary controller/worker listeners from approved private CIDRs only"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-boundary-sg", "ecom.lab/role" = "boundary" })
}

locals {
  boundary_ports = {
    controller_api     = 9200
    controller_cluster = 9201
    worker_proxy       = 9202
    worker_cluster     = 9203
  }
  ingress_rules = {
    for pair in setproduct(var.allowed_cidr_blocks, keys(local.boundary_ports)) :
    "${replace(pair[0], "/", "_")}-${pair[1]}" => {
      cidr = pair[0]
      name = pair[1]
      port = local.boundary_ports[pair[1]]
    }
  }
  egress_rules = {
    for pair in setproduct(var.allowed_cidr_blocks, ["https", "postgres"]) :
    "${replace(pair[0], "/", "_")}-${pair[1]}" => {
      cidr = pair[0]
      port = pair[1] == "https" ? 443 : 5432
    }
  }
}

resource "aws_vpc_security_group_ingress_rule" "boundary" {
  for_each = local.ingress_rules

  security_group_id = aws_security_group.boundary.id
  description       = "Boundary ${each.value.name} from approved private CIDR ${each.value.cidr}"
  cidr_ipv4         = each.value.cidr
  from_port         = each.value.port
  to_port           = each.value.port
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_egress_rule" "boundary_private" {
  for_each = local.egress_rules

  security_group_id = aws_security_group.boundary.id
  description       = "Boundary egress ${each.value.port} to approved private CIDR ${each.value.cidr} via endpoints/NAT"
  cidr_ipv4         = each.value.cidr
  from_port         = each.value.port
  to_port           = each.value.port
  ip_protocol       = "tcp"
}

resource "aws_iam_role" "boundary" {
  name = "${var.name_prefix}-boundary-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = merge(var.tags, { Name = "${var.name_prefix}-boundary-role" })
}

resource "aws_iam_role_policy_attachment" "boundary_ssm" {
  role       = aws_iam_role.boundary.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "boundary" {
  name = "${var.name_prefix}-boundary-profile"
  role = aws_iam_role.boundary.name
  tags = merge(var.tags, { Name = "${var.name_prefix}-boundary-profile" })
}

resource "aws_instance" "controller" {
  count                       = var.controller_count
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = element(var.private_subnet_ids, count.index % length(var.private_subnet_ids))
  vpc_security_group_ids      = [aws_security_group.boundary.id]
  iam_instance_profile        = aws_iam_instance_profile.boundary.name
  user_data_replace_on_change = true

  associate_public_ip_address = false

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    encrypted             = true
    volume_size           = var.root_volume_size_gb
    volume_type           = "gp3"
    delete_on_termination = true
  }

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    component   = "controller"
    node_index  = count.index + 1
    name_prefix = var.name_prefix
    vault_addr  = var.vault_addr
  })

  tags = merge(var.tags, {
    Name            = "${var.name_prefix}-boundary-controller-${count.index + 1}"
    "ecom.lab/role" = "boundary-controller"
  })
}

resource "aws_instance" "worker" {
  count                       = var.worker_count
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = element(var.private_subnet_ids, count.index % length(var.private_subnet_ids))
  vpc_security_group_ids      = [aws_security_group.boundary.id]
  iam_instance_profile        = aws_iam_instance_profile.boundary.name
  user_data_replace_on_change = true

  associate_public_ip_address = false

  metadata_options {
    http_endpoint               = "enabled"
    http_tokens                 = "required"
    http_put_response_hop_limit = 1
  }

  root_block_device {
    encrypted             = true
    volume_size           = var.root_volume_size_gb
    volume_type           = "gp3"
    delete_on_termination = true
  }

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    component   = "worker"
    node_index  = count.index + 1
    name_prefix = var.name_prefix
    vault_addr  = var.vault_addr
  })

  tags = merge(var.tags, {
    Name            = "${var.name_prefix}-boundary-worker-${count.index + 1}"
    "ecom.lab/role" = "boundary-worker"
  })
}

resource "terraform_data" "vault_broker_contract" {
  input = {
    name_prefix = var.name_prefix
    vault_addr  = var.vault_addr
    vault_role  = var.vault_role
    version     = var.approved_boundary_version
    tags        = var.tags
  }

  lifecycle {
    precondition {
      condition     = startswith(var.vault_addr, "https://")
      error_message = "Boundary Vault credential brokering requires an HTTPS Vault address."
    }
    precondition {
      condition     = length(trimspace(var.vault_role)) >= 3
      error_message = "Boundary Vault credential brokering requires a bounded Vault role name."
    }
  }
}
