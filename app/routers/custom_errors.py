from fastapi import APIRouter, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.exceptions import CustomExceptionA, CustomExceptionB
from app.schemas import User

router = APIRouter(tags=["Error Handling"])


# ─── Task 10.1: endpoints that raise custom exceptions ────────────────────────

@router.get(
    "/check-condition",
    summary="Raises CustomExceptionA when value <= 0",
    responses={400: {"description": "Condition not met"}},
)
def check_condition(value: int = 1):
    """
    Pass `?value=<int>`. If value <= 0 → CustomExceptionA (400).
    """
    if value <= 0:
        raise CustomExceptionA(f"value must be positive, got {value}")
    return {"message": "Condition met", "value": value}


@router.get(
    "/items/{item_id}",
    summary="Raises CustomExceptionB when item not found",
    responses={404: {"description": "Item not found"}},
)
def get_item(item_id: int):
    """
    Fake item store — only item 1 exists. Anything else → CustomExceptionB (404).
    """
    fake_store = {1: {"id": 1, "name": "Widget"}}
    if item_id not in fake_store:
        raise CustomExceptionB(f"Item with id={item_id} was not found")
    return fake_store[item_id]


# ─── Task 10.2: endpoint with Pydantic validation + custom error handler ───────

@router.post(
    "/users/validate",
    summary="Validate user payload (Task 10.2)",
)
def validate_user(user: User):
    """
    Accepts a JSON body matching the User model.
    Returns the parsed user data on success.
    FastAPI automatically returns 422 on validation errors;
    the custom exception_handler below converts it to a friendly format.
    """
    return {"message": "User is valid", "user": user.model_dump()}
