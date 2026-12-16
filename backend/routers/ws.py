from fastapi import APIRouter, WebSocket, WebSocketDisconnect
from auth import verify_token
from realtime import manager

router = APIRouter(tags=["ws"])


@router.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int, token: str = None):
    if token:
        payload = verify_token(token)
        if not payload or payload.get("user_id") != user_id:
            await websocket.close(code=4001)
            return
    await manager.connect(user_id, websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(user_id, websocket)
