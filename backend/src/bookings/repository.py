from sqlalchemy.orm import Session
from sqlalchemy import and_
from datetime import date, time
from uuid import UUID
from typing import Optional

from src.bookings.domain.model import Booking, BookingStatus

class BookingRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, booking: Booking) -> Booking:
        self.db.add(booking)
        self.db.commit()
        self.db.refresh(booking)
        return booking

    def get_overlapping_bookings(
        self,
        barber_id: UUID,
        booking_date: date,
        start_time: time,
        end_time: time
    ) -> list[Booking]:
        return self.db.query(Booking).filter(
            and_(
                Booking.barber_id == barber_id,
                Booking.booking_date == booking_date,
                Booking.status.not_in([BookingStatus.CANCELLED, BookingStatus.NO_SHOW]),
                Booking.start_time < end_time,
                Booking.end_time > start_time,
            )
        ).all()
    
    def get_by_id(self, booking_id: UUID) -> Optional[Booking]:
        return self.db.query(Booking).filter(Booking.id == booking_id).first()

    def update(self, booking: Booking) -> Booking:
        self.db.commit()
        self.db.refresh(booking)
        return booking