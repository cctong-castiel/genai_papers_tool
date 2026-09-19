output "n8n_url" {
  description = "HTTPS URL for the n8n editor."
  value       = "https://${var.n8n_domain_name}"
}

output "static_ip" {
  description = "Static IP address to use for the DNS A record."
  value       = aws_lightsail_static_ip.n8n.ip_address
}

output "instance_name" {
  description = "Lightsail instance name."
  value       = aws_lightsail_instance.n8n.name
}