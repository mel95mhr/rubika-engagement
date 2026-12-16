from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User, Referral
from deps import current_user, user_payload, perm_checker
from auth import ensure_referral_code, apply_referral_code

router = APIRouter(tags=["referrals"])


@router.get("/api/referral/stats")
def referral_stats(user: User = Depends(current_user), db: Session = Depends(get_db)):
    ensure_referral_code(db, user)
    invited = db.query(Referral).filter(Referral.inviter_id == user.id).all()
    return {"code": user.referral_code, "invited_count": len(invited), "coins_earned": sum(r.reward_coins for r in invited)}


class ReferralApply(BaseModel):
    code: str


@router.post("/api/referral/apply")
def referral_apply(req: ReferralApply, user: User = Depends(current_user), db: Session = Depends(get_db)):
    ok = apply_referral_code(db, user, req.code)
    if not ok:
        raise HTTPException(400, "Invalid or already used code")
    db.refresh(user)
    return {"ok": True, "coins": user.coins}


@router.get("/api/admin/referrals")
def admin_referrals(admin: User = Depends(perm_checker("referrals")), db: Session = Depends(get_db)):
    refs = db.query(Referral).order_by(Referral.id.desc()).all()
    users = {u.id: u for u in db.query(User).all()}
    return [{"id": r.id, "inviter": users[r.inviter_id].phone if r.inviter_id in users else "", "invitee": users[r.invitee_id].phone if r.invitee_id in users else "", "code": r.code, "reward_coins": r.reward_coins, "created_at": r.created_at.isoformat()} for r in refs]
