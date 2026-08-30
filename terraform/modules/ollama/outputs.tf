output "instance_id" {
  description = "EC2 instance ID hosting Ollama."
  value       = aws_instance.ollama.id
}

output "public_ip" {
  description = "Public IP of the Ollama instance."
  value       = aws_instance.ollama.public_ip
}

output "ollama_endpoint" {
  description = "OpenAI-compatible Ollama endpoint."
  value       = "http://${aws_instance.ollama.public_ip}:11434/v1"
}

output "instance_public_ip" {
  description = "Public IP address of the Ollama instance."
  value       = aws_instance.ollama.public_ip
}

output "ssm_command" {
  description = "Command to connect to the instance without opening SSH."
  value       = "aws ssm start-session --target ${aws_instance.ollama.id} --region ${var.aws_region}"
}