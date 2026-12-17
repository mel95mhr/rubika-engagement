import os
from sqlalchemy import create_engine, Column, Integer, String, Float, Boolean, DateTime, ForeignKey, Text, text
from sqlalchemy.orm import declarative_base, sessionmaker, relationship
from datetime import datetime

DATABASE_URL = os.getenv("DATABASE_URL")
if DATABASE_URL:
    engine = create_engine(DATABASE_URL, pool_pre_ping=True)
else:
    DB_PATH = os.path.join(os.path.dirname(__file__), "app.db")
    engine = create_engine(f"sqlite:///{DB_PATH}", connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, default="")
    coins = Column(Integer, default=0)
    balance = Column(Float, default=0.0)
    is_admin = Column(Boolean, default=False)
    is_blocked = Column(Boolean, default=False)
    permissions = Column(Text, default="")
    referral_code = Column(String, unique=True, index=True, nullable=True)
    referred_by_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class OtpCode(Base):
    __tablename__ = "otp_codes"
    id = Column(Integer, primary_key=True)
    phone = Column(String, index=True)
    code = Column(String)
    expires_at = Column(DateTime)
    used = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class OtpAttempt(Base):
    __tablename__ = "otp_attempts"
    id = Column(Integer, primary_key=True)
    phone = Column(String, index=True)
    success = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class Service(Base):
    __tablename__ = "services"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    type = Column(String, nullable=False)
    price_coins = Column(Integer, default=0)
    price_money = Column(Float, default=0.0)
    is_active = Column(Boolean, default=True)
    description = Column(Text, default="")


class Order(Base):
    __tablename__ = "orders"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    service_id = Column(Integer, ForeignKey("services.id"))
    target_url = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    status = Column(String, default="pending")
    progress = Column(Integer, default=0)
    cost_coins = Column(Integer, default=0)
    cost_money = Column(Float, default=0.0)
    error = Column(Text, default="")
    city = Column(String, default="")
    region = Column(String, default="")
    discount_code = Column(String, default="")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)


class BotAccount(Base):
    __tablename__ = "bot_accounts"
    id = Column(Integer, primary_key=True)
    label = Column(String, nullable=False)
    status = Column(String, default="active")
    proxy = Column(String, default="")
    success_count = Column(Integer, default=0)
    fail_count = Column(Integer, default=0)
    last_used_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class PoolItem(Base):
    __tablename__ = "pool_items"
    id = Column(Integer, primary_key=True)
    url = Column(String, nullable=False)
    reward_coins = Column(Integer, default=5)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class EarnTask(Base):
    __tablename__ = "earn_tasks"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    pool_item_id = Column(Integer, ForeignKey("pool_items.id"))
    status = Column(String, default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    completed_at = Column(DateTime, nullable=True)


class Transaction(Base):
    __tablename__ = "transactions"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    amount = Column(Float, default=0.0)
    currency = Column(String, default="coin")
    type = Column(String, default="credit")
    reason = Column(String, default="")
    created_at = Column(DateTime, default=datetime.utcnow)


class AdRequest(Base):
    __tablename__ = "ad_requests"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    url = Column(String, nullable=False)
    kind = Column(String, default="channel")
    budget_coins = Column(Integer, default=0)
    status = Column(String, default="pending")
    note = Column(Text, default="")
    created_at = Column(DateTime, default=datetime.utcnow)


class AlgorithmSetting(Base):
    __tablename__ = "algorithm_settings"
    key = Column(String, primary_key=True)
    value = Column(String, default="")
    description = Column(Text, default="")
    updated_at = Column(DateTime, default=datetime.utcnow)


class FeatureFlag(Base):
    __tablename__ = "feature_flags"
    key = Column(String, primary_key=True)
    label = Column(String, default="")
    is_active = Column(Boolean, default=True)
    updated_at = Column(DateTime, default=datetime.utcnow)


class Banner(Base):
    __tablename__ = "banners"
    id = Column(Integer, primary_key=True)
    title = Column(String, default="")
    image_url = Column(Text, default="")
    link = Column(String, default="")
    placement = Column(String, default="home")
    is_active = Column(Boolean, default=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


class Notification(Base):
    __tablename__ = "notifications"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    title = Column(String, default="")
    message = Column(Text, default="")
    type = Column(String, default="info")
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class DiscountCode(Base):
    __tablename__ = "discount_codes"
    id = Column(Integer, primary_key=True)
    code = Column(String, unique=True, index=True, nullable=False)
    percent = Column(Integer, default=0)
    amount_coins = Column(Integer, default=0)
    max_uses = Column(Integer, default=0)
    used_count = Column(Integer, default=0)
    expires_at = Column(DateTime, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)


class Referral(Base):
    __tablename__ = "referrals"
    id = Column(Integer, primary_key=True)
    inviter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    invitee_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    code = Column(String, nullable=False)
    reward_coins = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)


def init_db():
    Base.metadata.create_all(bind=engine)
    is_pg = "postgres" in str(engine.url)
    new_cols = [
        ("users", "permissions", "TEXT DEFAULT ''"),
        ("users", "referral_code", "VARCHAR(64)"),
        ("users", "referred_by_id", "INTEGER"),
        ("orders", "city", "VARCHAR(64)"),
        ("orders", "region", "VARCHAR(64)"),
        ("orders", "discount_code", "VARCHAR(64)"),
        ("otp_codes", "created_at", "TIMESTAMP"),
    ]
    for table, col, ddl in new_cols:
        if is_pg:
            stmt = f"ALTER TABLE {table} ADD COLUMN IF NOT EXISTS {col} {ddl}"
        else:
            stmt = f"ALTER TABLE {table} ADD COLUMN {col} {ddl}"
        try:
            with engine.connect() as c:
                c.execute(text(stmt))
                c.commit()
        except Exception:
            pass
    try:
        with engine.connect() as c:
            c.execute(text("CREATE UNIQUE INDEX IF NOT EXISTS ix_users_referral_code ON users (referral_code)"))
            c.commit()
    except Exception:
        pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
