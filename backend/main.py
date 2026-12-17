import threading
import time
import random
import os
from datetime import datetime

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from database import init_db, SessionLocal, User, Order, BotAccount, Service, PoolItem, Notification, AlgorithmSetting, FeatureFlag
from realtime import manager

import routers.auth as r_auth
import routers.orders as r_orders
import routers.notifications as r_notifications
import routers.discounts as r_discounts
import routers.settings as r_settings
import routers.earn as r_earn
import routers.advertise as r_advertise
import routers.profile as r_profile
import routers.services as r_services
import routers.referrals as r_referrals
import routers.payments as r_payments
import routers.admin_users as r_admin_users
import routers.admin_orders as r_admin_orders
import routers.admin_catalog as r_admin_catalog
import routers.admin_commands as r_admin_commands
import routers.ws as r_ws

app = FastAPI(title="Rubika Engagement Service API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=[o.strip() for o in os.getenv("ALLOWED_ORIGINS", "*").split(",") if o.strip()],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(r_auth.router)
app.include_router(r_orders.router)
app.include_router(r_notifications.router)
app.include_router(r_discounts.router)
app.include_router(r_settings.router)
app.include_router(r_earn.router)
app.include_router(r_advertise.router)
app.include_router(r_profile.router)
app.include_router(r_services.router)
app.include_router(r_referrals.router)
app.include_router(r_payments.router)
app.include_router(r_admin_users.router)
app.include_router(r_admin_orders.router)
app.include_router(r_admin_catalog.router)
app.include_router(r_admin_commands.router)
app.include_router(r_ws.router)


@app.get("/health")
def health():
    return {"ok": True}


def _push_update(user_id, payload):
    import asyncio
    async def _do():
        await manager.send_to_user(user_id, payload)
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.run_coroutine_threadsafe(_do(), loop)
        else:
            asyncio.run(_do())
    except RuntimeError:
        try:
            asyncio.run(_do())
        except Exception:
            pass
    except Exception:
        pass


def automation_worker():
    import asyncio
    from rubika_adapter import get_adapter
    bot_cooldown = {}
    adapter = get_adapter()
    use_smm = hasattr(adapter, "check_status") and hasattr(adapter, "submit")
    while True:
        try:
            db = SessionLocal()
            settings = {r.key: r.value for r in db.query(AlgorithmSetting).all()}

            def g(key, default):
                try:
                    return float(settings.get(key, default))
                except (TypeError, ValueError):
                    return float(default)

            cooldown_min = g("cooldown_min", 3)
            cooldown_max = g("cooldown_max", 8)
            banned_threshold = int(g("banned_threshold", 15))
            orders = db.query(Order).filter(Order.status.in_(["pending", "processing"])).all()
            for order in orders:
                if order.status == "pending":
                    order.status = "processing"
                    order.updated_at = datetime.utcnow()
                    db.commit()
                if order.progress >= order.quantity:
                    order.status = "completed"
                    order.updated_at = datetime.utcnow()
                    db.add(Notification(user_id=order.user_id, title="سفارش تکمیل شد", message=f"سفارش #{order.id} تکمیل شد.", type="success"))
                    db.commit()
                    _push_update(order.user_id, {"type": "order_update", "order_id": order.id, "status": "completed", "progress": order.progress, "quantity": order.quantity})
                    continue
                svc = db.query(Service).filter(Service.id == order.service_id).first()
                task_type = svc.type if svc else "channel_member"
                provider_id = None
                if order.error and order.error.startswith("smm:"):
                    provider_id = order.error.split(":", 1)[1].strip()
                if use_smm:
                    if not provider_id:
                        res = adapter.submit(order, task_type)
                        if res.get("success"):
                            order.error = "smm:" + str(res.get("provider_order_id"))
                            db.commit()
                        else:
                            order.status = "failed"
                            order.error = str(res.get("error"))
                            db.commit()
                            continue
                        provider_id = order.error.split(":", 1)[1].strip()
                    st = adapter.check_status(provider_id, order.quantity)
                    if st.get("success"):
                        order.progress = st.get("progress", order.progress)
                        order.updated_at = datetime.utcnow()
                        db.commit()
                        _push_update(order.user_id, {"type": "order_update", "order_id": order.id, "status": order.status, "progress": order.progress, "quantity": order.quantity})
                        if st.get("completed"):
                            order.status = "completed"
                            order.updated_at = datetime.utcnow()
                            db.add(Notification(user_id=order.user_id, title="سفارش تکمیل شد", message=f"سفارش #{order.id} تکمیل شد.", type="success"))
                            db.commit()
                            _push_update(order.user_id, {"type": "order_update", "order_id": order.id, "status": "completed", "progress": order.progress, "quantity": order.quantity})
                    continue
                now = datetime.utcnow()
                bots = db.query(BotAccount).filter(BotAccount.status == "active").all()
                available = [b for b in bots if not (bot_cooldown.get(b.id) and (now - bot_cooldown[b.id]).total_seconds() < random.uniform(cooldown_min, cooldown_max))]
                if not available:
                    time.sleep(1)
                    continue
                bot = random.choice(available)
                result = adapter.perform(task_type, order.target_url, 1, settings)
                if result.get("success"):
                    order.progress += 1
                    bot.success_count += 1
                else:
                    bot.fail_count += 1
                    if bot.fail_count > banned_threshold:
                        bot.status = "banned"
                bot.last_used_at = datetime.utcnow()
                bot_cooldown[bot.id] = datetime.utcnow()
                order.updated_at = datetime.utcnow()
                db.commit()
                _push_update(order.user_id, {"type": "order_update", "order_id": order.id, "status": order.status, "progress": order.progress, "quantity": order.quantity})
            db.close()
        except Exception as e:
            print("worker error", e)
        time.sleep(2)


@app.on_event("startup")
def startup():
    init_db()
    db = SessionLocal()
    if db.query(User).count() == 0:
        admin = User(phone="09120000000", name="Admin", is_admin=True, coins=100000, balance=1000000)
        db.add(admin)
    if db.query(Service).count() == 0:
        services = [
            Service(name="عضوگیری کانال", type="channel_member", price_coins=10, price_money=5000, description="افزایش اعضای کانال روبیکا"),
            Service(name="عضوگیری گروه", type="group_member", price_coins=8, price_money=4000, description="افزایش اعضای گروه روبیکا"),
            Service(name="افزایش بازدید پست", type="post_view", price_coins=3, price_money=1500, description="افزایش بازدید پست"),
            Service(name="افزایش واکنش", type="reaction", price_coins=5, price_money=2500, description="افزایش واکنش/لایک"),
        ]
        db.add_all(services)
    if db.query(BotAccount).count() == 0:
        bots = [BotAccount(label=f"bot_{i+1}", proxy=f"10.0.0.{i+1}:8080") for i in range(10)]
        db.add_all(bots)
    if db.query(PoolItem).count() == 0:
        pools = [
            PoolItem(url="https://rubika.ir/joinc/AAAA", reward_coins=5),
            PoolItem(url="https://rubika.ir/joinc/BBBB", reward_coins=7),
            PoolItem(url="https://rubika.ir/joinc/CCCC", reward_coins=4),
        ]
        db.add_all(pools)
    if db.query(AlgorithmSetting).count() == 0:
        defaults = [
            AlgorithmSetting(key="delay_min", value="0.8", description="حداقل تاخیر بین اقدامات (ثانیه)"),
            AlgorithmSetting(key="delay_max", value="3.5", description="حداکثر تاخیر بین اقدامات (ثانیه)"),
            AlgorithmSetting(key="success_rate", value="0.88", description="نرخ موفقیت هر اقدام (0-1)"),
            AlgorithmSetting(key="cooldown_min", value="3", description="حداقل کولداون بات (ثانیه)"),
            AlgorithmSetting(key="cooldown_max", value="8", description="حداکثر کولداون بات (ثانیه)"),
            AlgorithmSetting(key="banned_threshold", value="15", description="آستانه بن شدن بات"),
        ]
        db.add_all(defaults)
    if db.query(FeatureFlag).count() == 0:
        flags = [
            FeatureFlag(key="services", label="خدمات", is_active=True),
            FeatureFlag(key="shop", label="فروشگاه", is_active=True),
            FeatureFlag(key="advertise", label="تبلیغات", is_active=True),
            FeatureFlag(key="earn", label="کسب سکه", is_active=True),
            FeatureFlag(key="pool", label="استخر کسب سکه", is_active=True),
            FeatureFlag(key="orders", label="سفارشات", is_active=True),
            FeatureFlag(key="wallet", label="کیف پول", is_active=True),
            FeatureFlag(key="referrals", label="دعوت", is_active=True),
            FeatureFlag(key="notifications", label="اعلان‌ها", is_active=True),
        ]
        db.add_all(flags)
    db.commit()
    db.close()
    t = threading.Thread(target=automation_worker, daemon=True)
    t.start()


DIST = os.path.join(os.path.dirname(__file__), "..", "frontend", "dist")
if os.path.isdir(DIST):
    app.mount("/", StaticFiles(directory=DIST, html=True), name="frontend")