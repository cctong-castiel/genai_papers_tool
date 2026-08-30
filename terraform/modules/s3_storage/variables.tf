variable "bucket_name" {
  type        = string
  description = "Name of the S3 bucket"
}

variable "github_repo" {
  type        = string
  description = "GitHub repository in format 'owner/repo_name' (e.g., 'your-org/genai_papers_tool')"
}