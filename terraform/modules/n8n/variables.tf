variable "aws_region" {
  description = "AWS region for the Lightsail instance."
  type        = string
  default     = "ap-northeast-1"
}

variable "availability_zone" {
  description = "Lightsail availability zone in the selected region."
  type        = string
  default     = "ap-northeast-1a"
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

variable "domain_name" {
  description = "Fully qualified domain name pointing to the static IP, for example n8n.example.com."
  type        = string

  validation {
    condition     = length(var.domain_name) > 0 && can(regex("^[A-Za-z0-9.-]+\\.[A-Za-z]{2,}$", var.domain_name))
    error_message = "domain_name must be a fully qualified domain name."
  }
}

variable "timezone" {
  description = "Timezone used by n8n schedules."
  type        = string
  default     = "Asia/Hong_Kong"
}

variable "n8n_image" {
  description = "Pinned n8n image tag."
  type        = string
  default     = "docker.n8n.io/n8nio/n8n:latest"
}