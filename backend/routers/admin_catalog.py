from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User, BotAccount, Service, PoolItem, Banner
from deps import perm_checker

router = APIRouter(prefix="/api/admin", tags=["admin"])


# bots
@router.get("/bots")
def admin_bots(admin: User = Depends(perm_checker("bots")), db: Session = Depends(get_db)):
    bots = db.query(BotAccount).all()
    return [{"id": b.id, "label": b.label, "status": b.status, "proxy": b.proxy, "success_count": b.success_count, "fail_count": b.fail_count} for b in bots]


class BotCreate(BaseModel):
    label: str
    proxy: str = ""


@router.post("/bots")
def create_bot(req: BotCreate, admin: User = Depends(perm_checker("bots")), db: Session = Depends(get_db)):
    b = BotAccount(label=req.label, proxy=req.proxy)
    db.add(b)
    db.commit()
    db.refresh(b)
    return {"id": b.id}


@router.delete("/bots/{bot_id}")
def delete_bot(bot_id: int, admin: User = Depends(perm_checker("bots")), db: Session = Depends(get_db)):
    b = db.query(BotAccount).filter(BotAccount.id == bot_id).first()
    if not b:
        raise HTTPException(404)
    db.delete(b)
    db.commit()
    return {"ok": True}


@router.post("/bots/{bot_id}/status")
def bot_status(bot_id: int, status: str, admin: User = Depends(perm_checker("bots")), db: Session = Depends(get_db)):
    b = db.query(BotAccount).filter(BotAccount.id == bot_id).first()
    if not b:
        raise HTTPException(404)
    b.status = status
    db.commit()
    return {"ok": True}


# services
@router.get("/services")
def admin_services(admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    svcs = db.query(Service).all()
    return [{"id": s.id, "name": s.name, "type": s.type, "price_coins": s.price_coins, "price_money": s.price_money, "is_active": s.is_active, "description": s.description} for s in svcs]


class ServiceUpdate(BaseModel):
    name: str = None
    type: str = None
    price_coins: int = None
    price_money: float = None
    is_active: bool = None
    description: str = None


@router.put("/services/{svc_id}")
def update_service(svc_id: int, req: ServiceUpdate, admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    s = db.query(Service).filter(Service.id == svc_id).first()
    if not s:
        raise HTTPException(404)
    for k, v in req.dict().items():
        if v is not None:
            setattr(s, k, v)
    db.commit()
    return {"ok": True}


@router.delete("/services/{svc_id}")
def delete_service(svc_id: int, admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    s = db.query(Service).filter(Service.id == svc_id).first()
    if not s:
        raise HTTPException(404)
    db.delete(s)
    db.commit()
    return {"ok": True}


@router.post("/services")
def create_service(req: ServiceUpdate, admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    s = Service(name=req.name or "New", type=req.type or "channel_member", price_coins=req.price_coins or 0, price_money=req.price_money or 0.0, is_active=True if req.is_active is None else req.is_active, description=req.description or "")
    db.add(s)
    db.commit()
    db.refresh(s)
    return {"id": s.id}


# pool
@router.get("/pool")
def admin_pool(admin: User = Depends(perm_checker("pool")), db: Session = Depends(get_db)):
    items = db.query(PoolItem).all()
    return [{"id": p.id, "url": p.url, "reward_coins": p.reward_coins, "is_active": p.is_active} for p in items]


class PoolCreate(BaseModel):
    url: str
    reward_coins: int = 5


@router.post("/pool")
def create_pool(req: PoolCreate, admin: User = Depends(perm_checker("pool")), db: Session = Depends(get_db)):
    p = PoolItem(url=req.url, reward_coins=req.reward_coins)
    db.add(p)
    db.commit()
    db.refresh(p)
    return {"id": p.id}


@router.delete("/pool/{item_id}")
def delete_pool(item_id: int, admin: User = Depends(perm_checker("pool")), db: Session = Depends(get_db)):
    p = db.query(PoolItem).filter(PoolItem.id == item_id).first()
    if not p:
        raise HTTPException(404)
    db.delete(p)
    db.commit()
    return {"ok": True}


@router.post("/pool/{item_id}/toggle")
def toggle_pool(item_id: int, admin: User = Depends(perm_checker("pool")), db: Session = Depends(get_db)):
    p = db.query(PoolItem).filter(PoolItem.id == item_id).first()
    if not p:
        raise HTTPException(404)
    p.is_active = not p.is_active
    db.commit()
    return {"is_active": p.is_active}


# banners
@router.get("/banners")
def admin_banners(admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    items = db.query(Banner).order_by(Banner.sort_order, Banner.id.desc()).all()
    return [{"id": b.id, "title": b.title, "image_url": b.image_url, "link": b.link, "placement": b.placement, "is_active": b.is_active, "sort_order": b.sort_order} for b in items]


class BannerCreate(BaseModel):
    title: str = ""
    image_url: str = ""
    link: str = ""
    placement: str = "home"
    is_active: bool = True
    sort_order: int = 0


@router.post("/banners")
def create_banner(req: BannerCreate, admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    b = Banner(title=req.title, image_url=req.image_url, link=req.link, placement=req.placement, is_active=req.is_active, sort_order=req.sort_order)
    db.add(b)
    db.commit()
    db.refresh(b)
    return {"id": b.id}


class BannerUpdate(BaseModel):
    title: str = None
    image_url: str = None
    link: str = None
    placement: str = None
    is_active: bool = None
    sort_order: int = None


@router.put("/banners/{bid}")
def update_banner(bid: int, req: BannerUpdate, admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    b = db.query(Banner).filter(Banner.id == bid).first()
    if not b:
        raise HTTPException(404)
    for k, v in req.dict().items():
        if v is not None:
            setattr(b, k, v)
    db.commit()
    return {"ok": True}


@router.delete("/banners/{bid}")
def delete_banner(bid: int, admin: User = Depends(perm_checker("services")), db: Session = Depends(get_db)):
    b = db.query(Banner).filter(Banner.id == bid).first()
    if not b:
        raise HTTPException(404)
    db.delete(b)
    db.commit()
    return {"ok": True}