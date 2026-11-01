locals {
  n8n_host = var.subdomain != null && var.subdomain != "" ? (
    var.domain_name != null && var.domain_name != "" ? "${var.subdomain}.${var.domain_name}" : var.subdomain
  ) : (
    var.domain_name != null && var.domain_name != "" ? var.domain_name : "n8n.local"
  )
  webhook_url = "${var.n8n_protocol}://${local.n8n_host}/"
}

# ------------------------------------------------------------------------------
# Random Secrets for n8n encryption & runner auth (if not provided)
# ------------------------------------------------------------------------------

resource "random_password" "n8n_encryption_key" {
  length  = 32
  special = false
}

# ------------------------------------------------------------------------------
# Kubernetes Namespace
# ------------------------------------------------------------------------------

resource "kubernetes_namespace_v1" "n8n" {
  metadata {
    name = var.namespace
    labels = {
      name = var.namespace
    }
  }

  depends_on = [
    aws_eks_node_group.main,
    helm_release.nginx_ingress,
    helm_release.metrics_server,
  ]
}

# ------------------------------------------------------------------------------
# ConfigMaps
# ------------------------------------------------------------------------------

resource "kubernetes_config_map_v1" "n8n_task_runners" {
  metadata {
    name      = "n8n-task-runners"
    namespace = kubernetes_namespace_v1.n8n.metadata[0].name
  }

  data = {
    "n8n-task-runners.json" = file(
      var.task_runners_json_path != "" ? var.task_runners_json_path : "${path.module}/../../../n8n-compose/n8n-task-runners.json"
    )
  }

  depends_on = [aws_eks_node_group.main]
}

resource "kubernetes_config_map_v1" "n8n_config" {
  metadata {
    name      = "n8n-config"
    namespace = kubernetes_namespace_v1.n8n.metadata[0].name
  }

  data = {
    # --- n8n Engine Network & Runtime Configuration ---
    N8N_HOST                              = local.n8n_host
    N8N_PORT                              = "5678"
    N8N_PROTOCOL                          = var.n8n_protocol
    NODE_ENV                              = "production"
    WEBHOOK_URL                           = local.webhook_url
    GENERIC_TIMEZONE                      = var.n8n_timezone
    TZ                                    = var.n8n_timezone
    N8N_ENFORCE_SETTINGS_FILE_PERMISSIONS = "true"
    N8N_RESTRICT_FILE_ACCESS_TO           = "/files"

    # --- Task Runner Broker Configuration (on n8n engine) ---
    N8N_RUNNERS_ENABLED               = var.n8n_runners_enabled ? "true" : "false"
    N8N_RUNNERS_MODE                  = "external"
    N8N_RUNNERS_BROKER_LISTEN_ADDRESS = "0.0.0.0"
    N8N_RUNNERS_TASK_TIMEOUT          = tostring(var.n8n_runners_task_timeout)

    # --- Task Runner Client Configuration (on n8n runner) ---
    PYTHONPATH                  = "/opt/runners/task-runner-python"
    N8N_RUNNERS_TASK_BROKER_URI = "http://n8n:5679"
    N8N_RUNNERS_EXTERNAL_ALLOW  = "*"
    N8N_RUNNERS_STDLIB_ALLOW    = "*"

    # --- App Data & Integration Settings ---
    TABLE_NAME          = var.table_name != null ? var.table_name : ""
    GRAPH_URI           = var.graph_uri != null ? var.graph_uri : ""
    GRAPH_USERNAME      = var.graph_username != null ? var.graph_username : ""
    LANGFUSE_HOST       = var.langfuse_host != null ? var.langfuse_host : ""
    LANGFUSE_PUBLIC_KEY = var.langfuse_public_key != null ? var.langfuse_public_key : ""
  }

  depends_on = [aws_eks_node_group.main]
}

# ------------------------------------------------------------------------------
# Kubernetes Secrets
# ------------------------------------------------------------------------------

resource "kubernetes_secret_v1" "n8n_secrets" {
  metadata {
    name      = "n8n-secrets"
    namespace = kubernetes_namespace_v1.n8n.metadata[0].name
  }

  data = {
    N8N_ENCRYPTION_KEY     = coalesce(var.n8n_encryption_key, random_password.n8n_encryption_key.result)
    N8N_RUNNERS_AUTH_TOKEN = coalesce(var.n8n_runners_auth_token, "aB9xL2pQ5rV8mZ1kN4cT7jY3wF6hD0gE")
    OPENAI_API_KEY         = var.openai_api_key != null ? var.openai_api_key : ""
    GRAPH_PASSWORD         = var.graph_password != null ? var.graph_password : ""
    LANGFUSE_SECRET_KEY    = var.langfuse_secret_key != null ? var.langfuse_secret_key : ""
  }

  depends_on = [aws_eks_node_group.main]
}

# ------------------------------------------------------------------------------
# Persistent Volume Claim (Optional)
# ------------------------------------------------------------------------------

resource "kubernetes_persistent_volume_claim_v1" "n8n_pvc" {
  count = var.enable_persistence ? 1 : 0

  metadata {
    name      = "n8n-data"
    namespace = kubernetes_namespace_v1.n8n.metadata[0].name
  }

  spec {
    access_modes = ["ReadWriteOnce"]
    resources {
      requests = {
        storage = var.storage_size
      }
    }
  }

  depends_on = [aws_eks_node_group.main]
}

# ------------------------------------------------------------------------------
# n8n Engine Deployment
# ------------------------------------------------------------------------------

resource "kubernetes_deployment_v1" "n8n" {
  metadata {
    name      = "n8n"
    namespace = kubernetes_namespace_v1.n8n.metadata[0].name
    labels = {
      app       = "n8n"
      component = "engine"
    }
  }

  spec {
    replicas = var.n8n_replicas

    selector {
      match_labels = {
        app       = "n8n"
        component = "engine"
      }
    }

    template {
      metadata {
        labels = {
          app       = "n8n"
          component = "engine"
        }
      }

      spec {
        container {
          name  = "n8n"
          image = var.n8n_image

          port {
            name           = "http"
            container_port = 5678
          }

          port {
            name           = "broker"
            container_port = 5679
          }

          env_from {
            config_map_ref {
              name = kubernetes_config_map_v1.n8n_config.metadata[0].name
            }
          }

          env_from {
            secret_ref {
              name = kubernetes_secret_v1.n8n_secrets.metadata[0].name
            }
          }

          volume_mount {
            name       = "n8n-data"
            mount_path = "/home/node/.n8n"
          }

          volume_mount {
            name       = "n8n-files"
            mount_path = "/files"
          }

          readiness_probe {
            http_get {
              path = "/healthz"
              port = 5678
            }
            initial_delay_seconds = 30
            period_seconds        = 10
          }

          liveness_probe {
            http_get {
              path = "/healthz"
              port = 5678
            }
            initial_delay_seconds = 60
            period_seconds        = 15
          }

          resources {
            requests = {
              cpu    = "250m"
              memory = "512Mi"
            }
            limits = {
              cpu    = "1000m"
              memory = "1024Mi"
            }
          }
        }

        dynamic "volume" {
          for_each = var.enable_persistence ? [1] : []
          content {
            name = "n8n-data"
            persistent_volume_claim {
              claim_name = kubernetes_persistent_volume_claim_v1.n8n_pvc[0].metadata[0].name
            }
          }
        }

        dynamic "volume" {
          for_each = var.enable_persistence ? [] : [1]
          content {
            name = "n8n-data"
            empty_dir {}
          }
        }

        volume {
          name = "n8n-files"
          empty_dir {}
        }
      }
    }
  }

  depends_on = [
    aws_eks_node_group.main,
    helm_release.nginx_ingress
  ]
}

# ------------------------------------------------------------------------------
# n8n Task Runner Deployment
# ------------------------------------------------------------------------------

resource "kubernetes_deployment_v1" "n8n_runner" {
  metadata {
    name      = "n8n-runner"
    namespace = kubernetes_namespace_v1.n8n.metadata[0].name
    labels = {
      app       = "n8n"
      component = "runner"
    }
  }

  spec {
    replicas = var.n8n_runner_replicas

    selector {
      match_labels = {
        app       = "n8n"
        component = "runner"
      }
    }

    template {
      metadata {
        labels = {
          app       = "n8n"
          component = "runner"
        }
      }

      spec {
        container {
          name  = "n8n-runner"
          image = var.n8n_runner_image

          env_from {
            config_map_ref {
              name = kubernetes_config_map_v1.n8n_config.metadata[0].name
            }
          }

          env_from {
            secret_ref {
              name = kubernetes_secret_v1.n8n_secrets.metadata[0].name
            }
          }

          volume_mount {
            name       = "task-runners-config"
            mount_path = "/etc/n8n-task-runners.json"
            sub_path   = "n8n-task-runners.json"
          }

          resources {
            requests = {
              cpu    = "250m"
              memory = "512Mi"
            }
            limits = {
              cpu    = "1000m"
              memory = "1024Mi"
            }
          }
        }

        volume {
          name = "task-runners-config"
          config_map {
            name = kubernetes_config_map_v1.n8n_task_runners.metadata[0].name
          }
        }
      }
    }
  }

  depends_on = [
    aws_eks_node_group.main,
    kubernetes_deployment_v1.n8n
  ]
}

# ------------------------------------------------------------------------------
# Service for n8n (HTTP & Broker)
# ------------------------------------------------------------------------------

resource "kubernetes_service_v1" "n8n" {
  metadata {
    name      = "n8n"
    namespace = kubernetes_namespace_v1.n8n.metadata[0].name
    labels = {
      app = "n8n"
    }
  }

  spec {
    selector = {
      app       = "n8n"
      component = "engine"
    }

    port {
      name        = "http"
      port        = 5678
      target_port = 5678
    }

    port {
      name        = "broker"
      port        = 5679
      target_port = 5679
    }

    type = "ClusterIP"
  }

  depends_on = [aws_eks_node_group.main]
}

# ------------------------------------------------------------------------------
# Ingress for n8n (NGINX Controller)
# ------------------------------------------------------------------------------

resource "kubernetes_ingress_v1" "n8n" {
  metadata {
    name      = "n8n-ingress"
    namespace = kubernetes_namespace_v1.n8n.metadata[0].name
    annotations = {
      "nginx.ingress.kubernetes.io/proxy-body-size"    = "50m"
      "nginx.ingress.kubernetes.io/proxy-read-timeout" = "900"
      "nginx.ingress.kubernetes.io/proxy-send-timeout" = "900"
      "nginx.ingress.kubernetes.io/ssl-redirect"       = var.n8n_protocol == "https" ? "true" : "false"
    }
  }

  spec {
    ingress_class_name = "nginx"

    rule {
      host = local.n8n_host

      http {
        path {
          path      = "/"
          path_type = "Prefix"

          backend {
            service {
              name = kubernetes_service_v1.n8n.metadata[0].name
              port {
                number = 5678
              }
            }
          }
        }
      }
    }

    dynamic "tls" {
      for_each = var.enable_tls ? [1] : []
      content {
        hosts       = [local.n8n_host]
        secret_name = var.tls_secret_name != "" ? var.tls_secret_name : "n8n-tls"
      }
    }
  }

  depends_on = [
    aws_eks_node_group.main,
    helm_release.nginx_ingress
  ]
}
