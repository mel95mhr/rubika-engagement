from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User, Transaction
from deps import current_user, user_payload
from auth import ensure_referral_code

router = APIRouter(tags=["profile"])


@router.get("/api/me")
def me(user: User = Depends(current_user), db: Session = Depends(get_db)):
    ensure_referral_code(db, user)
    return user_payload(user)


class ProfileUpdate(BaseModel):
    name: str = None


@router.put("/api/me")
def update_me(req: ProfileUpdate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if req.name is not None:
        user.name = req.name
    db.commit()
    ensure_referral_code(db, user)
    return user_payload(user)


@router.get("/api/transactions")
def my_transactions(user: User = Depends(current_user), db: Session = Depends(get_db)):
    txs = db.query(Transaction).filter(Transaction.user_id == user.id).order_by(Transaction.id.desc()).limit(100).all()
    return [{"id": t.id, "amount": t.amount, "currency": t.currency, "type": t.type, "reason": t.reason, "created_at": t.created_at.isoformat()} for t in txs]


class Topup(BaseModel):
    amount: float


@router.post("/api/wallet/topup")
def wallet_topup(req: Topup, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if req.amount <= 0:
        raise HTTPException(400, "Invalid amount")
    user.balance += req.amount
    tx = Transaction(user_id=user.id, amount=req.amount, currency="money", type="credit", reason="Wallet topup (demo)")
    db.add(tx)
    db.commit()
    return {"balance": user.balance}
