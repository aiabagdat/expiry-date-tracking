"""Business rules BR-01 to BR-05 as plain functions without a database."""
from dataclasses import dataclass
from datetime import date
from decimal import Decimal

SALES_PERIOD_DAYS = 28

AT_RISK = "at_risk"
NOT_AT_RISK = "not_at_risk"
UNKNOWN = "unknown"


@dataclass(frozen=True)
class Stock:
    """The part of a batch that the risk rule needs."""

    quantity: Decimal
    confirmed_on: date
    expiry_date: date


def days_left(expiry_date, today):
    return (expiry_date - today).days


def is_expired(expiry_date, today):
    """BR-01: the expiry date itself is still a day of sale."""
    return days_left(expiry_date, today) < 0


def is_expiring_soon(expiry_date, today, warning_days):
    """BR-02."""
    return 0 <= days_left(expiry_date, today) <= warning_days


def average_daily_sales(total_sold):
    """BR-03 and BR-05: None means that there is no sales data."""
    if total_sold is None:
        return None
    return Decimal(total_sold) / SALES_PERIOD_DAYS


def assess_risk(batch, earlier_batches, average):
    """BR-04 and BR-05.

    earlier_batches are the open batches of the same product and store that expire
    before this batch. Staff are expected to sell them first.
    """
    if average is None:
        return UNKNOWN
    batches = [batch, *earlier_batches]
    quantity = sum(b.quantity for b in batches)
    last_count = max(b.confirmed_on for b in batches)
    expected_sales = average * days_left(batch.expiry_date, last_count)
    return AT_RISK if quantity > expected_sales else NOT_AT_RISK
