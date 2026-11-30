"""API роутер для управления учётными записями (только для admin)."""

from fastapi import APIRouter, Depends

from src.api.dependencies import require_admin
from src.container import auth_manager
from src.dtos.requests import UserCreateRequest
from src.dtos.responses import UserAccountResponse
from src.models import Role, User

router = APIRouter(prefix="/api/users", tags=["users"])


def to_response(user: User) -> UserAccountResponse:
    """Преобразует доменного пользователя в ответ без хеша пароля."""
    return UserAccountResponse(
        username=user.username, role=user.role.value, employee_id=user.employee_id
    )


@router.get(
    "",
    summary="Получить список пользователей",
    description="Возвращает все учётные записи. Доступно только для роли admin.",
    dependencies=[Depends(require_admin)],
    responses={
        401: {"description": "Необходима авторизация"},
        403: {"description": "Недостаточно прав"},
    },
)
def get_users() -> list[UserAccountResponse]:
    """Отдаёт список учётных записей."""
    return [to_response(user) for user in auth_manager.list_users()]


@router.post(
    "",
    status_code=201,
    summary="Создать пользователя",
    description=(
        "Создаёт учётную запись для существующего сотрудника. "
        "Доступно только для роли admin."
    ),
    dependencies=[Depends(require_admin)],
    responses={
        400: {"description": "Ошибка бизнес-валидации"},
        401: {"description": "Необходима авторизация"},
        403: {"description": "Недостаточно прав"},
        404: {"description": "Сотрудник не найден"},
        409: {"description": "Логин занят или у сотрудника уже есть учётная запись"},
        422: {"description": "Ошибка формата данных"},
    },
)
def create_user(user_in: UserCreateRequest) -> UserAccountResponse:
    """Создаёт учётную запись и возвращает её данные."""
    user = auth_manager.add_user(
        username=user_in.username,
        password=user_in.password,
        employee_id=user_in.employee_id,
        role=Role(user_in.role),
    )
    return to_response(user)
