from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, Numeric, Enum, DateTime, Float
from sqlalchemy.sql import func
from .session import Base
import enum
from sqlalchemy.orm import relationship

class AccountType(enum.Enum):
    DEMO = "demo"
    LIVE = "live"

class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    profile = relationship("TradingProfile", back_populates="user", uselist=False)
    accounts = relationship("UserAccount", back_populates="user")

class TradingProfile(Base):
    __tablename__ = "trading_profiles"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    deriv_app_id = Column(String, default="1089")
    deriv_token = Column(String, nullable=True)
    
    # Subscription status (checks if user can even use bots)
    is_subscribed = Column(Boolean, default=False)
    subscription_tier = Column(String, default="free") # e.g., 'free', 'pro', 'whale'
    
    user = relationship("User", back_populates="profile")

class UserAccount(Base):
    __tablename__ = "user_accounts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    bot_id = Column(String, nullable=False) # e.g., 'RSI_001'
    symbol = Column(String, nullable=False) # e.g., 'R_100'
    
    # Environment & Status
    account_type = Column(String, default="demo") # demo or live
    is_active = Column(Boolean, default=False)
    
    # Financial Settings
    trade_amount = Column(Numeric(10, 2), default=10.0)
    stop_loss = Column(Numeric(10, 2), default=50.0)
    take_profit = Column(Numeric(10, 2), default=100.0)
    
    # Logic & Frequency Settings
    # This stores '1', '5', 'smart', 'vigorous', etc.
    trade_intensity = Column(String, default="smart") 
    
    # Statistics & Counters (Essential for the "Number of Trades" logic)
    total_trades_count = Column(Integer, default=0)
    trades_today_count = Column(Integer, default=0)
    total_profit_loss = Column(Numeric(10, 2), default=0.0)
    
    # Timestamps
    last_trade_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="accounts")