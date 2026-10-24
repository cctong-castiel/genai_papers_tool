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
  default     = null
}

variable "subnet_ids" {
  type        = list(string)
  description = "Subnet IDs"
  default     = []
}

variable "eks_cluster_endpoint" {
  type        = string
  description = "EKS cluster endpoint"
  default     = null
}

variable "eks_cluster_ca_certificate" {
  type        = string
  description = "EKS cluster CA certificate"
  default     = null
}

variable "domain_name" {
  type        = string
  description = "Domain name for n8n"
  default     = null
}

variable "subdomain" {
  type        = string
  description = "Subdomain for n8n"
  default     = null
}

variable "n8n_timezone" {
  type    = string
  default = "UTC"
}

variable "openai_api_key" {
  type        = string
  description = "OpenAI API Key"
  sensitive   = true
  default     = null
}

variable "table_name" {
  type        = string
  description = "Database table name"
  default     = null
}

variable "graph_uri" {
  type        = string
  description = "Neo4j URI"
  default     = null
}

variable "graph_username" {
  type        = string
  description = "Neo4j Username"
  default     = null
}

variable "graph_password" {
  type        = string
  description = "Neo4j Password"
  sensitive   = true
  default     = null
}

variable "langfuse_public_key" {
  type        = string
  description = "Langfuse Public Key"
  default     = null
}

variable "langfuse_secret_key" {
  type        = string
  description = "Langfuse Secret Key"
  sensitive   = true
  default     = null
}

variable "langfuse_host" {
  type        = string
  description = "Langfuse Host"
  default     = null
}

variable "n8n_image" {
  type        = string
  description = "Docker image for n8n engine (can be custom built from n8n-compose/Dockerfile)"
  default     = "docker.n8n.io/n8nio/n8n:latest"
}

variable "n8n_runner_image" {
  type        = string
  description = "Docker image for n8n task runner (built from n8n-compose/Dockerfile.runner)"
  default     = "n8nio/runners:latest"
}

variable "n8n_runners_auth_token" {
  type        = string
  description = "Shared auth token between n8n engine and external runner"
  default     = "aB9xL2pQ5rV8mZ1kN4cT7jY3wF6hD0gE"
  sensitive   = true
}

variable "n8n_encryption_key" {
  type        = string
  description = "Encryption key for n8n"
  default     = null
  sensitive   = true
}

variable "n8n_protocol" {
  type        = string
  description = "Protocol for n8n (https or http)"
  default     = "https"
}

variable "n8n_runners_enabled" {
  type        = bool
  description = "Enable external runners broker in n8n engine"
  default     = true
}

variable "n8n_runners_task_timeout" {
  type        = number
  description = "Task runner timeout in seconds"
  default     = 900
}

variable "namespace" {
  type        = string
  description = "Kubernetes namespace for n8n deployment"
  default     = "n8n"
}

variable "enable_persistence" {
  type        = bool
  description = "Enable PVC persistence for n8n data directory"
  default     = false
}

variable "storage_size" {
  type        = string
  description = "Storage size for n8n PVC"
  default     = "10Gi"
}

variable "n8n_replicas" {
  type        = number
  description = "Number of n8n engine replicas"
  default     = 1
}

variable "n8n_runner_replicas" {
  type        = number
  description = "Number of n8n runner replicas"
  default     = 1
}

variable "task_runners_json_path" {
  type        = string
  description = "Path to n8n-task-runners.json file (defaults to n8n-compose/n8n-task-runners.json)"
  default     = ""
}

variable "create_ecr_repositories" {
  type        = bool
  description = "Create AWS ECR repositories for n8n engine and runner images"
  default     = true
}

variable "enable_tls" {
  type        = bool
  description = "Enable TLS on ingress"
  default     = false
}

variable "tls_secret_name" {
  type        = string
  description = "TLS secret name for ingress"
  default     = "n8n-tls"
}
