from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from app.database import engine
from app import models
from app.exceptions import (
    CustomExceptionA,
    CustomExceptionB,
    custom_exception_a_handler,
    custom_exception_b_handler,
)
from app.routers import products, custom_errors, users

# Create tables (for local dev without Alembic; Alembic handles production)
models.Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="FastAPI KR4",
    description="Контрольная работа №4 — Задания 9.1, 10.1, 10.2, 11.1, 11.2",
    version="1.0.0",
)

# ─── Register custom exception handlers (Tasks 10.1 / 10.2) ───────────────────

app.add_exception_handler(CustomExceptionA, custom_exception_a_handler)
app.add_exception_handler(CustomExceptionB, custom_exception_b_handler)


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    """Custom handler for Pydantic / FastAPI validation errors (Task 10.2)."""
    print(f"[VALIDATION ERROR] {request.url}: {exc.errors()}")
    errors = exc.errors()
    detail = "; ".join(
        f"{' → '.join(str(loc) for loc in e['loc'])}: {e['msg']}"
        for e in errors
    )
    return JSONResponse(
        status_code=422,
        content={
            "error": "ValidationError",
            "detail": detail,
            "status_code": 422,
        },
    )


# ─── Include routers ───────────────────────────────────────────────────────────

app.include_router(products.router)       # /products  (Task 9.1)
app.include_router(custom_errors.router)  # /check-condition, /items, /users/validate (10.1/10.2)
app.include_router(users.router)          # /users  (11.1 / 11.2)


@app.get("/", tags=["Root"])
def root():
    return {"message": "FastAPI KR4 is running. Visit /docs for the API docs."}
