# Independent Nuvio output verification

**Checked:** 2026-12-12T13:39:46.193848+04:00 (Oman time)
**Overall stored outputs:** 1/4 passed
**This run's scope:** addon, epg, backdrops, reels — 1/4 passed

| Output | Result |
|---|---|
| Addon | FAIL |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | FAIL |

## Addon — FAIL
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **FAIL** all eight public catalog endpoints: "catalog release-order verification failed: [{\"catalog\": \"dobins_ta_series\", \"error\": \"dobins_ta_series public order differs from canonical newest-to-oldest order at index 1: expected tt44914967, got tt7084920\"}, {\"catalog\": \"dobins_hi_series\", \"error\": \"dobins_hi_series public order differs from canonical newest-to-oldest order at index 0: expected tt20872936, got tt30003786\"}]"
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "0d5844a8-7086-47f1-a86a-5fbc8f31c248", "checked_utc": "2026-12-12T06:05:50.147872+00:00", "matched_ids": 597, "playlist_channel_ids": 828, "unresolved_ids": 231, "programmes": 68480}
- **PASS** published XMLTV: {"bytes": 2150409, "channels": 597, "programmes": 68480}
- **PASS** Channel_Matching_Report.csv: {"rows": 828}
- **PASS** Unresolved_Channels.csv: {"rows": 231}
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
