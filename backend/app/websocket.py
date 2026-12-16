"""WebSocket connection managers for authority broadcasts and targeted tourist updates."""
from typing import Dict, List
import logging
from fastapi import WebSocket

logger = logging.getLogger(__name__)


class BroadcastManager:
    """Manage WebSocket connections for broadcasting alerts to authority clients."""

    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info("New authority connection. Total connections: %d", len(self.active_connections))

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
            logger.info("Authority disconnected. Remaining connections: %d", len(self.active_connections))

    async def broadcast(self, message: dict):
        disconnected = []
        for connection in list(self.active_connections):
            try:
                await connection.send_json(message)
            except Exception as exc:
                logger.error("Error broadcasting message: %s", exc)
                disconnected.append(connection)

        for connection in disconnected:
            self.disconnect(connection)


class TargetedManager:
    """Manage WebSocket connections for targeted messages to individual tourists."""

    def __init__(self):
        self.active_connections: Dict[int, WebSocket] = {}

    async def connect(self, websocket: WebSocket, client_id: int):
        await websocket.accept()
        self.active_connections[client_id] = websocket
        logger.info("New tourist connection. Tourist ID: %s", client_id)

    def disconnect(self, client_id: int):
        if client_id in self.active_connections:
            del self.active_connections[client_id]
            logger.info("Tourist disconnected. ID: %s", client_id)

    async def send_personal_message(self, message: dict, client_id: int) -> bool:
        if client_id not in self.active_connections:
            logger.debug("Tourist %s not currently connected via WebSocket.", client_id)
            return False

        try:
            await self.active_connections[client_id].send_json(message)
            return True
        except Exception as exc:
            logger.error("Error sending message to tourist %s: %s", client_id, exc)
            self.disconnect(client_id)
            return False

    def get_active_tourists(self) -> List[int]:
        return list(self.active_connections.keys())


authority_manager = BroadcastManager()
tourist_manager = TargetedManager()
