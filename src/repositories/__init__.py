"""Репозитории PAWS: абстрактные контракты и реализации на SQLAlchemy."""

from src.repositories.base import (
    EmployeeRepository,
    ShiftRepository,
    UserRepository,
)
from src.repositories.employee import SqlEmployeeRepository
from src.repositories.shift import SqlShiftRepository
from src.repositories.user import SqlUserRepository

__all__ = [
    "EmployeeRepository",
    "ShiftRepository",
    "SqlEmployeeRepository",
    "SqlShiftRepository",
    "SqlUserRepository",
    "UserRepository",
]
