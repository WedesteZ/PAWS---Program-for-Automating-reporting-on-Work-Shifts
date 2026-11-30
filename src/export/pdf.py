"""Экспорт отчёта в PDF."""

from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from src.export.base import (
    HEADERS,
    Exporter,
    format_date,
    format_time,
    period_line,
    report_title,
    summary_line,
)
from src.models import Report

FONT_PATH = Path(__file__).resolve().parent / "fonts" / "DejaVuSans.ttf"


class PdfExporter(Exporter):
    """Экспорт отчёта в формат PDF с поддержкой кириллицы."""

    FONT = "DejaVu"

    def export(self, report: Report, filename: str) -> str:
        """Записывает отчёт в PDF: длинный текст переносится, шапка повторяется.

        Raises:
            ValueError: если не найден файл шрифта с кириллицей.
        """
        if not FONT_PATH.exists():
            raise ValueError("Не найден шрифт DejaVuSans.ttf для PDF-отчёта")
        if self.FONT not in pdfmetrics.getRegisteredFontNames():
            pdfmetrics.registerFont(TTFont(self.FONT, str(FONT_PATH)))

        title_style = ParagraphStyle(
            "title", fontName=self.FONT, fontSize=14, leading=20
        )
        text_style = ParagraphStyle("text", fontName=self.FONT, fontSize=9, leading=11)
        head_style = ParagraphStyle("head", parent=text_style, textColor=colors.white)

        def cell(value: object, style: ParagraphStyle = text_style) -> Paragraph:
            """Записывает значение и применяет форматирование к ячейке отчета."""
            return Paragraph(escape(str(value)), style)

        data = [[cell(h, head_style) for h in HEADERS]]
        for row in report.rows:
            data.append(
                [
                    cell(format_date(row.shift_date)),
                    cell(row.employee),
                    cell(format_time(row.time_start)),
                    cell(format_time(row.time_end)),
                    cell(row.hours),
                    cell(row.description),
                ]
            )

        table = Table(
            data,
            colWidths=[70, 125, 48, 46, 38, 188],
            repeatRows=1,
        )
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#3498db")),
                    ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
                    ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ]
            )
        )

        story = [Paragraph(escape(report_title(report)), title_style)]
        if report.period:
            story.append(Paragraph(escape(period_line(report)), text_style))
        story += [Spacer(1, 10), table, Spacer(1, 10)]
        story.append(Paragraph(escape(summary_line(report)), text_style))

        doc = SimpleDocTemplate(
            filename,
            pagesize=A4,
            leftMargin=36,
            rightMargin=36,
            topMargin=40,
            bottomMargin=40,
        )
        doc.build(story)
        return filename
