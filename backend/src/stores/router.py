from fastapi import APIRouter, status,Depends
from sqlalchemy.orm import Session
from typing import List

from src.core.database import get_db
from src.core.dependencies import get_current_user_id
from src.stores.schemas.store import (StoreResponse,
                                      StoreCreateRequest,
                                      StoreUpdateRequest)
from src.stores.service import StoreService

router = APIRouter()

@router.post("/", response_model= StoreResponse, status_code=status.HTTP_201_CREATED)
def create_store(request: StoreCreateRequest, 
                 user_id: str = Depends(get_current_user_id),
                 db: Session = Depends(get_db)):
    service = StoreService(db)
    return service.create_store(request, user_id)


@router.get("/", response_model=List[StoreResponse])
def get_all_stores(skip: int = 0, 
                   limit: int = 100,
                   db: Session = Depends(get_db)):
    service = StoreService(db)
    return service.get_all_stores(skip=skip, limit=limit)


@router.patch("/{store_id}", response_model=StoreResponse)
def update_store(store_id: str, 
                 request: StoreUpdateRequest,
                 user_id: str = Depends(get_current_user_id),
                 db: Session = Depends(get_db)):
    service = StoreService(db)
    return service.update_store(store_id, user_id, request)

@router.patch("/{store_id}/deactivate", response_model=StoreResponse)
def deactivate_store(store_id: str,
                     owner_id: str = Depends(get_current_user_id),
                     db: Session = Depends(get_db)):
    service = StoreService(db)
    return service.deactivate_store(store_id, owner_id)