# Independent Nuvio output verification

**Checked:** 2026-12-21T09:46:09.818656+04:00 (Oman time)
**Overall stored outputs:** 2/4 passed
**This run's scope:** addon, epg, backdrops, reels — 2/4 passed

| Output | Result |
|---|---|
| Addon | PASS |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | FAIL |

## Addon — PASS
- **PASS** public manifest: {"name": "The Great Indian Addon", "catalogs": 8}
- **PASS** all eight public catalog endpoints: {"catalogs": 8, "entries": {"dobins_ml_movie": 138, "dobins_ml_series": 67, "dobins_ta_movie": 141, "dobins_ta_series": 154, "dobins_te_movie": 161, "dobins_te_series": 137, "dobins_hi_movie": 183, "dobins_hi_series": 570}, "source_commit": "c618e69b0388167be56d640fda0b0511ccbe42dc", "order_checks": {"dobins_ml_movie": {"entries": 138, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-29", "oldest": "1959-11-09"}, "dobins_ml_series": {"entries": 67, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-02", "oldest": "1970-01-01"}, "dobins_ta_movie": {"entries": 141, "order": "canonical-newest-to-oldest-order-match", "newest": "2027-01-06", "oldest": "1965
- **PASS** public health endpoint: {"checkout": {"ready": false, "configured": false, "provider": "Bank Muscat", "amountMode": "provider-entered"}}

## Epg — PASS
- **PASS** public status and freshness: {"revision": "81f110cf-185a-4823-971c-6ca65c55eacb", "checked_utc": "2026-12-21T03:11:25.629231+00:00", "matched_ids": 599, "playlist_channel_ids": 823, "unresolved_ids": 224, "programmes": 67170}
- **PASS** published XMLTV: {"bytes": 1754141, "channels": 599, "programmes": 67170}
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
    "live": 130,
    "cached": 0
  },
  "errors": [
    {
      "status": "malayalam/movies/wall",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/movies/cascade",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/movies/spotlight",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/movies/filmstrip",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/movies/ribbon",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/movies/gallery",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/movies/duo",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/movies/polaroid",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/movies/neon",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/movies/towers",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/combined/wall",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/combined/cascade",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/combined/spotlight",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/combined/filmstrip",
      "error": "saved featured selection is stale: tt38781186 != current catalog head tt44090225"
    },
    {
      "status": "malayalam/combined/gallery",
      "error": "saved featured selection is stale:

## Reels — FAIL
- **PASS** hindi: 50.0
- **PASS** tamil: 50.0
- **FAIL** malayalam: "stale reel opening: expected tt44090225 (Hail Mary), got tt38781186"
- **PASS** telugu: 50.0
