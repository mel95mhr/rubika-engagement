from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User, Service, FeatureFlag, AlgorithmSetting

router = APIRouter(prefix="/api/admin", tags=["admin"])


class CommandReq(BaseModel):
    command: str


def _norm(s):
    return (s or "").strip().lower()


@router.post("/command")
def run_command(req: CommandReq, admin: User = Depends(perm_checker("bots")), db: Session = Depends(get_db)):
    cmd = _norm(req.command)
    if not cmd:
        raise HTTPException(400, "دستور خالی است")
    if cmd in ("status", "وضعیت", "وضعیت سیستم"):
        flags = [{"key": f.key, "is_active": f.is_active} for f in db.query(FeatureFlag).all()]
        settings = [{"key": s.key, "value": s.value} for s in db.query(AlgorithmSetting).all()]
        svcs = [{"id": s.id, "name": s.name, "is_active": s.is_active} for s in db.query(Service).all()]
        return {"ok": True, "message": "وضعیت سیستم", "result": {"flags": flags, "settings": settings, "services": svcs}}

    if cmd in ("enable all", "فعال همه", "فعال کردن همه", "فعال سازی همه"):
        for f in db.query(FeatureFlag).all():
            f.is_active = True
        db.commit()
        return {"ok": True, "message": "همه بخش‌ها فعال شدند."}
    if cmd in ("disable all", "غیرفعال همه", "غیرفعال کردن همه"):
        for f in db.query(FeatureFlag).all():
            f.is_active = False
        db.commit()
        return {"ok": True, "message": "همه بخش‌ها غیرفعال شدند."}

    parts = cmd.split()
    verbs_enable = {"enable", "activate", "فعال", "فعال کردن", "فعال‌کردن", "روشن"}
    verbs_disable = {"disable", "deactivate", "غیرفعال", "غیرفعال کردن", "خاموش"}
    verb = parts[0] if parts else ""
    verb2 = " ".join(parts[:2]) if len(parts) >= 2 else verb

    if verb in ("set", "تنظیم", "set-value") or verb2 in ("تنظیم کن",):
        if verb2 in ("تنظیم کن",):
            rest = parts[2:]
        else:
            rest = parts[1:]
        if len(rest) < 2:
            raise HTTPException(400, "فرمت: تنظیم <کلید> <مقدار>")
        key = rest[0]
        value = " ".join(rest[1:])
        s = db.query(AlgorithmSetting).filter(AlgorithmSetting.key == key).first()
        if s:
            s.value = value
            s.updated_at = datetime.utcnow()
            db.commit()
            return {"ok": True, "message": f"تنظیم {key} = {value}"}
        f = db.query(FeatureFlag).filter(FeatureFlag.key == key).first()
        if f:
            f.is_active = value.lower() in ("1", "true", "on", "فعال", "yes")
            f.updated_at = datetime.utcnow()
            db.commit()
            return {"ok": True, "message": f"پرچم {key} = {f.is_active}"}
        raise HTTPException(404, f"کلید {key} یافت نشد")

    is_enable = verb in verbs_enable or verb2 in verbs_enable
    is_disable = verb in verbs_disable or verb2 in verbs_disable

    target = None
    idx = None
    for i, p in enumerate(parts):
        if p in ("service", "خدمت", "services", "خدمات"):
            target = "service"
            if i + 1 < len(parts):
                try:
                    idx = int(parts[i + 1])
                except ValueError:
                    pass
            break
        if p in ("flag", "بخش", "feature"):
            target = "flag"
            if i + 1 < len(parts):
                idx = parts[i + 1]
            break
        if p in ("pool", "استخر"):
            target = "pool"
            if i + 1 < len(parts):
                try:
                    idx = int(parts[i + 1])
                except ValueError:
                    pass
            break

    if target == "service" and idx is not None:
        s = db.query(Service).filter(Service.id == idx).first()
        if not s:
            raise HTTPException(404, "خدمت یافت نشد")
        if is_enable:
            s.is_active = True
        elif is_disable:
            s.is_active = False
        else:
            raise HTTPException(400, "فعل فعال/غیرفعال مشخص نشده")
        db.commit()
        return {"ok": True, "message": f"خدمت #{s.id} ({s.name}) {'فعال' if s.is_active else 'غیرفعال'} شد."}

    if target == "pool" and idx is not None:
        from database import PoolItem
        p = db.query(PoolItem).filter(PoolItem.id == idx).first()
        if not p:
            raise HTTPException(404, "آیتم استخر یافت نشد")
        if is_enable:
            p.is_active = True
        elif is_disable:
            p.is_active = False
        else:
            raise HTTPException(400, "فعل فعال/غیرفعال مشخص نشده")
        db.commit()
        return {"ok": True, "message": f"آیتم استخر #{p.id} {'فعال' if p.is_active else 'غیرفعال'} شد."}

    if target == "flag" and idx is not None:
        f = db.query(FeatureFlag).filter(FeatureFlag.key == idx).first()
        if not f:
            raise HTTPException(404, "بخش یافت نشد")
        if is_enable:
            f.is_active = True
        elif is_disable:
            f.is_active = False
        else:
            raise HTTPException(400, "فعل فعال/غیرفعال مشخص نشده")
        f.updated_at = datetime.utcnow()
        db.commit()
        return {"ok": True, "message": f"بخش {f.key} {'فعال' if f.is_active else 'غیرفعال'} شد."}

    if len(parts) == 2 and (is_enable or is_disable):
        key = parts[1]
        f = db.query(FeatureFlag).filter(FeatureFlag.key == key).first()
        if f:
            f.is_active = bool(is_enable)
            f.updated_at = datetime.utcnow()
            db.commit()
            return {"ok": True, "message": f"بخش {f.key} {'فعال' if f.is_active else 'غیرفعال'} شد."}
        s = db.query(AlgorithmSetting).filter(AlgorithmSetting.key == key).first()
        if s:
            return {"ok": True, "message": f"{s.key} = {s.value}"}

    raise HTTPException(400, "دستور نامفهوم. مثال‌ها: 'فعال shop', 'غیرفعال خدمت 2', 'تنظیم delay_min 1.5', 'فعال همه', 'وضعیت'")