"""
Shared test fixtures for all tests
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.main import app
from src.core.database import Base, get_db

from datetime import date, time, timedelta
from src.store_staff.domain.model import StoreStaff
from src.working_hours.domain.models import WorkingHour as WorkingHours
from src.bookings.domain.model import Booking, BookingStatus

# Test database
TEST_DATABASE_URL = "postgresql://barber_user:barber_password@postgres:5432/barber_test_db"

engine = create_engine(TEST_DATABASE_URL)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


@pytest.fixture(scope="function")
def test_db():
    """Create fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


@pytest.fixture(scope="function")
def client(test_db):
    """Test client with overridden database"""
    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()
    
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()


# ─── NEW FIXTURES FOR REDUCING DUPLICATION ─────────────────────────


@pytest.fixture
def authenticated_owner(client):
    """
    Create and return an authenticated owner with token.
    
    Returns:
        dict: {"token": str, "user_id": str}
    """
    client.post("/api/v1/users/register", json={
        "email": "owner@example.com",
        "password": "testpass123",
        "full_name": "Test Owner"
    })
    
    login_response = client.post("/api/v1/users/login", json={
        "email": "owner@example.com",
        "password": "testpass123"
    })
    
    data = login_response.json()
    token = data["access_token"]
    user_id = data["user"]["id"]
    
    # Upgrade to owner
    client.patch(
        "/api/v1/users/upgrade-to-owner",
        headers={"Authorization": f"Bearer {token}"}
    )
    
    return {"token": token, "user_id": user_id}


@pytest.fixture
def store_with_owner(client, authenticated_owner):
    """
    Create a store owned by authenticated_owner.
    
    Returns:
        dict: {"store_id": str, "owner_token": str, "owner_id": str}
    """
    token = authenticated_owner["token"]
    
    store_response = client.post(
        "/api/v1/stores",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Test Store"}
    )
    
    return {
        "store_id": store_response.json()["id"],
        "owner_token": token,
        "owner_id": authenticated_owner["user_id"]
    }


@pytest.fixture
def authenticated_barber(client):
    """
    Create and return an authenticated barber user.
    
    Returns:
        dict: {"token": str, "user_id": str}
    """
    client.post("/api/v1/users/register", json={
        "email": "barber@example.com",
        "password": "testpass123",
        "full_name": "Test Barber"
    })
    
    login_response = client.post("/api/v1/users/login", json={
        "email": "barber@example.com",
        "password": "testpass123"
    })
    
    data = login_response.json()
    return {"token": data["access_token"], "user_id": data["user"]["id"]}


def _next_weekday(weekday: int) -> date:
    """Get next occurrence of a weekday. 0=Monday, 6=Sunday."""
    today = date.today()
    days_ahead = weekday - today.weekday()
    if days_ahead <= 0:
        days_ahead += 7
    return today + timedelta(days=days_ahead)


@pytest.fixture
def authenticated_client(client):
    """New fixture — CLIENT role user."""
    client.post("/api/v1/users/register", json={
        "email": "client@example.com",
        "password": "testpass123",
        "full_name": "Test Client"
    })
    login_response = client.post("/api/v1/users/login", json={
        "email": "client@example.com",
        "password": "testpass123"
    })
    data = login_response.json()
    return {"token": data["access_token"], "user_id": data["user"]["id"]}


@pytest.fixture
def authenticated_barber2(client):
    """A second barber — not assigned to any store."""
    client.post("/api/v1/users/register", json={
        "email": "barber2@example.com",
        "password": "testpass123",
        "full_name": "Test Barber 2"
    })
    login_response = client.post("/api/v1/users/login", json={
        "email": "barber2@example.com",
        "password": "testpass123"
    })
    data = login_response.json()
    return {"token": data["access_token"], "user_id": data["user"]["id"]}


@pytest.fixture
def store_with_barber(client, store_with_owner, authenticated_barber):
    """
    Extends store_with_owner by:
    - Creating a 30min service
    - Adding the barber to store_staff
    - Adding Monday working hours (9am-6pm) for the barber
    """
    store_id = store_with_owner["store_id"]
    owner_token = store_with_owner["owner_token"]
    barber_id = authenticated_barber["user_id"]

    # Create a service in the store
    service_response = client.post(
        f"/api/v1/stores/{store_id}/services",
        headers={"Authorization": f"Bearer {owner_token}"},
        json={
            "name": "Haircut",
            "price": "20.00",
            "duration_minutes": 30
        }
    )
    service_id = service_response.json()["id"]

    # Add barber to store_staff directly via DB
    db = TestingSessionLocal()
    try:
        staff = StoreStaff(
            store_id=store_id,
            barber_id=barber_id,
            is_active=True,
        )
        db.add(staff)

        # Monday working hours 9am-6pm
        hours = WorkingHours(
            store_id=store_id,
            barber_id=barber_id,
            day_of_week=0,
            start_time=time(9, 0),
            end_time=time(18, 0),
            is_active=True,
        )
        db.add(hours)
        db.commit()
    finally:
        db.close()

    return {
        "store_id": store_id,
        "owner_token": owner_token,
        "barber_id": barber_id,
        "barber_token": authenticated_barber["token"],
        "service_id": service_id,
    }


@pytest.fixture
def other_store_service(client, authenticated_owner):
    """A service that belongs to a completely different store."""
    token = authenticated_owner["token"]

    # We need a second owner for a second store — reuse authenticated_owner
    # but create a new store
    store_response = client.post(
        "/api/v1/stores",
        headers={"Authorization": f"Bearer {token}"},
        json={"name": "Other Store"}
    )
    other_store_id = store_response.json()["id"]

    service_response = client.post(
        f"/api/v1/stores/{other_store_id}/services",
        headers={"Authorization": f"Bearer {token}"},
        json={
            "name": "Other Service",
            "price": "15.00",
            "duration_minutes": 30
        }
    )
    return {"id": service_response.json()["id"]}


@pytest.fixture
def existing_booking(store_with_barber, authenticated_client):
    """A confirmed booking for next Monday 10:00-10:30."""
    next_monday = _next_weekday(0)
    db = TestingSessionLocal()
    try:
        booking = Booking(
            client_id=authenticated_client["user_id"],
            store_id=store_with_barber["store_id"],
            barber_id=store_with_barber["barber_id"],
            service_id=store_with_barber["service_id"],
            booking_date=next_monday,
            start_time=time(10, 0),
            end_time=time(10, 30),
            status=BookingStatus.CONFIRMED,
        )
        db.add(booking)
        db.commit()
        db.refresh(booking)
        return booking
    finally:
        db.close()


@pytest.fixture
def authenticated_owner2(client):
    """A second owner who owns no stores."""
    client.post("/api/v1/users/register", json={
        "email": "owner2@example.com",
        "password": "testpass123",
        "full_name": "Test Owner 2"
    })
    login_response = client.post("/api/v1/users/login", json={
        "email": "owner2@example.com",
        "password": "testpass123"
    })
    data = login_response.json()
    token = data["access_token"]
    user_id = data["user"]["id"]

    client.patch(
        "/api/v1/users/upgrade-to-owner",
        headers={"Authorization": f"Bearer {token}"}
    )
    return {"token": token, "user_id": user_id}