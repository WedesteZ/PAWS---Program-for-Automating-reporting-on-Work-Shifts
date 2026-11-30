import pytest

from src.repositories import (
    EmployeeRepository,
    ShiftRepository,
    SqlEmployeeRepository,
    SqlShiftRepository,
    SqlUserRepository,
    UserRepository,
)


@pytest.mark.parametrize(
    "contract", [EmployeeRepository, UserRepository, ShiftRepository]
)
def test_contract_is_abstract(contract):
    """Абстрактный контракт нельзя создать напрямую"""
    with pytest.raises(TypeError):
        contract()


@pytest.mark.parametrize(
    ("implementation", "contract"),
    [
        (SqlEmployeeRepository, EmployeeRepository),
        (SqlUserRepository, UserRepository),
        (SqlShiftRepository, ShiftRepository),
    ],
)
def test_sql_repository_implements_contract(implementation, contract):
    """Реализация на SQLAlchemy наследует контракт и не оставляет абстрактных методов"""
    assert issubclass(implementation, contract)
    assert not implementation.__abstractmethods__
