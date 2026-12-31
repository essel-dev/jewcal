"""JewCal CLI entry point.

This script can be invoked from the command line:
    `jewcal`
"""

import argparse
import json
from collections.abc import Sequence
from datetime import date
from importlib.metadata import version
from zoneinfo import ZoneInfoNotFoundError

from jewcal import JewCal, Location


def _build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog='jewcal',
        description=(
            'Jewish (Hebrew) calendar: dates, Shabbos & Yom Tov, '
            'Issur Melacha, and zmanim.'
        ),
        add_help=False,
    )
    parser.add_argument(
        '-h',
        '--help',
        action='help',
        help='Show this help message and exit.',
    )
    date_group = parser.add_mutually_exclusive_group()
    date_group.add_argument(
        '--date',
        type=date.fromisoformat,
        metavar='YYYY-MM-DD',
        help='Gregorian date in YYYY-MM-DD format (default: today).',
    )
    date_group.add_argument(
        '--jewish-date',
        metavar='Y-M-D',
        help='Jewish date in YEAR-MONTH-DAY format (e.g. 5787-1-15).',
    )
    parser.add_argument(
        '--israel',
        action='store_true',
        help='Use Israel schedule instead of Diaspora.',
    )
    parser.add_argument(
        '--lat',
        type=float,
        help='Latitude for zmanim calculations (requires --lon).',
    )
    parser.add_argument(
        '--lon',
        type=float,
        help='Longitude for zmanim calculations (requires --lat).',
    )
    parser.add_argument(
        '--tz',
        help='IANA timezone name for zmanim (default: UTC).',
    )
    parser.add_argument(
        '--json',
        action='store_true',
        dest='as_json',
        help='Output calendar data as JSON.',
    )
    parser.add_argument(
        '--version',
        action='version',
        version=f'%(prog)s {version("jewcal")}',
        help='Show version number and exit.',
    )
    return parser


def _parse_jewish_date(raw: str) -> tuple[int, int, int]:
    """Parse a YEAR-MONTH-DAY string into integer components.

    Args:
        raw: Date string in YEAR-MONTH-DAY format.

    Returns:
        Tuple of (year, month, day).

    Raises:
        ValueError: If raw is not in YEAR-MONTH-DAY integer format.
    """
    parts = raw.split('-')
    if len(parts) != 3:  # noqa: PLR2004
        msg = f'Invalid Jewish date format: {raw!r} (expected YEAR-MONTH-DAY)'
        raise ValueError(msg)
    return int(parts[0]), int(parts[1]), int(parts[2])


def _resolve_location(
    parser: argparse.ArgumentParser,
    lat: float | None,
    lon: float | None,
    timezone: str | None,
) -> Location | None:
    """Build a Location from CLI arguments if coordinates are provided.

    Args:
        parser: ArgumentParser used to report invalid flag combinations.
        lat: Latitude in degrees, or None.
        lon: Longitude in degrees, or None.
        timezone: IANA timezone name, or None.

    Returns:
        Location instance, or None if neither lat nor lon was provided.
    """
    if (lat is None) != (lon is None):
        parser.error('--lat and --lon must be provided together.')
    if lat is None or lon is None:
        if timezone is not None:
            parser.error('--tz requires --lat and --lon.')
        return None
    try:
        return Location(latitude=lat, longitude=lon, timezone=timezone or 'UTC')
    except ZoneInfoNotFoundError:
        return parser.error(f'Invalid timezone: {timezone!r}')


def _format_output(jewcal: JewCal) -> str:
    """Format a JewCal instance as a human-readable CLI summary.

    Args:
        jewcal: JewCal instance to format.

    Returns:
        Multi-line human-readable summary string.
    """
    date_info = str(jewcal.jewish_date.gregorian_date)
    if jewcal.is_after_nightfall():
        date_info = f'{date_info}, after nightfall'

    events_text = str(jewcal.events) or 'None'
    if jewcal.events.action:
        events_text = f'{events_text} ({jewcal.events.action})'

    if jewcal.is_issur_melacha():
        issur_text = 'Yes'
    elif jewcal.is_issur_melacha_now():
        issur_text = 'Yes (now)'
    else:
        issur_text = 'No'

    lines = [
        f'{jewcal.jewish_date!s} ({date_info})',
        f'Events: {events_text}',
        f'Issur Melacha: {issur_text}',
    ]

    if jewcal.zmanim is not None:
        fmt = '%H:%M %Z'
        lines.append('')
        lines.append(f'Sunrise:           {jewcal.zmanim.sunrise.strftime(fmt)}')
        lines.append(f'Plag Hamincha:     {jewcal.zmanim.plag_hamincha.strftime(fmt)}')
        if jewcal.zmanim.hadlokas_haneiros is not None:
            lines.append(
                f'Hadlokas Haneiros: {jewcal.zmanim.hadlokas_haneiros.strftime(fmt)}',
            )
        lines.append(f'Sunset:            {jewcal.zmanim.sunset.strftime(fmt)}')
        tzeis_stars = (
            jewcal.zmanim.tzeis_hakochavim.strftime(fmt)
            if jewcal.zmanim.tzeis_hakochavim is not None
            else 'N/A'
        )
        lines.append(f'Tzeis (3 stars):   {tzeis_stars}')
        lines.append(
            f'Tzeis (72m):       {jewcal.zmanim.tzeis_minutes.strftime(fmt)}',
        )

    return '\n'.join(lines)


def main(argv: Sequence[str] | None = None) -> None:
    """Run the JewCal CLI.

    Args:
        argv: Optional list of CLI arguments (defaults to sys.argv[1:]).
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    location = _resolve_location(parser, args.lat, args.lon, args.tz)
    diaspora = not args.israel

    try:
        if args.jewish_date is not None:
            year, month, day = _parse_jewish_date(args.jewish_date)
            jewcal = JewCal.from_jewish_date(
                year,
                month,
                day,
                location=location,
                diaspora=diaspora,
            )
        else:
            jewcal = JewCal(
                gregorian_date=args.date,
                location=location,
                diaspora=diaspora,
            )
    except ValueError as exc:
        parser.error(str(exc))

    if args.as_json:
        print(json.dumps(jewcal.to_dict(), indent=2))
        return

    print(_format_output(jewcal))


if __name__ == '__main__':  # pragma: no cover
    main()
