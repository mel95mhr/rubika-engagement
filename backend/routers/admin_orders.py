from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func
import io, csv

from database import get_db, User, Order, BotAccount, Service
from deps import perm_checker

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/orders")
def admin_orders(admin: User = Depends(perm_checker("orders")), db: Session = Depends(get_db)):
    orders = db.query(Order).order_by(Order.id.desc()).all()
    users = {u.id: u for u in db.query(User).all()}
    svcs = {s.id: s for s in db.query(Service).all()}
    return [{"id": o.id, "user": users[o.user_id].phone if o.user_id in users else "", "service": svcs[o.service_id].name if o.service_id in svcs else "", "target_url": o.target_url, "quantity": o.quantity, "status": o.status, "progress": o.progress, "cost_coins": o.cost_coins, "cost_money": o.cost_money, "city": o.city, "region": o.region, "discount_code": o.discount_code, "created_at": o.created_at.isoformat()} for o in orders]


@router.get("/reports/daily")
def daily_report(admin: User = Depends(perm_checker("reports")), db: Session = Depends(get_db)):
    rows = db.query(
        func.date(Order.created_at).label("day"),
        func.count(Order.id).label("orders"),
        func.coalesce(func.sum(Order.cost_coins), 0).label("coins"),
        func.coalesce(func.sum(Order.cost_money), 0).label("money"),
    ).group_by(func.date(Order.created_at)).order_by(func.date(Order.created_at)).all()
    return [{"day": str(r.day), "orders": r.orders, "coins": r.coins, "money": r.money} for r in rows]


@router.get("/orders/export")
def export_orders(admin: User = Depends(perm_checker("reports")), db: Session = Depends(get_db)):
    orders = db.query(Order).order_by(Order.id.desc()).all()
    users = {u.id: u for u in db.query(User).all()}
    svcs = {s.id: s for s in db.query(Service).all()}
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["id", "user", "service", "quantity", "progress", "status", "cost_coins", "cost_money", "created_at"])
    for o in orders:
        w.writerow([o.id, users[o.user_id].phone if o.user_id in users else "", svcs[o.service_id].name if o.service_id in svcs else "", o.quantity, o.progress, o.status, o.cost_coins, o.cost_money, o.created_at.isoformat()])
    buf.seek(0)
    return StreamingResponse(iter([buf.getvalue()]), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=orders.csv"})


@router.get("/stats")
def admin_stats(admin: User = Depends(perm_checker("dashboard")), db: Session = Depends(get_db)):
    total_users = db.query(User).count()
    total_orders = db.query(Order).count()
    completed = db.query(Order).filter(Order.status == "completed").count()
    revenue_coins = db.query(func.coalesce(func.sum(Order.cost_coins), 0)).scalar()
    revenue_money = db.query(func.coalesce(func.sum(Order.cost_money), 0)).scalar()
    active_bots = db.query(BotAccount).filter(BotAccount.status == "active").count()
    return {"total_users": total_users, "total_orders": total_orders, "completed_orders": completed, "revenue_coins": revenue_coins, "revenue_money": revenue_money, "active_bots": active_bots}
