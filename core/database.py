from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

# ──────────────────────────────────────────────
# Kết nối database
# SQLite = file database lưu trên máy tính
# File tên "todos.db" sẽ tự tạo trong thư mục project
# ──────────────────────────────────────────────
SQLALCHEMY_DATABASE_URL = "sqlite:///./todos.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL,
    connect_args={"check_same_thread": False}
    # check_same_thread=False → cho phép nhiều request
    # dùng chung 1 kết nối (cần thiết với FastAPI)
)

# SessionLocal = "cửa sổ" làm việc với database
# Mỗi request tạo 1 session riêng
SessionLocal = sessionmaker(
    bind=engine,
    autocommit=False,  # không tự commit
    autoflush=False,   # không tự flush
)


# Base class cho tất cả model database
class Base(DeclarativeBase):
    pass


# Hàm tạo session cho mỗi request
# Dùng yield → tự động đóng session sau khi xong
def get_db():
    db = SessionLocal()
    try:
        yield db        # trả session cho route dùng
    finally:
        db.close()      # đóng session dù có lỗi hay không
'''

---

## Giải thích nhanh
```
engine        → kết nối đến file todos.db
SessionLocal  → factory tạo session
Base          → class cha cho tất cả model
get_db()      → tạo session cho mỗi request

Luồng hoạt động:
Request đến
    │
    ▼
get_db() tạo session
    │
    ▼
Route dùng session đọc/ghi DB
    │
    ▼
get_db() đóng session
'''