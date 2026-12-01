"""Тесты API-роутера сотрудников (/api/employees)."""

from collections.abc import Callable
from unittest.mock import MagicMock
from uuid import UUID

from fastapi.testclient import TestClient

from src.models import Employee


def test_get_employees_unauthorized(api_client: TestClient) -> None:
    """Проверяет отказ 401 при запросе списка сотрудников без сессии."""
    response = api_client.get("/api/employees")
    assert response.status_code == 401


def test_get_employees_success(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
    test_employee: Employee,
) -> None:
    """Проверяет получение списка сотрудников авторизованным пользователем."""
    mock_core, _ = api_mocks
    mock_core.list_employees.return_value = [test_employee]
    login_as(role="employee")

    response = api_client.get("/api/employees")

    assert response.status_code == 200
    assert response.json() == [
        {
            "id": str(test_employee.id),
            "full_name": test_employee.full_name,
            "position": test_employee.position,
        }
    ]


def test_create_employee_unauthorized(api_client: TestClient) -> None:
    """Проверяет отказ 401 при создании сотрудника без сессии."""
    response = api_client.post(
        "/api/employees",
        json={"full_name": "Петров Пётр", "position": "Инженер"},
    )
    assert response.status_code == 401


def test_create_employee_forbidden_for_employee_role(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
) -> None:
    """Проверяет отказ 403 при попытке создать сотрудника под ролью employee."""
    mock_core, _ = api_mocks
    login_as(role="employee")

    response = api_client.post(
        "/api/employees",
        json={"full_name": "Петров Пётр", "position": "Инженер"},
    )

    assert response.status_code == 403
    mock_core.add_employee.assert_not_called()


def test_create_employee_success_for_manager(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
    test_employee: Employee,
) -> None:
    """Проверяет создание сотрудника (201) под ролью manager."""
    mock_core, _ = api_mocks
    mock_core.add_employee.return_value = test_employee
    login_as(role="manager")

    response = api_client.post(
        "/api/employees",
        json={"full_name": "  Иванов Иван  ", "position": "  Оператор  "},
    )

    assert response.status_code == 201
    assert response.json()["id"] == str(test_employee.id)
    mock_core.add_employee.assert_called_once_with(
        full_name="Иванов Иван",
        position="Оператор",
    )


def test_create_employee_business_error_returns_400(
    api_client: TestClient,
    api_mocks: tuple[MagicMock, MagicMock],
    login_as: Callable[..., UUID | str],
) -> None:
    """Проверяет преобразование ValueError сервисного слоя в HTTP 400."""
    mock_core, _ = api_mocks
    mock_core.add_employee.side_effect = ValueError("Некорректное ФИО")
    login_as(role="admin")

    response = api_client.post(
        "/api/employees",
        json={"full_name": "Иванов Иван", "position": "Оператор"},
    )

    assert response.status_code == 400
    assert response.json() == {"detail": "Некорректное ФИО"}


def test_create_employee_validation_error_returns_422(
    api_client: TestClient,
    login_as: Callable[..., UUID | str],
) -> None:
    """Проверяет возврат 422 при невалидных данных сотрудника."""
    login_as(role="admin")

    response = api_client.post(
        "/api/employees",
        json={"full_name": "А", "position": ""},
    )

    def test_deactivate_employee_unauthorized(
        api_client: TestClient, test_employee: Employee
    ) -> None:
        """Проверяет отказ 401 при деактивации без сессии."""
        response = api_client.patch(f"/api/employees/{test_employee.id}/deactivate")
        assert response.status_code == 401

    def test_deactivate_employee_forbidden_for_employee_role(
        api_client: TestClient,
        api_mocks: tuple[MagicMock, MagicMock],
        login_as: Callable[..., UUID | str],
        test_employee: Employee,
    ) -> None:
        """Проверяет отказ 403 при попытке деактивировать под ролью employee."""
        mock_core, _ = api_mocks
        login_as(role="employee")

        response = api_client.patch(f"/api/employees/{test_employee.id}/deactivate")

        assert response.status_code == 403
        mock_core.deactivate_employee.assert_not_called()

    def test_deactivate_employee_success(
        api_client: TestClient,
        api_mocks: tuple[MagicMock, MagicMock],
        login_as: Callable[..., UUID | str],
        test_employee: Employee,
    ) -> None:
        """Проверяет успешную деактивацию (200) под ролью manager/admin."""
        mock_core, _ = api_mocks
        login_as(role="manager")

        response = api_client.patch(f"/api/employees/{test_employee.id}/deactivate")

        assert response.status_code == 200
        assert response.json() == {"detail": "Сотрудник успешно деактивирован"}
        mock_core.deactivate_employee.assert_called_once_with(test_employee.id)

    def test_deactivate_already_inactive_employee_returns_409(
        api_client: TestClient,
        api_mocks: tuple[MagicMock, MagicMock],
        login_as: Callable[..., UUID | str],
        test_employee: Employee,
    ) -> None:
        """Проверяет возврат 409 при повторной деактивации (срабатывает маркер)."""
        mock_core, _ = api_mocks
        # Имитируем ошибку из сервисного слоя, содержащую фразу-маркер из errors.py
        mock_core.deactivate_employee.side_effect = ValueError(
            "Сотрудник уже деактивирован."
        )
        login_as(role="admin")

        response = api_client.patch(f"/api/employees/{test_employee.id}/deactivate")

        assert response.status_code == 409
        assert response.json() == {"detail": "Сотрудник уже деактивирован."}
