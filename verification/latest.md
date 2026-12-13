# Independent Nuvio output verification

**Checked:** 2026-12-13T13:23:28.043948+04:00 (Oman time)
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
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 136, "dobins_ml_series": 64, "dobins_ta_movie": 137, "dobins_ta_series": 154, "dobins_te_movie": 155, "dobins_te_series": 136, "dobins_hi_movie": 174, "dobins_hi_series": 561}, "source_commit": "dd407d287c763cd1a490baee43fdcadfae498cc5", "order_checks": {"dobins_ml_movie": {"entries": 136, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 64, "order": "canonical-newest-to-oldest-order-match", "newest": "2026-12-14", "oldest": "2011-01-31"}, "dobins_ta_movie": {"entries": 137, "order": "canonical-newest-to-oldest-order-match", "newest": "2026-12-12", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "da493888-f1c0-47f8-b3fc-5029c6baa775", "checked_utc": "2026-12-13T08:28:31.306542+00:00", "matched_ids": 594, "playlist_channel_ids": 820, "unresolved_ids": 226, "programmes": 71438}
- **PASS** published XMLTV: {"bytes": 2143986, "channels": 594, "programmes": 71438}
- **PASS** Channel_Matching_Report.csv: {"rows": 820}
- **PASS** Unresolved_Channels.csv: {"rows": 226}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4284}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "open-india.xml", "pw.xml", "samsung-in.xml", "sundirectgo.xml"]}

## Backdrops — FAIL
{
  "day": "2026-12-13",
  "statuses": 160,
  "images": 16,
  "states": {
    "live": 130,
    "cached": 0
  },
  "errors": [
    {
      "status": "tamil/movies/wall",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt49855692\", \"name\": \"John Doe\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/cascade",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt49855692\", \"name\": \"John Doe\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/spotlight",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt49855692\", \"name\": \"John Doe\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/filmstrip",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt49855692\", \"name\": \"John Doe\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/gallery",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt49855692\", \"name\": \"John Doe\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/ribbon",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt49855692\", \"name\": \"John Doe\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/duo",
      "error": "incorrect current catalog-head centre movie: {\"expected_id\": \"tmdb:1822586\", \"actual_center\": {\"id\": \"tt49855692\", \"name\": \"John Doe\", \"selection\": \"catalog-order\", \"catalogRank\": 0}, \"renderVersion\": \"catalog-head-v2\"}"
    },
    {
      "status": "tamil/movies/polaroid",
      "error": "incorrect current

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
