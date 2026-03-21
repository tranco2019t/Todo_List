"""
Test authentication endpoints
"""
import pytest


def test_register_success(client):
    """Test successful user registration"""
    user_data = {
        "email": "newuser@example.com",
        "password": "password123"
    }

    response = client.post("/api/v1/auth/register", json=user_data)

    assert response.status_code == 201
    data = response.json()
    assert data["email"] == user_data["email"]
    assert "id" in data
    assert "created_at" in data
    assert "password" not in data  # Password should not be returned


def test_register_duplicate_email(client, test_user):
    """Test registration with duplicate email fails"""
    user_data = {
        "email": "test@example.com",  # Same as test_user
        "password": "password123"
    }

    response = client.post("/api/v1/auth/register", json=user_data)

    assert response.status_code == 400
    assert "Email đã được đăng ký" in response.json()["detail"]


def test_register_invalid_email(client):
    """Test registration with invalid email"""
    user_data = {
        "email": "invalid-email",
        "password": "password123"
    }

    response = client.post("/api/v1/auth/register", json=user_data)

    assert response.status_code == 422  # Validation error


def test_register_short_password(client):
    """Test registration with short password"""
    user_data = {
        "email": "user@example.com",
        "password": "123"  # Too short
    }

    response = client.post("/api/v1/auth/register", json=user_data)

    assert response.status_code == 422


def test_login_success(client, test_user):
    """Test successful login"""
    login_data = {
        "username": test_user["user"]["email"],
        "password": test_user["user"]["password"]
    }

    response = client.post("/api/v1/auth/login", data=login_data)

    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert "token_type" in data
    assert data["token_type"] == "bearer"


def test_login_wrong_password(client, test_user):
    """Test login with wrong password"""
    login_data = {
        "username": test_user["user"]["email"],
        "password": "wrongpassword"
    }

    response = client.post("/api/v1/auth/login", data=login_data)

    assert response.status_code == 401
    assert "Email hoặc mật khẩu không đúng" in response.json()["detail"]


def test_login_nonexistent_user(client):
    """Test login with nonexistent user"""
    login_data = {
        "username": "nonexistent@example.com",
        "password": "password123"
    }

    response = client.post("/api/v1/auth/login", data=login_data)

    assert response.status_code == 401


def test_get_current_user(client, test_user):
    """Test get current user info"""
    response = client.get("/api/v1/auth/me", headers=test_user["headers"])

    assert response.status_code == 200
    data = response.json()
    assert data["email"] == test_user["user"]["email"]
    assert "id" in data
    assert "password" not in data


def test_get_current_user_no_token(client):
    """Test get current user without token"""
    response = client.get("/api/v1/auth/me")

    assert response.status_code == 401


def test_get_current_user_invalid_token(client):
    """Test get current user with invalid token"""
    headers = {"Authorization": "Bearer invalid_token"}
    response = client.get("/api/v1/auth/me", headers=headers)

    assert response.status_code == 401