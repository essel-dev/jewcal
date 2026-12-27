# JewCal

[![Tests Status](https://github.com/essel-dev/jewcal/actions/workflows/tests.yml/badge.svg)](https://github.com/essel-dev/jewcal/actions/workflows/tests.yml)
[![PyPi Status](https://github.com/essel-dev/jewcal/actions/workflows/pypi.yml/badge.svg)](https://github.com/essel-dev/jewcal/actions/workflows/pypi.yml)
[![Documentation Status](https://readthedocs.org/projects/jewcal/badge/?version=latest)](https://jewcal.readthedocs.io/en/latest/?badge=latest)

<!-- include_intro_start -->

**JewCal** is a Python library for the Jewish (Hebrew) calendar, holidays, and zmanim (Diaspora & Israel).

- **Jewish dates:** Gregorian-to-Jewish conversion with month name, leap year, and automatic switch to the next Jewish day after nightfall.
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
from jewcal import JewCal, Location

# Diaspora (default, no location)
today = JewCal()
print(today.jewish_date)  # e.g. "23 Iyar 5784"
print(today.is_issur_melacha())  # False

# Israel with zmanim & local timezone
jerushalayim = Location(
    latitude=31.76904,
    longitude=35.21633,
    hadlokas_haneiros_minutes=40,
    timezone='Asia/Jerusalem',
)
jewcal = JewCal(diaspora=False, location=jerushalayim)
print(jewcal.zmanim.to_dict())
```

Example output:

```python
{
  'sunrise': '2024-05-31T02:34:50.704559+00:00',
  'sunset': '2024-05-31T16:39:12.468117+00:00',
  'plag_hamincha': '2024-05-31T15:11:15.201081+00:00',
  'hadlokas_haneiros': '2024-05-31T15:59:12.468117+00:00',
  'tzeis_hakochavim': '2024-05-31T17:21:11.859783+00:00',
  'tzeis_minutes': '2024-05-31T17:51:12.468117+00:00'
}
```

### Command-line usage

```bash
jewcal
```

Example output:

```console
Today is 23 Iyar 5784

today.has_events()=True
today.is_erev()=True
today.is_erev_shabbos()=True
today.is_shabbos()=False
today.is_erev_yomtov()=False
today.is_yomtov()=False
today.is_issur_melacha()=False

JewCal(
  jewish_date=JewishDate(
    year=5784, month=2, day=23,
    gregorian_date=datetime.date(2024, 5, 31)
  ),
  events=Events(
    shabbos='Erev Shabbos',
    yomtov=None,
    action='Candles'
  ),
  diaspora=True,
  zmanim=None
)

```

<!-- include_quickstart_end -->

## Resources

- [JewCal @ PyPI](https://pypi.org/project/jewcal/)
- [JewCal @ Read the Docs](https://jewcal.readthedocs.io/)
