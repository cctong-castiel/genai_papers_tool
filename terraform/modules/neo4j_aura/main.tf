terraform {
  required_version = ">= 1.5.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
}

resource "aws_secretsmanager_secret" "aura" {
  name                    = var.secret_name
  description             = "Neo4j AuraDB connection settings"
  recovery_window_in_days = 0 # Forces immediate deletion on terraform destroy
}

resource "aws_secretsmanager_secret_version" "aura" {
  secret_id = aws_secretsmanager_secret.aura.id
  secret_string = jsonencode({
    GRAPH_URI      = var.graph_uri
    GRAPH_USERNAME = var.graph_username
    GRAPH_PASSWORD = var.graph_password
  })
}