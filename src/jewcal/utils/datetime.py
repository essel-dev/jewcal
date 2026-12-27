"""Datetime utilities to enable dependency injection.

Built-in modules written in C cannot be mocked when unittesting.

https://hakibenita.com/python-dependency-injection.
"""

from datetime import UTC, date, datetime, tzinfo


def datetime_now(tz: tzinfo = UTC) -> datetime:
    """Get the current date and time.

    Args:
        tz: The timezone to get the current date and time in.

    Returns:
        The current date and time in the given timezone.
    """
    return datetime.now(tz=tz)


def date_today(tz: tzinfo = UTC) -> date:
    """Get the current date.

    Args:
        tz: The timezone to get the current date in.

    Returns:
        The current date in the given timezone.
    """
    return datetime.now(tz=tz).date()
