# Todo App API

Ứng dụng quản lý công việc (Todo) với FastAPI, hỗ trợ đa người dùng, deadline, tags và nhiều tính năng nâng cao.

## Tính năng

### ✅ Đã hoàn thành
- **Cấp 1**: Cơ bản (CRUD todos)
- **Cấp 2**: Database (SQLite + SQLAlchemy)
- **Cấp 3**: REST API chuẩn
- **Cấp 4**: Pagination + Search + Sort
- **Cấp 5**: Authentication + User riêng biệt
- **Cấp 6**: Nâng cao (due_date, tags, overdue, today)
- **Cấp 7**: Testing + Documentation + Deploy

### 🚧 Sắp tới
- **Cấp 8**: Soft delete

## Cài đặt và chạy

### Yêu cầu
- Python 3.8+
- pip

### 1. Clone repository
```bash
git clone <repository-url>
cd todo-app
```

### 2. Tạo virtual environment
```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Linux/Mac
source venv/bin/activate
```

### 3. Cài đặt dependencies
```bash
pip install -r requirements.txt
```

### 4. Chạy ứng dụng
```bash
# Development
uvicorn main:app --reload

# Production
uvicorn main:app --host 0.0.0.0 --port 8000
```

Ứng dụng sẽ chạy tại: http://127.0.0.1:8000

## API Documentation

### Authentication

#### POST /api/v1/auth/register
Đăng ký tài khoản mới.

**Request Body:**
```json
{
  "email": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "id": 1,
  "email": "user@example.com",
  "is_active": true,
  "created_at": "2026-03-21T12:00:00"
}
```

#### POST /api/v1/auth/login
Đăng nhập và nhận JWT token.

**Request Body:**
```json
{
  "username": "user@example.com",
  "password": "password123"
}
```

**Response:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer"
}
```

#### GET /api/v1/auth/me
Lấy thông tin user hiện tại (cần authentication).

**Headers:**
```
Authorization: Bearer <token>
```

### Todos

Tất cả endpoints todos đều yêu cầu authentication và chỉ trả về todos của user hiện tại.

#### GET /api/v1/todos
Lấy danh sách todos với phân trang, tìm kiếm, lọc.

**Query Parameters:**
- `q`: Tìm kiếm theo title
- `is_done`: Lọc theo trạng thái (true/false)
- `sort`: Sắp xếp (created_at, -created_at)
- `limit`: Số items per page (default: 10)
- `offset`: Bỏ qua số items (default: 0)

**Response:**
```json
{
  "items": [
    {
      "id": 1,
      "title": "Học FastAPI",
      "description": "Hoàn thành tutorial",
      "is_done": false,
      "due_date": "2026-03-25T10:00:00",
      "tags": ["learning", "fastapi"],
      "created_at": "2026-03-21T12:00:00",
      "updated_at": "2026-03-21T12:00:00"
    }
  ],
  "total": 1,
  "limit": 10,
  "offset": 0
}
```

#### POST /api/v1/todos
Tạo todo mới.

**Request Body:**
```json
{
  "title": "Học FastAPI",
  "description": "Hoàn thành tutorial",
  "is_done": false,
  "due_date": "2026-03-25T10:00:00",
  "tags": ["learning", "fastapi"]
}
```

#### GET /api/v1/todos/{id}
Lấy chi tiết một todo.

#### PATCH /api/v1/todos/{id}
Cập nhật một phần todo.

**Request Body:**
```json
{
  "title": "Updated title",
  "is_done": true
}
```

#### PUT /api/v1/todos/{id}
Cập nhật toàn bộ todo.

#### DELETE /api/v1/todos/{id}
Xóa todo.

#### POST /api/v1/todos/{id}/complete
Đánh dấu todo hoàn thành.

### Tính năng nâng cao

#### GET /api/v1/todos/overdue
Lấy danh sách todos quá hạn (due_date < now và is_done = false).

#### GET /api/v1/todos/today
Lấy danh sách todos cần làm hôm nay (due_date trong ngày hiện tại và is_done = false).

## Testing

### Chạy tất cả tests
```bash
pytest
```

### Chạy tests với coverage
```bash
pytest --cov=.
```

### Chạy tests cụ thể
```bash
# Auth tests
pytest tests/test_auth.py

# Todo tests
pytest tests/test_todos.py

# Single test
pytest tests/test_auth.py::test_register_success
```

## Docker

### Build và chạy với Docker
```bash
# Build image
docker build -t todo-app .

# Chạy container
docker run -p 8000:8000 todo-app
```

### Docker Compose (với PostgreSQL)
```bash
# Development
docker-compose -f docker-compose.dev.yml up

# Production
docker-compose up
```

## Cấu trúc dự án

```
todo-app/
├── alembic/              # Database migrations
├── core/                 # Core configuration
│   ├── config.py        # App settings
│   └── database.py      # Database connection
├── models/              # SQLAlchemy models
│   └── todo.py
│   └── user.py
├── repositories/        # Data access layer
│   ├── todo_repo.py
│   └── user_repo.py
├── routers/             # API routes
│   ├── auth_router.py
│   └── todo_router.py
├── schemas/             # Pydantic schemas
│   ├── auth.py
│   └── todo.py
├── services/            # Business logic
│   ├── auth_service.py
│   └── todo_service.py
├── tests/               # Test files
├── main.py              # FastAPI app
├── requirements.txt     # Python dependencies
├── Dockerfile           # Docker image
├── docker-compose.yml   # Docker services
└── README.md           # This file
```

## Environment Variables

Tạo file `.env` trong thư mục gốc:

```env
# Database
DATABASE_URL=sqlite:///./todos.db

# JWT
SECRET_KEY=your-secret-key-here
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# App
APP_NAME=Todo App
DEBUG=true
VERSION=1.0.0
API_PREFIX=/api/v1
```

## Contributing

1. Fork repository
2. Tạo feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Tạo Pull Request

## License

This project is licensed under the MIT License.