"""HTML-маршруты входа и выхода."""

from fastapi import APIRouter, Form, Request, Response, status
from fastapi.responses import HTMLResponse, RedirectResponse

from src.container import auth_manager
from src.web.common import templates

router = APIRouter(include_in_schema=False)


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
