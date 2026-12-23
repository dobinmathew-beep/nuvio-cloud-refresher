# Independent Nuvio output verification

**Checked:** 2026-12-23T10:13:54.397830+04:00 (Oman time)
**Overall stored outputs:** 2/4 passed
**This run's scope:** epg — 0/1 passed

| Output | Result |
|---|---|
| Addon | FAIL |
| Epg | FAIL |
| Backdrops | PASS |
| Reels | PASS |

## Addon — FAIL
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **FAIL** all eight public catalog endpoints: "public data-health did not identify its catalog source commit"
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — FAIL
- **PASS** public status and freshness: {"revision": "5778efc0-c267-451e-952e-6775383858e6", "checked_utc": "2026-12-23T06:12:13.280307+00:00", "matched_ids": 595, "playlist_channel_ids": 823, "unresolved_ids": 228, "programmes": 63508}
- **FAIL** published XMLTV: "HTTP Error 502: Bad Gateway"
- **PASS** Channel_Matching_Report.csv: {"rows": 823}
- **FAIL** Unresolved_Channels.csv: "HTTP Error 502: Bad Gateway"
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4298}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — PASS
{
  "day": "2026-12-23",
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
    "malayalam": "tt44090225",
    "telugu": "tt33044571"
  }
}

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
