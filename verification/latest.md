# Independent Nuvio output verification

**Checked:** 2026-12-21T05:33:17.175544+04:00 (Oman time)
**Overall stored outputs:** 3/4 passed
**This run's scope:** epg — 1/1 passed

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
- **PASS** public status and freshness: {"revision": "f4d57977-dc71-4acd-8239-78ae18c93790", "checked_utc": "2026-12-21T01:31:32.749101+00:00", "matched_ids": 599, "playlist_channel_ids": 823, "unresolved_ids": 224, "programmes": 66071}
- **PASS** published XMLTV: {"bytes": 1651229, "channels": 599, "programmes": 66071}
- **PASS** Channel_Matching_Report.csv: {"rows": 823}
- **PASS** Unresolved_Channels.csv: {"rows": 224}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4439}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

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
