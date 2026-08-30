# AWS Infrastructure Setup with Terraform

Follow these step-by-step instructions to provision the AWS S3 storage bucket and OIDC IAM role required for the `cd.yaml` pipeline.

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

### Step 4: Apply the Infrastructure Changes

Execute the plan to provision the S3 bucket, IAM role, and OIDC policies. Type yes when prompted to confirm execution.

```bash
terraform apply
```
Note: Pass -auto-approve if running inside automated CI/CD pipelines: terraform apply -auto-approve

### Step 5: Extract Outputs for GitHub Secrets

View the generated stack outputs and copy them directly into your GitHub repository's Actions Secrets.

```bash
terraform output
```
Copy the outputs into GitHub Repository Settings -> Secrets and variables -> Actions:

aws_s3_bucket_name -> Save as AWS_S3_BUCKET_NAME
aws_iam_role_arn -> Save as AWS_ROLE_ARN

### Step 6: Clean Up Resources (Optional)

If you need to tear down the provisioned AWS infrastructure in the future, execute the destroy command.

```bash
terraform destroy
```