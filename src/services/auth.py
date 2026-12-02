import uuid
from collections.abc import Callable

from sqlalchemy.orm import Session, sessionmaker

from src.database import SessionLocal
from src.models import Role, User
from src.repositories import (
    EmployeeRepository,
    SqlEmployeeRepository,
    SqlUserRepository,
    UserRepository,
)
from src.security import hash_password, verify_password


class AuthManager:
    """Управление учётными записями пользователей системы."""

    def __init__(
        self,
        session_factory: sessionmaker[Session] = SessionLocal,
        user_repo: Callable[[Session], UserRepository] = SqlUserRepository,
        employee_repo: Callable[[Session], EmployeeRepository] = SqlEmployeeRepository,
    ) -> None:
        self.session_factory = session_factory
        self.user_repo = user_repo
        self.employee_repo = employee_repo

    def add_user(
        self, username: str, password: str, employee_id: uuid.UUID, role: Role
    ) -> User:
        """Создаёт нового пользователя после проверки данных.

        Raises:
            ValueError: если данные не прошли валидацию.
        """
        with self.session_factory.begin() as session:
            users = self.user_repo(session)
            employees = self.employee_repo(session)
            errors = self._collect_errors(
                username, password, employee_id, users, employees
            )
            if errors:
                raise ValueError("; ".join(errors))
            user = User(
                username=username,
                password_hash=hash_password(password),
                employee_id=employee_id,
                role=role,
            )
            return users.add(user)

    @staticmethod
    def _collect_errors(
        username: str,
        password: str,
        employee_id: uuid.UUID,
        users: UserRepository,
        employees: EmployeeRepository,
    ) -> list[str]:
        """Проверяет данные нового пользователя и их уникальность в БД."""
        errors = User.validate_username(username)

        if users.get_by_username(username) is not None:
            errors.append("Пользователь с таким именем уже существует")

        errors += User.validate_password(password)

        if employees.get(employee_id) is None:
            errors.append("Сотрудник с таким ID не найден")
        elif users.get_by_employee_id(employee_id) is not None:
            errors.append(
                "У этого сотрудника уже есть учётная запись "
                "(один сотрудник — один пользователь)"
            )

        return errors

    def list_users(self) -> list[User]:
        """Возвращает список всех зарегистрированных пользователей."""
        with self.session_factory() as session:
            return self.user_repo(session).list_all()

    def login(self, username: str, password: str) -> User:
        """Проверяет учётные данные и возвращает пользователя при успехе.

        Raises:
            ValueError: если логин/пароль неверны или сотрудник деактивирован.
        """
        with self.session_factory() as session:
            user = self.user_repo(session).get_by_username(username)

            if user is None or not verify_password(password, user.password_hash):
                raise ValueError("Неверное имя пользователя или пароль")

            employee = self.employee_repo(session).get(user.employee_id)
            if employee is not None and not employee.active:
                raise ValueError("Учетная запись деактивирована.")

            return user
