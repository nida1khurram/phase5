"""
Kafka Integration Service for Event-Driven Architecture
This module provides functionality to produce and consume events using Apache Kafka
"""

import asyncio
import json
import logging
from typing import Dict, Any, Callable
from dataclasses import dataclass
from datetime import datetime
from aiokafka import AIOKafkaProducer, AIOKafkaConsumer
import asyncio

logger = logging.getLogger(__name__)

@dataclass
class TaskEvent:
    """Represents a task-related event in the system"""
    event_type: str  # 'task_created', 'task_updated', 'task_deleted', 'task_due', 'task_recurring'
    task_id: int
    user_id: int
    payload: Dict[str, Any]
    timestamp: datetime = None

    def to_dict(self):
        """Convert the event to a dictionary for serialization"""
        return {
            "event_type": self.event_type,
            "task_id": self.task_id,
            "user_id": self.user_id,
            "payload": self.payload,
            "timestamp": self.timestamp.isoformat() if self.timestamp else datetime.utcnow().isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Create an event from a dictionary"""
        return cls(
            event_type=data["event_type"],
            task_id=data["task_id"],
            user_id=data["user_id"],
            payload=data["payload"],
            timestamp=datetime.fromisoformat(data["timestamp"]) if "timestamp" in data else datetime.utcnow()
        )


class KafkaService:
    """Service class to handle Kafka operations"""
    
    def __init__(self, bootstrap_servers: str = "localhost:9092"):
        self.bootstrap_servers = bootstrap_servers
        self.producer = None
        self.consumer = None
        self.running = False

    async def start_producer(self):
        """Start the Kafka producer"""
        try:
            self.producer = AIOKafkaProducer(
                bootstrap_servers=self.bootstrap_servers,
                value_serializer=lambda v: json.dumps(v).encode('utf-8'),
                key_serializer=str.encode
            )
            await self.producer.start()
            logger.info("Kafka producer started successfully")
        except Exception as e:
            logger.error(f"Failed to start Kafka producer: {e}")
            raise

    async def stop_producer(self):
        """Stop the Kafka producer"""
        if self.producer:
            await self.producer.stop()
            logger.info("Kafka producer stopped")

    async def start_consumer(self, topic: str, handler: Callable[[Dict[str, Any]], None]):
        """Start the Kafka consumer for a specific topic"""
        try:
            self.consumer = AIOKafkaConsumer(
                topic,
                bootstrap_servers=self.bootstrap_servers,
                value_deserializer=lambda v: json.loads(v.decode('utf-8')),
                group_id="todo-app-consumer-group"
            )
            await self.consumer.start()
            logger.info(f"Kafka consumer started for topic: {topic}")
            
            # Start consuming messages in the background
            self.running = True
            asyncio.create_task(self._consume_messages(handler))
        except Exception as e:
            logger.error(f"Failed to start Kafka consumer: {e}")
            raise

    async def stop_consumer(self):
        """Stop the Kafka consumer"""
        self.running = False
        if self.consumer:
            await self.consumer.stop()
            logger.info("Kafka consumer stopped")

    async def _consume_messages(self, handler: Callable[[Dict[str, Any]], None]):
        """Internal method to continuously consume messages"""
        try:
            async for msg in self.consumer:
                logger.info(f"Received message from topic {msg.topic}, partition {msg.partition}, offset {msg.offset}")
                try:
                    # Call the provided handler with the message value
                    await handler(msg.value)
                except Exception as e:
                    logger.error(f"Error processing message: {e}")
        except Exception as e:
            if self.running:  # Only log error if we weren't intentionally stopping
                logger.error(f"Error in message consumption loop: {e}")

    async def send_task_event(self, event: TaskEvent, topic: str = "task-events"):
        """Send a task event to Kafka"""
        if not self.producer:
            logger.warning("Producer not started, initializing...")
            await self.start_producer()

        try:
            event_dict = event.to_dict()
            await self.producer.send_and_wait(topic, key=str(event.task_id), value=event_dict)
            logger.info(f"Sent {event.event_type} event for task {event.task_id} to topic {topic}")
        except Exception as e:
            logger.error(f"Failed to send event to Kafka: {e}")
            raise

    async def send_task_created_event(self, task_id: int, user_id: int, task_data: Dict[str, Any]):
        """Send a task created event"""
        event = TaskEvent(
            event_type="task_created",
            task_id=task_id,
            user_id=user_id,
            payload=task_data
        )
        await self.send_task_event(event)

    async def send_task_updated_event(self, task_id: int, user_id: int, task_data: Dict[str, Any]):
        """Send a task updated event"""
        event = TaskEvent(
            event_type="task_updated",
            task_id=task_id,
            user_id=user_id,
            payload=task_data
        )
        await self.send_task_event(event)

    async def send_task_deleted_event(self, task_id: int, user_id: int):
        """Send a task deleted event"""
        event = TaskEvent(
            event_type="task_deleted",
            task_id=task_id,
            user_id=user_id,
            payload={}
        )
        await self.send_task_event(event)

    async def send_task_due_event(self, task_id: int, user_id: int, task_data: Dict[str, Any]):
        """Send a task due event"""
        event = TaskEvent(
            event_type="task_due",
            task_id=task_id,
            user_id=user_id,
            payload=task_data
        )
        await self.send_task_event(event)

    async def send_task_recurring_event(self, task_id: int, user_id: int, task_data: Dict[str, Any]):
        """Send a recurring task event"""
        event = TaskEvent(
            event_type="task_recurring",
            task_id=task_id,
            user_id=user_id,
            payload=task_data
        )
        await self.send_task_event(event)


# Global Kafka service instance
kafka_service = KafkaService()


async def initialize_kafka_service(bootstrap_servers: str = None):
    """Initialize the Kafka service with the provided bootstrap servers"""
    if bootstrap_servers:
        kafka_service.bootstrap_servers = bootstrap_servers
    
    try:
        await kafka_service.start_producer()
        logger.info("Kafka service initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Kafka service: {e}")
        raise


async def shutdown_kafka_service():
    """Shutdown the Kafka service"""
    await kafka_service.stop_producer()
    await kafka_service.stop_consumer()
    logger.info("Kafka service shut down")