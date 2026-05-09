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

resource "aws_s3_bucket" "s3_example" {
  bucket = "my-tf-test-bucket-32472323"

  tags = {
    Name        = "My bucket"
    Environment = "Dev"
  }
}

resource "aws_s3_bucket_versioning" "terraform_state" {
    bucket = "devops-directive-tf-state"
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