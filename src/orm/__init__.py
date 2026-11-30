"""ORM-модели PAWS, по одному модулю на сущность.

Импорт всех модулей нужен, чтобы таблицы попали в метаданные Alembic.
"""

from src.orm.employee import EmployeeOrm
from src.orm.report import ReportEmployeeOrm, ReportOrm
from src.orm.setting import SettingOrm
from src.orm.shift import CompletedWorkOrm, ShiftOrm
from src.orm.user import UserOrm

__all__ = [
    "CompletedWorkOrm",
    "EmployeeOrm",
    "ReportEmployeeOrm",
    "ReportOrm",
    "SettingOrm",
    "ShiftOrm",
    "UserOrm",
]
