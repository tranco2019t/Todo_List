from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import datetime


class TodoCreate(BaseModel):
    """Dữ liệu client gửi lên khi TẠO todo"""
    title: str = Field(
        ...,
        min_length=3,
        max_length=100,
    )
    description: Optional[str] = Field(
        None,
        max_length=500,
    )
    is_done: bool = False
    due_date: Optional[datetime] = None
    tags: List[str] = Field(default_factory=list)

    @field_validator("title")
    @classmethod
    def title_khong_duoc_trong(cls, v):
        if not v.strip():
            raise ValueError("Title không được chỉ có khoảng trắng")
        return v.strip()


class TodoUpdate(BaseModel):
    """
    Dữ liệu client gửi lên khi SỬA todo
    Tất cả Optional vì PATCH chỉ sửa 1 phần
    """
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = Field(None, max_length=500)
    is_done: Optional[bool] = None
    due_date: Optional[datetime] = None
    tags: Optional[List[str]] = None


class TodoResponse(BaseModel):
    """Dữ liệu server trả về cho client"""
    id: int
    title: str
    description: Optional[str] = None
    is_done: bool
    created_at: datetime
    updated_at: datetime    # thêm mới ở Cấp 4
    due_date: Optional[datetime] = None
    tags: List[str] = Field(default_factory=list)

    # Cho phép đọc từ ORM object SQLAlchemy
    model_config = {"from_attributes": True}


class PaginatedResponse(BaseModel):
    """Response chuẩn cho danh sách"""
    items: list[TodoResponse]
    total: int
    limit: int
    offset: int
'''

---

## Giải thích thay đổi so với Cấp 3
```
Cấp 3:                      Cấp 4:
──────────────────           ──────────────────────────

TodoCreate:                  TodoCreate:
  title                        title
  is_done                      description  ← thêm mới
                               is_done

TodoResponse:                TodoResponse:
  id                           id
  title                        title
  is_done                      description  ← thêm mới
  created_at                   is_done
                               created_at
                               updated_at   ← thêm mới

model_config:                model_config:
  from_attributes: True        from_attributes: True
  (chưa cần ở Cấp 3)          (QUAN TRỌNG ở Cấp 4!)
```

---

## Tại sao cần `from_attributes: True`?
```
Cấp 3 — repository trả về dict:
  {"id": 1, "title": "Học", ...}
  → Pydantic đọc dict bình thường ✓

Cấp 4 — repository trả về ORM object:
  <Todo id=1 title="Học" ...>
  → Pydantic không đọc được object! ✗
  → Cần from_attributes=True
  → Pydantic đọc attribute của object ✓
'''