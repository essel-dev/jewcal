"""Zmanim model."""

from dataclasses import InitVar, dataclass, field
from datetime import UTC, date, datetime, timedelta
from datetime import tzinfo as tz_info
from math import isfinite
from typing import Final
from zoneinfo import ZoneInfo

from jewcal.helpers.sun import Sun, SunEvent
from jewcal.utils.datetime import date_today, datetime_now

HALACHIC_HOURS: Final[int] = 12
PLAG_HAMINCHA: Final[float] = 10.75
TZEIS_HAKOCHAVIM: Final[float] = -8.5
MIN_LATITUDE: Final[int] = -90
MAX_LATITUDE: Final[int] = 90
MIN_LONGITUDE: Final[int] = -180
MAX_LONGITUDE: Final[int] = 180


@dataclass(frozen=True)
class Location:
    """Location and Zmanim configuration."""

    latitude: float
    """The latitude of the location."""

    longitude: float
    """The longitude of the location."""

    use_tzeis_hakochavim: bool = field(default=True)
    """Use Tzeis Hakochavim or Tzeis at minutes after sunset for nightfall.

    `True` to use :py:class:`Zmanim.tzeis_hakochavim`, `False` to use
    :py:class:`Zmanim.tzeis_minutes`.
    """

    hadlokas_haneiros_minutes: int = field(default=18)
    """Hadlokas Haneiros at minutes before sunset (default 18)."""

    tzeis_minutes: int = field(default=72)
    """Tzeis at minutes after sunset (default 72, Rabbeinu Tam)."""

    timezone: tz_info | str = field(default=UTC)
    """Timezone for zmanim and nightfall date rollover (`IANA` name or `tzinfo`)."""

    _tzinfo: tz_info = field(init=False, repr=False)

    def __post_init__(self) -> None:
        """Validate coordinates/offsets and resolve string timezones.

        Raises:
            ValueError: If latitude, longitude, or minute offsets are invalid.
        """
        if (
            not isfinite(self.latitude)
            or not MIN_LATITUDE <= self.latitude <= MAX_LATITUDE
        ):
            msg = (
                f'Invalid latitude {self.latitude}: '
                f'must be between {MIN_LATITUDE} and {MAX_LATITUDE}'
            )
            raise ValueError(msg)
        if (
            not isfinite(self.longitude)
            or not MIN_LONGITUDE <= self.longitude <= MAX_LONGITUDE
        ):
            msg = (
                f'Invalid longitude {self.longitude}: '
                f'must be between {MIN_LONGITUDE} and {MAX_LONGITUDE}'
            )
            raise ValueError(msg)
        if self.hadlokas_haneiros_minutes < 0:
            msg = (
                f'Invalid hadlokas_haneiros_minutes {self.hadlokas_haneiros_minutes}: '
                'must be non-negative'
            )
            raise ValueError(msg)
        if self.tzeis_minutes < 0:
            msg = f'Invalid tzeis_minutes {self.tzeis_minutes}: must be non-negative'
            raise ValueError(msg)
        tzinfo = (
            ZoneInfo(self.timezone) if isinstance(self.timezone, str) else self.timezone
        )
        object.__setattr__(self, '_tzinfo', tzinfo)

    @property
    def tzinfo(self) -> tz_info:
        """Get the resolved timezone object.

        Returns:
            The resolved `tzinfo` instance.
        """
        return self._tzinfo


@dataclass
class Zmanim:
    """The zmanim of the day.

    Args:
        gregorian_date: The date to calculate the Zmanim for.
        location: The location to calculate the Zmanim for.
        set_hadlokas_haneiros: `True` to set :py:attr:`hadlokas_haneiros`,
            `False` otherwise.
    """

    gregorian_date: InitVar[date]
    """The date to calculate the Zmanim for."""

    location: InitVar[Location]
    """The location to calculate the Zmanim for."""

    set_hadlokas_haneiros: InitVar[bool] = False
    """`True` to set :py:attr:`hadlokas_haneiros`, `False` otherwise."""

    sunrise: datetime = field(init=False)
    """0.833 degrees above horizon."""

    sunset: datetime = field(init=False)
    """0.833 degrees below horizon"""

    plag_hamincha: datetime = field(init=False)
    """Sunrise plus 10.75 halachic hours."""

    hadlokas_haneiros: datetime | None = field(init=False, default=None)
    """Hadlokas Haneiros at minutes before sunset."""

    tzeis_hakochavim: datetime | None = field(init=False, default=None)
    """Nightfall at 8.5 degrees below the horizon, or `None` if not reached."""

    tzeis_minutes: datetime = field(init=False)
    """Nightfall at minutes after sunset."""

    _location: Location = field(init=False, repr=False)

    @property
    def tzeis(self) -> datetime:
        """Get the configured nightfall time.

        Returns:
            :py:attr:`tzeis_hakochavim` if :py:attr:`Location.use_tzeis_hakochavim`
            is `True` and available, otherwise :py:attr:`tzeis_minutes`.
        """
        if self._location.use_tzeis_hakochavim and self.tzeis_hakochavim is not None:
            return self.tzeis_hakochavim
        return self.tzeis_minutes

    def __post_init__(
        self,
        gregorian_date: date,
        location: Location,
        set_hadlokas_haneiros: bool,
    ) -> None:
        """Post init.

        Args:
            gregorian_date: The date to calculate the Zmanim for.
            location: The location to calculate the Zmanim for.
            set_hadlokas_haneiros: `True` to set :py:attr:`hadlokas_haneiros`, `False`
                otherwise.
        """
        self.set_zmanim(
            gregorian_date,
            location,
            set_hadlokas_haneiros=set_hadlokas_haneiros,
        )

    def to_dict(self) -> dict[str, str | None]:
        """Get the zmanim as a dictionary.

        Returns:
            A dictionary representation of the zmanim in the location's timezone.
        """
        hadlokas_haneiros = (
            self.hadlokas_haneiros.isoformat() if self.hadlokas_haneiros else None
        )
        tzeis_hakochavim = (
            self.tzeis_hakochavim.isoformat() if self.tzeis_hakochavim else None
        )

        return {
            'sunrise': self.sunrise.isoformat(),
            'sunset': self.sunset.isoformat(),
            'plag_hamincha': self.plag_hamincha.isoformat(),
            'hadlokas_haneiros': hadlokas_haneiros,
            'tzeis_hakochavim': tzeis_hakochavim,
            'tzeis_minutes': self.tzeis_minutes.isoformat(),
        }

    def set_zmanim(
        self,
        gregorian_date: date,
        location: Location,
        *,
        set_hadlokas_haneiros: bool = False,
    ) -> None:
        """Set the zmanim.

        Args:
            gregorian_date: The date of the zmanim.
            location: The location to calculate the Zmanim for.
            set_hadlokas_haneiros: `True` to set :py:attr:`hadlokas_haneiros`, `False`
                otherwise.
        """
        lat, lon = location.latitude, location.longitude
        self._location = location

        sun = Sun(gregorian_date, lat, lon, tzinfo=location.tzinfo)
        sunrise, sunset = sun.sunrise, sun.sunset

        try:
            tzeis_hakochavim: datetime | None = sun.deg_below_horizon(
                TZEIS_HAKOCHAVIM,
                SunEvent.SET,
            )
        except ValueError:
            tzeis_hakochavim = None
        tzeis_minutes = sunset + timedelta(minutes=location.tzeis_minutes)

        halachic_hour = (sunset - sunrise) / HALACHIC_HOURS
        plag = sunrise + halachic_hour * PLAG_HAMINCHA

        self.sunrise = sunrise
        self.sunset = sunset
        self.plag_hamincha = plag
        self.hadlokas_haneiros = None
        if set_hadlokas_haneiros:
            self._set_hadlokas_haneiros()
        self.tzeis_hakochavim = tzeis_hakochavim
        self.tzeis_minutes = tzeis_minutes

    def _set_hadlokas_haneiros(self) -> None:
        """Set Hadlokas Haneiros based on `Location.hadlokas_haneiros_minutes`."""
        self.hadlokas_haneiros = self.sunset - timedelta(
            minutes=self._location.hadlokas_haneiros_minutes,
        )

    def is_now_after_nightfall(
        self,
        *,
        use_tzeis_hakochavim: bool | None = None,
    ) -> bool:
        """Is is after nightfall right now.

        If the date is today, check if `datetime.now` is after nightfall.

        Args:
            use_tzeis_hakochavim: Optional override for `Location.use_tzeis_hakochavim`.
                Uses :py:attr:`tzeis` when omitted.

        Returns:
            `True` if it is after nightfall, `False` otherwise.
        """
        if use_tzeis_hakochavim is None:
            nightfall_time = self.tzeis
        elif use_tzeis_hakochavim and self.tzeis_hakochavim is not None:
            nightfall_time = self.tzeis_hakochavim
        else:
            nightfall_time = self.tzeis_minutes

        return bool(
            nightfall_time.date() == date_today(self._location.tzinfo)
            and datetime_now(self._location.tzinfo) > nightfall_time,
        )
