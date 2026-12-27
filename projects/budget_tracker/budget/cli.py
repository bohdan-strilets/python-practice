import functools
from collections.abc import Callable
from datetime import date, datetime
from pathlib import Path
from typing import Annotated

import typer

from budget.backup import create_backup
from budget.collection import TransactionList
from budget.config import (
    BACKUPS_DIR,
    CLI_DATE_FORMAT,
    CLI_MONTH_FORMAT,
    DATA_DIR,
    EXPORTS_DIR,
    LIMITS_PATH,
    TRANSACTIONS_PATH,
)
from budget.display import (
    format_money,
    print_limits,
    print_report,
    print_transactions,
)
from budget.exporters import export_transactions
from budget.importer import import_statement
from budget.limits import check_limits
from budget.messages import CLI_MESSAGES
from budget.models import (
    BudgetError,
    Category,
    Transaction,
    TransactionType,
    parse_amount,
)
from budget.reports import monthly_summary
from budget.storage import (
    load_limits,
    load_transactions,
    save_limits,
    save_transactions,
)

# =============== Root


app = typer.Typer()
limit_app = typer.Typer()
app.add_typer(limit_app, name="limit")


# =============== Decorators


def handle_errors(func: Callable) -> Callable:
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except BudgetError as error:
            typer.secho(str(error), fg=typer.colors.RED, err=True)
            raise typer.Exit(code=1)

    return wrapper


# =============== Helpers


def _resolve_month(month: str | None) -> str:
    return month if month else date.today().strftime(CLI_MONTH_FORMAT)


MonthOption = Annotated[str | None, typer.Option("--month", "-m")]


# =============== Commands


@app.command("list")
@handle_errors
def list_transactions(
    month: MonthOption = None,
    transaction_type: Annotated[
        TransactionType | None,
        typer.Option("--type", "-t"),
    ] = None,
    category: Annotated[Category | None, typer.Option("--category", "-c")] = None,
) -> None:
    transactions = (
        load_transactions(TRANSACTIONS_PATH)
        .filter(
            type=transaction_type,
            category=category,
            month=month,
        )
        .sorted_by_date(reverse=True)
    )
    print_transactions(transactions)


@app.command("add")
@handle_errors
def add(
    transaction_type: TransactionType,
    amount: str,
    category: Category,
    description: Annotated[str, typer.Argument()] = "",
    transaction_date: Annotated[
        datetime | None, typer.Option("--date", "-d", formats=[CLI_DATE_FORMAT])
    ] = None,
) -> None:
    new_transaction = Transaction(
        amount=parse_amount(amount),
        type=transaction_type,
        category=category,
        date=transaction_date.date() if transaction_date else date.today(),
        description=description,
    )
    loaded_transactions = load_transactions(TRANSACTIONS_PATH)
    loaded_transactions.add(new_transaction)
    save_transactions(loaded_transactions, TRANSACTIONS_PATH)
    print(CLI_MESSAGES["added"].format(value=new_transaction))


@limit_app.command("set")
@handle_errors
def set_limit(category: Category, amount: str) -> None:
    limits = load_limits(LIMITS_PATH)
    limits.set_limit(category, amount)
    save_limits(limits, LIMITS_PATH)
    print(
        CLI_MESSAGES["limit_set"].format(
            category=category.value,
            amount=format_money(limits[category]),
        )
    )


@limit_app.command("remove")
@handle_errors
def remove_limit(category: Category) -> None:
    limits = load_limits(LIMITS_PATH)
    limits.remove_limit(category)
    save_limits(limits, LIMITS_PATH)
    print(CLI_MESSAGES["limit_removed"].format(value=category.value))


@limit_app.command("show")
@handle_errors
def show_limits(month: MonthOption = None) -> None:
    limits = load_limits(LIMITS_PATH)
    transactions = load_transactions(TRANSACTIONS_PATH)
    selected_month = _resolve_month(month)

    reports = check_limits(transactions, limits, selected_month)
    print_limits(reports, selected_month)


@app.command("report")
@handle_errors
def report(month: MonthOption = None) -> None:
    selected_month = _resolve_month(month)
    transactions = load_transactions(TRANSACTIONS_PATH)
    summary = monthly_summary(transactions, selected_month)
    print_report(summary)


@app.command("import")
@handle_errors
def import_transactions(path: Path) -> None:
    transactions, errors = import_statement(path)
    saved_transactions = load_transactions(TRANSACTIONS_PATH)

    unique_transactions = [t for t in transactions if t not in saved_transactions]

    save_transactions(
        TransactionList([*saved_transactions, *unique_transactions]),
        TRANSACTIONS_PATH,
    )

    for e in errors:
        typer.secho(str(e), fg=typer.colors.YELLOW, err=True)

    print(
        CLI_MESSAGES["imported"].format(
            count=len(unique_transactions),
            skipped=len(transactions) - len(unique_transactions),
        )
    )


@app.command("export")
@handle_errors
def export(
    format_name: str,
    month: MonthOption = None,
    output: Annotated[Path, typer.Option("--output", "-o")] = EXPORTS_DIR,
) -> None:
    transactions = load_transactions(TRANSACTIONS_PATH).filter(month=month)
    path = export_transactions(transactions, format_name, output)
    print(CLI_MESSAGES["exported"].format(value=path))


@app.command("backup")
@handle_errors
def backup() -> None:
    path = create_backup(DATA_DIR, BACKUPS_DIR)
    print(CLI_MESSAGES["backed_up"].format(value=path))
