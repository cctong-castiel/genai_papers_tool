# Terraform AWS Hello World

This example shows how to provision AWS resources from pktang using Terraform in the correct sequence, and how to remove them cleanly.

## What this example provisions

- `aws_instance.example`: an EC2 instance (`t3.micro`) using an Amazon Linux AMI
- `aws_s3_bucket.terraform_state`: an S3 bucket named `devops-directive-tf-state-983493`
- `aws_s3_bucket_versioning.terraform_state_versioning`: versioning enabled on the bucket
- `aws_dynamodb_table.terraform_locks`: a DynamoDB table named `terraform-state-locking`

> Note: This example file does not configure a remote backend block. Terraform state is stored locally unless you add a backend configuration.

## Prerequisites

1. AWS CLI credentials configured in your environment, or environment variables:
   - `AWS_ACCESS_KEY_ID`
   - `AWS_SECRET_ACCESS_KEY`
   - `AWS_DEFAULT_REGION` (optional, but `us-east-1` is used here)
2. Terraform installed
3. Network access to AWS from your machine

## Provisioning sequence

1. Open a terminal in `tests/iaas/terraform_helloworld`
2. Initialize the working directory:
   ```bash
   terraform init
   ```
3. Review the planned changes:
   ```bash
   terraform plan
   ```
4. Apply the configuration to create resources:
   ```bash
   terraform apply
   ```
   Confirm the prompt with `yes` when Terraform asks.

## Validating the deployment

After apply completes, Terraform will show the created resources and their IDs.

If you want to inspect resources manually, use the AWS Console or AWS CLI for:

- `aws ec2 describe-instances`
- `aws s3api list-buckets`
- `aws dynamodb describe-table --table-name terraform-state-locking`

## Deleting AWS resources

To delete everything created by this Terraform configuration, run:

```bash
terraform destroy
```

Confirm with `yes` when prompted.

This command removes the EC2 instance, S3 bucket, S3 versioning configuration resource, and DynamoDB table.

## Notes

- If the S3 bucket contains objects created outside Terraform, `terraform destroy` may fail until the bucket is empty.
- Because the bucket is used only as a sample resource here, you can delete it with the destroy command as long as no extra objects are present.
- If you later add a backend block, re-run `terraform init` to configure remote state.
