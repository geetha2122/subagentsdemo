import json

from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse
from pydantic import ValidationError

from app.routers import employees
from app.services import DuplicateEmailError, EmployeeNotFoundError, EmployeeServiceError

app = FastAPI(
    title="Employee Management API",
    version="1.0.0",
    description="CRUD API for managing employees, with validation and in-memory storage.",
    openapi_tags=[{"name": "employees", "description": "Employee CRUD operations"},
                  {"name": "health", "description": "Service health"}],
)
app.include_router(employees.router)


def _error(status_code: int, detail: str) -> JSONResponse:
    return JSONResponse(status_code=status_code, content={"detail": detail})


@app.exception_handler(EmployeeNotFoundError)
async def not_found_handler(request: Request, exc: EmployeeNotFoundError):
    return _error(status.HTTP_404_NOT_FOUND, "Employee not found")


@app.exception_handler(DuplicateEmailError)
async def duplicate_handler(request: Request, exc: DuplicateEmailError):
    return _error(status.HTTP_409_CONFLICT, "Email already in use")


@app.exception_handler(EmployeeServiceError)
async def service_error_handler(request: Request, exc: EmployeeServiceError):
    return _error(status.HTTP_400_BAD_REQUEST, "Invalid request")


@app.exception_handler(ValidationError)
async def validation_handler(request: Request, exc: ValidationError):
    detail = json.loads(exc.json(include_url=False, include_context=False))
    return JSONResponse(status_code=status.HTTP_422_UNPROCESSABLE_CONTENT, content={"detail": detail})


@app.get("/health", tags=["health"], summary="Health check")
def health():
    return {"status": "ok"}
