output "ecr_n8n_repository_url" {
  description = "ECR repository URL for n8n engine image"
  value       = var.create_ecr_repositories ? aws_ecr_repository.n8n[0].repository_url : null
}

output "ecr_n8n_runner_repository_url" {
  description = "ECR repository URL for n8n task runner image"
  value       = var.create_ecr_repositories ? aws_ecr_repository.n8n_runner[0].repository_url : null
}
