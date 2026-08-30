output "aws_s3_bucket_name" {
  value       = module.s3_storage.bucket_name
  description = "Set this as AWS_S3_BUCKET_NAME in GitHub Secrets"
}

output "aws_iam_role_arn" {
  value       = module.s3_storage.role_arn
  description = "Set this as AWS_ROLE_ARN in GitHub Secrets"
}