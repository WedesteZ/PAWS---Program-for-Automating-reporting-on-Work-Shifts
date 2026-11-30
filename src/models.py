import re
import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from enum import Enum

NAME_PATTERN = re.compile(r"^[А-Яа-яЁёA-Za-z\- ]+$")
USERNAME_PATTERN = re.compile(r"^[A-Za-z0-9_.\-]{3,30}$")


def new_id() -> str:
    """Генерирует уникальный идентификатор объекта (8 hex-символов)."""
    return uuid.uuid4().hex[:8]


class Role(Enum):
    """Роль пользователя в системе."""

    ADMIN = "admin"
    MANAGER = "manager"
    EMPLOYEE = "employee"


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


class ShiftStatus(Enum):
    """Статус рабочей смены."""

    DRAFT = "draft"
    CONFIRMED = "confirmed"
    CLOSED = "closed"


@dataclass
class CompletedWork:
    """Выполненная работа в рамках смены."""

    description: str
    work_date: date | None = None
    details: str | None = None
    id: uuid.UUID = field(default_factory=uuid.uuid4)


@dataclass
class Shift:
    """Рабочая смена сотрудника.

    Смена хранится как интервал: ночная смена заканчивается на следующие сутки.
    """

    employee_id: uuid.UUID
    start_at: datetime
    end_at: datetime
    note: str | None = None
    status: ShiftStatus = ShiftStatus.DRAFT
    works: list[CompletedWork] = field(default_factory=list)
    id: uuid.UUID = field(default_factory=uuid.uuid4)

    @classmethod
    def from_times(
        cls,
        employee_id: uuid.UUID,
        shift_date: date,
        start: time,
        end: time,
        description: str = "",
    ) -> "Shift":
        """Создаёт смену по дате и времени начала и окончания.

        Если окончание раньше начала, смена переходит на следующие сутки.
        """
        start_at = datetime.combine(shift_date, start)
        end_at = datetime.combine(shift_date, end)
        if end_at < start_at:
            end_at += timedelta(days=1)
        works = []
        if description:
            works.append(CompletedWork(description, work_date=shift_date))
        return cls(employee_id, start_at, end_at, works=works)

    def validate(self) -> list[str]:
        """Проверяет саму смену без обращения к БД. Возвращает список ошибок."""
        errors = []

        if self.start_at == self.end_at:
            errors.append("Время начала и окончания смены совпадает")

        if self.duration_hours > 24:
            errors.append("Смена не может длиться больше 24 часов")

        return errors

    @property
    def shift_date(self) -> date:
        """Дата начала смены."""
        return self.start_at.date()

    @property
    def time_start(self) -> time:
        """Время начала смены."""
        return self.start_at.time()

    @property
    def time_end(self) -> time:
        """Время окончания смены."""
        return self.end_at.time()

    @property
    def description(self) -> str:
        """Описание выполненных работ одной строкой."""
        return "; ".join(work.description for work in self.works)

    @property
    def duration_hours(self) -> float:
        """Длительность смены в часах (округление до 2 знаков)."""
        return round((self.end_at - self.start_at).total_seconds() / 3600, 2)


@dataclass(frozen=True)
class ReportRow:
    """Строка отчёта: одна смена одного сотрудника."""

    employee: str
    shift_date: date
    time_start: time
    time_end: time
    hours: float
    description: str


@dataclass(frozen=True)
class Report:
    """Готовый отчёт: заголовок, период, строки таблицы и итоги."""

    title: str
    period: str
    rows: list[ReportRow]
    total_shifts: int
    total_hours: float
