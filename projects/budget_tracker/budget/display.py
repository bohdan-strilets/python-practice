from decimal import Decimal

from rich.console import Console
from rich.table import Table
from rich.text import Text

from budget.collection import TransactionList
from budget.config import (
    CLI_DATE_FORMAT,
)
from budget.limits import LimitReport, LimitStatus
from budget.messages import (
    CATEGORIES_TABLE_HEADERS,
    CATEGORIES_TABLE_TITLE,
    COLLECTION_MESSAGES,
    LIMITS_MESSAGES,
    LIMITS_TABLE_HEADERS,
    LIMITS_TABLE_TITLE,
    REPORTS_MESSAGES,
    TABLE_HEADERS,
    TABLE_TITLE,
    TOP_TABLE_TITLE,
)
from budget.models import Category, Transaction, TransactionType, format_sign
from budget.reports import MonthlySummary

# =============== Root


console = Console()

STATUS_STYLES: dict[LimitStatus, str] = {
    LimitStatus.OK: "green",
    LimitStatus.WARNING: "yellow",
    LimitStatus.EXCEEDED: "red",
}

# =============== Formatting


def format_money(amount: Decimal) -> str:
    formatted = f"{amount:,.2f}".replace(",", " ")
    return f"{formatted} zł"


def format_amount(transaction: Transaction) -> str:
    sign = format_sign(transaction.type)
    return f"{sign}{format_money(transaction.amount)}"


# =============== Table


def build_transactions_table(
    transactions: TransactionList,
    title: str = TABLE_TITLE,
) -> Table:
    table = Table(title=title)

    table.add_column(TABLE_HEADERS[0])
    table.add_column(TABLE_HEADERS[1], justify="right")
    table.add_column(TABLE_HEADERS[2])
    table.add_column(TABLE_HEADERS[3])

    for t in transactions:
        is_income = t.type == TransactionType.INCOME
        table.add_row(
            t.date.strftime(CLI_DATE_FORMAT),
            Text(format_amount(t), style="green" if is_income else "red"),
            t.category.value,
            Text(t.description),
        )

    return table


def print_transactions(transactions: TransactionList) -> None:
    if not transactions:
        print(COLLECTION_MESSAGES["empty_list"])
        return

    console.print(build_transactions_table(transactions))


def build_limits_table(reports: list[LimitReport], month: str) -> Table:
    table = Table(title=LIMITS_TABLE_TITLE.format(value=month))

    table.add_column(LIMITS_TABLE_HEADERS[0])
    table.add_column(LIMITS_TABLE_HEADERS[1], justify="right")
    table.add_column(LIMITS_TABLE_HEADERS[2], justify="right")
    table.add_column(LIMITS_TABLE_HEADERS[3], justify="right")
    table.add_column(LIMITS_TABLE_HEADERS[4], justify="right")

    for r in reports:
        percent_style = STATUS_STYLES[r.status]
        table.add_row(
            r.category.value,
            format_money(r.limit),
            format_money(r.spent),
            format_money(r.remaining),
            Text(f"{r.percent_used}%", style=percent_style),
        )

    return table


def print_limits(reports: list[LimitReport], month: str) -> None:
    if not reports:
        print(LIMITS_MESSAGES["empty_limits"])
        return

    console.print(build_limits_table(reports, month))


def format_summary(summary: MonthlySummary) -> str:
    savings = f"{summary.savings_rate}%" if summary.savings_rate is not None else "—"
    return REPORTS_MESSAGES["summary"].format(
        month=summary.month,
        income=format_money(summary.income),
        expense=format_money(summary.expense),
        balance=format_money(summary.balance),
        savings=savings,
    )


def build_categories_table(by_category: dict[Category, Decimal]) -> Table:
    table = Table(title=CATEGORIES_TABLE_TITLE)

    table.add_column(CATEGORIES_TABLE_HEADERS[0])
    table.add_column(CATEGORIES_TABLE_HEADERS[1], justify="right")

    for category, spent in by_category.items():
        table.add_row(category.value, format_money(spent))

    return table


def print_report(summary: MonthlySummary) -> None:
    if summary.income == 0 and summary.expense == 0:
        print(REPORTS_MESSAGES["empty_report"].format(value=summary.month))
        return

    print(format_summary(summary))

    if summary.by_category:
        console.print(build_categories_table(summary.by_category))
        console.print(build_transactions_table(summary.top, TOP_TABLE_TITLE))
