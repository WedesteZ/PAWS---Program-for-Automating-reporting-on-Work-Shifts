import uuid
from datetime import date, datetime, time, timedelta

import pytest

from src.models import Employee, Shift, User


def test_shift_from_times_normal():
    """Проверка обычной дневной смены"""
    shift = Shift.from_times(
        employee_id=uuid.uuid4(),
        shift_date=date(2026, 11, 11),
        start=time(9, 0),
        end=time(18, 0),
    )
    assert shift.start_at == datetime(2026, 11, 11, 9, 0)
    assert shift.end_at == datetime(2026, 11, 11, 18, 0)
    assert shift.duration_hours == 9.0


def test_shift_from_times_night():
    """Проверка ночной смены с переходом на следующие сутки"""
    shift = Shift.from_times(
        employee_id=uuid.uuid4(),
        shift_date=date(2026, 11, 11),
        start=time(22, 0),
        end=time(6, 0),
    )
    assert shift.start_at == datetime(2026, 11, 11, 22, 0)
    assert shift.end_at == datetime(2026, 11, 12, 6, 0)
    assert shift.duration_hours == 8.0


def test_shift_from_times_equal_start_end():
    """Проверка смены, где начало равно окончанию (считается как 0 часов)"""
    shift = Shift.from_times(
        employee_id=uuid.uuid4(),
        shift_date=date(2026, 11, 11),
        start=time(9, 0),
        end=time(9, 0),
    )
    assert shift.duration_hours == 0.0


def test_shift_duration_hours_rounding():
    """Проверка округления дробного значения продолжительности смены"""
    shift = Shift.from_times(
        employee_id=uuid.uuid4(),
        shift_date=date(2026, 11, 11),
        start=time(9, 0),
        end=time(17, 30),
    )
    assert shift.duration_hours == 8.5


def test_shift_description():
    """Проверка поля примечания: по умолчанию и с заданным текстом"""
    shift_empty = Shift.from_times(
        employee_id=uuid.uuid4(),
        shift_date=date(2026, 11, 11),
        start=time(9, 0),
        end=time(18, 0),
    )
    assert shift_empty.description == ""

    shift_with_text = Shift.from_times(
        employee_id=uuid.uuid4(),
        shift_date=date(2026, 11, 11),
        start=time(9, 0),
        end=time(18, 0),
        description="Тестовое примечание",
    )
    assert shift_with_text.description == "Тестовое примечание"


def test_shift_properties(test_shift):
    """Проверка свойств, возвращающих дату и время из меток (использует фикстуру)"""
    assert test_shift.shift_date == date(2026, 11, 11)
    assert test_shift.time_start == time(9, 0)
    assert test_shift.time_end == time(18, 0)


@pytest.mark.parametrize(
    "name",
    [
        "Иванов Иван",
        "Иван " + "А" * 145,
        "Салтыков-Щедрин Михаил",
        "John Doe",
    ],
)
def test_validate_full_name_valid(name: str):
    """Проверки корректных данных: список ошибок должен быть пустым"""
    errors = Employee(full_name=name).validate_full_name()
    assert not errors


@pytest.mark.parametrize(
    "name",
    [
        "",
        "Иванов",
        "А" * 151,
        "Иван123",
        "Иван@Иванов",
    ],
)
def test_validate_full_name_invalid(name: str):
    """Некорректное ФИО"""
    errors = Employee(full_name=name).validate_full_name()
    assert errors


@pytest.mark.parametrize(
    "position",
    [
        "Оператор",
        "А" * 50,
    ],
)
def test_validate_position_valid(position: str):
    """Корректная должность"""
    errors = Employee(full_name="Иванов Иван", position=position).validate_position()
    assert not errors


@pytest.mark.parametrize(
    "position",
    [
        "",
        "А" * 51,
    ],
)
def test_validate_position_invalid(position: str):
    """Некорректная должность"""
    errors = Employee(full_name="Иванов Иван", position=position).validate_position()
    assert errors


@pytest.mark.parametrize(
    "username",
    [
        "usr",
        "a" * 30,
        "user_name",
        "user123",
    ],
)
def test_validate_username_valid(username: str):
    """Корректный логин"""
    errors = User.validate_username(username)
    assert not errors


@pytest.mark.parametrize(
    "username",
    [
        "ab",
        "a" * 31,
        "пользователь",
        "user name",
    ],
)
def test_validate_username_invalid(username: str):
    """Некорректный логин"""
    errors = User.validate_username(username)
    assert errors


@pytest.mark.parametrize(
    "password",
    [
        "pass",
        "a" * 64,
    ],
)
def test_validate_password_valid(password: str):
    """Корректный пароль"""
    errors = User.validate_password(password)
    assert not errors


@pytest.mark.parametrize(
    "password",
    [
        "",
        "123",
        "a" * 65,
    ],
)
def test_validate_password_invalid(password: str):
    """Некорректный пароль"""
    errors = User.validate_password(password)
    assert errors


def test_employee_validate_valid():
    """Корректные ФИО и должность дают пустой список ошибок"""
    assert not Employee(full_name="Иванов Иван", position="Оператор").validate()


def test_employee_validate_collects_all_errors():
    """validate() объединяет ошибки ФИО и должности"""
    errors = Employee(full_name="Иванов", position="").validate()
    assert len(errors) == 2


def test_shift_validate_valid(test_shift):
    """Корректная смена даёт пустой список ошибок"""
    assert not test_shift.validate()


def test_shift_validate_equal_start_end(test_shift):
    """Совпадение начала и окончания даёт ошибку"""
    test_shift.end_at = test_shift.start_at
    assert test_shift.validate()


def test_shift_validate_too_long(test_shift):
    """Смена больше 24 часов даёт ошибку"""
    test_shift.end_at = test_shift.start_at + timedelta(hours=25)
    assert test_shift.validate()
