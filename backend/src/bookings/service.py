from datetime import datetime, timezone, timedelta, date, time
from uuid import UUID
from fastapi import HTTPException, status

from src.bookings.domain.model import Booking, BookingStatus
from src.bookings.repository import BookingRepository
from src.bookings.schemas.booking import BookingCreateRequest, BookingFilterParams
from src.store_staff.repository import StoreStaffRepository
from src.services.repository import ServiceRepository
from src.working_hours.repository import WorkingHourRepository
from src.stores.repository import StoreRepository

class BookingService:
    def __init__(
        self,
        booking_repository: BookingRepository,
        store_staff_repository: StoreStaffRepository,
        service_repository: ServiceRepository,
        working_hours_repository: WorkingHourRepository,
        store_repository: StoreRepository,
    ):
        self.booking_repo = booking_repository
        self.store_staff_repo = store_staff_repository
        self.service_repo = service_repository
        self.working_hours_repo = working_hours_repository
        self.store_repository = store_repository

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
    

    def cancel_booking(self, booking_id: UUID, client_id: UUID) -> Booking:
        booking = self.booking_repo.get_by_id(booking_id)

        # Booking exists
        if not booking:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Booking not found"
            )

        # Client owns this booking
        if str(booking.client_id) != str(client_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You can only cancel your own bookings"
            )

        # Booking is in a cancellable state
        if booking.status not in [BookingStatus.PENDING, BookingStatus.CONFIRMED]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Cannot cancel a booking with status {booking.status.value}"
            )

        booking.status = BookingStatus.CANCELLED
        return self.booking_repo.update(booking)
    
    def get_client_bookings(
        self,
        client_id: UUID,
        filters: BookingFilterParams,
    ) -> list[Booking]:
        return self.booking_repo.get_by_client(
            client_id=client_id,
            status=filters.status,
            date_from=filters.date_from,
            date_to=filters.date_to,
        )

    def get_barber_schedule(
        self,
        barber_id: UUID,
        filters: BookingFilterParams,
    ) -> list[Booking]:
        return self.booking_repo.get_by_barber(
            barber_id=barber_id,
            status=filters.status,
            date_from=filters.date_from,
            date_to=filters.date_to,
        )

    def get_store_bookings(
        self,
        store_id: str,
        owner_id: str,
        filters: BookingFilterParams,
    ) -> list[Booking]:
        # Verify the owner actually owns this store
        store = self.store_repository.get_store_by_id(store_id)
        if not store:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Store not found"
            )
        if str(store.owner_id) != str(owner_id):
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not own this store"
            )
        return self.booking_repo.get_by_store(
            store_id=store_id,
            status=filters.status,
            date_from=filters.date_from,
            date_to=filters.date_to,
        )