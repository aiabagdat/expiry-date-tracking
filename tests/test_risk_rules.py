"""BR-01 to BR-05. The values at the edges of each rule come from the acceptance tests."""
from datetime import date, timedelta
from decimal import Decimal

import pytest

from risk import rules

TODAY = date(2027, 1, 10)


def stock(quantity, days, counted=TODAY):
    return rules.Stock(Decimal(quantity), counted, TODAY + timedelta(days=days))


@pytest.mark.parametrize(
    "day, expired, soon",
    [(9, True, False), (10, False, True), (13, False, True), (14, False, False)],
)
def test_at07_expiry_and_warning_period(day, expired, soon):
    expiry = date(2027, 1, day)
    assert rules.is_expired(expiry, TODAY) is expired
    assert rules.is_expiring_soon(expiry, TODAY, warning_days=3) is soon


def test_warning_period_of_zero_covers_only_the_last_day():
    assert rules.is_expiring_soon(TODAY, TODAY, warning_days=0)
    assert not rules.is_expiring_soon(TODAY + timedelta(days=1), TODAY, warning_days=0)


def test_at04_average_daily_sales():
    assert rules.average_daily_sales(56) == 2
    assert rules.average_daily_sales(None) is None


@pytest.mark.parametrize(
    "case, quantity, earlier, average, expected",
    [
        ("A", 8, [], 2, rules.NOT_AT_RISK),
        ("B", 9, [], 2, rules.AT_RISK),
        ("C", 6, [stock(3, 2)], 2, rules.AT_RISK),
        ("D", 9, [], None, rules.UNKNOWN),
    ],
)
def test_at08_decision_table(case, quantity, earlier, average, expected):
    assert rules.assess_risk(stock(quantity, 4), earlier, average) == expected


def test_risk_does_not_change_only_because_a_day_passed():
    counted_two_days_ago = stock(8, 2, counted=TODAY - timedelta(days=2))
    assert rules.assess_risk(counted_two_days_ago, [], 2) == rules.NOT_AT_RISK


def test_any_stock_counted_on_the_last_day_is_at_risk():
    assert rules.assess_risk(stock(1, 0), [], 2) == rules.AT_RISK
