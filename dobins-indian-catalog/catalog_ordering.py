"""Canonical newest-to-oldest release-date ordering for all eight regional catalogs."""
import re

_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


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
    """Use the newest verified digital date for a series.

    Latest released episode is the best signal for a currently running series.
    Provider digital/release dates and the original OTT date are fallbacks.
    """
    dates = _valid_dates([
        item.get("latestEpisodeReleasedAt"),
        item.get("latestEpisodeReleaseDate"),
        item.get("releaseDate"),
        item.get("ottDate"),
        *_availability_dates(item, "digital"),
    ])
    return max(dates) if dates else ""


def movie_catalog_sort_date(item):
    """Use the later of theatrical and digital release dates for a movie.

    This makes a later OTT premiere supersede the theatrical date, while
    retaining theatrical dates for titles without a verified digital date.
    """
    theatrical = _valid_dates([
        *_availability_dates(item, "theatrical"),
        *(entry.get("date") for entry in item.get("theatricalReleases", [])
          if isinstance(entry, dict)),
        item.get("originalReleaseDate"),
        item.get("theatricalReleaseDate"),
    ])
    digital = _valid_dates([
        *_availability_dates(item, "digital"),
        item.get("ottDate") if item.get("releaseKind") == "digital" else None,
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


def catalog_sort_date(item):
    """Canonical date used by both the publisher and its ordering audit."""
    if item.get("type") == "series":
        return series_catalog_sort_date(item)
    return movie_catalog_sort_date(item)


def catalog_sort_key(item):
    """Newest dated title first; undated entries last, stable by display name."""
    day = catalog_sort_date(item)
    return (bool(day), day, str(item.get("name") or "").casefold())
