from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User, PoolItem, EarnTask, Transaction
from deps import current_user

router = APIRouter(tags=["earn"])


@router.get("/api/pool")
def pool_list(db: Session = Depends(get_db)):
    items = db.query(PoolItem).filter(PoolItem.is_active == True).all()
    return [{"id": p.id, "url": p.url, "reward_coins": p.reward_coins} for p in items]


class EarnComplete(BaseModel):
    pool_item_id: int


@router.post("/api/earn/complete")
def earn_complete(req: EarnComplete, user: User = Depends(current_user), db: Session = Depends(get_db)):
    item = db.query(PoolItem).filter(PoolItem.id == req.pool_item_id, PoolItem.is_active == True).first()
    if not item:
        raise HTTPException(404, "Item not found")
    existing = db.query(EarnTask).filter(EarnTask.user_id == user.id, EarnTask.pool_item_id == item.id, EarnTask.status == "completed").first()
    if existing:
        raise HTTPException(400, "Already completed")
    task = EarnTask(user_id=user.id, pool_item_id=item.id, status="completed", completed_at=datetime.utcnow())
    db.add(task)
    user.coins += item.reward_coins
    tx = Transaction(user_id=user.id, amount=item.reward_coins, currency="coin", type="credit", reason=f"Earn pool #{item.id}")
    db.add(tx)
    db.commit()
    return {"reward": item.reward_coins, "coins": user.coins}
