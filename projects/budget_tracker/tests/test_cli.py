from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest
from typer.testing import CliRunner

from budget.cli import app
from budget.config import CLI_MONTH_FORMAT, CSV_ENCODING, FILE_ENCODING
from budget.messages import COLLECTION_MESSAGES, EXPORT_MESSAGES
from budget.models import Category
from budget.storage import load_limits, load_transactions

runner = CliRunner()


# =============== Samples


@pytest.fixture(autouse=True)
def transactions_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "transactions.json"
    monkeypatch.setattr("budget.cli.TRANSACTIONS_PATH", path)
    return path


@pytest.fixture(autouse=True)
def limits_path(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    path = tmp_path / "limits.json"
    monkeypatch.setattr("budget.cli.LIMITS_PATH", path)
    return path


@pytest.fixture
def filled() -> None:
    runner.invoke(
        app,
        ["add", "expense", "45.50", "food", "Lidl", "--date", "2026-12-20"],
    )
    runner.invoke(
        app,
        ["add", "expense", "200", "car", "Orlen", "--date", "2026-11-05"],
    )
    runner.invoke(
        app,
        ["add", "income", "5200", "salary", "Pensja", "--date", "2026-12-10"],
    )


@pytest.fixture
def statement_path(tmp_path: Path) -> Path:
    path = tmp_path / "statement.txt"
    path.write_text(
        "2026-12-15;-45,50;LIDL PRUSZKOW\n"
        "2026-12-10;5 200,00;WYNAGRODZENIE GRUDZIEN\n"
        "abc\n",
        encoding=FILE_ENCODING,
    )

    return path


# =============== Tests


def test_list_empty_prints_empty_message():
    result = runner.invoke(app, ["list"])
    assert result.exit_code == 0
    assert result.output.strip() == COLLECTION_MESSAGES["empty_list"]


def test_add_expense_persists_amount(transactions_path: Path):
    result = runner.invoke(app, ["add", "expense", "45.50", "food", "Lidl"])

    assert result.exit_code == 0
    transactions = load_transactions(transactions_path)
    assert len(transactions) == 1
    assert transactions[0].amount == Decimal("45.50")


def test_add_income_without_description_succeeds():
    result = runner.invoke(app, ["add", "income", "5200", "salary"])
    assert result.exit_code == 0


def test_add_multiple_transactions_persists_all(transactions_path: Path):
    runner.invoke(app, ["add", "expense", "45.50", "food", "Lidl"])
    runner.invoke(app, ["add", "expense", "200", "car", "Service"])

    transactions = load_transactions(transactions_path)
    assert len(transactions) == 2


def test_list_shows_added_transaction_description():
    runner.invoke(app, ["add", "expense", "45.50", "food", "Lidl"])
    result = runner.invoke(app, ["list"])
    assert "Lidl" in result.output


def test_add_non_numeric_amount_fails_with_message(transactions_path: Path):
    result = runner.invoke(app, ["add", "expense", "abc", "food"])
    assert result.exit_code == 1
    assert "Сума має бути числом" in result.output
    assert not transactions_path.exists()


def test_add_expense_with_income_only_category_fails():
    result = runner.invoke(app, ["add", "expense", "100", "salary"])
    assert result.exit_code == 1
    assert "доступна тільки для доходів" in result.output


def test_add_invalid_category_fails_with_usage_error():
    result = runner.invoke(app, ["add", "expense", "10", "abc"])
    assert result.exit_code == 2


def test_add_expense_with_explicit_date_option(transactions_path: Path):
    runner.invoke(
        app,
        ["add", "expense", "45.50", "food", "Lidl", "--date", "2026-11-05"],
    )
    transactions = load_transactions(transactions_path)
    assert transactions[0].date == date(2026, 11, 5)


def test_add_expense_defaults_date_to_today(transactions_path: Path):
    runner.invoke(app, ["add", "expense", "45.50", "food", "Lidl"])
    transactions = load_transactions(transactions_path)
    assert transactions[0].date == date.today()


def test_add_expense_invalid_date_fails_with_usage_error():
    result = runner.invoke(
        app,
        ["add", "expense", "45.50", "food", "Lidl", "--date", "abc"],
    )
    assert result.exit_code == 2


def test_list_filters_by_month(filled: None):
    result = runner.invoke(app, ["list", "--month", "2026-11"])
    assert result.exit_code == 0
    assert "Orlen" in result.output
    assert "Lidl" not in result.output


def test_list_filters_by_type(filled: None):
    result = runner.invoke(app, ["list", "--type", "income"])
    assert result.exit_code == 0
    assert "Pensja" in result.output
    assert "Lidl" not in result.output


def test_list_filters_by_category(filled: None):
    result = runner.invoke(app, ["list", "--category", "car"])
    assert result.exit_code == 0
    assert "Orlen" in result.output
    assert "Lidl" not in result.output


def test_list_invalid_month_format_fails_with_message(filled: None):
    result = runner.invoke(app, ["list", "--month", "2026-13"])
    assert result.exit_code == 1
    assert "Місяць має бути у форматі" in result.output


def test_list_combined_filters_no_match_prints_empty_message(filled: None):
    result = runner.invoke(
        app,
        ["list", "--month", "2026-11", "--category", "food"],
    )
    assert result.output.strip() == COLLECTION_MESSAGES["empty_list"]


def test_list_orders_newer_transaction_before_older(filled: None):
    result = runner.invoke(app, ["list"])
    assert result.output.index("Lidl") < result.output.index("Orlen")


def test_limit_set_persists_category_limit(limits_path: Path):
    result = runner.invoke(app, ["limit", "set", "food", "800"])
    limits = load_limits(limits_path)

    assert result.exit_code == 0
    assert "food" in result.output
    assert limits[Category.FOOD] == Decimal("800.00")


def test_limit_set_overwrites_existing_limit(limits_path: Path):
    runner.invoke(app, ["limit", "set", "food", "800"])
    result = runner.invoke(app, ["limit", "set", "food", "900"])
    limits = load_limits(limits_path)

    assert result.exit_code == 0
    assert len(limits) == 1
    assert limits[Category.FOOD] == Decimal("900.00")


def test_limit_set_rejects_income_category():
    result = runner.invoke(app, ["limit", "set", "salary", "800"])

    assert result.exit_code == 1
    assert "Ліміт не можна встановити" in result.output


def test_limit_set_rejects_non_numeric_amount():
    result = runner.invoke(app, ["limit", "set", "food", "abc"])

    assert result.exit_code == 1
    assert "Сума має бути числом" in result.output


def test_limit_remove_deletes_existing_limit(limits_path: Path):
    runner.invoke(app, ["limit", "set", "food", "800"])
    result = runner.invoke(app, ["limit", "remove", "food"])
    limits = load_limits(limits_path)

    assert result.exit_code == 0
    assert "food" in result.output
    assert len(limits) == 0


def test_limit_remove_missing_limit_fails():
    result = runner.invoke(app, ["limit", "remove", "food"])

    assert result.exit_code == 1
    assert "Ліміту для категорії" in result.output


def test_limit_show_empty_prints_no_limits_message():
    result = runner.invoke(app, ["limit", "show"])
    assert result.exit_code == 0
    assert "Лімітів немає" in result.output


def test_limit_show_displays_within_limit_progress(filled: None):
    runner.invoke(app, ["limit", "set", "food", "100"])
    result = runner.invoke(app, ["limit", "show", "--month", "2026-12"])

    assert result.exit_code == 0
    assert "100.00 zł" in result.output
    assert "45.50 zł" in result.output
    assert "45.5%" in result.output


def test_limit_show_displays_exceeded_limit_and_deficit(filled: None):
    runner.invoke(app, ["limit", "set", "car", "150"])
    result = runner.invoke(app, ["limit", "show", "--month", "2026-11"])

    assert result.exit_code == 0
    assert "-50.00 zł" in result.output
    assert "133.3%" in result.output


def test_limit_show_month_without_expenses_shows_zero(filled: None):
    runner.invoke(app, ["limit", "set", "car", "150"])
    result = runner.invoke(app, ["limit", "show", "--month", "2026-12"])

    assert result.exit_code == 0
    assert " 0.00 zł" in result.output
    assert "0.0%" in result.output


def test_limit_show_defaults_to_current_month():
    runner.invoke(app, ["add", "expense", "45.50", "food"])
    runner.invoke(app, ["limit", "set", "food", "100"])
    result = runner.invoke(app, ["limit", "show"])

    assert result.exit_code == 0
    assert "45.5%" in result.output


def test_limit_show_invalid_month_fails_with_message(filled: None):
    runner.invoke(app, ["limit", "set", "food", "100"])
    result = runner.invoke(app, ["limit", "show", "--month", "2026-13"])

    assert result.exit_code == 1
    assert "Місяць має бути у форматі" in result.output


def test_import_saves_valid_transactions(statement_path: Path, transactions_path: Path):
    result = runner.invoke(app, ["import", str(statement_path)])

    assert result.exit_code == 0
    assert "Імпортовано: 2" in result.output
    assert len(load_transactions(transactions_path)) == 2


def test_import_reports_invalid_lines(statement_path: Path):
    result = runner.invoke(app, ["import", str(statement_path)])
    assert "abc" in result.output


def test_import_twice_skips_duplicates(statement_path: Path, transactions_path: Path):
    runner.invoke(app, ["import", str(statement_path)])
    result = runner.invoke(app, ["import", str(statement_path)])

    assert result.exit_code == 0
    assert "пропущено дублікатів: 2" in result.output
    assert len(load_transactions(transactions_path)) == 2


def test_import_missing_file_fails_with_message(tmp_path: Path):
    result = runner.invoke(app, ["import", str(tmp_path / "missing.txt")])

    assert result.exit_code == 1
    assert "Файл виписки не знайдено" in result.output


def test_export_creates_csv_file(filled: None, tmp_path: Path):
    result = runner.invoke(app, ["export", "csv", "--output", str(tmp_path)])

    assert result.exit_code == 0
    assert "Експортовано" in result.output
    assert (tmp_path / "transactions.csv").exists()


def test_export_filters_by_month(filled: None, tmp_path: Path):
    runner.invoke(
        app, ["export", "csv", "--month", "2026-11", "--output", str(tmp_path)]
    )
    text = (tmp_path / "transactions.csv").read_text(encoding=CSV_ENCODING)

    assert "Orlen" in text
    assert "Lidl" not in text


def test_export_unknown_format_fails_with_message(tmp_path: Path):
    result = runner.invoke(app, ["export", "xml", "--output", str(tmp_path)])

    assert result.exit_code == 1
    assert EXPORT_MESSAGES["unknown_format"].format(value="xml") in result.output


def test_report_shows_summary_and_top_expenses(filled: None):
    result = runner.invoke(app, ["report", "--month", "2026-12"])

    assert result.exit_code == 0
    assert "5 154.50 zł" in result.output
    assert "99.1%" in result.output
    assert "Lidl" in result.output


def test_report_without_income_shows_negative_balance(filled: None):
    result = runner.invoke(app, ["report", "--month", "2026-11"])

    assert result.exit_code == 0
    assert "-200.00 zł" in result.output
    assert "Заощаджено: —" in result.output
    assert "Orlen" in result.output


def test_report_month_without_transactions_prints_message(filled: None):
    result = runner.invoke(app, ["report", "--month", "2026-10"])

    assert result.exit_code == 0
    assert "Транзакцій за 2026-10 немає" in result.output


def test_report_defaults_to_current_month():
    runner.invoke(app, ["add", "expense", "45.50", "food"])
    result = runner.invoke(app, ["report"])

    assert result.exit_code == 0
    assert date.today().strftime(CLI_MONTH_FORMAT) in result.output
    assert "45.50 zł" in result.output


def test_report_invalid_month_fails_with_message(filled: None):
    result = runner.invoke(app, ["report", "--month", "2026-13"])

    assert result.exit_code == 1
    assert "Місяць має бути у форматі" in result.output


def test_import_does_not_change_statement_file(statement_path: Path):
    before = statement_path.read_text(encoding=FILE_ENCODING)
    runner.invoke(app, ["import", str(statement_path)])

    assert statement_path.read_text(encoding=FILE_ENCODING) == before


def test_backup_creates_archive(
    filled: None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    backups_dir = tmp_path / "backups"
    monkeypatch.setattr("budget.cli.DATA_DIR", tmp_path)
    monkeypatch.setattr("budget.cli.BACKUPS_DIR", backups_dir)

    result = runner.invoke(app, ["backup"])

    assert result.exit_code == 0
    assert "Резервну копію створено" in result.output
    assert len(list(backups_dir.glob("*.zip"))) == 1


def test_backup_without_data_fails_with_message(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
):
    monkeypatch.setattr("budget.cli.DATA_DIR", tmp_path)
    monkeypatch.setattr("budget.cli.BACKUPS_DIR", tmp_path / "backups")

    result = runner.invoke(app, ["backup"])

    assert result.exit_code == 1
    assert "Немає даних для резервної копії" in result.output
