import re
from collections import UserList
from collections.abc import Generator
from decimal import Decimal

from budget.messages import COLLECTION_MESSAGES
from budget.models import Category, InvalidMonthError, Transaction, TransactionType

# =============== Helpers


def parse_month(text: str) -> tuple[int, int]:
    matches_date = re.fullmatch(r"(\d{4})-(0[1-9]|1[0-2])", text)
    if not matches_date:
        raise InvalidMonthError(COLLECTION_MESSAGES["bad_month"].format(value=text))
    year, month = matches_date.groups()
    return (int(year), int(month))


# =============== List


class TransactionList(UserList[Transaction]):
    def add(self, new_transaction: Transaction) -> None:
        if not isinstance(new_transaction, Transaction):
            raise TypeError(
                COLLECTION_MESSAGES["bad_transaction"].format(
                    value=type(new_transaction).__name__
                )
            )
        self.data.append(new_transaction)

    def _iter_filtered(
        self,
        type: TransactionType | None,
        category: Category | None,
        year_month: tuple[int, int] | None,
    ) -> Generator[Transaction]:
        for transaction in self.data:
            if type is not None and transaction.type != type:
                continue
            if category is not None and transaction.category != category:
                continue
            if year_month is not None:
                year, month = year_month
                if transaction.date.year != year or transaction.date.month != month:
                    continue

            yield transaction

    def filter(
        self,
        *,
        type: TransactionType | None = None,
        category: Category | None = None,
        month: str | None = None,
    ) -> TransactionList:

        year_month = parse_month(month) if month is not None else None
        transaction_generator = self._iter_filtered(type, category, year_month)
        return TransactionList(transaction_generator)

    def _total(self, transaction_type: TransactionType) -> Decimal:
        return sum(
            (
                transaction.amount
                for transaction in self.data
                if transaction.type == transaction_type
            ),
            start=Decimal(0),
        )

    def total_income(self) -> Decimal:
        return self._total(TransactionType.INCOME)

    def total_expense(self) -> Decimal:
        return self._total(TransactionType.EXPENSE)

    @property
    def balance(self) -> Decimal:
        return self.total_income() - self.total_expense()

    def sorted_by_date(self, reverse: bool = False) -> TransactionList:
        return TransactionList(
            sorted(self.data, reverse=reverse, key=lambda transaction: transaction.date)
        )

    def __str__(self) -> str:
        if not self.data:
            return COLLECTION_MESSAGES["empty_list"]
        return "\n".join(str(transaction) for transaction in self.data)
