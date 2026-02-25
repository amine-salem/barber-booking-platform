from sqlalchemy.orm import Session
from typing import Optional, List

from src.stores.domain.models import Store
from src.stores.schemas.store import StoreCreateRequest, StoreUpdateRequest

class StoreRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_store_by_id(self, store_id: str) -> Optional[Store]:
        return self.db.query(Store).filter(Store.id == store_id).first()
    
    def get_all(self, skip: int = 0, limit: int = 100) -> List[Store]:
        return self.db.query(Store).filter(Store.is_active==True).offset(skip).limit(limit).all()
    
    def get_by_owner(self, owner_id: str) -> List[Store]:
        return self.db.query(Store).filter(Store.owner_id==owner_id).all()

    def create(self, store_data: dict) -> Store:
        store = Store(**store_data)
        self.db.add(store)
        self.db.commit()
        self.db.refresh(store)
        return store
    
    def update(self, store: Store) -> Store:
        self.db.commit()
        self.db.refresh(store)
        return store