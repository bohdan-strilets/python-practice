from decimal import Decimal

import pytest

from budget.collection import TransactionList
from budget.limits import Limits, LimitStatus, _get_status, check_limits
from budget.models import (
    Category,
    InvalidAmountError,
    InvalidCategoryError,
    LimitNotFoundError,
)


def test_set_limit_stores_decimal_value():
    limit = Limits()
    limit.set_limit(Category.FOOD, 150)
    assert str(limit[Category.FOOD]) == "150.00"


def test_set_limit_overwrites_existing_category():
    limit = Limits()
    limit.set_limit(Category.FOOD, 150)
    assert limit[Category.FOOD] == Decimal(150)
    limit.set_limit(Category.FOOD, 300)
    assert limit[Category.FOOD] == Decimal(300)


def test_set_limit_salary_raises_invalid_category():
    limit = Limits()
    with pytest.raises(InvalidCategoryError):
        limit.set_limit(Category.SALARY, 150)


def test_set_limit_negative_amount_raises_invalid_amount():
    limit = Limits()
    with pytest.raises(InvalidAmountError):
        limit.set_limit(Category.FOOD, -5)


def test_remove_limit_deletes_category(limits: Limits):
    limits.remove_limit(Category.FOOD)
    assert Category.FOOD not in limits


def test_remove_limit_missing_category_raises_not_found(limits: Limits):
    with pytest.raises(LimitNotFoundError):
        limits.remove_limit(Category.CAR)


@pytest.mark.parametrize(
    "percent, expected",
    [
        (Decimal(0), LimitStatus.OK),
        (Decimal("79.9"), LimitStatus.OK),
        (Decimal(80), LimitStatus.WARNING),
        (Decimal(100), LimitStatus.WARNING),
        (Decimal("100.1"), LimitStatus.EXCEEDED),
    ],
)
def test_get_status_thresholds(percent, expected):
    assert _get_status(percent) == expected


def test_check_limits_preserves_category_order(
    report_list: TransactionList, limits: Limits
):
    reports = check_limits(report_list, limits, "2026-12")
    categories = [report.category for report in reports]
    assert categories == [Category.FOOD, Category.HOME, Category.HEALTH]


def test_check_limits_food_exceeded_metrics(
    report_list: TransactionList, limits: Limits
):
    reports = check_limits(report_list, limits, "2026-12")
    report_food = next(report for report in reports if report.category == Category.FOOD)

    assert report_food.spent == Decimal("165.50")
    assert report_food.remaining == Decimal("-15.50")
    assert report_food.percent_used == Decimal("110.3")
    assert report_food.status == LimitStatus.EXCEEDED


def test_check_limits_health_zero_spent_is_ok(
    report_list: TransactionList, limits: Limits
):
    reports = check_limits(report_list, limits, "2026-12")
    report_health = next(
        report for report in reports if report.category == Category.HEALTH
    )

    assert report_health.spent == Decimal(0)
    assert report_health.percent_used == Decimal("0.0")
    assert report_health.status == LimitStatus.OK


def test_check_limits_november_excludes_car(
    report_list: TransactionList, limits: Limits
):
    reports = check_limits(report_list, limits, "2026-11")
    categories = [report.category for report in reports]
    assert Category.CAR not in categories


def test_check_limits_empty_limits_returns_empty_list(report_list: TransactionList):
    limits = Limits()
    reports = check_limits(report_list, limits, "2026-12")
    assert reports == []


def test_check_limits_slightly_over_limit_is_exceeded(report_list: TransactionList):
    limits = Limits()
    limits.set_limit(Category.HOME, "799.90")
    reports = check_limits(report_list, limits, "2026-12")

    assert reports[0].percent_used == Decimal("100.0")
    assert reports[0].status == LimitStatus.EXCEEDED
