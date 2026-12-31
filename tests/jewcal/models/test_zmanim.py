"""Unit tests for jewcal.models.zmanim."""

from dataclasses import FrozenInstanceError
from datetime import UTC, date, datetime, timedelta, timezone
from functools import lru_cache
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

    def test_invalid_latitude(self) -> None:
        """Out-of-range or non-finite latitude raises ValueError."""
        for bad_lat in (-90.1, 90.1, float('nan'), float('inf'), float('-inf')):
            with (
                self.subTest(latitude=bad_lat),
                self.assertRaisesRegex(ValueError, 'Invalid latitude'),
            ):
                Location(latitude=bad_lat, longitude=0.0)

    def test_invalid_longitude(self) -> None:
        """Out-of-range or non-finite longitude raises ValueError."""
        for bad_lon in (-180.1, 180.1, float('nan'), float('inf'), float('-inf')):
            with (
                self.subTest(longitude=bad_lon),
                self.assertRaisesRegex(ValueError, 'Invalid longitude'),
            ):
                Location(latitude=0.0, longitude=bad_lon)

    def test_boundary_coordinates(self) -> None:
        """Boundary latitude (-90/90) and longitude (-180/180) are accepted."""
        for lat, lon in ((-90, -180), (-90, 180), (90, -180), (90, 180)):
            with self.subTest(latitude=lat, longitude=lon):
                loc = Location(latitude=lat, longitude=lon)
                self.assertEqual(loc.latitude, lat)
                self.assertEqual(loc.longitude, lon)

    def test_invalid_minutes(self) -> None:
        """Negative hadlokas_haneiros_minutes or tzeis_minutes raise ValueError."""
        with self.assertRaisesRegex(ValueError, 'Invalid hadlokas_haneiros_minutes'):
            Location(
                latitude=31.76904,
                longitude=35.21633,
                hadlokas_haneiros_minutes=-1,
            )
        with self.assertRaisesRegex(ValueError, 'Invalid tzeis_minutes'):
            Location(latitude=31.76904, longitude=35.21633, tzeis_minutes=-1)

    def test_zero_minutes_allowed(self) -> None:
        """Zero minutes for candle lighting and tzeis are accepted."""
        loc = Location(
            latitude=31.76904,
            longitude=35.21633,
            hadlokas_haneiros_minutes=0,
            tzeis_minutes=0,
        )
        self.assertEqual(loc.hadlokas_haneiros_minutes, 0)
        self.assertEqual(loc.tzeis_minutes, 0)

    def test_hashable_and_frozen(self) -> None:
        """Location is immutable, hashable, and works with lru_cache."""
        loc_a = Location(
            latitude=31.76904, longitude=35.21633, timezone='Asia/Jerusalem'
        )
        loc_b = Location(
            latitude=31.76904, longitude=35.21633, timezone='Asia/Jerusalem'
        )
        self.assertEqual(loc_a, loc_b)
        self.assertEqual(hash(loc_a), hash(loc_b))
        self.assertEqual(len({loc_a, loc_b}), 1)

        with self.assertRaises(FrozenInstanceError):
            loc_a.latitude = 0.0  # type: ignore[misc]

        calls = 0

        @lru_cache(maxsize=4)
        def cached_lat(loc: Location) -> float:
            nonlocal calls
            calls += 1
            return loc.latitude

        self.assertEqual(cached_lat(loc_a), 31.76904)
        self.assertEqual(cached_lat(loc_b), 31.76904)
        self.assertEqual(calls, 1)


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
        self.assertTrue(zmanim.is_now_after_nightfall())
        self.assertTrue(
            zmanim.is_now_after_nightfall(
                use_tzeis_hakochavim=location.use_tzeis_hakochavim,
            ),
        )
        self.assertTrue(zmanim.is_now_after_nightfall(use_tzeis_hakochavim=False))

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

    def test_high_latitude_summer(self) -> None:
        """High latitudes with sunrise/sunset but no -8.5 deg tzeis work cleanly."""
        solstice = date(2026, 6, 21)

        # Oslo: sunrise & sunset exist, but sun never reaches -8.5 deg
        oslo_mins = Location(
            latitude=59.91,
            longitude=10.75,
            timezone='Europe/Oslo',
            use_tzeis_hakochavim=False,
        )
        zmanim = Zmanim(solstice, oslo_mins, set_hadlokas_haneiros=True)
        self.assertIsNone(zmanim.tzeis_hakochavim)
        self.assertEqual(zmanim.tzeis, zmanim.tzeis_minutes)
        self.assertIsNone(zmanim.to_dict()['tzeis_hakochavim'])
        self.assertIsNotNone(zmanim.hadlokas_haneiros)

        # Oslo with use_tzeis_hakochavim=True falls back to tzeis_minutes
        oslo_stars = Location(
            latitude=59.91,
            longitude=10.75,
            timezone='Europe/Oslo',
            use_tzeis_hakochavim=True,
        )
        zmanim_stars = Zmanim(solstice, oslo_stars)
        self.assertIsNone(zmanim_stars.tzeis_hakochavim)
        self.assertEqual(zmanim_stars.tzeis, zmanim_stars.tzeis_minutes)

        # Longyearbyen (polar day): no sunrise/sunset -> clear ValueError
        longyearbyen = Location(
            latitude=78.22,
            longitude=15.65,
            timezone='Arctic/Longyearbyen',
            use_tzeis_hakochavim=False,
        )
        with self.assertRaisesRegex(ValueError, 'Cannot calculate sunrise/sunset'):
            Zmanim(solstice, longyearbyen)
