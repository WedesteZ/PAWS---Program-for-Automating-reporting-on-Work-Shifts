"""Репозитории PAWS, по одному модулю на сущность."""

from src.repositories.employee import EmployeeRepository
from src.repositories.shift import ShiftRepository
from src.repositories.user import UserRepository

__all__ = ["EmployeeRepository", "ShiftRepository", "UserRepository"]
