"""Модели учётной записи и ролей."""

import re
import uuid
from dataclasses import dataclass, field
from enum import Enum

USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.\-]{3,30}$")


class Role(Enum):
    """Роль пользователя в системе."""

    ADMIN = "admin"
    MANAGER = "manager"
    EMPLOYEE = "employee"


@dataclass
class User:
    """Учётная запись для входа в систему, привязанная к сотруднику."""

    username: str
    password_hash: str
    employee_id: uuid.UUID
    role: Role
    id: uuid.UUID = field(default_factory=uuid.uuid4)

    @staticmethod
    def validate_username(username: str) -> list[str]:
        """Проверяет имя пользователя. Возвращает список ошибок."""
        errors = []

        if not username:
            errors.append("Имя пользователя не может быть пустым")

        if username and not USERNAME_PATTERN.fullmatch(username):
            errors.append(
                "Логин может содержать только латинские буквы, "
                "цифры и символы _ . - (3-30 символов)"
            )

        return errors

    @staticmethod
    def validate_password(password: str) -> list[str]:
        """Проверяет пароль до хеширования. Возвращает список ошибок."""
        errors = []

        if not password:
            errors.append("Пароль не может быть пустым")

        if password and len(password) < 4:
            errors.append("Пароль должен содержать минимум 4 символа")

        if password and len(password) > 64:
            errors.append("Пароль не может быть длиннее 64 символов")

        return errors
