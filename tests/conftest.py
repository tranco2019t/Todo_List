"""
Test configuration
"""
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient

from core.database import Base, get_db
from main import app
from models import user, todo  # Import để tạo tables


# Test database URL (in-memory SQLite)
TEST_DATABASE_URL = "sqlite:///./test.db"

# Create test engine
test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Create test session
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=test_engine)


@pytest.fixture(scope="function")
def db():
    """Create test database session"""
    # Create tables
    Base.metadata.create_all(bind=test_engine)

    # Create session
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.rollback()
        db.close()
        # Drop tables after test
        Base.metadata.drop_all(bind=test_engine)


@pytest.fixture(scope="function")
def client(db):
    """Create test client with test database"""

    def override_get_db():
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as c:
        yield c


@pytest.fixture(scope="function")
def test_user(client):
    """Create a test user and return user data with token"""
    user_data = {
        "email": "test@example.com",
        "password": "testpass123"
    }

    # Register
    response = client.post("/api/v1/auth/register", json=user_data)
    assert response.status_code == 201

    # Login
    login_data = {
        "username": "test@example.com",
        "password": "testpass123"
    }
    response = client.post("/api/v1/auth/login", data=login_data)
    assert response.status_code == 200

    token = response.json()["access_token"]
    return {
        "user": user_data,
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"}
    }


@pytest.fixture(scope="function")
def test_user2(client):
    """Create a second test user for isolation tests"""
    user_data = {
        "email": "test2@example.com",
        "password": "testpass123"
    }

    # Register
    response = client.post("/api/v1/auth/register", json=user_data)
    assert response.status_code == 201

    # Login
    login_data = {
        "username": "test2@example.com",
        "password": "testpass123"
    }
    response = client.post("/api/v1/auth/login", data=login_data)
    assert response.status_code == 200

    token = response.json()["access_token"]
    return {
        "user": user_data,
        "token": token,
        "headers": {"Authorization": f"Bearer {token}"}
    }