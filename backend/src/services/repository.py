from sqlalchemy.orm import Session
from typing import Optional, List

from src.services.domain.models import Service


class ServiceRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_store(self, store_id: str, include_inactive: bool = False) -> List[Service]:
        query = self.db.query(Service).filter(Service.store_id == store_id)

        if not include_inactive:
            query = query.filter(Service.is_active == True)
        return query.all()
    
    def get_service_by_id(self, service_id: str) -> Optional[Service]:
        return self.db.query(Service).filter(Service.id == service_id).first()
    
    def create(self, service_data: dict):
        service = Service(**service_data)
        self.db.add(service)
        self.db.commit()
        self.db.refresh(service)
        return service
    
    def update(self, service: Service) -> Service:
        self.db.commit()
        self.db.refresh(service)
        return service
    