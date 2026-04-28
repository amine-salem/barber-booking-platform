
from tests.conftest import client
from datetime import time
from src.bookings.domain.model import Booking, BookingStatus
from tests.conftest import _next_weekday, TestingSessionLocal


class TestCreateBooking:

    def _booking_payload(self, store_with_barber, start_hour=11, start_minute=0):
        """Helper to build a valid booking payload."""
        next_monday = _next_weekday(0)
        return {
            "store_id": str(store_with_barber["store_id"]),
            "barber_id": str(store_with_barber["barber_id"]),
            "service_id": str(store_with_barber["service_id"]),
            "booking_date": str(next_monday),
            "start_time": f"{start_hour:02d}:{start_minute:02d}:00",
        }

    def _auth_header(self, authenticated_client):
        return {"Authorization": f"Bearer {authenticated_client['token']}"}

    # -------------------------
    # Happy path
    # -------------------------

    def test_create_booking_success(self, client, authenticated_client, store_with_barber):
        payload = self._booking_payload(store_with_barber)
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 201
        data = response.json()
        assert data["status"] == "PENDING"
        assert data["start_time"] == "11:00:00"
        assert data["end_time"] == "11:30:00"
        assert data["store_id"] == str(store_with_barber["store_id"])
        assert data["barber_id"] == str(store_with_barber["barber_id"])

    # -------------------------
    # Rule 1 — barber not in store
    # -------------------------

    def test_barber_not_in_store(self, client, authenticated_client, store_with_barber, authenticated_barber2):
        payload = self._booking_payload(store_with_barber)
        payload["barber_id"] = str(authenticated_barber2["user_id"])
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 400
        assert "does not work at this store" in response.json()["detail"]

    # -------------------------
    # Rule 2 — past booking
    # -------------------------

    def test_booking_date_in_past(self, client, authenticated_client, store_with_barber):
        payload = self._booking_payload(store_with_barber)
        payload["booking_date"] = "2020-01-06"  # past Monday
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 400
        assert "future" in response.json()["detail"]

    # -------------------------
    # Rule 3 — service not in store
    # -------------------------

    def test_service_from_different_store(self, client, authenticated_client, store_with_barber, other_store_service):
        payload = self._booking_payload(store_with_barber)
        payload["service_id"] = str(other_store_service["id"])
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 400
        assert "does not belong to this store" in response.json()["detail"]

    # -------------------------
    # Rule 4+5 — working hours
    # -------------------------

    def test_no_working_hours_on_that_day(self, client, authenticated_client, store_with_barber):
        """Barber only has Monday hours — Tuesday should fail."""
        next_tuesday = _next_weekday(1)
        payload = self._booking_payload(store_with_barber)
        payload["booking_date"] = str(next_tuesday)
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 400
        assert "working hours" in response.json()["detail"]

    def test_booking_starts_before_working_hours(self, client, authenticated_client, store_with_barber):
        """Barber starts at 9am — 8am should fail."""
        payload = self._booking_payload(store_with_barber, start_hour=8)
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 400
        assert "before working hours" in response.json()["detail"]

    def test_booking_ends_after_working_hours(self, client, authenticated_client, store_with_barber):
        """Barber ends at 6pm — 5:45 start with 30min service ends at 6:15, should fail."""
        payload = self._booking_payload(store_with_barber, start_hour=17, start_minute=45)
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 400
        assert "after working hours" in response.json()["detail"]

    # -------------------------
    # Rule 6 — double booking
    # -------------------------

    def test_exact_same_slot_blocked(self, client, authenticated_client, store_with_barber, existing_booking):
        """Exact same time as existing confirmed booking."""
        payload = self._booking_payload(store_with_barber, start_hour=10)
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 409
        assert "already booked" in response.json()["detail"]

    def test_overlapping_slot_blocked(self, client, authenticated_client, store_with_barber, existing_booking):
        """Existing booking is 10:00-10:30 — starting at 10:15 overlaps."""
        payload = self._booking_payload(store_with_barber, start_hour=10, start_minute=15)
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 409
        assert "already booked" in response.json()["detail"]

    def test_back_to_back_allowed(self, client, authenticated_client, store_with_barber, existing_booking):
        """Existing booking is 10:00-10:30 — starting at 10:30 should be allowed."""
        payload = self._booking_payload(store_with_barber, start_hour=10, start_minute=30)
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 201

    # -------------------------
    # Cancelled/no-show don't block
    # -------------------------

    def test_cancelled_booking_does_not_block_slot(self, client, authenticated_client, store_with_barber):
        """Insert a cancelled booking directly, then book the same slot — should succeed."""
        next_monday = _next_weekday(0)
        db = TestingSessionLocal()
        try:
            cancelled = Booking(
                client_id=authenticated_client["user_id"],
                store_id=store_with_barber["store_id"],
                barber_id=store_with_barber["barber_id"],
                service_id=store_with_barber["service_id"],
                booking_date=next_monday,
                start_time=time(10, 0),
                end_time=time(10, 30),
                status=BookingStatus.CANCELLED,
            )
            db.add(cancelled)
            db.commit()
        finally:
            db.close()

        payload = self._booking_payload(store_with_barber, start_hour=10)
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 201

    def test_no_show_booking_does_not_block_slot(self, client, authenticated_client, store_with_barber):
        """Insert a no-show booking directly, then book the same slot — should succeed."""
        next_monday = _next_weekday(0)
        db = TestingSessionLocal()
        try:
            no_show = Booking(
                client_id=authenticated_client["user_id"],
                store_id=store_with_barber["store_id"],
                barber_id=store_with_barber["barber_id"],
                service_id=store_with_barber["service_id"],
                booking_date=next_monday,
                start_time=time(10, 0),
                end_time=time(10, 30),
                status=BookingStatus.NO_SHOW,
            )
            db.add(no_show)
            db.commit()
        finally:
            db.close()

        payload = self._booking_payload(store_with_barber, start_hour=10)
        response = client.post(
            "/api/v1/bookings",
            json=payload,
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 201



class TestCancelBooking:

    def _auth_header(self, user):
        return {"Authorization": f"Bearer {user['token']}"}

    def test_cancel_booking_success(self, client, authenticated_client, existing_booking):
        response = client.patch(
            f"/api/v1/bookings/{existing_booking.id}/cancel",
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 200
        assert response.json()["status"] == "CANCELLED"

    def test_cancel_nonexistent_booking(self, client, authenticated_client):
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.patch(
            f"/api/v1/bookings/{fake_id}/cancel",
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_cancel_someone_elses_booking(self, client, authenticated_barber, existing_booking):
        """Barber tries to cancel a client's booking — should be forbidden."""
        response = client.patch(
            f"/api/v1/bookings/{existing_booking.id}/cancel",
            headers=self._auth_header(authenticated_barber)
        )
        assert response.status_code == 403
        assert "own bookings" in response.json()["detail"]

    def test_cancel_already_cancelled_booking(self, client, authenticated_client, existing_booking):
        """Cancel it once, then try again — second cancel should fail."""
        # First cancel
        client.patch(
            f"/api/v1/bookings/{existing_booking.id}/cancel",
            headers=self._auth_header(authenticated_client)
        )
        # Second cancel
        response = client.patch(
            f"/api/v1/bookings/{existing_booking.id}/cancel",
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 400
        assert "Cannot cancel" in response.json()["detail"]

    def test_cancel_completed_booking(self, client, authenticated_client, store_with_barber):
        """A COMPLETED booking cannot be cancelled."""
        next_monday = _next_weekday(0)
        db = TestingSessionLocal()
        try:
            completed = Booking(
                client_id=authenticated_client["user_id"],
                store_id=store_with_barber["store_id"],
                barber_id=store_with_barber["barber_id"],
                service_id=store_with_barber["service_id"],
                booking_date=next_monday,
                start_time=time(10, 0),
                end_time=time(10, 30),
                status=BookingStatus.COMPLETED,
            )
            db.add(completed)
            db.commit()
            db.refresh(completed)
            booking_id = completed.id
        finally:
            db.close()

        response = client.patch(
            f"/api/v1/bookings/{booking_id}/cancel",
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 400
        assert "Cannot cancel" in response.json()["detail"]


class TestListingEndpoints:

    def _auth_header(self, user):
        return {"Authorization": f"Bearer {user['token']}"}

    # ── US10: client views their bookings ──

    def test_client_sees_own_bookings(self, client, authenticated_client, store_with_barber, existing_booking):
        response = client.get(
            "/api/v1/bookings/my",
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["id"] == str(existing_booking.id)

    def test_client_sees_empty_list_when_no_bookings(self, client, authenticated_client):
        response = client.get(
            "/api/v1/bookings/my",
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 200
        assert response.json() == []

    def test_client_filters_by_status(self, client, authenticated_client, store_with_barber, existing_booking):
        response = client.get(
            "/api/v1/bookings/my?status=CONFIRMED",
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 200
        assert len(response.json()) == 1

        response = client.get(
            "/api/v1/bookings/my?status=CANCELLED",
            headers=self._auth_header(authenticated_client)
        )
        assert response.status_code == 200
        assert len(response.json()) == 0

    # ── US13: barber views their schedule ──

    def test_barber_sees_own_schedule(self, client, store_with_barber, existing_booking):
        response = client.get(
            "/api/v1/bookings/schedule",
            headers=self._auth_header({"token": store_with_barber["barber_token"]})
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["barber_id"] == str(store_with_barber["barber_id"])

    def test_barber_filters_by_date(self, client, store_with_barber, existing_booking):
        next_monday = _next_weekday(0)
        response = client.get(
            f"/api/v1/bookings/schedule?date_from={next_monday}&date_to={next_monday}",
            headers=self._auth_header({"token": store_with_barber["barber_token"]})
        )
        assert response.status_code == 200
        assert len(response.json()) == 1

        # A date range that excludes the booking
        response = client.get(
            "/api/v1/bookings/schedule?date_from=2020-01-01&date_to=2020-01-31",
            headers=self._auth_header({"token": store_with_barber["barber_token"]})
        )
        assert response.status_code == 200
        assert len(response.json()) == 0

    # ── US12: owner views store bookings ──

    def test_owner_sees_store_bookings(self, client, store_with_barber, existing_booking):
        response = client.get(
            f"/api/v1/stores/{store_with_barber['store_id']}/bookings",
            headers=self._auth_header({"token": store_with_barber["owner_token"]})
        )
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["store_id"] == str(store_with_barber["store_id"])

    def test_owner_cannot_see_other_store_bookings(self, client, authenticated_owner2, store_with_barber):
        """An owner trying to access a store they don't own."""
        response = client.get(
            f"/api/v1/stores/{store_with_barber['store_id']}/bookings",
            headers=self._auth_header(authenticated_owner2)
        )
        assert response.status_code == 403
        assert "do not own" in response.json()["detail"]

    def test_store_not_found(self, client, store_with_barber):
        fake_id = "00000000-0000-0000-0000-000000000000"
        response = client.get(
            f"/api/v1/stores/{fake_id}/bookings",
            headers=self._auth_header({"token": store_with_barber["owner_token"]})
        )
        assert response.status_code == 404