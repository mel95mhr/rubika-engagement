from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User, Notification
from deps import current_user, perm_checker

router = APIRouter(tags=["notifications"])


@router.get("/api/notifications")
def list_notifications(user: User = Depends(current_user), db: Session = Depends(get_db)):
    items = db.query(Notification).filter((Notification.user_id == user.id) | (Notification.user_id == None)).order_by(Notification.id.desc()).limit(50).all()
    return [{"id": n.id, "title": n.title, "message": n.message, "type": n.type, "is_read": n.is_read, "created_at": n.created_at.isoformat()} for n in items]


@router.post("/api/notifications/read")
def mark_read(user: User = Depends(current_user), db: Session = Depends(get_db)):
    db.query(Notification).filter((Notification.user_id == user.id) | (Notification.user_id == None)).update({"is_read": True})
    db.commit()
    return {"ok": True}


class NotifyCreate(BaseModel):
    title: str
    message: str
    type: str = "info"
    user_id: int = None


@router.post("/api/admin/notifications")
def create_notification(req: NotifyCreate, admin: User = Depends(perm_checker("users")), db: Session = Depends(get_db)):
    n = Notification(user_id=req.user_id, title=req.title, message=req.message, type=req.type)
    db.add(n)
    db.commit()
    db.refresh(n)
    return {"id": n.id}
