from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from budget.config import FILE_ENCODING
from budget.importer import (
    guess_category,
    import_statement,
    parse_amount_text,
    parse_line,
)
from budget.models import (
    Category,
    ImportLineError,
    StatementNotFoundError,
    TransactionType,
)

# =============== Samples


@pytest.fixture
def statement_file(tmp_path: Path) -> Path:
    file_path = tmp_path / "statement.txt"
    file_path.write_text(
        """# Wyciąg bankowy, grudzień 2026
        2026-12-01;-800,00;CZYNSZ GRUDZIEN
        2026-12-05;-45,50;BIEDRONKA WARSZAWA
        2026-12-10;5 200,00;WYNAGRODZENIE GRUDZIEN
        
        2026-12-12;-120,00;LIDL PRUSZKOW
        2026-12-14;-210,40;ORLEN STACJA 123
        2026-12-15;abc;ZEPSUTY WIERSZ
        2026-12-18;-39,99;NETFLIX.COM""",
        encoding=FILE_ENCODING,
    )
    return file_path


# =============== Tests


@pytest.mark.parametrize(
    "text, expected_amount, expected_type",
    [
        ("-45,50", Decimal("45.50"), TransactionType.EXPENSE),
        ("5 200,00", Decimal("5200.00"), TransactionType.INCOME),
        ("-1 234 567,89", Decimal("1234567.89"), TransactionType.EXPENSE),
    ],
)
def test_parse_amount_text_parses_sign_and_thousands(
    text, expected_amount, expected_type
):
    parsed = parse_amount_text(text)
    assert parsed == (expected_amount, expected_type)


@pytest.mark.parametrize(
    "description, transaction_type, expected_category",
    [
        ("LIDL PRUSZKOW", TransactionType.EXPENSE, Category.FOOD),
        ("ORLEN STACJA 123", TransactionType.EXPENSE, Category.CAR),
        ("Netflix.com", TransactionType.EXPENSE, Category.ENTERTAINMENT),
        ("SKLEP XYZ", TransactionType.EXPENSE, Category.OTHER),
        ("WYNAGRODZENIE GRUDZIEN", TransactionType.INCOME, Category.SALARY),
        ("ZWROT LIDL", TransactionType.INCOME, Category.OTHER),
    ],
)
def test_guess_category_matches_keywords_and_type(
    description, transaction_type, expected_category
):
    category = guess_category(description, transaction_type)
    assert category == expected_category


def test_parse_line_creates_transaction():
    transaction = parse_line("2026-12-05;-45,50;BIEDRONKA WARSZAWA")
    assert transaction.date == date(2026, 12, 5)
    assert transaction.amount == Decimal("45.50")
    assert transaction.type == TransactionType.EXPENSE
    assert transaction.category == Category.FOOD
    assert transaction.description == "BIEDRONKA WARSZAWA"


@pytest.mark.parametrize(
    "bad_line",
    [
        "abc",
        "2026-12-15;abc;X",
        "2026-12-15;-45.50;X",
        "2026-12-15;-45,50;",
    ],
)
def test_parse_line_invalid_format_raises_import_error(bad_line):
    with pytest.raises(ImportLineError):
        parse_line(bad_line)


def test_import_statement_returns_valid_transactions_count(statement_file: Path):
    transactions, _ = import_statement(statement_file)
    assert len(transactions) == 6


def test_import_statement_guesses_expected_categories(statement_file: Path):
    transactions, _ = import_statement(statement_file)
    categories = [t.category for t in transactions]
    assert categories == [
        Category.HOME,
        Category.FOOD,
        Category.SALARY,
        Category.FOOD,
        Category.CAR,
        Category.ENTERTAINMENT,
    ]


def test_import_statement_collects_invalid_line_errors(statement_file: Path):
    _, errors = import_statement(statement_file)
    assert len(errors) == 1
    assert errors[0].startswith("Рядок 8:")


def test_import_statement_missing_file_raises_not_found(tmp_path: Path):
    path = tmp_path / "missing.txt"
    with pytest.raises(StatementNotFoundError):
        import_statement(path)


def test_import_statement_empty_or_comments_only_returns_empty(tmp_path: Path):
    path = tmp_path / "empty.txt"
    path.write_text(
        """# Wyciąg bankowy, grudzień 2026
    
    
    # Wyciąg bankowy, grudzień 2026""",
        encoding=FILE_ENCODING,
    )
    transactions, errors = import_statement(path)
    assert len(transactions) == 0
    assert errors == []


def test_parse_line_nonexistent_date_raises_import_error():
    with pytest.raises(ImportLineError):
        parse_line("2026-02-30;-45,50;LIDL")


def test_parse_amount_text_accepts_non_breaking_space():
    parsed = parse_amount_text("5\u00a0200,00")
    assert parsed == (Decimal("5200.00"), TransactionType.INCOME)
