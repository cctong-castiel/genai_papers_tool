variable "aws_region" {
  type        = string
  description = "AWS region"
}

variable "cluster_name" {
  type        = string
  description = "EKS cluster name"
  default     = "genai-papers-n8n-eks-cluster"
}

variable "vpc_id" {
  type        = string
  description = "VPC ID"
}

variable "subnet_ids" {
  type        = list(string)
  description = "Subnet IDs"
}

variable "eks_cluster_endpoint" {
  type        = string
  description = "EKS cluster endpoint"
}

variable "eks_cluster_ca_certificate" {
  type        = string
  description = "EKS cluster CA certificate"
}

variable "domain_name" {
  type        = string
  description = "Domain name for n8n"
}

variable "subdomain" {
  type        = string
  description = "Subdomain for n8n"
}

variable "n8n_timezone" {
  type        = string
  default     = "UTC"
}

variable "openai_api_key" {
  type        = string
  description = "OpenAI API Key"
  sensitive   = true
}

variable "table_name" {
  type        = string
  description = "Database table name"
}

variable "graph_uri" {
  type        = string
  description = "Neo4j URI"
}

variable "graph_username" {
  type        = string
  description = "Neo4j Username"
}

variable "graph_password" {
  type        = string
  description = "Neo4j Password"
  sensitive   = true
}

variable "langfuse_public_key" {
  type        = string
  description = "Langfuse Public Key"
}

variable "langfuse_secret_key" {
  type        = string
  description = "Langfuse Secret Key"
  sensitive   = true
}

variable "langfuse_host" {
  type        = string
  description = "Langfuse Host"
}
