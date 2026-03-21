"""
main.py chỉ làm 1 việc: khởi động app
Không có logic
Không có route cụ thể
Không có model
"""
from fastapi import FastAPI
from core.config import settings
from routers.todo_router import router as todo_router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    debug=settings.DEBUG,
)


# Đăng ký router vào app
# prefix="/api/v1" + prefix="/todos" trong router
# → /api/v1/todos
app.include_router(
    todo_router,
    prefix=settings.API_PREFIX,
)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}


@app.get("/", tags=["system"])
def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.VERSION,
        "docs": "/docs",
    }
"""
```

---

## Giải thích nhanh
```
Cấp 2 main.py (200+ dòng):     Cấp 3 main.py (30 dòng):
───────────────────────         ─────────────────────────
from fastapi import ...         from fastapi import FastAPI
class TodoCreate...             from core.config import settings
class TodoResponse...           from routers.todo_router import router
todos = {}
counter = 0                     app = FastAPI(...)
@app.post("/todos")             app.include_router(...)
@app.get("/todos")
@app.get("/todos/{id}")         @app.get("/health")
@app.put("/todos/{id}")         @app.get("/")
@app.delete("/todos/{id}")
""""""
```

---

## Kiểm tra cấu trúc thư mục lần cuối
```
todo-app/
├── main.py                ← sạch bong
├── core/
│   ├── __init__.py
│   └── config.py          ← settings
├── routers/
│   ├── __init__.py
│   └── todo_router.py     ← nhận request
├── schemas/
│   ├── __init__.py
│   └── todo.py            ← định nghĩa data
├── services/
│   ├── __init__.py
│   └── todo_service.py    ← xử lý logic
└── repositories/
    ├── __init__.py
    └── todo_repo.py       ← lưu data
"""