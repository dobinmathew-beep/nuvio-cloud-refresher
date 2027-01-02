#!/usr/bin/env python3
"""Independent black-box audit of the deployed Live Backdrops preview."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from zoneinfo import ZoneInfo
from urllib.request import Request, urlopen
import hashlib
import json
import os
import re
import time

BASE = os.environ.get(
    "BASE_URL",
    "https://nuvio-live-backdrops-preview-git-rebuil-968836-dobinmathew-3454.vercel.app"
).rstrip("/")
SOURCE = "https://83e20802dcf1-indian-streams.baby-beamup.club"
LANGS = {"hindi": "hi", "tamil": "ta", "malayalam": "ml", "telugu": "te"}
BASE_STYLES = "wall cascade spotlight filmstrip gallery ribbon duo polaroid neon towers".split()
EXTRA = "mosaic fan orbit triptych cinema steps cross shelf widescreen diamond".split()
ID = re.compile(r"^(tt\d+|tmdb:\d+)$")
PROMO = re.compile(r"OTT\s*Releases|Hindi\s*Dubbed|promo|unlock|promotional", re.I)


def fetch(url, timeout=40):
    last = None
    for attempt in range(3):
        try:
            headers = {"User-Agent": "Nuvio-Live-Backdrops-Independent-Audit/1.0"}
            if url.startswith(BASE):
                headers["Cache-Control"] = "no-cache"
            req = Request(url, headers=headers)
            with urlopen(req, timeout=timeout) as response:
                return response.status, response.headers, response.read()
        except Exception as exc:
            last = exc
            if attempt < 2:
                time.sleep(2 * (attempt + 1))
    raise RuntimeError(f"{url}: {last}")


def get_feed(lang, kind, snapshot):
    code = LANGS[lang]
    slug = code if kind == "movie" else code + "_series"
    url = f"{SOURCE}/catalog/{kind}/{slug}.json"
    entry = snapshot.get(url)
    if not entry or not isinstance(entry.get("metas"), list):
        raise AssertionError(f"Missing last-good snapshot for {url}")
    metas = entry["metas"]
    valid = []
    for item in metas:
        mid = str(item.get("id", "")).split("||", 1)[0]
        if ID.fullmatch(mid) and item.get("poster") and item.get("type", kind) == kind and not PROMO.search(str(item.get("name", ""))):
            valid.append(item)
    if not valid:
        raise AssertionError(f"No eligible titles in saved catalogue snapshot {url}")
    return {"url": url, "ids": {str(x.get("id", "")).split("||", 1)[0] for x in valid}, "head": str(valid[0].get("id", "")).split("||", 1)[0]}


def validate_status(key, feeds, today, expected_sha):
    lang, kind, style = key
    url = f"{BASE}/status/{lang}/{kind}/{style}.json"
    code, headers, body = fetch(url, timeout=45)
    if code != 200:
        raise AssertionError(f"{url}: HTTP {code}")
    data = json.loads(body)
    for field, expected in (("language", lang), ("kind", kind), ("style", style)):
        if data.get(field) != expected:
            raise AssertionError(f"{url}: {field}={data.get(field)!r}, expected {expected!r}")
    if data.get("day") != today:
        raise AssertionError(f"{url}: stale Oman date {data.get('day')!r}, expected {today}")
    if data.get("state") not in ("live", "cached"):
        raise AssertionError(f"{url}: invalid state {data.get('state')!r}")
    code = LANGS[lang]
    expected_catalog = [code, code + "_series"] if kind == "combined" else code + ("_series" if kind == "series" else "")
    if data.get("catalog") != expected_catalog:
        raise AssertionError(f"{url}: wrong catalogue {data.get('catalog')!r}")
    if data.get("renderVersion") != "catalog-head-v2":
        raise AssertionError(f"{url}: wrong render version {data.get('renderVersion')!r}")
    if expected_sha and data.get("deploymentSha") != expected_sha:
        raise AssertionError(f"{url}: served from deployment {data.get('deploymentSha')!r}, expected commit {expected_sha}")
    if not re.fullmatch(r"[0-9a-f]{64}", str(data.get("hash", ""))) or not isinstance(data.get("bytes"), int) or data["bytes"] <= 1000:
        raise AssertionError(f"{url}: missing image fingerprint")
    titles = data.get("movies", [])
    if not titles:
        raise AssertionError(f"{url}: empty title list")
    kinds = []
    for item in titles:
        mid = str(item.get("id", "")).split("||", 1)[0]
        if not ID.fullmatch(mid) or PROMO.search(str(item.get("name", ""))):
            raise AssertionError(f"{url}: invalid/promotional title {item!r}")
        item_kind = item.get("type")
        if kind == "movies" and item_kind != "movie":
            raise AssertionError(f"{url}: movie collection contains {item_kind}")
        if kind == "series" and item_kind != "series":
            raise AssertionError(f"{url}: series collection contains {item_kind}")
        source = feeds[(lang, "movie" if item_kind == "movie" else "series")]
        if mid not in source["ids"]:
            raise AssertionError(f"{url}: title {mid} is outside its approved catalogue")
        kinds.append(item_kind)
    if kind == "combined" and kinds != ["movie" if i % 2 == 0 else "series" for i in range(len(kinds))]:
        raise AssertionError(f"{url}: combined catalogue is not movie/series interleaved")
    if kind in ("movies", "combined"):
        centre = data.get("centerMovie") or {}
        expected_head = feeds[(lang, "movie")]["head"]
        if centre.get("id") != expected_head or centre.get("selection") != "catalog-order" or centre.get("catalogRank") != 0:
            raise AssertionError(f"{url}: stale/wrong centre; expected {expected_head}, got {centre}")
        if type(data.get("centerSlot")) is not int:
            raise AssertionError(f"{url}: centre slot is missing")
    elif data.get("centerMovie") is not None:
        raise AssertionError(f"{url}: series-only collection unexpectedly has a movie centre")
    return {"key": "/".join(key), "hash": data["hash"], "bytes": data["bytes"], "state": data["state"]}


def validate_image(key, status_by_key):
    lang, kind, style = key
    path = f"/backdrops/{lang}/{kind}/{style}.jpg"
    code, headers, body = fetch(BASE + path, timeout=45)
    if code != 200 or not body.startswith(b"\xff\xd8\xff") or len(body) <= 1000:
        raise AssertionError(f"{path}: not a valid JPEG (HTTP {code}, {len(body)} bytes)")
    expected = status_by_key[(lang, kind, style)]
    digest = hashlib.sha256(body).hexdigest()
    if digest != expected["hash"] or len(body) != expected["bytes"]:
        raise AssertionError(path + ": JPEG fingerprint mismatch: expected " + expected["hash"] + "/" + str(expected["bytes"]) + ", got " + digest + "/" + str(len(body)))
    return path


def main():
    today = datetime.now(ZoneInfo("Asia/Muscat")).date().isoformat()
    _, _, snapshot_body = fetch(BASE + "/catalog-cache.json", timeout=20)
    snapshot_doc = json.loads(snapshot_body)
    snapshot = snapshot_doc.get("catalogs", {})
    if len(snapshot) != 8:
        raise AssertionError(f"Expected eight last-good catalogue snapshots, found {len(snapshot)}")
    feeds = {
        (lang, kind): get_feed(lang, kind, snapshot)
        for lang in LANGS for kind in ("movie", "series")
    }
    keys = []
    for lang in LANGS:
        for kind in ("movies", "series", "combined"):
            styles = BASE_STYLES + (EXTRA if kind == "combined" else [])
            keys.extend((lang, kind, style) for style in styles)
    expected_sha = os.environ.get("EXPECTED_DEPLOYMENT_SHA") or os.environ.get("GITHUB_SHA")
    with ThreadPoolExecutor(max_workers=4) as pool:
        statuses = list(pool.map(lambda key: validate_status(key, feeds, today, expected_sha), keys))
    status_by_key = {tuple(item["key"].split("/")): item for item in statuses}
    image_keys = list(keys)
    with ThreadPoolExecutor(max_workers=4) as pool:
        images = list(pool.map(lambda key: validate_image(key, status_by_key), image_keys))
    print(json.dumps({
        "preview": BASE,
        "deployment_sha": expected_sha,
        "day_oman": today,
        "status_routes_verified": len(statuses),
        "jpeg_routes_verified": len(images),
        "centre_titles": {lang: feeds[(lang, "movie")]["head"] for lang in LANGS},
        "states": {state: sum(1 for row in statuses if row["state"] == state) for state in ("live", "cached")},
        "errors": []
    }, indent=2))


if __name__ == "__main__":
    main()
