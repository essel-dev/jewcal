"""Unittests for jewcal.utils.datetime."""

from datetime import UTC, datetime
from unittest import TestCase
from zoneinfo import ZoneInfo

from src.jewcal.utils.datetime import date_today, datetime_now

SECONDS = 3


class DatetimeTestCase(TestCase):
    """Unittests for datetime."""

    def test_datetime_now(self) -> None:
        """Test current date and time."""
        self.assertTrue(
            (datetime_now() - datetime.now(tz=UTC)).total_seconds() < SECONDS,
        )
        tz = ZoneInfo('Asia/Jerusalem')
        self.assertEqual(datetime_now(tz).tzinfo, tz)

    def test_date_today(self) -> None:
        """Test current date."""
        self.assertEqual(date_today(), datetime.now(tz=UTC).date())
        tz = ZoneInfo('Asia/Jerusalem')
        self.assertEqual(date_today(tz), datetime.now(tz=tz).date())
