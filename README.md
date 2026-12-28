# JewCal

[![Tests Status](https://github.com/essel-dev/jewcal/actions/workflows/tests.yml/badge.svg)](https://github.com/essel-dev/jewcal/actions/workflows/tests.yml)
[![PyPi Status](https://github.com/essel-dev/jewcal/actions/workflows/pypi.yml/badge.svg)](https://github.com/essel-dev/jewcal/actions/workflows/pypi.yml)
[![Documentation Status](https://readthedocs.org/projects/jewcal/badge/?version=latest)](https://jewcal.readthedocs.io/en/latest/?badge=latest)

<!-- include_intro_start -->

**JewCal** is a Python library for the Jewish (Hebrew) calendar, holidays, and zmanim (Diaspora & Israel).

- **Jewish dates:** Gregorian ↔ Jewish date conversion with month name, leap year, and automatic switch to the next Jewish day after nightfall.
- **Shabbos & Yom Tov:** Detects Erev Shabbos, Shabbos, Erev Yom Tov, Yom Tov, Issur Melacha, and Candles / Havdalah.
- **Timezone-aware zmanim:** Sunrise, sunset, Plag Hamincha, Hadlokas Haneiros, and Tzeis (3 stars or Rabbeinu Tam) in UTC or any IANA timezone.
- **100% offline:** Pure Python (`py.typed`) with only [`astral`](https://github.com/sffjunkie/astral) as a dependency — no API calls, ideal for Home Assistant and scripts.

<!-- include_intro_end -->

## Quickstart

<!-- include_quickstart_start -->

### Installation

```bash
pip install jewcal
```

### Python usage

```python
from jewcal import JewCal, Location, Month

# Diaspora (default, no location)
today = JewCal()
print(today.jewish_date)  # e.g. "23 Iyar 5784"
print(today.is_issur_melacha())  # False

# From a Jewish date
pesach = JewCal.from_jewish_date(5782, Month.NISAN, 15)
print(pesach.jewish_date.gregorian_date)  # 2022-04-16

# Israel with zmanim & local timezone
jerushalayim = Location(
    latitude=31.76904,
    longitude=35.21633,
    hadlokas_haneiros_minutes=40,
    timezone='Asia/Jerusalem',
)
jewcal = JewCal(diaspora=False, location=jerushalayim)
print(jewcal.is_issur_melacha_now())  # True after candle lighting
print(jewcal.to_dict())
```

Example `to_dict()` output:

```python
{
    'jewish_date': {
        'year': 5784,
        'month': 2,
        'day': 23,
        'month_name': 'Iyar',
        'is_leap_year': True,
        'gregorian_date': '2024-05-31',
    },
    'events': {'shabbos': 'Erev Shabbos', 'yomtov': None, 'action': 'Candles'},
    'diaspora': False,
    'zmanim': {
        'sunrise': '2024-05-31T05:34:50.704559+03:00',
        'sunset': '2024-05-31T19:39:12.468117+03:00',
        'plag_hamincha': '2024-05-31T18:11:15.201081+03:00',
        'hadlokas_haneiros': '2024-05-31T18:59:12.468117+03:00',
        'tzeis_hakochavim': '2024-05-31T20:21:11.859783+03:00',
        'tzeis_minutes': '2024-05-31T20:51:12.468117+03:00',
    },
}
```

### Command-line usage

```bash
jewcal
```

Example output:

```console
Today is 23 Iyar 5784 (2024-05-31)

today.has_events()=True
today.is_erev()=True
today.is_erev_shabbos()=True
today.is_shabbos()=False
today.is_erev_yomtov()=False
today.is_yomtov()=False
today.is_issur_melacha()=False

{
    'jewish_date': {
        'year': 5784,
        'month': 2,
        'day': 23,
        'month_name': 'Iyar',
        'is_leap_year': True,
        'gregorian_date': '2024-05-31',
    },
    'events': {'shabbos': 'Erev Shabbos', 'yomtov': None, 'action': 'Candles'},
    'diaspora': True,
    'zmanim': None,
}
```

<!-- include_quickstart_end -->

## Resources

- [JewCal @ PyPI](https://pypi.org/project/jewcal/)
- [JewCal @ Read the Docs](https://jewcal.readthedocs.io/)
