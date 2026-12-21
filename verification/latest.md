# Independent Nuvio output verification

**Checked:** 2026-12-21T07:11:01.561852+04:00 (Oman time)
**Overall stored outputs:** 2/4 passed
**This run's scope:** backdrops, reels — 0/2 passed

| Output | Result |
|---|---|
| Addon | PASS |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | FAIL |

## Addon — PASS
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 138, "dobins_ml_series": 67, "dobins_ta_movie": 141, "dobins_ta_series": 154, "dobins_te_movie": 160, "dobins_te_series": 137, "dobins_hi_movie": 183, "dobins_hi_series": 570}, "source_commit": "5c6f43d746fea5962d93644d87060879a8882e83", "order_checks": {"dobins_ml_movie": {"entries": 138, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 67, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-02", "oldest": "1970-01-01"}, "dobins_ta_movie": {"entries": 141, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-06", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "f4d57977-dc71-4acd-8239-78ae18c93790", "checked_utc": "2026-12-21T01:31:32.749101+00:00", "matched_ids": 599, "playlist_channel_ids": 823, "unresolved_ids": 224, "programmes": 66071}
- **PASS** published XMLTV: {"bytes": 1651229, "channels": 599, "programmes": 66071}
- **PASS** Channel_Matching_Report.csv: {"rows": 823}
- **PASS** Unresolved_Channels.csv: {"rows": 224}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4439}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — FAIL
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

## Reels — FAIL
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **FAIL** malayalam: "stale reel opening: expected tt44090225 (Hail Mary), got tt38781186"
- **PASS** telugu: 50.0
