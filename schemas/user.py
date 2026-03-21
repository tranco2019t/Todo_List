from pydantic import BaseModel, Field, field_validator
from typing import Optional
from datetime import datetime


class UserRegister(BaseModel):
    """Dữ liệu client gửi lên khi ĐĂNG KÝ"""
    email: str = Field(
        ...,
        description="Email đăng nhập"
    )
    password: str = Field(
        ...,
        min_length=6,
        description="Mật khẩu tối thiểu 6 ký tự"
    )

    @field_validator("email")
    @classmethod
    def email_hop_le(cls, v):
        """Kiểm tra email có đúng định dạng không"""
        if "@" not in v:
            raise ValueError("Email không hợp lệ")
        return v.lower().strip()  # chuyển thành chữ thường


class UserLogin(BaseModel):
    """Dữ liệu client gửi lên khi ĐĂNG NHẬP"""
    email: str
    password: str


class UserResponse(BaseModel):
    """Dữ liệu server trả về cho client"""
    id: int
    email: str
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    """
    Response sau khi đăng nhập thành công
    Trả về JWT token cho client
    """
    access_token: str
    token_type: str = "bearer"
'''

---

## Giải thích nhanh
```
4 class:

UserRegister   → client gửi khi ĐĂNG KÝ
                 email + password
                 validate email có @ không
                 password tối thiểu 6 ký tự

UserLogin      → client gửi khi ĐĂNG NHẬP
                 email + password
                 không cần validate nhiều

UserResponse   → server trả về thông tin user
                 KHÔNG có password!
                 Không bao giờ trả password về client

TokenResponse  → server trả về sau đăng nhập
                 access_token = JWT token
                 token_type = "bearer"
```

---

## Tại sao không trả password về?
```
UserResponse:
  id        ✓ trả về
  email     ✓ trả về
  is_active ✓ trả về
  created_at ✓ trả về
  password  ✗ KHÔNG trả về!
  hashed_password ✗ KHÔNG trả về!

Dù là hash cũng không trả về
→ Bảo mật thông tin user
'''