variable "aws_region" {
  description = "AWS region for the Lightsail instance."
  type        = string
  default     = "ap-south-1"
}

variable "availability_zone" {
  description = "Lightsail availability zone in the selected region."
  type        = string
  default     = "ap-south-1a"
}

variable "name" {
  description = "Name used for the Lightsail instance and static IP."
  type        = string
  default     = "genai-papers-n8n"
}

variable "bundle_id" {
  description = "Lightsail plan. small_3_0 provides 2 GiB RAM for a reliable single-node n8n deployment."
  type        = string
  default     = "small_3_0"
}

variable "n8n_domain_name" {
  description = "Fully qualified domain name pointing to the static IP, for example n8n.example.com."
  type        = string

  validation {
    condition     = length(var.n8n_domain_name) > 0 && can(regex("^[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$", var.n8n_domain_name))
    error_message = "domain_name must be a fully qualified domain name."
  }
}

variable "n8n_timezone" {
  description = "Timezone used by n8n schedules."
  type        = string
  default     = "Asia/Hong_Kong"
}

variable "n8n_image" {
  description = "Pinned n8n image tag."
  type        = string
  default     = "docker.n8n.io/n8nio/n8n:latest"
}

variable "ollama_base_url" {
  description = "Base URL for Ollama API."
  type        = string
  default     = ""
}

variable "graph_uri" {
  description = "Neo4j Aura URI."
  type        = string
  default     = ""
}

variable "graph_username" {
  description = "Neo4j Aura Username."
  type        = string
  default     = ""
}

variable "graph_password" {
  description = "Neo4j Aura Password."
  type        = string
  default     = ""
}

variable "table_name" {
  description = "SQLite table name."
  type        = string
  default     = "papers_index"
}

variable "langfuse_public_key" {
  description = "Langfuse Public Key."
  type        = string
  default     = ""
}

variable "langfuse_secret_key" {
  description = "Langfuse Secret Key."
  type        = string
  default     = ""
}

variable "langfuse_host" {
  description = "Langfuse host URL."
  type        = string
}

variable "route53_zone_id" {
  description = "Route53 Hosted Zone ID."
  type        = string
  default     = ""
}