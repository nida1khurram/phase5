# Minikube Deployment Architecture

## Overview
This document describes the deployment architecture for Minikube in Phase V.

## Components
- Minikube cluster (single-node Kubernetes)
- Dapr control plane and sidecars
- Application services (frontend, backend)
- Supporting services (database, Kafka)

## Deployment Strategy
- Single namespace for all resources
- ConfigMaps and Secrets for configuration
- PersistentVolumes for stateful components
- Services for internal and external communication

## Dapr on Minikube
- Dapr control plane installed via Helm
- Sidecars injected into application pods
- All Dapr building blocks configured for local development

## Services Architecture
- Frontend service (Next.js application)
- Backend service (FastAPI application)
- Database service (PostgreSQL)
- Kafka service (for local development/testing)

## Configuration
- Environment-specific values in ConfigMaps
- Resource limits and requests defined
- Health checks configured for all services
- Ingress for external access to the application