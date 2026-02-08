# Minikube Deployment for Phase V

This document describes how to deploy the application to Minikube with full Dapr capabilities.

## Prerequisites

Before deploying to Minikube, ensure you have the following tools installed:

- [Minikube](https://minikube.sigs.k8s.io/docs/start/)
- [kubectl](https://kubernetes.io/docs/tasks/tools/)
- [Dapr CLI](https://docs.dapr.io/getting-started/install-dapr-cli/)
- [Docker](https://www.docker.com/products/docker-desktop/)

## Deployment Steps

### 1. Start Minikube

```bash
minikube start --memory=4g --cpus=2
```

### 2. Install Dapr in Minikube

```bash
dapr init -k
```

### 3. Set Docker environment to Minikube

```bash
# Linux/Mac
eval $(minikube docker-env)

# Windows (PowerShell)
minikube docker-env | Invoke-Expression
```

### 4. Build Docker Images

```bash
# From the backend directory
cd backend
docker build -t taskflow-backend:latest .

# From the frontend directory
cd ../frontend
docker build -t taskflow-frontend:latest .
```

### 5. Deploy to Minikube

```bash
cd k8s/overlays/local
kubectl apply -k .
```

### 6. Verify Deployment

```bash
# Check if all pods are running
kubectl get pods

# Check if all services are available
kubectl get services

# Wait for deployments to be ready
kubectl wait --for=condition=ready pod -l app=todo-backend --timeout=300s
kubectl wait --for=condition=ready pod -l app=todo-frontend --timeout=300s
```

### 7. Access the Application

```bash
# Get the frontend URL
minikube service todo-frontend-service --url
```

## Dapr Components Deployed

The following Dapr components are deployed with the application:

- **State Store**: Redis-based state management
- **Pub/Sub**: Redis-based publish/subscribe for event-driven architecture
- **Secret Store**: Kubernetes-based secret management
- **Configuration**: Dapr configuration for tracing and metrics

## Verification

To verify that Dapr is working correctly:

1. Check Dapr sidecar injection:
   ```bash
   kubectl get pods
   # You should see 2 containers in each pod (app + daprd)
   ```

2. Check Dapr logs:
   ```bash
   kubectl logs -l app=todo-backend -c daprd
   kubectl logs -l app=todo-frontend -c daprd
   ```

3. Access Dapr dashboard:
   ```bash
   dapr dashboard -k
   ```

## Troubleshooting

### Common Issues

1. **ImagePullBackOff**: Make sure you've set the Docker environment to Minikube and built the images
2. **CrashLoopBackOff**: Check the application logs for errors
3. **Dapr sidecar not starting**: Verify Dapr is installed in the cluster

### Useful Commands

```bash
# View application logs
kubectl logs -l app=todo-backend
kubectl logs -l app=todo-frontend

# View Dapr logs
kubectl logs -l app=todo-backend -c daprd
kubectl logs -l app=todo-frontend -c daprd

# Describe pods for detailed information
kubectl describe pod -l app=todo-backend

# Port forward for local testing
kubectl port-forward svc/todo-frontend-service 8080:80
```

## Cleanup

To remove the deployment from Minikube:

```bash
kubectl delete -k k8s/overlays/local
```

To stop Minikube:

```bash
minikube stop
```

## Automation Script

For convenience, you can use the provided automation script:

- `deploy_minikube.sh` (Linux/Mac)
- `deploy_minikube.ps1` (Windows)

These scripts will perform all the steps automatically.