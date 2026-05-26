from fastapi import Request
from fastapi.responses import JSONResponse


# ─── Custom exception classes ─────────────────────────────────────────────────

class CustomExceptionA(Exception):
    """Raised when a required condition is not met (e.g. business rule violation)."""
    status_code = 400
    error = "ConditionNotMet"
    detail = "A required condition was not satisfied."

    def __init__(self, detail: str | None = None):
        self.detail = detail or self.__class__.detail


class CustomExceptionB(Exception):
    """Raised when a requested resource is not found."""
    status_code = 404
    error = "ResourceNotFound"
    detail = "The requested resource was not found."

    def __init__(self, detail: str | None = None):
        self.detail = detail or self.__class__.detail


# ─── Exception handlers ───────────────────────────────────────────────────────

async def custom_exception_a_handler(request: Request, exc: CustomExceptionA):
    print(f"[ERROR] CustomExceptionA at {request.url}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error,
            "detail": exc.detail,
            "status_code": exc.status_code,
        },
    )


async def custom_exception_b_handler(request: Request, exc: CustomExceptionB):
    print(f"[ERROR] CustomExceptionB at {request.url}: {exc.detail}")
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": exc.error,
            "detail": exc.detail,
            "status_code": exc.status_code,
        },
    )
