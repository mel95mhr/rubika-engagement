import os

from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel

from datetime import datetime

from database import get_db, User, Order, Service, Transaction, DiscountCode
from deps import current_user
from realtime import notify_new_order
from payment import zarinpal_enabled, request_payment

router = APIRouter(tags=["orders"])


class OrderCreate(BaseModel):
    service_id: int
    target_url: str
    quantity: int
    pay_with: str = "coins"
    city: str = ""
    region: str = ""
    discount_code: str = ""


@router.post("/api/orders")
def create_order(req: OrderCreate, user: User = Depends(current_user), db: Session = Depends(get_db), background_tasks: BackgroundTasks = None):
    svc = db.query(Service).filter(Service.id == req.service_id).first()
    if not svc or not svc.is_active:
        raise HTTPException(404, "Service not found")
    if req.quantity < 1:
        raise HTTPException(400, "Invalid quantity")
    discount = None
    code = (req.discount_code or "").strip()
    if code:
        discount = db.query(DiscountCode).filter(DiscountCode.code == code, DiscountCode.is_active == True).first()
        if not discount:
            raise HTTPException(400, "Invalid discount code")
        if discount.expires_at and discount.expires_at < datetime.utcnow():
            raise HTTPException(400, "Discount expired")
        if discount.max_uses and discount.used_count >= discount.max_uses:
            raise HTTPException(400, "Discount usage limit reached")
    cost_coins = svc.price_coins * req.quantity
    cost_money = svc.price_money * req.quantity
    if discount:
        if discount.percent:
            cost_coins = int(cost_coins * (100 - discount.percent) / 100)
            cost_money = cost_money * (100 - discount.percent) / 100
        if discount.amount_coins:
            cost_coins = max(0, cost_coins - discount.amount_coins)
    if req.pay_with == "coins":
        if user.coins < cost_coins:
            raise HTTPException(400, "Not enough coins")
        user.coins -= cost_coins
        cost_money = 0.0
    elif req.pay_with == "money":
        if user.balance < cost_money:
            raise HTTPException(400, "Not enough balance")
        user.balance -= cost_money
        cost_coins = 0
    elif req.pay_with == "online":
        if not zarinpal_enabled():
            raise HTTPException(400, "Online payment not configured")
        cost_coins = 0
    else:
        raise HTTPException(400, "Invalid pay_with")
    if discount:
        discount.used_count += 1
    status = "awaiting_payment" if req.pay_with == "online" else "pending"
    order = Order(user_id=user.id, service_id=svc.id, target_url=req.target_url, quantity=req.quantity,
                  cost_coins=cost_coins, cost_money=cost_money, city=req.city, region=req.region, discount_code=code, status=status)
    db.add(order)
    if req.pay_with in ("coins", "money"):
        tx = Transaction(user_id=user.id, amount=-(cost_coins or cost_money), currency="coin" if req.pay_with == "coins" else "money", type="debit", reason=f"Order #{order.id}")
        db.add(tx)
    db.commit()
    db.refresh(order)
    if req.pay_with == "online":
        callback = os.getenv("PAYMENT_CALLBACK_URL") or "http://localhost:8000/api/payments/zarinpal/callback"
        res = request_payment(cost_money, f"Order {order.id}", callback)
        if not res.get("ok"):
            order.status = "failed"
            order.error = str(res.get("error"))
            db.commit()
            raise HTTPException(400, str(res.get("error")))
        order.error = f"authority:{res['authority']}"
        db.commit()
        return {"id": order.id, "status": order.status, "progress": order.progress, "quantity": order.quantity, "payment_url": res["payment_url"]}
    if background_tasks is not None:
        background_tasks.add_task(notify_new_order, order.id, user.id)
    return {"id": order.id, "status": order.status, "progress": order.progress, "quantity": order.quantity}


@router.post("/api/orders/{order_id}/cancel")
def cancel_order(order_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    o = db.query(Order).filter(Order.id == order_id, Order.user_id == user.id).first()
    if not o:
        raise HTTPException(404)
    if o.status == "completed":
        raise HTTPException(400, "Cannot cancel completed order")
    if o.status == "cancelled":
        return {"ok": True}
    o.status = "cancelled"
    if o.cost_coins:
        user.coins += o.cost_coins
    if o.cost_money:
        user.balance += o.cost_money
    tx = Transaction(user_id=user.id, amount=o.cost_coins or o.cost_money, currency="coin" if o.cost_coins else "money", type="credit", reason=f"Refund order #{o.id}")
    db.add(tx)
    db.commit()
    return {"ok": True}


@router.get("/api/orders")
def my_orders(user: User = Depends(current_user), db: Session = Depends(get_db)):
    orders = db.query(Order).filter(Order.user_id == user.id).order_by(Order.id.desc()).all()
    svcs = {s.id: s for s in db.query(Service).all()}
    return [{"id": o.id, "service": svcs[o.service_id].name if o.service_id in svcs else "", "type": svcs[o.service_id].type if o.service_id in svcs else "", "target_url": o.target_url, "quantity": o.quantity, "status": o.status, "progress": o.progress, "city": o.city, "region": o.region, "discount_code": o.discount_code, "created_at": o.created_at.isoformat()} for o in orders]
