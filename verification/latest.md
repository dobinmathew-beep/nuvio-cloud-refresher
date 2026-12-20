# Independent Nuvio output verification

**Checked:** 2026-12-20T11:27:29.880769+04:00 (Oman time)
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
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 139, "dobins_ml_series": 66, "dobins_ta_movie": 141, "dobins_ta_series": 154, "dobins_te_movie": 156, "dobins_te_series": 137, "dobins_hi_movie": 183, "dobins_hi_series": 569}, "source_commit": "ea14b6e6b344150a6be9c0978a510622fc4f1800", "order_checks": {"dobins_ml_movie": {"entries": 139, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 66, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-02", "oldest": "1970-01-01"}, "dobins_ta_movie": {"entries": 141, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-06", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "6e14e246-c4c4-4234-a804-6848b903de8f", "checked_utc": "2026-12-20T05:13:47.080665+00:00", "matched_ids": 599, "playlist_channel_ids": 822, "unresolved_ids": 223, "programmes": 65581}
- **PASS** published XMLTV: {"bytes": 1856041, "channels": 599, "programmes": 65581}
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
