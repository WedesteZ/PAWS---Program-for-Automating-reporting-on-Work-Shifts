"""ORM-модели смены и выполненных работ."""

import uuid
from datetime import date, datetime
from typing import TYPE_CHECKING

from sqlalchemy import (
    CheckConstraint,
    DateTime,
    ForeignKey,
    Index,
    String,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.database import Base

if TYPE_CHECKING:
    from src.orm.employee import EmployeeOrm


class CompletedWorkOrm(Base):
    """Выполненная работа в рамках смены."""

    __tablename__ = "completed_works"
    __table_args__ = (
        CheckConstraint("description <> ''", name="completed_works_description_check"),
        Index("completed_works_shift_idx", "shift_id"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    shift_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("shifts.id", ondelete="CASCADE")
    )
    description: Mapped[str] = mapped_column(String(500))
    work_date: Mapped[date | None]
    details: Mapped[str | None] = mapped_column(String(500))

    shift: Mapped["ShiftOrm"] = relationship(back_populates="works")


class ShiftOrm(Base):
    """Смена сотрудника."""

    __tablename__ = "shifts"
    __table_args__ = (
        CheckConstraint("end_at > start_at", name="shifts_time_check"),
        CheckConstraint(
            "status IN ('draft', 'confirmed', 'closed')",
            name="shifts_status_check",
        ),
        Index("shifts_employee_start_idx", "employee_id", "start_at"),
    )

    id: Mapped[uuid.UUID] = mapped_column(
        primary_key=True,
        default=uuid.uuid4,
        server_default=func.gen_random_uuid(),
    )
    employee_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("employees.id", ondelete="RESTRICT")
    )
    start_at: Mapped[datetime]
    end_at: Mapped[datetime]
    status: Mapped[str] = mapped_column(String(20), server_default="draft")
    note: Mapped[str | None] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now()
    )
    updated_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    employee: Mapped["EmployeeOrm"] = relationship(back_populates="shifts")
    works: Mapped[list["CompletedWorkOrm"]] = relationship(
        back_populates="shift",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
