"""
Auth Service = xử lý logic đăng ký, đăng nhập
"""
from fastapi import HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import JWTError

from core.security import verify_password, create_access_token, decode_token
from core.database import get_db
from repositories import user_repo
from models.user import User


# ──────────────────────────────────────────────
# OAuth2PasswordBearer
# Nói với FastAPI: token lấy từ endpoint /api/v1/auth/login
# Client gửi token trong header:
# Authorization: Bearer eyJhbGci...
# ──────────────────────────────────────────────
oauth2_scheme = OAuth2PasswordBearer(
    tokenUrl="/api/v1/auth/login"
)


def register(db: Session, email: str, password: str) -> User:
    """
    Đăng ký tài khoản mới
    Kiểm tra email đã tồn tại chưa
    """
    # Kiểm tra email đã đăng ký chưa
    existing = user_repo.get_by_email(db, email)
    if existing:
        raise HTTPException(
            status_code=400,
            detail="Email đã được đăng ký"
        )

    # Tạo user mới
    return user_repo.create(db, email, password)


def login(db: Session, email: str, password: str) -> dict:
    """
    Đăng nhập
    Kiểm tra email + password
    Trả về JWT token nếu đúng
    """
    # Tìm user theo email
    user = user_repo.get_by_email(db, email)

    # Kiểm tra user tồn tại và password đúng
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(
            status_code=401,
            detail="Email hoặc mật khẩu không đúng"
        )

    # Kiểm tra account có active không
    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Tài khoản đã bị vô hiệu hóa"
        )

    # Tạo JWT token
    token = create_access_token(
        data={"sub": user.email}
        #          ^^^
        #          sub = subject = email user
        #          Lưu email vào token
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    try:
        payload = decode_token(token)
        email = payload.get("sub")
        print(f"Email từ token: {email}")  # thêm dòng debug này
        if not email:
            raise HTTPException(status_code=401, detail="Token không hợp lệ")
    except JWTError:
        raise HTTPException(status_code=401, detail="Token không hợp lệ")

    user = user_repo.get_by_email(db, email)
    print(f"User tìm được: {user}")  # thêm dòng debug này
    if not user:
        raise HTTPException(status_code=401, detail="Người dùng không tồn tại")
    return user
'''

---

## Giải thích nhanh
```
3 hàm chính:

register(db, email, password)
→ Kiểm tra email trùng chưa
→ Tạo user mới
→ Hash password tự động

login(db, email, password)
→ Tìm user theo email
→ Kiểm tra password đúng không
→ Trả về JWT token

get_current_user(token, db)
→ Dùng làm Dependency
→ Giải mã token
→ Tìm user trong DB
→ Trả về user hiện tại
```

---

## Luồng đăng nhập
```
Client gửi:
  email = "user@gmail.com"
  password = "123456"
        │
        ▼
Tìm user theo email
        │
        ▼
verify_password("123456", "$2b$12$xxx...")
→ True ✓
        │
        ▼
create_access_token({"sub": "user@gmail.com"})
→ "eyJhbGci..."
        │
        ▼
Client nhận:
{
  "access_token": "eyJhbGci...",
  "token_type": "bearer"
}
        │
        ▼
Lần sau client gửi kèm token:
Authorization: Bearer eyJhbGci...
'''