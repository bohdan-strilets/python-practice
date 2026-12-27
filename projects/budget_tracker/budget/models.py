from dataclasses import dataclass, field
from datetime import date as Date
from decimal import Decimal, InvalidOperation
from enum import Enum

from budget.config import DECIMAL_ROUNDING, MONEY_STEP
from budget.messages import MODELS_MESSAGES

# =============== Enums


class TransactionType(Enum):
    INCOME = "income"
    EXPENSE = "expense"


class Category(Enum):
    FOOD = "food"
    TRANSPORT = "transport"
    CAR = "car"
    HOME = "home"
    ENTERTAINMENT = "entertainment"
    HEALTH = "health"
    SALARY = "salary"
    OTHER = "other"


# =============== Exceptions


class BudgetError(Exception):
    pass


class InvalidAmountError(BudgetError):
    pass


class InvalidCategoryError(BudgetError):
    pass


class InvalidMonthError(BudgetError):
    pass


class LimitNotFoundError(BudgetError):
    pass


class ImportLineError(BudgetError):
    pass


class StatementNotFoundError(BudgetError):
    pass


class StorageError(BudgetError):
    pass


class ExportFormatError(BudgetError):
    pass


class BackupError(BudgetError):
    pass


# =============== Validation


def parse_amount(value: str | int | Decimal) -> Decimal:
    if isinstance(value, float):
        raise InvalidAmountError(MODELS_MESSAGES["amount_is_float"].format(value=value))
    try:
        amount = Decimal(value)
    except InvalidOperation:
        raise InvalidAmountError(
            MODELS_MESSAGES["amount_not_number"].format(value=value)
        ) from None
    if not amount.is_finite():
        raise InvalidAmountError(
            MODELS_MESSAGES["amount_not_finite"].format(value=value)
        )
    try:
        rounded = amount.quantize(MONEY_STEP, DECIMAL_ROUNDING)
    except InvalidOperation:
        raise InvalidAmountError(
            MODELS_MESSAGES["amount_not_number"].format(value=value)
        ) from None
    if rounded <= 0:
        raise InvalidAmountError(
            MODELS_MESSAGES["amount_not_positive"].format(value=value)
        )

    return rounded


# =============== Formatting


def format_sign(transaction_type: TransactionType) -> str:
    return "-" if transaction_type == TransactionType.EXPENSE else "+"


# =============== Types


@dataclass
class Transaction:
    amount: Decimal
    type: TransactionType
    category: Category
    date: Date = field(default_factory=Date.today)
    description: str = ""

    def __post_init__(self) -> None:
        self.amount = parse_amount(self.amount)
        self.description = self.description.strip()

        if self.category == Category.SALARY and self.type != TransactionType.INCOME:
            raise InvalidCategoryError(
                MODELS_MESSAGES["category_income_only"].format(
                    value=self.category.value
                )
            )

    def __str__(self) -> str:
        sign = format_sign(self.type)
        show_description = f" | {self.description}" if self.description else ""
        return f"{self.date} | {sign}{self.amount} zł | {self.category.value}{show_description}"
