terraform {
    required_providers {
        aws = {
            source = "hashicorp/aws"
            version = "~>3.0"
        }
    }
}

# Default provider for ap-northeast-1
provider "aws" {
    region = "us-east-1"
}

resource "aws_instance" "example" {
    ami = "ami-0478d64d580a0c8e5"
    instance_type = "t3.micro"
}

# 1. Define the S3 Bucket
resource "aws_s3_bucket" "terraform_state" {
  bucket = "devops-directive-tf-state-983493"
}

# 2. Enable Versioning (Standalone Resource)
resource "aws_s3_bucket_versioning" "terraform_state_versioning" {
  bucket = aws_s3_bucket.terraform_state.id
  versioning_configuration {
    status = "Enabled"
  }
}

resource "aws_dynamodb_table" "terraform_locks" {
    name = "terraform-state-locking"
    billing_mode = "PAY_PER_REQUEST"
    hash_key = "LockID"
    attribute {
        name = "LockID"
        type = "S"
    }
}