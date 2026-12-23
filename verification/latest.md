# Independent Nuvio output verification

**Checked:** 2026-12-23T17:09:41.901197+04:00 (Oman time)
**Overall stored outputs:** 3/4 passed
**This run's scope:** backdrops, reels — 2/2 passed

| Output | Result |
|---|---|
| Addon | PASS |
| Epg | FAIL |
| Backdrops | PASS |
| Reels | PASS |

## Addon — PASS
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 138, "dobins_ml_series": 67, "dobins_ta_movie": 141, "dobins_ta_series": 154, "dobins_te_movie": 160, "dobins_te_series": 137, "dobins_hi_movie": 185, "dobins_hi_series": 571}, "source_commit": "22d4c54814c690cbfb4e19d6b1f8332633e73163", "order_checks": {"dobins_ml_movie": {"entries": 138, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 67, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-02", "oldest": "1970-01-01"}, "dobins_ta_movie": {"entries": 141, "order": "canonical-newest-to-oldest-order-match", "newest": "2026-12-25", "oldest": "1965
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
    "malayalam": "tt39139918",
    "tamil": "tt41687980",
    "telugu": "tt33044571"
  }
}

## Reels — PASS
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
