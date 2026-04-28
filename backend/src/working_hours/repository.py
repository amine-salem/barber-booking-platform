from sqlalchemy.orm import Session 
from typing import Optional, List

from src.working_hours.domain.models import WorkingHour


class WorkingHourRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, hours_data: dict) -> WorkingHour:
        hours = WorkingHour(**hours_data)
        self.db.add(hours)
        self.db.commit()
        self.db.refresh(hours)
        return hours
    
    def get_by_id(self, hours_id: str) -> Optional[WorkingHour]:
        return self.db.query(WorkingHour).filter(WorkingHour.id == hours_id).first()
    
    def get_by_store(self, store_id: str, include_inactive = False) -> List[WorkingHour]:
        query = self.db.query(WorkingHour).filter(WorkingHour.store_id == store_id)

        if not include_inactive:
            query.filter(WorkingHour.is_active == True)
        return query.all()
    
    def get_by_barber(self, store_id: str, barber_id: str) -> List[WorkingHour]:
        return self.db.query(WorkingHour).filter(
            WorkingHour.store_id == store_id,
            WorkingHour.barber_id == barber_id,
            WorkingHour.is_active == True).all()
    
    def get_by_store_level_hours(self, store_id: str) -> List[WorkingHour]:
        return self.db.query(WorkingHour).filter(WorkingHour.store_id == store_id,
                                                 WorkingHour.barber_id == None,
                                                 WorkingHour.is_active == True).all() 
    
    def update(self, hours: WorkingHour) -> WorkingHour:
        self.db.commit()
        self.db.refresh(hours)
        return hours
    
    def delete(self, hours: WorkingHour) -> WorkingHour:
        self.db.delete(hours)
        self.db.commit()

    #for the booking
    def get_barber_hours_for_day(self, barber_id: str, day_of_week: int) -> Optional[WorkingHour]:
        return self.db.query(WorkingHour).filter(
            WorkingHour.barber_id == barber_id,
            WorkingHour.day_of_week == day_of_week,
            WorkingHour.is_active == True
        ).first()

    def get_store_hours_for_day(self, store_id: str, day_of_week: int) -> Optional[WorkingHour]:
        return self.db.query(WorkingHour).filter(
            WorkingHour.store_id == store_id,
            WorkingHour.barber_id == None,
            WorkingHour.day_of_week == day_of_week,
            WorkingHour.is_active == True
        ).first()
