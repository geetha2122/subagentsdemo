import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.services import get_employee_service


@pytest.fixture
def client():
    return TestClient(app)


@pytest.fixture(autouse=True)
def _reset_service():
    get_employee_service().reset()
    yield
    get_employee_service().reset()


@pytest.fixture
def payload():
    return {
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
