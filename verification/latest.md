# Independent Nuvio output verification

**Checked:** 2026-12-20T17:54:19.587599+04:00 (Oman time)
**Overall stored outputs:** 4/4 passed
**This run's scope:** backdrops, reels — 2/2 passed

| Output | Result |
|---|---|
| Addon | PASS |
| Epg | PASS |
| Backdrops | PASS |
| Reels | PASS |

## Addon — PASS
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 138, "dobins_ml_series": 66, "dobins_ta_movie": 141, "dobins_ta_series": 154, "dobins_te_movie": 158, "dobins_te_series": 137, "dobins_hi_movie": 183, "dobins_hi_series": 570}, "source_commit": "fc7f4fc62094d003740f9d000b9840b8494b0e79", "order_checks": {"dobins_ml_movie": {"entries": 138, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 66, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-12", "oldest": "2011-01-31"}, "dobins_ta_movie": {"entries": 141, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-06", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "e7ff1224-e861-47c3-bcad-55218d212a70", "checked_utc": "2026-12-20T12:30:15.550942+00:00", "matched_ids": 599, "playlist_channel_ids": 822, "unresolved_ids": 223, "programmes": 65558}
- **PASS** published XMLTV: {"bytes": 1810729, "channels": 599, "programmes": 65558}
- **PASS** Channel_Matching_Report.csv: {"rows": 822}
- **PASS** Unresolved_Channels.csv: {"rows": 223}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4445}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — PASS
{
  "day": "2026-12-20",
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
    "malayalam": "tt38781186",
    "telugu": "tt33044571"
  }
}

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
