# Independent Nuvio output verification

**Checked:** 2026-12-18T18:42:18.680044+04:00 (Oman time)
**Overall stored outputs:** 1/4 passed
**This run's scope:** backdrops, reels — 0/2 passed

| Output | Result |
|---|---|
| Addon | FAIL |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | FAIL |

## Addon — FAIL
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **FAIL** all eight public catalog endpoints: "catalog release-order verification failed: [{\"catalog\": \"dobins_ta_series\", \"error\": \"dobins_ta_series public order differs from canonical newest-to-oldest order at index 1: expected tt31862809, got tt7084920\"}]"
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "182fa516-90d5-4ed9-af94-f1c5897c6a3d", "checked_utc": "2026-12-18T12:57:31.014372+00:00", "matched_ids": 597, "playlist_channel_ids": 820, "unresolved_ids": 223, "programmes": 67281}
- **PASS** published XMLTV: {"bytes": 2109539, "channels": 597, "programmes": 67281}
- **PASS** Channel_Matching_Report.csv: {"rows": 820}
- **PASS** Unresolved_Channels.csv: {"rows": 223}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4470}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — FAIL
{
  "day": "2026-12-18",
  "statuses": 160,
  "images": 16,
  "states": {
    "live": 160,
    "cached": 0
  },
  "errors": [],
  "catalogHeads": {
    "tamil": "tt34515768",
    "hindi": "tt37200939",
    "malayalam": "tt41296534",
    "telugu": "tt33044571"
  }
}

## Reels — FAIL
- **FAIL** hindi: "stale reel opening: expected tt38354266 (Chor Nikal Ke Bhaga 2), got tt37200939"
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
