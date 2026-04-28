from fastapi import APIRouter, Depends
from src.bookings.schemas.booking import BookingCreateRequest, BookingResponse
from src.bookings.service import BookingService
from src.core.dependencies import get_booking_service, get_current_user_id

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
    booking_id: str,
    current_user_id: str = Depends(get_current_user_id),
    service: BookingService = Depends(get_booking_service),
):
    return service.cancel_booking(booking_id, client_id=current_user_id)