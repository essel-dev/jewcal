"""JewCal CLI entry point.

This script can be invoked from the command line:
    `jewcal`
"""

from pprint import pformat

from jewcal import JewCal


def main() -> None:
    """Print today's Jewish date and event status."""
    today = JewCal()

    print(
        f'Today is {today.jewish_date!s} ({today.jewish_date.gregorian_date})',
        end='\n\n',
    )

    print(f'{today.has_events()=}')
    print(f'{today.is_erev()=}')
    print(f'{today.is_erev_shabbos()=}')
    print(f'{today.is_shabbos()=}')
    print(f'{today.is_erev_yomtov()=}')
    print(f'{today.is_yomtov()=}')
    print(f'{today.is_issur_melacha()=}')

    print(f'\n{pformat(today.to_dict(), sort_dicts=False)}')


if __name__ == '__main__':  # pragma: no cover
    main()
