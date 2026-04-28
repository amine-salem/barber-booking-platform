from fastapi import APIRouter, Depends, Query
from src.bookings.schemas.booking import BookingCreateRequest, BookingResponse, BookingFilterParams
from src.bookings.service import BookingService
from src.bookings.domain.model import BookingStatus
from src.core.dependencies import get_booking_service, get_current_user_id
from uuid import UUID
from datetime import date
from typing import Optional

router = APIRouter()

@router.post("", response_model=BookingResponse, status_code=201)
def create_booking(
    request: BookingCreateRequest,
    current_user_id: str = Depends(get_current_user_id),
    service: BookingService = Depends(get_booking_service),
):
    return service.create_booking(request, client_id=current_user_id)


@router.patch("/{booking_id}/cancel", response_model=BookingResponse)
def cancel_booking(
    booking_id: UUID,
    current_user_id: str = Depends(get_current_user_id),
    service: BookingService = Depends(get_booking_service),
):
    return service.cancel_booking(booking_id, client_id=current_user_id)


@router.get("/my", response_model=list[BookingResponse])
def get_my_bookings(
    status: Optional[BookingStatus] = Query(default=None),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    current_user_id: str = Depends(get_current_user_id),
    service: BookingService = Depends(get_booking_service),
):
    filters = BookingFilterParams(status=status, date_from=date_from, date_to=date_to)
    return service.get_client_bookings(current_user_id, filters)


@router.get("/schedule", response_model=list[BookingResponse])
def get_my_schedule(
    status: Optional[BookingStatus] = Query(default=None),
    date_from: Optional[date] = Query(default=None),
    date_to: Optional[date] = Query(default=None),
    current_user_id: str = Depends(get_current_user_id),
    service: BookingService = Depends(get_booking_service),
):
    filters = BookingFilterParams(status=status, date_from=date_from, date_to=date_to)
    return service.get_barber_schedule(current_user_id, filters)


