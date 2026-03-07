"""
Shared test fixtures for all tests
"""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.main import app
from src.core.database import Base, get_db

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