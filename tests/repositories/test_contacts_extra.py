"""Extra unit tests for contact repository edge cases."""

from __future__ import annotations

from datetime import date

from src.repository.contacts import ContactRepository


def test_next_birthday_handles_feb_29_on_non_leap_year():
    # Birthday on Feb 29 should be mapped to Feb 28 on non-leap years
    birthday = date(2000, 2, 29)
    today = date(2021, 3, 1)  # 2021 is not a leap year

    next_birthday = ContactRepository._get_next_birthday(birthday, today)
    assert next_birthday == date(2022, 2, 28)


def test_next_birthday_future_in_same_year():
    birthday = date(1990, 12, 31)
    today = date(2021, 1, 1)

    next_birthday = ContactRepository._get_next_birthday(birthday, today)
    assert next_birthday == date(2021, 12, 31)
