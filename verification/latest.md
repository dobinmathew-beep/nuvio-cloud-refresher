# Independent Nuvio output verification

**Checked:** 2026-12-04T23:18:19.426164+04:00 (Oman time)
**Overall stored outputs:** 2/4 passed
**This run's scope:** addon — 0/1 passed

| Output | Result |
|---|---|
| Addon | FAIL |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | PASS |

## Addon — FAIL
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **FAIL** all eight public catalog endpoints: "catalog release-order verification failed: [{\"catalog\": \"dobins_ml_movie\", \"error\": \"dobins_ml_movie is not newest-to-oldest at index 19: 2026-10-09 then 2026-10-16\"}, {\"catalog\": \"dobins_ml_series\", \"error\": \"dobins_ml_series is not newest-to-oldest at index 6: 2026-10-01 then 2026-12-03\"}, {\"catalog\": \"dobins_ta_movie\", \"error\": \"dobins_ta_movie is not newest-to-oldest at index 15: 2026-10-01 then 2026-10-09\"}, {\"catalog\": \"dobins_ta_series\", \"error\": \"dobins_ta_series is not newest-to-oldest at index 10: 2026-10-02 then 2026-12-03\"}, {\"catalog\": \"dobins_te_movie\", \"error\": \"dobins_te_movie is not newest-to-oldest at index 8: 2026-10-09 then 2026-11-
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "10cb99b8-4387-47b0-9d96-6355dfaa67f8", "checked_utc": "2026-12-04T18:55:57.731672+00:00", "matched_ids": 600, "playlist_channel_ids": 825, "unresolved_ids": 225, "programmes": 66927}
- **PASS** published XMLTV: {"bytes": 2016020, "channels": 600, "programmes": 66927}
- **PASS** Channel_Matching_Report.csv: {"rows": 825}
- **PASS** Unresolved_Channels.csv: {"rows": 225}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4481}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — FAIL
{
  "day": "2026-12-04",
  "statuses": 160,
  "images": 16,
  "states": {
    "live": 130,
    "cached": 0
  },
  "errors": [
    {
      "status": "tamil/movies/wall",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/cascade",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/spotlight",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/filmstrip",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/gallery",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/ribbon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/polaroid",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    }

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
