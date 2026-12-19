# Independent Nuvio output verification

**Checked:** 2026-12-19T18:15:46.237584+04:00 (Oman time)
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
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 139, "dobins_ml_series": 66, "dobins_ta_movie": 140, "dobins_ta_series": 154, "dobins_te_movie": 156, "dobins_te_series": 137, "dobins_hi_movie": 183, "dobins_hi_series": 569}, "source_commit": "a5000a9ee8c6d48ec29a31272e41d8a5b746d916", "order_checks": {"dobins_ml_movie": {"entries": 139, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 66, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-02", "oldest": "1970-01-01"}, "dobins_ta_movie": {"entries": 140, "order": "canonical-newest-to-oldest-order-match", "newest": "2026-12-20", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "9f7f38b5-bbba-4f30-9b50-654867d34685", "checked_utc": "2026-12-19T14:03:53.917422+00:00", "matched_ids": 598, "playlist_channel_ids": 821, "unresolved_ids": 223, "programmes": 63194}
- **PASS** published XMLTV: {"bytes": 1796138, "channels": 598, "programmes": 63194}
- **PASS** Channel_Matching_Report.csv: {"rows": 821}
- **PASS** Unresolved_Channels.csv: {"rows": 223}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4481}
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
    "telugu": "tt33044571",
    "malayalam": "tt38781186"
  }
}

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
