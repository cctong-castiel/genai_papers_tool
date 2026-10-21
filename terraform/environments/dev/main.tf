module "s3_storage" {
  source      = "../../modules/s3_storage"
  bucket_name = var.bucket_name
  github_repo = var.github_repo
}

module "n8n_k8s" {
  source = "../../modules/n8n_k8s"

  aws_region = var.aws_region
}

module "neo4j_aura" {
  count  = var.enable_neo4j_aura ? 1 : 0
  source = "../../modules/neo4j_aura"

  aws_region     = var.aws_region
  secret_name    = var.neo4j_secret_name
  graph_uri      = var.neo4j_graph_uri
  graph_username = var.neo4j_graph_username
  graph_password = var.neo4j_graph_password
}

module "ollama" {
  count  = var.enable_ollama ? 1 : 0
  source = "../../modules/ollama"

  aws_region          = var.aws_region
  name                = var.ollama_name
  instance_type       = var.ollama_instance_type
  model_name          = var.ollama_model_name
  root_volume_size    = var.ollama_root_volume_size
  allowed_cidr_blocks = var.ollama_allowed_cidr_blocks
  key_name            = var.ollama_key_name
  ssh_cidr_blocks     = var.ollama_ssh_cidr_blocks
}