output "secret_arn" {
  description = "Secrets Manager ARN containing the AuraDB connection settings."
  value       = aws_secretsmanager_secret.aura.arn
}

output "secret_name" {
  description = "Secrets Manager name containing the AuraDB connection settings."
  value       = aws_secretsmanager_secret.aura.name
}

output "graph_uri" {
  description = "AuraDB Bolt URI for application configuration."
  value       = var.graph_uri
}