# Independent Nuvio output verification

**Checked:** 2026-12-19T02:03:12.102177+04:00 (Oman time)
**Overall stored outputs:** 3/4 passed
**This run's scope:** addon, epg, backdrops, reels — 3/4 passed

| Output | Result |
|---|---|
| Addon | FAIL |
| Epg | PASS |
| Backdrops | PASS |
| Reels | PASS |

## Addon — FAIL
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **FAIL** all eight public catalog endpoints: "catalog release-order verification failed: [{\"catalog\": \"dobins_ta_series\", \"error\": \"dobins_ta_series public order differs from canonical newest-to-oldest order at index 0: expected tt44914967, got tt7084920\"}, {\"catalog\": \"dobins_hi_series\", \"error\": \"dobins_hi_series public order differs from canonical newest-to-oldest order at index 3: expected tmdb:345921, got tt1281973\"}]"
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "cad8398f-0167-49da-a0a7-73551dde2ce1", "checked_utc": "2026-12-18T20:24:25.790478+00:00", "matched_ids": 586, "playlist_channel_ids": 820, "unresolved_ids": 234, "programmes": 64566}
- **PASS** published XMLTV: {"bytes": 1770473, "channels": 586, "programmes": 64566}
- **PASS** Channel_Matching_Report.csv: {"rows": 820}
- **PASS** Unresolved_Channels.csv: {"rows": 234}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4373}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "sundirectgo.xml"]}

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
    "hindi": "tt38354266",
    "tamil": "tt41687980",
    "malayalam": "tt41296534",
    "telugu": "tt33044571"
  }
}

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
