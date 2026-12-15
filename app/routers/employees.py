from typing import Annotated, Optional

from fastapi import APIRouter, Depends, Path, Query, Response, status

from app.schemas import Employee, EmployeeCreate, EmployeeUpdate
from app.services import EmployeeService, get_employee_service

router = APIRouter(prefix="/employees", tags=["employees"])

Service = Annotated[EmployeeService, Depends(get_employee_service)]
EmployeeId = Annotated[int, Path(gt=0, description="Employee ID")]

NOT_FOUND = {404: {"description": "Employee not found"}}
CONFLICT = {409: {"description": "Email already in use"}}
INVALID = {422: {"description": "Validation error"}}


@router.post(
    "",
    response_model=Employee,
    status_code=status.HTTP_201_CREATED,
    summary="Create an employee",
    responses={**CONFLICT, **INVALID},
)
def create_employee(data: EmployeeCreate, service: Service):
    return service.create(data)


@router.get("", response_model=list[Employee], summary="List employees", responses=INVALID)
def list_employees(
    service: Service,
    department: Annotated[Optional[str], Query(max_length=50, description="Filter by department")] = None,
    skip: Annotated[int, Query(ge=0)] = 0,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
):
    return service.list(department=department, skip=skip, limit=limit)


@router.get(
    "/by-email/{email}",
    response_model=Employee,
    summary="Get an employee by email",
    responses={**NOT_FOUND, **INVALID},
)
def get_employee_by_email(
    email: Annotated[str, Path(min_length=3, max_length=254, description="Employee email (case-insensitive)")],
    service: Service,
):
    return service.get_by_email(email)


@router.get(
    "/{employee_id}",
    response_model=Employee,
    summary="Get an employee",
    responses={**NOT_FOUND, **INVALID},
)
def get_employee(employee_id: EmployeeId, service: Service):
    return service.get(employee_id)


@router.put(
    "/{employee_id}",
    response_model=Employee,
    summary="Update an employee (partial)",
    responses={**NOT_FOUND, **CONFLICT, **INVALID},
)
def update_employee(employee_id: EmployeeId, data: EmployeeUpdate, service: Service):
    return service.update(employee_id, data)


@router.delete(
    "/{employee_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    response_class=Response,
    summary="Delete an employee",
    responses={**NOT_FOUND, **INVALID},
)
def delete_employee(employee_id: EmployeeId, service: Service):
    service.delete(employee_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)
