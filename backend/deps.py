from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session

from database import get_db, User
from auth import verify_token, ensure_referral_code

PERMISSIONS = [
    ("dashboard", "داشبورد"),
    ("users", "کاربران"),
    ("orders", "سفارشات"),
    ("bots", "بات‌ها"),
    ("services", "خدمات"),
    ("pool", "استخر"),
    ("reports", "گزارشات"),
    ("referrals", "دعوت‌ها"),
    ("permissions", "دسترسی‌ها"),
]
PERM_KEYS = [p[0] for p in PERMISSIONS]

security = HTTPBearer(auto_error=False)


def current_user(creds: HTTPAuthorizationCredentials = Depends(security), db: Session = Depends(get_db)):
    if not creds:
        raise HTTPException(status_code=401, detail="Not authenticated")
    payload = verify_token(creds.credentials)
    if not payload:
        raise HTTPException(status_code=401, detail="Invalid token")
    user = db.query(User).filter(User.id == payload.get("user_id")).first()
    if not user or user.is_blocked:
        raise HTTPException(status_code=401, detail="User not found or blocked")
    return user


def has_perm(user: User, key: str) -> bool:
    return user.is_admin or key in user_perms_list(user)


def user_perms_list(user: User):
    if user.is_admin:
        return list(PERM_KEYS)
    return [x.strip() for x in (user.permissions or "").split(",") if x.strip()]


def perm_checker(perm: str):
    def check(user: User = Depends(current_user)):
        if not has_perm(user, perm):
            raise HTTPException(status_code=403, detail="Forbidden")
        return user
    return check


def user_payload(user: User):
    return {
        "id": user.id, "phone": user.phone, "name": user.name, "coins": user.coins,
        "balance": user.balance, "is_admin": user.is_admin,
        "permissions": user_perms_list(user), "referral_code": user.referral_code,
        "referred_by_id": user.referred_by_id,
    }
