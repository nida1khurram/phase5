"""
Dapr Integration Service for Distributed Application Runtime
This module provides functionality to integrate with Dapr for pub/sub, state management, 
bindings, secrets, and service invocation.
"""

import asyncio
import logging
import json
from typing import Dict, Any, Optional, List
from dataclasses import dataclass
import aiohttp
from datetime import datetime

logger = logging.getLogger(__name__)

@dataclass
class DaprConfiguration:
    """Configuration for Dapr integration"""
    dapr_http_port: int = 3500
    dapr_grpc_port: int = 50001
    app_id: str = "todo-app"
    app_port: int = 8000
    dapr_host: str = "localhost"


class DaprService:
    """Service class to handle Dapr operations"""
    
    def __init__(self, config: DaprConfiguration = None):
        self.config = config or DaprConfiguration()
        self.base_url = f"http://{self.config.dapr_host}:{self.config.dapr_http_port}"
        self.http_session = None

    async def initialize(self):
        """Initialize the Dapr service"""
        self.http_session = aiohttp.ClientSession()
        logger.info(f"Dapr service initialized with base URL: {self.base_url}")

    async def close(self):
        """Close the Dapr service"""
        if self.http_session:
            await self.http_session.close()
        logger.info("Dapr service closed")

    # Dapr State Management
    async def save_state(self, store_name: str, key: str, value: Any, etag: str = None) -> bool:
        """Save state to Dapr state store"""
        try:
            url = f"{self.base_url}/v1.0/state/{store_name}"
            
            state_item = {
                "key": key,
                "value": value
            }
            
            if etag:
                state_item["etag"] = etag
                
            data = [state_item]
            
            async with self.http_session.post(url, json=data) as response:
                if response.status == 204:
                    logger.info(f"State saved successfully: {store_name}/{key}")
                    return True
                else:
                    logger.error(f"Failed to save state: {response.status}")
                    return False
        except Exception as e:
            logger.error(f"Error saving state: {e}")
            return False

    async def get_state(self, store_name: str, key: str) -> Optional[Any]:
        """Get state from Dapr state store"""
        try:
            url = f"{self.base_url}/v1.0/state/{store_name}/{key}"
            
            async with self.http_session.get(url) as response:
                if response.status == 200:
                    data = await response.json()
                    logger.info(f"State retrieved successfully: {store_name}/{key}")
                    return data
                elif response.status == 404:
                    logger.info(f"State not found: {store_name}/{key}")
                    return None
                else:
                    logger.error(f"Failed to get state: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error getting state: {e}")
            return None

    async def delete_state(self, store_name: str, key: str) -> bool:
        """Delete state from Dapr state store"""
        try:
            url = f"{self.base_url}/v1.0/state/{store_name}/{key}"
            
            async with self.http_session.delete(url) as response:
                if response.status == 204:
                    logger.info(f"State deleted successfully: {store_name}/{key}")
                    return True
                else:
                    logger.error(f"Failed to delete state: {response.status}")
                    return False
        except Exception as e:
            logger.error(f"Error deleting state: {e}")
            return False

    # Dapr Publish/Subscribe
    async def publish_event(self, pubsub_name: str, topic_name: str, data: Any) -> bool:
        """Publish an event to a Dapr pub/sub topic"""
        try:
            url = f"{self.base_url}/v1.0/publish/{pubsub_name}/{topic_name}"
            
            async with self.http_session.post(url, json=data) as response:
                if response.status == 200:
                    logger.info(f"Event published successfully to {pubsub_name}/{topic_name}")
                    return True
                else:
                    logger.error(f"Failed to publish event: {response.status}")
                    return False
        except Exception as e:
            logger.error(f"Error publishing event: {e}")
            return False

    async def subscribe_to_topic(self, topic_name: str, callback_url: str):
        """Subscribe to a Dapr pub/sub topic (this would typically be handled by Dapr sidecar configuration)"""
        # In practice, subscription is usually configured via Dapr annotations or component files
        # This method would register the callback URL with the application
        logger.info(f"Subscription to topic {topic_name} should be configured via Dapr component files")
        return True

    # Dapr Bindings
    async def invoke_binding(self, binding_name: str, operation: str, data: Any = None, metadata: Dict[str, str] = None) -> Optional[Any]:
        """Invoke a Dapr binding"""
        try:
            url = f"{self.base_url}/v1.0/bindings/{binding_name}"
            
            payload = {
                "operation": operation,
                "data": data,
                "metadata": metadata or {}
            }
            
            async with self.http_session.post(url, json=payload) as response:
                if response.status in [200, 204]:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"Binding invoked successfully: {binding_name}")
                        return result
                    else:
                        logger.info(f"Binding invoked successfully: {binding_name} (no content)")
                        return None
                else:
                    logger.error(f"Failed to invoke binding: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error invoking binding: {e}")
            return None

    # Dapr Secrets Management
    async def get_secret(self, store_name: str, key: str, metadata: Dict[str, str] = None) -> Optional[str]:
        """Get a secret from Dapr secret store"""
        try:
            url = f"{self.base_url}/v1.0/secrets/{store_name}/{key}"
            
            if metadata:
                # Convert metadata to query parameters
                params = '&'.join([f'{k}={v}' for k, v in metadata.items()])
                url += f"?{params}"
            
            async with self.http_session.get(url) as response:
                if response.status == 200:
                    secrets = await response.json()
                    logger.info(f"Secret retrieved successfully: {store_name}/{key}")
                    # Return the actual secret value (Dapr returns a map of key->secret)
                    return secrets.get(key)
                else:
                    logger.error(f"Failed to get secret: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error getting secret: {e}")
            return None

    # Dapr Service Invocation
    async def invoke_service(self, app_id: str, method: str, data: Any = None, http_verb: str = "POST", 
                           headers: Dict[str, str] = None) -> Optional[Any]:
        """Invoke another service via Dapr service invocation"""
        try:
            url = f"{self.base_url}/v1.0/invoke/{app_id}/method/{method}"
            
            headers = headers or {}
            headers['Content-Type'] = 'application/json'
            
            async with self.http_session.request(http_verb, url, json=data, headers=headers) as response:
                if response.status in [200, 204]:
                    if response.status == 200:
                        result = await response.json()
                        logger.info(f"Service invoked successfully: {app_id}/{method}")
                        return result
                    else:
                        logger.info(f"Service invoked successfully: {app_id}/{method} (no content)")
                        return None
                else:
                    logger.error(f"Failed to invoke service: {response.status}")
                    return None
        except Exception as e:
            logger.error(f"Error invoking service: {e}")
            return None

    # Task-specific Dapr operations
    async def save_task_state(self, task_id: int, task_data: Dict[str, Any]) -> bool:
        """Save task state using Dapr state management"""
        return await self.save_state("task-statestore", f"task-{task_id}", task_data)

    async def get_task_state(self, task_id: int) -> Optional[Dict[str, Any]]:
        """Get task state from Dapr state management"""
        return await self.get_state("task-statestore", f"task-{task_id}")

    async def publish_task_event(self, event_type: str, task_data: Dict[str, Any]) -> bool:
        """Publish a task-related event using Dapr pub/sub"""
        event_payload = {
            "event_type": event_type,
            "task_data": task_data,
            "timestamp": datetime.utcnow().isoformat()
        }
        return await self.publish_event("task-pubsub", "task-events", event_payload)

    async def get_database_connection_string(self) -> Optional[str]:
        """Get database connection string from Dapr secrets"""
        return await self.get_secret("local-secret-store", "database-url")


# Global Dapr service instance
dapr_service = DaprService()


async def initialize_dapr_service(config: DaprConfiguration = None):
    """Initialize the Dapr service with the provided configuration"""
    if config:
        dapr_service.config = config
    
    await dapr_service.initialize()
    logger.info("Dapr service initialized successfully")


async def shutdown_dapr_service():
    """Shutdown the Dapr service"""
    await dapr_service.close()
    logger.info("Dapr service shut down")