variable "aws_region" {
  type        = string
  description = "AWS region"
  default     = "ap-south-1"
}

variable "cluster_name" {
  type        = string
  description = "EKS cluster name"
  default     = "genai-papers-n8n-eks-cluster"
}

variable "create_ecr_repositories" {
  type        = bool
  description = "Create AWS ECR repositories for n8n engine and runner images"
  default     = true
}
