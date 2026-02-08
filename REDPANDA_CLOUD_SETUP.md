# Redpanda Cloud Kafka Setup

This document describes how to set up and configure Kafka on Redpanda Cloud for the event-driven architecture.

## Overview

Redpanda Cloud provides a fully managed Kafka-compatible service that offers high-performance, low-latency streaming capabilities. Our application integrates with Redpanda Cloud to handle event-driven architecture for task management.

## Prerequisites

Before setting up Redpanda Cloud, ensure you have:

- A Redpanda Cloud account
- Access to the Redpanda Cloud Console
- Basic understanding of Kafka concepts (topics, producers, consumers, partitions)

## Setting Up Redpanda Cloud

### 1. Create a Redpanda Cloud Account

1. Visit [Redpanda Cloud](https://cloud.redpanda.com/)
2. Sign up for an account or log in if you already have one
3. Verify your email address

### 2. Create a New Cluster

1. In the Redpanda Cloud Console, click "Create Cluster"
2. Choose your preferred cloud provider (AWS, GCP, or Azure)
3. Select your region
4. Choose the cluster size based on your needs:
   - Development: Small cluster (1-2 vCPUs, 4-8GB RAM)
   - Production: Medium to Large cluster based on expected throughput
5. Click "Create Cluster"

### 3. Configure Authentication

1. Navigate to your newly created cluster
2. Go to the "Security" tab
3. Create an access key and secret:
   - Click "Create Access Key"
   - Save the access key ID and secret key in a secure location
   - These will be used for authentication

### 4. Note Connection Details

After cluster creation, note the following details from the "Connection" tab:

- Bootstrap servers (comma-separated list of broker addresses)
- Security protocol (SASL_SSL)
- SASL mechanism (SCRAM-SHA-256 or SCRAM-SHA-512)
- Access key and secret

## Application Configuration

### Environment Variables

Configure the following environment variables in your application:

```bash
# Redpanda Cloud connection details
KAFKA_BROKERS="pkc-xxxxx.region.provider.redpanda.cloud:9092"
KAFKA_USERNAME="your-access-key-id"
KAFKA_PASSWORD="your-secret-access-key"
KAFKA_SECURITY_PROTOCOL="SASL_SSL"
KAFKA_SASL_MECHANISM="SCRAM-SHA-256"
```

### Application Code Configuration

The application is already configured to use these environment variables. In the `kafka_service.py` file, the Kafka producer and consumer are configured to use the connection details from environment variables.

## Creating Topics

### 1. Using Redpanda Cloud Console

1. Navigate to your cluster in the Redpanda Cloud Console
2. Go to the "Topics" section
3. Click "Create Topic"
4. Enter the topic name (e.g., "task-events")
5. Configure the following settings:
   - Partitions: Based on expected throughput (start with 3-6)
   - Replication factor: 3 (for high availability)
   - Retention: Based on your data retention policy (e.g., 7 days)
6. Click "Create Topic"

### 2. Using rpk (Redpanda CLI)

If you have the Redpanda CLI (`rpk`) installed, you can create topics programmatically:

```bash
# Install rpk if not already installed
curl -L https://redpanda.com/rpk-install.sh | bash

# Configure rpk to connect to your Redpanda Cloud cluster
rpk cloud login

# Create the task-events topic
rpk topic create task-events \
    --brokers pkc-xxxxx.region.provider.redpanda.cloud:9092 \
    --sasl-mechanism SCRAM-SHA-256 \
    --username your-access-key-id \
    --password your-secret-access-key
```

## Application Integration

### Producer Configuration

The application automatically produces events to the "task-events" topic when tasks are created, updated, or deleted. The events follow this structure:

```json
{
  "event_type": "task_created|task_updated|task_deleted|task_due|task_recurring",
  "task_id": 123,
  "user_id": 456,
  "payload": {
    // Task data depending on the event type
  },
  "timestamp": "2023-01-01T00:00:00Z"
}
```

### Consumer Configuration

The application can consume events from the "task-events" topic for various purposes:

1. **Analytics**: Collect metrics and insights about task operations
2. **Notifications**: Send notifications based on task events
3. **Audit Logging**: Maintain audit trails of task operations
4. **Integration**: Integrate with other systems based on task events

## Security Configuration

### SSL/TLS Encryption

All connections to Redpanda Cloud are encrypted using SSL/TLS. The application is configured to use SSL for all Kafka communications.

### Authentication

The application uses SASL/SCRAM authentication to connect to Redpanda Cloud. This requires:

- Username: Your Redpanda Cloud access key ID
- Password: Your Redpanda Cloud secret access key
- Mechanism: SCRAM-SHA-256 or SCRAM-SHA-512

### Network Security

Consider setting up VPC peering or private endpoints if your application runs in the same cloud provider as your Redpanda cluster for enhanced security and reduced latency.

## Monitoring and Observability

### Redpanda Cloud Console

Monitor your cluster performance through the Redpanda Cloud Console:

- Throughput metrics (messages per second, bytes per second)
- Storage usage
- Partition distribution
- Consumer lag
- Error rates

### Application-Level Monitoring

The application logs Kafka operations for debugging and monitoring:

- Successful event publications
- Consumer processing status
- Error conditions
- Connection status

## Testing the Integration

### 1. Verify Connection

Test the connection to Redpanda Cloud:

```bash
# Using rpk to test connection
rpk cluster info \
    --brokers pkc-xxxxx.region.provider.redpanda.cloud:9092 \
    --sasl-mechanism SCRAM-SHA-256 \
    --username your-access-key-id \
    --password your-secret-access-key
```

### 2. Test Event Production

Create a test task in the application and verify that the corresponding event appears in the "task-events" topic.

### 3. Monitor Events

Use the Redpanda Cloud Console to monitor events flowing through your topics.

## Troubleshooting

### Common Issues

1. **Connection Refused**: Verify the broker addresses and network connectivity
2. **Authentication Failed**: Check the access key ID and secret access key
3. **SSL Handshake Failed**: Ensure SSL/TLS is properly configured
4. **Topic Not Found**: Verify the topic name and that it exists in Redpanda Cloud

### Debugging Steps

1. Check application logs for Kafka-related error messages
2. Verify environment variables are correctly set
3. Test connectivity using `rpk` or other Kafka tools
4. Review Redpanda Cloud cluster status and metrics

## Best Practices

### Performance

- Use appropriate partition counts based on expected throughput
- Monitor consumer lag to ensure consumers keep up with producers
- Use compression (e.g., snappy, lz4) for better network utilization

### Reliability

- Use replication factor of 3 for high availability
- Implement proper error handling and retry logic
- Monitor cluster health and set up alerts

### Security

- Rotate access keys regularly
- Use the principle of least privilege
- Enable encryption in transit and at rest

## Scaling Considerations

As your application grows, consider:

- Increasing partition count for higher throughput
- Adding more consumer instances for parallel processing
- Adjusting cluster size based on usage patterns
- Implementing proper retention policies to manage storage costs