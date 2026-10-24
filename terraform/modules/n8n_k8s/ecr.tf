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
