variable "aws_region" {
  description = "AWS region in which to store the AuraDB connection secret."
  type        = string
  default     = "ap-south-1"
}

variable "secret_name" {
  description = "AWS Secrets Manager name for AuraDB credentials."
  type        = string
  default     = "genai-papers/neo4j-aura-v2"
}

/*
variable "graph_uri" {
  description = "AuraDB Bolt URI, for example neo4j+s://xxxx.databases.neo4j.io."
  type        = string

  validation {
    condition     = can(regex("^neo4j\\+s://[^/]+$", var.graph_uri))
    error_message = "graph_uri must be a secure AuraDB Bolt URI such as neo4j+s://instance.databases.neo4j.io."
  }
}
*/
variable "graph_uri" {
  type        = string
  description = "Neo4j connection URI"

  validation {
    condition     = can(regex("^(neo4j|neo4j\\+s|neo4j\\+ssc|bolt|bolt\\+s|bolt\\+ssc)://", var.graph_uri))
    error_message = "graph_uri must be a valid Neo4j URI scheme (e.g., neo4j+s://, neo4j://, or bolt://)."
  }
}

variable "graph_username" {
  description = "AuraDB username."
  type        = string
  default     = "neo4j"
}

variable "graph_password" {
  description = "AuraDB password. Supply this through a secret tfvars file or an environment variable."
  type        = string
  sensitive   = true
}