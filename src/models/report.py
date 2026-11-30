"""Модели отчёта."""

from dataclasses import dataclass
from datetime import date, time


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
