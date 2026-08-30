output "aws_s3_bucket_name" {
  value       = module.s3_storage.bucket_name
  description = "Set this as AWS_S3_BUCKET_NAME in GitHub Secrets"
}

output "aws_iam_role_arn" {
  value       = module.s3_storage.role_arn
  description = "Set this as AWS_ROLE_ARN in GitHub Secrets"
}

output "n8n_url" {
  value       = var.enable_n8n ? module.n8n[0].n8n_url : null
  description = "n8n URL when the n8n module is enabled"
}

output "neo4j_secret_arn" {
  value       = var.enable_neo4j_aura ? module.neo4j_aura[0].secret_arn : null
  description = "AuraDB connection secret ARN when enabled"
}

output "ollama_endpoint" {
  value       = var.enable_ollama ? module.ollama[0].ollama_endpoint : null
  description = "Ollama endpoint when the Ollama module is enabled"
}