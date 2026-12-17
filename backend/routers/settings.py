from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User, AlgorithmSetting, FeatureFlag
from deps import perm_checker

router = APIRouter(tags=["settings"])


@router.get("/api/admin/settings")
def get_settings(admin: User = Depends(perm_checker("bots")), db: Session = Depends(get_db)):
    items = db.query(AlgorithmSetting).all()
    return [{"key": s.key, "value": s.value, "description": s.description} for s in items]


class SettingUpdate(BaseModel):
    value: str


@router.put("/api/admin/settings/{key}")
def update_setting(key: str, req: SettingUpdate, admin: User = Depends(perm_checker("bots")), db: Session = Depends(get_db)):
    s = db.query(AlgorithmSetting).filter(AlgorithmSetting.key == key).first()
    if not s:
        raise HTTPException(404)
    s.value = req.value
    s.updated_at = datetime.utcnow()
    db.commit()
    return {"ok": True}


@router.get("/api/feature-flags")
def public_flags(db: Session = Depends(get_db)):
    items = db.query(FeatureFlag).all()
    return [{"key": f.key, "label": f.label, "is_active": f.is_active} for f in items]


@router.get("/api/admin/feature-flags")
def admin_flags(admin: User = Depends(perm_checker("bots")), db: Session = Depends(get_db)):
    items = db.query(FeatureFlag).all()
    return [{"key": f.key, "label": f.label, "is_active": f.is_active} for f in items]


class FlagUpdate(BaseModel):
    is_active: bool


@router.put("/api/admin/feature-flags/{key}")
def update_flag(key: str, req: FlagUpdate, admin: User = Depends(perm_checker("bots")), db: Session = Depends(get_db)):
    f = db.query(FeatureFlag).filter(FeatureFlag.key == key).first()
    if not f:
        raise HTTPException(404)
    f.is_active = req.is_active
    f.updated_at = datetime.utcnow()
    db.commit()
    return {"ok": True, "is_active": f.is_active}