"""
Auth Router = nhận request đăng ký, đăng nhập
"""
from fastapi import APIRouter, Depends
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from core.database import get_db
from schemas.user import UserRegister, UserResponse, TokenResponse
from services.auth_service import register, login, get_current_user
from models.user import User


router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)


@router.post("/register", response_model=UserResponse, status_code=201)
def dang_ky(
    data: UserRegister,
    db: Session = Depends(get_db),
):
    return register(
        db=db,
        email=data.email,
        password=data.password,
    )


@router.post("/login", response_model=TokenResponse)
def dang_nhap(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db),
):
    """
    Dùng OAuth2PasswordRequestForm
    Swagger tự hiện form username + password
    Điền username = email của bạn
    """
    return login(
        db=db,
        email=form_data.username,
        password=form_data.password,
    )


@router.get("/me", response_model=UserResponse)
def xem_thong_tin(
    current_user: User = Depends(get_current_user),
):
    return current_user
'''

---

## Giải thích nhanh
```
3 endpoint:

POST /auth/register
→ Đăng ký tài khoản mới
→ Gửi: email + password
→ Nhận: thông tin user

POST /auth/login
→ Đăng nhập
→ Gửi: email + password
→ Nhận: JWT token

GET /auth/me
→ Xem thông tin bản thân
→ Cần token hợp lệ
→ Nhận: thông tin user
'''