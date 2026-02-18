"""WebSocket endpoint for real-time progress updates"""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from services.progress_tracker import get_tracker

router = APIRouter()

@router.websocket("/ws/{task_id}")
async def websocket_endpoint(websocket: WebSocket, task_id: str):
    """WebSocket connection for receiving real-time progress updates"""
    tracker = get_tracker(task_id)
    await tracker.connect(websocket)

    try:
        # Keep connection alive until client disconnects
        while True:
            # Wait for any message from client (heartbeat)
            await websocket.receive_text()
    except WebSocketDisconnect:
        await tracker.disconnect(websocket)
