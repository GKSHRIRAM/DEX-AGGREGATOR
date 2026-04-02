from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.orm import relationship
from datetime import datetime, timezone
from app.database import Base


class Exchange(Base):
    __tablename__ = "exchanges"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True)
    url = Column(String(255), nullable=False)
    api_endpoint = Column(String(255), nullable=True)
    scrape_method = Column(String(50), nullable=False, default="api")  # api | scrape
    is_active = Column(Boolean, default=True, nullable=False)
    last_success_at = Column(DateTime, nullable=True)
    last_error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)

    # Relationships
    rate_snapshots = relationship("RateSnapshot", back_populates="exchange", lazy="dynamic")

    def __repr__(self):
        return f"<Exchange(id={self.id}, name='{self.name}', active={self.is_active})>"
