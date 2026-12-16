import os
import random
import time
import json as _json


class BaseAdapter:
    def perform(self, task_type: str, target_url: str, quantity: int, settings: dict) -> dict:
        raise NotImplementedError


class SimulatedAdapter(BaseAdapter):
    def perform(self, task_type: str, target_url: str, quantity: int, settings: dict) -> dict:
        delay_min = float(settings.get("delay_min", 0.8))
        delay_max = float(settings.get("delay_max", 3.5))
        success_rate = float(settings.get("success_rate", 0.88))
        time.sleep(random.uniform(delay_min, delay_max))
        success = random.random() < success_rate
        return {"success": success, "task_type": task_type, "target_url": target_url}


class HttpAdapter(BaseAdapter):
    def perform(self, task_type, target_url, quantity, settings):
        import urllib.request
        url = os.getenv("RUBIKA_DELIVERY_URL")
        if not url:
            return {"success": False, "error": "RUBIKA_DELIVERY_URL not set"}
        payload = {"task_type": task_type, "target_url": target_url, "quantity": quantity, "settings": settings}
        try:
            req = urllib.request.Request(url, data=_json.dumps(payload).encode(), method="POST")
            req.add_header("Content-Type", "application/json")
            headers_raw = os.getenv("RUBIKA_DELIVERY_HEADERS")
            if headers_raw:
                try:
                    for k, v in _json.loads(headers_raw).items():
                        req.add_header(k, v)
                except Exception:
                    pass
            with urllib.request.urlopen(req, timeout=30) as resp:
                res = _json.loads(resp.read().decode())
            return {"success": bool(res.get("success")), **res}
        except Exception as e:
            return {"success": False, "error": str(e)}


class SmmPanelAdapter(BaseAdapter):
    def _post(self, params):
        import urllib.request
        import urllib.parse
        url = os.getenv("SMM_API_URL")
        if not url:
            return None, "SMM_API_URL not set"
        data = urllib.parse.urlencode(params).encode()
        try:
            req = urllib.request.Request(url, data=data, method="POST")
            with urllib.request.urlopen(req, timeout=30) as resp:
                return _json.loads(resp.read().decode()), None
        except Exception as e:
            return None, str(e)

    def _service_id(self, task_type):
        raw = os.getenv("SMM_SERVICE_MAP", "{}")
        try:
            m = _json.loads(raw)
        except Exception:
            m = {}
        return m.get(task_type)

    def submit(self, order, task_type):
        sid = self._service_id(task_type)
        if not sid:
            return {"success": False, "error": "no service mapping"}
        key = os.getenv("SMM_API_KEY")
        if not key:
            return {"success": False, "error": "SMM_API_KEY not set"}
        res, err = self._post({"action": "add", "key": key, "service": sid, "link": order.target_url, "quantity": order.quantity})
        if err:
            return {"success": False, "error": err}
        if isinstance(res, dict) and res.get("order"):
            return {"success": True, "provider_order_id": str(res["order"])}
        return {"success": False, "error": res}

    def check_status(self, provider_order_id, total):
        key = os.getenv("SMM_API_KEY")
        res, err = self._post({"action": "status", "key": key, "order": provider_order_id})
        if err or not isinstance(res, dict):
            return {"success": False, "error": err or res, "progress": 0, "completed": False}
        status = str(res.get("status", "")).lower()
        remains = int(res.get("remains", total) or 0)
        progress = max(0, total - remains)
        completed = "completed" in status or "complete" in status or remains <= 0
        return {"success": True, "progress": progress, "completed": completed, "status": status}

    def perform(self, task_type, target_url, quantity, settings):
        return {"success": True}


def get_adapter():
    name = os.getenv("RUBIKA_ADAPTER", "simulated").lower()
    if name == "http":
        return HttpAdapter()
    if name in ("smm", "panel"):
        return SmmPanelAdapter()
    return SimulatedAdapter()
