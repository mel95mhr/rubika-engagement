import os
import json as _json
import urllib.request
import urllib.parse


def zarinpal_enabled() -> bool:
    return bool(os.getenv("ZARINPAL_MERCHANT_ID"))


def _sandbox() -> bool:
    return os.getenv("ZARINPAL_SANDBOX", "").lower() in ("1", "true", "yes")


def _base_url() -> str:
    if os.getenv("ZARINPAL_BASE_URL"):
        return os.getenv("ZARINPAL_BASE_URL").rstrip("/")
    host = "sandbox.zarinpal.com" if _sandbox() else "payment.zarinpal.com"
    return f"https://{host}/pg/v4/payment"


def _start_pay_url() -> str:
    host = "sandbox.zarinpal.com" if _sandbox() else "payment.zarinpal.com"
    return f"https://{host}/pg/StartPay"


def request_payment(amount_toman: float, description: str, callback_url: str, mobile: str = None) -> dict:
    if not zarinpal_enabled():
        return {"ok": False, "error": "Zarinpal not configured"}
    merchant_id = os.getenv("ZARINPAL_MERCHANT_ID")
    amount_rial = int(round(float(amount_toman) * 10))
    payload = {
        "merchant_id": merchant_id,
        "amount": amount_rial,
        "description": description or "Order",
        "callback_url": callback_url,
    }
    if mobile:
        payload["metadata"] = {"mobile": mobile}
    data = _json.dumps(payload).encode()
    url = _base_url() + "/request.json"
    try:
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json")
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = _json.loads(resp.read().decode())
        d = res.get("data") or {}
        if d.get("code") == 100 and d.get("authority"):
            authority = d["authority"]
            return {"ok": True, "authority": authority, "payment_url": _start_pay_url() + "/" + authority}
        errs = res.get("errors")
        return {"ok": False, "error": errs or res}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def verify_payment(authority: str, amount_toman: float) -> dict:
    if not zarinpal_enabled():
        return {"ok": False, "error": "Zarinpal not configured"}
    merchant_id = os.getenv("ZARINPAL_MERCHANT_ID")
    amount_rial = int(round(float(amount_toman) * 10))
    payload = {"merchant_id": merchant_id, "amount": amount_rial, "authority": authority}
    data = _json.dumps(payload).encode()
    url = _base_url() + "/verify.json"
    try:
        req = urllib.request.Request(url, data=data, method="POST")
        req.add_header("Content-Type", "application/json")
        req.add_header("Accept", "application/json")
        with urllib.request.urlopen(req, timeout=15) as resp:
            res = _json.loads(resp.read().decode())
        d = res.get("data") or {}
        code = d.get("code")
        if code in (100, 101):
            return {"ok": True, "ref_id": d.get("ref_id"), "card_pan": d.get("card_pan"), "code": code}
        return {"ok": False, "code": code, "error": res.get("errors") or res}
    except Exception as e:
        return {"ok": False, "error": str(e)}
