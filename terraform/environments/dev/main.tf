module "s3_storage" {
  source      = "../../modules/s3_storage"
  bucket_name = var.bucket_name
  github_repo = var.github_repo
}

module "n8n_k8s" {
  source = "../../modules/n8n_k8s"

  aws_region               = var.aws_region
  cluster_name             = var.cluster_name
  vpc_id                   = module.vpc.vpc_id
  subnet_ids               = module.vpc.private_subnets
  eks_cluster_endpoint     = module.eks.cluster_endpoint
  eks_cluster_ca_certificate = module.eks.cluster_certificate_authority_data
  
  domain_name              = var.n8n_domain_name
  subdomain                = var.n8n_subdomain
  n8n_timezone             = var.n8n_timezone
  openai_api_key           = var.openai_api_key
  table_name               = var.table_name
  graph_uri                = var.graph_uri
  graph_username           = var.graph_username
  graph_password           = var.graph_password
  langfuse_public_key      = var.langfuse_public_key
  langfuse_secret_key      = var.langfuse_secret_key
  langfuse_host            = var.langfuse_host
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