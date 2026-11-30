"""ORM-модели отчёта и его связи с сотрудниками."""

import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, Index, String, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base

if TYPE_CHECKING:
    from src.orm.employee import EmployeeOrm


class ReportEmployeeOrm(Base):
    """Связь отчёта с сотрудником (отчёт по группе сотрудников)."""

    __tablename__ = "report_employees"
    __table_args__ = (Index("report_employees_employee_idx", "employee_id"),)

    report_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("reports.id", ondelete="CASCADE"), primary_key=True
    )
    employee_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT"), primary_key=True
    )


class ReportOrm(Base):
    """Отчёт за период."""

    __tablename__ = "reports"
    __table_args__ = (
        CheckConstraint(
            "file_format IN ('pdf', 'xlsx')",
            name="reports_format_check",
        ),
        CheckConstraint(
            "date_from <= date_to",
            name="reports_period_check",
        ),
        CheckConstraint(
            "report_type IN ('daily', 'summary')",
            name="reports_type_check",
        ),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    report_type: Mapped[str] = mapped_column(String(20))
    date_from: Mapped[date]
    date_to: Mapped[date]
    file_format: Mapped[str | None] = mapped_column(String(10))
    file_path: Mapped[str | None] = mapped_column(String(255))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    created_by: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="RESTRICT")
    )

    employees: Mapped[list["EmployeeOrm"]] = relationship(
        secondary="report_employees", back_populates="reports"
    )
