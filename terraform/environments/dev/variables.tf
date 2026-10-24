variable "aws_region" {
  type    = string
  default = "ap-south-1"
}

variable "bucket_name" {
  type = string
}

variable "github_repo" {
  type = string
}

variable "enable_n8n" {
  type    = bool
  default = false
}

variable "n8n_availability_zone" {
  type    = string
  default = "ap-northeast-1a"
}

variable "n8n_name" {
  type    = string
  default = "genai-papers-n8n"
}

variable "n8n_bundle_id" {
  type    = string
  default = "micro_2_1"
}

variable "n8n_domain_name" {
  type    = string
  default = "genai-papers-n8n.com"
}

variable "n8n_route53_zone_id" {
  description = "Route53 Hosted Zone ID for n8n domain."
  type        = string
  default     = ""
}

variable "n8n_timezone" {
  type    = string
  default = "Asia/Hong_Kong"
}

variable "enable_neo4j_aura" {
  type    = bool
  default = false
}

variable "neo4j_secret_name" {
  type    = string
  default = "genai-papers/neo4j-aura-v2"
}

variable "neo4j_graph_uri" {
  type    = string
  default = "neo4j+s://example.databases.neo4j.io"
}

variable "neo4j_graph_username" {
  type    = string
  default = "neo4j"
}

variable "neo4j_graph_password" {
  type      = string
  sensitive = true
  default   = ""
}

variable "enable_ollama" {
  type    = bool
  default = false
}

variable "ollama_name" {
  type    = string
  default = "genai-papers-ollama"
}

variable "ollama_instance_type" {
  type    = string
  default = "t3.medium"
}

variable "ollama_model_name" {
  type    = string
  default = "llama3.2:1b"
}

variable "ollama_root_volume_size" {
  type    = number
  default = 30
}

variable "ollama_allowed_cidr_blocks" {
  type    = list(string)
  default = []
}

variable "ollama_key_name" {
  type     = string
  default  = null
  nullable = true
}

variable "ollama_ssh_cidr_blocks" {
  type    = list(string)
  default = []
}

variable "table_name" {
  type        = string
  description = "Name of the DynamoDB or database table"
  default     = "genai_papers_table" # Adjust or remove default as needed
}

variable "langfuse_public_key" {
  type        = string
  description = "Langfuse public key"
}

variable "langfuse_secret_key" {
  type        = string
  description = "Langfuse secret key"
}

variable "langfuse_host" {
  type        = string
  description = "Langfuse host"
}

variable "ollama_base_url" {
  type        = string
  description = "Base URL for the Ollama service"
  default     = "http://localhost:11434" # Adjust default if needed
}

variable "n8n_subdomain" {
  type        = string
  description = "Subdomain for n8n"
  default     = "n8n"
}

variable "openai_api_key" {
  type        = string
  description = "OpenAI API Key for n8n runners"
  sensitive   = true
  default     = null
}

variable "n8n_image" {
  type        = string
  description = "Docker image for n8n engine"
  default     = "docker.n8n.io/n8nio/n8n:latest"
}

variable "n8n_runner_image" {
  type        = string
  description = "Docker image for n8n task runner"
  default     = "n8nio/runners:latest"
}

variable "n8n_runners_auth_token" {
  type        = string
  description = "Shared auth token between n8n engine and runner"
  default     = "aB9xL2pQ5rV8mZ1kN4cT7jY3wF6hD0gE"
  sensitive   = true
}