"""
Repository cho User
Chỉ đọc/ghi dữ liệu user
Không có logic gì khác
"""
from sqlalchemy.orm import Session
from models.user import User
from core.security import hash_password

def get_by_id(db: Session, id: int) -> User | None:
    """Lấy user theo id"""
    return db.query(User).filter(User.id == id).first()


def get_by_email(db: Session, email: str) -> User | None:
    """
    Lấy user theo email
    Dùng khi đăng nhập — tìm user có email này không
    """
    return db.query(User).filter(User.email == email).first()


def create(
    db: Session,
    email: str,
    password: str,
) -> User:
    """
    Tạo user mới
    Hash password trước khi lưu vào DB
    KHÔNG bao giờ lưu password thật
    """
    user = User(
        email=email,
        hashed_password=hash_password(password),
        # hash_password("123456") → "$2b$12$xxx..."
        # Lưu chuỗi hash, không phải "123456"
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def set_active(db: Session, id: int, is_active: bool) -> User | None:
    """
    Kích hoạt hoặc vô hiệu hóa tài khoản
    is_active=True  → kích hoạt
    is_active=False → vô hiệu hóa
    """
    user = get_by_id(db, id)
    if not user:
        return None
    user.is_active = is_active
    db.commit()
    db.refresh(user)
    return user
'''

---

## Giải thích nhanh
```
4 hàm:

get_by_id(db, id)
→ Tìm user theo id
→ Dùng khi cần lấy thông tin user

get_by_email(db, email)
→ Tìm user theo email
→ Dùng khi đăng nhập
→ Kiểm tra email đã đăng ký chưa

create(db, email, password)
→ Tạo user mới
→ Hash password trước khi lưu
→ KHÔNG lưu password thật

set_active(db, id, is_active)
→ Kích hoạt/vô hiệu hóa tài khoản
```

---

## Luồng đăng ký
```
Client gửi:
  email = "user@gmail.com"
  password = "123456"
        │
        ▼
user_repo.create(db, email, password)
        │
        ▼
hash_password("123456")
→ "$2b$12$abcxyz..."
        │
        ▼
Lưu vào DB:
  email = "user@gmail.com"
  hashed_password = "$2b$12$abcxyz..."
        │
        ▼
Client nhận về UserResponse:
  id = 1
  email = "user@gmail.com"
  is_active = True
  (KHÔNG có password!)
'''