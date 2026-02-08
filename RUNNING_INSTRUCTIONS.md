# Phase V: Advanced Cloud Deployment - Todo Application

## Overview

This is the Phase V implementation of the Todo application with advanced features including:
- Recurring tasks and due date reminders
- Event-driven architecture with Kafka
- Dapr for distributed application runtime
- Cloud deployment capabilities

## Running the Application

### Prerequisites

- Docker Desktop (with Linux containers)
- Dapr CLI installed
- Python 3.11+
- Node.js 18+
- Minikube (optional, for local Kubernetes testing)

### Quick Start with Batch Script

Run the application using the provided batch script:

```bash
start_application.bat
```

This will:
1. Start the backend with Dapr
2. Start the frontend
3. Make both services available on their respective ports

### Manual Start

#### Backend (with Dapr)

```bash
cd backend
python -m venv venv
venv\Scripts\activate
pip install -e .
dapr run --app-id todo-backend --app-port 8000 --log-level debug -- uvicorn src.main:app --host 0.0.0.0 --port 8000
```

#### Frontend

```bash
cd frontend
npm install
npm run dev
```

### Docker Compose Method

Alternatively, you can run the full stack using Docker Compose:

```bash
docker-compose -f docker-compose.yml up --build
```

This will start:
- ZooKeeper (for Kafka)
- Kafka broker
- Redis (for Dapr state store)
- PostgreSQL (for application data)
- Dapr placement service
- Backend application (with Dapr sidecar)
- Frontend application

## Services

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Dapr HTTP**: http://localhost:3500
- **Dapr gRPC**: http://localhost:50001

## Dapr Components

The application uses the following Dapr components:
- **State Store**: Redis-based state management for tasks
- **Pub/Sub**: Kafka-based publish/subscribe for event-driven architecture
- **Secrets**: File-based secrets store (for development)

## Architecture

### Event-Driven Architecture
- Kafka is used for messaging between services
- Task events (create, update, delete) are published to Kafka topics
- Consumers can process these events for analytics, notifications, etc.

### Dapr Integration
- Dapr sidecar handles service-to-service invocation
- State management through Redis
- Pub/Sub messaging through Kafka
- Configuration and secrets management

## Features

### Advanced Task Management
- Recurring tasks with various patterns (daily, weekly, monthly, yearly)
- Due date reminders with configurable lead times
- Priority levels (high, medium, low)
- Tags for categorization
- Search and filtering capabilities

### Cloud-Ready
- Kubernetes manifests for deployment
- Dapr for portable microservices
- Event-driven architecture for scalability
- Monitoring and logging configuration

## Configuration

The application can be configured using environment variables:

### Backend
- `DATABASE_URL`: PostgreSQL connection string
- `REDIS_URL`: Redis connection string
- `KAFKA_BROKERS`: Kafka broker addresses
- `OPENAI_API_KEY`: OpenAI API key (if using AI features)

### Frontend
- `NEXT_PUBLIC_API_URL`: Backend API URL

## Development

### Adding New Features
1. Update the database models in `backend/src/models/`
2. Create/update services in `backend/src/services/`
3. Add API endpoints in `backend/src/api/`
4. Update the frontend components in `frontend/src/components/`

### Testing
Run backend tests:
```bash
cd backend
pytest tests/
```

Run frontend tests:
```bash
cd frontend
npm test
```

## Deployment

### Local Kubernetes (Minikube)
1. Start Minikube: `minikube start`
2. Install Dapr: `dapr init -k`
3. Deploy: `kubectl apply -k k8s/overlays/local`

### Cloud Deployment
For cloud deployment to DOKS/GKE/AKS, use the manifests in `k8s/overlays/cloud`.

## Troubleshooting

### Common Issues
- **Dapr not found**: Make sure Dapr CLI is installed and in PATH
- **Port conflicts**: Check if required ports (3000, 8000, 3500, 50001) are available
- **Database connection**: Verify PostgreSQL is running and accessible

### Dapr Dashboard
Access the Dapr dashboard to monitor your application:
```bash
dapr dashboard
```

Then navigate to http://localhost:8080