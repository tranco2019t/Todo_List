from fastapi import FastAPI
from fastapi.openapi.utils import get_openapi
from core.config import settings
from routers.todo_router import router as todo_router
from routers.auth_router import router as auth_router
import traceback
from fastapi import Request
from fastapi.responses import JSONResponse


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.VERSION,
    debug=settings.DEBUG,
)


# Thêm Bearer token vào Swagger
def custom_openapi():
    if app.openapi_schema:
        return app.openapi_schema
    openapi_schema = get_openapi(
        title=settings.APP_NAME,
        version=settings.VERSION,
        routes=app.routes,
    )
    openapi_schema["components"]["securitySchemes"] = {
        "Bearer": {
            "type": "http",
            "scheme": "bearer",
            "bearerFormat": "JWT",
        }
    }
    for path in openapi_schema["paths"].values():
        for method in path.values():
            method["security"] = [{"Bearer": []}]
    app.openapi_schema = openapi_schema
    return app.openapi_schema


app.openapi = custom_openapi


@app.exception_handler(Exception)
async def general_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={
            "error": str(exc),
            "type": type(exc).__name__,
            "detail": traceback.format_exc()
        }
    )


app.include_router(todo_router, prefix=settings.API_PREFIX)
app.include_router(auth_router, prefix=settings.API_PREFIX)


@app.get("/health", tags=["system"])
def health():
    return {"status": "ok"}


@app.get("/", tags=["system"])
def root():
    return {
        "message": f"Welcome to {settings.APP_NAME}",
        "version": settings.VERSION,
        "docs": "/docs",
    }
"""
```

---

## Giải thích nhanh
```
Cấp 2 main.py (200+ dòng):     Cấp 3 main.py (30 dòng):
───────────────────────         ─────────────────────────
from fastapi import ...         from fastapi import FastAPI
class TodoCreate...             from core.config import settings
class TodoResponse...           from routers.todo_router import router
todos = {}
counter = 0                     app = FastAPI(...)
@app.post("/todos")             app.include_router(...)
@app.get("/todos")
@app.get("/todos/{id}")         @app.get("/health")
@app.put("/todos/{id}")         @app.get("/")
@app.delete("/todos/{id}")
""""""
```

---

## Kiểm tra cấu trúc thư mục lần cuối
```
todo-app/
├── main.py                ← sạch bong
├── core/
│   ├── __init__.py
│   └── config.py          ← settings
├── routers/
│   ├── __init__.py
│   └── todo_router.py     ← nhận request
├── schemas/
│   ├── __init__.py
│   └── todo.py            ← định nghĩa data
├── services/
│   ├── __init__.py
│   └── todo_service.py    ← xử lý logic
└── repositories/
    ├── __init__.py
    └── todo_repo.py       ← lưu data
"""