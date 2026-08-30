module "s3_storage" {
  source      = "../../modules/s3_storage"
  bucket_name = var.bucket_name
  github_repo = var.github_repo
}