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

_WEEKDAYS = ('Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun')


class _HelpFormatter(argparse.HelpFormatter):
    """Help formatter with a wider option column so long flags stay on one line."""

    def __init__(self, prog: str) -> None:
        super().__init__(prog, max_help_position=28)


def _build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser.

    Returns:
        Configured ArgumentParser instance.
    """
    parser = argparse.ArgumentParser(
        prog='jewcal',
        description=(
            'Jewish (Hebrew) calendar with dates, Shabbos & Yom Tov, '
            'Issur Melacha, and zmanim.'
        ),
        formatter_class=_HelpFormatter,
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
        '--hadlokas-minutes',
        type=int,
        metavar='MIN',
        help='Minutes before sunset for candle lighting (default: 18).',
    )
    parser.add_argument(
        '--tzeis-minutes',
        type=int,
        metavar='MIN',
        help='Minutes after sunset for tzeis (default: 72).',
    )
    parser.add_argument(
        '--use-tzeis-minutes',
        action='store_true',
        help='Use fixed minutes after sunset instead of 3 stars for nightfall.',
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
    args: argparse.Namespace,
) -> Location | None:
    """Build a Location from CLI arguments if coordinates are provided.

    Args:
        parser: ArgumentParser used to report invalid flag combinations.
        args: Parsed CLI arguments.

    Returns:
        Location instance, or None if neither lat nor lon was provided.
    """
    lat, lon = args.lat, args.lon
    if (lat is None) != (lon is None):
        parser.error('--lat and --lon must be provided together.')
    if lat is None or lon is None:
        for flag, value in (
            ('--tz', args.tz),
            ('--hadlokas-minutes', args.hadlokas_minutes),
            ('--tzeis-minutes', args.tzeis_minutes),
            ('--use-tzeis-minutes', args.use_tzeis_minutes or None),
        ):
            if value is not None:
                parser.error(f'{flag} requires --lat and --lon.')
        return None
    try:
        return Location(
            latitude=lat,
            longitude=lon,
            timezone=args.tz or 'UTC',
            use_tzeis_hakochavim=not args.use_tzeis_minutes,
            **(
                {'hadlokas_haneiros_minutes': args.hadlokas_minutes}
                if args.hadlokas_minutes is not None
                else {}
            ),
            **(
                {'tzeis_minutes': args.tzeis_minutes}
                if args.tzeis_minutes is not None
                else {}
            ),
        )
    except ZoneInfoNotFoundError:
        return parser.error(f'Invalid timezone: {args.tz!r}')
    except ValueError as exc:
        return parser.error(str(exc))


def _format_output(jewcal: JewCal, location: Location | None = None) -> str:
    """Format a JewCal instance as a human-readable CLI summary.

    Args:
        jewcal: JewCal instance to format.
        location: Optional Location used to label custom minute offsets.

    Returns:
        Multi-line human-readable summary string.
    """
    gdate = jewcal.jewish_date.gregorian_date
    date_info = f'{_WEEKDAYS[gdate.weekday()]}, {gdate}'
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

    if jewcal.zmanim is not None and location is not None:
        fmt = '%H:%M %Z'
        tzeis_stars = (
            jewcal.zmanim.tzeis_hakochavim.strftime(fmt)
            if jewcal.zmanim.tzeis_hakochavim is not None
            else 'N/A'
        )
        zman_rows = [
            ('Sunrise:', jewcal.zmanim.sunrise.strftime(fmt)),
            ('Plag Hamincha:', jewcal.zmanim.plag_hamincha.strftime(fmt)),
            *(
                [('Hadlokas Haneiros:', jewcal.zmanim.hadlokas_haneiros.strftime(fmt))]
                if jewcal.zmanim.hadlokas_haneiros is not None
                else []
            ),
            ('Sunset:', jewcal.zmanim.sunset.strftime(fmt)),
            ('Tzeis (3 stars):', tzeis_stars),
            (
                f'Tzeis ({location.tzeis_minutes}m):',
                jewcal.zmanim.tzeis_minutes.strftime(fmt),
            ),
        ]
        width = max(len(label) for label, _ in zman_rows) + 1
        lines.append('')
        lines.extend(f'{label:<{width}}{val}' for label, val in zman_rows)

    return '\n'.join(lines)


def main(argv: Sequence[str] | None = None) -> None:
    """Run the JewCal CLI.

    Args:
        argv: Optional list of CLI arguments (defaults to sys.argv[1:]).
    """
    parser = _build_parser()
    args = parser.parse_args(argv)

    location = _resolve_location(parser, args)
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

    print(_format_output(jewcal, location))


if __name__ == '__main__':  # pragma: no cover
    main()
