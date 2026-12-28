"""Unittests for jewcal.utils.calculations."""

from datetime import date
from unittest import TestCase

from src.jewcal.utils.calculations import (
    absdate_to_gregorian,
    absdate_to_jewish,
    days_in_gregorian_month,
    days_in_jewish_month,
    days_in_jewish_year,
    gregorian_to_absdate,
    is_gregorian_leap,
    is_jewish_leap,
    jewish_to_absdate,
    months_in_jewish_year,
    weekday_from_absdate,
)


class CalculationsTestCase(TestCase):
    """Unittests for calendar calculation utilities."""

    def test_gregorian_helpers(self) -> None:
        """Test Gregorian leap year, month days, and absdate round-trip."""
        self.assertTrue(is_gregorian_leap(2024))
        self.assertFalse(is_gregorian_leap(2023))
        self.assertFalse(is_gregorian_leap(1900))
        self.assertTrue(is_gregorian_leap(2000))

        self.assertEqual(days_in_gregorian_month(2, 2024), 29)
        self.assertEqual(days_in_gregorian_month(2, 2023), 28)
        self.assertEqual(days_in_gregorian_month(5, 2024), 31)

        absdate = gregorian_to_absdate(2024, 5, 31)
        self.assertEqual(absdate_to_gregorian(absdate), (2024, 5, 31))
        self.assertEqual(weekday_from_absdate(absdate), 5)

    def test_jewish_calendar_calculations(self) -> None:
        """Test Jewish leap years, month/year lengths, and absdate round-trip."""
        self.assertTrue(is_jewish_leap(5784))
        self.assertFalse(is_jewish_leap(5783))

        self.assertEqual(months_in_jewish_year(5784), 13)
        self.assertEqual(months_in_jewish_year(5783), 12)

        # 5784: short Kislev (383 days), 5785: long Cheshvan (355 days)
        self.assertEqual(days_in_jewish_year(5784), 383)
        self.assertEqual(days_in_jewish_month(5784, 8), 29)
        self.assertEqual(days_in_jewish_month(5784, 9), 29)
        self.assertEqual(days_in_jewish_month(5784, 12), 30)
        self.assertEqual(days_in_jewish_month(5784, 13), 29)

        self.assertEqual(days_in_jewish_year(5785), 355)
        self.assertEqual(days_in_jewish_month(5785, 8), 30)
        self.assertEqual(days_in_jewish_month(5785, 9), 30)
        self.assertEqual(days_in_jewish_month(5785, 12), 29)

        absdate = jewish_to_absdate(5784, 2, 23)
        self.assertEqual(absdate_to_jewish(absdate), (5784, 2, 23))
        self.assertEqual(absdate_to_gregorian(absdate), (2024, 5, 31))

    def test_metonic_cycle_round_trip(self) -> None:
        """Every day across a full 19-year Metonic cycle round-trips cleanly."""
        start = date(2020, 1, 1).toordinal()
        end = date(2038, 12, 31).toordinal()
        for ordinal in range(start, end + 1):
            year, month, day = absdate_to_jewish(ordinal)
            self.assertEqual(jewish_to_absdate(year, month, day), ordinal)

        year_lengths = {days_in_jewish_year(y) for y in range(5780, 5799)}
        self.assertEqual(year_lengths, {353, 354, 355, 383, 384, 385})
