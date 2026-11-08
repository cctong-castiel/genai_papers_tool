# EKS, ECR, and n8n Kubernetes Deployment Guide (Local Neo4j)

This guide covers building the `linux/amd64` Docker images for n8n, provisioning the AWS infrastructure (EKS cluster, ECR repositories, S3, Ollama, etc.) using Terraform, and deploying/managing the n8n Kubernetes services.

---

## Proof of deploying n8n EKS successfully

These are the screenshots to prove n8n EKS services are created successfully using n8n docker images stored in ECR

![1794128465180](images/EKS_N8N_DEPLOYMENT/eks_pods.png)
![1794128489478](images/EKS_N8N_DEPLOYMENT/eks_port_forward.png)
![1794128524809](images/EKS_N8N_DEPLOYMENT/eks_n8n_example.png)

---

## Part 1: Build Custom n8n Docker Images (`linux/amd64`)

Both [n8n-compose/Dockerfile](./n8n-compose/Dockerfile) and [n8n-compose/Dockerfile.runner](./n8n-compose/Dockerfile.runner) copy project files (`pyproject.toml`, `reqs/requirements.txt`, and `src/genai_papers_tool`), so all Docker build commands must be executed from the **repository root directory**.

### Option 1: Using `make` (Recommended)
The [Makefile](./Makefile) defaults to `DOCKER_PLATFORM ?= linux/amd64`:

```bash
# Build both n8n engine and n8n-runner images for linux/amd64
make build-n8n-images DOCKER_PLATFORM=linux/amd64

# Or build them individually:
make build-n8n DOCKER_PLATFORM=linux/amd64
make build-n8n-runner DOCKER_PLATFORM=linux/amd64
```

### Option 2: Using `docker build` Directly
```bash
# 1. Build the custom n8n engine image (linux/amd64)
docker build --platform linux/amd64 \
  -t genai-papers-n8n-eks-cluster-n8n:latest \
  -f n8n-compose/Dockerfile .

# 2. Build the custom n8n Python task runner image (linux/amd64)
docker build --platform linux/amd64 \
  -t genai-papers-n8n-eks-cluster-n8n-runner:latest \
  -f n8n-compose/Dockerfile.runner .
```

### Verify Image Architecture
```bash
docker image inspect genai-papers-n8n-eks-cluster-n8n:latest --format '{{.Os}}/{{.Architecture}}'
docker image inspect genai-papers-n8n-eks-cluster-n8n-runner:latest --format '{{.Os}}/{{.Architecture}}'
# Expected output: linux/amd64
```

---

## Part 2: Create EKS Cluster, ECR, and AWS Resources with Terraform

### 1. Review and Configure Variables for Local Neo4j
The dev environment configuration is in [terraform/environments/dev/](./terraform/environments/dev).

1. Check [terraform/environments/dev/terraform.tfvars](./terraform/environments/dev/terraform.tfvars) and [terraform/environments/dev/secrets.tfvars](./terraform/environments/dev/secrets.tfvars):
   ```hcl
   enable_neo4j_aura    = false # Set to false if you do not need the AWS Secrets Manager secret for AuraDB
   neo4j_graph_uri      = "neo4j://127.0.0.1:7687"
   neo4j_graph_username = "neo4j"
   neo4j_graph_password = "password"
   ```
   > **Note on Local Neo4j & EKS:** Because EKS runs in AWS, pods inside the cluster cannot reach `127.0.0.1:7687` on your local machine directly. If your n8n runner in EKS needs to query your local Neo4j instance, expose your local port `7687` via a tunnel (e.g., Tailscale, ngrok TCP tunnel, or Cloudflare Tunnel) and set `neo4j_graph_uri` to that reachable endpoint, or run Neo4j inside the cluster.

2. Ensure required variables (`bucket_name`, `github_repo`, Langfuse keys, and ECR image URIs) are set in [terraform/environments/dev/terraform.tfvars](./terraform/environments/dev/terraform.tfvars) or [terraform/environments/dev/secrets.tfvars](./terraform/environments/dev/secrets.tfvars).

### 2. Initialize and Validate Terraform
```bash
cd terraform/environments/dev
terraform init
terraform validate
```

### 3. Create ECR Repositories First & Push Images
The [terraform/modules/n8n_ecr/](./terraform/modules/n8n_ecr) module defines the two ECR repositories in [terraform/modules/n8n_ecr/main.tf](./terraform/modules/n8n_ecr/main.tf):
* `genai-papers-n8n-eks-cluster-n8n`
* `genai-papers-n8n-eks-cluster-n8n-runner`

1. **Provision ECR independently** (either directly inside `terraform/modules/n8n_ecr` with zero dependency on EKS/Kubernetes, or via `-target=module.n8n_ecr` in `terraform/environments/dev`):
   ```bash
   # Option A: Standalone directly from the n8n_ecr module
   cd terraform/modules/n8n_ecr
   terraform init
   terraform apply

   # Option B: From terraform/environments/dev targeting module.n8n_ecr
   cd terraform/environments/dev
   terraform apply -var-file="secrets.tfvars" -target=module.n8n_ecr
   ```

2. **Push the `linux/amd64` images to AWS ECR** from the project root:
   ```bash
   cd ../../..
   make push-n8n-images AWS_REGION=ap-south-1
   ```

### 4. Provision the Full Infrastructure (VPC, EKS, Node Group, S3, Ollama)
Return to [terraform/environments/dev/](./terraform/environments/dev), generate the execution plan, and apply:

```bash
cd terraform/environments/dev

# Review planned changes
terraform plan -var-file="secrets.tfvars" -out=tfplan

# Apply changes
terraform apply "tfplan"
```

View the resulting outputs (EKS cluster endpoint, ECR repository URLs, n8n URL, S3 bucket, etc.):
```bash
terraform output
```

---

## Part 3: Run Kubernetes (`kubectl`) Commands to Create & Manage n8n Services

### 1. Configure `kubectl` for the EKS Cluster
Update your local `~/.kube/config` to authenticate with the EKS cluster:

```bash
aws eks update-kubeconfig \
  --region ap-south-1 \
  --name genai-papers-n8n-eks-cluster
```

Verify cluster node readiness:
```bash
kubectl get nodes
```

---

### 2. Deploy or Manage n8n Kubernetes Services

You have two options depending on whether you want to apply the standalone manifests in [k8s/](./k8s) or use the Kubernetes resources provisioned by Terraform in [terraform/modules/n8n_k8s/n8n_workloads.tf](./terraform/modules/n8n_k8s/n8n_workloads.tf).

#### Option A: Deploy Standalone Manifests in `k8s/` via `kubectl`
The [k8s/](./k8s) directory contains Kubernetes manifests targeting the `default` namespace and exposing n8n via a `LoadBalancer` Service:
* [k8s/n8n-configmap.yaml](./k8s/n8n-configmap.yaml) — `n8n-runner-config` ConfigMap (`n8n-task-runners.json`)
* [k8s/n8n-pvc.yaml](./k8s/n8n-pvc.yaml) — `n8n-pvc` PersistentVolumeClaim (`10Gi`)
* [k8s/n8n-deployment.yaml](./k8s/n8n-deployment.yaml) — Main `n8n` engine Deployment
* [k8s/n8n-svc.yaml](./k8s/n8n-svc.yaml) — `n8n-service` (`LoadBalancer` exposing port `80 -> 5678` and broker port `5679`)
* [k8s/n8n-runner-deployment.yaml](./k8s/n8n-runner-deployment.yaml) — `n8n-runner` Deployment
* [k8s/n8n-eks.yaml](./k8s/n8n-eks.yaml) — Combined manifest containing all 5 resources above

**Steps:**
1. Update `<AWS_ACCOUNT_ID>` and `<AWS_REGION>` in [k8s/n8n-runner-deployment.yaml](./k8s/n8n-runner-deployment.yaml) (or [k8s/n8n-eks.yaml](./k8s/n8n-eks.yaml)) with your ECR image URI (e.g. `527222288362.dkr.ecr.ap-south-1.amazonaws.com/genai-papers-n8n-eks-cluster-n8n-runner:latest`) and add any required environment variables (`GRAPH_URI`, `GRAPH_USERNAME`, `GRAPH_PASSWORD`, `OPENAI_API_KEY`).
2. Apply the manifests from the project root:
   ```bash
   # Apply all resources at once using the combined manifest:
   kubectl apply -f k8s/n8n-eks.yaml
   ```
   *Or apply each manifest individually in order:*
   ```bash
   kubectl apply -f k8s/n8n-configmap.yaml
   kubectl apply -f k8s/n8n-pvc.yaml
   kubectl apply -f k8s/n8n-deployment.yaml
   kubectl apply -f k8s/n8n-svc.yaml
   kubectl apply -f k8s/n8n-runner-deployment.yaml
   ```
3. Verify the deployments and retrieve the external LoadBalancer address:
   ```bash
   kubectl get pods,svc,pvc -n default
   ```
   Once `service/n8n-service` has an `EXTERNAL-IP` assigned, open `http://<EXTERNAL-IP>` in your browser.

---

#### Option B: Manage Workloads Created Automatically by Terraform (Namespace `n8n`)
When you run `terraform apply` on the `n8n_k8s` module, [terraform/modules/n8n_k8s/n8n_workloads.tf](./terraform/modules/n8n_k8s/n8n_workloads.tf) automatically creates the `n8n` namespace, ConfigMaps (`n8n-config`, `n8n-task-runners`), Secret (`n8n-secrets`), Deployments (`n8n`, `n8n-runner`), ClusterIP Service (`n8n`), and NGINX Ingress (`n8n-ingress`).

Use these `kubectl` commands to inspect and access them:

```bash
# 1. Inspect all resources in the 'n8n' namespace
kubectl get all,cm,secret,ingress -n n8n

# 2. Get the external LoadBalancer hostname/IP for the NGINX Ingress controller
kubectl get svc -n ingress-nginx

# 3. Stream logs from the n8n engine and Python runner pods
kubectl logs -n n8n deployment/n8n -f
kubectl logs -n n8n deployment/n8n-runner -f

# 4. Restart deployments after pushing new images to ECR
kubectl rollout restart deployment/n8n deployment/n8n-runner -n n8n

# 5. Port-forward locally to access the n8n web UI at http://localhost:5678
kubectl port-forward -n n8n svc/n8n 5678:5678
```
