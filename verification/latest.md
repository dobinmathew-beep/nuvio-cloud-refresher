# Independent Nuvio output verification

**Checked:** 2026-12-23T03:11:37.861861+04:00 (Oman time)
**Overall stored outputs:** 3/4 passed
**This run's scope:** addon, epg, backdrops, reels — 3/4 passed

| Output | Result |
|---|---|
| Addon | PASS |
| Epg | PASS |
| Backdrops | PASS |
| Reels | FAIL |

## Addon — PASS
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 138, "dobins_ml_series": 67, "dobins_ta_movie": 141, "dobins_ta_series": 154, "dobins_te_movie": 160, "dobins_te_series": 137, "dobins_hi_movie": 185, "dobins_hi_series": 570}, "source_commit": "9d92e6478017b6685316f28b7acf1c9c67af5e80", "order_checks": {"dobins_ml_movie": {"entries": 138, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 67, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-02", "oldest": "1970-01-01"}, "dobins_ta_movie": {"entries": 141, "order": "canonical-newest-to-oldest-order-match", "newest": "2026-12-25", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "50d36399-177c-4df7-99f1-73672842f56c", "checked_utc": "2026-12-22T20:48:40.284452+00:00", "matched_ids": 596, "playlist_channel_ids": 823, "unresolved_ids": 227, "programmes": 65787}
- **PASS** published XMLTV: {"bytes": 1658312, "channels": 596, "programmes": 65787}
- **PASS** Channel_Matching_Report.csv: {"rows": 823}
- **PASS** Unresolved_Channels.csv: {"rows": 227}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4262}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "free-epg.xml", "guide.xml", "jiotv.xml", "open-india.xml", "pw.xml", "samsung-in.xml", "sundirectgo.xml"]}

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

## Reels — FAIL
- **PASS** hindi: 50.0
- **FAIL** tamil: "HTTP Error 503: Service Unavailable"
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
