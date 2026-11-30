"""ORM-модель сотрудника."""

import uuid
from datetime import date
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, String, func, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base

if TYPE_CHECKING:
    from src.orm.report import ReportOrm
    from src.orm.shift import ShiftOrm
    from src.orm.user import UserOrm


class EmployeeOrm(Base):
    """Сотрудник."""

    __tablename__ = "employees"
    __table_args__ = (CheckConstraint("full_name <> ''", name="employees_name_check"),)

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    full_name: Mapped[str] = mapped_column(String(150))
    position: Mapped[str] = mapped_column(String(50))
    department: Mapped[str | None] = mapped_column(String(100))
    hire_date: Mapped[date] = mapped_column(server_default=func.current_date())
    phone: Mapped[str | None] = mapped_column(String(20))
    email: Mapped[str | None] = mapped_column(String(100))
    is_active: Mapped[bool] = mapped_column(server_default=text("true"))

    shifts: Mapped[list["ShiftOrm"]] = relationship(back_populates="employee")
    reports: Mapped[list["ReportOrm"]] = relationship(
        secondary="report_employees", back_populates="employees"
    )
    user: Mapped["UserOrm | None"] = relationship(
        back_populates="employee", uselist=False
    )
