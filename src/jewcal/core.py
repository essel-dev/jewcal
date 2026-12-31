"""Usage examples for Diaspora and Israel.

Diaspora
--------

>>> from datetime import date
>>> from pprint import pprint
>>> from jewcal import JewCal, Location, Month

>>> today = JewCal()  # today's date

>>> pesach_1 = JewCal.from_jewish_date(5782, Month.NISAN, 15)
>>> print(pesach_1.jewish_date.gregorian_date)
2022-04-16

>>> pesach_2 = JewCal(date(2022, 4, 17))  # specific date
>>> print(pesach_2.jewish_date)
16 Nisan 5782
>>> print(pesach_2.events)
Pesach 2
>>> print(pesach_2.events.shabbos)
None
>>> print(pesach_2.events.yomtov)
Pesach 2
>>> print(pesach_2.events.action)
Havdalah

>>> print(pesach_2.has_events())
True
>>> print(pesach_2.is_erev())
False
>>> print(pesach_2.is_erev_shabbos())
False
>>> print(pesach_2.is_shabbos())
False
>>> print(pesach_2.is_erev_yomtov())
False
>>> print(pesach_2.is_yomtov())
True
>>> print(pesach_2.is_issur_melacha())
True

>>> print(pesach_2.zmanim is None)
True

>>> pprint(pesach_2.to_dict(), sort_dicts=False)
{'jewish_date': {'year': 5782,
                 'month': 1,
                 'day': 16,
                 'month_name': 'Nisan',
                 'is_leap_year': True,
                 'gregorian_date': '2022-04-17'},
 'events': {'shabbos': None, 'yomtov': 'Pesach 2', 'action': 'Havdalah'},
 'diaspora': True,
 'zmanim': None,
 'is_erev': False,
 'is_shabbos': False,
 'is_yomtov': True,
 'is_issur_melacha': True,
 'is_issur_melacha_now': None,
 'is_after_nightfall': None}


Israel
------
>>> jerushalayim = Location(
...     latitude=31.76904,
...     longitude=35.21633,
...     hadlokas_haneiros_minutes=40,
...     timezone='Asia/Jerusalem',
... )

>>> today = JewCal(diaspora=False)  # today's date
>>> chol_hamoed_1 = JewCal(
...     date(2022, 4, 17),  # specific date
...     diaspora=False,
...     location=jerushalayim,
... )

>>> print(chol_hamoed_1.jewish_date)
16 Nisan 5782
>>> print(chol_hamoed_1.events)
Chol HaMoed 1 (Pesach 2)
>>> print(chol_hamoed_1.events.shabbos)
None
>>> print(chol_hamoed_1.events.yomtov)
Chol HaMoed 1 (Pesach 2)
>>> print(chol_hamoed_1.events.action)
None

>>> print(chol_hamoed_1.has_events())
True
>>> print(chol_hamoed_1.is_erev())
False
>>> print(chol_hamoed_1.is_erev_shabbos())
False
>>> print(chol_hamoed_1.is_shabbos())
False
>>> print(chol_hamoed_1.is_erev_yomtov())
False
>>> print(chol_hamoed_1.is_yomtov())
False
>>> print(chol_hamoed_1.is_issur_melacha())
False
>>> print(chol_hamoed_1.is_issur_melacha_now())
False
>>> print(chol_hamoed_1.zmanim.tzeis)
2022-04-17 19:47:02.815607+03:00

>>> pprint(chol_hamoed_1.zmanim.to_dict())
 {'hadlokas_haneiros': None,
     'plag_hamincha': '2022-04-17T17:47:52.245352+03:00',
     'sunrise': '2022-04-17T06:08:46.392244+03:00',
     'sunset': '2022-04-17T19:09:09.670131+03:00',
     'tzeis_hakochavim': '2022-04-17T19:47:02.815607+03:00',
     'tzeis_minutes': '2022-04-17T20:21:09.670131+03:00'}
"""

from datetime import UTC, date, timedelta
from typing import Final, Self

from .constants import Action
from .models.events import Events
from .models.jewish_date import JewishDate, Month
from .models.zmanim import Location, Zmanim
from .utils.calculations import (
    absdate_to_gregorian,
    absdate_to_jewish,
    days_in_jewish_month,
    gregorian_to_absdate,
    is_jewish_leap,
    jewish_to_absdate,
    months_in_jewish_year,
    weekday_from_absdate,
)
from .utils.datetime import date_today, datetime_now

MIN_JEWISH_YEAR: Final[int] = 3762

# pylint: disable=protected-access


class JewCal:
    """Jewish (Hebrew) calendar: Shabbos, Yom Tov, Issur Melacha, and zmanim."""

    def __init__(
        self,
        gregorian_date: date | None = None,
        location: Location | None = None,
        *,
        diaspora: bool = True,
    ) -> None:
        """Create a `JewCal` instance from a Gregorian date (default: today).

        - Zmanim are available only if :py:class:`Location` is set.
        - When `gregorian_date` is omitted (today), if `datetime.now` is after
          nightfall, the next day for :py:attr:`jewish_date` is set.

        Args:
            gregorian_date: The Gregorian date to convert from, default is today.
            diaspora: `True` if outside of Israel, `False` if in Israel.
            location: The location to calculate the Zmanim for.
        """
        self._diaspora: bool = diaspora

        tz = location.tzinfo if location else UTC
        today = date_today(tz)
        gregorian = gregorian_date or today

        self._zmanim = None
        self._is_after_nightfall: bool | None = None
        if location:
            self._zmanim = Zmanim(gregorian, location, set_hadlokas_haneiros=True)

            if gregorian_date is None:
                self._is_after_nightfall = self._zmanim.is_now_after_nightfall(
                    use_tzeis_hakochavim=location.use_tzeis_hakochavim,
                )
                if self._is_after_nightfall:
                    gregorian += timedelta(days=1)
                    self._zmanim = Zmanim(
                        gregorian,
                        location,
                        set_hadlokas_haneiros=True,
                    )

        absdate = gregorian_to_absdate(gregorian.year, gregorian.month, gregorian.day)
        year, month, day = absdate_to_jewish(absdate)
        is_leap = is_jewish_leap(year)
        self._jewish_date = JewishDate(year, month, day, gregorian, is_leap)

        weekday: int = weekday_from_absdate(absdate)
        self._events = Events(weekday, month, day, diaspora)

        if self._zmanim is not None and self._events.action != Action.CANDLES.value:
            self._zmanim.hadlokas_haneiros = None

    @classmethod
    def from_jewish_date(
        cls,
        year: int,
        month: int,
        day: int,
        location: Location | None = None,
        *,
        diaspora: bool = True,
    ) -> Self:
        """Create a `JewCal` instance from a Jewish date.

        Args:
            year: The Jewish year (e.g. `5787`).
            month: The Jewish month (`1`-`12`, `13` in a leap year, or a `Month` enum).
            day: The day of the Jewish month (`1`-`29` or `1`-`30`).
            location: The location to calculate the Zmanim for.
            diaspora: `True` if outside of Israel, `False` if in Israel.

        Raises:
            ValueError: If `month` or `day` is invalid for the given Jewish year.

        Returns:
            A `JewCal` instance for the corresponding Gregorian date.
        """
        if year < MIN_JEWISH_YEAR:
            msg = f'Invalid year {year}: must be {MIN_JEWISH_YEAR} or later'
            raise ValueError(msg)

        is_leap = is_jewish_leap(year)
        month_num = 12 if (month is Month.ADAR_1 and is_leap) else int(month)
        if not 1 <= month_num <= months_in_jewish_year(year):
            msg = f'Invalid month {month} for year {year}'
            raise ValueError(msg)

        if not 1 <= day <= days_in_jewish_month(year, month_num):
            month_name = Month.get(month_num, is_leap=is_leap)
            msg = f'Invalid day {day} for {month_name} {year}'
            raise ValueError(msg)

        absdate = jewish_to_absdate(year, month_num, day)
        g_year, g_month, g_day = absdate_to_gregorian(absdate)
        return cls(date(g_year, g_month, g_day), location=location, diaspora=diaspora)

    @property
    def diaspora(self) -> bool:
        """Is the schedule for Diaspora or Israel.

        Returns:
            `True` if outside of Israel, `False` if in Israel.
        """
        return self._diaspora

    @property
    def jewish_date(self) -> JewishDate:
        """Get the date in the Jewish calendar.

        Returns:
            The Jewish date.
        """
        return self._jewish_date

    @property
    def events(self) -> Events:
        """Get the events (Shabbos and Yom Tov) with an action (Candles or Havdalah).

        Returns:
            The events.
        """
        return self._events

    @property
    def zmanim(self) -> Zmanim | None:
        """Get the Zmanim.

        Zmanim are set only if :py:class:`Location` is set.

        Returns:
            The Zmanim.
        """
        return self._zmanim

    def to_dict(self) -> dict[str, object]:
        """Get the Jewish date, events, zmanim, and boolean flags as a dictionary.

        `is_issur_melacha_now` and `is_after_nightfall` are `None` when an explicit
        date is given or `location` is not set.

        Returns:
            A JSON-serializable dictionary representation of the `JewCal` object.
        """
        is_live = self._is_after_nightfall is not None
        return {
            'jewish_date': self._jewish_date.to_dict(),
            'events': self._events.to_dict(),
            'diaspora': self._diaspora,
            'zmanim': self._zmanim.to_dict() if self._zmanim else None,
            'is_erev': self.is_erev(),
            'is_shabbos': self.is_shabbos(),
            'is_yomtov': self.is_yomtov(),
            'is_issur_melacha': self.is_issur_melacha(),
            'is_issur_melacha_now': (self.is_issur_melacha_now() if is_live else None),
            'is_after_nightfall': self._is_after_nightfall,
        }

    def __str__(self) -> str:
        """The Jewish date and events as a string.

        Returns:
            The Jewish date and events.
        """
        date_str = self._jewish_date.__str__()
        events_str = self._events.__str__()

        if events_str:
            return f'{date_str}: {events_str}'

        return date_str

    def __repr__(self) -> str:
        """Get a printable representation.

        Returns:
            The `JewCal` object as a printable representation.
        """
        return (
            f'{self.__class__.__name__}('
            f'jewish_date={self._jewish_date!r},'
            f' events={self._events!r},'
            f' diaspora={self._diaspora},'
            f' zmanim={self._zmanim!r}'
            ')'
        )

    def has_events(self) -> bool:
        """Are there any events [(Erev) Shabbos or (Erev) Yom Tov].

        Returns:
            `True` if there are any events, `False` otherwise.
        """
        return self._events._has_events()

    def is_erev_shabbos(self) -> bool:
        """Is it Erev Shabbos.

        Returns:
            `True` if it is Erev Shabbos, `False` otherwise.
        """
        return self._events._is_erev_shabbos()

    def is_shabbos(self) -> bool:
        """Is it Shabbos.

        Returns:
            `True` if it is Shabbos, `False` otherwise.
        """
        return self._events._is_shabbos()

    def is_erev_yomtov(self) -> bool:
        """Is it Erev Yom Tov.

        Returns:
            `True` if it is Erev Yom Tov, `False` otherwise.
        """
        return self._events._is_erev_yomtov()

    def is_yomtov(self) -> bool:
        """Is it Yom Tov.

        Chol HaMoed is not considered Yom Tov.

        Returns:
            `True` if it is Yom Tov, `False` otherwise.
        """
        return self._events._is_yomtov()

    def is_erev(self) -> bool:
        """Is it Erev Shabbos and/or Erev Yom Tov.

        The return value is `False` when it is Erev Shabbos or Erev Yom Tov and already
        Issur Melacha:

        - it is Erev Shabbos and Yom Tov.
        - it is Shabbos and Erev Yom Tov.

        Returns:
            `True` if it is Erev Shabbos and/or Erev Yom Tov, `False` otherwise.
        """
        return self._events._is_erev()

    def is_issur_melacha(self) -> bool:
        """Is it Issur Melacha.

        Returns:
            `True` if it is Issur Melacha, `False` otherwise.
        """
        return self._events._is_issur_melacha()

    def is_issur_melacha_now(self, *, start_at_plag: bool = False) -> bool:
        """Is it Issur Melacha right now.

        Returns `True` if `is_issur_melacha()` is `True`, or if `zmanim` is set and
        the current time is between `hadlokas_haneiros` (or `plag_hamincha` when
        `start_at_plag=True`) and `zmanim.tzeis`.

        Args:
            start_at_plag: `True` to start Issur Melacha at `plag_hamincha` instead of
                `hadlokas_haneiros`.

        Returns:
            `True` if Issur Melacha is active right now, `False` otherwise.
        """
        if self.is_issur_melacha():
            return True

        if self._zmanim is None or self._zmanim.hadlokas_haneiros is None:
            return False

        start = (
            self._zmanim.plag_hamincha
            if start_at_plag
            else self._zmanim.hadlokas_haneiros
        )
        now = datetime_now(self._zmanim.tzeis.tzinfo or UTC)
        return start <= now <= self._zmanim.tzeis

    def is_after_nightfall(self) -> bool:
        """Did today roll over to the next Jewish date after nightfall.

        Returns `True` only when created for today (no explicit Gregorian or
        Jewish date), `location` is set, and the current time was past nightfall
        (according to `Location.use_tzeis_hakochavim`).

        Returns:
            `True` if the date rolled over after nightfall, `False` otherwise.
        """
        return bool(self._is_after_nightfall)
