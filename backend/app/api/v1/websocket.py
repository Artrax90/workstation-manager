from typing import List, Dict, Any
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
import json
import logging

logger = logging.getLogger(__name__)

router = APIRouter(tags=["WebSocket Realtime"])

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []
        self.agent_connections: Dict[str, WebSocket] = {}

    async def connect_client(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)
        logger.info(f"WebSocket client connected. Total clients: {len(self.active_connections)}")

    def disconnect_client(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)
        logger.info(f"WebSocket client disconnected. Total clients: {len(self.active_connections)}")

    async def broadcast(self, event_type: str, data: Dict[str, Any]):
        """Broadcasts realtime event to all connected Web UI clients."""
        payload = json.dumps({"event": event_type, "data": data})
        dead_connections = []
        for connection in self.active_connections:
            try:
                await connection.send_text(payload)
            except Exception:
                dead_connections.append(connection)

        for dead in dead_connections:
            self.disconnect_client(dead)

    async def connect_agent(self, device_id: str, websocket: WebSocket):
        await websocket.accept()
        self.agent_connections[device_id] = websocket
        logger.info(f"Agent for device {device_id} connected via WebSocket.")

    def disconnect_agent(self, device_id: str):
        if device_id in self.agent_connections:
            del self.agent_connections[device_id]
        logger.info(f"Agent for device {device_id} disconnected.")

ws_manager = ConnectionManager()

@router.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await ws_manager.connect_client(websocket)
    try:
        while True:
            data = await websocket.receive_text()
            # Handle client ping or subscription
            if data == "ping":
                await websocket.send_text(json.dumps({"event": "pong"}))
    except WebSocketDisconnect:
        ws_manager.disconnect_client(websocket)
    except Exception as e:
        logger.error(f"WebSocket error: {e}")
        ws_manager.disconnect_client(websocket)

@router.websocket("/ws/agent/{device_id}")
async def agent_websocket_endpoint(websocket: WebSocket, device_id: str):
    await ws_manager.connect_agent(device_id, websocket)
    try:
        while True:
            msg = await websocket.receive_text()
            # Agent heartbeat/data exchange
    except WebSocketDisconnect:
        ws_manager.disconnect_agent(device_id)
    except Exception as e:
        ws_manager.disconnect_agent(device_id)
