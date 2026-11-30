"""Экспорт отчёта в Excel."""

import openpyxl
from openpyxl.styles import Font

from src.export.base import (
    HEADERS,
    Exporter,
    format_date,
    format_time,
    period_line,
    report_title,
)
from src.models import Report


class XlsxExporter(Exporter):
    """Экспорт отчёта в формат Excel (XLSX)."""

    WIDTHS = (12, 40, 9, 9, 8, 50)

    def export(self, report: Report, filename: str) -> str:
        """Записывает отчёт в XLSX с заголовками и итогами."""
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Отчёт PAWS"
        bold = Font(bold=True)

        ws.append([report_title(report)])
        ws.append([period_line(report)])
        ws.append([])
        ws.append(HEADERS)
        header_row = ws.max_row
        for row in report.rows:
            ws.append(
                [
                    format_date(row.shift_date),
                    row.employee,
                    format_time(row.time_start),
                    format_time(row.time_end),
                    row.hours,
                    row.description,
                ]
            )
        ws.append([])
        ws.append(["Всего смен:", report.total_shifts])
        ws.append(["Всего часов:", report.total_hours])

        ws["A1"].font = Font(bold=True, size=14)
        for cell in ws[header_row]:
            cell.font = bold
        for column, width in zip("ABCDEF", self.WIDTHS, strict=True):
            ws.column_dimensions[column].width = width
        ws.freeze_panes = ws.cell(row=header_row + 1, column=1)

        wb.save(filename)
        return filename
