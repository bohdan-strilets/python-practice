import json
from datetime import date
from pathlib import Path
from typing import Any

from budget.collection import TransactionList
from budget.config import FILE_ENCODING, JSON_INDENT
from budget.limits import Limits
from budget.messages import STORAGE_MESSAGES
from budget.models import (
    BudgetError,
    Category,
    StorageError,
    Transaction,
    TransactionType,
    parse_amount,
)

# =============== Parsers


def transaction_to_dict(transaction: Transaction) -> dict[str, str]:
    return {
        "amount": str(transaction.amount),
        "type": transaction.type.value,
        "category": transaction.category.value,
        "date": transaction.date.isoformat(),
        "description": transaction.description,
    }


def transaction_from_dict(data: dict[str, str]) -> Transaction:
    try:
        return Transaction(
            amount=parse_amount(data["amount"]),
            type=TransactionType(data["type"]),
            category=Category(data["category"]),
            date=date.fromisoformat(data["date"]),
            description=data["description"],
        )
    except (KeyError, ValueError, TypeError, BudgetError) as error:
        raise StorageError(
            STORAGE_MESSAGES["incorrect_entry"].format(value=data)
        ) from error


# =============== JSON Operation


def _write_json(data, path: Path) -> None:
    path.parent.mkdir(exist_ok=True, parents=True)
    temp_path = path.with_suffix(".tmp")

    try:
        json_text = json.dumps(data, ensure_ascii=False, indent=JSON_INDENT)
        temp_path.write_text(json_text, encoding=FILE_ENCODING)
        temp_path.replace(path)
    except Exception:
        temp_path.unlink(missing_ok=True)
        raise


def _read_json(path: Path) -> Any:
    with open(path, encoding=FILE_ENCODING) as file:
        try:
            return json.load(file)
        except json.JSONDecodeError as error:
            raise StorageError(
                STORAGE_MESSAGES["damaged_file"].format(value=path)
            ) from error


# =============== Transactions


def save_transactions(transactions: TransactionList, path: Path) -> None:
    data = [transaction_to_dict(x) for x in transactions]
    _write_json(data, path)


def load_transactions(path: Path) -> TransactionList:
    if not path.exists():
        return TransactionList()
    transactions = _read_json(path)

    if not isinstance(transactions, list):
        raise StorageError(STORAGE_MESSAGES["damaged_file"].format(value=path))

    transaction_list = TransactionList()
    for transaction in transactions:
        parsed_transaction = transaction_from_dict(transaction)
        transaction_list.add(parsed_transaction)

    return transaction_list


# =============== Limits


def save_limits(limits: Limits, path: Path) -> None:
    data = {category.value: str(limit) for category, limit in limits.items()}
    _write_json(data, path)


def load_limits(path: Path) -> Limits:
    if not path.exists():
        return Limits()
    limits = _read_json(path)

    if not isinstance(limits, dict):
        raise StorageError(STORAGE_MESSAGES["damaged_file"].format(value=path))

    loaded_limits = Limits()
    for category, limit in limits.items():
        try:
            loaded_limits.set_limit(Category(category), limit)
        except (ValueError, TypeError, BudgetError) as error:
            raise StorageError(
                STORAGE_MESSAGES["damaged_file"].format(value=path)
            ) from error

    return loaded_limits
