# PowerShell script for Minikube deployment for Phase V

Write-Host "Starting Minikube deployment for Phase V..." -ForegroundColor Green

# Check if minikube is installed
if (!(Get-Command minikube -ErrorAction SilentlyContinue)) {
    Write-Host "Error: minikube is not installed. Please install minikube first." -ForegroundColor Red
    exit 1
}

# Check if kubectl is installed
if (!(Get-Command kubectl -ErrorAction SilentlyContinue)) {
    Write-Host "Error: kubectl is not installed. Please install kubectl first." -ForegroundColor Red
    exit 1
}

# Check if dapr is installed
if (!(Get-Command dapr -ErrorAction SilentlyContinue)) {
    Write-Host "Error: dapr is not installed. Please install dapr first." -ForegroundColor Red
    exit 1
}

Write-Host "Starting Minikube..." -ForegroundColor Yellow
minikube start --memory=4g --cpus=2

Write-Host "Enabling Dapr in Minikube..." -ForegroundColor Yellow
minikube addons enable ingress

Write-Host "Installing Dapr into Minikube..." -ForegroundColor Yellow
dapr init -k

Write-Host "Waiting for Dapr to be ready..." -ForegroundColor Yellow
kubectl wait --for=condition=ready pod -l app=dapr-placement-server --timeout=300s
kubectl wait --for=condition=ready pod -l app=dapr-operator --timeout=300s

Write-Host "Setting Docker environment to Minikube..." -ForegroundColor Yellow
minikube docker-env | Invoke-Expression

Write-Host "Building Docker images..." -ForegroundColor Yellow
Set-Location "../backend"
docker build -t taskflow-backend:latest .
Set-Location "../frontend"
docker build -t taskflow-frontend:latest .
Set-Location "../k8s/overlays/local"

Write-Host "Deploying application to Minikube..." -ForegroundColor Yellow
kubectl apply -k .

Write-Host "Waiting for deployments to be ready..." -ForegroundColor Yellow
kubectl wait --for=condition=ready pod -l app=todo-backend --timeout=300s
kubectl wait --for=condition=ready pod -l app=todo-frontend --timeout=300s

Write-Host "Deployment completed!" -ForegroundColor Green
Write-Host "Frontend should be accessible via:" -ForegroundColor Cyan
minikube service todo-frontend-service --url

Write-Host ""
Write-Host "Dapr dashboard can be accessed via:" -ForegroundColor Cyan
dapr dashboard -k

Write-Host ""
Write-Host "To view application logs:" -ForegroundColor Cyan
Write-Host "kubectl logs -l app=todo-backend"
Write-Host "kubectl logs -l app=todo-frontend"

Write-Host ""
Write-Host "Deployment to Minikube completed successfully!" -ForegroundColor Green