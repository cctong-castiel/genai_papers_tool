variable "aws_region" {
  description = "AWS region in which to deploy Ollama."
  type        = string
  default     = "ap-south-1"
}

variable "name" {
  description = "Name prefix for AWS resources."
  type        = string
  default     = "genai-papers-ollama"
}

variable "instance_type" {
  description = "Low-cost CPU EC2 instance type for lightweight Ollama models."
  type        = string
  default     = "t3.medium"
}

variable "model_name" {
  description = "Ollama model to download during instance initialization."
  type        = string
  default     = "llama3.2:1b"

  validation {
    condition     = can(regex("^[A-Za-z0-9._:/-]+$", var.model_name))
    error_message = "model_name may contain only letters, numbers, dots, underscores, colons, slashes, and hyphens."
  }
}

variable "root_volume_size" {
  description = "Root EBS volume size in GiB for the OS, Ollama, and model files."
  type        = number
  default     = 30

  validation {
    condition     = var.root_volume_size >= 20
    error_message = "root_volume_size must be at least 20 GiB for Ollama model storage."
  }
}

variable "allowed_cidr_blocks" {
  description = "CIDR blocks allowed to call the Ollama API on TCP port 11434."
  type        = list(string)
  default     = []
}

variable "key_name" {
  description = "Optional EC2 key pair name. SSH ingress is enabled only when this is set."
  type        = string
  default     = null
  nullable    = true
}

variable "ssh_cidr_blocks" {
  description = "CIDR blocks allowed to SSH when key_name is set."
  type        = list(string)
  default     = []
}