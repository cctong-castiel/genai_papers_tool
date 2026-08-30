terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
    random = {
      source  = "hashicorp/random"
      version = "~> 3.6"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

resource "random_password" "encryption_key" {
  length  = 32
  special = false
}

resource "aws_lightsail_instance" "n8n" {
  name              = var.name
  availability_zone = var.availability_zone
  blueprint_id      = "ubuntu_22_04"
  bundle_id         = var.bundle_id

  user_data = templatefile("${path.module}/user_data.sh.tftpl", {
    domain_name        = var.domain_name
    timezone           = var.timezone
    n8n_encryption_key = random_password.encryption_key.result
    n8n_image          = var.n8n_image
  })

  tags = {
    Name = var.name
  }
}

resource "aws_lightsail_static_ip" "n8n" {
  name = "${var.name}-ip"
}

resource "aws_lightsail_static_ip_attachment" "n8n" {
  static_ip_name = aws_lightsail_static_ip.n8n.name
  instance_name  = aws_lightsail_instance.n8n.name
}

resource "aws_lightsail_instance_public_ports" "n8n" {
  instance_name = aws_lightsail_instance.n8n.name

  port_info {
    protocol  = "tcp"
    from_port = 80
    to_port   = 80
    cidr_list = ["0.0.0.0/0"]
  }

  port_info {
    protocol  = "tcp"
    from_port = 443
    to_port   = 443
    cidr_list = ["0.0.0.0/0"]
  }
}