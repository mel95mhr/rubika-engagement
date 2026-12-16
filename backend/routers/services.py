from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from database import get_db, Service

router = APIRouter(tags=["services"])


@router.get("/api/services")
def list_services(db: Session = Depends(get_db)):
    svcs = db.query(Service).filter(Service.is_active == True).all()
    return [{"id": s.id, "name": s.name, "type": s.type, "price_coins": s.price_coins, "price_money": s.price_money, "description": s.description} for s in svcs]
