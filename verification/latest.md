# Independent Nuvio output verification

**Checked:** 2026-12-19T00:23:50.765353+04:00 (Oman time)
**Overall stored outputs:** 3/4 passed
**This run's scope:** backdrops, reels — 2/2 passed

| Output | Result |
|---|---|
| Addon | FAIL |
| Epg | PASS |
| Backdrops | PASS |
| Reels | PASS |

## Addon — FAIL
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **FAIL** all eight public catalog endpoints: "catalog release-order verification failed: [{\"catalog\": \"dobins_ta_series\", \"error\": \"dobins_ta_series public order differs from canonical newest-to-oldest order at index 1: expected tt31862809, got tt7084920\"}]"
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "83d50223-ba42-4b58-9ab5-ee799dd2a908", "checked_utc": "2026-12-18T19:41:04.295095+00:00", "matched_ids": 597, "playlist_channel_ids": 820, "unresolved_ids": 223, "programmes": 64991}
- **PASS** published XMLTV: {"bytes": 1786197, "channels": 597, "programmes": 64991}
- **PASS** Channel_Matching_Report.csv: {"rows": 820}
- **PASS** Unresolved_Channels.csv: {"rows": 223}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4470}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — PASS
{
  "day": "2026-12-19",
  "statuses": 160,
  "images": 16,
  "states": {
    "live": 160,
    "cached": 0
  },
  "errors": [],
  "catalogHeads": {
    "tamil": "tt41687980",
    "hindi": "tt38354266",
    "malayalam": "tt41296534",
    "telugu": "tt33044571"
  }
}

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
