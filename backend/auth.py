import os
import hmac
import json as _json
import random
import secrets
import string
import urllib.request
import urllib.parse
from datetime import datetime, timedelta
from jose import JWTError, jwt
from sqlalchemy.orm import Session
from database import User, OtpCode, OtpAttempt, Referral, Transaction, Notification

SECRET_KEY = os.getenv("SECRET_KEY", "change-me-in-production-super-secret")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7


def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def verify_token(token: str):
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        return payload
    except JWTError:
        return None


def generate_otp() -> str:
    return "".join(random.choices(string.digits, k=6))


OTP_TTL_MINUTES = int(os.getenv("OTP_TTL_MINUTES", "5"))
OTP_COOLDOWN_SECONDS = int(os.getenv("OTP_COOLDOWN_SECONDS", "60"))
OTP_MAX_PER_HOUR = int(os.getenv("OTP_MAX_PER_HOUR", "5"))
OTP_MAX_FAILS = int(os.getenv("OTP_MAX_FAILS", "5"))
OTP_FAIL_WINDOW_MINUTES = int(os.getenv("OTP_FAIL_WINDOW_MINUTES", "15"))


class OtpError(Exception):
    status_code = 400

    def __init__(self, detail: str, status_code: int = None, retry_after: int = None):
        super().__init__(detail)
        self.detail = detail
        if status_code is not None:
            self.status_code = status_code
        self.headers = {"Retry-After": str(retry_after)} if retry_after else None


class OtpRateLimited(OtpError):
    status_code = 429


class OtpInvalid(OtpError):
    status_code = 400


class OtpDeliveryError(OtpError):
    status_code = 503


def _is_exempt(phone: str) -> bool:
    exempt = {p.strip() for p in os.getenv("OTP_EXEMPT_PHONES", "").split(",") if p.strip()}
    return phone in exempt


def _check_send_rate(db: Session, phone: str) -> None:
    if _is_exempt(phone):
        return
    now = datetime.utcnow()
    latest = db.query(OtpCode).filter(OtpCode.phone == phone).order_by(OtpCode.id.desc()).first()
    if latest and latest.created_at:
        elapsed = (now - latest.created_at).total_seconds()
        if elapsed < OTP_COOLDOWN_SECONDS:
            wait = max(1, int(OTP_COOLDOWN_SECONDS - elapsed) + 1)
            raise OtpRateLimited("لطفا کمی بعد دوباره درخواست کد کنید.", retry_after=wait)
    count = db.query(OtpCode).filter(
        OtpCode.phone == phone, OtpCode.created_at >= now - timedelta(hours=1)
    ).count()
    if count >= OTP_MAX_PER_HOUR:
        raise OtpRateLimited("تعداد درخواست کد زیاد بود. بعدا تلاش کنید.", retry_after=3600)


def send_otp(db: Session, phone: str) -> str:
    _check_send_rate(db, phone)
    code = generate_otp()
    expires = datetime.utcnow() + timedelta(minutes=OTP_TTL_MINUTES)
    otp = OtpCode(phone=phone, code=code, expires_at=expires)
    db.add(otp)
    db.commit()
    provider = os.getenv("SMS_PROVIDER", "generic").lower()
    configured = False
    try:
        if provider == "kavenegar":
            api_key = os.getenv("KAVENEGAR_API_KEY")
            template = os.getenv("KAVENEGAR_TEMPLATE")
            if api_key:
                configured = True
                if template:
                    url = f"https://api.kavenegar.com/v1/{api_key}/verify/lookup.json"
                    data = urllib.parse.urlencode({"receptor": phone, "token": code, "template": template}).encode()
                else:
                    url = f"https://api.kavenegar.com/v1/{api_key}/sms/send.json"
                    data = urllib.parse.urlencode({"receptor": phone, "message": f"Your code: {code}"}).encode()
                req = urllib.request.Request(url, data=data, method="POST")
                urllib.request.urlopen(req, timeout=10)
                return code
        sms_url = os.getenv("SMS_GATEWAY_URL")
        if sms_url:
            configured = True
            method = os.getenv("SMS_GATEWAY_METHOD", "GET").upper()
            if method == "POST":
                body = os.getenv("SMS_GATEWAY_BODY")
                if body:
                    payload_str = body.format(phone=phone, code=code)
                    try:
                        data = _json.loads(payload_str)
                        data = _json.dumps(data).encode()
                    except Exception:
                        data = payload_str.encode()
                else:
                    data = _json.dumps({"phone": phone, "code": code}).encode()
                req = urllib.request.Request(sms_url, data=data, method="POST")
                req.add_header("Content-Type", "application/json")
                headers_raw = os.getenv("SMS_GATEWAY_HEADERS")
                if headers_raw:
                    try:
                        for k, v in _json.loads(headers_raw).items():
                            req.add_header(k, v)
                    except Exception:
                        pass
                urllib.request.urlopen(req, timeout=5)
            else:
                urllib.request.urlopen(f"{sms_url}?phone={phone}&code={code}", timeout=5)
            return code
    except Exception as e:
        print("sms send failed", e)
        if configured:
            raise OtpDeliveryError("ارسال پیامک ناموفق بود.")
    if os.getenv("OTP_DEMO_CODE") == "1":
        print(f"[OTP demo] {phone}: {code}")
        return code
    raise OtpDeliveryError("سرویس پیامک تنظیم نشده است.")


def verify_otp(db: Session, phone: str, code: str) -> bool:
    now = datetime.utcnow()
    if not _is_exempt(phone):
        fails = db.query(OtpAttempt).filter(
            OtpAttempt.phone == phone,
            OtpAttempt.success == False,
            OtpAttempt.created_at >= now - timedelta(minutes=OTP_FAIL_WINDOW_MINUTES),
        ).count()
        if fails >= OTP_MAX_FAILS:
            raise OtpRateLimited("تعداد تلاش‌های ناموفق زیاد بود. بعدا تلاش کنید.", retry_after=OTP_FAIL_WINDOW_MINUTES * 60)
    otp = db.query(OtpCode).filter(
        OtpCode.phone == phone, OtpCode.used == False
    ).order_by(OtpCode.id.desc()).first()
    code = (code or "").strip()
    ok = bool(otp and hmac.compare_digest(otp.code, code) and otp.expires_at >= now)
    if not ok:
        db.add(OtpAttempt(phone=phone, success=False))
        db.commit()
        raise OtpInvalid("کد وارد شده اشتباه یا منقضی شده است.")
    otp.used = True
    db.query(OtpAttempt).filter(OtpAttempt.phone == phone, OtpAttempt.success == False).delete()
    db.add(OtpAttempt(phone=phone, success=True))
    db.commit()
    return True


def ensure_referral_code(db: Session, user: User) -> str:
    if user.referral_code:
        return user.referral_code
    for _ in range(10):
        code = "REF" + str(user.id) + secrets.token_hex(3).upper()
        if not db.query(User).filter(User.referral_code == code).first():
            user.referral_code = code
            db.commit()
            return code
    code = "REF" + str(user.id) + secrets.token_hex(6).upper()
    user.referral_code = code
    db.commit()
    return code


def apply_referral_code(db: Session, user: User, code: str) -> bool:
    code = (code or "").strip()
    if not code or user.referred_by_id:
        return False
    inviter = db.query(User).filter(User.referral_code == code).first()
    if not inviter or inviter.id == user.id:
        return False
    user.referred_by_id = inviter.id
    inviter.coins += 50
    user.coins += 20
    db.add(Referral(inviter_id=inviter.id, invitee_id=user.id, code=code, reward_coins=50))
    tx1 = Transaction(user_id=inviter.id, amount=50, currency="coin", type="credit", reason=f"Referral reward (invite #{user.id})")
    tx2 = Transaction(user_id=user.id, amount=20, currency="coin", type="credit", reason="Referral bonus")
    db.add(tx1); db.add(tx2)
    db.commit()
    return True


def get_or_create_user(db: Session, phone: str) -> User:
    user = db.query(User).filter(User.phone == phone).first()
    is_new = False
    if not user:
        user = User(phone=phone)
        db.add(user)
        db.commit()
        db.refresh(user)
        is_new = True
    ensure_referral_code(db, user)
    if is_new:
        try:
            db.add(Notification(user_id=user.id, title="خوش آمدید", message="به عضو بگیر روبیکا خوش آمدید! برای شروع، خدمات را مشاهده کنید.", type="success"))
            db.commit()
        except Exception:
            pass
    return user
