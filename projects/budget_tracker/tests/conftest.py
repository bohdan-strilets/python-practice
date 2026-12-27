from datetime import date
from decimal import Decimal

import pytest

from budget.collection import TransactionList
from budget.limits import Limits
from budget.models import (
    Category,
    Transaction,
    TransactionType,
)


@pytest.fixture
def sample_list() -> TransactionList:
    return TransactionList(
        [
            Transaction(
                amount=Decimal("45.50"),
                type=TransactionType.EXPENSE,
                category=Category.FOOD,
                date=date(2026, 12, 5),
                description="Biedronka",
            ),
            Transaction(
                amount=Decimal(5200),
                type=TransactionType.INCOME,
                category=Category.SALARY,
                date=date(2026, 12, 10),
            ),
            Transaction(
                amount=Decimal(200),
                type=TransactionType.EXPENSE,
                category=Category.CAR,
                date=date(2026, 11, 28),
                description="Orlen",
            ),
        ],
    )


@pytest.fixture
def report_list(sample_list: TransactionList) -> TransactionList:
    extra = [
        Transaction(
            amount=Decimal(120),
            type=TransactionType.EXPENSE,
            category=Category.FOOD,
            date=date(2026, 12, 15),
            description="Lidl",
        ),
        Transaction(
            amount=Decimal(800),
            type=TransactionType.EXPENSE,
            category=Category.HOME,
            date=date(2026, 12, 1),
            description="Czynsz",
        ),
    ]
    return TransactionList([*sample_list, *extra])


@pytest.fixture
def limits() -> Limits:
    limit = Limits()
    limit.set_limit(Category.FOOD, 150)
    limit.set_limit(Category.HOME, 1000)
    limit.set_limit(Category.HEALTH, 200)
    return limit
