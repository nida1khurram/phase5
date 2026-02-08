# Cloud Kubernetes Deployment Guide

This document describes how to deploy the application to cloud Kubernetes services (DigitalOcean Kubernetes Service - DOKS, Google Kubernetes Engine - GKE, or Azure Kubernetes Service - AKS) with full Dapr capabilities.

## Prerequisites

Before deploying to cloud Kubernetes, ensure you have the following tools installed:

- [kubectl](https://kubernetes.io/docs/tasks/tools/)
- [Dapr CLI](https://docs.dapr.io/getting-started/install-dapr-cli/)
- Cloud provider CLI tools:
  - For DigitalOcean: [doctl](https://docs.digitalocean.com/reference/doctl/how-to/install/)
  - For Google Cloud: [gcloud](https://cloud.google.com/sdk/docs/install)
  - For Azure: [az](https://docs.microsoft.com/en-us/cli/azure/install-azure-cli)

## Cloud Provider Setup

### DigitalOcean Kubernetes (DOKS)

1. Authenticate with DigitalOcean:
   ```bash
   doctl auth init
   ```

2. Create a Kubernetes cluster:
   ```bash
   doctl kubernetes cluster create your-cluster-name --region nyc1 --node-pool "name=default;size=s-2vcpu-4gb;count=3"
   ```

3. Configure kubectl to use the cluster:
   ```bash
   doctl kubernetes cluster kubeconfig save your-cluster-name
   ```

### Google Kubernetes Engine (GKE)

1. Authenticate with Google Cloud:
   ```bash
   gcloud auth login
   gcloud config set project YOUR_PROJECT_ID
   ```

2. Create a Kubernetes cluster:
   ```bash
   gcloud container clusters create-auto your-cluster-name \
       --region=us-central1 \
       --release-channel=regular
   ```

3. Configure kubectl to use the cluster:
   ```bash
   gcloud container clusters get-credentials your-cluster-name --region=us-central1
   ```

### Azure Kubernetes Service (AKS)

1. Authenticate with Azure:
   ```bash
   az login
   az account set --subscription YOUR_SUBSCRIPTION_ID
   ```

2. Create a resource group:
   ```bash
   az group create --name your-resource-group --location eastus
   ```

3. Create a Kubernetes cluster:
   ```bash
   az aks create \
       --resource-group your-resource-group \
       --name your-cluster-name \
       --node-count 3 \
       --enable-addons monitoring \
       --generate-ssh-keys
   ```

4. Configure kubectl to use the cluster:
   ```bash
   az aks get-credentials --resource-group your-resource-group --name your-cluster-name
   ```

## Dapr Installation

Install Dapr into your cloud Kubernetes cluster:

```bash
dapr init -k
```

Verify Dapr is running:

```bash
kubectl get pods -n dapr-system
```

## Preparing for Deployment

### 1. Container Registry Setup

Choose a container registry:

- DigitalOcean: `registry.digitalocean.com`
- Google Cloud: `gcr.io` or `Artifact Registry`
- Azure: `Azure Container Registry`

### 2. Build and Push Images

Build your Docker images and push them to your container registry:

```bash
# Build backend image
cd backend
docker build -t your-registry/taskflow-backend:v1.0.0 .
docker push your-registry/taskflow-backend:v1.0.0

# Build frontend image
cd ../frontend
docker build -t your-registry/taskflow-frontend:v1.0.0 .
docker push your-registry/taskflow-frontend:v1.0.0
```

### 3. Update Image References

Update the image references in your Kustomize configuration:

```bash
# In k8s/overlays/cloud/cloud-patch.yaml, update the image names:
# Change from taskflow-backend:latest to your-registry/taskflow-backend:v1.0.0
# Change from taskflow-frontend:latest to your-registry/taskflow-frontend:v1.0.0
```

## Deploying to Cloud

### 1. Set Environment Variables

Set the required environment variables for your cloud deployment:

```bash
export DATABASE_URL="postgresql://username:password@your-managed-db-host:5432/dbname"
export REDIS_URL="redis://your-managed-redis-host:6379"
export REDIS_PASSWORD="your-redis-password"
export OPENAI_API_KEY="your-openai-api-key"
export KAFKA_BROKERS="your-kafka-bootstrap-servers"
export KAFKA_USERNAME="your-kafka-username"
export KAFKA_PASSWORD="your-kafka-password"
```

### 2. Deploy Using Kustomize

Deploy the application to your cloud Kubernetes cluster:

```bash
cd k8s/overlays/cloud
kubectl apply -k .
```

### 3. Verify Deployment

Check if all resources are deployed correctly:

```bash
# Check deployments
kubectl get deployments

# Check pods
kubectl get pods

# Check services
kubectl get services

# Wait for deployments to be ready
kubectl wait --for=condition=ready pod -l app=todo-backend --timeout=300s
kubectl wait --for=condition=ready pod -l app=todo-frontend --timeout=300s
```

## Dapr Configuration in Cloud

The following Dapr components are configured for cloud deployment:

- **State Store**: Configured to use managed Redis or cloud-native state stores
- **Pub/Sub**: Configured to use cloud-managed message queues (like Google Cloud Pub/Sub, Azure Event Hubs, or AWS EventBridge)
- **Secret Store**: Configured to use cloud-native secret management (like Google Secret Manager, Azure Key Vault, or AWS Secrets Manager)
- **Configuration**: Dapr configuration for production-grade tracing and metrics

## Cloud-Specific Dapr Components

You may need to customize the Dapr components for your specific cloud provider:

### For Google Cloud
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: cloud-statestore
spec:
  type: state.gcp.firestore
  version: v1
  metadata:
  - name: type
    value: service_account
  - name: project_id
    value: "your-gcp-project-id"
  # ... other GCP-specific metadata
```

### For Azure
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: cloud-statestore
spec:
  type: state.azure.cosmosdb
  version: v1
  metadata:
  - name: url
    value: "https://your-account.documents.azure.com:443/"
  - name: masterKey
    secretKeyRef:
      name: cosmos-secret
      key: master-key
  # ... other Azure-specific metadata
```

### For AWS
```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: cloud-statestore
spec:
  type: state.aws.dynamodb
  version: v1
  metadata:
  - name: region
    value: "us-east-1"
  - name: tableName
    value: "your-table-name"
  # ... other AWS-specific metadata
```

## Accessing the Application

Once deployed, access your application using the external IP of the frontend service:

```bash
kubectl get service todo-frontend-service
```

The external IP will be listed under the `EXTERNAL-IP` column.

## Monitoring and Management

### Dapr Dashboard

Access the Dapr dashboard for monitoring:

```bash
dapr dashboard -k
```

### Logs and Metrics

View application logs:

```bash
kubectl logs -l app=todo-backend
kubectl logs -l app=todo-frontend
```

View Dapr sidecar logs:

```bash
kubectl logs -l app=todo-backend -c daprd
kubectl logs -l app=todo-frontend -c daprd
```

## Scaling

Scale your deployments as needed:

```bash
kubectl scale deployment todo-backend --replicas=5
kubectl scale deployment todo-frontend --replicas=3
```

## Cleanup

To remove the deployment from your cloud cluster:

```bash
kubectl delete -k k8s/overlays/cloud
```

## Troubleshooting

### Common Issues

1. **ImagePullBackOff**: Verify that your container images exist in the registry and image pull secrets are configured
2. **CrashLoopBackOff**: Check application logs for configuration errors
3. **Dapr sidecar not starting**: Verify Dapr is installed in the cluster and check Dapr logs

### Useful Commands

```bash
# Describe pods for detailed information
kubectl describe pod -l app=todo-backend

# Check Dapr sidecar injection
kubectl get pods
# You should see 2 containers in each pod (app + daprd)

# Port forward for testing
kubectl port-forward svc/todo-frontend-service 8080:80
```