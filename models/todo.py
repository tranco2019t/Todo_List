from sqlalchemy import Column, Integer, String, Boolean, DateTime, func
from core.database import Base


class Todo(Base):
    """
    Model = bảng trong database
    Mỗi field = 1 cột trong bảng

    Bảng "todos" sẽ trông như này:
    ┌────┬──────────────┬─────────┬─────────────────────┬─────────────────────┐
    │ id │    title     │ is_done │     created_at      │     updated_at      │
    ├────┼──────────────┼─────────┼─────────────────────┼─────────────────────┤
    │  1 │ Học FastAPI  │  False  │ 2024-01-01 08:00:00 │ 2024-01-01 08:00:00 │
    │  2 │ Làm bài tập  │  True   │ 2024-01-01 09:00:00 │ 2024-01-01 10:00:00 │
    └────┴──────────────┴─────────┴─────────────────────┴─────────────────────┘
    """

    __tablename__ = "todos"  # tên bảng trong database

    id = Column(
        Integer,
        primary_key=True,  # khóa chính, tự tăng
        index=True         # tạo index để tìm nhanh hơn
    )

    title = Column(
        String(100),       # chữ, tối đa 100 ký tự
        nullable=False     # không được để trống
    )

    description = Column(
        String(500),       # chữ, tối đa 500 ký tự
        nullable=True      # được phép để trống
    )

    is_done = Column(
        Boolean,
        default=False      # mặc định chưa xong
    )

    created_at = Column(
        DateTime,
        server_default=func.now()  # tự động lưu thời điểm tạo
    )

    updated_at = Column(
        DateTime,
        server_default=func.now(), # tự động lưu thời điểm tạo
        onupdate=func.now()        # tự động cập nhật khi sửa
    )
'''

---

## Giải thích nhanh
```
class Todo(Base)
      ^^^^  ^^^^
      tên   kế thừa Base từ database.py
            → SQLAlchemy biết đây là bảng DB

__tablename__ = "todos"
→ Tên bảng trong database là "todos"

Column(Integer, primary_key=True)
→ Cột số nguyên, khóa chính, tự tăng

Column(String(100), nullable=False)
→ Cột chữ, tối đa 100 ký tự, bắt buộc

server_default=func.now()
→ Tự động điền thời gian hiện tại khi tạo

onupdate=func.now()
→ Tự động cập nhật thời gian khi sửa
```

---

## Cấu trúc thư mục lúc này
```
todo-app/
├── main.py
├── models/
│   ├── __init__.py
│   └── todo.py        ← vừa tạo
├── core/
│   ├── __init__.py
│   ├── config.py
│   └── database.py    ← vừa tạo bước trước
├── routers/
├── schemas/
├── services/
└── repositories/
'''