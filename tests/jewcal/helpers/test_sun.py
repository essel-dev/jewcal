"""Unit tests for jewcal.helpers.sun."""

from datetime import UTC, date, datetime
from unittest import TestCase

from src.jewcal.helpers.sun import Sun, SunEvent


class SunTestCase(TestCase):
    """Unit tests for sun."""

    def test_init(self) -> None:
        """Test init."""
        lat, lon = 51.22047, 4.40026

        expected_sunrise = datetime(2024, 5, 31, 3, 33, 11, 506283, tzinfo=UTC)
        expected_sunset = datetime(2024, 5, 31, 19, 47, 48, 504226, tzinfo=UTC)

        sun = Sun(date(2024, 5, 31), lat, lon)

        self.assertEqual(expected_sunrise, sun.sunrise)
        self.assertEqual(expected_sunset, sun.sunset)

    def test_polar_night(self) -> None:
        """Report the date when sunrise and sunset are unavailable."""
        with self.assertRaisesRegex(ValueError, 'Sunrise or sunset.*2026-12-21'):
            Sun(date(2026, 12, 21), 78.22, 15.65)

    def test_deg_below_horizon(self) -> None:
        """Test the sun at degrees below the horizon."""
        expected_tzeis_hakochavim = datetime(
            2024,
            6,
            1,
            18,
            39,
            42,
            429379,
            tzinfo=UTC,
        )

        lat, lon = 51.22047, 4.40026
        sun = Sun(date(2024, 6, 1), lat, lon)

        self.assertEqual(
            expected_tzeis_hakochavim,
            sun.deg_below_horizon(8.5, SunEvent.SET),
        )
