import os

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel

from database import get_db, User
from auth import create_access_token, send_otp, verify_otp, get_or_create_user, apply_referral_code, ensure_referral_code, OtpError
from deps import user_payload

router = APIRouter(prefix="/api/auth", tags=["auth"])


class OtpRequest(BaseModel):
    phone: str


class OtpVerify(BaseModel):
    phone: str
    code: str
    referral_code: str = None


class AdminLogin(BaseModel):
    username: str
    password: str


@router.post("/request-otp")
def request_otp(req: OtpRequest, db: Session = Depends(get_db)):
    try:
        code = send_otp(db, req.phone)
    except OtpError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail, headers=e.headers)
    result = {"message": "OTP sent"}
    # Demo mode only: return the code so login works before SMS is configured.
    if os.getenv("OTP_DEMO_CODE") == "1":
        result["dev_code"] = code
    return result


@router.post("/verify-otp")
def verify_otp_endpoint(req: OtpVerify, db: Session = Depends(get_db)):
    try:
        verify_otp(db, req.phone, req.code)
    except OtpError as e:
        raise HTTPException(status_code=e.status_code, detail=e.detail, headers=e.headers)
    user = get_or_create_user(db, req.phone)
    if getattr(req, "referral_code", None):
        apply_referral_code(db, user, req.referral_code)
    db.refresh(user)
    ensure_referral_code(db, user)
    token = create_access_token({"user_id": user.id, "is_admin": user.is_admin})
    return {"access_token": token, "user": user_payload(user)}


@router.post("/admin-login")
def admin_login(req: AdminLogin, db: Session = Depends(get_db)):
    expected_user = os.getenv("ADMIN_USERNAME", "admin")
    expected_pass = os.getenv("ADMIN_PASSWORD", "admin123")
    if req.username != expected_user or req.password != expected_pass:
        raise HTTPException(status_code=401, detail="نام کاربری یا رمز عبور اشتباه است.")
    admin = db.query(User).filter(User.is_admin == True).first()
    if not admin:
        admin = User(phone="09120000000", name="مدیر", is_admin=True, coins=100000, balance=1000000)
        db.add(admin)
        db.commit()
        db.refresh(admin)
    from auth import ensure_referral_code
    ensure_referral_code(db, admin)
    token = create_access_token({"user_id": admin.id, "is_admin": True})
    from deps import user_payload
    return {"access_token": token, "user": user_payload(admin)}