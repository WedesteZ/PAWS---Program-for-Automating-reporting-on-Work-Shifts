"""HTML-маршруты веб-интерфейса PAWS."""

import logging
import os
import shutil
import tempfile
import urllib.parse
from datetime import date, time
from uuid import UUID

from fastapi import APIRouter, Depends, Form, Request, Response, status
from fastapi.responses import FileResponse, HTMLResponse, RedirectResponse
from fastapi.templating import Jinja2Templates
from starlette.background import BackgroundTask

from src.container import auth_manager, paws_core
from src.report import Report

logger = logging.getLogger(__name__)

router = APIRouter(include_in_schema=False)
templates = Jinja2Templates(directory="web")


def session_username(request: Request) -> str | None:
    """Возвращает текущего пользователя из сессии."""
    return request.session.get("user")


@router.get("/login", response_class=HTMLResponse)
async def login_page(request: Request) -> HTMLResponse:
    """Отображает страницу входа."""
    return templates.TemplateResponse(
        request=request, name="login.html", context={"title": "Вход в PAWS"}
    )


@router.post("/login")
async def login_post(
    request: Request, username: str = Form(...), password: str = Form(...)
) -> Response:
    """Обрабатывает данные формы авторизации."""
    try:
        user = auth_manager.login(username, password)
        request.session["user"] = getattr(user, "username", str(user))
        request.session["role"] = user.role.value
        request.session["user_id"] = str(user.employee_id)
        return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)
    except ValueError as e:
        return templates.TemplateResponse(
            request=request,
            name="login.html",
            context={"title": "Вход в PAWS", "error": str(e)},
        )


@router.get("/logout")
async def logout(request: Request) -> RedirectResponse:
    """Очищает сессию пользователя и выходит из аккаунта."""
    request.session.clear()
    return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)


@router.get("/", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    employee_id: str | None = None,
    error: str | None = None,
    current_user: str | None = Depends(session_username),
) -> Response:
    """Отображает дашборд управления сменами."""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)

    emp_uuid = None
    if employee_id and employee_id.strip():
        try:
            emp_uuid = UUID(employee_id.strip())
        except ValueError:
            pass

    shifts = paws_core.list_shifts(employee_id=emp_uuid)
    employees = paws_core.list_employees()

    context = {
        "title": "PAWS - Управление сменами",
        "username": current_user,
        "shifts": shifts,
        "employees": employees,
        "selected_employee": str(employee_id) if employee_id else "",
        "error": error,
    }
    return templates.TemplateResponse(
        request=request, name="index.html", context=context
    )


@router.post("/shifts/add")
async def add_shift(
    request: Request,
    employee_id: str = Form(...),
    shift_date: str = Form(...),
    time_start: str = Form(...),
    time_end: str = Form(...),
    description: str = Form(""),
    current_user: str | None = Depends(session_username),
) -> RedirectResponse:
    """Добавляет новую смену через веб-интерфейс."""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)

    if request.session.get("role") not in ["admin", "manager"]:
        error_msg = urllib.parse.quote("Недостаточно прав для добавления смены.")
        return RedirectResponse(
            url=f"/?error={error_msg}", status_code=status.HTTP_302_FOUND
        )

    try:
        emp_uuid = UUID(employee_id.strip())
        s_date = date.fromisoformat(shift_date)
        s_start = time.fromisoformat(time_start)
        s_end = time.fromisoformat(time_end)

        paws_core.add_shift(
            employee_id=emp_uuid,
            shift_date=s_date,
            start=s_start,
            end=s_end,
            description=description,
        )
    except ValueError as e:
        error_msg = urllib.parse.quote(str(e))
        return RedirectResponse(
            url=f"/?error={error_msg}", status_code=status.HTTP_302_FOUND
        )

    return RedirectResponse(url="/", status_code=status.HTTP_302_FOUND)


@router.get("/employees", response_class=HTMLResponse)
async def employees_page(
    request: Request,
    error: str | None = None,
    current_user: str | None = Depends(session_username),
) -> Response:
    """Отображает список всех сотрудников."""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)

    employees = paws_core.list_employees()
    context = {
        "title": "PAWS - Сотрудники",
        "username": current_user,
        "employees": employees,
        "error": error,
    }
    return templates.TemplateResponse(
        request=request, name="employees.html", context=context
    )


@router.post("/employees/add")
async def add_employee(
    request: Request,
    full_name: str = Form(...),
    position: str = Form(""),
    current_user: str | None = Depends(session_username),
) -> RedirectResponse:
    """Создает нового сотрудника через веб-интерфейс."""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)

    if request.session.get("role") not in ["admin", "manager"]:
        error_msg = urllib.parse.quote("Недостаточно прав.")
        return RedirectResponse(
            url=f"/employees?error={error_msg}",
            status_code=status.HTTP_302_FOUND,
        )

    try:
        paws_core.add_employee(full_name=full_name, position=position)
    except ValueError as e:
        error_msg = urllib.parse.quote(str(e))
        return RedirectResponse(
            url=f"/employees?error={error_msg}",
            status_code=status.HTTP_302_FOUND,
        )

    return RedirectResponse(url="/employees", status_code=status.HTTP_302_FOUND)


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
