from fastapi import APIRouter, status, Depends, Query
from typing import List, Optional
from datetime import date
from uuid import UUID

from src.core.dependencies import get_current_user_id, get_store_service, get_booking_service, get_store_staff_service
from src.stores.schemas.store import (StoreResponse,
                                      StoreCreateRequest,
                                      StoreUpdateRequest)
from src.stores.schemas.store_details import StoreDetailsResponse
from src.stores.service import StoreService
from src.bookings.service import BookingService
from src.bookings.domain.model import BookingStatus
from src.bookings.schemas.booking import BookingFilterParams, BookingResponse
from src.store_staff.schemas.staff import StaffResponse, AddBarberRequest
from src.store_staff.service import StoreStaffService

router = APIRouter()

@router.post("/", response_model= StoreResponse, status_code=status.HTTP_201_CREATED)
def create_store(request: StoreCreateRequest, 
                 user_id: str = Depends(get_current_user_id),
                 service: StoreService = Depends(get_store_service)):
    return service.create_store(request, user_id)


@router.get("/", response_model=List[StoreResponse])
def get_all_stores(skip: int = 0, 
                   limit: int = 100,
                   service: StoreService = Depends(get_store_service)):
    return service.get_all_stores(skip=skip, limit=limit)


@router.patch("/{store_id}", response_model=StoreResponse)
def update_store(store_id: str, 
                 request: StoreUpdateRequest,
                 user_id: str = Depends(get_current_user_id),
                 service: StoreService = Depends(get_store_service)):
    return service.update_store(store_id, user_id, request)

@router.delete("/{store_id}/deactivate", response_model=StoreResponse)
def deactivate_store(store_id: str,
                     owner_id: str = Depends(get_current_user_id),
                     service: StoreService = Depends(get_store_service)):
    return service.deactivate_store(store_id, owner_id)

@router.get("/{store_id}/details", response_model=StoreDetailsResponse)
def get_store_details(store_id: str,
                      service: StoreService = Depends(get_store_service)):
    return service.get_store_details(store_id)

@router.get("/{store_id}/bookings", response_model=list[BookingResponse])
def get_store_bookings(
    store_id: str,
    status: Optional[BookingStatus] = Query(default=None),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    current_user_id: str = Depends(get_current_user_id),
    service: BookingService = Depends(get_booking_service),
):
    filters = BookingFilterParams(status=status, date_from=date_from, date_to=date_to)
    return service.get_store_bookings(store_id, current_user_id, filters)


@router.post("/{store_id}/staff", response_model=StaffResponse, status_code=201)
def add_barber_to_store(
    store_id: UUID,
    request: AddBarberRequest,
    current_user_id: str = Depends(get_current_user_id),
    service: StoreStaffService = Depends(get_store_staff_service),
):
    return service.add_barber(store_id, request.barber_id, current_user_id)