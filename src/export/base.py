"""Базовый экспортёр и общие функции форматирования отчёта."""

from abc import ABC, abstractmethod
from datetime import date, time

from src.models import Report

HEADERS = ["Дата", "Сотрудник", "Начало", "Конец", "Часы", "Описание"]


def report_title(report: Report) -> str:
    """Возвращает заголовок отчёта."""
    return report.title or "Отчёт"


def format_date(value: date) -> str:
    """Форматирует дату как ДД.ММ.ГГГГ."""
    return f"{value:%d.%m.%Y}"


def format_time(value: time) -> str:
    """Форматирует время как ЧЧ:ММ."""
    return f"{value:%H:%M}"


def period_line(report: Report) -> str:
    """Возвращает строку с периодом отчёта (пустую, если период не задан)."""
    return f"Период: {report.period}" if report.period else ""


def summary_line(report: Report) -> str:
    """Возвращает итоговую строку: число смен и сумма часов."""
    return f"Всего смен: {report.total_shifts}; всего часов: {report.total_hours}"


class Exporter(ABC):
    """Базовый абстрактный класс экспортёра."""

    @abstractmethod
    def export(self, report: Report, filename: str) -> str:
        """Экспортирует отчёт в файл.

        Args:
            report: Объект отчёта с данными.
            filename: Имя файла для сохранения.

        Returns:
            Путь к сохранённому файлу.
        """
