#!/usr/bin/env python3
"""Refresh a small last-good snapshot for all eight regional catalogues."""
from datetime import datetime, timezone
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import json
import os
import re
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "public" / "catalog-cache.json"
SOURCE = "https://83e20802dcf1-indian-streams.baby-beamup.club"
LANGUAGES = {"hindi": "hi", "tamil": "ta", "malayalam": "ml", "telugu": "te"}
ID = re.compile(r"^(tt\d+|tmdb:\d+)")
PROMO = re.compile(r"OTT\s*Releases|Hindi\s*Dubbed|promo|unlock", re.I)


def read_catalog(language, kind):
    code = LANGUAGES[language]
    slug = code if kind == "movie" else code + "_series"
    url = f"{SOURCE}/catalog/{kind}/{slug}.json"
    request = urllib.request.Request(url, headers={"User-Agent": "Nuvio-Live-Backdrops-Cache/1.0"})
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.loads(response.read())
    metas = data.get("metas", [])
    expected = kind
    eligible = [
        item for item in metas
        if ID.match(str(item.get("id", "")).split("||", 1)[0])
        and item.get("poster")
        and item.get("type", expected) == expected
        and not PROMO.search(str(item.get("name", "")))
    ]
    if len(eligible) < 2:
        raise RuntimeError(f"{language}/{kind}: catalogue returned fewer than two eligible titles")
    return url, {"checked_at": datetime.now(timezone.utc).isoformat(), "metas": metas}


def main():
    jobs = [(language, kind) for language in LANGUAGES for kind in ("movie", "series")]
    with ThreadPoolExecutor(max_workers=4) as pool:
        results = list(pool.map(lambda item: read_catalog(*item), jobs))
    previous = json.loads(OUT.read_text()) if OUT.exists() else {"version": 1, "catalogs": {}}
    catalogs = dict(previous.get("catalogs", {}))
    catalogs.update(dict(results))
    payload = {
        "version": 1,
        "checked_at": datetime.now(timezone.utc).isoformat(),
        "catalogs": catalogs
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix="catalog-cache-", suffix=".json", dir=OUT.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(payload, handle, ensure_ascii=False, separators=(",", ":"))
            handle.write("\n")
        os.replace(temporary, OUT)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)
    print(f"Saved {len(catalogs)} last-good catalogue snapshots ({sum(len(v['metas']) for v in catalogs.values())} entries).")


if __name__ == "__main__":
    main()
