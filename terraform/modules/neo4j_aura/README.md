# Neo4j AuraDB Free integration

AuraDB Free is created from the Neo4j Aura console. Neo4j does not currently expose a supported Terraform resource for provisioning the Free database tier, so Terraform cannot honestly create or destroy the database itself.

Terraform can still manage the AWS-side secret used by n8n and the application after the Free database exists.

## 1. Create the free database

1. Sign in to the [Neo4j Aura console](https://console.neo4j.io/).
2. Create an **AuraDB Free** database.
3. Save the generated password and copy the database's secure Bolt URI.

The Free tier is intended for learning, prototypes, and small projects. It may auto-pause and has limits on graph size and production features.

## 2. Store the connection securely in AWS

Copy the example variables file to a local, ignored file and replace the placeholders. Never commit the password.

```bash
cd terraform/environments/dev
cp neo4j_aura_free.auto.tfvars.example neo4j_aura_free.auto.tfvars
# Edit free.auto.tfvars with the Aura URI and password
terraform init
terraform apply -var='enable_neo4j_aura=true'
```

Terraform creates an AWS Secrets Manager secret containing `GRAPH_URI`, `GRAPH_USERNAME`, and `GRAPH_PASSWORD`. Give the n8n/worker IAM role permission to read that secret, then inject those values as environment variables. The URI is also compatible with the application's `GRAPH_URI` setting.

## Cost behavior

AuraDB Free costs `$0`. Deleting or destroying this Terraform folder's resources removes only the AWS Secrets Manager secret; it does not delete the Aura database. Delete or pause the Aura database separately in the Aura console.

The AWS secret has a small Secrets Manager storage charge. For the absolute lowest cost, keep the credentials in the target runtime's secret facility instead of creating this AWS secret.