import os

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User, Order, Transaction
from deps import current_user
from payment import request_payment, verify_payment

router = APIRouter(tags=["payments"])


class PaymentRequest(BaseModel):
    order_id: int
    callback_url: str = None


@router.post("/api/payments/zarinpal/request")
def zarinpal_request(req: PaymentRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    order = db.query(Order).filter(Order.id == req.order_id, Order.user_id == user.id).first()
    if not order:
        raise HTTPException(404, "Order not found")
    if order.status not in ("awaiting_payment", "pending"):
        raise HTTPException(400, "Order not payable")
    callback = req.callback_url or os.getenv("PAYMENT_CALLBACK_URL") or "http://localhost:8000/api/payments/zarinpal/callback"
    res = request_payment(order.cost_money or 0, f"Order {order.id}", callback)
    if not res.get("ok"):
        raise HTTPException(400, str(res.get("error")))
    order.error = f"authority:{res['authority']}"
    db.commit()
    return {"payment_url": res["payment_url"], "authority": res["authority"]}


@router.get("/api/payments/zarinpal/callback")
def zarinpal_callback(Authority: str = None, Status: str = None, db: Session = Depends(get_db)):
    if not Authority or Status != "OK":
        return RedirectResponse(url="/?payment=failed")
    order = db.query(Order).filter(Order.error.like(f"%authority:{Authority}%")).first()
    if not order:
        return RedirectResponse(url="/?payment=notfound")
    amount_toman = order.cost_money or 0
    res = verify_payment(Authority, amount_toman)
    if res.get("ok"):
        order.status = "pending"
        order.error = f"ref:{res.get('ref_id')}"
        tx = Transaction(user_id=order.user_id, amount=-amount_toman, currency="money", type="debit", reason=f"Payment order #{order.id} ref {res.get('ref_id')}")
        db.add(tx)
        db.commit()
        return RedirectResponse(url=f"/orders?payment=success&order={order.id}")
    order.status = "failed"
    order.error = str(res.get("error"))
    db.commit()
    return RedirectResponse(url="/?payment=failed")
