"""WebSocket progress broadcasting for real-time updates"""
from typing import List, Dict
from fastapi import WebSocket
import asyncio

class ProgressTracker:
    def __init__(self, task_id: str):
        self.task_id = task_id
        self.connections: List[WebSocket] = []
        self.message_history: List[dict] = []
        self.is_complete = False

    async def connect(self, websocket: WebSocket):
        """Register new WebSocket connection"""
        await websocket.accept()
        self.connections.append(websocket)

        # Send message history to new connection
        for msg in self.message_history:
            try:
                await websocket.send_json(msg)
            except Exception:
                pass

    async def disconnect(self, websocket: WebSocket):
        """Remove WebSocket connection"""
        if websocket in self.connections:
            self.connections.remove(websocket)

    async def broadcast(self, message: dict):
        """Send progress message to all connected clients"""
        self.message_history.append(message)

        # Check if this is a completion message
        if message.get("level") == "SUCCESS" and "Fertig" in message.get("message", ""):
            self.is_complete = True

        # Send to all connections
        for connection in self.connections[:]:  # Copy list to avoid modification during iteration
            try:
                await connection.send_json(message)
            except Exception:
                await self.disconnect(connection)

# Global tracker registry
trackers: Dict[str, ProgressTracker] = {}

def get_tracker(task_id: str) -> ProgressTracker:
    """Get or create progress tracker"""
    if task_id not in trackers:
        trackers[task_id] = ProgressTracker(task_id)
    return trackers[task_id]
