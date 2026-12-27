# pyright: reportArgumentType=false

from datetime import date
from decimal import Decimal

import pytest

from budget.models import (
    Category,
    InvalidAmountError,
    InvalidCategoryError,
    Transaction,
    TransactionType,
)


def test_amount_is_rounded():
    t = Transaction("10.005", TransactionType.EXPENSE, Category.FOOD)
    assert t.amount == Decimal("10.01")


def test_float_amount_raises():
    with pytest.raises(InvalidAmountError):
        Transaction(45.5, TransactionType.EXPENSE, Category.FOOD)


def test_str_amount_converted_to_decimal():
    t = Transaction("45.5", TransactionType.EXPENSE, Category.FOOD)
    assert t.amount == Decimal("45.50")


def test_description_is_stripped():
    t = Transaction(
        "45.5", TransactionType.EXPENSE, Category.FOOD, description="  Biedronka "
    )
    assert t.description == "Biedronka"


def test_non_numeric_amount_raises():
    with pytest.raises(InvalidAmountError):
        Transaction("abc", TransactionType.EXPENSE, Category.FOOD)


@pytest.mark.parametrize("bad_amount", ["0", "-10"])
def test_non_positive_amount_raises(bad_amount):
    with pytest.raises(InvalidAmountError):
        Transaction(bad_amount, TransactionType.EXPENSE, Category.FOOD)


@pytest.mark.parametrize("bad_amount", ["NaN", "Infinity"])
def test_non_finite_amount_raises(bad_amount):
    with pytest.raises(InvalidAmountError):
        Transaction(bad_amount, TransactionType.EXPENSE, Category.FOOD)


def test_income_category_for_expense_raises():
    with pytest.raises(InvalidCategoryError):
        Transaction("45.5", TransactionType.EXPENSE, Category.SALARY)


def test_valid_income_transaction_created():
    t = Transaction("45.5", TransactionType.INCOME, Category.SALARY)
    assert t.category == Category.SALARY


def test_default_date_is_today():
    t = Transaction("45.5", TransactionType.INCOME, Category.SALARY)
    assert t.date == date.today()


def test_expense_str_format():
    t = Transaction(
        "45.5",
        TransactionType.EXPENSE,
        Category.FOOD,
        date=date(2026, 12, 20),
        description="Biedronka",
    )
    assert str(t) == "2026-12-20 | -45.50 zł | food | Biedronka"


def test_income_str_format():
    t = Transaction(
        "5200",
        TransactionType.INCOME,
        Category.SALARY,
        date=date(2026, 12, 20),
        description="Grudzień",
    )
    assert str(t) == "2026-12-20 | +5200.00 zł | salary | Grudzień"


def test_str_without_description():
    t = Transaction(
        "5200",
        TransactionType.INCOME,
        Category.SALARY,
        date=date(2026, 12, 20),
    )
    assert str(t) == "2026-12-20 | +5200.00 zł | salary"


@pytest.mark.parametrize("bad_amount", ["0.001", "1e30"])
def test_amount_invalid_after_rounding_raises(bad_amount):
    with pytest.raises(InvalidAmountError):
        Transaction(bad_amount, TransactionType.EXPENSE, Category.FOOD)
