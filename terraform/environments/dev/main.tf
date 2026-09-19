module "s3_storage" {
  source      = "../../modules/s3_storage"
  bucket_name = var.bucket_name
  github_repo = var.github_repo
}

module "n8n" {
  count  = var.enable_n8n ? 1 : 0
  source = "../../modules/n8n"

  aws_region        = var.aws_region
  availability_zone = var.n8n_availability_zone
  name              = var.n8n_name
  bundle_id         = var.n8n_bundle_id
  domain_name       = var.n8n_domain_name
  timezone          = var.n8n_timezone
  ollama_base_url   = var.enable_ollama ? "http://${module.ollama[0].instance_public_ip}:11434/v1" : ""
  graph_uri         = var.enable_neo4j_aura ? module.neo4j_aura[0].graph_uri : ""
  graph_username    = var.enable_neo4j_aura ? module.neo4j_aura[0].graph_username : ""
  graph_password    = var.enable_neo4j_aura ? module.neo4j_aura[0].graph_password : ""
  table_name        = var.table_name
  langfuse_public_key  = var.langfuse_public_key
  langfuse_secret_key  = var.langfuse_secret_key
  langfuse_host        = var.langfuse_host
  route53_zone_id      = var.n8n_route53_zone_id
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
  allowed_cidr_blocks = concat(var.ollama_allowed_cidr_blocks, [module.n8n[0].static_ip == "" ? "" : "${module.n8n[0].static_ip}/32"])
  key_name            = var.ollama_key_name
  ssh_cidr_blocks     = var.ollama_ssh_cidr_blocks
}