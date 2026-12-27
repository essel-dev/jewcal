"""Unit tests for jewcal.models.zmanim."""

from datetime import UTC, date, datetime, timedelta, timezone
from unittest import TestCase
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from src.jewcal.models.zmanim import Location, Zmanim


class LocationTestCase(TestCase):
    """Unit tests for Location."""

    def test_default_timezone(self) -> None:
        """Default timezone resolves to UTC."""
        location = Location(latitude=51.22047, longitude=4.40026)
        self.assertEqual(location.tzinfo, UTC)

    def test_timezone_string(self) -> None:
        """IANA timezone string resolves to a ZoneInfo instance."""
        location = Location(
            latitude=40.7128,
            longitude=-74.0060,
            timezone='America/New_York',
        )
        self.assertEqual(location.tzinfo, ZoneInfo('America/New_York'))

    def test_timezone_tzinfo_instance(self) -> None:
        """Passing a tzinfo instance keeps it as-is."""
        jerusalem_tz = ZoneInfo('Asia/Jerusalem')
        location = Location(
            latitude=31.76904,
            longitude=35.21633,
            timezone=jerusalem_tz,
        )
        self.assertIs(location.tzinfo, jerusalem_tz)

        fixed_tz = timezone(timedelta(hours=2))
        fixed_location = Location(
            latitude=31.76904,
            longitude=35.21633,
            timezone=fixed_tz,
        )
        self.assertIs(fixed_location.tzinfo, fixed_tz)

    def test_invalid_timezone_string(self) -> None:
        """Invalid IANA timezone string raises ZoneInfoNotFoundError."""
        with self.assertRaises(ZoneInfoNotFoundError):
            Location(latitude=40.7128, longitude=-74.0060, timezone='Invalid/Zone')


class ZmanimTestCase(TestCase):
    """Unit tests for Zmanim."""

    def test_to_dict(self) -> None:
        """Test to_dict."""
        expected_keys = [
            'sunrise',
            'sunset',
            'plag_hamincha',
            'hadlokas_haneiros',
            'tzeis_hakochavim',
            'tzeis_minutes',
        ]

        lat, lon = 51.22047, 4.40026
        location = Location(latitude=lat, longitude=lon)
        zmanim = Zmanim(date(2024, 5, 31), location)

        self.assertEqual(sorted(zmanim.to_dict().keys()), sorted(expected_keys))

    def test_set_zmanim(self) -> None:
        """Test Zmanim.

        Raises:
            TypeError: If Zmanim is `None`
        """
        # Antwerp
        lat, lon = 51.22047, 4.40026
        location = Location(latitude=lat, longitude=lon)

        # erev shabbos
        expected_plag = datetime(2024, 5, 31, 18, 6, 17, 150275, tzinfo=UTC)
        expected_neiros = datetime(2024, 5, 31, 19, 29, 48, 504226, tzinfo=UTC)
        erev_shabbos = Zmanim(date(2024, 5, 31), location, set_hadlokas_haneiros=True)
        self.assertEqual(expected_plag, erev_shabbos.plag_hamincha)
        self.assertEqual(expected_neiros, erev_shabbos.hadlokas_haneiros)

        # motse shabbos
        expected_kochavim = datetime(
            2024,
            6,
            1,
            20,
            59,
            43,
            842312,
            tzinfo=UTC,
        )
        expected_minutes = datetime(2024, 6, 1, 21, 0, 52, 414259, tzinfo=UTC)
        shabbos = Zmanim(date(2024, 6, 1), location)
        self.assertEqual(expected_kochavim, shabbos.tzeis_hakochavim)
        self.assertEqual(expected_minutes, shabbos.tzeis_minutes)

        # Jerushalayim
        lat, lon = 31.76904, 35.21633

        location = Location(
            latitude=lat,
            longitude=lon,
            hadlokas_haneiros_minutes=40,
        )

        # erev shabbos
        expected_plag = datetime(2024, 6, 21, 15, 18, 44, 74017, tzinfo=UTC)
        expected_neiros = datetime(2024, 6, 21, 16, 7, 36, 170118, tzinfo=UTC)
        erev_shabbos = Zmanim(date(2024, 6, 21), location, set_hadlokas_haneiros=True)
        self.assertEqual(expected_plag, erev_shabbos.plag_hamincha)
        self.assertEqual(expected_neiros, erev_shabbos.hadlokas_haneiros)

        # motse shabbos
        expected_kochavim = datetime(
            2024,
            6,
            22,
            17,
            30,
            31,
            678394,
            tzinfo=UTC,
        )
        expected_minutes = datetime(
            2024,
            6,
            22,
            17,
            59,
            47,
            450800,
            tzinfo=UTC,
        )
        shabbos = Zmanim(date(2024, 6, 22), location)
        self.assertEqual(expected_kochavim, shabbos.tzeis_hakochavim)
        self.assertEqual(expected_minutes, shabbos.tzeis_minutes)

    @patch('src.jewcal.models.zmanim.datetime_now', autospec=True)
    @patch('src.jewcal.models.zmanim.date_today', autospec=True)
    def test_is_now_after_nightfall_true(
        self,
        mock_today: Mock,
        mock_now: Mock,
    ) -> None:
        """Test now is after nightfall."""
        lat, lon = 51.22047, 4.40026  # Antwerp
        location = Location(latitude=lat, longitude=lon)

        mock_today.return_value = date(2024, 5, 31)
        mock_now.return_value = datetime(2024, 5, 31, 23, 30, 0, tzinfo=UTC)
        zmanim = Zmanim(date(2024, 5, 31), location)
        self.assertTrue(
            zmanim.is_now_after_nightfall(
                use_tzeis_hakochavim=location.use_tzeis_hakochavim,
            ),
        )

    @patch('src.jewcal.models.zmanim.datetime_now', autospec=True)
    @patch('src.jewcal.models.zmanim.date_today', autospec=True)
    def test_is_now_after_nightfall_false(
        self,
        mock_today: Mock,
        mock_now: Mock,
    ) -> None:
        """Test now is not after nightfall."""
        lat, lon = 51.22047, 4.40026  # Antwerp
        location = Location(latitude=lat, longitude=lon)

        mock_today.return_value = date(2024, 5, 31)
        mock_now.return_value = datetime(2024, 5, 31, 13, 30, 0, tzinfo=UTC)
        zmanim = Zmanim(date(2024, 5, 31), location)
        self.assertFalse(
            zmanim.is_now_after_nightfall(
                use_tzeis_hakochavim=location.use_tzeis_hakochavim,
            ),
        )

    def test_timezone_string_and_zoneinfo(self) -> None:
        """Test Location with IANA timezone string and ZoneInfo (e.g. Americas)."""
        ny = Location(
            latitude=40.7128,
            longitude=-74.0060,
            timezone='America/New_York',
        )
        self.assertEqual(ny.tzinfo, ZoneInfo('America/New_York'))

        zmanim = Zmanim(date(2024, 5, 31), ny, set_hadlokas_haneiros=True)
        self.assertEqual(zmanim.sunrise.tzinfo, ZoneInfo('America/New_York'))
        self.assertGreater(zmanim.sunset, zmanim.sunrise)
        self.assertGreater(zmanim.plag_hamincha, zmanim.sunrise)
        self.assertLess(zmanim.plag_hamincha, zmanim.sunset)
        self.assertTrue(str(zmanim.to_dict()['sunset']).endswith('-04:00'))

        with self.assertRaises(ZoneInfoNotFoundError):
            Location(latitude=40.7128, longitude=-74.0060, timezone='Invalid/Zone')

    def test_tzeis_property(self) -> None:
        """Test `Zmanim.tzeis` selects stars or minutes from `Location`."""
        lat, lon = 51.22047, 4.40026

        loc_stars = Location(latitude=lat, longitude=lon, use_tzeis_hakochavim=True)
        zmanim_stars = Zmanim(date(2024, 6, 1), loc_stars)
        self.assertEqual(zmanim_stars.tzeis, zmanim_stars.tzeis_hakochavim)

        loc_mins = Location(latitude=lat, longitude=lon, use_tzeis_hakochavim=False)
        zmanim_mins = Zmanim(date(2024, 6, 1), loc_mins)
        self.assertEqual(zmanim_mins.tzeis, zmanim_mins.tzeis_minutes)
