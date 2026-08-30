# Ollama on AWS

This stack deploys Ollama on a low-cost CPU EC2 instance in the account's default VPC. It installs Ollama, configures the API to listen on port `11434`, and pulls the configured lightweight model.

## Usage

Set `allowed_cidr_blocks` to the private CIDR of the application that will call Ollama. Do not use `0.0.0.0/0` for a production endpoint.

```bash
cd terraform/environments/dev
terraform init
terraform apply \
  -var='enable_ollama=true' \
  -var='ollama_allowed_cidr_blocks=["10.0.0.0/16"]'
```

The `ollama_endpoint` output is compatible with the application's `OLLAMA_BASE_URL` setting. The default `llama3.2:1b` model can be changed with `-var='ollama_model_name=...'`.

The default `t3.medium` instance is inexpensive but provides CPU-only inference, so responses will be slower than with a GPU instance. EC2 and EBS pricing varies by region.

Destroy the stack when it is no longer needed:

```bash
terraform destroy
```