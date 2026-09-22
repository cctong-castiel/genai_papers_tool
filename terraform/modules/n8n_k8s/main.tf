terraform {
  required_providers {
    kubernetes = {
      source  = "hashicorp/kubernetes"
      version = ">= 2.0.0"
    }
    helm = {
      source  = "hashicorp/helm"
      version = ">= 2.0.0"
    }
  }
}

provider "kubernetes" {
  host                   = var.eks_cluster_endpoint
  cluster_ca_certificate = base64decode(var.eks_cluster_ca_certificate)
  token                  = data.aws_eks_cluster_auth.cluster.token
}

data "aws_eks_cluster_auth" "cluster" {
  name = var.cluster_name
}

# --- Helm: Traefik Ingress Controller ---
resource "helm_release" "traefik" {
  name       = "traefik"
  repository = "https://traefik.github.io/charts"
  chart      = "traefik"
  namespace  = "kube-system"

  set {
    name  = "service.type"
    value = "LoadBalancer"
  }
}

# --- Kubernetes: Secrets & ConfigMaps ---
resource "kubernetes_secret" "n8n_secrets" {
  metadata {
    name      = "n8n-secrets"
    namespace = "default"
  }

  data = {
    OPENAI_API_KEY = var.openai_api_key
    GRAPH_PASSWORD = var.graph_password
    LANGFUSE_SECRET_KEY = var.langfuse_secret_key
  }
}

resource "kubernetes_configmap" "n8n_config" {
  metadata {
    name      = "n8n-config"
    namespace = "default"
  }

  data = {
    N8N_RUNNERS_AUTH_TOKEN = "aB9xL2pQ5rV8mZ1kN4cT7jY3wF6hD0gE"
    N8N_RUNNERS_BROKER_LISTEN_ADDRESS = "0.0.0.0"
    N8N_RUNNERS_TASK_TIMEOUT = "900"
    TABLE_NAME = var.table_name
    GRAPH_URI = var.graph_uri
    GRAPH_USERNAME = var.graph_username
    LANGFUSE_HOST = var.langfuse_host
    LANGFUSE_PUBLIC_KEY = var.langfuse_public_key
    DOMAIN_NAME = var.domain_name
    SUBDOMAIN = var.subdomain
    N8N_PROTOCOL = "https"
    N8N_PORT = "5678"
    N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS = "true"
    N8N_RESTRICT_FILE_ACCESS_TO = "/files"
    NODE_ENV = "production"
    TZ = var.n8n_timezone
  }
}

# --- Kubernetes: n8n Deployment ---
resource "kubernetes_deployment" "n8n" {
  metadata {
    name      = "n8n"
    namespace = "default"
    labels = {
      app = "n8n"
    }
  }

  spec {
    replicas = 1
    selector {
      match_labels = {
        app = "n8n"
      }
    }
    template {
      metadata {
        labels = {
          app = "n8n"
        }
      }
      spec {
        containers {
          name  = "n8n"
          image = "docker.io/n8nio/n8n:latest"

          env_from {
            config_map {
              name = kubernetes_configmap.n8n_config.metadata[0].name
            }
          }

          env_from {
            secret_ref {
              name = kubernetes_secret.n8n_secrets.metadata[0].name
            }
          }

          port {
            container_port = 5678
          }

          volume_mounts {
            name       = "n8n-data"
            mount_path = "/home/node/.n8n"
          }
        }

        volume {
          name = "n8n-data"
          persistent_volume_claim {
            claim_name = "n8n-pvc"
          }
        }
      }
    }
  }
}

# --- Kubernetes: Service for n8n ---
resource "kubernetes_service" "n8n" {
  metadata {
    name      = "n8n"
    namespace = "default"
  }
  spec {
    selector = {
      app = "n8n"
    }
    port {
      port        = 5678
      target_port = 5678
    }
    type = "ClusterIP"
  }
}

# --- Kubernetes: Ingress for n8n (via Traefik) ---
resource "kubernetes_ingress" "n8n" {
  metadata {
    name      = "n8n-ingress"
    namespace = "default"
    annotations = {
      "traefik.ingress.kubernetes.io/router.entrypoints" = "websecure"
      "traefik.ingress.kubernetes.io/router.tls" = "true"
    }
  }

  spec {
    rule {
      host = var.domain_name
      http {
        path {
          path      = "/"
          path_type = "Prefix"
          backend {
            service {
              name = kubernetes_service.n8n.metadata[0].name
              port {
                number = 5678
              }
            }
          }
        }
      }
    }
    tls {
      hosts       = [var.domain_name]
      secret_name = "n8n-tls-secret" # This would be handled by cert-manager in a real setup
    }
  }
}

# --- Kubernetes: n8n-runner Deployment ---
resource "kubernetes_deployment" "n8n_runner" {
  metadata {
    name      = "n8n-runner"
    namespace = "default"
    labels = {
      app = "n8n-runner"
    }
  }

  spec {
    replicas = 1
    selector {
      match_labels = {
        app = "n8n-runner"
      }
    }
    template {
      metadata {
        labels = {
          app = "n8n-runner"
        }
      }
      spec {
        containers {
          name  = "n8n-runner"
          image = "docker.io/n8nio/n8n:latest" # Using same image for simplicity, or a custom one if needed

          env_from {
            config_map {
              name = kubernetes_configmap.n8n_config.metadata[0].name
            }
          }

          env_from {
            secret_ref {
              name = kubernetes_secret.n8n_secrets.metadata[0].name
            }
          }

          port {
            container_port = 5678
          }
        }
      }
    }
  }
}

# --- Kubernetes: Persistent Volume Claim ---
resource "kubernetes_persistent_volume_claim" "n8n_pvc" {
  metadata {
    name      = "n8n-pvc"
    namespace = "default"
  }
  spec {
    access_modes = ["ReadWriteOnce"]
    resources {
      requests = {
        storage = "10Gi"
      }
    }
  }
}

        container {
          image = "docker.n8n.io/n8nio/n8n:latest"
          name  = "n8n"

          env_from {
            config_map {
              name = kubernetes_configmap.n8n_config.metadata[0].name
            }
          }

          env_from {
            secret {
              name = kubernetes_secret.n8n_secrets.metadata[0].name
            }
          }

          port {
            container_port = 5678
          }

          volume_mount {
            name       = "n8n-data"
            mount_path = "/home/node/.n8n"
          }

          volume_mount {
            name       = "n8n-scripts"
            mount_path = "/home/node/n8n-scripts"
          }

          volume_mount {
            name       = "src"
            mount_path = "/home/node/src"
          }
        }

        volume {
          name = "n8n-data"
          persistent_volume_claim {
            claim_name = "n8n-pvc"
          }
        }

        volume {
          name = "n8name-scripts"
          config_map {
            name = "n8n-scripts-cm" # Placeholder
          }
        }

        volume {
          name = "src"
          config_map {
            name = "src-cm" # Placeholder
          }
        }
      }
    }
  }
}

# --- Kubernetes: n8n-runner Deployment ---
resource "kubernetes_deployment" "n8n_runner" {
  metadata {
    name      = "n8n-runner"
    namespace = "default"
    labels = {
      app = "n8n-runner"
    }
  }

  spec {
    replicas = 1
    selector {
      match_labels = {
        app = "n8n-runner"
      }
    }
    template {
      metadata {
        labels = {
          app = "n8n-runner"
        }
      }
      spec {
        container {
          image = "my-n8n-runner-image:latest" # User should replace this
          name  = "n8n-runner"

          env_from {
            config_map {
              name = kubernetes_configmap.n8n_config.metadata[0].name
            }
          }

          env_from {
            secret {
              name = kubernetes_secret.n8n_secrets.metadata[0].name
            }
          }

          env {
            name  = "PYTHONPATH"
            value = "/opt/runners/task-runner-python"
          }

          env {
            name  = "N8N_RUNNERS_TASK_BROKER_URI"
            value = "http://n8n:5679"
          }

          env {
            name  = "N8N_RUNNERS_EXTERNAL_ALLOW"
            value = "*"
          }

          env {
            name  = "N8N_RUNNERS_STDLIB_ALLOW"
            value = "*"
          }
        }
      }
    }
  }
}

# --- Kubernetes: Service for n8n ---
resource "kubernetes_service" "n8n" {
  metadata {
    name      = "n8n"
    namespace = "default"
  }
  spec {
    selector = {
      app = "n8n"
    }
    port {
      port        = 5678
      target_port = 5678
    }
    type = "ClusterIP"
  }
}

# --- Kubernetes: Ingress for n8n ---
resource "kubernetes_ingress_v1" "n8n" {
  metadata {
    name      = "n8n-ingress"
    namespace = "default"
    annotations = {
      "traefik.ingress.kubernetes.io/router.entrypoints" = "websecure"
      "traefik.ingress.kubernetes.io/router.tls" = "true"
    }
  }
  spec {
    rule {
      host = "${var.subdomain}.${var.domain_name}"
      http {
        path {
          path      = "/"
          path_type = "Prefix"
          backend {
            service {
              name = kubernetes_service.n8n.metadata[0].name
              port {
                number = 5678
              }
            }
          }
        }
      }
    }
    tls {
      secret_name = "n8n-tls"
      hosts       = ["${var.subdomain}.${var.domain_name}"]
    }
  }
}
