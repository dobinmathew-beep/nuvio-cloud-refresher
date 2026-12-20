# Independent Nuvio output verification

**Checked:** 2026-12-21T02:57:03.703567+04:00 (Oman time)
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
- **FAIL** all eight public catalog endpoints: "catalog release-order verification failed: [{\"catalog\": \"dobins_hi_series\", \"error\": \"dobins_hi_series public release dates are not newest-to-oldest\"}]"
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "49f0f2e7-38f4-4f40-b036-e699bff565c0", "checked_utc": "2026-12-20T22:19:50.801728+00:00", "matched_ids": 600, "playlist_channel_ids": 822, "unresolved_ids": 222, "programmes": 63900}
- **PASS** published XMLTV: {"bytes": 1703004, "channels": 600, "programmes": 63900}
- **PASS** Channel_Matching_Report.csv: {"rows": 822}
- **PASS** Unresolved_Channels.csv: {"rows": 222}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4262}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "open-india.xml", "pw.xml", "samsung-in.xml", "sundirectgo.xml"]}

## Backdrops — PASS
{
  "day": "2026-12-21",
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
    "malayalam": "tt38781186",
    "telugu": "tt33044571"
  }
}

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
