output "cluster_endpoint" {
  description = "Endpoint for EKS control plane"
  value       = aws_eks_cluster.main.endpoint
}

output "cluster_name" {
  description = "Kubernetes Cluster Name"
  value       = aws_eks_cluster.main.name
}

output "helm_release_status" {
  description = "Status of the NGINX Ingress Helm release"
  value       = helm_release.nginx_ingress.status
}

output "n8n_url" {
  description = "URL to access the n8n web interface"
  value       = local.webhook_url
}

output "n8n_host" {
  description = "Configured host for n8n"
  value       = local.n8n_host
}

output "n8n_namespace" {
  description = "Kubernetes namespace where n8n is deployed"
  value       = kubernetes_namespace_v1.n8n.metadata[0].name
}