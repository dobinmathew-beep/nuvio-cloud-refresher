# Independent Nuvio output verification

**Checked:** 2027-01-01T11:00:16.573743+04:00 (Oman time)
**Overall stored outputs:** 1/4 passed
**This run's scope:** addon, epg, backdrops, reels — 1/4 passed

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
- **PASS** public status and freshness: {"revision": "3c66029c-9c3f-4758-ac2e-ecd7e882b769", "checked_utc": "2027-01-01T04:28:47.124751+00:00", "matched_ids": 602, "playlist_channel_ids": 833, "unresolved_ids": 231, "programmes": 66163}
- **PASS** published XMLTV: {"bytes": 2661957, "channels": 602, "programmes": 66163}
- **PASS** Channel_Matching_Report.csv: {"rows": 833}
- **PASS** Unresolved_Channels.csv: {"rows": 231}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4086}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml", "sundirectgo.xml"]}

## Backdrops — FAIL
{
  "day": "2027-01-01",
  "statuses": 160,
  "images": 16,
  "states": {
    "live": 130,
    "cached": 0
  },
  "errors": [
    {
      "status": "telugu/movies/wall",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt43731538\", \"name\": \"Alias Rukmini\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/cascade",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt43731538\", \"name\": \"Alias Rukmini\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/spotlight",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt43731538\", \"name\": \"Alias Rukmini\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/filmstrip",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt43731538\", \"name\": \"Alias Rukmini\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/ribbon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt43731538\", \"name\": \"Alias Rukmini\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/gallery",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt43731538\", \"name\": \"Alias Rukmini\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/duo",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1787235\", \"actual_center\": {\"id\": \"tt43731538\", \"name\": \"Alias Rukmini\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "telugu/movies/p

## Reels — FAIL
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **FAIL** malayalam: "stale reel opening: expected tt39390509 (Many Many Happy Returns), got tt40919730"
- **PASS** telugu: 50.0
