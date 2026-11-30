"""HTML-маршруты управления пользователями (только для admin)."""

import urllib.parse
from uuid import UUID

from fastapi import APIRouter, Depends, Form, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse

from src.container import auth_manager, paws_core
from src.models import Role
from src.web.common import session_username, templates

router = APIRouter(include_in_schema=False)


def redirect_with_error(url: str, message: str) -> RedirectResponse:
    """Возвращает редирект на страницу с текстом ошибки в параметре error."""
    return RedirectResponse(
        url=f"{url}?error={urllib.parse.quote(message)}",
        status_code=status.HTTP_302_FOUND,
    )


@router.get("/users", response_class=HTMLResponse)
async def users_page(
    request: Request,
    error: str | None = None,
    current_user: str | None = Depends(session_username),
) -> Response:
    """Отображает список пользователей и форму создания (только admin)."""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    if request.session.get("role") != "admin":
        return redirect_with_error("/", "Недостаточно прав.")

    employees = paws_core.list_employees()
    names = {employee.id: employee.full_name for employee in employees}
    users = [
        {
            "username": user.username,
            "role": user.role.value,
            "employee": names.get(user.employee_id, str(user.employee_id)),
        }
        for user in auth_manager.list_users()
    ]
    context = {
        "title": "PAWS - Пользователи",
        "username": current_user,
        "users": users,
        "employees": employees,
        "roles": [role.value for role in Role],
        "error": error,
    }
    return templates.TemplateResponse(
        request=request, name="users.html", context=context
    )


@router.post("/users/add")
async def add_user(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    employee_id: str = Form(...),
    role: str = Form(...),
    current_user: str | None = Depends(session_username),
) -> RedirectResponse:
    """Создаёт учётную запись через веб-интерфейс (только admin)."""
    if not current_user:
        return RedirectResponse(url="/login", status_code=status.HTTP_302_FOUND)
    if request.session.get("role") != "admin":
        return redirect_with_error("/users", "Недостаточно прав.")

    if role not in {item.value for item in Role}:
        return redirect_with_error("/users", "Неизвестная роль.")

    try:
        employee_uuid = UUID(employee_id)
    except ValueError:
        return redirect_with_error("/users", "Некорректный ID сотрудника.")

    try:
        auth_manager.add_user(username.strip(), password, employee_uuid, Role(role))
    except ValueError as e:
        return redirect_with_error("/users", str(e))

    return RedirectResponse(url="/users", status_code=status.HTTP_302_FOUND)
