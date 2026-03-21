"""
Router Cấp 4:
Thêm db: Session = Depends(get_db)
Truyền db xuống service
"""
from fastapi import APIRouter, Query, Depends
from typing import Optional
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.todo import (
    TodoCreate,
    TodoUpdate,
    TodoResponse,
    PaginatedResponse,
)
from services import todo_service
from services.auth_service import get_current_user  # ← phải có dòng này
from models.user import User                        # ← phải có dòng này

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
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return todo_service.get_all_todos(
        db=db,
        owner_id=current_user.id,
        is_done=is_done,
        q=q,
        sort=sort,
        limit=limit,
        offset=offset,
    )


# ────────────────────────────────────
# OVERDUE TODOS
# ────────────────────────────────────
@router.get("/overdue", response_model=list[TodoResponse])
def get_overdue_todos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return todo_service.get_overdue_todos(db, current_user.id)


# ────────────────────────────────────
# TODAY TODOS
# ────────────────────────────────────
@router.get("/today", response_model=list[TodoResponse])
def get_today_todos(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return todo_service.get_today_todos(db, current_user.id)


# ────────────────────────────────────
# CREATE
# ────────────────────────────────────
@router.post("", response_model=TodoResponse, status_code=201)
def create_todo(
    data: TodoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),  # ← phải có dòng này
):
    return todo_service.create_todo(
        db=db,
        title=data.title,
        description=data.description,
        is_done=data.is_done,
        owner_id=current_user.id,  # ← phải có dòng này
        due_date=data.due_date,
        tags=data.tags,
    )

# ────────────────────────────────────
# READ ONE
# ────────────────────────────────────
@router.get("/{id}", response_model=TodoResponse)
def get_todo(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return todo_service.get_todo_by_id(db, id, current_user.id)


# ────────────────────────────────────
# UPDATE TOÀN BỘ (PUT)
# ────────────────────────────────────
@router.put("/{id}", response_model=TodoResponse)
def update_todo(
    id: int,
    data: TodoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return todo_service.update_todo(
        db=db,
        id=id,
        owner_id=current_user.id,
        data={
            "title": data.title,
            "is_done": data.is_done,
        }
    )


# ────────────────────────────────────
# UPDATE MỘT PHẦN (PATCH)
# ────────────────────────────────────
@router.patch("/{id}", response_model=TodoResponse)
def partial_update_todo(
    id: int,
    data: TodoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return todo_service.partial_update_todo(
        db=db,
        id=id,
        owner_id=current_user.id,
        data=data.model_dump(exclude_unset=True),
        #         ^^^^^^^^^^^^^^^^^^^^^^^^^^
        #         chỉ lấy field client gửi lên
        #         field không gửi → bỏ qua
    )


# ────────────────────────────────────
# COMPLETE (đánh dấu hoàn thành)
# ────────────────────────────────────
@router.post("/{id}/complete", response_model=TodoResponse)
def complete_todo(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return todo_service.complete_todo(db, id, current_user.id)


# ────────────────────────────────────
# DELETE
# ────────────────────────────────────
@router.delete("/{id}", status_code=204)
def delete_todo(
    id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    todo_service.delete_todo(db, id, current_user.id)
'''

---

## Giải thích `Depends(get_db)`
```
db: Session = Depends(get_db)
               ^^^^^^^
               Dependency Injection

Nghĩa là:
→ FastAPI tự động gọi get_db()
→ Tạo session database
→ Truyền vào tham số db
→ Sau khi hàm xong → tự đóng session

Bạn không cần tự tạo session
FastAPI lo hết!
```

---

## Giải thích `model_dump(exclude_unset=True)`
```
Client gửi PATCH:
{"is_done": true}   ← chỉ gửi is_done

model_dump():
{"title": None, "is_done": True}  ← có cả title=None

model_dump(exclude_unset=True):
{"is_done": True}   ← chỉ lấy field được gửi
                       title không gửi → bỏ qua
'''