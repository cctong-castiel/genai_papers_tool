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

output "graph_username" {
  value       = var.graph_username # or the resource attribute that provides the username (e.g., "neo4j")
  description = "Username for the Neo4j Graph database"
}

output "graph_password" {
  value       = var.graph_password # or the resource attribute generating the password (e.g., random_password.neo4j.result)
  sensitive   = true               # Recommended for credentials
  description = "Password for the Neo4j Graph database"
}