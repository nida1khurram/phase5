# Kafka Setup Architecture

## Overview
This document describes the Kafka setup for the event-driven architecture in Phase V.

## Components
- Kafka Brokers (managed via Redpanda Cloud)
- Producers: Application services that publish task events
- Consumers: Services that process task events
- Topics: Defined streams for different types of events

## Event Types
- TaskCreated: Published when a new task is created
- TaskUpdated: Published when a task is updated
- TaskDeleted: Published when a task is deleted
- TaskDue: Published when a task is approaching its due date
- TaskRecurring: Published when a recurring task generates a new instance

## Configuration
- Authentication: SASL/SCRAM for secure access
- Replication: At least 3 replicas for durability
- Partitions: Based on expected throughput
- Retention: Configured based on business requirements

## Integration Points
- Task service publishes events to Kafka
- Reminder service consumes due date events
- Analytics service consumes all events for reporting