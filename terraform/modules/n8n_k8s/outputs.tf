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