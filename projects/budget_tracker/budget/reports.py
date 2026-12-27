from collections import Counter, defaultdict
from dataclasses import dataclass
from decimal import Decimal

from budget.collection import TransactionList
from budget.config import DECIMAL_ROUNDING, PERCENT_STEP
from budget.messages import REPORTS_MESSAGES
from budget.models import Category, TransactionType

# =============== reports


def expenses_by_category(transactions: TransactionList) -> dict[Category, Decimal]:
    expenses = defaultdict(Decimal)
    filtered_transactions = transactions.filter(type=TransactionType.EXPENSE)

    for transaction in filtered_transactions:
        expenses[transaction.category] += transaction.amount

    return dict(sorted(expenses.items(), key=lambda item: item[1], reverse=True))


def expense_counts(transactions: TransactionList) -> list[tuple[Category, int]]:
    return Counter(
        transaction.category
        for transaction in transactions.filter(type=TransactionType.EXPENSE)
    ).most_common()


def top_expenses(transactions: TransactionList, n: int = 3) -> TransactionList:
    if n <= 0:
        raise ValueError(REPORTS_MESSAGES["n_not_positive"].format(value=n))

    sorted_list = sorted(
        transactions.filter(type=TransactionType.EXPENSE),
        key=lambda t: t.amount,
        reverse=True,
    )

    return TransactionList(sorted_list)[:n]


# =============== Types


@dataclass(frozen=True)
class MonthlySummary:
    month: str
    income: Decimal
    expense: Decimal
    balance: Decimal
    savings_rate: Decimal | None
    by_category: dict[Category, Decimal]
    top: TransactionList


# =============== Stats


def monthly_summary(transactions: TransactionList, month: str) -> MonthlySummary:
    filtered_transactions = transactions.filter(month=month)
    filtered_balance = filtered_transactions.balance
    filtered_income = filtered_transactions.total_income()

    savings_rate = None
    if filtered_income > 0:
        savings_rate = ((filtered_balance / filtered_income) * 100).quantize(
            PERCENT_STEP, DECIMAL_ROUNDING
        )

    return MonthlySummary(
        month=month,
        income=filtered_income,
        expense=filtered_transactions.total_expense(),
        balance=filtered_balance,
        savings_rate=savings_rate,
        by_category=expenses_by_category(filtered_transactions),
        top=top_expenses(filtered_transactions),
    )
