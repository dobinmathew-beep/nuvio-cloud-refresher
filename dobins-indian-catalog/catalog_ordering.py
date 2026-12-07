"""Canonical, type-aware release ordering for all eight regional catalogs.

Movies: order every title by its newest verified release event. Start with the
latest theatrical date; when a later OTT/digital date is verified, that date
becomes the sort date. A still later theatrical or digital event moves it again.
Series: use the latest verified digital release/episode date so newly released seasons and episodes rank correctly.
"""
import re
from datetime import datetime
from zoneinfo import ZoneInfo

_DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def _today_muscat():
    return datetime.now(ZoneInfo("Asia/Muscat")).date().isoformat()


def _valid_dates(values):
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


def _theatrical_dates(item):
    """Only explicit theatrical evidence may classify a movie as theatrical."""
    dates = [
        *_availability_dates(item, "theatrical"),
        *(entry.get("date") for entry in item.get("theatricalReleases", [])
          if isinstance(entry, dict)),
        item.get("theatricalReleaseDate"),
    ]
    if item.get("hasTheatricalRelease"):
        dates.append(item.get("originalReleaseDate"))
    if item.get("releaseKind") == "theatrical":
        dates.append(item.get("releaseDate"))
    return _valid_dates(dates)


def _digital_dates(item):
    """Verified digital dates; never mistake a theatrical/physical date for OTT."""
    dates = _valid_dates([
        *_availability_dates(item, "digital"),
        # Catalog ottDate is explicitly the digital date, even when the
        # preferred display releaseKind remains theatrical.
        item.get("ottDate"),
        item.get("digitalReleaseDate"),
        item.get("ottReleaseDate"),
        item.get("latestDigitalReleaseDate"),
    ])
    # releaseDate is a last-resort fallback only. It may be the original
    # theatrical date even when releaseKind has since become digital.
    if not dates and item.get("releaseKind") == "digital":
        dates = _valid_dates([item.get("releaseDate")])
    return dates


def _first_digital_date(item):
    """Earliest verified digital date, used only to decide whether OTT is upcoming."""
    dates = _digital_dates(item)
    return min(dates) if dates else ""


def _latest_digital_date(item):
    """Latest verified digital arrival, used for chronological catalog ordering."""
    dates = _digital_dates(item)
    return max(dates) if dates else ""


def series_catalog_sort_date(item, today=None):
    """Use the newest verified digital release or released episode date."""
    # Episode-level dates are authoritative when available: a series with a
    # newly released season must not remain ranked by its original premiere.
    episode_dates = _valid_dates([
        item.get("latestEpisodeReleasedAt"),
        item.get("latestEpisodeReleaseDate"),
    ])
    digital_dates = _digital_dates(item)
    today = today or _today_muscat()
    released_digital_dates = [day for day in digital_dates if day <= today]
    if episode_dates or released_digital_dates:
        return max([*episode_dates, *released_digital_dates])
    if digital_dates:
        # A series with no released episode yet may still be an upcoming
        # digital premiere; retain its verified future premiere date.
        return max(digital_dates)
    # Fallback only when the record has no explicit OTT/episode evidence.
    return max(_valid_dates([
        item.get("releaseDate") if item.get("releaseKind") == "digital" else None,
        item.get("firstAired"),
        item.get("premiereDate"),
    ]), default="")


def movie_catalog_sort_date(item):
    """Use the newest verified theatrical or OTT/digital release event."""
    theatrical = _theatrical_dates(item)
    latest_theatrical = max(theatrical) if theatrical else ""
    latest_digital = _latest_digital_date(item)
    if latest_theatrical or latest_digital:
        return max(latest_theatrical, latest_digital)
    physical = _valid_dates([
        *_availability_dates(item, "physical"),
        *(entry.get("date") for entry in item.get("physicalReleases", [])
          if isinstance(entry, dict)),
    ])
    if physical:
        return max(physical)
    return max(_valid_dates([
        item.get("releaseDate") if item.get("releaseKind") not in ("theatrical", "physical") else None,
    ]), default="")


def movie_catalog_sort_phase(item, today=None):
    """3 theatrical-first, 2 upcoming OTT-only, 1 released OTT, 0 undated/other."""
    if item.get("type") != "movie":
        return 1
    today = today or _today_muscat()
    theatrical = _theatrical_dates(item)
    first_digital = _first_digital_date(item)
    # Any verified theatrical release keeps the movie in the theatrical group,
    # even when its OTT release has already happened. The later of the first
    # theatrical and first digital dates still determines its position within
    # that group via movie_catalog_sort_date().
    if theatrical:
        return 3
    if first_digital and first_digital > today:
        return 2
    if first_digital:
        return 1
    physical = _valid_dates([
        *_availability_dates(item, "physical"),
        *(entry.get("date") for entry in item.get("physicalReleases", [])
          if isinstance(entry, dict)),
    ])
    return 0 if physical or movie_catalog_sort_date(item) else -1


def catalog_sort_phase(item, today=None):
    return movie_catalog_sort_phase(item, today)


def catalog_sort_date(item, today=None):
    if item.get("type") == "series":
        return series_catalog_sort_date(item, today)
    return movie_catalog_sort_date(item)


def catalog_sort_key(item, today=None):
    """Sort all titles by the newest applicable release event, newest first."""
    day = catalog_sort_date(item, today)
    return (bool(day), day, str(item.get("name") or "").casefold())


def normalize_catalog_sort_date(item, today=None):
    """Expose the exact date used for ordering as the catalog's releaseDate.

    Keep the source/premiere date separately when normalization changes it, so
    the display date and the chronological position cannot contradict each other.
    """
    day = catalog_sort_date(item, today)
    if day:
        original = item.get("releaseDate")
        if original and str(original)[:10] != day:
            item.setdefault("sourceReleaseDate", original)
        original_info = item.get("releaseInfo")
        if original_info and str(original_info)[:10] != day:
            item.setdefault("sourceReleaseInfo", original_info)
        # Stremio-compatible clients commonly sort by releaseInfo rather than
        # private releaseDate/catalogSortDate fields. Publish the same date.
        item["releaseDate"] = day
        item["releaseInfo"] = day
        item["catalogSortDate"] = day
    return day

# Rebuild trigger: rerun all eight catalogs after the chronological-order regression tests and publication gates are corrected.
