"""Get sunrise, sunset using `Astral` library."""

from dataclasses import dataclass, field
from datetime import UTC, date, datetime
from datetime import tzinfo as tz_info
from enum import Enum, unique

from astral import LocationInfo, Observer, SunDirection
from astral.sun import sunrise, sunset, time_at_elevation


@unique
class SunEvent(Enum):
    """Enum for sunrise and sunset."""

    RISE = 'sunrise'
    SET = 'sunset'


@dataclass
class Sun:
    """Sun positions for a geographic location on a certain date.

    Get the times for:
        - sunrise
        - sunset
    """

    date: date
    """The date to use for the sun events."""

    latitude: float
    """The latitude in decimal degrees.

    Example:
        - Decimal degrees (DD): 41.40338
    """

    longitude: float
    """The longitude in decimal degrees.

    Example:
        - Decimal degrees (DD): 2.17403
    """

    tzinfo: tz_info = field(default=UTC)
    """The timezone for the calculated sun times."""

    sunrise: datetime = field(init=False)
    """The time for sunrise."""

    sunset: datetime = field(init=False)
    """The time for sunset."""

    observer: Observer = field(init=False, repr=False)

    def __post_init__(self) -> None:
        """Set sunrise and sunset times.

        Raises:
            ValueError: If sunrise or sunset cannot be calculated for this
                location and date (e.g. polar day or polar night).
        """
        location = LocationInfo('', '', '', self.latitude, self.longitude)
        self.observer = location.observer

        try:
            self.sunrise = sunrise(self.observer, date=self.date, tzinfo=self.tzinfo)
            self.sunset = sunset(self.observer, date=self.date, tzinfo=self.tzinfo)
        except ValueError as exc:
            msg = (
                f'Cannot calculate sunrise/sunset for '
                f'({self.latitude}, {self.longitude}) on {self.date}'
            )
            raise ValueError(msg) from exc

    def deg_below_horizon(
        self,
        deg_below_horizon: float,
        sun_event: SunEvent,
    ) -> datetime:
        """Get the time for the sun at a certain degrees above / below horizon.

        Args:
            deg_below_horizon: The degrees above / below horizon.
            sun_event: The sun event (sunrise or sunset).

        Returns:
            The time in the configured timezone.
        """
        direction: SunDirection = (
            SunDirection.RISING if sun_event is SunEvent.RISE else SunDirection.SETTING
        )

        return time_at_elevation(
            self.observer,
            deg_below_horizon,
            self.date,
            direction,
            tzinfo=self.tzinfo,
        )
