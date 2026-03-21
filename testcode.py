from fastapi import FastAPI, HTTPException, Query
# Trong đó FastAPI là class để tạo app, 
# HTTPException để trả lỗi, 
# Query để định nghĩa query parameter (tham số truy vấn)
from pydantic import BaseModel, Field, field_validator
# BaseModel là class cơ bản để tạo model dữ liệu,
# Field để định nghĩa các trường của model,
# field_validator để tạo hàm kiểm tra bổ sung cho các trường
from typing import Optional
# Optional để định nghĩa trường có thể có giá trị None
from datetime import datetime
# datetime để làm việc với ngày giờ

app = FastAPI(title="Todo App", version="2.0.0")

# Định nghĩa các model 

class TodoCreate(BaseModel):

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
        return v.strip()  # trả về title đã được trim
    
class TodoResponse(BaseModel):
    id: int
    title: str
    is_done: bool
    created_at: datetime  # thêm mới so với Cấp 1

class PaginatedResponse(BaseModel): # Dung de phan trang
    items: list[TodoResponse]
    total: int    # tổng số item (trước khi cắt trang)
    limit: int    # số item mỗi trang
    offset: int   # đang bắt đầu từ vị trí nào


# Tao Database de luu tru du lieu ao trong RAM
todos: dict[int, dict] = {} # moi gia tri trong todo la 1 dict
counter: int = 0

# Tao cac ENDPOINT

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/")
def root():
    return {"message": "TODO API BAI2 IS RUNNING"}

# TAO cac endpoint CRUD cho todo
@app.post("/todos", response_model=TodoResponse, status_code=201)
def create_todo(data: TodoCreate):
    global counter
    counter += 1

    todo = {
        "id": counter,
        "title": data.title,
        "is_done": data.is_done,
        "created_at": datetime.now()
    }
    todos[counter] = todo
    return todo

# Read all
@app.get("/todos", response_model=PaginatedResponse)
def list_todos(
    is_done: Optional[bool] = Query(
        default= None,
        description="Lọc theo trạng thái hoàn thành (true/false)"
    ),
    q: Optional[str] = Query(
        default=None,
        description="Tìm kiếm theo title"
    ),

    sort: str = Query(
        default="created_at",
        description="Sắp xếp theo trường nào (id, title, created_at)"
    ),

    limit: int = Query(
        default=10,
        ge=1,
        le=100,
        description="Số item mỗi trang (1-100)"
    ),
    offset: int = Query(
        default=0,
        ge=0,
        description="Bắt đầu từ vị trí nào (offset)"
    ),
):
    # Buoc 1: Lấy tất cả todo từ database
    iteams = list(todos.values())

    # Buoc 2: Filter theo is_done
    if is_done is not None:
        iteams = [item for item in iteams if item["is_done"] == is_done]
    
    # Buoc 3: tim kiem theo title
    if q is not None:
        iteams = [item for item in iteams if q.lower() in item["title"].lower()]
    
    # Buoc 4: Sort
    reverse = sort.startswith("-") # Neu mac dinh la False
    iteams.sort (
        key = lambda x: x["created_at"], # mac dinh la created_at
        reverse = reverse
    )

    # Buoc 5: Dem cac trang truowc khi cat
    total = len(iteams)

    # Buoc 6: Cat trang
    iteams = iteams[offset: offset + limit]

    return {
        "items": iteams,
        "total": total,
        "limit": limit,
        "offset": offset
    }

# READ ONE
app.get("/todos/{id}", response_model=TodoResponse)
def update_todo(id: int, data: TodoCreate):
    if id not in todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    todos[id].update({
        "title": data.title,
        "is_done": data.is_done
    })
    return todos[id]

# DELETE
@app.delete("/todos/{id}", status_code=204)
def delete_todo(id: int):
    if id not in todos:
        raise HTTPException(status_code=404, detail="Todo not found")
    
    del todos[id]
    