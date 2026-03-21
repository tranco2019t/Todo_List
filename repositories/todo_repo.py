"""
Repository Cấp 4:
Thay RAM bằng SQLite database thật
Dùng SQLAlchemy để đọc/ghi dữ liệu
"""
from sqlalchemy.orm import Session
from datetime import datetime
from models.todo import Todo


def get_all(
    db: Session,
    owner_id: int,
    is_done=None,
    q=None,
    sort="created_at",
    limit=10,
    offset=0
) -> tuple:
    """Lấy danh sách todo từ database"""

    # Tạo query cơ bản
    query = db.query(Todo).filter(
        Todo.owner_id == owner_id,
        Todo.deleted_at.is_(None)  # Chỉ lấy chưa xóa
    )

    # Filter theo is_done
    if is_done is not None:
        query = query.filter(Todo.is_done == is_done)

    # Search theo title
    if q:
        query = query.filter(
            Todo.title.ilike(f"%{q}%")
            # ilike = tìm không phân biệt hoa/thường
            # %q% = chứa chữ q ở bất kỳ vị trí
        )

    # Đếm tổng TRƯỚC khi cắt trang
    total = query.count()

    # Sort
    if sort.startswith("-"):
        query = query.order_by(Todo.created_at.desc())
    else:
        query = query.order_by(Todo.created_at.asc())

    # Pagination
    todos = query.offset(offset).limit(limit).all()

    return todos, total


def get_by_id(db: Session, id: int, owner_id: int) -> Todo | None:
    """Lấy 1 todo theo id và owner_id"""
    return db.query(Todo).filter(
        Todo.id == id,
        Todo.owner_id == owner_id,
        Todo.deleted_at.is_(None)
    ).first()


def create(
    db: Session,
    title: str,
    description: str | None,
    is_done: bool,
    owner_id: int,
    due_date: datetime | None = None,
    tags: list[str] | None = None,
) -> Todo:
    """Tạo todo mới"""
    todo = Todo(
        title=title,
        description=description,
        is_done=is_done,
        owner_id=owner_id,
        due_date=due_date,
        tags=tags or [],
    )
    db.add(todo)      # thêm vào session
    db.commit()       # lưu vào database
    db.refresh(todo)  # lấy lại data mới nhất (có id, created_at)
    return todo


def update(
    db: Session,
    id: int,
    owner_id: int,
    data: dict
) -> Todo | None:
    """Cập nhật todo"""
    todo = get_by_id(db, id, owner_id)
    if not todo:
        return None

    for key, value in data.items():
        if value is not None:
            setattr(todo, key, value)

    db.commit()
    db.refresh(todo)
    return todo


def delete(db: Session, id: int, owner_id: int) -> bool:
    """Soft delete todo"""
    todo = db.query(Todo).filter(
        Todo.id == id,
        Todo.owner_id == owner_id,
        Todo.deleted_at.is_(None)
    ).first()
    if not todo:
        return False

    from datetime import datetime
    todo.deleted_at = datetime.utcnow()
    db.commit()
    return True


def get_overdue(db: Session, owner_id: int) -> list[Todo]:
    """Lấy danh sách todo quá hạn của user"""
    from datetime import datetime
    now = datetime.utcnow()
    return db.query(Todo).filter(
        Todo.owner_id == owner_id,
        Todo.due_date.isnot(None),
        Todo.due_date < now,
        Todo.is_done == False,
        Todo.deleted_at.is_(None)
    ).all()


def get_today(db: Session, owner_id: int) -> list[Todo]:
    """Lấy danh sách todo cần làm hôm nay của user"""
    from datetime import datetime, date
    today = date.today()
    start_of_day = datetime.combine(today, datetime.min.time())
    end_of_day = datetime.combine(today, datetime.max.time())
    return db.query(Todo).filter(
        Todo.owner_id == owner_id,
        Todo.due_date.between(start_of_day, end_of_day),
        Todo.is_done == False,
        Todo.deleted_at.is_(None)
    ).all()