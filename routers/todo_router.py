"""
Router = tầng nhận request và trả response
- Nhận dữ liệu từ client
- Gọi service xử lý
- Trả kết quả về client
- KHÔNG có logic xử lý ở đây
"""
from fastapi import APIRouter, Query
from typing import Optional

from schemas.todo import (
    TodoCreate,
    TodoUpdate,
    TodoResponse,
    PaginatedResponse,
)
from services import todo_service


# APIRouter thay cho @app trực tiếp
# prefix="/todos" → tất cả route bắt đầu bằng /todos
# tags=["todos"]  → nhóm lại trong Swagger UI
router = APIRouter(
    prefix="/todos",
    tags=["todos"],
)


# ────────────────────────────────────
# READ ALL
# ────────────────────────────────────
@router.get("", response_model=PaginatedResponse)
def list_todos(
    is_done: Optional[bool] = None,
    q: Optional[str] = None,
    sort: str = Query(default="created_at"),
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
):
    # Chỉ gọi service, không có logic
    return todo_service.get_all_todos(
        is_done=is_done,
        q=q,
        sort=sort,
        limit=limit,
        offset=offset,
    )


# ────────────────────────────────────
# CREATE
# ────────────────────────────────────
@router.post("", response_model=TodoResponse, status_code=201)
def create_todo(data: TodoCreate):
    return todo_service.create_todo(
        title=data.title,
        is_done=data.is_done,
    )


# ────────────────────────────────────
# READ ONE
# ────────────────────────────────────
@router.get("/{id}", response_model=TodoResponse)
def get_todo(id: int):
    return todo_service.get_todo_by_id(id)


# ────────────────────────────────────
# UPDATE
# ────────────────────────────────────
@router.put("/{id}", response_model=TodoResponse)
def update_todo(id: int, data: TodoCreate):
    return todo_service.update_todo(
        id=id,
        data={
            "title": data.title,
            "is_done": data.is_done,
        }
    )


# ────────────────────────────────────
# DELETE
# ────────────────────────────────────
@router.delete("/{id}", status_code=204)
def delete_todo(id: int):
    todo_service.delete_todo(id)
"""
```

---

## Giải thích nhanh

### `APIRouter` vs `app` trực tiếp
```
Cấp 2 dùng app:          Cấp 3 dùng APIRouter:
────────────────          ─────────────────────
@app.get("/todos")        router = APIRouter(prefix="/todos")
@app.post("/todos")       @router.get("")
@app.get("/todos/{id}")   @router.post("")
                          @router.get("/{id}")

Sau đó main.py:
app.include_router(router, prefix="/api/v1")

Kết quả URL:
/api/v1 + /todos + ""     = /api/v1/todos
/api/v1 + /todos + /{id}  = /api/v1/todos/1
```

### Router chỉ gọi service
```
Cấp 2 — logic trong router:    Cấp 3 — router gọi service:
────────────────────────        ────────────────────────────
@app.post("/todos")             @router.post("")
def create_todo(data):          def create_todo(data):
    global counter                  return todo_service
    counter += 1                        .create_todo(
    todo = {...}                            title=data.title,
    todos[counter] = todo                   is_done=data.is_done,
    return todo                         )
"""