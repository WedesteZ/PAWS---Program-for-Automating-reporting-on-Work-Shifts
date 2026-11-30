"""Фабрика экспортёров."""

from src.export.base import Exporter
from src.export.pdf import PdfExporter
from src.export.xlsx import XlsxExporter

EXPORTERS = {
    "xlsx": XlsxExporter,
    "pdf": PdfExporter,
}


def get_exporter(fmt: str) -> Exporter:
    """Фабрика: возвращает экспортёр по названию формата.

    Args:
        fmt: Название формата (например, 'pdf', 'xlsx').

    Returns:
        Экземпляр класса экспортёра.

    Raises:
        ValueError: Если формат не поддерживается.
    """
    exporter_class = EXPORTERS.get(fmt.lower())
    if not exporter_class:
        raise ValueError(f"Неизвестный формат отчёта: {fmt}")
    return exporter_class()
