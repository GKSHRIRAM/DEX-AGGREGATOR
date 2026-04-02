from sqlalchemy import Column, Integer, String, DateTime, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class TokenPair(Base):
    __tablename__ = "token_pairs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    base_token = Column(String(20), nullable=False)   # e.g. ETH
    quote_token = Column(String(20), nullable=False)  # e.g. USDT
    base_address = Column(String(42), nullable=True)  # Contract address
    quote_address = Column(String(42), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    __table_args__ = (
        UniqueConstraint("base_token", "quote_token", name="uq_base_quote"),
    )

    rate_snapshots = relationship("RateSnapshot", back_populates="token_pair", lazy="dynamic")
    search_histories = relationship("SearchHistory", back_populates="token_pair", lazy="dynamic")
    watchlists = relationship("Watchlist", back_populates="token_pair", lazy="dynamic")

    @property
    def symbol(self):
        return f"{self.base_token}/{self.quote_token}"

    def __repr__(self):
        return f"<TokenPair(id={self.id}, pair='{self.symbol}')>"
