"""ORM-модель учётной записи пользователя."""

import uuid
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, ForeignKey, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base

if TYPE_CHECKING:
    from src.orm.employee import EmployeeOrm


class UserOrm(Base):
    """Учётная запись пользователя."""

    __tablename__ = "users"
    __table_args__ = (
        CheckConstraint(
            "user_role IN ('admin', 'manager', 'employee')",
            name="users_role_check",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    login: Mapped[str] = mapped_column(String(30), unique=True)
    password_hash: Mapped[str] = mapped_column(String(128))
    user_role: Mapped[str] = mapped_column(String(20))
    employee_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT"),
        unique=True,
    )

    employee: Mapped["EmployeeOrm"] = relationship(back_populates="user")
