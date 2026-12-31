# Independent Nuvio output verification

**Checked:** 2026-12-31T23:54:11.061696+04:00 (Oman time)
**Overall stored outputs:** 1/4 passed
**This run's scope:** addon, epg, backdrops, reels — 1/4 passed

| Output | Result |
|---|---|
| Addon | FAIL |
| Epg | PASS |
| Backdrops | FAIL |
| Reels | FAIL |

## Addon — FAIL
- **FAIL** public manifest: "HTTP Error 402: Payment Required"
- **FAIL** all eight public catalog endpoints: "HTTP Error 402: Payment Required"
- **FAIL** public health endpoint: "HTTP Error 402: Payment Required"

## Epg — PASS
- **PASS** public status and freshness: {"revision": "ee90eccb-dad5-42a1-82b1-402af1e45e49", "checked_utc": "2026-12-31T16:00:56.280945+00:00", "matched_ids": 602, "playlist_channel_ids": 833, "unresolved_ids": 231, "programmes": 63416}
- **PASS** published XMLTV: {"bytes": 2670821, "channels": 602, "programmes": 63416}
- **PASS** Channel_Matching_Report.csv: {"rows": 833}
- **PASS** Unresolved_Channels.csv: {"rows": 231}
- **PASS** Source_Crosscheck_Report.csv: {"rows": 4093}
- **PASS** Validation_Summary.json: {"keys": ["checked_utc", "playlist_url", "playlist_sha256", "playlist_channel_ids", "matched_ids", "unresolved_ids", "programmes", "sources_with_parsed_guides", "selected_source_counts", "programme_source_counts"]}
- **PASS** Source_Health_Report.json: {"keys": ["airtel.xml", "ca.xml", "dishtv.xml", "guide.xml", "jiotv.xml", "m3u-dishtv.xml", "open-india.xml", "pw.xml", "samsung-in.xml", "sundirectgo.xml"]}

## Backdrops — FAIL
{
  "day": "2026-12-31",
  "statuses": 160,
  "images": 16,
  "states": {
    "live": 100,
    "cached": 0
  },
  "errors": [
    {
      "status": "tamil/movies/wall",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/movies/cascade",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/movies/spotlight",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/movies/filmstrip",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/movies/ribbon",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/movies/duo",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/movies/gallery",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/movies/polaroid",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/movies/neon",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/movies/towers",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/combined/wall",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/combined/cascade",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/combined/filmstrip",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/combined/spotlight",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {
      "status": "tamil/combined/gallery",
      "error": "saved featured selection is stale: tt41687980 != current catalog head tt39164868"
    },
    {

## Reels — FAIL
- **PASS** hindi: 50.0
- **FAIL** tamil: "stale reel opening: expected tt39164868 (Hello Kadhal), got tt41687980"
- **PASS** malayalam: 50.0
- **PASS** telugu: 50.0
