# 1. Create S3 Bucket
resource "aws_s3_bucket" "wheels_bucket" {
  bucket        = var.bucket_name
  force_destroy = true

  tags = {
    Name        = var.bucket_name
    Environment = "production"
    ManagedBy   = "Terraform"
  }
}

# Block public access to the bucket
resource "aws_s3_bucket_public_access_block" "block_public" {
  bucket                  = aws_s3_bucket.wheels_bucket.id
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

# Enable S3 Bucket Versioning
resource "aws_s3_bucket_versioning" "versioning" {
  bucket = aws_s3_bucket.wheels_bucket.id
  versioning_configuration {
    status = "Enabled"
  }
}

# 2. Create the GitHub Actions OIDC Provider
resource "aws_iam_openid_connect_provider" "github" {
  url            = "https://token.actions.githubusercontent.com"
  client_id_list = ["sts.amazonaws.com"]

  # Thumbprint for token.actions.githubusercontent.com
  thumbprint_list = ["6938fd4d98bab03faadb97b34396831e3780aea1", "1c58a2a851ce27073fe04114581630d8a7d302da"]
}

# 3. IAM Role for GitHub Actions (Trust Policy)
resource "aws_iam_role" "github_cd_role" {
  name = "${var.bucket_name}-github-cd-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Principal = {
          # Reference the newly created OIDC provider resource ARN
          Federated = aws_iam_openid_connect_provider.github.arn
        }
        Action = "sts:AssumeRoleWithWebIdentity"
        Condition = {
          StringEquals = {
            "token.actions.githubusercontent.com:aud" = "sts.amazonaws.com"
          }
          StringLike = {
            "token.actions.githubusercontent.com:sub" = "repo:${var.github_repo}:*"
          }
        }
      }
    ]
  })
}

# 4. IAM Policy allowing S3 sync/upload access
resource "aws_iam_policy" "s3_upload_policy" {
  name        = "${var.bucket_name}-s3-upload-policy"
  description = "Allows GitHub Actions CD pipeline to upload Python wheel packages"

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "s3:PutObject",
          "s3:GetObject",
          "s3:ListBucket"
        ]
        Resource = [
          aws_s3_bucket.wheels_bucket.arn,
          "${aws_s3_bucket.wheels_bucket.arn}/*"
        ]
      }
    ]
  })
}

# Attach Policy to Role
resource "aws_iam_role_policy_attachment" "attach_upload_policy" {
  role       = aws_iam_role.github_cd_role.name
  policy_arn = aws_iam_policy.s3_upload_policy.arn
}