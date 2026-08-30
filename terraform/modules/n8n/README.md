# Low-cost n8n on AWS

This stack deploys a single n8n instance on AWS Lightsail using the `small_3_0` plan. It runs n8n with SQLite and Caddy in Docker Compose, stores n8n data in a persistent Docker volume, and obtains HTTPS certificates automatically.

## Before applying

Create a DNS `A` record for the chosen hostname. The record must point to the static IP output after the first apply. Because certificate issuance requires the hostname to resolve, run `terraform apply` again after creating the DNS record if the first boot happened before DNS was ready.

```bash
cd terraform/environments/dev
terraform init
terraform apply -var='enable_n8n=true' -var='n8n_domain_name=n8n.example.com'
terraform output
```

Open the `n8n_url` output and complete n8n's first-user setup. The `small_3_0` plan is the lowest default selected here that gives n8n a practical 2 GiB of RAM. Change `n8n_bundle_id` to `micro_3_0` to reduce cost, but expect less headroom and slower operation.

This intentionally omits the repository's Postgres, Redis, and Python runner services to keep the deployment inexpensive. It is suitable for a small personal or development instance, not a highly available production installation.

Destroy the stack when it is no longer needed:

```bash
terraform destroy
```