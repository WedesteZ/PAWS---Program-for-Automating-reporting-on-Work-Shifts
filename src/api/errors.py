"""Глобальные обработчики ошибок приложения."""

import urllib.parse

from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, RedirectResponse

CONFLICT_MARKERS = (
    "пересекается",
    "совпадает",
    "уже существует",
    "уже есть",
    "уже деактивирован",
)
NOT_FOUND_MARKER = "не найден"


def status_for_error(message: str) -> int:
    """Подбирает HTTP-статус по тексту бизнес-ошибки."""
    lowered = message.lower()
    if any(marker in lowered for marker in CONFLICT_MARKERS):
        return status.HTTP_409_CONFLICT
    if NOT_FOUND_MARKER in lowered:
        return status.HTTP_404_NOT_FOUND
    return status.HTTP_400_BAD_REQUEST


def redirect_back_with_error(request: Request, message: str) -> RedirectResponse:
    """Возвращает пользователя на предыдущую страницу с текстом ошибки."""
    safe_msg = urllib.parse.quote(message)
    referer = request.headers.get("referer")
    base_url = str(request.base_url)

    if not referer or not referer.startswith(base_url):
        referer = "/"
    if "?" in referer:
        referer = referer.split("?")[0]

    return RedirectResponse(
        url=f"{referer}?error={safe_msg}", status_code=status.HTTP_302_FOUND
    )


async def value_error_handler(
    request: Request, exc: ValueError
) -> JSONResponse | RedirectResponse:
    """Глобальный перехватчик ValueError из сервисного слоя."""
    if request.url.path.startswith("/api/"):
        return JSONResponse(
            status_code=status_for_error(str(exc)), content={"detail": str(exc)}
        )
    return redirect_back_with_error(request, str(exc))


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse | RedirectResponse:
    """
    Глобальный перехватчик ошибок валидации Pydantic (422).
    Форматирует стандартный список ошибок FastAPI в единую понятную строку.
    """
    error_messages = []
    for err in exc.errors():
        loc = ".".join(str(x) for x in err["loc"])
        error_messages.append(f"[{loc}]: {err['msg']}")

    detail_str = "; ".join(error_messages)

    if request.url.path.startswith("/api/"):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail": detail_str},
        )
    return redirect_back_with_error(request, detail_str)


def register_exception_handlers(app: FastAPI) -> None:
    """Подключает глобальные обработчики ошибок к приложению."""
    app.add_exception_handler(ValueError, value_error_handler)
    app.add_exception_handler(RequestValidationError, validation_exception_handler)
