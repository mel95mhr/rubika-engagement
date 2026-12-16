from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User, AdRequest, Transaction
from deps import current_user, perm_checker

router = APIRouter(tags=["advertise"])


class AdCreate(BaseModel):
    url: str
    kind: str = "channel"
    budget_coins: int = 0


@router.post("/api/advertise")
def create_ad(req: AdCreate, user: User = Depends(current_user), db: Session = Depends(get_db)):
    if not req.url.strip():
        raise HTTPException(400, "URL required")
    if req.budget_coins and user.coins < req.budget_coins:
        raise HTTPException(400, "Not enough coins")
    if req.budget_coins:
        user.coins -= req.budget_coins
    ad = AdRequest(user_id=user.id, url=req.url.strip(), kind=req.kind, budget_coins=req.budget_coins)
    db.add(ad)
    if req.budget_coins:
        tx = Transaction(user_id=user.id, amount=-req.budget_coins, currency="coin", type="debit", reason=f"Ad request #{ad.id}")
        db.add(tx)
    db.commit()
    db.refresh(ad)
    return {"id": ad.id, "status": ad.status}


@router.get("/api/advertise/mine")
def my_ads(user: User = Depends(current_user), db: Session = Depends(get_db)):
    ads = db.query(AdRequest).filter(AdRequest.user_id == user.id).order_by(AdRequest.id.desc()).all()
    return [{"id": a.id, "url": a.url, "kind": a.kind, "budget_coins": a.budget_coins, "status": a.status, "note": a.note, "created_at": a.created_at.isoformat()} for a in ads]


@router.get("/api/admin/advertise")
def admin_ads(admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    ads = db.query(AdRequest).order_by(AdRequest.id.desc()).all()
    users = {u.id: u for u in db.query(User).all()}
    return [{"id": a.id, "user": users[a.user_id].phone if a.user_id in users else "", "url": a.url, "kind": a.kind, "budget_coins": a.budget_coins, "status": a.status, "note": a.note, "created_at": a.created_at.isoformat()} for a in ads]


class AdStatusUpdate(BaseModel):
    status: str
    note: str = ""


@router.post("/api/admin/advertise/{ad_id}/status")
def admin_ad_status(ad_id: int, req: AdStatusUpdate, admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    a = db.query(AdRequest).filter(AdRequest.id == ad_id).first()
    if not a:
        raise HTTPException(404)
    a.status = req.status
    a.note = req.note
    if req.status == "rejected" and a.budget_coins:
        u = db.query(User).filter(User.id == a.user_id).first()
        if u:
            u.coins += a.budget_coins
            db.add(Transaction(user_id=u.id, amount=a.budget_coins, currency="coin", type="credit", reason=f"Ad refund #{a.id}"))
            a.budget_coins = 0
    db.commit()
    return {"ok": True}
