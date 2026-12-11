"""
Billing rules as pure functions, with no database or web code, so they can be
unit-tested directly (tests/unit/).

All amounts are whole yen as `int`. JPY has no minor unit, so integers are exact
and there is no floating-point rounding in money.
"""
from __future__ import annotations

from datetime import date


def available_credit(credit_limit: int, outstanding: int) -> int:
    """Credit left: limit minus unpaid invoices. Can go negative."""
    return credit_limit - outstanding


def can_issue_invoice(credit_limit: int, outstanding: int, amount: int) -> bool:
    """Credit screening: the amount must be positive and fit in the remaining credit."""
    if amount <= 0:
        return False
    return amount <= available_credit(credit_limit, outstanding)


def is_overdue(due_date: date, paid: bool, today: date) -> bool:
    """An invoice is overdue only if it is unpaid AND past its due date."""
    return (not paid) and (today > due_date)


def days_overdue(due_date: date, today: date) -> int:
    """Days past the due date, 0 if not yet due."""
    delta_days = (today - due_date).days
    return max(delta_days, 0)


def late_fee(amount: int, days_late: int, daily_rate_bps: int = 10) -> int:
    """Late fee in whole yen, using integer math.

    `daily_rate_bps` is the daily rate in basis points (10 bp = 0.10% per day).
    100,000 yen, 5 days late, 10 bp -> 100000 * 10 * 5 // 10000 = 500 yen.
    `//` floors to whole yen.
    """
    if days_late <= 0:
        return 0
    return amount * daily_rate_bps * days_late // 10000
