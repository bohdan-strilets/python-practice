from dataclasses import FrozenInstanceError
from decimal import Decimal

import pytest

from budget.collection import TransactionList
from budget.models import Category, InvalidMonthError
from budget.reports import (
    expense_counts,
    expenses_by_category,
    monthly_summary,
    top_expenses,
)


def test_expenses_by_category_returns_totals(report_list: TransactionList):
    by_category = expenses_by_category(report_list)
    assert by_category == {
        Category.HOME: Decimal("800.00"),
        Category.CAR: Decimal("200.00"),
        Category.FOOD: Decimal("165.50"),
    }


def test_expenses_by_category_preserves_key_order(report_list: TransactionList):
    by_category = expenses_by_category(report_list)
    keys = list(by_category)
    assert keys == [Category.HOME, Category.CAR, Category.FOOD]


def test_expenses_by_category_excludes_income_category(report_list: TransactionList):
    by_category = expenses_by_category(report_list)
    assert Category.SALARY not in by_category


def test_expense_counts_ordered_by_frequency(report_list: TransactionList):
    counts = expense_counts(report_list)
    assert counts == [(Category.FOOD, 2), (Category.CAR, 1), (Category.HOME, 1)]


def test_top_expenses_returns_largest_descriptions(report_list: TransactionList):
    top = top_expenses(report_list, 2)
    assert top[0].description == "Czynsz"
    assert top[1].description == "Orlen"


def test_top_expenses_clamps_to_available_count(report_list: TransactionList):
    top = top_expenses(report_list, 9)
    assert len(top) == 4


@pytest.mark.parametrize("bad_n", [0, -1])
def test_top_expenses_non_positive_n_raises_value_error(
    report_list: TransactionList, bad_n: int
):
    with pytest.raises(ValueError):
        top_expenses(report_list, bad_n)


def test_monthly_summary_december_totals_and_balance(report_list: TransactionList):
    summary = monthly_summary(report_list, "2026-12")
    assert summary.income == Decimal(5200)
    assert summary.expense == Decimal("965.5")
    assert summary.balance == Decimal("4234.5")


def test_monthly_summary_december_savings_rate(report_list: TransactionList):
    summary = monthly_summary(report_list, "2026-12")
    assert summary.savings_rate == Decimal("81.4")


def test_monthly_summary_december_excludes_november_category(
    report_list: TransactionList,
):
    summary = monthly_summary(report_list, "2026-12")
    assert Category.CAR not in summary.by_category


def test_monthly_summary_zero_income_has_none_savings_rate(
    report_list: TransactionList,
):
    summary = monthly_summary(report_list, "2026-11")
    assert summary.income == 0
    assert summary.savings_rate is None


def test_monthly_summary_invalid_month_raises_error(report_list: TransactionList):
    with pytest.raises(InvalidMonthError):
        monthly_summary(report_list, "non-month")


def test_monthly_summary_is_frozen_dataclass(report_list: TransactionList):
    summary = monthly_summary(report_list, "2026-12")
    with pytest.raises(FrozenInstanceError):
        summary.income = Decimal(1000)  # pyright: ignore[reportAttributeAccessIssue]


def test_monthly_summary_empty_list_returns_zero_defaults():
    summary = monthly_summary(TransactionList([]), "2026-12")
    assert summary.income == Decimal(0)
    assert summary.expense == Decimal(0)
    assert summary.balance == Decimal(0)
    assert summary.by_category == {}
    assert summary.top == []
    assert summary.savings_rate is None
