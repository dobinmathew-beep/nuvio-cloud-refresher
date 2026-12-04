"""Canonical release ordering for all eight regional movie and series catalogs."""
import re
from datetime import datetime
from zoneinfo import ZoneInfo

_DATE = re.compile(r"^\\d{4}-\\d{2}-\\d{2}$")


def _today_muscat():
    return datetime.now(ZoneInfo("Asia/Muscat")).date().isoformat()


def _valid_dates(values):
    """Normalize date or ISO datetime values and discard invalid/missing dates."""
    result = []
    for value in values:
        day = str(value or "")[:10]
        if _DATE.fullmatch(day):
            result.append(day)
    return result


def _availability_dates(item, kind):
    availability = item.get("availability") or []
    return [
        entry.get("date")
        for entry in availability
        if isinstance(entry, dict)
        and entry.get("kind") == kind
        and entry.get("date")
    ]


def series_catalog_sort_date(item):
    """Use the newest verified digital/episode date for a series."""
    dates = _valid_dates([
        item.get("latestEpisodeReleasedAt"),
        item.get("latestEpisodeReleaseDate"),
        item.get("releaseDate"),
        item.get("ottDate"),
        *_availability_dates(item, "digital"),
    ])
    return max(dates) if dates else ""


def movie_catalog_sort_date(item):
    """Use the first theatrical date unless a later digital date supersedes it."""
    theatrical = _valid_dates([
        *_availability_dates(item, "theatrical"),
        *(entry.get("date") for entry in item.get("theatricalReleases", [])
          if isinstance(entry, dict)),
        item.get("originalReleaseDate"),
        item.get("theatricalReleaseDate"),
    ])
    digital = _valid_dates([
        *_availability_dates(item, "digital"),
        item.get("ottDate"),
        item.get("digitalReleaseDate"),
        item.get("ottReleaseDate"),
        item.get("releaseDate") if item.get("releaseKind") == "digital" else None,
    ])
    first_theatrical = min(theatrical) if theatrical else ""
    latest_digital = max(digital) if digital else ""
    if first_theatrical or latest_digital:
        return max(first_theatrical, latest_digital)
    physical = _valid_dates([
        *_availability_dates(item, "physical"),
        *(entry.get("date") for entry in item.get("physicalReleases", [])
          if isinstance(entry, dict)),
    ])
    if physical:
        return max(physical)
    return max(_valid_dates([item.get("releaseDate"), item.get("ottDate")]), default="")


def movie_catalog_sort_phase(item, today=None):
    """1 = upcoming/pre-digital/theatrical; 0 = already digitally released.

    Series deliberately remain in their own date-only ordering group. A movie
    moves to the released-digital group only when verified digital evidence has
    a date on or before the Oman-local catalog date. Future OTT dates stay in
    the pre-digital group.
    """
    if item.get("type") != "movie":
        return 1
    today = today or _today_muscat()
    digital = _valid_dates([
        *_availability_dates(item, "digital"),
        item.get("ottDate"),
        item.get("digitalReleaseDate"),
        item.get("ottReleaseDate"),
        item.get("releaseDate") if item.get("releaseKind") == "digital" else None,
    ])
    return 0 if any(day <= today for day in digital) else 1


def catalog_sort_date(item):
    """Canonical date used by both the publisher and its public ordering audit."""
    if item.get("type") == "series":
        return series_catalog_sort_date(item)
    return movie_catalog_sort_date(item)


def catalog_sort_phase(item, today=None):
    """Shared catalog phase; all series remain in their episode-date group."""
    return movie_catalog_sort_phase(item, today)


def catalog_sort_key(item, today=None):
    """Phase first, then newest date; undated entries remain at the end."""
    day = catalog_sort_date(item)
    phase = catalog_sort_phase(item, today)
    return (phase, bool(day), day, str(item.get("name") or "").casefold())
