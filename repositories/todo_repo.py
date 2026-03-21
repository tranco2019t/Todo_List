"""
Repository = tầng duy nhất được phép đọc/ghi dữ liệu
Tầng khác KHÔNG được đụng vào _todos trực tiếp

Hiện tại lưu RAM
Cấp 4 sẽ thay bằng database thật
"""
from datetime import datetime


# Dấu _ ở đầu = "private"
# Chỉ dùng trong file này
# Tầng khác không được import trực tiếp
_todos: dict[int, dict] = {}
_counter: int = 0


def get_all() -> list[dict]:
    """
    Lấy tất cả todo
    Trả về list các dict
    """
    return list(_todos.values())


def get_by_id(id: int) -> dict | None:
    """
    Lấy 1 todo theo id
    Trả về None nếu không tìm thấy
    KHÔNG raise lỗi ở đây
    → Để tầng service quyết định xử lý
    """
    return _todos.get(id)


def create(title: str, is_done: bool) -> dict:
    """
    Tạo todo mới
    Tự động tạo id tăng dần
    Tự động lưu created_at
    """
    global _counter
    _counter += 1

    todo = {
        "id": _counter,
        "title": title,
        "is_done": is_done,
        "created_at": datetime.now(),
    }

    _todos[_counter] = todo
    return todo


def update(id: int, data: dict) -> dict | None:
    """
    Cập nhật todo theo id
    data = dict chứa field cần update
    Chỉ update field được gửi lên
    Field không gửi → giữ nguyên
    Trả về None nếu không tìm thấy
    """
    if id not in _todos:
        return None

    for key, value in data.items():
        _todos[id][key] = value

    return _todos[id]


def delete(id: int) -> bool:
    """
    Xóa todo theo id
    True  = xóa thành công
    False = không tìm thấy
    """
    if id not in _todos:
        return False

    del _todos[id]
    return True
"""
```

---

## Giải thích nhanh
```
_todos và _counter có dấu _ ở đầu:
─────────────────────────────────
_todos   → "private", chỉ dùng trong file này
_counter → tầng khác không được import trực tiếp

5 hàm trong repository:
─────────────────────────────────
get_all()        → lấy tất cả
get_by_id(id)    → lấy 1 cái, None nếu không có
create(...)      → tạo mới
update(id, data) → cập nhật
delete(id)       → xóa, True/False
```

---

## So sánh với Cấp 2
```
Cấp 2 — logic nằm trong router:     Cấp 3 — tách ra repository:
────────────────────────────         ────────────────────────────
@app.post("/todos")                  def create(title, is_done):
def create_todo(data):                   _counter += 1
    global counter                       todo = {...}
    counter += 1                         _todos[_counter] = todo
    todo = {...}                         return todo
    todos[counter] = todo
    return todo
"""