from datetime import date, timedelta
from decimal import Decimal

import pytest
from pydantic import ValidationError

from app.schemas import EmployeeCreate, EmployeeUpdate


def make(payload, **kw):
    return EmployeeCreate(**{**payload, **kw})


def test_valid(payload):
    e = make(payload)
    assert e.salary == Decimal("85000.00")
    assert e.is_active is True


@pytest.mark.parametrize("field", ["first_name", "last_name"])
@pytest.mark.parametrize("bad", ["", "   ", "J4ne", "1Jane", "Jane!", "x" * 51, "-Jane"])
def test_bad_names(payload, field, bad):
    with pytest.raises(ValidationError):
        make(payload, **{field: bad})


@pytest.mark.parametrize("good", ["Mary-Jane", "O'Brien", "Anne Marie", "A"])
def test_good_names(payload, good):
    assert make(payload, first_name=good).first_name == good


def test_name_stripped(payload):
    assert make(payload, first_name="  Jane  ").first_name == "Jane"


def test_email_lowercased(payload):
    assert make(payload, email="Jane.DOE@Example.COM").email == "jane.doe@example.com"


@pytest.mark.parametrize("bad", ["nope", "a@", "@b.com", ""])
def test_bad_email(payload, bad):
    with pytest.raises(ValidationError):
        make(payload, email=bad)


@pytest.mark.parametrize("good", ["+14155552671", "4155552671", "1234567"])
def test_good_phone(payload, good):
    assert make(payload, phone=good).phone == good


@pytest.mark.parametrize("bad", ["123", "+0123456789", "abc1234567", "+1234567890123456", "12 345 6789"])
def test_bad_phone(payload, bad):
    with pytest.raises(ValidationError):
        make(payload, phone=bad)


def test_phone_optional(payload):
    del payload["phone"]
    assert make(payload).phone is None


@pytest.mark.parametrize("bad", ["0", "-1", "0.00", "10000000.01", "100.123"])
def test_bad_salary(payload, bad):
    with pytest.raises(ValidationError):
        make(payload, salary=bad)


@pytest.mark.parametrize("good", ["0.01", "10000000", "100.5", "100.55"])
def test_good_salary(payload, good):
    assert make(payload, salary=good).salary == Decimal(good)


def test_future_hire_date(payload):
    with pytest.raises(ValidationError):
        make(payload, hire_date=date.today() + timedelta(days=1))


def test_today_hire_date_ok(payload):
    assert make(payload, hire_date=date.today()).hire_date == date.today()


def test_missing_required(payload):
    del payload["department"]
    with pytest.raises(ValidationError):
        make(payload)


def test_extra_fields_forbidden_create(payload):
    with pytest.raises(ValidationError):
        make(payload, id=5)


def test_extra_fields_forbidden_update():
    with pytest.raises(ValidationError):
        EmployeeUpdate(nickname="x")


def test_empty_update_rejected():
    with pytest.raises(ValidationError):
        EmployeeUpdate()


def test_partial_update_ok():
    u = EmployeeUpdate(position="Lead")
    assert u.model_dump(exclude_unset=True) == {"position": "Lead"}


def test_update_validators_apply():
    assert EmployeeUpdate(email="A@B.COM").email == "a@b.com"
    with pytest.raises(ValidationError):
        EmployeeUpdate(salary="-5")
    with pytest.raises(ValidationError):
        EmployeeUpdate(hire_date=date.today() + timedelta(days=2))
