# Independent Nuvio output verification

**Checked:** 2026-12-27T09:51:12.333007+04:00 (Oman time)
**Overall stored outputs:** 2/4 passed
**This run's scope:** addon, epg, backdrops, reels — 2/4 passed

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
- **PASS** public status and freshness: {"revision": "f783162c-8ad9-4f81-8d5d-17000b8fee91", "checked_utc": "2026-12-27T05:30:31.197243+00:00", "matched_ids": 602, "playlist_channel_ids": 832, "unresolved_ids": 230, "programmes": 49411}
- **PASS** published XMLTV: {"bytes": 1810934, "channels": 602, "programmes": 49411}
- **PASS** Channel_Matching_Report.csv: {"rows": 832}
- **PASS** Unresolved_Channels.csv: {"rows": 230}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 3752}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "jiotv.xml", "open-india.xml", "pw.xml", "samsung-in.xml", "sundirectgo.xml", "sunnxt.xml", "tvepg-all.xml"]}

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
      "status": "tamil/movies/wall",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/cascade",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/spotlight",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/filmstrip",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/ribbon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/gallery",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/neon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1860672\", \"actual_center\": {\"id\": \"tt41687980\", \"name\": \"Appa Kutty\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/polaroid",
      "error": "in

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
