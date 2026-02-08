# Configuration for Redpanda Cloud Integration

This document provides specific configuration examples for connecting the application to Redpanda Cloud.

## Environment Variables

Add these environment variables to your deployment configuration:

```bash
# Redpanda Cloud connection settings
KAFKA_BROKERS="pkc-xxxxx.region.provider.redpanda.cloud:9092"
KAFKA_USERNAME="your-redpanda-access-key"
KAFKA_PASSWORD="your-redpanda-secret-key"
KAFKA_SECURITY_PROTOCOL="SASL_SSL"
KAFKA_SASL_MECHANISM="SCRAM-SHA-256"
KAFKA_TOPIC_NAME="task-events"
```

## Application Code Configuration

The application is already configured to use these environment variables. Here's how the Kafka service connects to Redpanda Cloud:

```python
# In src/services/kafka_service.py
class KafkaService:
    def __init__(self, bootstrap_servers: str = os.getenv("KAFKA_BROKERS", "localhost:9092")):
        self.bootstrap_servers = bootstrap_servers
        self.security_protocol = os.getenv("KAFKA_SECURITY_PROTOCOL", "PLAINTEXT")
        self.sasl_mechanism = os.getenv("KAFKA_SASL_MECHANISM", "PLAIN")
        self.sasl_plain_username = os.getenv("KAFKA_USERNAME")
        self.sasl_plain_password = os.getenv("KAFKA_PASSWORD")
        self.producer = None
        self.consumer = None
        self.running = False

    async def start_producer(self):
        """Start the Kafka producer with Redpanda Cloud configuration"""
        try:
            producer_kwargs = {
                "bootstrap_servers": self.bootstrap_servers.split(","),
                "value_serializer": lambda v: json.dumps(v).encode('utf-8'),
                "key_serializer": str.encode
            }
            
            # Add security configuration for Redpanda Cloud
            if self.security_protocol == "SASL_SSL":
                producer_kwargs.update({
                    "security_protocol": self.security_protocol,
                    "sasl_mechanism": self.sasl_mechanism,
                    "sasl_plain_username": self.sasl_plain_username,
                    "sasl_plain_password": self.sasl_plain_password,
                })
            
            self.producer = AIOKafkaProducer(**producer_kwargs)
            await self.producer.start()
            logger.info("Kafka producer started successfully with Redpanda Cloud")
        except Exception as e:
            logger.error(f"Failed to start Kafka producer: {e}")
            raise
```

## Kubernetes Configuration

When deploying to Kubernetes, use the following configuration to pass Redpanda Cloud credentials securely:

```yaml
# In your Kubernetes deployment
apiVersion: apps/v1
kind: Deployment
metadata:
  name: todo-backend
spec:
  template:
    spec:
      containers:
      - name: todo-backend
        image: your-registry/taskflow-backend:latest
        env:
        - name: KAFKA_BROKERS
          valueFrom:
            secretKeyRef:
              name: kafka-secret
              key: brokers
        - name: KAFKA_USERNAME
          valueFrom:
            secretKeyRef:
              name: kafka-secret
              key: username
        - name: KAFKA_PASSWORD
          valueFrom:
            secretKeyRef:
              name: kafka-secret
              key: password
        - name: KAFKA_SECURITY_PROTOCOL
          value: "SASL_SSL"
        - name: KAFKA_SASL_MECHANISM
          value: "SCRAM-SHA-256"
```

Create the secret with your Redpanda Cloud credentials:

```bash
kubectl create secret generic kafka-secret \
  --from-literal=brokers="pkc-xxxxx.region.provider.redpanda.cloud:9092" \
  --from-literal=username="your-access-key-id" \
  --from-literal=password="your-secret-access-key"
```

## Testing Connection

To test the connection to Redpanda Cloud, you can use the following Python script:

```python
import asyncio
from aiokafka import AIOKafkaProducer
import json
import os

async def test_redpanda_connection():
    """Test connection to Redpanda Cloud"""
    producer = AIOKafkaProducer(
        bootstrap_servers=os.getenv("KAFKA_BROKERS").split(","),
        security_protocol=os.getenv("KAFKA_SECURITY_PROTOCOL", "SASL_SSL"),
        sasl_mechanism=os.getenv("KAFKA_SASL_MECHANISM", "SCRAM-SHA-256"),
        sasl_plain_username=os.getenv("KAFKA_USERNAME"),
        sasl_plain_password=os.getenv("KAFKA_PASSWORD"),
        value_serializer=lambda v: json.dumps(v).encode('utf-8'),
        key_serializer=str.encode
    )
    
    try:
        await producer.start()
        print("Connected to Redpanda Cloud successfully!")
        
        # Send a test message
        await producer.send_and_wait(
            os.getenv("KAFKA_TOPIC_NAME", "task-events"), 
            key="test", 
            value={"test": "connection", "timestamp": "now"}
        )
        print("Test message sent successfully!")
        
    except Exception as e:
        print(f"Failed to connect to Redpanda Cloud: {e}")
    finally:
        await producer.stop()

if __name__ == "__main__":
    asyncio.run(test_redpanda_connection())
```

## Dapr Integration

When using Dapr with Redpanda Cloud, configure the pubsub component as follows:

```yaml
apiVersion: dapr.io/v1alpha1
kind: Component
metadata:
  name: task-pubsub
spec:
  type: pubsub.kafka
  version: v1
  metadata:
  - name: brokers
    value: "pkc-xxxxx.region.provider.redpanda.cloud:9092"
  - name: authType
    value: "password"
  - name: username
    value: "your-access-key-id"
  - name: password
    value: "your-secret-access-key"
  - name: consumerGroup
    value: "dapr-consumer-group"
  - name: clientID
    value: "dapr-client"
  - name: maxMessageBytes
    value: "1048576"
  - name: consumeRetryInterval
    value: "200ms"
```

This configuration allows Dapr to use Redpanda Cloud as the pub/sub component for event-driven communication between services.