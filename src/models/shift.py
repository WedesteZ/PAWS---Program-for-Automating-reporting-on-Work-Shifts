"""Модели рабочей смены и выполненных работ."""

import uuid
from dataclasses import dataclass, field
from datetime import date, datetime, time, timedelta
from enum import Enum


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
