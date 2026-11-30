"""Сервис сотрудников."""

from collections.abc import Callable
from uuid import UUID

from sqlalchemy.orm import Session, sessionmaker

from src.models import Employee
from src.repositories import EmployeeRepository, SqlEmployeeRepository


class EmployeeService:
    """Бизнес-логика работы с сотрудниками."""

    def __init__(
        self,
        session_factory: sessionmaker[Session],
        employee_repo: Callable[[Session], EmployeeRepository] = SqlEmployeeRepository,
    ) -> None:
        self.session_factory = session_factory
        self.employee_repo = employee_repo

    def add(self, full_name: str, position: str = "") -> Employee:
        """Создаёт сотрудника после проверки ФИО и должности.

        Лишние пробелы в ФИО и должности убираются.

        Raises:
            ValueError: если ФИО или должность не прошли проверку.
        """
        full_name = " ".join(full_name.split())
        position = position.strip()
        employee = Employee(full_name=full_name, position=position)
        errors = employee.validate()
        if errors:
            raise ValueError("; ".join(errors))
        with self.session_factory.begin() as session:
            return self.employee_repo(session).add(employee)

    def list_all(self) -> list[Employee]:
        """Возвращает всех сотрудников, отсортированных по ФИО."""
        with self.session_factory() as session:
            return self.employee_repo(session).list_all()

    def deactivate(self, employee_id: UUID) -> None:
        """Деактивирует сотрудника по его ID.

        Raises:
            ValueError: если сотрудник не найден или уже деактивирован.
        """
        with self.session_factory.begin() as session:
            repo = self.employee_repo(session)

            # Убедитесь, что в репозитории (SqlEmployeeRepository) реализован метод get_by_id
            employee = repo.get_by_id(employee_id)

            if not employee:
                raise ValueError(f"Сотрудник с ID {employee_id} не найден.")

            if not employee.is_active:
                raise ValueError("Сотрудник уже деактивирован.")

            employee.deactivate()
            # session.begin() автоматически выполнит commit() при успешном выходе из блока with
