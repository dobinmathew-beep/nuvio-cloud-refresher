# Independent Nuvio output verification

**Checked:** 2026-12-23T18:18:40.617194+04:00 (Oman time)
**Overall stored outputs:** 4/4 passed
**This run's scope:** addon — 1/1 passed

| Output | Result |
|---|---|
| Addon | PASS |
| Epg | PASS |
| Backdrops | PASS |
| Reels | PASS |

## Addon — PASS
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 139, "dobins_ml_series": 66, "dobins_ta_movie": 140, "dobins_ta_series": 154, "dobins_te_movie": 160, "dobins_te_series": 137, "dobins_hi_movie": 185, "dobins_hi_series": 571}, "source_commit": "9ce262cee16bacfb1479862cf988e7ec7de52825", "order_checks": {"dobins_ml_movie": {"entries": 139, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 66, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-02", "oldest": "2011-01-31"}, "dobins_ta_movie": {"entries": 140, "order": "canonical-newest-to-oldest-order-match", "newest": "2026-12-20", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "0a907707-343e-4982-a44c-6593216b7e60", "checked_utc": "2026-12-23T14:01:03.109170+00:00", "matched_ids": 600, "playlist_channel_ids": 825, "unresolved_ids": 225, "programmes": 65360}
- **PASS** published XMLTV: {"bytes": 1802653, "channels": 600, "programmes": 65360}
- **PASS** Channel_Matching_Report.csv: {"rows": 825}
- **PASS** Unresolved_Channels.csv: {"rows": 225}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4305}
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
    "malayalam": "tt39139918",
    "telugu": "tt33044571"
  }
}

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
