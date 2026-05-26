from pydantic import BaseModel, EmailStr, conint, constr
from typing import Optional


# ─── Product schemas (Task 9.1) ───────────────────────────────────────────────

class ProductBase(BaseModel):
    title: str
    price: float
    count: int
    description: str


class ProductCreate(ProductBase):
    pass


class ProductOut(ProductBase):
    id: int

    model_config = {"from_attributes": True}


# ─── User schema (Task 10.2) ──────────────────────────────────────────────────

class User(BaseModel):
    username: str
    age: conint(gt=18)           # type: ignore[valid-type]
    email: EmailStr
    password: constr(min_length=8, max_length=16)  # type: ignore[valid-type]
    phone: Optional[str] = "Unknown"


# ─── Error response model (Tasks 10.1 / 10.2) ────────────────────────────────

class ErrorResponse(BaseModel):
    error: str
    detail: str
    status_code: int


# ─── Simple user for in-memory store (Tasks 11.1 / 11.2) ─────────────────────

class UserIn(BaseModel):
    username: str
    age: int


class UserOut(BaseModel):
    id: int
    username: str
    age: int
