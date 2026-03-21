"""
Test todo endpoints
"""
import pytest
from fastapi.testclient import TestClient


def test_create_todo_success(client: TestClient, auth_headers):
    """Test successful todo creation"""
    response = client.post(
        "/api/v1/todos",
        json={
            "title": "Test Todo",
            "description": "Test description",
            "is_done": False,
            "due_date": "2026-03-25T10:00:00",
            "tags": ["test", "important"]
        },
        headers=auth_headers
    )

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Test Todo"
    assert data["description"] == "Test description"
    assert data["is_done"] is False
    assert data["due_date"] == "2026-03-25T10:00:00"
    assert data["tags"] == ["test", "important"]
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_create_todo_validation_error(client: TestClient, auth_headers):
    """Test todo creation with validation errors"""
    # Test title with only whitespace
    response = client.post(
        "/api/v1/todos",
        json={
            "title": "   ",  # Only whitespace should fail
            "is_done": False
        },
        headers=auth_headers
    )

    assert response.status_code == 422
    assert "Title không được chỉ có khoảng trắng" in str(response.json())


def test_create_todo_no_auth(client: TestClient):
    """Test todo creation without authentication fails"""
    response = client.post(
        "/api/v1/todos",
        json={
            "title": "Test Todo",
            "is_done": False
        }
    )

    assert response.status_code == 401
    assert "Not authenticated" in response.json()["detail"]


def test_get_todos_list(client: TestClient, auth_headers):
    """Test getting list of todos"""
    # Create some todos first
    client.post(
        "/api/v1/todos",
        json={"title": "Todo 1", "is_done": False},
        headers=auth_headers
    )
    client.post(
        "/api/v1/todos",
        json={"title": "Todo 2", "is_done": True},
        headers=auth_headers
    )

    response = client.get("/api/v1/todos", headers=auth_headers)

    assert response.status_code == 200
    data = response.json()
    assert "items" in data
    assert "total" in data
    assert "limit" in data
    assert "offset" in data
    assert len(data["items"]) == 2


def test_get_todos_filter_by_done(client: TestClient, auth_headers):
    """Test filtering todos by is_done status"""
    # Create todos with different statuses
    client.post(
        "/api/v1/todos",
        json={"title": "Done Todo", "is_done": True},
        headers=auth_headers
    )
    client.post(
        "/api/v1/todos",
        json={"title": "Pending Todo", "is_done": False},
        headers=auth_headers
    )

    # Filter by done
    response = client.get("/api/v1/todos?is_done=true", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "Done Todo"

    # Filter by not done
    response = client.get("/api/v1/todos?is_done=false", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "Pending Todo"


def test_get_todos_search(client: TestClient, auth_headers):
    """Test searching todos by title"""
    # Create todos
    client.post(
        "/api/v1/todos",
        json={"title": "Learn Python", "is_done": False},
        headers=auth_headers
    )
    client.post(
        "/api/v1/todos",
        json={"title": "Learn FastAPI", "is_done": False},
        headers=auth_headers
    )
    client.post(
        "/api/v1/todos",
        json={"title": "Buy groceries", "is_done": False},
        headers=auth_headers
    )

    # Search for "Learn"
    response = client.get("/api/v1/todos?q=Learn", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    titles = [item["title"] for item in data["items"]]
    assert "Learn Python" in titles
    assert "Learn FastAPI" in titles


def test_get_todo_by_id(client: TestClient, auth_headers):
    """Test getting a specific todo by ID"""
    # Create a todo
    create_response = client.post(
        "/api/v1/todos",
        json={"title": "Specific Todo", "is_done": False},
        headers=auth_headers
    )
    todo_id = create_response.json()["id"]

    # Get the todo
    response = client.get(f"/api/v1/todos/{todo_id}", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == todo_id
    assert data["title"] == "Specific Todo"


def test_get_todo_not_found(client: TestClient, auth_headers):
    """Test getting non-existent todo returns 404"""
    response = client.get("/api/v1/todos/99999", headers=auth_headers)
    assert response.status_code == 404
    assert "Không tìm thấy todo" in response.json()["detail"]


def test_update_todo(client: TestClient, auth_headers):
    """Test updating a todo"""
    # Create a todo
    create_response = client.post(
        "/api/v1/todos",
        json={"title": "Original Title", "is_done": False},
        headers=auth_headers
    )
    todo_id = create_response.json()["id"]

    # Update the todo
    update_response = client.patch(
        f"/api/v1/todos/{todo_id}",
        json={"title": "Updated Title", "is_done": True},
        headers=auth_headers
    )
    assert update_response.status_code == 200
    data = update_response.json()
    assert data["title"] == "Updated Title"
    assert data["is_done"] is True


def test_delete_todo(client: TestClient, auth_headers):
    """Test deleting a todo"""
    # Create a todo
    create_response = client.post(
        "/api/v1/todos",
        json={"title": "Todo to Delete", "is_done": False},
        headers=auth_headers
    )
    todo_id = create_response.json()["id"]

    # Delete the todo
    delete_response = client.delete(f"/api/v1/todos/{todo_id}", headers=auth_headers)
    assert delete_response.status_code == 204

    # Verify it's gone
    get_response = client.get(f"/api/v1/todos/{todo_id}", headers=auth_headers)
    assert get_response.status_code == 404


def test_complete_todo(client: TestClient, auth_headers):
    """Test marking todo as complete"""
    # Create a todo
    create_response = client.post(
        "/api/v1/todos",
        json={"title": "Todo to Complete", "is_done": False},
        headers=auth_headers
    )
    todo_id = create_response.json()["id"]

    # Complete the todo
    complete_response = client.post(f"/api/v1/todos/{todo_id}/complete", headers=auth_headers)
    assert complete_response.status_code == 200
    data = complete_response.json()
    assert data["is_done"] is True


def test_get_overdue_todos(client: TestClient, auth_headers):
    """Test getting overdue todos"""
    # Create an overdue todo
    client.post(
        "/api/v1/todos",
        json={
            "title": "Overdue Todo",
            "is_done": False,
            "due_date": "2026-03-20T10:00:00"  # Past date
        },
        headers=auth_headers
    )

    # Create a non-overdue todo
    client.post(
        "/api/v1/todos",
        json={
            "title": "Future Todo",
            "is_done": False,
            "due_date": "2026-03-25T10:00:00"  # Future date
        },
        headers=auth_headers
    )

    response = client.get("/api/v1/todos/overdue", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Overdue Todo"


def test_get_today_todos(client: TestClient, auth_headers):
    """Test getting today's todos"""
    from datetime import datetime

    # Create a todo due today
    today_str = datetime.now().strftime('%Y-%m-%dT%H:%M:%S')
    client.post(
        "/api/v1/todos",
        json={
            "title": "Today Todo",
            "is_done": False,
            "due_date": today_str
        },
        headers=auth_headers
    )

    # Create a todo due tomorrow
    tomorrow_str = (datetime.now().replace(day=datetime.now().day + 1)).strftime('%Y-%m-%dT%H:%M:%S')
    client.post(
        "/api/v1/todos",
        json={
            "title": "Tomorrow Todo",
            "is_done": False,
            "due_date": tomorrow_str
        },
        headers=auth_headers
    )

    response = client.get("/api/v1/todos/today", headers=auth_headers)
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Today Todo"


def test_user_isolation(client: TestClient, db):
    """Test that users can only see their own todos"""
    from models.user import User
    from services.auth_service import create_access_token

    # Create first user
    user1 = User(
        email="user1@example.com",
        hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/Le0Kdsk2uK3VzKjnO"
    )
    db.add(user1)
    db.commit()

    # Create second user
    user2 = User(
        email="user2@example.com",
        hashed_password="$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/Le0Kdsk2uK3VzKjnO"
    )
    db.add(user2)
    db.commit()

    # Create todo for first user
    auth_headers_user1 = {"Authorization": f"Bearer {create_access_token(data={'sub': 'user1@example.com'})}"}
    client.post(
        "/api/v1/todos",
        json={"title": "User1 Todo", "is_done": False},
        headers=auth_headers_user1
    )

    # Create todo for second user
    auth_headers_user2 = {"Authorization": f"Bearer {create_access_token(data={'sub': 'user2@example.com'})}"}
    client.post(
        "/api/v1/todos",
        json={"title": "User2 Todo", "is_done": False},
        headers=auth_headers_user2
    )

    # User1 should only see their todo
    response = client.get("/api/v1/todos", headers=auth_headers_user1)
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "User1 Todo"

    # User2 should only see their todo
    response = client.get("/api/v1/todos", headers=auth_headers_user2)
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["title"] == "User2 Todo"