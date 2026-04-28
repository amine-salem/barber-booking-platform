from datetime import datetime, timezone, timedelta, date, time
from uuid import UUID
from fastapi import HTTPException, status

from src.bookings.domain.model import Booking, BookingStatus
from src.bookings.repository import BookingRepository
from src.bookings.schemas.booking import BookingCreateRequest
from src.store_staff.repository import StoreStaffRepository
from src.services.repository import ServiceRepository
from src.working_hours.repository import WorkingHourRepository

class BookingService:
    def __init__(
        self,
        booking_repository: BookingRepository,
        store_staff_repository: StoreStaffRepository,
        service_repository: ServiceRepository,
        working_hours_repository: WorkingHourRepository,
    ):
        self.booking_repo = booking_repository
        self.store_staff_repo = store_staff_repository
        self.service_repo = service_repository
        self.working_hours_repo = working_hours_repository

    def create_booking(self, request: BookingCreateRequest, client_id: UUID) -> Booking:
        # Rule 1 — barber belongs to this store
        staff = self.store_staff_repo.get_active_staff(
            store_id=request.store_id,
            barber_id=request.barber_id
        )
        if not staff:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This barber does not work at this store"
            )

        # Rule 2 — booking is in the future
        booking_datetime = datetime.combine(request.booking_date, request.start_time)
        booking_datetime = booking_datetime.replace(tzinfo=timezone.utc)
        if booking_datetime <= datetime.now(timezone.utc):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking must be in the future"
            )

        # Rule 3 — service belongs to this store
        service = self.service_repo.get_service_by_id(request.service_id)
        if not service or str(service.store_id) != str(request.store_id):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="This service does not belong to this store"
            )

        # Calculate end_time
        end_datetime = booking_datetime + timedelta(minutes=service.duration_minutes)
        end_time = end_datetime.time()

        # Rule 4 + 5 — working hours check (barber hours override store hours)
        day_of_week = request.booking_date.weekday()  # 0=Monday, 6=Sunday
        working_hours = (
            self.working_hours_repo.get_barber_hours_for_day(request.barber_id, day_of_week)
            or self.working_hours_repo.get_store_hours_for_day(request.store_id, day_of_week)
        )
        if not working_hours:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="No working hours found for this barber on that day"
            )
        if request.start_time < working_hours.start_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking starts before working hours"
            )
        if end_time > working_hours.end_time:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Booking ends after working hours"
            )

        # Rule 6 — no double booking
        overlapping = self.booking_repo.get_overlapping_bookings(
            barber_id=request.barber_id,
            booking_date=request.booking_date,
            start_time=request.start_time,
            end_time=end_time,
        )
        if overlapping:
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="This barber is already booked for that time"
            )

        # All checks passed — create the booking
        booking = Booking(
            client_id=client_id,
            store_id=request.store_id,
            barber_id=request.barber_id,
            service_id=request.service_id,
            booking_date=request.booking_date,
            start_time=request.start_time,
            end_time=end_time,
            status=BookingStatus.PENDING,
            notes=request.notes,
        )
        return self.booking_repo.create(booking)