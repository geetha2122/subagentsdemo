import pytest

from app.schemas import EmployeeCreate, EmployeeUpdate
from app.services import (
    DuplicateEmailError,
    EmployeeNotFoundError,
    EmployeeService,
    get_employee_service,
)


@pytest.fixture
def svc():
    return get_employee_service()


def mk(payload, **kw):
    return EmployeeCreate(**{**payload, **kw})


def test_singleton():
    assert get_employee_service() is get_employee_service()


def test_create_and_get(svc, payload):
    e = svc.create(mk(payload))
    assert e.id == 1
    assert svc.get(1) == e
    assert svc.create(mk(payload, email="b@example.com")).id == 2


def test_get_missing(svc):
    with pytest.raises(EmployeeNotFoundError):
        svc.get(99)


def test_duplicate_email_case_insensitive(svc, payload):
    svc.create(mk(payload))
    with pytest.raises(DuplicateEmailError):
        svc.create(mk(payload, email="JANE.DOE@EXAMPLE.COM"))


def test_update(svc, payload):
    svc.create(mk(payload))
    u = svc.update(1, EmployeeUpdate(position="Lead"))
    assert u.position == "Lead"
    assert u.first_name == "Jane"
    assert svc.get(1).position == "Lead"


def test_update_own_email_ok(svc, payload):
    svc.create(mk(payload))
    u = svc.update(1, EmployeeUpdate(email="Jane.Doe@example.com"))
    assert u.email == "jane.doe@example.com"


def test_update_to_other_email_conflict(svc, payload):
    svc.create(mk(payload))
    svc.create(mk(payload, email="b@example.com"))
    with pytest.raises(DuplicateEmailError):
        svc.update(2, EmployeeUpdate(email="jane.doe@example.com"))
    assert svc.get(2).email == "b@example.com"


def test_update_missing(svc):
    with pytest.raises(EmployeeNotFoundError):
        svc.update(1, EmployeeUpdate(position="x"))


def test_delete(svc, payload):
    svc.create(mk(payload))
    svc.delete(1)
    with pytest.raises(EmployeeNotFoundError):
        svc.get(1)
    with pytest.raises(EmployeeNotFoundError):
        svc.delete(1)


def test_deleted_email_reusable_and_ids_not_reused(svc, payload):
    svc.create(mk(payload))
    svc.delete(1)
    assert svc.create(mk(payload)).id == 2


def test_department_filter(svc, payload):
    svc.create(mk(payload))
    svc.create(mk(payload, email="b@example.com", department="Sales"))
    assert [e.id for e in svc.list(department="engineering")] == [1]
    assert [e.id for e in svc.list(department="  SALES ")] == [2]
    assert svc.list(department="HR") == []
    assert len(svc.list()) == 2


def test_pagination(svc, payload):
    for i in range(5):
        svc.create(mk(payload, email=f"u{i}@example.com"))
    assert [e.id for e in svc.list(skip=1, limit=2)] == [2, 3]
    assert [e.id for e in svc.list(skip=4, limit=10)] == [5]
    assert svc.list(skip=10) == []


def test_copies_do_not_leak(svc, payload):
    created = svc.create(mk(payload))
    created.first_name = "Hacked"
    assert svc.get(1).first_name == "Jane"
    got = svc.get(1)
    got.first_name = "Hacked"
    assert svc.get(1).first_name == "Jane"
    svc.list()[0].first_name = "Hacked"
    assert svc.get(1).first_name == "Jane"
    u = svc.update(1, EmployeeUpdate(position="X"))
    u.position = "Y"
    assert svc.get(1).position == "X"


def test_reset(svc, payload):
    svc.create(mk(payload))
    svc.reset()
    assert svc.list() == []
    assert svc.create(mk(payload)).id == 1


def test_fresh_instance_isolated(payload):
    assert EmployeeService().list() == []
