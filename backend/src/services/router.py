from fastapi import APIRouter, status, Depends
from sqlalchemy.orm import Session
from typing import List

from src.services.service import ServiceService
from src.core.dependencies import get_current_user_id
from src.core.database import get_db
from src.services.schemas.service import (ServiceResponse,
                                          ServiceCreateRequest,
                                          ServiceUpdateRequest)

router = APIRouter()

@router.post("", response_model=ServiceResponse, status_code=status.HTTP_201_CREATED)
def create_service(store_id: str,
                   request: ServiceCreateRequest,
                   user_id: str = Depends(get_current_user_id),
                   db: Session = Depends(get_db)):
    service = ServiceService(db)
    return service.create(request, user_id, store_id)

@router.get("", response_model=List[ServiceResponse])
def get_store_services(store_id: str,
                       db: Session = Depends(get_db)):
    service = ServiceService(db)
    return service.get_store_services(store_id)

@router.patch("/{service_id}", response_model=ServiceResponse)
def update_service(store_id: str,
                   service_id: str,
                   request: ServiceUpdateRequest,
                   user_id: str = Depends(get_current_user_id),
                   db: Session = Depends(get_db)):
    
    service = ServiceService(db)
    return service.update_service(service_id, store_id, user_id, request)

@router.delete("/{service_id}/deactivate", response_model=ServiceResponse)
def deactivate_service(store_id: str,
                       service_id: str,
                       user_id: str = Depends(get_current_user_id),
                       db: Session = Depends(get_db)):
    
    service = ServiceService(db)
    return service.deactivate_service(service_id, store_id, user_id)