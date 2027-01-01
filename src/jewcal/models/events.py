"""Events model."""

from dataclasses import InitVar, dataclass, field

from jewcal.constants import (
    SHABBOS,
    YOMTOV_DIASPORA,
    YOMTOV_ISRAEL,
    Action,
    EventType,
)


@dataclass
class Events:
    """The events with an action.

    Args:
        weekday: The weekday number in the range of 0-6, where 0=Sunday.
        month: The month of the Jewish year.
        day: The day of the Jewish month.
        diaspora: `True` if outside of Israel, `False` if in Israel.
    """

    weekday: InitVar[int]
    """The weekday number in the range of 0-6, where 0=Sunday."""

    month: InitVar[int]
    """The month of the Jewish year."""

    day: InitVar[int]
    """The day of the Jewish month."""

    diaspora: InitVar[bool]
    """`True` if outside of Israel, `False` if in Israel."""

    shabbos: str | None = field(init=False, default=None)
    """(Erev) Shabbos definition."""

    yomtov: str | None = field(init=False, default=None)
    """(Erev) Yom Tov definition."""

    action: Action | None = field(init=False, default=None)
    """The action (`Candles` or `Havdalah`).

    When Shabbos and Yom Tov overlap with both `Candles` and `Havdalah`,
    `Candles` takes priority.
    """

    _shabbos_type: EventType | None = field(init=False, default=None, repr=False)
    _yomtov_type: EventType | None = field(init=False, default=None, repr=False)

    def __post_init__(self, weekday: int, month: int, day: int, diaspora: bool) -> None:
        """Post init.

        Args:
            weekday:  The weekday number in the range of 0-6, where 0=Sunday.
            month: The month of the Jewish year.
            day: The day of the Jewish month.
            diaspora: `True` if outside of Israel, `False` if in Israel.
        """
        self._set_shabbos(weekday)
        self._set_yomtov(month, day, diaspora=diaspora)

    def _set_shabbos(self, weekday: int) -> None:
        if weekday in SHABBOS:
            event = SHABBOS[weekday]
            self.shabbos = event.title
            self.action = event.action
            self._shabbos_type = event.event_type

    def _set_yomtov(self, month: int, day: int, *, diaspora: bool) -> None:
        holidays = YOMTOV_DIASPORA if diaspora else YOMTOV_ISRAEL
        if month in holidays and day in holidays[month]:
            event = holidays[month][day]
            self.yomtov = event.title
            self._yomtov_type = event.event_type

            # don't overwrite action `None` if Chol HaMoed is on Shabbos
            if event.action:
                if not self.action:
                    self.action = event.action
                elif self.action != event.action:
                    # if Shabbos / Yom Tov has Candles / Havdalah, Candles has priority
                    self.action = Action.CANDLES

    def to_dict(self) -> dict[str, str | None]:
        """Get the events as a dictionary.

        Returns:
            A JSON-serializable dictionary representation of the events.
        """
        return {
            'shabbos': self.shabbos,
            'yomtov': self.yomtov,
            'action': self.action.value if self.action is not None else None,
        }

    def __str__(self) -> str:
        """Get all the events as a string.

        Returns:
            All the events as a string.
        """
        names = []
        if self.shabbos:
            names.append(self.shabbos)
        if self.yomtov:
            names.append(self.yomtov)

        return ', '.join(names) if names else ''

    def _has_events(self) -> bool:
        return self.shabbos is not None or self.yomtov is not None

    def _is_erev_shabbos(self) -> bool:
        return self._shabbos_type is EventType.EREV

    def _is_shabbos(self) -> bool:
        return self._shabbos_type is EventType.SHABBOS

    def _is_erev_yomtov(self) -> bool:
        return self._yomtov_type is EventType.EREV

    def _is_yomtov(self) -> bool:
        return self._yomtov_type is EventType.YOMTOV

    def _is_erev(self) -> bool:
        return (
            self.action == Action.CANDLES.value
            and not self._is_shabbos()
            and not self._is_yomtov()
        )

    def _is_issur_melacha(self) -> bool:
        return self.action is not None and not self._is_erev()
