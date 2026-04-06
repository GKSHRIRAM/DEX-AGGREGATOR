from datetime import datetime, timezone
from sqlalchemy import Integer, String, Boolean, DateTime, ForeignKey, DECIMAL, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from app.database import Base

# 1. API_Provider -> Application thinks it's "Exchange"
class API_Provider(Base):
    __tablename__ = "API_Provider"
    id: Mapped[int] = mapped_column("provider_id", Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column("provider_name", String(100), nullable=False, unique=True)
    url: Mapped[str] = mapped_column("api_url", String(255), nullable=False)
    
    # Python property for status -> active/boolean
    is_active_str: Mapped[str] = mapped_column("status", String(50), default="active")
    
    @property
    def is_active(self):
        return self.is_active_str == "active"
        
    @is_active.setter
    def is_active(self, value):
        self.is_active_str = "active" if value else "inactive"

# 2. Market_Pair -> Application thinks it's "TokenPair"
class Market_Pair(Base):
    __tablename__ = "Market_Pair"
    id: Mapped[int] = mapped_column("pair_id", Integer, primary_key=True, autoincrement=True)
    base_token: Mapped[str] = mapped_column("base_currency_code", String(20), nullable=False)
    quote_token: Mapped[str] = mapped_column("quote_currency_code", String(20), nullable=False)
    
    # Our DB has pair_code too. We can compute it if not set
    pair_code: Mapped[str] = mapped_column(String(50), unique=True, nullable=True) # It's in ER
    
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        if 'pair_code' not in kwargs and 'base_token' in kwargs and 'quote_token' in kwargs:
            self.pair_code = f"{kwargs['base_token']}/{kwargs['quote_token']}"

# 3. Exchange_Rate -> Application thinks it's "RateSnapshot"
class Exchange_Rate(Base):
    __tablename__ = "Exchange_Rate"
    id: Mapped[int] = mapped_column("rate_id", Integer, primary_key=True, autoincrement=True)
    pair_id: Mapped[int] = mapped_column(ForeignKey("Market_Pair.pair_id", ondelete="CASCADE"), nullable=False)
    exchange_id: Mapped[int] = mapped_column("provider_id", ForeignKey("API_Provider.provider_id", ondelete="CASCADE"), nullable=False)
    
    rate: Mapped[float] = mapped_column(DECIMAL(20, 10), nullable=False)
    captured_at: Mapped[datetime] = mapped_column("fetched_time", DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Financial metrics for DEX natively mapped in the same table seamlessly
    gas_fee: Mapped[float] = mapped_column(DECIMAL(20, 10), nullable=False, default=0)
    commission: Mapped[float] = mapped_column(DECIMAL(20, 10), nullable=False, default=0)
    slippage: Mapped[float] = mapped_column(DECIMAL(20, 10), nullable=False, default=0)
    is_stale: Mapped[bool] = mapped_column(Boolean, default=False)

    pair: Mapped["Market_Pair"] = relationship("Market_Pair")
    exchange: Mapped["API_Provider"] = relationship("API_Provider")

# 4. User -> Application thinks it's "User"
class User(Base):
    __tablename__ = "User"
    id: Mapped[int] = mapped_column("user_id", Integer, primary_key=True, autoincrement=True)
    username: Mapped[str] = mapped_column(String(100), nullable=True)
    email: Mapped[str] = mapped_column(String(255), nullable=False, unique=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    role: Mapped[str] = mapped_column(String(50), default="user")
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

# 5. UserSession -> Application thinks it's "Session"
class UserSession(Base):
    __tablename__ = "UserSession"
    id: Mapped[int] = mapped_column("session_id", Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("User.user_id", ondelete="CASCADE"), nullable=False)
    token: Mapped[str] = mapped_column("session_token", String(255), nullable=False, unique=True)
    created_at: Mapped[datetime] = mapped_column("login_time", DateTime, default=lambda: datetime.now(timezone.utc))
    logout_time: Mapped[datetime] = mapped_column(DateTime, nullable=True)
    ip_address: Mapped[str] = mapped_column(String(50), nullable=True)
    is_valid: Mapped[bool] = mapped_column(Boolean, default=True)

# 6. Transaction -> Application thinks it's "SearchHistory"
class Transaction(Base):
    __tablename__ = "Transaction"
    id: Mapped[int] = mapped_column("transaction_id", Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("User.user_id", ondelete="CASCADE"), nullable=False)
    pair_id: Mapped[int] = mapped_column(ForeignKey("Market_Pair.pair_id", ondelete="CASCADE"), nullable=False)
    
    amount: Mapped[float] = mapped_column("requested_amount", DECIMAL(20, 10), nullable=False)
    result_amount: Mapped[float] = mapped_column(DECIMAL(20, 10), nullable=True)
    
    conversion_type: Mapped[str] = mapped_column(String(50), default="Indirect")
    queried_at: Mapped[datetime] = mapped_column("transaction_time", DateTime, default=lambda: datetime.now(timezone.utc))
    status: Mapped[str] = mapped_column(String(50), default="computed")
    
    # Store JSON seamlessly like before for the API responses!
    best_route_json: Mapped[str] = mapped_column(Text, nullable=True)

# Watchlist fallback
class Watchlist(Base):
    __tablename__ = "watchlists"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("User.user_id", ondelete="CASCADE"), nullable=False)
    pair_id: Mapped[int] = mapped_column(ForeignKey("Market_Pair.pair_id", ondelete="CASCADE"), nullable=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

# NEW 7. Transaction_Path
class Transaction_Path(Base):
    __tablename__ = "Transaction_Path"
    path_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    transaction_id: Mapped[int] = mapped_column(ForeignKey("Transaction.transaction_id", ondelete="CASCADE"), nullable=False)
    pair_id: Mapped[int] = mapped_column(ForeignKey("Market_Pair.pair_id", ondelete="CASCADE"), nullable=False)
    step_order: Mapped[int] = mapped_column(Integer, nullable=False)
    step_rate: Mapped[float] = mapped_column(DECIMAL(20, 10), nullable=False)

# NEW 8. Best_Rate
class Best_Rate(Base):
    __tablename__ = "Best_Rate"
    best_rate_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    transaction_id: Mapped[int] = mapped_column(ForeignKey("Transaction.transaction_id", ondelete="CASCADE"), nullable=False)
    final_rate: Mapped[float] = mapped_column(DECIMAL(20, 10), nullable=False)
    provider_id: Mapped[int] = mapped_column(ForeignKey("API_Provider.provider_id", ondelete="SET NULL"), nullable=True)
    conversion_type: Mapped[str] = mapped_column(String(50), default="Indirect")
    calculated_time: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))

# NEW 9. API_Request_Log
class API_Request_Log(Base):
    __tablename__ = "API_Request_Log"
    request_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("API_Provider.provider_id", ondelete="CASCADE"), nullable=False)
    request_time: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
    endpoint: Mapped[str] = mapped_column(String(255), nullable=False)
    status: Mapped[str] = mapped_column(String(50), default="SUCCESS")
    response_time_ms: Mapped[float] = mapped_column(DECIMAL(10, 2), nullable=True)

# NEW 10. API_Error_Log
class API_Error_Log(Base):
    __tablename__ = "API_Error_Log"
    error_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    provider_id: Mapped[int] = mapped_column(ForeignKey("API_Provider.provider_id", ondelete="CASCADE"), nullable=False)
    request_id: Mapped[int] = mapped_column(ForeignKey("API_Request_Log.request_id", ondelete="SET NULL"), nullable=True)
    error_message: Mapped[str] = mapped_column(Text, nullable=False)
    error_code: Mapped[str] = mapped_column(String(50), nullable=True)
    logged_time: Mapped[datetime] = mapped_column(DateTime, default=lambda: datetime.now(timezone.utc))
