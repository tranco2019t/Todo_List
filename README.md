# Todo API

A comprehensive Todo application built with FastAPI, SQLAlchemy, and JWT authentication.

## Features

- ✅ User registration and authentication (JWT)
- ✅ CRUD operations for todos
- ✅ Todo filtering and search
- ✅ Due dates and tags
- ✅ Overdue and today's todos
- ✅ Soft delete
- ✅ Comprehensive test suite (21 tests)
- ✅ SQLite database

## Tech Stack

- **Backend**: FastAPI
- **Database**: SQLAlchemy + SQLite
- **Authentication**: JWT (PyJWT)
- **Testing**: pytest + TestClient
- **Password Hashing**: bcrypt

## Installation

1. Clone the repository:
```bash
git clone <repository-url>
cd todo-app
```

2. Create virtual environment:
```bash
python -m venv venv
venv\Scripts\activate  # Windows
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Copy environment file:
```bash
cp .env.example .env
```

5. Create database:
```bash
python -c "from models import user, todo; from core.database import engine, Base; Base.metadata.create_all(bind=engine)"
```

## Running the Application

Start the development server:
```bash
uvicorn main:app --reload
```

The API will be available at: http://127.0.0.1:8000

### API Documentation

- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc
- **OpenAPI Schema**: http://127.0.0.1:8000/openapi.json

## API Endpoints

### Authentication
- `POST /api/v1/auth/register` - Register new user
- `POST /api/v1/auth/login` - Login user
- `GET /api/v1/auth/me` - Get current user info

### Todos
- `GET /api/v1/todos` - List todos (with filtering/pagination)
- `POST /api/v1/todos` - Create new todo
- `GET /api/v1/todos/{id}` - Get todo by ID
- `PUT /api/v1/todos/{id}` - Update todo (full update)
- `PATCH /api/v1/todos/{id}` - Update todo (partial update)
- `DELETE /api/v1/todos/{id}` - Delete todo (soft delete)
- `GET /api/v1/todos/overdue` - Get overdue todos
- `GET /api/v1/todos/today` - Get today's todos

## Testing

Run the test suite:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=.
```

### Test Coverage

The test suite includes:
- **Authentication tests** (9 tests):
  - User registration (success, duplicate email, validation)
  - User login (success, wrong password, nonexistent user)
  - Get current user (success, no token, invalid token)

- **Todo tests** (12 tests):
  - CRUD operations (create, read, update, delete)
  - Validation (title length, required fields)
  - Authorization (wrong user access)
  - Filtering (done status, search, pagination)
  - Special endpoints (overdue, today)

**Total: 21 passing tests**

## Usage Examples

### Register User
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/auth/register" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "user@example.com",
    "password": "password123"
  }'
```

### Login
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/auth/login" \
  -H "Content-Type: application/x-www-form-urlencoded" \
  -d "username=user@example.com&password=password123"
```

### Create Todo
```bash
curl -X POST "http://127.0.0.1:8000/api/v1/todos" \
  -H "Authorization: Bearer YOUR_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Learn FastAPI",
    "description": "Complete the tutorial",
    "due_date": "2026-03-25T10:00:00",
    "tags": ["learning", "fastapi"]
  }'
```

### List Todos
```bash
curl -X GET "http://127.0.0.1:8000/api/v1/todos" \
  -H "Authorization: Bearer YOUR_TOKEN"
```

## Project Structure

```
todo-app/
├── core/
│   ├── __init__.py
│   ├── config.py          # App configuration
│   └── database.py        # Database setup
├── models/
│   ├── __init__.py
│   ├── user.py            # User model
│   └── todo.py            # Todo model
├── schemas/
│   ├── __init__.py
│   ├── user.py            # User schemas
│   └── todo.py            # Todo schemas
├── repositories/
│   ├── __init__.py
│   ├── user_repo.py       # User data access
│   └── todo_repo.py       # Todo data access
├── services/
│   ├── __init__.py
│   ├── auth_service.py    # Authentication logic
│   └── todo_service.py    # Todo business logic
├── routers/
│   ├── __init__.py
│   ├── auth_router.py     # Auth endpoints
│   └── todo_router.py     # Todo endpoints
├── tests/
│   ├── __init__.py
│   ├── conftest.py        # Test configuration
│   ├── test_auth.py       # Auth tests
│   └── test_todos.py      # Todo tests
├── main.py                # FastAPI app
├── requirements.txt       # Dependencies
├── pytest.ini            # Test configuration
├── .env.example          # Environment variables
└── README.md             # This file
```

## Development

### Database Migrations

If you modify models, recreate the database:
```bash
python -c "from models import user, todo; from core.database import engine, Base; Base.metadata.drop_all(bind=engine); Base.metadata.create_all(bind=engine)"
```

### Code Quality

Run tests before committing:
```bash
pytest
```

## License

MIT License