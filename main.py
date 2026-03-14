from fastapi import FastAPI

app = FastAPI(name = "API Test", version = "1.0.0")

@app.get("/health") # Get dùng để xem trạng thái của API. không được sửa
def health_check():
    return {"status": "ok"}

@app.get("/")
def root():
    return {"message": "Chào mừng! Vào /docs để test API."}

''' một số Method khác:
Ví dụ với Todo App của mình:
```
METHOD           Ý NGHĨA
──────────────────────────────────────────────────
GET           Cho tôi xem DANH SÁCH todos
GET           Cho tôi xem CHI TIẾT todo số 1
POST          Tôi muốn TẠO MỚI một todo
PUT           Tôi muốn SỬA TOÀN BỘ todo số 1
PATCH         Tôi muốn SỬA MỘT PHẦN todo số 1
DELETE        Tôi muốn XÓA todo số 1
'''