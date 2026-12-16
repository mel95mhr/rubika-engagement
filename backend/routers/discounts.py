from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import datetime

from database import get_db, User, DiscountCode
from deps import perm_checker

router = APIRouter(tags=["discounts"])


class DiscountCreate(BaseModel):
    code: str
    percent: int = 0
    amount_coins: int = 0
    max_uses: int = 0
    expires_at: str = None


@router.get("/api/admin/discount-codes")
def list_discounts(admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    items = db.query(DiscountCode).order_by(DiscountCode.id.desc()).all()
    return [{"id": d.id, "code": d.code, "percent": d.percent, "amount_coins": d.amount_coins, "max_uses": d.max_uses, "used_count": d.used_count, "expires_at": d.expires_at.isoformat() if d.expires_at else None, "is_active": d.is_active} for d in items]


@router.post("/api/admin/discount-codes")
def create_discount(req: DiscountCreate, admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    if db.query(DiscountCode).filter(DiscountCode.code == req.code).first():
        raise HTTPException(400, "Code exists")
    exp = None
    if req.expires_at:
        try:
            exp = datetime.fromisoformat(req.expires_at)
        except Exception:
            pass
    d = DiscountCode(code=req.code, percent=req.percent, amount_coins=req.amount_coins, max_uses=req.max_uses, expires_at=exp)
    db.add(d)
    db.commit()
    db.refresh(d)
    return {"id": d.id}


@router.post("/api/admin/discount-codes/{dc_id}/toggle")
def toggle_discount(dc_id: int, admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    d = db.query(DiscountCode).filter(DiscountCode.id == dc_id).first()
    if not d:
        raise HTTPException(404)
    d.is_active = not d.is_active
    db.commit()
    return {"is_active": d.is_active}
