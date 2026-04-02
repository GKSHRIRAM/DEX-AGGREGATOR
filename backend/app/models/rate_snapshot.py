from sqlalchemy import (
    Column, Integer, String, Boolean, DateTime,
    DECIMAL, ForeignKey, Index, text
)
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class RateSnapshot(Base):
    """
    Core time-series table.
    MySQL partitioned by RANGE on TO_DAYS(captured_at) — one partition per day.
    Records older than 60 seconds are flagged stale by the staleness service.
    Partitions older than 30 days are dropped by the archival job.
    """
    __tablename__ = "rate_snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    exchange_id = Column(Integer, ForeignKey("exchanges.id", ondelete="CASCADE"), nullable=False)
    pair_id = Column(Integer, ForeignKey("token_pairs.id", ondelete="CASCADE"), nullable=False)
    rate = Column(DECIMAL(30, 10), nullable=False)          # Exchange rate
    gas_fee = Column(DECIMAL(20, 8), nullable=False, default=0)   # In USD
    commission = Column(DECIMAL(10, 6), nullable=False, default=0) # As decimal e.g. 0.003 = 0.3%
    slippage = Column(DECIMAL(10, 6), nullable=False, default=0)   # As decimal
    captured_at = Column(DateTime, nullable=False,
                         default=lambda: datetime.now(timezone.utc),
                         index=True)
    is_stale = Column(Boolean, default=False, nullable=False, index=True)

    __table_args__ = (
        Index("ix_rate_exchange_pair_time", "exchange_id", "pair_id", "captured_at"),
        Index("ix_rate_pair_fresh", "pair_id", "is_stale", "captured_at"),
        # MySQL partitioning is added via raw SQL in the init script
    )

    exchange = relationship("Exchange", back_populates="rate_snapshots")
    token_pair = relationship("TokenPair", back_populates="rate_snapshots")

    @property
    def effective_rate(self) -> float:
        """Rate after deducting all fees."""
        r = float(self.rate)
        return r * (1 - float(self.commission) - float(self.slippage))

    def __repr__(self):
        return (f"<RateSnapshot(id={self.id}, exchange_id={self.exchange_id}, "
                f"pair_id={self.pair_id}, rate={self.rate}, stale={self.is_stale})>")
