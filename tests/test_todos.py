"""
Test todo endpoints
"""
import pytest
from datetime import datetime, timedelta


def test_create_todo_success(client, test_user):
    """Test successful todo creation"""
    todo_data = {
        "title": "Test Todo",
        "description": "Test description",
        "is_done": False,
        "due_date": (datetime.utcnow() + timedelta(days=1)).isoformat(),
        "tags": ["test", "important"]
    }

    response = client.post("/api/v1/todos", json=todo_data, headers=test_user["headers"])

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == todo_data["title"]
    assert data["description"] == todo_data["description"]
    assert data["is_done"] == todo_data["is_done"]
    assert data["tags"] == todo_data["tags"]
    assert "id" in data
    assert "created_at" in data
    assert "updated_at" in data


def test_create_todo_minimal(client, test_user):
    """Test todo creation with minimal data"""
    todo_data = {
        "title": "Minimal Todo"
    }

    response = client.post("/api/v1/todos", json=todo_data, headers=test_user["headers"])

    assert response.status_code == 201
    data = response.json()
    assert data["title"] == todo_data["title"]
    assert data["description"] is None
    assert data["is_done"] is False
    assert data["tags"] == []


def test_create_todo_validation_title_too_short(client, test_user):
    """Test todo creation with title too short"""
    todo_data = {
        "title": "Hi"  # Too short
    }

    response = client.post("/api/v1/todos", json=todo_data, headers=test_user["headers"])

    assert response.status_code == 422
    assert "String should have at least 3 characters" in str(response.json())


def test_create_todo_validation_title_whitespace(client, test_user):
    """Test todo creation with title only whitespace"""
    todo_data = {
        "title": "   "  # Only whitespace
    }

    response = client.post("/api/v1/todos", json=todo_data, headers=test_user["headers"])

    assert response.status_code == 422


def test_create_todo_no_auth(client):
    """Test todo creation without authentication"""
    todo_data = {
        "title": "Test Todo"
    }

    response = client.post("/api/v1/todos", json=todo_data)

    assert response.status_code == 401


def test_get_todos_empty(client, test_user):
    """Test get todos when empty"""
    response = client.get("/api/v1/todos", headers=test_user["headers"])

    assert response.status_code == 200
    data = response.json()
    assert data["items"] == []
    assert data["total"] == 0
    assert data["limit"] == 10
    assert data["offset"] == 0


def test_get_todos_with_data(client, test_user):
    """Test get todos with data"""
    # Create a todo first
    todo_data = {
        "title": "Test Todo",
        "description": "Test description",
        "tags": ["test"]
    }
    client.post("/api/v1/todos", json=todo_data, headers=test_user["headers"])

    # Get todos
    response = client.get("/api/v1/todos", headers=test_user["headers"])

    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["total"] == 1
    assert data["items"][0]["title"] == todo_data["title"]
    assert data["items"][0]["tags"] == todo_data["tags"]


def test_get_todos_pagination(client, test_user):
    """Test todos pagination"""
    # Create multiple todos
    for i in range(5):
        todo_data = {"title": f"Todo {i}"}
        client.post("/api/v1/todos", json=todo_data, headers=test_user["headers"])

    # Get first page
    response = client.get("/api/v1/todos?limit=2&offset=0", headers=test_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2
    assert data["total"] == 5

    # Get second page
    response = client.get("/api/v1/todos?limit=2&offset=2", headers=test_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 2


def test_get_todos_filter_done(client, test_user):
    """Test filtering todos by is_done"""
    # Create done and undone todos
    client.post("/api/v1/todos", json={"title": "Done Todo", "is_done": True}, headers=test_user["headers"])
    client.post("/api/v1/todos", json={"title": "Undone Todo", "is_done": False}, headers=test_user["headers"])

    # Filter done
    response = client.get("/api/v1/todos?is_done=true", headers=test_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["is_done"] is True

    # Filter undone
    response = client.get("/api/v1/todos?is_done=false", headers=test_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert data["items"][0]["is_done"] is False


def test_get_todos_search(client, test_user):
    """Test searching todos"""
    client.post("/api/v1/todos", json={"title": "Python Task"}, headers=test_user["headers"])
    client.post("/api/v1/todos", json={"title": "Java Task"}, headers=test_user["headers"])

    response = client.get("/api/v1/todos?q=Python", headers=test_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 1
    assert "Python" in data["items"][0]["title"]


def test_get_todo_by_id(client, test_user):
    """Test get single todo by id"""
    # Create todo
    create_response = client.post("/api/v1/todos", json={"title": "Test Todo"}, headers=test_user["headers"])
    todo_id = create_response.json()["id"]

    # Get by id
    response = client.get(f"/api/v1/todos/{todo_id}", headers=test_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == todo_id
    assert data["title"] == "Test Todo"


def test_get_todo_by_id_not_found(client, test_user):
    """Test get todo by id that doesn't exist"""
    response = client.get("/api/v1/todos/999", headers=test_user["headers"])
    assert response.status_code == 404


def test_get_todo_by_id_wrong_user(client, test_user, test_user2):
    """Test get todo by id from wrong user"""
    # Create todo with user1
    create_response = client.post("/api/v1/todos", json={"title": "User1 Todo"}, headers=test_user["headers"])
    todo_id = create_response.json()["id"]

    # Try to get with user2
    response = client.get(f"/api/v1/todos/{todo_id}", headers=test_user2["headers"])
    assert response.status_code == 404


def test_update_todo_success(client, test_user):
    """Test successful todo update"""
    # Create todo
    create_response = client.post("/api/v1/todos", json={"title": "Original"}, headers=test_user["headers"])
    todo_id = create_response.json()["id"]

    # Update
    update_data = {
        "title": "Updated",
        "description": "Updated description",
        "is_done": True,
        "tags": ["updated"]
    }
    response = client.put(f"/api/v1/todos/{todo_id}", json=update_data, headers=test_user["headers"])

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == update_data["title"]
    assert data["description"] == update_data["description"]
    assert data["is_done"] == update_data["is_done"]
    assert data["tags"] == update_data["tags"]


def test_update_todo_partial(client, test_user):
    """Test partial todo update"""
    # Create todo
    create_response = client.post("/api/v1/todos", json={"title": "Original", "description": "Original desc"}, headers=test_user["headers"])
    todo_id = create_response.json()["id"]

    # Partial update
    update_data = {"title": "Partially Updated"}
    response = client.patch(f"/api/v1/todos/{todo_id}", json=update_data, headers=test_user["headers"])

    assert response.status_code == 200
    data = response.json()
    assert data["title"] == "Partially Updated"
    assert data["description"] == "Original desc"  # Unchanged


def test_update_todo_not_found(client, test_user):
    """Test update todo that doesn't exist"""
    update_data = {"title": "Updated"}
    response = client.put("/api/v1/todos/999", json=update_data, headers=test_user["headers"])
    assert response.status_code == 404


def test_update_todo_wrong_user(client, test_user, test_user2):
    """Test update todo from wrong user"""
    # Create with user1
    create_response = client.post("/api/v1/todos", json={"title": "User1 Todo"}, headers=test_user["headers"])
    todo_id = create_response.json()["id"]

    # Update with user2
    update_data = {"title": "Hacked"}
    response = client.put(f"/api/v1/todos/{todo_id}", json=update_data, headers=test_user2["headers"])
    assert response.status_code == 404


def test_delete_todo_success(client, test_user):
    """Test successful todo deletion (soft delete)"""
    # Create todo
    create_response = client.post("/api/v1/todos", json={"title": "To Delete"}, headers=test_user["headers"])
    todo_id = create_response.json()["id"]

    # Delete
    response = client.delete(f"/api/v1/todos/{todo_id}", headers=test_user["headers"])
    assert response.status_code == 204

    # Verify deleted (not in list)
    response = client.get("/api/v1/todos", headers=test_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert len(data["items"]) == 0


def test_delete_todo_not_found(client, test_user):
    """Test delete todo that doesn't exist"""
    response = client.delete("/api/v1/todos/999", headers=test_user["headers"])
    assert response.status_code == 404


def test_delete_todo_wrong_user(client, test_user, test_user2):
    """Test delete todo from wrong user"""
    # Create with user1
    create_response = client.post("/api/v1/todos", json={"title": "User1 Todo"}, headers=test_user["headers"])
    todo_id = create_response.json()["id"]

    # Delete with user2
    response = client.delete(f"/api/v1/todos/{todo_id}", headers=test_user2["headers"])
    assert response.status_code == 404


def test_get_overdue_todos(client, test_user):
    """Test get overdue todos"""
    # Create overdue todo
    past_date = (datetime.utcnow() - timedelta(days=1)).isoformat()
    client.post("/api/v1/todos", json={
        "title": "Overdue",
        "due_date": past_date,
        "is_done": False
    }, headers=test_user["headers"])

    # Create future todo
    future_date = (datetime.utcnow() + timedelta(days=1)).isoformat()
    client.post("/api/v1/todos", json={
        "title": "Future",
        "due_date": future_date,
        "is_done": False
    }, headers=test_user["headers"])

    response = client.get("/api/v1/todos/overdue", headers=test_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Overdue"


def test_get_today_todos(client, test_user):
    """Test get today's todos"""
    today = datetime.utcnow().date()
    today_start = datetime.combine(today, datetime.min.time()).isoformat()

    # Create today todo
    client.post("/api/v1/todos", json={
        "title": "Today Task",
        "due_date": today_start,
        "is_done": False
    }, headers=test_user["headers"])

    # Create other day todo
    tomorrow = (datetime.utcnow() + timedelta(days=1)).isoformat()
    client.post("/api/v1/todos", json={
        "title": "Tomorrow",
        "due_date": tomorrow,
        "is_done": False
    }, headers=test_user["headers"])

    response = client.get("/api/v1/todos/today", headers=test_user["headers"])
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["title"] == "Today Task"