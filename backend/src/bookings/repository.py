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
    

    def get_by_client(
        self,
        client_id: UUID,
        status: Optional[BookingStatus] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
    ) -> list[Booking]:
        query = self.db.query(Booking).filter(Booking.client_id == client_id)
        return self._apply_filters(query, status, date_from, date_to)

    def get_by_barber(
        self,
        barber_id: UUID,
        status: Optional[BookingStatus] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
    ) -> list[Booking]:
        query = self.db.query(Booking).filter(Booking.barber_id == barber_id)
        return self._apply_filters(query, status, date_from, date_to)

    def get_by_store(
        self,
        store_id: UUID,
        status: Optional[BookingStatus] = None,
        date_from: Optional[date] = None,
        date_to: Optional[date] = None,
    ) -> list[Booking]:
        query = self.db.query(Booking).filter(Booking.store_id == store_id)
        return self._apply_filters(query, status, date_from, date_to)

    def _apply_filters(self, query, status, date_from, date_to) -> list[Booking]:
        if status:
            query = query.filter(Booking.status == status)
        if date_from:
            query = query.filter(Booking.booking_date >= date_from)
        if date_to:
            query = query.filter(Booking.booking_date <= date_to)
        return query.order_by(Booking.booking_date, Booking.start_time).all()