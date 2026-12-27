from collections import UserDict
from dataclasses import dataclass
from decimal import Decimal
from enum import Enum

from budget.collection import TransactionList
from budget.config import (
    DECIMAL_ROUNDING,
    LIMIT_EXCEEDED_PERCENT,
    LIMIT_WARNING_PERCENT,
    PERCENT_STEP,
)
from budget.messages import LIMITS_MESSAGES
from budget.models import (
    Category,
    InvalidCategoryError,
    LimitNotFoundError,
    parse_amount,
)
from budget.reports import expenses_by_category

# =============== Enums


class LimitStatus(Enum):
    OK = "ok"
    WARNING = "warning"
    EXCEEDED = "exceeded"


# =============== Limits


class Limits(UserDict[Category, Decimal]):
    def set_limit(self, category: Category, amount: str | int | Decimal) -> None:
        if category == Category.SALARY:
            raise InvalidCategoryError(
                LIMITS_MESSAGES["salary_limit"].format(value=category.value)
            )

        parsed_limit = parse_amount(amount)
        self.data[category] = parsed_limit

    def remove_limit(self, category: Category) -> None:
        if category not in self.data:
            raise LimitNotFoundError(
                LIMITS_MESSAGES["limit_not_found"].format(value=category.value)
            )

        del self.data[category]


# =============== Checks


@dataclass(frozen=True)
class LimitReport:
    category: Category
    limit: Decimal
    spent: Decimal
    remaining: Decimal
    percent_used: Decimal
    status: LimitStatus


def _get_status(percent: Decimal) -> LimitStatus:
    if percent > LIMIT_EXCEEDED_PERCENT:
        return LimitStatus.EXCEEDED
    elif percent >= LIMIT_WARNING_PERCENT:
        return LimitStatus.WARNING
    else:
        return LimitStatus.OK


def check_limits(
    transactions: TransactionList, limits: Limits, month: str
) -> list[LimitReport]:
    filtered_transactions = transactions.filter(month=month)
    by_category = expenses_by_category(filtered_transactions)
    reports: list[LimitReport] = []

    for category, limit in limits.items():
        spent = by_category.get(category, Decimal(0))
        remaining = limit - spent
        percent = (spent / limit) * 100
        percent_used = percent.quantize(PERCENT_STEP, DECIMAL_ROUNDING)
        status = _get_status(percent)

        reports.append(
            LimitReport(
                category=category,
                limit=limit,
                spent=spent,
                remaining=remaining,
                percent_used=percent_used,
                status=status,
            )
        )

    return sorted(reports, key=lambda report: report.percent_used, reverse=True)
