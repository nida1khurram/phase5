#!/bin/bash
# Minikube deployment script for Phase V

set -e  # Exit on any error

echo "Starting Minikube deployment for Phase V..."

# Check if minikube is installed
if ! command -v minikube &> /dev/null; then
    echo "Error: minikube is not installed. Please install minikube first."
    exit 1
fi

# Check if kubectl is installed
if ! command -v kubectl &> /dev/null; then
    echo "Error: kubectl is not installed. Please install kubectl first."
    exit 1
fi

# Check if dapr is installed
if ! command -v dapr &> /dev/null; then
    echo "Error: dapr is not installed. Please install dapr first."
    exit 1
fi

echo "Starting Minikube..."
minikube start --memory=4g --cpus=2

echo "Enabling Dapr in Minikube..."
minikube addons enable ingress

echo "Installing Dapr into Minikube..."
dapr init -k

echo "Waiting for Dapr to be ready..."
kubectl wait --for=condition=ready pod -l app=dapr-placement-server --timeout=300s || true
kubectl wait --for=condition=ready pod -l app=dapr-operator --timeout=300s || true

echo "Building Docker images..."
eval $(minikube docker-env)
cd ../backend
docker build -t taskflow-backend:latest .
cd ../frontend
docker build -t taskflow-frontend:latest .

echo "Deploying application to Minikube..."
cd ../k8s/overlays/local
kubectl apply -k .

echo "Waiting for deployments to be ready..."
kubectl wait --for=condition=ready pod -l app=todo-backend --timeout=300s
kubectl wait --for=condition=ready pod -l app=todo-frontend --timeout=300s

echo "Deployment completed!"
echo "Frontend should be accessible via:"
minikube service todo-frontend-service --url

echo ""
echo "Dapr dashboard can be accessed via:"
dapr dashboard -k

echo ""
echo "To view application logs:"
echo "kubectl logs -l app=todo-backend"
echo "kubectl logs -l app=todo-frontend"

echo ""
echo "Deployment to Minikube completed successfully!"