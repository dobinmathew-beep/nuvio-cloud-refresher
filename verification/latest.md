# Independent Nuvio output verification

**Checked:** 2026-12-01T06:15:50.693691+04:00 (Oman time)
**Overall:** 3/4 outputs passed

| Output | Result |
|---|---|
| Addon | PASS |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | PASS |

## Addon — PASS
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 50, "dobins_ml_series": 50, "dobins_ta_movie": 50, "dobins_ta_series": 50, "dobins_te_movie": 50, "dobins_te_series": 50, "dobins_hi_movie": 50, "dobins_hi_series": 50}}
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "e5ad22dc-c64a-472c-b684-9f10cd3abe56", "checked_utc": "2026-12-01T00:03:25.242529+00:00", "matched_ids": 616, "playlist_channel_ids": 860, "unresolved_ids": 244, "programmes": 66098}
- **PASS** published XMLTV: {"bytes": 1848212, "channels": 616, "programmes": 66098}
- **PASS** Channel_Matching_Report.csv: {"rows": 860}
- **PASS** Unresolved_Channels.csv: {"rows": 244}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4644}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — FAIL
{
  "day": "2026-12-01",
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
      "status": "tamil/movies/spotlight",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/cascade",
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
      "status": "tamil/movies/duo",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
   

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
