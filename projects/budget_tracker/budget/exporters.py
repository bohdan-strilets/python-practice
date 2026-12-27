import csv
from pathlib import Path
from typing import Protocol

from budget.collection import TransactionList
from budget.config import CSV_DELIMITER, CSV_ENCODING, EXPORT_FIELDS, EXPORT_FILE_NAME
from budget.messages import EXPORT_MESSAGES
from budget.models import ExportFormatError
from budget.storage import save_transactions, transaction_to_dict

# =============== Common


class Exporter(Protocol):
    extension: str

    def export(self, transactions: TransactionList, path: Path) -> None: ...


# =============== JSON


class JsonExporter:
    extension = "json"

    def export(self, transactions: TransactionList, path: Path) -> None:
        save_transactions(transactions, path)


# =============== CSV


class CsvExporter:
    extension = "csv"

    def export(self, transactions: TransactionList, path: Path) -> None:
        path.parent.mkdir(exist_ok=True, parents=True)

        with open(path, mode="w", encoding=CSV_ENCODING, newline="") as file:
            writer = csv.DictWriter(
                file, fieldnames=EXPORT_FIELDS, delimiter=CSV_DELIMITER
            )
            writer.writeheader()

            for transaction in transactions:
                writer.writerow(transaction_to_dict(transaction))


# =============== Selector


EXPORTERS: dict[str, Exporter] = {
    "csv": CsvExporter(),
    "json": JsonExporter(),
}


def get_exporter(format_name: str) -> Exporter:
    name_to_lower = format_name.lower()

    if name_to_lower not in EXPORTERS:
        raise ExportFormatError(
            EXPORT_MESSAGES["unknown_format"].format(value=format_name)
        )

    return EXPORTERS[name_to_lower]


def export_transactions(
    transactions: TransactionList, format_name: str, directory: Path
) -> Path:
    exporter = get_exporter(format_name)
    file_name = f"{EXPORT_FILE_NAME}.{exporter.extension}"
    path = directory / file_name
    exporter.export(transactions, path)
    return path
