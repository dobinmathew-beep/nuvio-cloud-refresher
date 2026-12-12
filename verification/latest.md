# Independent Nuvio output verification

**Checked:** 2026-12-12T23:38:19.139521+04:00 (Oman time)
**Overall stored outputs:** 1/4 passed
**This run's scope:** epg — 1/1 passed

| Output | Result |
|---|---|
| Addon | FAIL |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | FAIL |

## Addon — FAIL
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **FAIL** all eight public catalog endpoints: "catalog release-order verification failed: [{\"catalog\": \"dobins_ta_series\", \"error\": \"dobins_ta_series public order differs from canonical newest-to-oldest order at index 1: expected tt44914967, got tt7084920\"}, {\"catalog\": \"dobins_te_series\", \"error\": \"dobins_te_series public order differs from canonical newest-to-oldest order at index 1: expected tt44841089, got tt7805494\"}]"
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "fda3652b-2861-46d9-a442-6fda08630244", "checked_utc": "2026-12-12T19:36:43.467623+00:00", "matched_ids": 599, "playlist_channel_ids": 828, "unresolved_ids": 229, "programmes": 63835}
- **PASS** published XMLTV: {"bytes": 1966697, "channels": 599, "programmes": 63835}
- **PASS** Channel_Matching_Report.csv: {"rows": 828}
- **PASS** Unresolved_Channels.csv: {"rows": 229}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4482}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — FAIL
"HTTP Error 520: <none>"

## Reels — FAIL
- **FAIL** hindi: "HTTP Error 520: <none>"
- **FAIL** tamil: "HTTP Error 520: <none>"
- **FAIL** malayalam: "HTTP Error 520: <none>"
- **FAIL** telugu: "HTTP Error 520: <none>"
