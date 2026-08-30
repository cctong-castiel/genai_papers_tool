output "bucket_name" {
  value       = aws_s3_bucket.wheels_bucket.id
  description = "S3 Bucket Name"
}

output "role_arn" {
  value       = aws_iam_role.github_cd_role.arn
  description = "ARN for GitHub Actions OIDC Role"
}