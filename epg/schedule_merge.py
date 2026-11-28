"""Merge schedules from independently matched EPG providers without overlapping entries."""
from collections import Counter


def merge_choices(choices):
    """Keep the highest-scoring source as primary and fill only non-overlapping gaps.

    Each choice is (score, source, source_id, method, programmes, source_overlaps).
    Programme tuples are (start, stop, XMLTV element). A lower-ranked provider
    never replaces an already accepted interval; it can only add a disjoint entry.
    """
    ranked = sorted(choices, key=lambda item: item[0], reverse=True)
    if not ranked:
        raise ValueError("at least one schedule choice is required")
    primary = ranked[0]
    selected = []
    used = Counter()
    skipped = Counter()
    for score, source, source_id, method, programmes, overlaps in ranked:
        for start, stop, programme in programmes:
            if stop <= start:
                skipped[source] += 1
                continue
            if all(stop <= existing_start or start >= existing_stop
                   for existing_start, existing_stop, *_ in selected):
                selected.append((start, stop, programme, source, source_id, method))
                used[source] += 1
            else:
                skipped[source] += 1
    selected.sort(key=lambda item: (item[0], item[1], item[3]))
    return primary, selected, dict(used), dict(skipped)
