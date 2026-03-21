"""
Service = tầng xử lý logic nghiệp vụ
- Gọi repository để lấy/lưu data
- Xử lý filter, sort, pagination
- Raise HTTPException nếu có lỗi
- Router KHÔNG được xử lý logic ở đây
"""
from fastapi import HTTPException
from repositories import todo_repo


def get_all_todos(
    is_done=None,
    q=None,
    sort="created_at",
    limit=10,
    offset=0,
) -> dict:
    """
    Lấy danh sách todo
    Có filter, search, sort, pagination
    """
    # Gọi repository lấy data
    items = todo_repo.get_all()

    # Filter theo is_done
    if is_done is not None:
        items = [t for t in items if t["is_done"] == is_done]

    # Search theo title
    if q:
        items = [
            t for t in items
            if q.lower() in t["title"].lower()
        ]

    # Sort
    reverse = sort.startswith("-")
    items.sort(
        key=lambda x: x["created_at"],
        reverse=reverse
    )

    # Đếm trước khi cắt trang
    total = len(items)

    # Cắt trang
    items = items[offset: offset + limit]

    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


def get_todo_by_id(id: int) -> dict:
    """
    Lấy 1 todo theo id
    Tự động raise 404 nếu không tìm thấy
    """
    todo = todo_repo.get_by_id(id)

    if not todo:
        raise HTTPException(
            status_code=404,
            detail=f"Không tìm thấy todo id={id}"
        )

    return todo


def create_todo(title: str, is_done: bool) -> dict:
    """Tạo todo mới"""
    return todo_repo.create(title, is_done)


def update_todo(id: int, data: dict) -> dict:
    """
    Cập nhật todo
    Kiểm tra tồn tại trước
    Raise 404 nếu không có
    """
    # get_todo_by_id tự raise 404 nếu không có
    get_todo_by_id(id)

    # Gọi repository update
    return todo_repo.update(id, data)


def delete_todo(id: int) -> None:
    """
    Xóa todo
    Kiểm tra tồn tại trước
    Raise 404 nếu không có
    """
    # Tự raise 404 nếu không có
    get_todo_by_id(id)

    todo_repo.delete(id)
"""
```

---

## Giải thích nhanh
```
Service đứng giữa Router và Repository:

Router gọi service:          Service gọi repository:
───────────────────          ──────────────────────
todo_service                 todo_repo
  .get_all_todos()    →        .get_all()
  .get_todo_by_id()   →        .get_by_id()
  .create_todo()      →        .create()
  .update_todo()      →        .update()
  .delete_todo()      →        .delete()
```

---

## Tại sao raise 404 ở Service không phải Repository?
```
Repository hỏi:          Service quyết định:
───────────────          ───────────────────
"Có todo id=99 không?"   "Không có → raise 404"

todo_repo                todo_service
  .get_by_id(99)    →      if not todo:
  → trả None                 raise HTTPException(404)

Tại sao tách vậy?
→ Repository chỉ biết đọc/ghi data
→ Không biết HTTP là gì
→ Service mới biết xử lý lỗi HTTP
"""