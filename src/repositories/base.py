"""Абстрактные контракты репозиториев: сервисы зависят от них, а не от SQLAlchemy."""

import uuid
from abc import ABC, abstractmethod
from datetime import date, datetime

from src.models import Employee, Shift, User


class EmployeeRepository(ABC):
    """Контракт хранилища сотрудников."""

    @abstractmethod
    def add(self, employee: Employee) -> Employee:
        """Сохраняет сотрудника и возвращает его."""

    @abstractmethod
    def get(self, employee_id: uuid.UUID) -> Employee | None:
        """Возвращает сотрудника по id или None."""

    @abstractmethod
    def list_all(self) -> list[Employee]:
        """Возвращает всех сотрудников, отсортированных по ФИО."""

    @abstractmethod
    def update(self, employee: Employee) -> None:
        """Обновляет данные сотрудника."""
        pass


class UserRepository(ABC):
    """Контракт хранилища учётных записей."""

    @abstractmethod
    def add(self, user: User) -> User:
        """Сохраняет пользователя и возвращает его."""

    @abstractmethod
    def get_by_username(self, username: str) -> User | None:
        """Возвращает пользователя по логину или None."""

    @abstractmethod
    def get_by_employee_id(self, employee_id: uuid.UUID) -> User | None:
        """Возвращает учётную запись сотрудника или None."""

    @abstractmethod
    def list_all(self) -> list[User]:
        """Возвращает всех пользователей, отсортированных по логину."""


class ShiftRepository(ABC):
    """Контракт хранилища смен и выполненных работ."""

    @abstractmethod
    def add(self, shift: Shift) -> Shift:
        """Сохраняет смену вместе с работами и возвращает её."""

    @abstractmethod
    def list_all(self, employee_id: uuid.UUID | None = None) -> list[Shift]:
        """Возвращает смены (всех или одного сотрудника) по времени начала."""

    @abstractmethod
    def list_between(
        self,
        date_from: date,
        date_to: date,
        employee_id: uuid.UUID | None = None,
    ) -> list[Shift]:
        """Возвращает смены, начавшиеся в периоде (границы включаются)."""

    @abstractmethod
    def find_overlapping(
        self, employee_id: uuid.UUID, start_at: datetime, end_at: datetime
    ) -> list[Shift]:
        """Возвращает смены сотрудника, пересекающиеся с заданным интервалом."""
