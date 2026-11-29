"""Служебные маршруты приложения."""

from fastapi import APIRouter

router = APIRouter(tags=["system"])


@router.get(
    "/health",
    summary="Проверка работоспособности",
    description="Возвращает статус доступности веб-приложения.",
)
async def health_check() -> dict[str, str]:
    """Возвращает статус работоспособности сервиса."""
    return {"status": "ok"}
