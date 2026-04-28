from pydantic import BaseModel, UUID4, validator
from datetime import date, time
from typing import Optional
from src.bookings.domain.model import BookingStatus

class BookingCreateRequest(BaseModel):
    store_id: UUID4
    barber_id: UUID4
    service_id: UUID4
    booking_date: date
    start_time: time
    notes: Optional[str] = None

class BookingResponse(BaseModel):
    id: UUID4
    client_id: UUID4
    store_id: UUID4
    barber_id: UUID4
    service_id: UUID4
    booking_date: date
    start_time: time
    end_time: time
    status: BookingStatus
    notes: Optional[str]

    class Config:
        from_attributes = True

class BookingFilterParams(BaseModel):
    status: Optional[BookingStatus] = None
    date_from: Optional[date] = None
    date_to: Optional[date] = None