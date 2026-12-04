"""Shared release-date ordering rules for Indian regional catalogs."""
import re


def series_catalog_sort_date(item):
    """Return the publisher's series ordering date.

    A verified latest episode takes precedence, followed by the source's
    current release event, then the original OTT date as a last fallback.
    """
    return str(
        item.get("latestEpisodeReleasedAt")
        or item.get("releaseDate")
        or item.get("ottDate")
        or ""
    )[:10]

def movie_catalog_sort_phase(item, today):
    """0 = already digitally released; 1 = upcoming/theatrical/pre-digital."""
    if item.get("type") != "movie":
        return 1
    availability = item.get("availability") or []
    digital = [
        entry.get("date")
        for entry in availability
        if isinstance(entry, dict) and entry.get("kind") == "digital" and entry.get("date")
    ]
    if item.get("ottDate"):
        digital.append(item.get("ottDate"))
    elif item.get("releaseKind") == "digital":
        digital.append(item.get("releaseDate"))
    dates = sorted({
        str(value)[:10]
        for value in digital
        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(value or "")[:10])
    })
    return 0 if dates and dates[0] <= today else 1
