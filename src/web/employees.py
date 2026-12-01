"""HTML-маршруты справочника сотрудников."""

import urllib.parse
from uuid import UUID

from fastapi import APIRouter, Depends, Form, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse

from src.container import paws_core
from src.web.common import session_username, templates

router = APIRouter(include_in_schema=False)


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


@router.post("/employees/{employee_id}/deactivate")
async def deactivate_employee_ui(
    request: Request,
    employee_id: UUID,
    current_user: str | None = Depends(session_username),
) -> RedirectResponse:
    """Деактивирует сотрудника через веб-интерфейс."""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)

    if request.session.get("role") not in ["admin", "manager"]:
        error_msg = urllib.parse.quote("Недостаточно прав для деактивации.")
        return RedirectResponse(
            url=f"/employees?error={error_msg}",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    try:
        paws_core.deactivate_employee(employee_id)
    except ValueError as e:
        error_msg = urllib.parse.quote(str(e))
        return RedirectResponse(
            url=f"/employees?error={error_msg}",
            status_code=status.HTTP_303_SEE_OTHER,
        )

    return RedirectResponse(url="/employees", status_code=status.HTTP_303_SEE_OTHER)
