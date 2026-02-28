import uuid
from sqlalchemy import Column, ForeignKey, Integer, DateTime, Boolean, Time, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID

from datetime import datetime
from src.core.database import Base

class WorkingHour(Base):
    __tablename__ = "working_hours"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    store_id = Column(UUID(as_uuid=True), ForeignKey("stores.id"), nullable=False,index=True)
    barber_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=True, index=True)
    day_of_week = Column(Integer, nullable=False, index=True)
    start_time = Column(Time, nullable=False)
    end_time = Column(Time, nullable=False)
    is_active = Column(Boolean, nullable=True, default=True)
    created_at = Column(DateTime, default=datetime.utcnow())
    updated_at = Column(DateTime, default=datetime.utcnow(), onupdate=datetime.utcnow())

    __table_args__ = (
        UniqueConstraint("store_id", "barber_id", "day_of_week", name="unique_hours_per_day")
    )

    def __repr__(self):
        barber_info = f"(Barber {self.barber_id})" if self.barber_id else ""
        return f"<Working Hours {self.store_id}{barber_info} - Day {self.day_of_week}>"


