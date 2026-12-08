# Independent Nuvio output verification

**Checked:** 2026-12-08T17:06:19.619288+04:00 (Oman time)
**Overall stored outputs:** 3/4 passed
**This run's scope:** addon — 1/1 passed

| Output | Result |
|---|---|
| Addon | PASS |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | PASS |

## Addon — PASS
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 133, "dobins_ml_series": 64, "dobins_ta_movie": 123, "dobins_ta_series": 156, "dobins_te_movie": 146, "dobins_te_series": 138, "dobins_hi_movie": 166, "dobins_hi_series": 563}, "source_commit": "6aa211c86e2861a2cc3b819a1262ab145d7c161b", "order_checks": {"dobins_ml_movie": {"entries": 133, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 64, "order": "canonical-newest-to-oldest-order-match", "newest": "2026-12-14", "oldest": "2011-01-31"}, "dobins_ta_movie": {"entries": 123, "order": "canonical-newest-to-oldest-order-match", "newest": "2026-12-07", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "39ae3673-b296-4580-ae4a-e4bbe3165ff3", "checked_utc": "2026-12-08T12:46:08.725271+00:00", "matched_ids": 595, "playlist_channel_ids": 827, "unresolved_ids": 232, "programmes": 65889}
- **PASS** published XMLTV: {"bytes": 1865541, "channels": 595, "programmes": 65889}
- **PASS** Channel_Matching_Report.csv: {"rows": 827}
- **PASS** Unresolved_Channels.csv: {"rows": 232}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4484}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["India_EPG.xml", "airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml"]}

## Backdrops — FAIL
{
  "day": "2026-12-08",
  "statuses": 160,
  "images": 16,
  "states": {
    "live": 130,
    "cached": 0
  },
  "errors": [
    {
      "status": "tamil/movies/cascade",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt32909364\", \"name\": \"Mookuthi Amman 2\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/wall",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt32909364\", \"name\": \"Mookuthi Amman 2\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/filmstrip",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt32909364\", \"name\": \"Mookuthi Amman 2\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/spotlight",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt32909364\", \"name\": \"Mookuthi Amman 2\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/ribbon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt32909364\", \"name\": \"Mookuthi Amman 2\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/gallery",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt32909364\", \"name\": \"Mookuthi Amman 2\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/towers",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt32909364\", \"name\": \"Mookuthi Amman 2\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status":

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
