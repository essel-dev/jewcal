"""Hebrew (Jewish) calendar arithmetic in Python.

Implements the classical fixed Hebrew calendar (Hillel II / Rambam, Hilchos
Kiddush HaChodesh: 19-year Metonic cycle, molad in chalakim, and the four
Rosh Hashanah postponements / dehiyot) using proleptic Gregorian ordinal
dates (Rata Die: 0001-01-01 CE == 1).
"""

from calendar import isleap, monthrange
from datetime import date
from typing import Final

# 19-year Metonic cycle (235 lunar months: 12 common years + 7 leap years)
_METONIC_YEARS: Final[int] = 19
_METONIC_MONTHS: Final[int] = 235

# Molad constants in chalakim (1080 parts per hour, 25920 parts per day)
_CHALAKIM_PER_HOUR: Final[int] = 1080
_CHALAKIM_PER_DAY: Final[int] = 24 * _CHALAKIM_PER_HOUR
_MONTH_CHALAKIM: Final[int] = 29 * _CHALAKIM_PER_DAY + 12 * _CHALAKIM_PER_HOUR + 793
# Molad Beharad (1 Tishrei, Year 1): Day 1 + 5h 204p (weekday 2 = Monday)
_MOLAD_BEHARAD_CHALAKIM: Final[int] = _CHALAKIM_PER_DAY + 5 * _CHALAKIM_PER_HOUR + 204

# Dehiyot (Rosh Hashanah postponement) thresholds in chalakim
_MOLAD_ZAKEN: Final[int] = 18 * _CHALAKIM_PER_HOUR  # Noon (18h from 6 PM)
_GATARAD_LIMIT: Final[int] = 9 * _CHALAKIM_PER_HOUR + 204  # Tue 9h 204p (common year)
_BETUTAKPAT_LIMIT: Final[int] = 15 * _CHALAKIM_PER_HOUR + 589  # Mon 15h 589p

# Days between Hebrew epoch and proleptic Gregorian ordinal 1 (0001-01-01 CE)
_HEBREW_EPOCH_OFFSET: Final[int] = 1373429

# Month numbers (Nisan=1 .. Elul=6, Tishrei=7 .. Adar=12, Adar II=13)
_TISHREI: Final[int] = 7
_CHESHVAN: Final[int] = 8
_KISLEV: Final[int] = 9
_ADAR: Final[int] = 12
_SHORT_MONTHS: Final[frozenset[int]] = frozenset({2, 4, 6, 10, 13})
_ADU_WEEKDAYS: Final[frozenset[int]] = frozenset({0, 3, 5})  # Sun, Wed, Fri


def is_gregorian_leap(year: int) -> bool:
    """Return whether a Gregorian year is a leap year.

    Args:
        year: The Gregorian year.

    Returns:
        `True` if leap year, `False` otherwise.
    """
    return isleap(year)


def is_jewish_leap(year: int) -> bool:
    """Return whether a Jewish year is a leap year (13 months).

    Leap years fall on years 3, 6, 8, 11, 14, 17, and 19 of the 19-year
    Metonic cycle, equivalently ``(7 * year + 1) % 19 < 7``.

    Args:
        year: The Jewish year.

    Returns:
        `True` if leap year, `False` otherwise.
    """
    return (7 * year + 1) % _METONIC_YEARS < 7  # noqa: PLR2004


def days_in_gregorian_month(month: int, year: int) -> int:
    """Return the number of days in a Gregorian month.

    Args:
        month: The Gregorian month (`1`-`12`).
        year: The Gregorian year.

    Returns:
        The number of days in the month.
    """
    return monthrange(year, month)[1]


def days_in_jewish_year(year: int) -> int:
    """Return the total number of days in a Jewish year (353-355 or 383-385).

    Args:
        year: The Jewish year.

    Returns:
        The number of days in the Jewish year.
    """
    return _rosh_hashanah_day(year + 1) - _rosh_hashanah_day(year)


def days_in_jewish_month(year: int, month: int) -> int:
    """Return the number of days (29 or 30) in a Jewish month.

    Args:
        year: The Jewish year.
        month: The Jewish month (`1`-`12`, or `13` in a leap year).

    Returns:
        `29` or `30`.
    """
    if month in _SHORT_MONTHS:
        return 29
    if month == _ADAR and not is_jewish_leap(year):
        return 29
    if month == _CHESHVAN and days_in_jewish_year(year) % 10 != 5:  # noqa: PLR2004
        return 29
    if month == _KISLEV and days_in_jewish_year(year) % 10 == 3:  # noqa: PLR2004
        return 29
    return 30


def months_in_jewish_year(year: int) -> int:
    """Return the number of months in a Jewish year (`12` or `13`).

    Args:
        year: The Jewish year.

    Returns:
        `13` for a leap year, `12` for a common year.
    """
    return 13 if is_jewish_leap(year) else 12


def gregorian_to_absdate(year: int, month: int, day: int) -> int:
    """Convert a Gregorian date to a proleptic ordinal (Rata Die).

    Args:
        year: The Gregorian year.
        month: The Gregorian month.
        day: The Gregorian day.

    Returns:
        The ordinal day number (`0001-01-01` == `1`).
    """
    return date(year, month, day).toordinal()


def jewish_to_absdate(year: int, month: int, day: int) -> int:
    """Convert a Jewish date to a proleptic Gregorian ordinal (Rata Die).

    Args:
        year: The Jewish year.
        month: The Jewish month (`1`-`12`, or `13` in a leap year).
        day: The day of the Jewish month.

    Returns:
        The ordinal day number (`0001-01-01` == `1`).
    """
    if month < _TISHREI:
        prior_months = list(range(_TISHREI, months_in_jewish_year(year) + 1)) + list(
            range(1, month),
        )
    else:
        prior_months = list(range(_TISHREI, month))

    days_before_month = sum(days_in_jewish_month(year, m) for m in prior_months)
    return _rosh_hashanah_day(year) + days_before_month + day - _HEBREW_EPOCH_OFFSET


def absdate_to_gregorian(absdate: int) -> tuple[int, int, int]:
    """Convert a proleptic ordinal (Rata Die) to a Gregorian `(year, month, day)`.

    Args:
        absdate: The ordinal day number.

    Returns:
        A `(year, month, day)` tuple.
    """
    gregorian = date.fromordinal(absdate)
    return (gregorian.year, gregorian.month, gregorian.day)


def absdate_to_jewish(absdate: int) -> tuple[int, int, int]:
    """Convert a proleptic ordinal (Rata Die) to a Jewish `(year, month, day)`.

    Args:
        absdate: The ordinal day number.

    Returns:
        A `(year, month, day)` tuple.
    """
    hebrew_day = absdate + _HEBREW_EPOCH_OFFSET - 1

    # Lower-bound estimate for the Jewish year, then step forward if needed
    year = hebrew_day // 366
    while _rosh_hashanah_day(year + 1) <= hebrew_day:
        year += 1

    # Walk months in calendar order starting from Tishrei (7)
    remaining = hebrew_day - _rosh_hashanah_day(year)
    month_order = list(range(_TISHREI, months_in_jewish_year(year) + 1)) + list(
        range(1, _TISHREI),
    )
    for month in month_order:
        month_len = days_in_jewish_month(year, month)
        if remaining < month_len:
            return (year, month, remaining + 1)
        remaining -= month_len

    # Unreachable for valid dates since remaining < days_in_jewish_year(year)
    return (year, _TISHREI - 1, remaining + 1)  # pragma: no cover


def weekday_from_absdate(absdate: int) -> int:
    """Return the weekday for an ordinal day (`0`=Sunday .. `6`=Saturday).

    Args:
        absdate: The ordinal day number.

    Returns:
        Weekday number `0`-`6` (`0`=Sunday, `6`=Saturday).
    """
    return absdate % 7


def _rosh_hashanah_day(year: int) -> int:
    """Return the elapsed days from the Hebrew epoch to 1 Tishrei of `year`.

    Applies the four classical Rosh Hashanah postponements (dehiyot):
    Molad Zaken, GaTaRaD, BeTuTaKPaT, and Lo ADU Rosh.

    Args:
        year: The Jewish year.

    Returns:
        Elapsed days from the Hebrew epoch to 1 Tishrei.
    """
    months_elapsed = (_METONIC_MONTHS * year - 234) // _METONIC_YEARS
    total_chalakim = _MOLAD_BEHARAD_CHALAKIM + months_elapsed * _MONTH_CHALAKIM
    day, rem = divmod(total_chalakim, _CHALAKIM_PER_DAY)

    weekday = day % 7
    postpone = (
        rem >= _MOLAD_ZAKEN
        or (weekday == 2 and rem >= _GATARAD_LIMIT and not is_jewish_leap(year))  # noqa: PLR2004
        or (weekday == 1 and rem >= _BETUTAKPAT_LIMIT and is_jewish_leap(year - 1))
    )
    if postpone:
        day += 1

    if day % 7 in _ADU_WEEKDAYS:
        day += 1

    return day
