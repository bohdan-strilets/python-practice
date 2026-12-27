from decimal import Decimal

import pytest

from budget.collection import TransactionList
from budget.display import (
    build_categories_table,
    build_limits_table,
    build_transactions_table,
    format_amount,
    format_money,
    format_summary,
    print_transactions,
)
from budget.limits import LimitReport, LimitStatus
from budget.messages import (
    CATEGORIES_TABLE_HEADERS,
    COLLECTION_MESSAGES,
    LIMITS_TABLE_HEADERS,
    TABLE_HEADERS,
    TABLE_TITLE,
)
from budget.models import Category, Transaction, TransactionType
from budget.reports import MonthlySummary


def test_format_amount_formats_expense_with_minus():
    new_transaction = Transaction(
        type=TransactionType.EXPENSE,
        category=Category.FOOD,
        amount=Decimal("45.50"),
    )
    assert format_amount(new_transaction) == "-45.50 zł"


def test_format_amount_formats_income_with_plus_and_thousands_separator():
    new_transaction = Transaction(
        type=TransactionType.INCOME,
        category=Category.SALARY,
        amount=Decimal(5200),
    )
    assert format_amount(new_transaction) == "+5 200.00 zł"


def test_build_transactions_table_matches_row_count(sample_list: TransactionList):
    table = build_transactions_table(sample_list)
    assert table.row_count == len(sample_list)


def test_build_transactions_table_sets_title_and_headers(sample_list: TransactionList):
    table = build_transactions_table(sample_list)
    column_headers = [column.header for column in table.columns]
    assert table.title == TABLE_TITLE
    assert tuple(column_headers) == TABLE_HEADERS


def test_print_transactions_empty_list_prints_message(
    capsys: pytest.CaptureFixture[str],
):
    print_transactions(TransactionList())
    assert COLLECTION_MESSAGES["empty_list"] in capsys.readouterr().out


def test_print_transactions_escapes_rich_markup_in_description(
    capsys: pytest.CaptureFixture[str],
):
    new_transaction = Transaction(
        type=TransactionType.EXPENSE,
        category=Category.FOOD,
        amount=Decimal("12.30"),
        description="[abc] Kawa",
    )
    print_transactions(TransactionList([new_transaction]))
    assert "[abc] Kawa" in capsys.readouterr().out


def test_format_money_formats_thousands_with_space():
    assert format_money(Decimal(5200)) == "5 200.00 zł"


def test_format_money_preserves_negative_sign():
    assert format_money(Decimal("-15.5")) == "-15.50 zł"


def test_build_limits_table_row_count_and_headers():
    report = LimitReport(
        category=Category.FOOD,
        limit=Decimal("150.00"),
        spent=Decimal("165.50"),
        remaining=Decimal("-15.50"),
        percent_used=Decimal("110.3"),
        status=LimitStatus.EXCEEDED,
    )
    table = build_limits_table([report], "2026-12")
    column_headers = [column.header for column in table.columns]

    assert table.row_count == 1
    assert tuple(column_headers) == LIMITS_TABLE_HEADERS


def test_format_summary_shows_balance_and_savings_rate():
    summary = MonthlySummary(
        month="2026-12",
        income=Decimal("5200.00"),
        expense=Decimal("45.50"),
        balance=Decimal("5154.50"),
        savings_rate=Decimal("99.1"),
        by_category={},
        top=TransactionList(),
    )
    text = format_summary(summary)

    assert "5 154.50 zł" in text
    assert "99.1%" in text


def test_format_summary_without_income_shows_dash():
    summary = MonthlySummary(
        month="2026-11",
        income=Decimal("0"),
        expense=Decimal("200.00"),
        balance=Decimal("-200.00"),
        savings_rate=None,
        by_category={},
        top=TransactionList(),
    )
    assert "Заощаджено: —" in format_summary(summary)


def test_build_categories_table_row_count_and_headers():
    table = build_categories_table(
        {Category.FOOD: Decimal("45.50"), Category.CAR: Decimal("200")}
    )
    column_headers = [column.header for column in table.columns]

    assert table.row_count == 2
    assert tuple(column_headers) == CATEGORIES_TABLE_HEADERS


def test_build_transactions_table_uses_custom_title(sample_list: TransactionList):
    table = build_transactions_table(sample_list, "Тест")
    assert table.title == "Тест"
