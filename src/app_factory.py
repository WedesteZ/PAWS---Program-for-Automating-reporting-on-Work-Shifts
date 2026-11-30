"""Фабрика приложения FastAPI."""

import os

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from src.api.auth import router as auth_router
from src.api.employees import router as employees_router
from src.api.errors import register_exception_handlers
from src.api.reports import router as reports_router
from src.api.shifts import router as shifts_router
from src.api.system import router as system_router
from src.api.users import router as users_router
from src.web.routes import router as web_router
from src.web.users import router as web_users_router


def create_app() -> FastAPI:
    """Собирает приложение: роутеры, обработчики ошибок, сессии и статику."""
    app = FastAPI(
        title="PAWS API",
        description="API и веб-интерфейс автоматизации отчётности по рабочим сменам.",
        version="0.1.0",
    )
    for router in (
        system_router,
        auth_router,
        employees_router,
        shifts_router,
        reports_router,
        users_router,
        web_router,
        web_users_router,
    ):
        app.include_router(router)

    register_exception_handlers(app)
    app.add_middleware(SessionMiddleware, secret_key=os.environ["SESSION_SECRET"])
    app.mount("/static", StaticFiles(directory="web"), name="static")
    return app
