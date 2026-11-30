"""Тесты HTML-маршрутов управления пользователями (src/web/users.py)."""

from unittest.mock import MagicMock
from uuid import uuid4

from fastapi.testclient import TestClient

from src.models import Employee, Role, User
from tests.test_web_routes import _web_login


def test_users_page_requires_login(api_client: TestClient) -> None:
    """Проверяет редирект на /login без сессии."""
    response = api_client.get("/users", follow_redirects=False)
    assert response.status_code == 302
    assert response.headers["location"] == "/login"


def test_users_page_forbidden_for_manager(
    api_client: TestClient, api_mocks: tuple[MagicMock, MagicMock]
) -> None:
    """Проверяет редирект с ошибкой для роли manager."""
    _, mock_auth = api_mocks
    _web_login(api_client, mock_auth, role="manager")

    response = api_client.get("/users", follow_redirects=False)

    assert response.status_code == 302
    assert response.headers["location"].startswith("/?error=")


def test_users_page_shows_users_for_admin(
    api_client: TestClient, api_mocks: tuple[MagicMock, MagicMock]
) -> None:
    """Проверяет, что admin видит список пользователей и имя сотрудника."""
    mock_core, mock_auth = api_mocks
    employee = Employee(full_name="Сидорова Анна", position="Оператор")
    mock_core.list_employees.return_value = [employee]
    mock_auth.list_users.return_value = [
        User(
            username="sidorova",
            password_hash="hash",
            employee_id=employee.id,
            role=Role.EMPLOYEE,
        )
    ]
    _web_login(api_client, mock_auth, role="admin")

    response = api_client.get("/users")

    assert response.status_code == 200
    assert "sidorova" in response.text
    assert "Сидорова Анна" in response.text
    assert "hash" not in response.text


def test_add_user_success(
    api_client: TestClient, api_mocks: tuple[MagicMock, MagicMock]
) -> None:
    """Проверяет создание пользователя админом и редирект на /users."""
    _, mock_auth = api_mocks
    _web_login(api_client, mock_auth, role="admin")
    employee_id = uuid4()

    response = api_client.post(
        "/users/add",
        data={
            "username": " petrov ",
            "password": "pass1234",
            "employee_id": str(employee_id),
            "role": "manager",
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["location"] == "/users"
    mock_auth.add_user.assert_called_once_with(
        "petrov", "pass1234", employee_id, Role.MANAGER
    )


def test_add_user_business_error_redirects_with_message(
    api_client: TestClient, api_mocks: tuple[MagicMock, MagicMock]
) -> None:
    """Проверяет редирект с текстом ошибки, если сервис отклонил данные."""
    _, mock_auth = api_mocks
    _web_login(api_client, mock_auth, role="admin")
    mock_auth.add_user.side_effect = ValueError("Логин занят")

    response = api_client.post(
        "/users/add",
        data={
            "username": "petrov",
            "password": "pass1234",
            "employee_id": str(uuid4()),
            "role": "employee",
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["location"].startswith("/users?error=")


def test_add_user_unknown_role(
    api_client: TestClient, api_mocks: tuple[MagicMock, MagicMock]
) -> None:
    """Проверяет отказ при неизвестной роли без вызова сервиса."""
    _, mock_auth = api_mocks
    _web_login(api_client, mock_auth, role="admin")

    response = api_client.post(
        "/users/add",
        data={
            "username": "petrov",
            "password": "pass1234",
            "employee_id": str(uuid4()),
            "role": "root",
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["location"].startswith("/users?error=")
    mock_auth.add_user.assert_not_called()


def test_add_user_forbidden_for_manager(
    api_client: TestClient, api_mocks: tuple[MagicMock, MagicMock]
) -> None:
    """Проверяет, что manager не может создавать пользователей."""
    _, mock_auth = api_mocks
    _web_login(api_client, mock_auth, role="manager")

    response = api_client.post(
        "/users/add",
        data={
            "username": "petrov",
            "password": "pass1234",
            "employee_id": str(uuid4()),
            "role": "employee",
        },
        follow_redirects=False,
    )

    assert response.status_code == 302
    assert response.headers["location"].startswith("/users?error=")
    mock_auth.add_user.assert_not_called()
