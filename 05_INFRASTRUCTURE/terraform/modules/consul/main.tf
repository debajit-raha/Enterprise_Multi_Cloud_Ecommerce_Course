resource "aws_security_group" "consul" {
  name        = "${var.name_prefix}-consul"
  description = "Private Consul lab listeners only from explicitly allowed private CIDRs"
  vpc_id      = var.vpc_id
  tags        = merge(var.tags, { Name = "${var.name_prefix}-consul-sg", "ecom.lab/role" = "consul" })
}

locals {
  consul_ports = {
    server_rpc = 8300
    serf_lan   = 8301
    serf_wan   = 8302
    http_api   = 8500
    dns_tcp    = 8600
  }
  ingress_rules = {
    for pair in setproduct(var.allowed_cidr_blocks, keys(local.consul_ports)) :
    "${replace(pair[0], "/", "_")}-${pair[1]}" => {
      cidr = pair[0]
      name = pair[1]
      port = local.consul_ports[pair[1]]
    }
  }
  egress_rules = {
    for pair in setproduct(var.allowed_cidr_blocks, ["https", "dns"]) :
    "${replace(pair[0], "/", "_")}-${pair[1]}" => {
      cidr     = pair[0]
      port     = pair[1] == "https" ? 443 : 53
      protocol = pair[1] == "https" ? "tcp" : "udp"
    }
  }
}

resource "aws_vpc_security_group_ingress_rule" "consul" {
  for_each = local.ingress_rules

  security_group_id = aws_security_group.consul.id
  description       = "Consul ${each.value.name} from approved private CIDR ${each.value.cidr}"
  cidr_ipv4         = each.value.cidr
  from_port         = each.value.port
  to_port           = each.value.port
  ip_protocol       = "tcp"
}

resource "aws_vpc_security_group_ingress_rule" "serf_lan_udp" {
  for_each = toset(var.allowed_cidr_blocks)

  security_group_id = aws_security_group.consul.id
  description       = "Consul Serf LAN UDP from approved private CIDR ${each.value}"
  cidr_ipv4         = each.value
  from_port         = 8301
  to_port           = 8301
  ip_protocol       = "udp"
}

resource "aws_vpc_security_group_egress_rule" "consul_private" {
  for_each = local.egress_rules

  security_group_id = aws_security_group.consul.id
  description       = "Consul egress ${each.value.protocol}/${each.value.port} to approved private CIDR ${each.value.cidr} via endpoints/NAT"
  cidr_ipv4         = each.value.cidr
  from_port         = each.value.port
  to_port           = each.value.port
  ip_protocol       = each.value.protocol
}

resource "aws_iam_role" "consul" {
  name = "${var.name_prefix}-consul-role"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = merge(var.tags, { Name = "${var.name_prefix}-consul-role" })
}

resource "aws_iam_role_policy_attachment" "consul_ssm" {
  role       = aws_iam_role.consul.name
  policy_arn = "arn:aws:iam::aws:policy/AmazonSSMManagedInstanceCore"
}

resource "aws_iam_instance_profile" "consul" {
  name = "${var.name_prefix}-consul-profile"
  role = aws_iam_role.consul.name
  tags = merge(var.tags, { Name = "${var.name_prefix}-consul-profile" })
}

resource "aws_instance" "consul" {
  count                       = var.server_count
  ami                         = var.ami_id
  instance_type               = var.instance_type
  subnet_id                   = element(var.private_subnet_ids, count.index % length(var.private_subnet_ids))
  vpc_security_group_ids      = [aws_security_group.consul.id]
  iam_instance_profile        = aws_iam_instance_profile.consul.name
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
    node_index      = count.index + 1
    server_count    = var.server_count
    connect_enabled = var.enable_connect
  })

  tags = merge(var.tags, {
    Name            = "${var.name_prefix}-consul-${count.index + 1}"
    "ecom.lab/role" = "consul-server"
  })
}
