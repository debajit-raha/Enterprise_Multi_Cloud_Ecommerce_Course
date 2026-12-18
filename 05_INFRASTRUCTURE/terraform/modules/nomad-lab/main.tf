resource "aws_security_group" "nomad" {
  name        = "${var.name_prefix}-nomad"
  description = "Private Nomad comparison-lab listeners from approved private CIDRs only"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-nomad-sg", "ecom.lab/role" = "nomad" })
}

locals {
  nomad_ports = {
    http     = 4646
    rpc      = 4647
    serf_tcp = 4648
    serf_udp = 4648
  }
  ingress_tcp = {
    for pair in setproduct(var.allowed_cidr_blocks, ["http", "rpc", "serf_tcp"]) :
    "${replace(pair[0], "/", "_")}-${pair[1]}" => {
      cidr = pair[0]
      name = pair[1]
      port = local.nomad_ports[pair[1]]
    }
  }
  ingress_udp = {
    for cidr in var.allowed_cidr_blocks :
    replace(cidr, "/", "_") => cidr
  }
}

resource "aws_vpc_security_group_ingress_rule" "nomad_tcp" {
  for_each = local.ingress_tcp

  security_group_id = aws_security_group.nomad.id
  description       = "Nomad ${each.value.name} from approved private CIDR ${each.value.cidr}"
  cidr_ipv4         = each.value.cidr
  from_port         = each.value.port
  to_port           = each.value.port
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "nomad_serf_udp" {
  for_each = local.ingress_udp

  security_group_id = aws_security_group.nomad.id
  description       = "Nomad Serf UDP from approved private CIDR ${each.value}"
  cidr_ipv4         = each.value
  from_port         = 4648
  to_port           = 4648
  ip_protocol       = "udp"
}

resource "aws_vpc_security_group_egress_rule" "nomad_private_https" {
  for_each = toset(var.allowed_cidr_blocks)

  security_group_id = aws_security_group.nomad.id
  description       = "Nomad HTTPS egress to approved private CIDR ${each.value} via endpoints/NAT"
  cidr_ipv4         = each.value
  from_port         = 443
  to_port           = 443
  ip_protocol       = "tcp"
}

resource "aws_iam_role" "nomad" {
  name = "${var.name_prefix}-nomad-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = merge(var.tags, { Name = "${var.name_prefix}-nomad-role" })
}

resource "aws_iam_role_policy_attachment" "nomad_ssm" {
  role       = aws_iam_role.nomad.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "nomad" {
  name = "${var.name_prefix}-nomad-profile"
  role = aws_iam_role.nomad.name
  tags = merge(var.tags, { Name = "${var.name_prefix}-nomad-profile" })
}

resource "aws_instance" "server" {
  count                       = var.server_count
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = element(var.private_subnet_ids, count.index % length(var.private_subnet_ids))
  vpc_security_group_ids      = [aws_security_group.nomad.id]
  iam_instance_profile        = aws_iam_instance_profile.nomad.name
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
    component    = "server"
    node_index   = count.index + 1
    name_prefix  = var.name_prefix
    server_count = var.server_count
  })

  tags = merge(var.tags, {
    Name                       = "${var.name_prefix}-nomad-server-${count.index + 1}"
    "ecom.lab/role"            = "nomad-server"
    "ecom.lab/comparison-only" = "true"
  })
}

resource "aws_instance" "client" {
  count                       = var.client_count
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = element(var.private_subnet_ids, count.index % length(var.private_subnet_ids))
  vpc_security_group_ids      = [aws_security_group.nomad.id]
  iam_instance_profile        = aws_iam_instance_profile.nomad.name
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
    component    = "client"
    node_index   = count.index + 1
    name_prefix  = var.name_prefix
    server_count = var.server_count
  })

  tags = merge(var.tags, {
    Name                       = "${var.name_prefix}-nomad-client-${count.index + 1}"
    "ecom.lab/role"            = "nomad-client"
    "ecom.lab/comparison-only" = "true"
  })
}

resource "terraform_data" "comparison_contract" {
  input = {
    name_prefix     = var.name_prefix
    primary_runtime = var.primary_runtime
    comparison_only = var.comparison_only
    server_count    = var.server_count
    client_count    = var.client_count
    version         = var.approved_nomad_version
    tags            = var.tags
  }

  lifecycle {
    precondition {
      condition     = var.primary_runtime == "ecs-fargate"
      error_message = "Nomad comparison lab must not change the primary runtime; ECS Fargate remains primary."
    }
    precondition {
      condition     = var.comparison_only == true
      error_message = "Nomad comparison lab must remain comparison_only=true."
    }
  }
}
