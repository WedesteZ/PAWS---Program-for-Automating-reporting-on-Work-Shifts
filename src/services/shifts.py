"""Сервис рабочих смен."""

import uuid
from collections.abc import Callable
from datetime import date, time

from sqlalchemy.orm import Session, sessionmaker

from src.models import Shift
from src.repositories import (
    EmployeeRepository,
    ShiftRepository,
    SqlEmployeeRepository,
    SqlShiftRepository,
)


class ShiftService:
    """Бизнес-логика работы со сменами."""

    def __init__(
        self,
        session_factory: sessionmaker[Session],
        employee_repo: Callable[[Session], EmployeeRepository] = SqlEmployeeRepository,
        shift_repo: Callable[[Session], ShiftRepository] = SqlShiftRepository,
    ) -> None:
        self.session_factory = session_factory
        self.employee_repo = employee_repo
        self.shift_repo = shift_repo

    def add(
        self,
        employee_id: uuid.UUID,
        shift_date: date,
        start: time,
        end: time,
        description: str = "",
    ) -> Shift:
        """Создаёт смену после проверки корректности.

        Raises:
            ValueError: если смена не прошла валидацию.
        """
        shift = Shift.from_times(employee_id, shift_date, start, end, description)
        with self.session_factory.begin() as session:
            employees = self.employee_repo(session)
            shifts = self.shift_repo(session)
            errors = self._collect_errors(shift, employees, shifts)
            if errors:
                raise ValueError("; ".join(errors))
            return shifts.add(shift)

    @staticmethod
    def _collect_errors(
        shift: Shift, employees: EmployeeRepository, shifts: ShiftRepository
    ) -> list[str]:
        """Проверяет смену и её связь с БД. Возвращает список ошибок."""
        errors = []

        employee = employees.get(shift.employee_id)
        if employee is None:
            errors.append("Сотрудник с таким ID не найден")
        elif not employee.active:
            errors.append("Нельзя назначить смену деактивированному сотруднику")

        errors += shift.validate()

        for other in shifts.find_overlapping(
            shift.employee_id, shift.start_at, shift.end_at
        ):
            errors.append(
                f"Смена пересекается с другой сменой сотрудника: "
                f"{other.start_at:%Y-%m-%d %H:%M} - {other.end_at:%Y-%m-%d %H:%M}"
            )

        return errors

    def list_all(self, employee_id: uuid.UUID | None = None) -> list[Shift]:
        """Возвращает смены сотрудника (или все смены) по времени начала."""
        with self.session_factory() as session:
            return self.shift_repo(session).list_all(employee_id)
