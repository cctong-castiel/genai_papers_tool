output "aws_s3_bucket_name" {
  value       = module.s3_storage.bucket_name
  description = "Set this as AWS_S3_BUCKET_NAME in GitHub Secrets"
}

output "aws_iam_role_arn" {
  value       = module.s3_storage.role_arn
  description = "Set this as AWS_ROLE_ARN in GitHub Secrets"
}

output "n8n_cluster_endpoint" {
  value       = module.n8n_k8s.cluster_endpoint
  description = "EKS cluster endpoint for n8n_k8s"
}

output "n8n_url" {
  value       = module.n8n_k8s.n8n_url
  description = "URL to access the n8n web interface"
}

output "ecr_n8n_repository_url" {
  value       = module.n8n_k8s.ecr_n8n_repository_url
  description = "ECR repository URL for n8n engine image"
}

output "ecr_n8n_runner_repository_url" {
  value       = module.n8n_k8s.ecr_n8n_runner_repository_url
  description = "ECR repository URL for n8n task runner image"
}

output "neo4j_secret_arn" {
  value       = var.enable_neo4j_aura ? module.neo4j_aura[0].secret_arn : null
  description = "AuraDB connection secret ARN when enabled"
}

output "ollama_endpoint" {
  value       = var.enable_ollama ? module.ollama[0].ollama_endpoint : null
  description = "Ollama endpoint when the Ollama module is enabled"
}