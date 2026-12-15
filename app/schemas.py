from datetime import date
from decimal import Decimal
from typing import Annotated, Optional

from pydantic import (
    AfterValidator,
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    StringConstraints,
    model_validator,
)

NAME_PATTERN = r"^[A-Za-z][A-Za-z '\-]*$"

Name = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50, pattern=NAME_PATTERN)
]
Email = Annotated[EmailStr, AfterValidator(str.lower)]
Phone = Annotated[str, StringConstraints(pattern=r"^\+?[1-9]\d{6,14}$")]
Department = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=50)]
Position = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]
Salary = Annotated[Decimal, Field(gt=0, le=10_000_000, decimal_places=2)]


def _not_future(value: date) -> date:
    if value > date.today():
        raise ValueError("hire_date must not be in the future")
    return value


HireDate = Annotated[date, AfterValidator(_not_future)]

EXAMPLE = {
    "first_name": "Jane",
    "last_name": "Doe",
    "email": "jane.doe@example.com",
    "phone": "+14155552671",
    "department": "Engineering",
    "position": "Software Engineer",
    "salary": "85000.00",
    "hire_date": "2022-03-15",
    "is_active": True,
}


class EmployeeBase(BaseModel):
    first_name: Name
    last_name: Name
    email: Email
    phone: Optional[Phone] = None
    department: Department
    position: Position
    salary: Salary
    hire_date: HireDate
    is_active: bool = True


class EmployeeCreate(EmployeeBase):
    model_config = ConfigDict(extra="forbid", json_schema_extra={"examples": [EXAMPLE]})


class EmployeeUpdate(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        json_schema_extra={"examples": [{"position": "Senior Software Engineer", "salary": "95000.00"}]},
    )

    first_name: Optional[Name] = None
    last_name: Optional[Name] = None
    email: Optional[Email] = None
    phone: Optional[Phone] = None
    department: Optional[Department] = None
    position: Optional[Position] = None
    salary: Optional[Salary] = None
    hire_date: Optional[HireDate] = None
    is_active: Optional[bool] = None

    @model_validator(mode="after")
    def _require_fields(self):
        if not self.model_fields_set:
            raise ValueError("at least one field must be provided")
        return self


class Employee(EmployeeBase):
    model_config = ConfigDict(json_schema_extra={"examples": [{"id": 1, **EXAMPLE}]})

    id: int
