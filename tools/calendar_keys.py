# SPDX-FileCopyrightText: 2026 Bartlomiej Uliasz
# SPDX-License-Identifier: CC-BY-SA-4.0
"""The keys of the season files, as the app computes them (calculateLiturgicalDayInfo in
shared/.../DateUtils.kt of the app): for a date and an hour, the season key (`season-week`), the psalter
week ("1".."4", or "" where the psalter is not used) and the weekday (0 Sunday … 6 Saturday). The
generator uses it to know which psalter weeks a season file is needed for (the weeks of the Christmas
season change from year to year)."""
from datetime import date, timedelta


def easter(year):
    a, b, c = year % 19, year // 100, year % 100
    d, e = b // 4, b % 4
    f = (b + 8) // 25
    g = (b - f + 1) // 3
    h = (19 * a + b - d - g + 15) % 30
    i, k = c // 4, c % 4
    l = (32 + 2 * e + 2 * i - h - k) % 7
    m = (a + 11 * h + 22 * l) // 451
    month = (h + l - 7 * m + 114) // 31
    day = (h + l - 7 * m + 114) % 31 + 1
    return date(year, month, day)


def iso(d):
    return d.isoweekday()  # Monday 1 … Sunday 7


def weekday(d):
    return d.isoweekday() % 7  # Sunday 0 … Saturday 6


def day_info(d, evening=False):
    """(season key, psalter week as text) of a date; `evening` for Evening and Night Prayer."""
    prev_christmas = date(d.year - 1, 12, 25)
    prev_advent = prev_christmas - timedelta(days=iso(prev_christmas) + 21)
    epiphany = date(d.year, 1, 6)
    baptism = epiphany + timedelta(days=7 - iso(epiphany) % 7)
    easter_sunday = easter(d.year)
    lent_start = easter_sunday - timedelta(days=46)
    first_lent_sunday = lent_start + timedelta(days=4)
    pentecost = easter_sunday + timedelta(days=49)
    christmas = date(d.year, 12, 25)
    first_advent = christmas - timedelta(days=iso(christmas) + 21)
    count = d + timedelta(days=1) if weekday(d) == 6 and evening else d
    sunday = weekday(count) == 0

    def week_from(start, offset=0):
        return (count - start).days // 7 + 1 + offset

    def psalter(week):
        return ((week - 1) % 4 + 4) % 4 + 1

    if count < baptism:
        week = week_from(prev_advent, -4)
        key = "christmas-octave" if (d.month, d.day) == (1, 1) else "christmas-sunday-2" if sunday else "christmas-season"
        p = psalter(week)
    elif count == baptism:
        key, p = "baptism-of-the-lord", psalter(week_from(prev_advent, -4))
    elif d < lent_start:
        week = week_from(baptism)
        key, p = f"ordinary-{'sunday' if sunday else 'week'}-{week}", psalter(week)
    elif count < first_lent_sunday:
        key, p = {3: "ash-wednesday", 4: "ash-thursday", 5: "ash-friday", 6: "ash-saturday"}.get(weekday(count), "error"), 4
    elif count < easter_sunday - timedelta(days=7):
        week = week_from(first_lent_sunday)
        key, p = f"lent-{'sunday' if sunday else 'week'}-{week}", psalter(week)
    elif count < easter_sunday - timedelta(days=3) or (d == easter_sunday - timedelta(days=3) and not evening):
        key, p = "holy-week", psalter(week_from(first_lent_sunday))
    elif count < easter_sunday:
        key, p = "paschal-triduum", 0
    elif count == easter_sunday:
        key, p = "easter-day", 0
    elif count < easter_sunday + timedelta(days=7):
        key, p = "easter-octave", psalter(week_from(easter_sunday))
    elif count < pentecost:
        week = week_from(easter_sunday)
        key, p = f"easter-{'sunday' if sunday else 'week'}-{week}", psalter(week)
    elif count == pentecost:
        key, p = "pentecost", 0
    elif count < first_advent:
        week = 35 - ((first_advent - count).days + 6) // 7
        key, p = f"ordinary-{'sunday' if sunday else 'week'}-{week}", psalter(week)
    elif d < christmas - timedelta(days=1) or (d == christmas - timedelta(days=1) and not evening):
        week = week_from(first_advent)
        key, p = f"advent-{'sunday' if sunday else 'week'}-{week}", psalter(week)
    else:
        key, p = "christmas-octave", psalter(week_from(first_advent))
    return key, "" if p == 0 else str(p)


def occurrences(first_year=1990, last_year=2100):
    """{season key: {(psalter week, weekday, evening)}} over the years given."""
    out = {}
    d, end = date(first_year, 1, 1), date(last_year, 12, 31)
    while d <= end:
        for evening in (False, True):
            key, p = day_info(d, evening)
            out.setdefault(key, set()).add((p, weekday(d), evening))
        d += timedelta(days=1)
    return out
