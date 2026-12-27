# Independent Nuvio output verification

**Checked:** 2026-12-27T06:25:23.302056+04:00 (Oman time)
**Overall stored outputs:** 2/4 passed
**This run's scope:** addon — 0/1 passed

| Output | Result |
|---|---|
| Addon | FAIL |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | PASS |

## Addon — FAIL
- **FAIL** public manifest: "HTTP Error 402: Payment Required"
- **FAIL** all eight public catalog endpoints: "HTTP Error 402: Payment Required"
- **FAIL** public health endpoint: "HTTP Error 402: Payment Required"

## Epg — PASS
- **PASS** public status and freshness: {"revision": "d14616bd-9607-4cd0-bf5f-375d4e061c0e", "checked_utc": "2026-12-27T01:15:38.970507+00:00", "matched_ids": 602, "playlist_channel_ids": 832, "unresolved_ids": 230, "programmes": 48811}
- **PASS** published XMLTV: {"bytes": 1666526, "channels": 602, "programmes": 48811}
- **PASS** Channel_Matching_Report.csv: {"rows": 832}
- **PASS** Unresolved_Channels.csv: {"rows": 230}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 3935}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml", "sundirectgo.xml", "sunnxt.xml"]}

## Backdrops — FAIL
{
  "day": "2026-12-27",
  "statuses": 160,
  "images": 16,
  "states": {
    "live": 100,
    "cached": 0
  },
  "errors": [
    {
      "status": "tamil/movies/filmstrip",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/wall",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/spotlight",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/cascade",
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
      "status": "tamil/movies/ribbon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/polaroid",
      "error": "inc

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
