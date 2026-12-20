# Independent Nuvio output verification

**Checked:** 2026-12-20T22:30:56.794393+04:00 (Oman time)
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
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 138, "dobins_ml_series": 66, "dobins_ta_movie": 141, "dobins_ta_series": 154, "dobins_te_movie": 158, "dobins_te_series": 137, "dobins_hi_movie": 183, "dobins_hi_series": 570}, "source_commit": "d7ca04cfc518f6d5a662ba6e179f3acadf9580d5", "order_checks": {"dobins_ml_movie": {"entries": 138, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 66, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-02", "oldest": "1970-01-01"}, "dobins_ta_movie": {"entries": 141, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-06", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "4d8c5da7-00d5-4bbc-a679-7196d8d48016", "checked_utc": "2026-12-20T18:08:59.787771+00:00", "matched_ids": 601, "playlist_channel_ids": 822, "unresolved_ids": 221, "programmes": 67085}
- **PASS** published XMLTV: {"bytes": 1775284, "channels": 601, "programmes": 67085}
- **PASS** Channel_Matching_Report.csv: {"rows": 822}
- **PASS** Unresolved_Channels.csv: {"rows": 221}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4445}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — FAIL
"HTTP Error 520: <none>"

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
