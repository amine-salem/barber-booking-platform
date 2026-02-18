import pytest
from sqlalchemy.orm import sessionmaker
from sqlalchemy import create_engine
from fastapi.testclient import TestClient

from src.main import app
from src.core.database import Base, get_db

#sperate db for test
TEST_DATABASE_URL = "postgresql://barber_user:barber_password@postgres:5432/barber_test_db"

#connection 
engine = create_engine(TEST_DATABASE_URL)

#build new DB session every time I call it
TestingSessionLocal = sessionmaker(autocommit = False, autoflush=False, bind=engine)


@pytest.fixture
def test_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def client(test_db):
    def override_get_db():
        try:
            db = TestingSessionLocal()
            yield db
        finally:
            db.close()
    app.dependency_overrides[get_db] = override_get_db
    yield TestClient(app)
    app.dependency_overrides.clear()