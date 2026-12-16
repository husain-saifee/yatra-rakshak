"""
WebSocket connection managers for the smart tourist application.
Handles both broadcast messages to authorities and targeted messages to tourists.
"""
from fastapi import WebSocket
from typing import List, Dict, Optional
import logging

logger = logging.getLogger(__name__)

class BroadcastManager:
    """Manages WebSocket connections for broadcasting to all authority clients."""
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        """Accept and store a new WebSocket connection."""
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"New authority connection. Total connections: {len(self.active_connections)}")

    def disconnect(self, websocket: WebSocket):
        """Remove a WebSocket connection."""
        self.active_connections.remove(websocket)
        logger.info(f"Authority disconnected. Remaining connections: {len(self.active_connections)}")

    async def broadcast(self, message: dict):
        """Send a message to all connected authority clients."""
        disconnected = []
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception as e:
                logger.error(f"Error broadcasting message: {str(e)}")
                disconnected.append(connection)
        
        # Clean up any disconnected clients
        for connection in disconnected:
            self.disconnect(connection)

class TargetedManager:
    """Manages WebSocket connections for sending messages to specific tourist clients."""
    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: int):
        """Accept and store a new WebSocket connection for a specific tourist."""
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info(f"New tourist connection. Tourist ID: {client_id}")

    def disconnect(self, client_id: int):
        """Remove a tourist's WebSocket connection."""
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info(f"Tourist disconnected. ID: {client_id}")

    async def send_personal_message(self, message: dict, client_id: int) -> bool:
        """
        Send a message to a specific tourist.
        
        Args:
            message (dict): The message to send
            client_id (int): The tourist's ID
            
        Returns:
            bool: True if message was sent successfully, False otherwise
        """
        if client_id not in self.active_connections:
            logger.warning(f"Attempted to send message to disconnected tourist: {client_id}")
            return False
            
        try:
            await self.active_connections[client_id].send_json(message)
            return True
        except Exception as e:
            logger.error(f"Error sending message to tourist {client_id}: {str(e)}")
            self.disconnect(client_id)
            return False

    def get_active_tourists(self) -> List[int]:
        """Get list of currently connected tourist IDs."""
        return list(self.active_connections.keys())


# Create instances to be used across the application
authority_manager = BroadcastManager()
tourist_manager = TargetedManager()
