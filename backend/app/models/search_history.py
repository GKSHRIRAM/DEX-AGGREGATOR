from sqlalchemy import Column, Integer, DateTime, ForeignKey, DECIMAL, JSON, Index
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class SearchHistory(Base):
    __tablename__ = "search_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    pair_id = Column(Integer, ForeignKey("token_pairs.id", ondelete="CASCADE"), nullable=False)
    amount = Column(DECIMAL(30, 10), nullable=False)
    best_route_json = Column(JSON, nullable=True)   # Full route result stored as JSON
    queried_at = Column(DateTime, default=lambda: datetime.now(timezone.utc),
                        nullable=False, index=True)

    __table_args__ = (
        Index("ix_history_user_time", "user_id", "queried_at"),
    )

    user = relationship("User", back_populates="search_histories")
    token_pair = relationship("TokenPair", back_populates="search_histories")

    def __repr__(self):
        return f"<SearchHistory(id={self.id}, user_id={self.user_id}, pair_id={self.pair_id})>"
