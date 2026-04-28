from sqlalchemy.orm import Session
from uuid import UUID
from src.store_staff.domain.model import StoreStaff

class StoreStaffRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_active_staff(self, store_id: UUID, barber_id: UUID):
        return self.db.query(StoreStaff).filter(
            StoreStaff.store_id == store_id,
            StoreStaff.barber_id == barber_id,
            StoreStaff.is_active == True,
        ).first()