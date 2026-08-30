# AWS Infrastructure Setup with Terraform

Follow these step-by-step instructions to provision the AWS S3 storage bucket and OIDC IAM role required for the `cd.yaml` pipeline. The dev environment also contains opt-in modules for n8n, Ollama, and the AWS-side AuraDB secret.

---

### Terraform Preparation

Since the Terraform configuration is now updated to handle the connectivity between n8n, Ollama, Neo4j Aura, and Langfuse, here are your next steps:

1. **Review and Apply Terraform Changes**:
    * Run `terraform plan` to inspect the infrastructure changes, especially the new security group rules and module outputs.
    * Run `template apply` to provision the updated resources in AWS.
2. **Configure GitHub Actions (for S3 Uploads)**:
    * Ensure your GitHub repository (as specified in `var.github_repo`) is configured to use the new OIDC-based authentication.
    * Update your GitHub Actions workflow files to use the `aws-actions/configure-aws-credentials` action with the OIDC provider to allow uploading Python wheels to the S3 bucket.
3. **Verify Credentials**:
    * Ensure that all necessary secrets (Langfuse keys, Neo4j credentials, etc.) are correctly provided to Terraform via `terraform.tfvars` or your CI/CD environment variables.
4. **Post-Deployment Verification**:
    * Once the deployment is complete, verify that the n8n instance can successfully communicate with the Ollama endpoint and the Neo4j Aura database.

---

### Step 1: Initialize Working Directory

Navigate to your environment directory containing your root Terraform configuration and initialize the working directory. This downloads the required provider plugins (such as `hashicorp/aws`).

```bash
cd terraform/environments/dev
terraform init
```

### Step 2: Validate Configuration Syntax

Run the validation command to verify that your .tf files are syntactically correct and internally consistent.

```bash
terraform validate
```

### Step 3: Review the Execution Plan

Generate and inspect an execution plan to see what infrastructure changes Terraform will perform before modifying any real-world AWS resources.

```bash
terraform plan
```

### Step 4: Deploy All Resources Together

The dev root manages S3, n8n, the AWS-side AuraDB secret, and Ollama in one Terraform state. S3 is always enabled; the other modules are opt-in. Set the Aura password through `TF_VAR_neo4j_graph_password` and provide the Aura URI created in the Neo4j console.

```bash
export TF_VAR_neo4j_graph_password='YOUR_AURA_PASSWORD'
terraform apply \
	-var='enable_n8n=true' \
	-var='n8n_availability_zone=ap-south-1a' \
	-var='enable_neo4j_aura=true' \
	-var='neo4j_graph_uri=neo4j+s://YOUR-INSTANCE.databases.neo4j.io' \
	-var='enable_ollama=true' \
	-var='ollama_allowed_cidr_blocks=["YOUR_APPLICATION_CIDR"]'
```

The n8n and Ollama resources incur AWS charges. AuraDB Free itself remains free; this Terraform configuration only creates its AWS Secrets Manager secret.

For automated CI/CD, use `terraform apply -auto-approve` only after reviewing the plan.

### Step 5: Deploy Resources Independently

All commands run from `terraform/environments/dev` and update the same Terraform state. Keep the other `enable_*` values set to `false` in `terraform.tfvars`.

#### S3 storage and GitHub OIDC

```bash
terraform apply
```

#### n8n

Create the DNS record after the first apply using the `n8n_url`/instance outputs as described in the n8n module README. The current dev region is `ap-south-1`, so use an availability zone from that region.

```bash
terraform apply \
	-var='enable_n8n=true' \
	-var='n8n_availability_zone=ap-south-1a' \
	-var='n8n_domain_name=n8n.example.com'
```

#### Neo4j AuraDB connection secret

Create the AuraDB Free database in the Neo4j console first, then run:

```bash
export TF_VAR_neo4j_graph_password='YOUR_AURA_PASSWORD'
terraform apply \
	-var='enable_neo4j_aura=true' \
	-var='neo4j_graph_uri=neo4j+s://YOUR-INSTANCE.databases.neo4j.io'
```

#### Ollama

Use a private CIDR for the application that calls Ollama. Do not expose port `11434` to the whole internet.

```bash
terraform apply \
	-var='enable_ollama=true' \
	-var='ollama_allowed_cidr_blocks=["10.0.0.0/16"]'
```

### Step 6: Extract Outputs for GitHub Secrets

View the generated stack outputs and copy them directly into your GitHub repository's Actions Secrets.

```bash
terraform output
```
Copy the outputs into GitHub Repository Settings -> Secrets and variables -> Actions:

aws_s3_bucket_name -> Save as AWS_S3_BUCKET_NAME
aws_iam_role_arn -> Save as AWS_ROLE_ARN

The n8n, Ollama, and AuraDB modules are disabled by default. Enable only the service you need with the commands above.

### Step 7: Clean Up Resources (Optional)

If you need to tear down the provisioned AWS infrastructure in the future, execute the destroy command.

```bash
terraform destroy
```