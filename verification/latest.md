# Independent Nuvio output verification

**Checked:** 2026-12-30T23:37:05.600709+04:00 (Oman time)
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
- **PASS** public status and freshness: {"revision": "9330df9b-43e8-4a6e-9d10-3c64dbef25ec", "checked_utc": "2026-12-30T19:00:09.912416+00:00", "matched_ids": 604, "playlist_channel_ids": 833, "unresolved_ids": 229, "programmes": 66361}
- **PASS** published XMLTV: {"bytes": 2723907, "channels": 604, "programmes": 66361}
- **PASS** Channel_Matching_Report.csv: {"rows": 833}
- **PASS** Unresolved_Channels.csv: {"rows": 229}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4095}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml", "sundirectgo.xml"]}

## Backdrops — FAIL
{
  "day": "2026-12-30",
  "statuses": 160,
  "images": 16,
  "states": {
    "live": 130,
    "cached": 0
  },
  "errors": [
    {
      "status": "telugu/movies/wall",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt28666886\", \"name\": \"Vrushakarma\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/spotlight",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt28666886\", \"name\": \"Vrushakarma\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/cascade",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt28666886\", \"name\": \"Vrushakarma\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/filmstrip",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt28666886\", \"name\": \"Vrushakarma\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/gallery",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt28666886\", \"name\": \"Vrushakarma\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/ribbon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt28666886\", \"name\": \"Vrushakarma\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/duo",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt28666886\", \"name\": \"Vrushakarma\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/neon",
      "e

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
