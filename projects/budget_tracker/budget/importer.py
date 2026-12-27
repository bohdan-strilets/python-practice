import re
from datetime import date
from decimal import Decimal
from pathlib import Path

from budget.collection import TransactionList
from budget.config import FILE_ENCODING, STATEMENT_DATE_FORMAT
from budget.messages import IMPORT_MESSAGES
from budget.models import (
    BudgetError,
    Category,
    ImportLineError,
    StatementNotFoundError,
    Transaction,
    TransactionType,
    parse_amount,
)

LINE_PATTERN = re.compile(
    r"(?P<date>\d{4}-\d{2}-\d{2});"
    r"(?P<amount>-?\d+(?:[ \u00a0]\d{3})*,\d{2});"
    r"(?P<description>.+)"
)

SALARY_KEYWORD = "wynagrodzenie"
CATEGORY_KEYWORDS = {
    Category.FOOD: ["biedronka", "lidl", "zabka", "żabka", "auchan", "carrefour"],
    Category.CAR: ["orlen", "shell", "bp", "circle k"],
    Category.HOME: ["czynsz", "pge", "ikea"],
    Category.TRANSPORT: ["ztm", "uber", "bolt", "pkp"],
    Category.ENTERTAINMENT: ["netflix", "spotify", "cinema", "kino"],
    Category.HEALTH: ["apteka", "luxmed", "medicover"],
}


def parse_amount_text(text: str) -> tuple[Decimal, TransactionType]:
    amount_type = (
        TransactionType.EXPENSE if text.startswith("-") else TransactionType.INCOME
    )
    formatted = (
        text.strip()
        .replace("-", "")
        .replace(" ", "")
        .replace("\u00a0", "")
        .replace(",", ".")
    )
    return (parse_amount(formatted), amount_type)


def guess_category(description: str, transaction_type: TransactionType) -> Category:
    if transaction_type == TransactionType.INCOME:
        if re.search(SALARY_KEYWORD, description, flags=re.IGNORECASE):
            return Category.SALARY
    else:
        for category, keywords in CATEGORY_KEYWORDS.items():
            for key in keywords:
                if re.search(rf"\b{re.escape(key)}", description, flags=re.IGNORECASE):
                    return category

    return Category.OTHER


def parse_line(line: str) -> Transaction:
    match = LINE_PATTERN.fullmatch(line)
    if not match:
        raise ImportLineError(IMPORT_MESSAGES["bad_line"].format(value=line))

    try:
        parsed_date = date.strptime(match.group("date"), STATEMENT_DATE_FORMAT)
    except ValueError:
        raise ImportLineError(IMPORT_MESSAGES["bad_line"].format(value=line)) from None

    description = match.group("description")
    amount, transaction_type = parse_amount_text(match.group("amount"))
    category = guess_category(description, transaction_type)

    return Transaction(
        amount=amount,
        category=category,
        date=parsed_date,
        description=description,
        type=transaction_type,
    )


def import_statement(path: Path) -> tuple[TransactionList, list[str]]:
    transaction_list = TransactionList()
    error_list: list[str] = []

    try:
        with open(path, encoding=FILE_ENCODING) as file:
            for index, row in enumerate(file, start=1):
                cleaned_row = row.strip()
                if cleaned_row == "" or cleaned_row.startswith("#"):
                    continue
                try:
                    transaction_list.add(parse_line(cleaned_row))
                except BudgetError as e:
                    error_list.append(
                        IMPORT_MESSAGES["line_error"].format(number=index, error=e)
                    )
    except FileNotFoundError:
        raise StatementNotFoundError(
            IMPORT_MESSAGES["file_not_found"].format(value=path)
        ) from None

    return (transaction_list, error_list)
