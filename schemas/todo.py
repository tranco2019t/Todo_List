from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class TodoCreate(BaseModel):
    """
    Dữ liệu client gửi lên khi TẠO todo
    Không có id vì server tự tạo
    """
    title: str = Field(
        ...,
        min_length=3,
        max_length=100,
    )
    is_done: bool = False

    @field_validator("title")
    @classmethod
    def title_khong_duoc_trong(cls, v):
        if not v.strip():
            raise ValueError("Title không được chỉ có khoảng trắng")
        return v.strip()


class TodoUpdate(BaseModel):
    """
    Dữ liệu client gửi lên khi SỬA todo
    Tất cả field đều Optional vì
    client có thể chỉ sửa 1 field
    """
    title: Optional[str] = Field(None, min_length=3, max_length=100)
    is_done: Optional[bool] = None


class TodoResponse(BaseModel):
    """
    Dữ liệu server trả về cho client
    Có id và created_at vì server đã tạo xong
    """
    id: int
    title: str
    is_done: bool
    created_at: datetime

    # Cho phép đọc từ ORM object
    # Cấp 3 chưa cần nhưng để sẵn cho Cấp 4
    model_config = {"from_attributes": True}


class PaginatedResponse(BaseModel):
    """
    Response chuẩn cho danh sách có phân trang
    { "items":[...], "total":10, "limit":10, "offset":0 }
    """
    items: list[TodoResponse]
    total: int
    limit: int
    offset: int

"""
```

---

## Giải thích nhanh
```
schemas/todo.py chứa 4 class:

TodoCreate      → client gửi lên khi TẠO
                  có validation title
                  KHÔNG có id

TodoUpdate      → client gửi lên khi SỬA
                  tất cả Optional
                  chỉ gửi field muốn sửa

TodoResponse    → server trả về
                  CÓ id và created_at

PaginatedResponse → trả về danh sách
                    có total/limit/offset
```

---

## Lưu ý quan trọng

File này **copy từ Cấp 2** sang, không thay đổi gì nhiều. Chỉ thêm:
```
+ class TodoUpdate  (mới)
+ model_config      (mới, dùng cho Cấp 4)
"""