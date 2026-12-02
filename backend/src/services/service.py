from fastapi import HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from src.stores.repository import StoreRepository
from src.services.repository import ServiceRepository
from src.services.schemas.service import (ServiceCreateRequest,
                                          ServiceResponse,
                                          ServiceUpdateRequest)

class ServiceService:
    def __init__(self,
                 service_repository: ServiceRepository,
                 store_repository: StoreRepository):
        self.repository = service_repository
        self.store_repository = store_repository

    def create(self, request: ServiceCreateRequest, owner_id: str, store_id: str) -> ServiceResponse:
        store = self.store_repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found")
        
        if str(store.owner_id) != owner_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="only store owner can create services")
        
        service_data = {
            "store_id": store.id,
            "name" : request.name,
            "description": request.description,
            "price": request.price,
            "duration_minutes": request.duration_minutes
        }

        service = self.repository.create(service_data)
        return ServiceResponse.model_validate(service)
    
    def get_store_services(self, store_id: str) -> List[ServiceResponse]:
        store = self.store_repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found")
        
        services = self.repository.get_by_store(store_id, include_inactive= False)
        return [ServiceResponse.model_validate(service) for service in services]

    def update_service(self, 
                       service_id: str, 
                       store_id: str, 
                       owner_id: str, 
                       request: ServiceUpdateRequest) -> ServiceResponse:
        
        service =  self.repository.get_service_by_id(service_id)
        if not service or str(service.store_id) != store_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Service not found")
        
        store = self.store_repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found")
        
        if str(store.owner_id) != owner_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="only store owner can update services")
        
        update_dat = request.model_dump(exclude_unset=True)
        for field, value in update_dat.items():
            setattr(service, field, value)

        updated_service = self.repository.update(service)
        return ServiceResponse.model_validate(updated_service)
    

    def deactivate_service(self,
                           service_id: str,
                           store_id: str,
                           owner_id: str) -> ServiceResponse:
        
        service =  self.repository.get_service_by_id(service_id)
        if not service or str(service.store_id) != store_id:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Service not found")
        
        store = self.store_repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                                detail="Store not found")
        
        if str(store.owner_id) != owner_id:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN,
                                detail="only store owner can deactivate services")
        
        if not service.is_active:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                                detail="Service already inactive")
        
        service.is_active = False
        deactivated = self.repository.update(service)
        return ServiceResponse.model_validate(deactivated)