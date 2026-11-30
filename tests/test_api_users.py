"""Тесты API-роутера пользователей (/api/users)."""

from collections.abc import Callable
from unittest.mock import MagicMock
from uuid import UUID, uuid4

from fastapi.testclient import TestClient

from src.models import Role, User

NEW_USER = {
    "username": "sidorov",
    "password": "worker123",
    "employee_id": "123e4567-e89b-12d3-a456-426614174000",
    "role": "employee",
}


def make_user(username: str = "sidorov", role: Role = Role.EMPLOYEE) -> User:
    """Создаёт доменного пользователя для подстановки в мок."""
    return User(username=username, password_hash="hash", employee_id=uuid4(), role=role)


def test_get_users_unauthorized(api_client: TestClient) -> None:
    """Проверяет отказ 401 при запросе списка пользователей без сессии."""
    assert api_client.get("/api/users").status_code == 401


def test_get_users_forbidden_for_manager(
    api_client: TestClient, login_as: Callable[..., UUID | str]
) -> None:
    """Проверяет отказ 403 для роли manager."""
    login_as(role="manager")
    assert api_client.get("/api/users").status_code == 403


def test_get_users_success_hides_password(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
) -> None:
    """Проверяет, что admin получает список без хеша пароля."""
    _, mock_auth = api_mocks
    user = make_user()
    mock_auth.list_users.return_value = [user]
    login_as(role="admin")

    response = api_client.get("/api/users")

    assert response.status_code == 200
    assert response.json() == [
        {
            "username": "sidorov",
            "role": "employee",
            "employee_id": str(user.employee_id),
        }
    ]


def test_create_user_unauthorized(api_client: TestClient) -> None:
    """Проверяет отказ 401 при создании пользователя без сессии."""
    assert api_client.post("/api/users", json=NEW_USER).status_code == 401


def test_create_user_forbidden_for_manager(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
) -> None:
    """Проверяет отказ 403 для роли manager и отсутствие вызова сервиса."""
    _, mock_auth = api_mocks
    login_as(role="manager")

    response = api_client.post("/api/users", json=NEW_USER)

    assert response.status_code == 403
    mock_auth.add_user.assert_not_called()


def test_create_user_success(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
) -> None:
    """Проверяет создание пользователя администратором."""
    _, mock_auth = api_mocks
    mock_auth.add_user.return_value = make_user()
    login_as(role="admin")

    response = api_client.post("/api/users", json=NEW_USER)

    assert response.status_code == 201
    assert response.json()["username"] == "sidorov"
    mock_auth.add_user.assert_called_once_with(
        username="sidorov",
        password="worker123",
        employee_id=UUID(NEW_USER["employee_id"]),
        role=Role.EMPLOYEE,
    )


def test_create_user_conflict(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
) -> None:
    """Проверяет ответ 409, если логин занят."""
    _, mock_auth = api_mocks
    mock_auth.add_user.side_effect = ValueError(
        "Пользователь с таким именем уже существует"
    )
    login_as(role="admin")

    response = api_client.post("/api/users", json=NEW_USER)

    assert response.status_code == 409
    assert "уже существует" in response.json()["detail"]


def test_create_user_account_exists_conflict(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
) -> None:
    """Проверяет ответ 409, если у сотрудника уже есть учётная запись."""
    _, mock_auth = api_mocks
    mock_auth.add_user.side_effect = ValueError(
        "У этого сотрудника уже есть учётная запись"
    )
    login_as(role="admin")

    assert api_client.post("/api/users", json=NEW_USER).status_code == 409


def test_create_user_employee_not_found(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
) -> None:
    """Проверяет ответ 404, если сотрудник не найден."""
    _, mock_auth = api_mocks
    mock_auth.add_user.side_effect = ValueError("Сотрудник с таким ID не найден")
    login_as(role="admin")

    assert api_client.post("/api/users", json=NEW_USER).status_code == 404


def test_create_user_invalid_role_returns_422(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
) -> None:
    """Проверяет ответ 422 при неизвестной роли."""
    _, mock_auth = api_mocks
    login_as(role="admin")

    response = api_client.post("/api/users", json={**NEW_USER, "role": "root"})

    assert response.status_code == 422
    mock_auth.add_user.assert_not_called()


def test_create_user_short_password_returns_422(
    api_client: TestClient, login_as: Callable[..., UUID | str]
) -> None:
    """Проверяет ответ 422 при слишком коротком пароле."""
    login_as(role="admin")

    response = api_client.post("/api/users", json={**NEW_USER, "password": "123"})

    assert response.status_code == 422
