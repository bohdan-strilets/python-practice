from datetime import date
from decimal import Decimal

import pytest

from budget.collection import TransactionList, parse_month
from budget.models import (
    Category,
    InvalidMonthError,
    Transaction,
    TransactionType,
)


def test_add_non_transaction_raises_type_error(sample_list: TransactionList):
    with pytest.raises(TypeError):
        sample_list.add("Transaction")  # pyright: ignore[reportArgumentType]


def test_add_transaction_increases_length(sample_list: TransactionList):
    initial_len = len(sample_list)
    new_transaction = Transaction(
        amount=Decimal(100),
        type=TransactionType.EXPENSE,
        category=Category.HOME,
        date=date(2026, 12, 25),
        description="New year",
    )

    sample_list.add(new_transaction)

    assert len(sample_list) == initial_len + 1
    assert sample_list[-1] == new_transaction


def test_filter_by_type_returns_matching_transactions(sample_list: TransactionList):
    filtered = sample_list.filter(type=TransactionType.EXPENSE)
    assert len(filtered) == 2
    assert all(t.type == TransactionType.EXPENSE for t in filtered)


def test_filter_by_month_returns_matching_transactions(sample_list: TransactionList):
    filtered = sample_list.filter(month="2026-12")
    assert len(filtered) == 2


def test_filter_by_type_and_month_returns_expected_item(sample_list: TransactionList):
    filtered = sample_list.filter(type=TransactionType.EXPENSE, month="2026-12")
    assert len(filtered) == 1
    assert filtered[0].description == "Biedronka"


def test_filter_without_args_returns_all_transactions(sample_list: TransactionList):
    filtered = sample_list.filter()
    assert len(filtered) == 3


def test_filter_does_not_mutate_original_list(sample_list: TransactionList):
    sample_list.filter(month="2026-12")
    assert len(sample_list) == 3


def test_parse_month_valid_returns_year_and_month():
    assert parse_month("2026-12") == (2026, 12)


@pytest.mark.parametrize(
    "bad_month", ["2026-13", "2026-00", "2026-1", "26-12", "abc", ""]
)
def test_parse_month_invalid_raises_error(bad_month):
    with pytest.raises(InvalidMonthError):
        parse_month(bad_month)


def test_totals_and_balance_calculated_correctly(sample_list: TransactionList):
    total_income = sample_list.total_income()
    total_expense = sample_list.total_expense()
    balance = sample_list.balance
    assert total_income == Decimal(5200)
    assert total_expense == Decimal("245.5")
    assert balance == Decimal("4954.50")


def test_empty_list_totals_are_zero():
    empty = TransactionList([])
    total_income = empty.total_income()
    total_expense = empty.total_expense()
    assert total_income == Decimal(0)
    assert total_expense == Decimal(0)


def test_empty_list_str_returns_no_transactions_message():
    empty = TransactionList([])
    assert str(empty) == "Транзакцій немає"


def test_sorted_by_date_ascending_puts_orlen_first(sample_list: TransactionList):
    sorted_list = sample_list.sorted_by_date()
    assert sorted_list[0].description == "Orlen"


def test_sorted_by_date_descending_puts_salary_first(sample_list: TransactionList):
    sorted_list = sample_list.sorted_by_date(reverse=True)
    assert sorted_list[0].amount == Decimal(5200)


def test_sorted_by_date_does_not_mutate_original_order(sample_list: TransactionList):
    copy = list(sample_list)
    sample_list.sorted_by_date(reverse=True)
    assert sample_list == copy


def test_str_returns_three_lines(sample_list: TransactionList):
    rows = str(sample_list)
    assert len(rows.splitlines()) == 3
