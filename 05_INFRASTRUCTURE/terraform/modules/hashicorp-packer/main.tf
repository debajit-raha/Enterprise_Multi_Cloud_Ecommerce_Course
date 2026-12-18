resource "aws_iam_role" "packer_builder" {
  name = "${var.name_prefix}-packer-builder"
  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [{
      Effect    = "Allow"
      Principal = { Service = "ec2.amazonaws.com" }
      Action    = "sts:AssumeRole"
    }]
  })
  tags = merge(var.tags, { Name = "${var.name_prefix}-packer-builder-role", "ecom.lab/role" = "packer-builder" })
}

resource "aws_iam_role_policy" "packer_builder" {
  name = "${var.name_prefix}-packer-builder-policy"
  role = aws_iam_role.packer_builder.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "PackerBuildAndSnapshot"
        Effect = "Allow"
        Action = [
          "ec2:DescribeImages",
          "ec2:DescribeInstances",
          "ec2:DescribeSnapshots",
          "ec2:DescribeVolumes",
          "ec2:DescribeSubnets",
          "ec2:DescribeSecurityGroups",
          "ec2:RunInstances",
          "ec2:StopInstances",
          "ec2:TerminateInstances",
          "ec2:CreateTags",
          "ec2:CreateVolume",
          "ec2:AttachVolume",
          "ec2:DetachVolume",
          "ec2:DeleteVolume",
          "ec2:CreateSnapshot",
          "ec2:DeleteSnapshot",
          "ec2:CreateImage",
          "ec2:DeregisterImage"
        ]
        Resource = "*"
      },
      {
        Sid    = "KmsEncryptAmiSnapshots"
        Effect = "Allow"
        Action = [
          "kms:Encrypt",
          "kms:Decrypt",
          "kms:GenerateDataKey",
          "kms:DescribeKey"
        ]
        Resource = var.kms_key_arn
      }
    ]
  })
}

resource "aws_iam_instance_profile" "packer_builder" {
  name = "${var.name_prefix}-packer-builder"
  role = aws_iam_role.packer_builder.name
  tags = merge(var.tags, { Name = "${var.name_prefix}-packer-builder-profile" })
}

resource "terraform_data" "image_contract" {
  input = {
    name_prefix           = var.name_prefix
    aws_region            = var.aws_region
    ami_id                = var.ami_id
    source_ami_id         = var.source_ami_id
    base_image_checksum   = var.base_image_checksum
    packer_plugin_version = var.packer_plugin_version
    scan_result           = var.scan_result
    target_workload       = var.target_workload
    kms_key_arn           = var.kms_key_arn
    tags                  = merge(var.tags, var.image_tags)
  }

  lifecycle {
    precondition {
      condition     = var.ami_id != var.source_ami_id
      error_message = "ami_id must be the Packer-built immutable image, not the unchanged source AMI."
    }
    precondition {
      condition     = var.scan_result == "PASS"
      error_message = "Packer-built AMI cannot be promoted unless the approved scan_result is PASS."
    }
    precondition {
      condition     = var.target_workload == "ec2"
      error_message = "Packer is only for EC2-hosted platform AMIs; ECS Fargate uses container images."
    }
    precondition {
      condition     = can(regex("^= [0-9]+\\.[0-9]+\\.[0-9]+$", var.packer_plugin_version))
      error_message = "Packer amazon plugin version must be pinned to one exact version."
    }
  }
}

resource "aws_ec2_tag" "image_tags" {
  for_each    = merge(var.tags, var.image_tags)
  resource_id = var.ami_id
  key         = each.key
  value       = each.value
}
