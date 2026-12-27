import csv
from pathlib import Path

import pytest

from budget.collection import TransactionList
from budget.config import CSV_DELIMITER, CSV_ENCODING
from budget.exporters import (
    CsvExporter,
    JsonExporter,
    export_transactions,
    get_exporter,
)
from budget.models import ExportFormatError
from budget.storage import load_transactions, transaction_to_dict

# =============== Samples


@pytest.fixture
def csv_path(tmp_path: Path) -> Path:
    return tmp_path / "transactions.csv"


@pytest.fixture
def json_path(tmp_path: Path) -> Path:
    return tmp_path / "transactions.json"


# =============== Tests


def test_get_exporter_returns_csv_exporter():
    assert isinstance(get_exporter("csv"), CsvExporter)


def test_get_exporter_is_case_insensitive_for_json():
    assert isinstance(get_exporter("JSON"), JsonExporter)


def test_get_exporter_raises_for_unsupported_format():
    with pytest.raises(ExportFormatError):
        get_exporter("xml")


def test_export_transactions_creates_csv_at_expected_path(
    sample_list: TransactionList, tmp_path: Path, csv_path: Path
):
    export_path = export_transactions(sample_list, "csv", tmp_path)
    assert export_path.exists()
    assert export_path == csv_path


def test_export_transactions_json_roundtrip(
    sample_list: TransactionList, tmp_path: Path, json_path: Path
):
    export_transactions(sample_list, "json", tmp_path)
    assert load_transactions(json_path) == sample_list


def test_csv_exporter_writes_expected_header(
    sample_list: TransactionList, csv_path: Path
):
    CsvExporter().export(sample_list, csv_path)
    lines = csv_path.read_text(encoding=CSV_ENCODING).splitlines()
    assert lines[0] == "amount;type;category;date;description"


def test_csv_exporter_writes_header_plus_all_rows(
    sample_list: TransactionList, csv_path: Path
):
    CsvExporter().export(sample_list, csv_path)
    lines = csv_path.read_text(encoding=CSV_ENCODING).splitlines()
    assert len(lines) == len(sample_list) + 1


def test_csv_exporter_roundtrips_first_transaction(
    sample_list: TransactionList, csv_path: Path
):
    CsvExporter().export(sample_list, csv_path)
    with open(csv_path, encoding=CSV_ENCODING, newline="") as file:
        rows = list(csv.DictReader(file, delimiter=CSV_DELIMITER))
    assert rows[0] == transaction_to_dict(sample_list[0])


def test_csv_exporter_escapes_semicolon_in_description(
    sample_list: TransactionList, csv_path: Path
):
    sample_list[0].description = "Кава; тістечко"
    CsvExporter().export(sample_list, csv_path)
    with open(csv_path, encoding=CSV_ENCODING, newline="") as file:
        rows = list(csv.DictReader(file, delimiter=CSV_DELIMITER))
    assert rows[0]["description"] == "Кава; тістечко"


def test_csv_exporter_empty_list_writes_only_header(csv_path: Path):
    CsvExporter().export(TransactionList(), csv_path)
    lines = csv_path.read_text(encoding=CSV_ENCODING).splitlines()
    assert len(lines) == 1
