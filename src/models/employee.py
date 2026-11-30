"""Модель сотрудника."""

import re
import uuid
from dataclasses import dataclass, field
from datetime import date

NAME_PATTERN = re.compile(r"^[А-Яа-яЁёA-Za-z\- ]+$")


@dataclass
class Employee:
    """Сотрудник: ФИО, должность, контакты и признак активности."""

    full_name: str
    position: str = ""
    department: str | None = None
    hire_date: date = field(default_factory=date.today)
    phone: str | None = None
    email: str | None = None
    active: bool = True
    id: uuid.UUID = field(default_factory=uuid.uuid4)

    def validate_full_name(self) -> list[str]:
        """Проверяет ФИО. Возвращает список ошибок."""
        errors = []

        if not self.full_name:
            errors.append("ФИО не может быть пустым")

        if self.full_name and len(self.full_name.split()) < 2:
            errors.append("Укажите фамилию и имя (минимум два слова)")

        if self.full_name and len(self.full_name) > 150:
            errors.append("ФИО не может быть длиннее 150 символов")

        if self.full_name and not NAME_PATTERN.fullmatch(self.full_name):
            errors.append("ФИО может содержать только буквы, пробелы и дефисы")

        return errors

    def validate_position(self) -> list[str]:
        """Проверяет должность. Возвращает список ошибок."""
        errors = []

        if not self.position:
            errors.append("Должность не может быть пустой")

        if self.position and len(self.position) > 50:
            errors.append("Должность не может быть длиннее 50 символов")

        return errors

    def validate(self) -> list[str]:
        """Проверяет ФИО и должность. Возвращает список ошибок."""
        return self.validate_full_name() + self.validate_position()

    def deactivate(self) -> None:
        """Помечает сотрудника как уволенного (неактивного)."""
        self.active = False
