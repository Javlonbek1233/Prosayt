from typing import List
from fastapi import APIRouter, Depends, WebSocket
from sqlalchemy.orm import Session
from app.dependencies import get_current_active_user, get_db
from app.db import models
from fastapi import WebSocketDisconnect

router = APIRouter()

class ConnectionManager:
    def __init__(self):
        self.active_connections: List[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    async def disconnect(self, websocket: WebSocket):
        self.active_connections.remove(websocket)

    async def broadcast(self, message: str):
        for connection in list(self.active_connections):
            await connection.send_text(message)

manager = ConnectionManager()


@router.get("/messages")
def get_notifications(current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    items = db.query(models.Notification).filter(models.Notification.user_id == current_user.id).order_by(models.Notification.created_at.desc()).limit(10).all()
    return [
        {"title": item.title, "message": item.message, "is_read": item.is_read, "created_at": item.created_at.isoformat()}
        for item in items
    ]


@router.post("/send")
def send_notification(title: str, message: str, current_user: models.User = Depends(get_current_active_user), db: Session = Depends(get_db)):
    notification = models.Notification(user_id=current_user.id, title=title, message=message)
    db.add(notification)
    db.commit()
    return {"detail": "Notification queued"}
