import threading

from app.schemas import Employee, EmployeeCreate, EmployeeUpdate


class EmployeeServiceError(Exception):
    pass


class EmployeeNotFoundError(EmployeeServiceError):
    pass


class DuplicateEmailError(EmployeeServiceError):
    pass


class EmployeeService:
    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._employees: dict[int, Employee] = {}
        self._next_id = 1

    def _check_email(self, email: str, exclude_id: int | None = None) -> None:
        email = email.lower()
        for emp in self._employees.values():
            if emp.id != exclude_id and emp.email.lower() == email:
                raise DuplicateEmailError(f"Email '{email}' is already in use")

    def _get(self, employee_id: int) -> Employee:
        try:
            return self._employees[employee_id]
        except KeyError:
            raise EmployeeNotFoundError(f"Employee {employee_id} not found") from None

    def create(self, data: EmployeeCreate) -> Employee:
        with self._lock:
            self._check_email(data.email)
            employee = Employee(id=self._next_id, **data.model_dump())
            self._employees[employee.id] = employee
            self._next_id += 1
            return employee.model_copy(deep=True)

    def get(self, employee_id: int) -> Employee:
        with self._lock:
            return self._get(employee_id).model_copy(deep=True)

    def get_by_email(self, email: str) -> Employee:
        key = email.strip().lower()
        with self._lock:
            for emp in self._employees.values():
                if emp.email.lower() == key:
                    return emp.model_copy(deep=True)
        raise EmployeeNotFoundError(f"Employee with email '{key}' not found")

    def list(self, department: str | None = None, skip: int = 0, limit: int = 50) -> list[Employee]:
        with self._lock:
            items = list(self._employees.values())
            if department is not None:
                dept = department.strip().lower()
                items = [e for e in items if e.department.lower() == dept]
            return [e.model_copy(deep=True) for e in items[skip : skip + limit]]

    def update(self, employee_id: int, data: EmployeeUpdate) -> Employee:
        with self._lock:
            current = self._get(employee_id)
            merged = {**current.model_dump(), **data.model_dump(exclude_unset=True)}
            updated = Employee.model_validate(merged)
            self._check_email(updated.email, exclude_id=employee_id)
            self._employees[employee_id] = updated
            return updated.model_copy(deep=True)

    def delete(self, employee_id: int) -> None:
        with self._lock:
            self._get(employee_id)
            del self._employees[employee_id]

    def reset(self) -> None:
        with self._lock:
            self._employees.clear()
            self._next_id = 1


_service = EmployeeService()


def get_employee_service() -> EmployeeService:
    return _service
