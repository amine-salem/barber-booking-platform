from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from typing import Optional, List

from src.stores.domain.models import Store
from src.stores.repository import StoreRepository
from src.stores.schemas.store import (StoreCreateRequest, 
                                      StoreUpdateRequest,
                                      StoreResponse)
from src.users.repository import UserRepository
from src.users.domain.models import UserRole

class StoreService:
    def __init__(self, db: Session):
        self.repository = StoreRepository(db)
        self.user_repository = UserRepository(db)

    def create_store(self, request: StoreCreateRequest, owner_id: str) -> StoreResponse:
        user = self.user_repository.get_user_by_id(owner_id)
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="User not found")
        
        if user.role != UserRole.OWNER:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="only owners can create stores")
        
        store_data = {
            "owner_id": owner_id,
            "name": request.name,
            "address": request.address,
            "phone": request.phone,
            "description": request.description
        }

        store = self.repository.create(store_data)
        return StoreResponse.model_validate(store)
    

    def get_all_stores(self, skip: int = 0, limit: int = 100) -> List[StoreResponse]:
        stores = self.repository.get_all(skip, limit)
        return [StoreResponse.model_validate(store) for store in stores]
    
    
    def update_store(self, store_id: str, user_id: str, request: StoreUpdateRequest) -> StoreResponse:
        #make sure that the store exists
        store = self.repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found")
        
        #only the onwer of the store can update
        if str(store.owner_id) != user_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="only owner of the store can update")
        
        #update only provided fields 
        update_data = request.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(store, field, value)

        updated_store = self.repository.update(store)
        return StoreResponse.model_validate(updated_store)
    
    def deactivate_store(self, store_id: str, owner_id: str) -> StoreResponse:
        store = self.repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found")
        
        if str(store.owner_id) != owner_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="only owner of the store allowed to deactivate")
        
        if store.is_active == False:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Store already inactive")
        
        store.is_active = False
        updated_store = self.repository.update(store)
        return StoreResponse.model_validate(updated_store)