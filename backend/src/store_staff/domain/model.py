from sqlalchemy import Column, ForeignKey, Boolean, DateTime, UniqueConstraint
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid
from datetime import datetime, timezone

from src.core.database import Base

class StoreStaff(Base):
    __tablename__ = "store_staff"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    store_id = Column(UUID(as_uuid=True), ForeignKey("stores.id"), nullable=False)
    barber_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    barber = relationship("User", foreign_keys=[barber_id])

    __table_args__ = (
        UniqueConstraint("store_id", "barber_id", name="uq_store_barber"),
    )