terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

provider "aws" {
  region = var.aws_region
}

resource "aws_ecr_repository" "n8n" {
  count                = var.create_ecr_repositories ? 1 : 0
  name                 = "${var.cluster_name}-n8n"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = {
    Name = "${var.cluster_name}-n8n"
  }
}

resource "aws_ecr_repository" "n8n_runner" {
  count                = var.create_ecr_repositories ? 1 : 0
  name                 = "${var.cluster_name}-n8n-runner"
  image_tag_mutability = "MUTABLE"

  image_scanning_configuration {
    scan_on_push = true
  }

  tags = {
    Name = "${var.cluster_name}-n8n-runner"
  }
}
