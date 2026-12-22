# Independent Nuvio output verification

**Checked:** 2026-12-22T04:40:48.182089+04:00 (Oman time)
**Overall stored outputs:** 4/4 passed
**This run's scope:** addon, epg, backdrops, reels — 4/4 passed

| Output | Result |
|---|---|
| Addon | PASS |
| Epg | PASS |
| Backdrops | PASS |
| Reels | PASS |

## Addon — PASS
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 138, "dobins_ml_series": 67, "dobins_ta_movie": 141, "dobins_ta_series": 154, "dobins_te_movie": 160, "dobins_te_series": 137, "dobins_hi_movie": 184, "dobins_hi_series": 570}, "source_commit": "9a2cb5ed518203e41b3b5b3f0fc2d6d913f2f1a0", "order_checks": {"dobins_ml_movie": {"entries": 138, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 67, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-02", "oldest": "1970-01-01"}, "dobins_ta_movie": {"entries": 141, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-06", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "cdf19e14-b40d-423b-8a55-31325b3b6a66", "checked_utc": "2026-12-22T00:07:19.830954+00:00", "matched_ids": 597, "playlist_channel_ids": 823, "unresolved_ids": 226, "programmes": 64319}
- **PASS** published XMLTV: {"bytes": 1663378, "channels": 597, "programmes": 64319}
- **PASS** Channel_Matching_Report.csv: {"rows": 823}
- **PASS** Unresolved_Channels.csv: {"rows": 226}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4439}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml"]}

## Backdrops — PASS
{
  "day": "2026-12-22",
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
    "malayalam": "tt44090225",
    "telugu": "tt33044571"
  }
}

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
