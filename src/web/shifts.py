"""HTML-маршруты дашборда и добавления смен."""

import urllib.parse
from datetime import date, time
from uuid import UUID

from fastapi import APIRouter, Depends, Form, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse

from src.container import paws_core
from src.web.common import session_username, templates

router = APIRouter(include_in_schema=False)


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
