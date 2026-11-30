"""Общие объекты веб-интерфейса: шаблоны и проверка сессии."""

from fastapi import Request
from fastapi.templating import Jinja2Templates

templates = Jinja2Templates(directory="web")


def session_username(request: Request) -> str | None:
    """Возвращает текущего пользователя из сессии."""
    return request.session.get("user")
