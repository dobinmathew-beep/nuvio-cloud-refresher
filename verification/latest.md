# Independent Nuvio output verification

**Checked:** 2026-12-25T02:45:51.582306+04:00 (Oman time)
**Overall stored outputs:** 1/4 passed
**This run's scope:** backdrops, reels — 0/2 passed

| Output | Result |
|---|---|
| Addon | FAIL |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | FAIL |

## Addon — FAIL
- **FAIL** public manifest: "HTTP Error 402: Payment Required"
- **FAIL** all eight public catalog endpoints: "HTTP Error 402: Payment Required"
- **FAIL** public health endpoint: "HTTP Error 402: Payment Required"

## Epg — PASS
- **PASS** public status and freshness: {"revision": "9d7b94cc-634b-440e-ae01-11b9fcf63e82", "checked_utc": "2026-12-24T20:40:45.502463+00:00", "matched_ids": 599, "playlist_channel_ids": 825, "unresolved_ids": 226, "programmes": 64092}
- **PASS** published XMLTV: {"bytes": 1783358, "channels": 599, "programmes": 64092}
- **PASS** Channel_Matching_Report.csv: {"rows": 825}
- **PASS** Unresolved_Channels.csv: {"rows": 226}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4321}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — FAIL
{
  "day": "2026-12-25",
  "statuses": 160,
  "images": 16,
  "states": {
    "live": 130,
    "cached": 0
  },
  "errors": [
    {
      "status": "tamil/movies/wall",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/cascade",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/filmstrip",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/spotlight",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/ribbon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/duo",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/gallery",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/polaroid",
      "error": "inc

## Reels — FAIL
- **PASS** hindi: 50.0
- **FAIL** tamil: "public bytes/hash differ from media manifest"
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
