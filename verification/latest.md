# Independent Nuvio output verification

**Checked:** 2026-12-04T10:39:52.125617+04:00 (Oman time)
**Overall stored outputs:** 3/4 passed
**This run's scope:** backdrops, reels — 1/2 passed

| Output | Result |
|---|---|
| Addon | PASS |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | PASS |

## Addon — PASS
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 112, "dobins_ml_series": 67, "dobins_ta_movie": 118, "dobins_ta_series": 122, "dobins_te_movie": 142, "dobins_te_series": 123, "dobins_hi_movie": 160, "dobins_hi_series": 362}, "source_commit": "8fa4c9efec2341a47dad97b610367675dfb72f6a", "order_checks": {"dobins_ml_movie": {"entries": 112, "order": "release-dates-match", "newest": "2026-12-11", "oldest": "1959-01-01"}, "dobins_ml_series": {"entries": 67, "order": "release-dates-match", "newest": "2026-12-14", "oldest": "2011-01-31"}, "dobins_ta_movie": {"entries": 118, "order": "release-dates-match", "newest": "2026-12-04", "oldest": "1965-01-01"}, "dobins_ta_series": {"entries": 122, "order": "
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "20eb9fac-d01d-41e1-a05d-09fa84150053", "checked_utc": "2026-12-03T22:14:32.284279+00:00", "matched_ids": 603, "playlist_channel_ids": 824, "unresolved_ids": 221, "programmes": 63474}
- **PASS** published XMLTV: {"bytes": 1852683, "channels": 603, "programmes": 63474}
- **PASS** Channel_Matching_Report.csv: {"rows": 824}
- **PASS** Unresolved_Channels.csv: {"rows": 221}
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
      "status": "tamil/movies/cascade",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/spotlight",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/wall",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/gallery",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/filmstrip",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/ribbon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/neon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt18933846\", \"name\": \"Nooru Kodi Vaanavil\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
  

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
