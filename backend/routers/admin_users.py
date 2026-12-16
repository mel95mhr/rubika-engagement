from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User, Transaction
from deps import perm_checker, user_perms_list, PERMISSIONS, PERM_KEYS

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/users")
def admin_users(admin: User = Depends(perm_checker("users")), db: Session = Depends(get_db)):
    users = db.query(User).all()
    return [{"id": u.id, "phone": u.phone, "name": u.name, "coins": u.coins, "balance": u.balance, "is_admin": u.is_admin, "is_blocked": u.is_blocked, "permissions": user_perms_list(u), "created_at": u.created_at.isoformat()} for u in users]


class BalanceAdjust(BaseModel):
    user_id: int
    coins: int = 0
    balance: float = 0.0


@router.post("/adjust-balance")
def adjust_balance(req: BalanceAdjust, admin: User = Depends(perm_checker("users")), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == req.user_id).first()
    if not u:
        raise HTTPException(404)
    u.coins += req.coins
    u.balance += req.balance
    tx = Transaction(user_id=u.id, amount=req.coins or req.balance, currency="coin" if req.coins else "money", type="credit", reason="Admin adjust")
    db.add(tx)
    db.commit()
    return {"ok": True}


@router.post("/block-user")
def block_user(user_id: int, admin: User = Depends(perm_checker("users")), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(404)
    u.is_blocked = not u.is_blocked
    db.commit()
    return {"blocked": u.is_blocked}


@router.get("/permissions")
def list_permissions(admin: User = Depends(perm_checker("permissions"))):
    return [{"key": k, "label": l} for k, l in PERMISSIONS]


@router.get("/user-permissions")
def get_user_permissions(user_id: int, admin: User = Depends(perm_checker("permissions")), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == user_id).first()
    if not u:
        raise HTTPException(404)
    return {"user_id": u.id, "is_admin": u.is_admin, "permissions": user_perms_list(u)}


class PermSet(BaseModel):
    user_id: int
    permissions: list[str] = []


@router.post("/user-permissions")
def set_user_permissions(req: PermSet, admin: User = Depends(perm_checker("permissions")), db: Session = Depends(get_db)):
    u = db.query(User).filter(User.id == req.user_id).first()
    if not u:
        raise HTTPException(404)
    if u.is_admin:
        raise HTTPException(400, "Cannot modify super admin")
    granter_perms = set(PERM_KEYS) if admin.is_admin else set(user_perms_list(admin))
    cleaned = [p for p in req.permissions if p in PERM_KEYS and p in granter_perms]
    u.permissions = ",".join(cleaned)
    db.commit()
    return {"ok": True, "permissions": cleaned}
