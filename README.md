# JewCal

[![Tests Status](https://github.com/essel-dev/jewcal/actions/workflows/tests.yml/badge.svg)](https://github.com/essel-dev/jewcal/actions/workflows/tests.yml)
[![PyPI Status](https://github.com/essel-dev/jewcal/actions/workflows/pypi.yml/badge.svg)](https://github.com/essel-dev/jewcal/actions/workflows/pypi.yml)
[![Documentation Status](https://img.shields.io/readthedocs/jewcal?logo=readthedocs&logoColor=white&label=Docs)](https://docs.jewcal.dev/en/latest/)

<!-- include_intro_start -->

**JewCal** is an offline Python library and CLI for the Jewish (Hebrew) calendar with Shabbos & Yom Tov, Issur Melacha, and Zmanim — supporting both Israel and the Diaspora.

- **Date conversion:** Gregorian ↔ Jewish date conversion with month name, leap year, and automatic switch to the next Jewish day after nightfall.
- **Shabbos & Yom Tov:** Detects (Erev) Shabbos, (Erev) Yom Tov, Issur Melacha, and candle lighting / Havdalah.
- **Timezone-aware Zmanim:** Sunrise, sunset, Plag Hamincha, Hadlokas Haneiros, and Tzeis (3 stars or Rabbeinu Tam) in UTC or any IANA timezone.
- **Lightweight & MIT-licensed:** 100% offline, strictly typed (`py.typed`), with only [`astral`](https://github.com/sffjunkie/astral) as a dependency—no API calls, ideal for automations, APIs, backend jobs, and Home Assistant.

<!-- include_intro_end -->

## Quickstart

<!-- include_quickstart_start -->

### Installation

```bash
pip install jewcal
```

### Python usage

```python
from jewcal import Action, JewCal, Location, Month

# Diaspora (default, no location)
today = JewCal()
print(today.jewish_date)  # e.g. "23 Iyar 5784"
print(today.is_issur_melacha())  # False

# From a Jewish date
pesach = JewCal.from_jewish_date(5782, Month.NISAN, 15)
print(pesach.jewish_date.gregorian_date)  # 2022-04-16
print(pesach.is_shabbos(), pesach.is_yomtov(), pesach.is_erev())  # True True False
print(pesach.events.action == Action.CANDLES)  # True

# Israel with zmanim & local timezone
jerushalayim = Location(
    latitude=31.76904,
    longitude=35.21633,
    hadlokas_haneiros_minutes=40,
    timezone='Asia/Jerusalem',
)
jewcal = JewCal(diaspora=False, location=jerushalayim)
print(jewcal.is_issur_melacha_now())  # True after candle lighting
print(jewcal.is_after_nightfall())  # True after nightfall (switched to next day)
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
    'is_erev': True,
    'is_shabbos': False,
    'is_yomtov': False,
    'is_issur_melacha': False,
    'is_issur_melacha_now': False,
    'is_after_nightfall': False,
}
```

### Command-line usage

```bash
# Today's Jewish date and events (Diaspora)
jewcal

# Specific Gregorian or Jewish date
jewcal --date 2024-05-31
jewcal --jewish-date 5782-1-15 --israel

# Israel with zmanim and local timezone (add --json for JSON output)
jewcal --date 2024-05-31 --israel --lat 31.76904 --lon 35.21633 \
  --tz Asia/Jerusalem --hadlokas-minutes 40
```

Example output:

```console
23 Iyar 5784 (Fri, 2024-05-31)
Events: Erev Shabbos (Candles)
Issur Melacha: No

Sunrise:           05:34 IDT
Plag Hamincha:     18:11 IDT
Hadlokas Haneiros: 18:59 IDT
Sunset:            19:39 IDT
Tzeis (3 stars):   20:21 IDT
Tzeis (72m):       20:51 IDT
```

<!-- include_quickstart_end -->

## Resources

- [JewCal @ PyPI](https://pypi.org/project/jewcal/)
- [JewCal Documentation](https://docs.jewcal.dev/)

## Powered by JewCal

- [`jewcal-web`](https://github.com/essel-dev/jewcal-web) — Hosted web app ([jewcal.app](https://jewcal.app)) and public JSON API ([jewcal.dev](https://jewcal.dev))

*Zmanim are astronomical calculations; consult your local authority for halachic observance.*
