"""Unittests for jewcal.__main__."""

import json
import sys
from datetime import UTC, date, datetime
from io import StringIO
from unittest import TestCase
from unittest.mock import Mock, patch

from src.jewcal.__main__ import main


class MainTestCase(TestCase):
    """Unittests for __main__."""

    def test_main_default(self) -> None:
        """Test main() with no arguments."""
        with patch.object(sys, 'stdout', StringIO()) as output:
            main([])

        text = output.getvalue()
        self.assertIn('Events:', text)
        self.assertIn('Issur Melacha:', text)

    def test_main_date_and_json(self) -> None:
        """Test --date and --json flags."""
        with patch.object(sys, 'stdout', StringIO()) as output:
            main(['--date', '2024-05-31', '--json'])

        data = json.loads(output.getvalue())
        self.assertEqual(data['jewish_date']['year'], 5784)
        self.assertEqual(data['jewish_date']['month_name'], 'Iyar')
        self.assertEqual(data['jewish_date']['day'], 23)
        self.assertEqual(data['events']['shabbos'], 'Erev Shabbos')
        self.assertTrue(data['diaspora'])
        self.assertIsNone(data['zmanim'])

    def test_main_jewish_date_and_israel(self) -> None:
        """Test --jewish-date and --israel flags."""
        with patch.object(sys, 'stdout', StringIO()) as output:
            main(['--jewish-date', '5782-1-15', '--israel'])

        text = output.getvalue()
        self.assertIn('15 Nisan 5782 (Sat, 2022-04-16)', text)
        self.assertIn('Events: Shabbos, Pesach 1 (Havdalah)', text)
        self.assertIn('Issur Melacha: Yes', text)

    def test_main_location_and_timezone_text(self) -> None:
        """Test --lat, --lon, and --tz human-readable zmanim output."""
        with patch.object(sys, 'stdout', StringIO()) as output:
            main(
                [
                    '--date',
                    '2024-05-31',
                    '--israel',
                    '--lat',
                    '31.76904',
                    '--lon',
                    '35.21633',
                    '--tz',
                    'Asia/Jerusalem',
                ],
            )

        text = output.getvalue()
        self.assertIn('23 Iyar 5784 (Fri, 2024-05-31)', text)
        self.assertIn('Events: Erev Shabbos (Candles)', text)
        self.assertIn('Hadlokas Haneiros:', text)
        self.assertIn('IDT', text)

    def test_main_location_and_timezone_json(self) -> None:
        """Test --lat, --lon, --tz, and --json flags."""
        with patch.object(sys, 'stdout', StringIO()) as output:
            main(
                [
                    '--date',
                    '2024-05-31',
                    '--israel',
                    '--lat',
                    '31.76904',
                    '--lon',
                    '35.21633',
                    '--tz',
                    'Asia/Jerusalem',
                    '--json',
                ],
            )

        data = json.loads(output.getvalue())
        self.assertFalse(data['diaspora'])
        self.assertIsNotNone(data['zmanim'])
        self.assertIn('+03:00', data['zmanim']['sunset'])

    def test_main_lat_without_lon_errors(self) -> None:
        """Test providing --lat without --lon exits with error."""
        with (
            patch.object(sys, 'stderr', StringIO()) as err,
            self.assertRaises(SystemExit) as ctx,
        ):
            main(['--lat', '31.76904'])

        self.assertEqual(ctx.exception.code, 2)
        self.assertIn('--lat and --lon must be provided together', err.getvalue())

    def test_main_tz_without_location_errors(self) -> None:
        """Test providing --tz without --lat/--lon exits with error."""
        with (
            patch.object(sys, 'stderr', StringIO()) as err,
            self.assertRaises(SystemExit) as ctx,
        ):
            main(['--tz', 'Asia/Jerusalem'])

        self.assertEqual(ctx.exception.code, 2)
        self.assertIn('--tz requires --lat and --lon', err.getvalue())

    def test_main_invalid_timezone_errors(self) -> None:
        """Test invalid --tz exits with a clean CLI error."""
        with (
            patch.object(sys, 'stderr', StringIO()) as err,
            self.assertRaises(SystemExit) as ctx,
        ):
            main(['--lat', '31.76904', '--lon', '35.21633', '--tz', 'IDT'])

        self.assertEqual(ctx.exception.code, 2)
        self.assertIn("Invalid timezone: 'IDT'", err.getvalue())

    def test_main_invalid_jewish_date_format(self) -> None:
        """Test malformed --jewish-date exits with error."""
        with (
            patch.object(sys, 'stderr', StringIO()) as err,
            self.assertRaises(SystemExit) as ctx,
        ):
            main(['--jewish-date', '5782-1'])

        self.assertEqual(ctx.exception.code, 2)
        self.assertIn('Invalid Jewish date format', err.getvalue())

    def test_main_invalid_jewish_date_value(self) -> None:
        """Test out-of-range --jewish-date exits with error."""
        with (
            patch.object(sys, 'stderr', StringIO()) as err,
            self.assertRaises(SystemExit) as ctx,
        ):
            main(['--jewish-date', '5783-13-1'])

        self.assertEqual(ctx.exception.code, 2)
        self.assertIn('Invalid month 13', err.getvalue())

    @patch('jewcal.models.zmanim.datetime_now', autospec=True)
    @patch('jewcal.core.datetime_now', autospec=True)
    @patch('jewcal.models.zmanim.date_today', autospec=True)
    @patch('jewcal.core.date_today', autospec=True)
    def test_main_live_after_nightfall_and_issur_now(
        self,
        mock_core_today: Mock,
        mock_zmanim_today: Mock,
        mock_core_now: Mock,
        mock_zmanim_now: Mock,
    ) -> None:
        """Test CLI output for Erev Shabbos after candles and after nightfall."""
        friday = date(2024, 5, 31)
        mock_core_today.return_value = friday
        mock_zmanim_today.return_value = friday

        # Antwerp Erev Shabbos: candles ~19:29 UTC, tzeis ~20:58 UTC
        after_candles = datetime(2024, 5, 31, 20, 0, tzinfo=UTC)
        mock_core_now.return_value = after_candles
        mock_zmanim_now.return_value = after_candles
        with patch.object(sys, 'stdout', StringIO()) as output:
            main(['--lat', '51.22047', '--lon', '4.40026'])
        text = output.getvalue()
        self.assertIn('Issur Melacha: Yes (now)', text)
        self.assertNotIn('after nightfall', text)

        # After nightfall -> rolled over to Shabbos
        after_tzeis = datetime(2024, 5, 31, 23, 30, tzinfo=UTC)
        mock_core_now.return_value = after_tzeis
        mock_zmanim_now.return_value = after_tzeis
        with patch.object(sys, 'stdout', StringIO()) as output:
            main(['--lat', '51.22047', '--lon', '4.40026'])
        text = output.getvalue()
        self.assertIn('(Sat, 2024-06-01, after nightfall)', text)
        self.assertIn('Issur Melacha: Yes\n', text)

    def test_main_polar_day_errors(self) -> None:
        """Test polar day location exits with a clean CLI error."""
        with (
            patch.object(sys, 'stderr', StringIO()) as err,
            self.assertRaises(SystemExit) as ctx,
        ):
            main(
                [
                    '--lat',
                    '78.22',
                    '--lon',
                    '15.65',
                    '--tz',
                    'Arctic/Longyearbyen',
                    '--date',
                    '2026-06-21',
                ]
            )

        self.assertEqual(ctx.exception.code, 2)
        self.assertIn('Cannot calculate sunrise/sunset', err.getvalue())

    def test_main_custom_hadlokas_and_tzeis_minutes(self) -> None:
        """Test --hadlokas-minutes and --tzeis-minutes flags."""
        with patch.object(sys, 'stdout', StringIO()) as output:
            main(
                [
                    '--date',
                    '2024-05-31',
                    '--israel',
                    '--lat',
                    '31.76904',
                    '--lon',
                    '35.21633',
                    '--tz',
                    'Asia/Jerusalem',
                    '--hadlokas-minutes',
                    '40',
                    '--tzeis-minutes',
                    '50',
                    '--use-tzeis-minutes',
                ]
            )
        text = output.getvalue()
        self.assertIn('Hadlokas Haneiros: 18:59 IDT', text)
        self.assertIn('Tzeis (50m):       20:29 IDT', text)

        with (
            patch.object(sys, 'stderr', StringIO()) as err,
            self.assertRaises(SystemExit) as ctx,
        ):
            main(['--use-tzeis-minutes'])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn('--use-tzeis-minutes requires --lat and --lon', err.getvalue())

        with (
            patch.object(sys, 'stderr', StringIO()) as err,
            self.assertRaises(SystemExit) as ctx,
        ):
            main(['--lat', '31.76904', '--lon', '35.21633', '--hadlokas-minutes', '-1'])
        self.assertEqual(ctx.exception.code, 2)
        self.assertIn('Invalid hadlokas_haneiros_minutes', err.getvalue())
