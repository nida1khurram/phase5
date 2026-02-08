# CI/CD Pipeline with GitHub Actions

This document describes the Continuous Integration and Continuous Deployment pipeline implemented using GitHub Actions for the Todo application.

## Overview

The CI/CD pipeline automates the process of testing, building, and deploying the application. It consists of several stages:

1. **Testing**: Runs tests for both backend and frontend
2. **Building**: Creates Docker images for the application
3. **Pushing**: Pushes images to GitHub Container Registry
4. **Deploying**: Deploys to Minikube for development and to cloud Kubernetes for production

## Pipeline Configuration

The pipeline is configured in `.github/workflows/ci-cd-pipeline.yml` and includes the following jobs:

### 1. Test Backend
- Runs on Ubuntu with Python 3.11
- Installs dependencies and runs pytest
- Generates coverage reports and uploads to Codecov

### 2. Test Frontend
- Runs on Ubuntu with Node.js 18
- Installs dependencies and runs linting/tests
- Builds the frontend application

### 3. Build and Push
- Builds Docker images for backend and frontend
- Pushes images to GitHub Container Registry (GHCR)
- Only runs when changes are pushed to the `main` branch

### 4. Deploy to Minikube
- Sets up Minikube in the GitHub Actions runner
- Deploys the application to Minikube
- Only runs when changes are pushed to the `main` branch

### 5. Deploy to Cloud
- Deploys the application to cloud Kubernetes (DOKS, GKE, or AKS)
- Configures kubectl for the selected cloud provider
- Only runs when changes are pushed to the `main` branch

### 6. Security Scan
- Performs security scanning using Trivy
- Uploads results to GitHub Security tab

## Required Secrets

The pipeline requires the following secrets to be configured in GitHub repository settings:

### For Cloud Deployments
- `DIGITALOCEAN_ACCESS_TOKEN`: DigitalOcean API token (for DOKS)
- `DOKS_CLUSTER_NAME`: Name of your DOKS cluster
- `GCP_PROJECT_ID`: Google Cloud Platform project ID (for GKE)
- `GCP_SA_KEY`: Google Cloud service account key (for GKE)
- `GKE_CLUSTER_NAME`: Name of your GKE cluster
- `GKE_ZONE`: Zone of your GKE cluster
- `AZURE_CREDENTIALS`: Azure credentials (for AKS)
- `AKS_RESOURCE_GROUP`: Resource group name for AKS
- `AKS_CLUSTER_NAME`: Name of your AKS cluster

### For Container Registry
- `GITHUB_TOKEN`: Automatically provided by GitHub Actions

## Required Variables

The pipeline requires the following variables to be configured in GitHub repository settings:

- `CLOUD_PROVIDER`: The cloud provider to deploy to ('doks', 'gke', or 'aks')

## Environments

The pipeline uses GitHub Environments for deployment:

- `development`: For Minikube deployments
- `production`: For cloud Kubernetes deployments

## Branch Strategy

- `main` branch: Triggers full CI/CD pipeline (testing, building, and deployment)
- `develop` branch: Triggers testing only
- Pull requests to `main`: Triggers testing only

## Deployment Process

### To Minikube
1. The workflow sets up Minikube in the GitHub Actions runner
2. Applies the Kubernetes manifests from `k8s/overlays/local`
3. Waits for all pods to be ready

### To Cloud Kubernetes
1. Authenticates with the selected cloud provider
2. Configures kubectl to connect to the cluster
3. Applies the Kubernetes manifests from `k8s/overlays/cloud`
4. Waits for all pods to be ready

## Security Scanning

The pipeline includes security scanning using Trivy:
- Scans the entire codebase for vulnerabilities
- Reports findings to GitHub Security tab
- Runs on every push to any branch

## Customization

### Changing Cloud Provider
To switch between cloud providers, update the `CLOUD_PROVIDER` variable in GitHub repository settings to one of:
- `doks` for DigitalOcean Kubernetes Service
- `gke` for Google Kubernetes Engine
- `aks` for Azure Kubernetes Service

### Modifying Deployment Configuration
To modify the deployment configuration:
1. Update the Kubernetes manifests in the `k8s/` directory
2. Update the image names in the workflow file if needed
3. Commit and push changes to trigger the pipeline

### Adding More Tests
To add more tests:
1. Add test files to the respective `tests/` directories
2. Update the workflow to run additional test commands
3. Adjust the test matrix if needed

## Troubleshooting

### Common Issues

1. **Permission Denied**: Ensure all required secrets are properly configured
2. **Image Pull Backoff**: Verify that images are successfully pushed to the registry
3. **Deployment Fails**: Check that Kubernetes manifests are valid and properly configured
4. **Security Scan Fails**: Address any vulnerabilities identified by Trivy

### Debugging Steps

1. Check the GitHub Actions logs for detailed error messages
2. Verify that all secrets and variables are correctly set
3. Test locally before pushing to ensure code changes work as expected
4. Validate Kubernetes manifests using `kubectl apply --dry-run=client`

## Best Practices

### Security
- Store sensitive information in GitHub Secrets, not in the workflow file
- Regularly rotate API tokens and credentials
- Use the principle of least privilege for cloud provider accounts

### Reliability
- Use specific version tags for GitHub Actions
- Implement proper error handling and notifications
- Monitor pipeline execution and set up alerts for failures

### Performance
- Use caching to speed up dependency installation
- Optimize Docker images for faster builds
- Parallelize independent jobs where possible