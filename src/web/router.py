"""Общий роутер веб-интерфейса: собирает HTML-маршруты всех разделов."""

from fastapi import APIRouter

from src.web import auth, employees, reports, shifts, users

router = APIRouter(include_in_schema=False)
for module in (auth, shifts, employees, reports, users):
    router.include_router(module.router)
