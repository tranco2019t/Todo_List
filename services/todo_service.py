"""
Service Cấp 4:
Thêm db: Session vào tất cả hàm
Truyền db xuống repository
"""
from fastapi import HTTPException
from sqlalchemy.orm import Session
from repositories import todo_repo


def get_all_todos(
    db: Session,
    owner_id: int,
    is_done=None,
    q=None,
    sort="created_at",
    limit=10,
    offset=0,
) -> dict:
    """Lấy danh sách todo"""

    # Gọi repository — truyền db xuống
    todos, total = todo_repo.get_all(
        db=db,
        owner_id=owner_id,
        is_done=is_done,
        q=q,
        sort=sort,
        limit=limit,
        offset=offset,
    )

    return {
        "items": todos,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


def get_todo_by_id(db: Session, id: int, owner_id: int):
    """Lấy 1 todo — raise 404 nếu không có"""
    todo = todo_repo.get_by_id(db, id, owner_id)

    if not todo:
        raise HTTPException(
            status_code=404,
            detail=f"Không tìm thấy todo id={id}"
        )

    return todo


def create_todo(
    db: Session,
    title: str,
    description: str | None,
    is_done: bool,
    owner_id: int,
    due_date=None,
    tags=None,
):
    """Tạo todo mới"""
    return todo_repo.create(
        db=db,
        title=title,
        description=description,
        is_done=is_done,
        owner_id=owner_id,
        due_date=due_date,
        tags=tags,
    )


def update_todo(db: Session, id: int, owner_id: int, data: dict):
    """Cập nhật todo"""
    get_todo_by_id(db, id, owner_id)  # raise 404 nếu không có
    return todo_repo.update(db, id, owner_id, data)


def partial_update_todo(db: Session, id: int, owner_id: int, data: dict):
    """
    Cập nhật 1 phần todo (PATCH)
    Chỉ update field được gửi lên
    """
    get_todo_by_id(db, id, owner_id)  # raise 404 nếu không có

    # Lọc bỏ field None
    # exclude_unset → chỉ lấy field client gửi lên
    filtered = {k: v for k, v in data.items() if v is not None}
    return todo_repo.update(db, id, owner_id, filtered)


def delete_todo(db: Session, id: int, owner_id: int) -> None:
    """Xóa todo"""
    get_todo_by_id(db, id, owner_id)  # raise 404 nếu không có
    todo_repo.delete(db, id, owner_id)


def complete_todo(db: Session, id: int, owner_id: int):
    """
    Đánh dấu todo hoàn thành
    POST /todos/{id}/complete
    """
    get_todo_by_id(db, id, owner_id)  # raise 404 nếu không có
    return todo_repo.update(db, id, owner_id, {"is_done": True})


def get_overdue_todos(db: Session, owner_id: int):
    """Lấy danh sách todo quá hạn"""
    return todo_repo.get_overdue(db, owner_id)


def get_today_todos(db: Session, owner_id: int):
    """Lấy danh sách todo cần làm hôm nay"""
    return todo_repo.get_today(db, owner_id)
'''

---

## Giải thích thay đổi chính
```
Cấp 3:                      Cấp 4:
──────────────────           ──────────────────────────
def create_todo(             def create_todo(
    title,                       db: Session,  ← thêm
    is_done                      title,
):                               description,  ← thêm
                                 is_done
                             ):

Tại sao thêm db: Session?
→ Cấp 3 dùng RAM, không cần db
→ Cấp 4 dùng database thật
→ Phải truyền session vào để đọc/ghi DB
'''