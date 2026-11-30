"""HTML-маршруты формирования и выгрузки отчётов."""

import logging
import os
import shutil
import tempfile
import urllib.parse
from datetime import date
from uuid import UUID

from fastapi import APIRouter, Depends, Form, Request, Response, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from starlette.background import BackgroundTask

from src.container import paws_core
from src.report import Report
from src.web.common import session_username, templates

logger = logging.getLogger(__name__)

router = APIRouter(include_in_schema=False)


def export_response(
    report: Report, fmt: str, date_from: date, date_to: date
) -> FileResponse:
    """Сохраняет отчёт во временный файл и отдаёт его на скачивание."""
    download_name = f"report_{date_from}_{date_to}.{fmt}"
    tmp_dir = tempfile.mkdtemp(prefix="paws_")
    path = os.path.join(tmp_dir, download_name)
    try:
        paws_core.export_report(report, fmt=fmt, filename=path)
    except Exception:
        shutil.rmtree(tmp_dir, ignore_errors=True)
        raise
    return FileResponse(
        path,
        filename=download_name,
        media_type="application/octet-stream",
        background=BackgroundTask(shutil.rmtree, tmp_dir, True),
    )


@router.get("/reports", response_class=HTMLResponse)
async def reports_page(
    request: Request,
    error: str | None = None,
    current_user: str | None = Depends(session_username),
) -> Response:
    """Отображает страницу управления отчетами."""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)

    employees = paws_core.list_employees()
    context = {
        "title": "PAWS - Отчеты",
        "username": current_user,
        "employees": employees,
        "selected_employee": "",
        "error": error,
    }
    return templates.TemplateResponse(
        request=request, name="reports.html", context=context
    )


@router.post("/reports/generate")
async def generate_report_ui(
    request: Request,
    date_from: str = Form(...),
    date_to: str = Form(...),
    employee_id: str = Form(""),
    export_format: str = Form(""),
    current_user: str | None = Depends(session_username),
) -> Response:
    """Генерирует отчет через веб-интерфейс."""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)

    user_role = request.session.get("role", "employee")

    if user_role not in ["admin", "manager"]:
        session_uid = request.session.get("user_id")
        if not session_uid:
            return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
        target_uuid = UUID(session_uid)
    else:
        target_uuid = (
            UUID(employee_id.strip()) if employee_id and employee_id.strip() else None
        )

    employees = paws_core.list_employees()
    try:
        d_from = date.fromisoformat(date_from)
        d_to = date.fromisoformat(date_to)

        report = paws_core.generate_report(
            date_from=d_from, date_to=d_to, employee_id=target_uuid
        )

        if export_format:
            return export_response(report, export_format, d_from, d_to)

        context = {
            "title": "PAWS - Результат отчета",
            "username": current_user,
            "employees": employees,
            "report": report,
            "selected_employee": str(employee_id) if employee_id else "",
            "date_from": date_from,
            "date_to": date_to,
        }
        return templates.TemplateResponse(
            request=request, name="reports.html", context=context
        )

    except ValueError as e:
        error_msg = urllib.parse.quote(str(e))
        return RedirectResponse(
            url=f"/reports?error={error_msg}",
            status_code=status.HTTP_302_FOUND,
        )
    except (OSError, RuntimeError):
        logger.exception("Ошибка при формировании отчёта")
        error_msg = urllib.parse.quote("Системная ошибка при генерации отчета.")
        return RedirectResponse(
            url=f"/reports?error={error_msg}",
            status_code=status.HTTP_302_FOUND,
        )
