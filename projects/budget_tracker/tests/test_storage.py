from datetime import date
from decimal import Decimal
from pathlib import Path

import pytest

from budget.collection import TransactionList
from budget.config import FILE_ENCODING
from budget.limits import Limits
from budget.models import (
    Category,
    StorageError,
    Transaction,
    TransactionType,
)
from budget.storage import (
    load_limits,
    load_transactions,
    save_limits,
    save_transactions,
    transaction_from_dict,
    transaction_to_dict,
)

# =============== Samples


@pytest.fixture
def transaction() -> Transaction:
    return Transaction(
        amount=Decimal("45.50"),
        type=TransactionType.EXPENSE,
        category=Category.FOOD,
        date=date(2026, 12, 20),
        description="Biedronka",
    )


@pytest.fixture
def transaction_data() -> dict[str, str]:
    return {
        "amount": "45.50",
        "type": "expense",
        "category": "food",
        "date": "2026-12-20",
        "description": "Biedronka",
    }


@pytest.fixture
def storage_path(tmp_path: Path) -> Path:
    return tmp_path / "transactions.json"


@pytest.fixture
def limits_path(tmp_path: Path) -> Path:
    return tmp_path / "limits.json"


# =============== Tests dict


def test_transaction_to_dict_serializes_fields(
    transaction: Transaction, transaction_data: dict[str, str]
):
    assert transaction_to_dict(transaction) == transaction_data


def test_transaction_roundtrip_dict_conversion(transaction: Transaction):
    to_dict = transaction_to_dict(transaction)
    to_transaction = transaction_from_dict(to_dict)
    assert to_transaction == transaction


def test_transaction_from_dict_missing_amount_raises_storage_error(
    transaction_data: dict[str, str],
):
    del transaction_data["amount"]
    with pytest.raises(StorageError):
        transaction_from_dict(transaction_data)


def test_transaction_from_dict_invalid_category_raises_storage_error(
    transaction_data: dict[str, str],
):
    transaction_data["category"] = "abc"
    with pytest.raises(StorageError):
        transaction_from_dict(transaction_data)


def test_transaction_from_dict_invalid_date_raises_storage_error(
    transaction_data: dict[str, str],
):
    transaction_data["date"] = "2026-99-99"
    with pytest.raises(StorageError):
        transaction_from_dict(transaction_data)


def test_transaction_from_dict_negative_amount_raises_storage_error(
    transaction_data: dict[str, str],
):
    transaction_data["amount"] = "-5"
    with pytest.raises(StorageError):
        transaction_from_dict(transaction_data)


def test_transaction_from_dict_non_numeric_amount_raises_storage_error(
    transaction_data: dict[str, str],
):
    transaction_data["amount"] = "abc"
    with pytest.raises(StorageError):
        transaction_from_dict(transaction_data)


# =============== Tests transaction


def test_save_and_load_transactions_roundtrip(
    sample_list: TransactionList, storage_path: Path
):
    save_transactions(sample_list, storage_path)
    loaded = load_transactions(storage_path)
    assert sample_list == loaded


def test_load_transactions_missing_file_returns_empty_list(storage_path: Path):
    loaded = load_transactions(storage_path)
    assert isinstance(loaded, TransactionList)
    assert len(loaded) == 0


def test_save_transactions_creates_parent_directories(
    sample_list: TransactionList, tmp_path: Path
):
    path = tmp_path / "a" / "b" / "transactions.json"
    save_transactions(sample_list, path)
    assert path.exists()


def test_load_transactions_invalid_json_raises_storage_error(storage_path: Path):
    storage_path.write_text("{abc")
    with pytest.raises(StorageError):
        load_transactions(storage_path)


def test_load_transactions_non_list_json_raises_storage_error(storage_path: Path):
    storage_path.write_text("{}")
    with pytest.raises(StorageError):
        load_transactions(storage_path)


def test_save_transactions_preserves_unicode_without_escaping(
    transaction: Transaction, storage_path: Path
):
    transaction.description = "кава"
    transactions = TransactionList()
    transactions.add(transaction)
    save_transactions(transactions, storage_path)
    text = storage_path.read_text(encoding=FILE_ENCODING)
    assert "кава" in text


def test_save_transactions_removes_temp_file_after_atomic_replace(
    sample_list: TransactionList, storage_path: Path
):
    save_transactions(sample_list, storage_path)
    test_path = storage_path.with_suffix(".tmp")
    assert not test_path.exists()


# =============== Tests limits


def test_save_and_load_limits_roundtrip(limits_path: Path):
    limits = Limits()
    limits.set_limit(Category.FOOD, "800")
    limits.set_limit(Category.CAR, "500")
    save_limits(limits, limits_path)
    loaded = load_limits(limits_path)
    assert loaded == limits


def test_load_limits_missing_file_returns_empty_limits(limits_path: Path):
    loaded = load_limits(limits_path)
    assert isinstance(loaded, Limits)
    assert len(loaded) == 0


def test_load_limits_non_dict_json_raises_storage_error(limits_path: Path):
    limits_path.write_text("[]")
    with pytest.raises(StorageError):
        load_limits(limits_path)


def test_load_limits_invalid_category_raises_storage_error(limits_path: Path):
    limits_path.write_text('{"abc": "100.00"}')
    with pytest.raises(StorageError):
        load_limits(limits_path)
