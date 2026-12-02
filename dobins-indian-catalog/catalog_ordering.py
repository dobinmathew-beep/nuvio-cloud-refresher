"""Shared release-date ordering rules for Indian regional series catalogs."""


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
