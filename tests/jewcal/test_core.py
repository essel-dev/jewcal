"""Unit tests for jewcal.core."""

from datetime import UTC, date, datetime
from doctest import NORMALIZE_WHITESPACE, DocTestSuite
from typing import no_type_check
from unittest import TestCase
from unittest.mock import Mock, patch
from zoneinfo import ZoneInfo

from src.jewcal import JewCal, Month
from src.jewcal.models.zmanim import Location


@no_type_check
# pylint: disable=unused-argument
def load_tests(loader, tests, ignore):  # noqa: ANN201, ANN001, ARG001
    """Run the doc tests in jewcal.core for documentation (tutorials).

    # noqa: DAR101 loader
    # noqa: DAR101 tests
    # noqa: DAR101 ignore
    # noqa: DAR201 return
    """
    tests.addTests(DocTestSuite('src.jewcal.core', optionflags=NORMALIZE_WHITESPACE))
    return tests


class JewCalTestCase(TestCase):
    """Unit tests for JewCal."""

    def setUp(self) -> None:
        """Initialize."""

    def tearDown(self) -> None:
        """Clean up after tests."""

    def test_no_shabbos_and_yomtov(self) -> None:
        """Create a new date."""
        gregorian_date = date(2022, 8, 14)

        # Diaspora
        jewcal = JewCal(gregorian_date)

        self.assertTrue(jewcal.diaspora)

        self.assertEqual(jewcal.jewish_date.gregorian_date, gregorian_date)

        self.assertIsNone(jewcal.events.shabbos)
        self.assertIsNone(jewcal.events.yomtov)
        self.assertIsNone(jewcal.events.action)

        # Israel
        jewcal = JewCal(gregorian_date, diaspora=False)

        self.assertEqual(jewcal.jewish_date.gregorian_date, gregorian_date)

        self.assertIsNone(jewcal.events.shabbos)
        self.assertIsNone(jewcal.events.yomtov)
        self.assertIsNone(jewcal.events.action)

    def test_jewcal_to_string(self) -> None:
        """Test `JewCal`-object to `str`."""
        # non-leap Jewish year
        jewcal = JewCal(date(2023, 3, 15))
        self.assertEqual(str(jewcal), '22 Adar 5783')

        # leap Jewish year
        jewcal = JewCal(date(2022, 4, 16))
        self.assertEqual(str(jewcal), '15 Nisan 5782: Shabbos, Pesach 1')

        jewcal = JewCal(date(2022, 2, 27))
        self.assertEqual(str(jewcal), '26 Adar 1 5782')

        jewcal = JewCal(date(2022, 3, 16))
        self.assertEqual(str(jewcal), '13 Adar 2 5782')

        jewcal = JewCal(date(2024, 2, 10))
        self.assertEqual(str(jewcal), '1 Adar 1 5784: Shabbos')

        jewcal = JewCal(date(2024, 3, 11))
        self.assertEqual(str(jewcal), '1 Adar 2 5784')

    def test_jewcal_to_repr(self) -> None:
        """Test `JewCal`-object to `repr`."""
        jewcal = JewCal(date(2022, 4, 16))
        self.assertEqual(
            repr(jewcal),
            (
                'JewCal(jewish_date=JewishDate(year=5782, month=1, day=15, '
                'gregorian_date=datetime.date(2022, 4, 16)), '
                "events=Events(shabbos='Shabbos', yomtov='Pesach 1', "
                "action=<Action.CANDLES: 'Candles'>), diaspora=True, zmanim=None)"
            ),
        )

        # Israel
        jewcal = JewCal(date(2022, 4, 16), diaspora=False)
        self.assertEqual(
            repr(jewcal),
            (
                'JewCal(jewish_date=JewishDate(year=5782, month=1, day=15, '
                'gregorian_date=datetime.date(2022, 4, 16)), '
                "events=Events(shabbos='Shabbos', yomtov='Pesach 1', "
                "action=<Action.HAVDALAH: 'Havdalah'>), diaspora=False, zmanim=None)"
            ),
        )

    def test_to_dict(self) -> None:
        """Test `JewCal.to_dict()` with and without a location."""
        self.assertEqual(
            JewCal(date(2024, 5, 31)).to_dict(),
            {
                'jewish_date': {
                    'year': 5784,
                    'month': 2,
                    'day': 23,
                    'month_name': 'Iyar',
                    'is_leap_year': True,
                    'gregorian_date': '2024-05-31',
                },
                'events': {
                    'shabbos': 'Erev Shabbos',
                    'yomtov': None,
                    'action': 'Candles',
                },
                'diaspora': True,
                'zmanim': None,
                'is_erev': True,
                'is_shabbos': False,
                'is_yomtov': False,
                'is_issur_melacha': False,
                'is_issur_melacha_now': None,
                'is_after_nightfall': None,
            },
        )

        location = Location(latitude=51.22047, longitude=4.40026)
        with_zmanim = JewCal(date(2024, 5, 31), location).to_dict()
        self.assertIsInstance(with_zmanim['zmanim'], dict)

    def test_events_methods_exists(self) -> None:
        """Test `Events` methods are accessible in `JewCal` class."""
        jewcal = JewCal()

        self.assertIsNotNone(jewcal.has_events())
        self.assertIsNotNone(jewcal.is_erev_shabbos())
        self.assertIsNotNone(jewcal.is_shabbos())
        self.assertIsNotNone(jewcal.is_erev_yomtov())
        self.assertIsNotNone(jewcal.is_yomtov())
        self.assertIsNotNone(jewcal.is_erev())
        self.assertIsNotNone(jewcal.is_issur_melacha())

    def test_zmanim_property_exists(self) -> None:
        """Test `Zmanim` property exists."""
        jewcal = JewCal()
        self.assertIsNone(jewcal.zmanim)

    def test_zmanim_init(self) -> None:
        """Test Zmanim init."""
        lat, lon = 51.22047, 4.40026  # Antwerp
        jewcal = JewCal(location=Location(latitude=lat, longitude=lon))
        self.assertIsNotNone(jewcal.zmanim)

    def test_zmanim_init_fail(self) -> None:
        """Zmanim should be `None` when no `Location` is given."""
        jewcal = JewCal()
        self.assertIsNone(jewcal.zmanim)

    @patch('src.jewcal.core.date_today', autospec=True)
    @patch('src.jewcal.core.Zmanim.is_now_after_nightfall', autospec=True)
    def test_is_now_after_nightfall_true(
        self,
        mock_zmanim: Mock,
        mock_today: Mock,
    ) -> None:
        """Test Gregorian date should be next day."""
        lat, lon = 51.22047, 4.40026  # Antwerp
        location = Location(latitude=lat, longitude=lon)

        date_ = date(2024, 5, 31)
        mock_today.return_value = date_
        mock_zmanim.return_value = True
        jewcal = JewCal(location=location)
        self.assertEqual(jewcal.jewish_date.gregorian_date, date(2024, 6, 1))

    @patch('src.jewcal.core.date_today', autospec=True)
    @patch('src.jewcal.core.Zmanim.is_now_after_nightfall', autospec=True)
    def test_explicit_gregorian_date_ignores_nightfall(
        self,
        mock_zmanim: Mock,
        mock_today: Mock,
    ) -> None:
        """Explicit gregorian_date stays on that date even after nightfall."""
        lat, lon = 51.22047, 4.40026  # Antwerp
        location = Location(latitude=lat, longitude=lon)

        date_ = date(2024, 5, 31)
        mock_today.return_value = date_
        mock_zmanim.return_value = True
        jewcal = JewCal(date_, location)
        self.assertEqual(jewcal.jewish_date.gregorian_date, date_)

    @patch('src.jewcal.core.date_today', autospec=True)
    @patch('src.jewcal.core.Zmanim.is_now_after_nightfall', autospec=True)
    def test_is_now_after_nightfall_false(
        self,
        mock_zmanim: Mock,
        mock_today: Mock,
    ) -> None:
        """Test Gregorian date remains the same."""
        lat, lon = 51.22047, 4.40026  # Antwerp
        location = Location(latitude=lat, longitude=lon)

        date_ = date(2024, 5, 31)
        mock_today.return_value = date_
        mock_zmanim.return_value = False
        jewcal = JewCal(date_, location)
        self.assertEqual(jewcal.jewish_date.gregorian_date, date_)

    def test_hadlokas_haneiros_is_set(self) -> None:
        """Test Hadlokas Haneiros is set."""
        lat, lon = 51.22047, 4.40026  # Antwerp
        location = Location(latitude=lat, longitude=lon)

        date_ = date(2024, 5, 31)  # erev shabbos
        jewcal = JewCal(date_, location)
        if not jewcal.zmanim:
            raise TypeError
        self.assertIsNotNone(jewcal.zmanim.hadlokas_haneiros)

    @patch('src.jewcal.models.zmanim.datetime_now', autospec=True)
    @patch('src.jewcal.models.zmanim.date_today', autospec=True)
    @patch('src.jewcal.core.date_today', autospec=True)
    def test_hadlokas_haneiros_is_set_and_after_nightfall(
        self,
        mock_core_today: Mock,
        mock_today: Mock,
        mock_now: Mock,
    ) -> None:
        """Test has Hadlokas Haneiros, is after nightfall, has next Gregorian date."""
        lat, lon = 51.22047, 4.40026  # Antwerp
        location = Location(latitude=lat, longitude=lon)

        date_ = date(2024, 7, 25)  # Thursday
        now_ = datetime(2024, 7, 25, 23, 42, tzinfo=UTC)  # after nightfall
        mock_core_today.return_value = date_
        mock_today.return_value = date_
        mock_now.return_value = now_
        jewcal = JewCal(location=location)
        if not jewcal.zmanim:
            raise TypeError

        self.assertIsNotNone(jewcal.zmanim.hadlokas_haneiros)

    def test_hadlokas_haneiros_is_set_second_day_yom_tov(self) -> None:
        """Test has Hadlokas Haneiros for second day of Yom Tov."""
        lat, lon = 51.22047, 4.40026  # Antwerp
        location = Location(latitude=lat, longitude=lon)

        date_ = date(2024, 6, 11)  # Erev Shavuos
        jewcal = JewCal(date_, location)
        if not jewcal.zmanim:
            raise TypeError
        self.assertIsNotNone(jewcal.zmanim.hadlokas_haneiros)

        date_ = date(2024, 6, 12)  # Shavuos 1
        jewcal = JewCal(date_, location)
        if not jewcal.zmanim:
            raise TypeError
        self.assertIsNotNone(jewcal.zmanim.hadlokas_haneiros)

        date_ = date(2024, 6, 13)  # Shavuos 2
        jewcal = JewCal(date_, location)
        if not jewcal.zmanim:
            raise TypeError
        self.assertIsNone(jewcal.zmanim.hadlokas_haneiros)

        date_ = date(2024, 6, 14)  # Erev Shabbos
        jewcal = JewCal(date_, location)
        if not jewcal.zmanim:
            raise TypeError
        self.assertIsNotNone(jewcal.zmanim.hadlokas_haneiros)

        date_ = date(2024, 6, 15)  # Shabbos
        jewcal = JewCal(date_, location)
        if not jewcal.zmanim:
            raise TypeError
        self.assertIsNone(jewcal.zmanim.hadlokas_haneiros)

    def test_hadlokas_haneiros_is_not_set(self) -> None:
        """Test Hadlokas Haneiros is not set."""
        lat, lon = 51.22047, 4.40026  # Antwerp
        location = Location(latitude=lat, longitude=lon)

        date_ = date(2024, 6, 1)  # shabbos
        jewcal = JewCal(date_, location)
        if not jewcal.zmanim:
            raise TypeError
        self.assertIsNone(jewcal.zmanim.hadlokas_haneiros)

        date_ = date(2024, 6, 2)  # sunday
        jewcal = JewCal(date_, location)
        if not jewcal.zmanim:
            raise TypeError
        self.assertIsNone(jewcal.zmanim.hadlokas_haneiros)

    @patch('src.jewcal.models.zmanim.datetime_now', autospec=True)
    @patch('src.jewcal.models.zmanim.date_today', autospec=True)
    @patch('src.jewcal.core.date_today', autospec=True)
    def test_americas_timezone_nightfall_rollover(
        self,
        mock_core_today: Mock,
        mock_today: Mock,
        mock_now: Mock,
    ) -> None:
        """Test evening date rollover in US timezone when UTC already crossed 00:00."""
        ny_tz = ZoneInfo('America/New_York')
        ny = Location(latitude=40.7128, longitude=-74.0060, timezone=ny_tz)
        friday = date(2024, 5, 31)
        mock_core_today.return_value = friday
        mock_today.return_value = friday

        # 20:30 EDT Friday (00:30 UTC Saturday) — after sunset, before NY nightfall
        mock_now.return_value = datetime(2024, 5, 31, 20, 30, tzinfo=ny_tz)
        before_tzeis = JewCal(location=ny)
        self.assertEqual(before_tzeis.jewish_date.gregorian_date, friday)
        self.assertTrue(before_tzeis.is_erev_shabbos())

        # 21:30 EDT Friday (01:30 UTC Saturday) — after NY nightfall (~21:10 EDT)
        mock_now.return_value = datetime(2024, 5, 31, 21, 30, tzinfo=ny_tz)
        after_tzeis = JewCal(location=ny)
        self.assertEqual(after_tzeis.jewish_date.gregorian_date, date(2024, 6, 1))
        self.assertTrue(after_tzeis.is_shabbos())

    @patch('src.jewcal.core.datetime_now', autospec=True)
    def test_is_issur_melacha_now(self, mock_now: Mock) -> None:
        """Test `is_issur_melacha_now` before/after candles, plag, and on Shabbos."""
        # Without location: matches is_issur_melacha()
        self.assertFalse(JewCal(date(2024, 5, 31)).is_issur_melacha_now())
        self.assertTrue(JewCal(date(2024, 6, 1)).is_issur_melacha_now())

        # Erev Shabbos in Antwerp: plag ~18:06 UTC, candles ~19:29 UTC, tzeis ~20:58 UTC
        antwerp = Location(latitude=51.22047, longitude=4.40026)
        erev = JewCal(date(2024, 5, 31), location=antwerp)

        # Before plag (17:00 UTC)
        mock_now.return_value = datetime(2024, 5, 31, 17, 0, tzinfo=UTC)
        self.assertFalse(erev.is_issur_melacha_now())
        self.assertFalse(erev.is_issur_melacha_now(start_at_plag=True))

        # Between plag and candles (18:30 UTC)
        mock_now.return_value = datetime(2024, 5, 31, 18, 30, tzinfo=UTC)
        self.assertFalse(erev.is_issur_melacha_now())
        self.assertTrue(erev.is_issur_melacha_now(start_at_plag=True))

        # Between candles and tzeis (20:00 UTC)
        mock_now.return_value = datetime(2024, 5, 31, 20, 0, tzinfo=UTC)
        self.assertTrue(erev.is_issur_melacha_now())
        self.assertTrue(erev.is_issur_melacha_now(start_at_plag=True))

    def test_from_jewish_date(self) -> None:
        """Test creating `JewCal` from a Jewish date (int or `Month` enum)."""
        pesach = JewCal.from_jewish_date(5782, 1, 15)
        self.assertEqual(pesach.jewish_date.gregorian_date, date(2022, 4, 16))
        self.assertTrue(pesach.is_yomtov())

        # Leap year Adar 1 via Month.ADAR_1 and Adar 2 via Month.ADAR_2
        adar_1 = JewCal.from_jewish_date(5784, Month.ADAR_1, 1)
        self.assertEqual(adar_1.jewish_date.gregorian_date, date(2024, 2, 10))
        self.assertEqual(adar_1.jewish_date.month_name, 'Adar 1')

        adar_2 = JewCal.from_jewish_date(5784, Month.ADAR_2, 1, diaspora=False)
        self.assertEqual(adar_2.jewish_date.gregorian_date, date(2024, 3, 11))
        self.assertFalse(adar_2.diaspora)

        # Validation errors: Adar 1/2 in non-leap year, day 30 in 29-day month
        with self.assertRaisesRegex(ValueError, 'Invalid month Adar 1 for year 5783'):
            JewCal.from_jewish_date(5783, Month.ADAR_1, 1)
        with self.assertRaisesRegex(ValueError, 'Invalid month Adar 2 for year 5783'):
            JewCal.from_jewish_date(5783, Month.ADAR_2, 1)
        with self.assertRaisesRegex(ValueError, 'Invalid day 30 for Tevet 5784'):
            JewCal.from_jewish_date(5784, 10, 30)
        with self.assertRaisesRegex(
            ValueError,
            r'Invalid year 3761: must be 3762 or later',
        ):
            JewCal.from_jewish_date(3761, 7, 1)


class JewCalStatusTestCase(TestCase):
    """Test status helpers and `to_dict()` status flags on `JewCal`."""

    @patch('src.jewcal.models.zmanim.datetime_now', autospec=True)
    @patch('src.jewcal.models.zmanim.date_today', autospec=True)
    @patch('src.jewcal.core.date_today', autospec=True)
    def test_is_after_nightfall(
        self,
        mock_core_today: Mock,
        mock_zmanim_today: Mock,
        mock_now: Mock,
    ) -> None:
        """Test `is_after_nightfall` for live vs explicit dates and without location."""
        antwerp = Location(latitude=51.22047, longitude=4.40026)
        friday = date(2024, 5, 31)
        mock_core_today.return_value = friday
        mock_zmanim_today.return_value = friday

        # Without location or with explicit date: always False
        self.assertFalse(JewCal().is_after_nightfall())
        self.assertFalse(JewCal(friday, location=antwerp).is_after_nightfall())

        # Before nightfall (17:00 UTC on 2024-05-31; tzeis ~20:58 UTC)
        mock_now.return_value = datetime(2024, 5, 31, 17, 0, tzinfo=UTC)
        before = JewCal(location=antwerp)
        self.assertFalse(before.is_after_nightfall())
        self.assertEqual(before.jewish_date.gregorian_date, friday)

        # After nightfall (23:30 UTC on 2024-05-31) -> rolls over to 2024-06-01
        mock_now.return_value = datetime(2024, 5, 31, 23, 30, tzinfo=UTC)
        after = JewCal(location=antwerp)
        self.assertTrue(after.is_after_nightfall())
        self.assertEqual(after.jewish_date.gregorian_date, date(2024, 6, 1))

    @patch('src.jewcal.models.zmanim.datetime_now', autospec=True)
    @patch('src.jewcal.core.datetime_now', autospec=True)
    @patch('src.jewcal.models.zmanim.date_today', autospec=True)
    @patch('src.jewcal.core.date_today', autospec=True)
    def test_to_dict_status(
        self,
        mock_core_today: Mock,
        mock_zmanim_today: Mock,
        mock_core_now: Mock,
        mock_zmanim_now: Mock,
    ) -> None:
        """Test `to_dict()` status flags for explicit and live dates."""
        antwerp = Location(latitude=51.22047, longitude=4.40026)
        friday = date(2024, 5, 31)
        mock_core_today.return_value = friday
        mock_zmanim_today.return_value = friday

        # Explicit date: live-only fields are None
        explicit = JewCal(friday, location=antwerp)
        explicit_status = explicit.to_dict()
        self.assertTrue(explicit_status['is_erev'])
        self.assertFalse(explicit_status['is_shabbos'])
        self.assertFalse(explicit_status['is_yomtov'])
        self.assertFalse(explicit_status['is_issur_melacha'])
        self.assertIsNone(explicit_status['is_issur_melacha_now'])
        self.assertIsNone(explicit_status['is_after_nightfall'])

        # Live date with location after nightfall -> rolled over to Shabbos
        after_tzeis = datetime(2024, 5, 31, 23, 30, tzinfo=UTC)
        mock_zmanim_now.return_value = after_tzeis
        mock_core_now.return_value = after_tzeis
        live = JewCal(location=antwerp)
        live_status = live.to_dict()
        self.assertFalse(live_status['is_erev'])
        self.assertTrue(live_status['is_shabbos'])
        self.assertFalse(live_status['is_yomtov'])
        self.assertTrue(live_status['is_issur_melacha'])
        self.assertTrue(live_status['is_issur_melacha_now'])
        self.assertTrue(live_status['is_after_nightfall'])
