# Dobins Indian Catalog

Public installer: https://dobins-indian-catalog.quickfield138.chatgpt.site/

**Install in Nuvio:** add `https://dobins-indian-catalog.quickfield138.chatgpt.site/manifest.json` in the add-on settings.

Eight separate catalogs provide Malayalam, Tamil, Telugu and Hindi movies and series. IMDb `tt` IDs are preferred. Verified TMDB (`tmdb:`) and TVmaze (`tvmaze:`) IDs are retained when no dependable IMDb match exists. Streaming add-ons must support the relevant ID to return playback sources. All eight catalogs are sorted newest-to-oldest on one chronological timeline. For movies, the effective date is the newest verified event across theatrical and digital/OTT releases: a newer theatrical release moves the title forward, and a later OTT/digital release moves it forward again. Subsequent verified theatrical or digital events can move it again. There are no permanent theatrical-first or OTT-only priority groups. If neither theatrical nor digital evidence exists, the latest verified physical-edition date is used only as a fallback. Series are sorted by their latest verified digital/OTT release or latest released episode date, so a newly released episode moves the series to the front. The source event dates remain separately available in `availability`, `theatricalReleases`, and `ottDate`. Movie entries with a verified digital availability date are labeled **New OTT arrival**, while their canonical first-release date remains the sorting date. Newly added, already-released movies receive a **Just Added** poster chip for 14 days unless BetterPosters already supplies that badge. Physical-only entries are labeled **New physical release**. Playback uses your existing stream add-ons; this add-on supplies catalogs and metadata.

## Automatic cloud updates

Targets in **Asia/Muscat (UTC+4)**:

- 06:00 and 18:00 every day.
- An additional 01:00 on Thursday, Friday and Saturday.

The default branch's `.github/workflows/dobins-indian-catalog.yml` checks every 30 minutes. Normal full catalog refreshes run in two-hour Asia/Muscat slots. When unresolved IMDb matches remain, a retry gate also runs the updater every 30 minutes until the backlog is cleared or titles remain genuinely ambiguous. Failed sources and unhealthy endpoints are retried on the next 30-minute check. Newly reported releases may therefore wait up to 30 minutes during match-backfill mode or the next two-hour slot during normal mode, plus any GitHub scheduling delay. GitHub may delay scheduled jobs, so exact-time execution is not guaranteed. Manual dispatch and code pushes on this branch force a check. There are no AI calls, paid API requirements, personal-computer runners or long-lived account tokens. Standard public GitHub-hosted runners are used.

The updater and its data live on the separate `dobins-catalog` branch, under `dobins-indian-catalog/`. The workflow checks out and commits only to that branch. This prevents simultaneous catalog and existing backdrop/reel refreshes from competing for the same branch state. The backdrop/reel workflow and URLs are unaffected.

## Release reporting and verification

1. **DailyOTT** public structured release data (`https://www.dailyott.in/api/movies`), with automatic discovery of its public frontend snapshot if the API is unavailable. Only records explicitly marked verified are eligible.
2. **Cinebuds** recent and upcoming OTT calendars supply dated release records; expected, predicted and date-TBA sections are excluded.
3. **OTTASIA** confirmed upcoming India calendar, with its predicted section excluded.
4. **New Indian Movies** weekly OTT rail and archive, with release title, language, type and date parsed independently.
5. **Indian Movie Reviews** OTT calendar, used as an additional dated cross-check.
6. **OTTClock** Indian OTT release calendar, used as another independent discovery pass.
7. **TVmaze** web schedules and multi-source series discovery supplement ongoing series/episode updates.
8. **OTTChecker** language-specific Malayalam, Tamil, Telugu and Hindi pages are parsed for explicit "Streaming since" dates across a rolling 35-day window. This closes the gap between future-release calendars and recent arrivals that have already started streaming. The recent-release audit records each detected title's match/publication state; a title with complete metadata that is not published blocks the refresh and retains the last-good catalog.

Each collector has an independent health state, parser and failure retry. This is broader coverage, not a guarantee that every publisher updates instantly or that every calendar item is correct. The updater does not depend on rotating download-site domains, theatrical-release lists or streaming-link scrapers. Dates concern Indian OTT availability; availability elsewhere may differ.

Every entry retains its release-reporting source and platform. Movie duplicates preserve theatrical, digital/OTT and physical availability separately; the catalog sort date is the maximum verified theatrical or digital/OTT event date, with latest physical date only as a fallback. Series use the latest verified digital release or aired episode date when available. Similar titles, incorrect types, mismatched years and ambiguous IMDb matches are held back instead of receiving guessed IDs.

IndianRegional's language catalogs are used only as an IMDb identity lookup aid, never as evidence that a movie has reached OTT. Exact IMDb suggestion matches are followed by TVmaze title/language verification and source-linked TMDB title pages. TMDB type, canonical ID, title and release dates are checked before publication. TVmaze can also recover IMDb IDs, including for older shows with a new OTT premiere. Cinemeta, TMDB public title metadata and TVmaze supply full metadata; series episodes can also fall back to an IMDb-verified TVMaze lookup. Some newly released shows may not yet have indexed episode data. TMDB fallback reads public title pages and DailyOTT’s public TMDB-derived details, without storing or requiring a TMDB API key.

`data/recent-release-audit.json` records the last 35 days of OTTChecker arrivals and whether each was published, is awaiting metadata, or needs review. `data/unmatched.json` records pending/uncertain matches. New matching work is fairly distributed across all eight catalogs and bounded to 600 titles per update. Candidate identity lookup now paginates up to 25 pages per language/type. IMDb suggestion lookup tries title, season/episode-stripped and subtitle-stripped variants, validates IMDb title type, compares names and known original years, and rejects close ambiguous matches. Cinemeta original-language metadata is checked before a match can enter a language catalog. Unresolved identities are retried every 30 minutes while a backlog remains; the normal two-hour refresh remains in place. Metadata is refreshed after three hours.

## Posters, fanart and logos

- RPDB's public free IMDb posters are tried first for IMDb-linked movies and series. Alternate-ID titles retain source posters until an IMDb/RPDB match is available.
- High-resolution title-specific source posters and Cinemeta/Metahub are fallbacks.
- Background fanart and title logos use Cinemeta's artwork sources, including Fanart.tv where available.
- If an original title logo is unavailable, a transparent PNG spelling the correct title is generated without AI. The add-on's own logo is also a PNG.
- Public artwork endpoints validate content type, retry alternate artwork, and cache successful images. RPDB, TMDB, IMDb, Cinemeta and contributing artwork sources retain their respective rights; this project is not endorsed by them.

## Protocol and hosting

The public HTTPS service implements the Stremio-compatible `manifest`, `catalog` and `meta` protocol used by Nuvio. It supports CORS, search, pagination, movie/series IDs, poster/landscape artwork and logo endpoints. Its lightweight public Site reads the generated JSON from this branch. Current source is included in `site/`; a verified initial snapshot embedded in the Site keeps all eight catalogs available during GitHub/source outages.

Generated data:

- `data/catalogs.json`: eight sorted catalog arrays.
- `data/catalog-added.json`: first-added timestamps used for the 14-day Just Added poster badge.
- `data/metadata.json`: IMDb-matched detail/episode data and artwork alternatives.
- `data/status.json`: last success, schedule, source health and catalog counts.
- `data/matches.json`, `data/candidates.json`, `data/sources.json`: reusable matching and source caches.
- `data/unmatched.json`: titles awaiting a reliable match or backfill.

A source outage preserves cached source records. If all release sources fail, or a catalog would become empty, the last-good catalogs remain and the next 30-minute check retries. The first checkout restores the public initial dataset using `bootstrap.py`; later checkouts use committed data.

## Local maintenance

Python 3.12. Install `requirements.txt`, then run:

```sh
python -m unittest discover -s tests -v
python update.py
```

Useful public routes:

- `/manifest.json`
- `/catalog/movie/dobins_ml_movie.json`
- `/catalog/series/dobins_ta_series.json`
- `/catalog/movie/dobins_hi_movie/search=example.json`
- `/meta/movie/tt34792531.json`
- `/art/poster/tt34792531`
- `/art/logo/tt34792531`
- `/status.json`

Do not delete the separate branch or generated data. No ChatGPT automation is required for any routine update.

## AIOMetadata companion mode

The default manifest advertises **catalogs only**, so this add-on does not override AIOMetadata’s metadata resource. Its standard IMDb, TMDB and TVmaze IDs match prefixes supported by AIOMetadata. Keep AIOMetadata installed with movie/series metadata enabled. Nuvio can then request trailers, recommendations, artwork, cast, ratings and episode lists from that existing provider. Missing upstream information cannot be invented or guaranteed.

The optional `/standalone/manifest.json` advertises this add-on’s own fallback metadata for people who do not use AIOMetadata. Install one variant, not both. `meta` endpoints remain available for verification, but the default companion manifest does not claim those requests. Your configured AIOMetadata instance and device settings are not changed by this project.

## DVD and Blu-ray movie eligibility

Confirmed, already-released physical movie editions now qualify independently of OTT availability. The updater discovers original-language movies through TMDB’s public Physical release filter (type 5), then verifies the dated Physical rows on each title’s release table and cross-checks title metadata. It records the disc date, country, format note and exact source URL. Upcoming dates and theatrical/digital/TV rows never count as disc evidence. A physical row must explicitly name DVD, Blu-ray, UHD or 4K; unspecified physical formats and VHS do not qualify. The most recent first-page discovery candidates per language are checked with at most four simultaneous requests, cached for three hours and retained on source outages. This indexed coverage is not an exhaustive record of every commercial disc.

Movies available both digitally and physically appear once. If a digital date exists, the movie is labeled **New OTT arrival** and sorted by that digital premiere date, even if an earlier physical edition exists; otherwise, physical-only movies are labeled **New physical release** and sorted by their verified disc date. Public entries retain `originalReleaseDate`, `releaseLabel`, `releaseLabelDate`, `releaseDate`, `releaseKind`, `availability`, and `physicalReleases`; `ottDate` is null for physical-only entries. A disc date is never presented as proof of an OTT release. AIOMetadata companion mode and permanent manifest URL are unchanged.

TMDB does not provide equivalent physical-edition dates for TV series in this source. Series retain their verified OTT rules until a dated, title-specific box-set record is available; theatrical dates and streaming episode dates are not substitutes.


## Stream resource and debrid compatibility

The manifest now advertises the Stremio-compatible `stream` resource for movies and series. The first implemented free-source adapter searches Internet Archive and returns only video files whose item metadata explicitly declares a recognised Creative Commons licence or public-domain rights. It does not scrape subscription services, defeat DRM, or search unlicensed mirrors. Rights metadata can be incomplete or inaccurate upstream, so each result should still be checked against the item page and its licence before use.

The stream adapter currently supports movie title discovery only. It deliberately returns no result for series until episode-level title/season/episode matching can be verified; it never guesses an episode match. A stream response is available at `/stream/movie/tt1234567.json` (or a supported TMDB/TVmaze ID). No matching authorised free item means an empty stream list; catalogs and metadata remain unaffected.

### Nuvio debrid services

Nuvio's current native Connected Services documentation lists **TorBox and Premiumize** as native hash resolvers. For those, a compatible stream source must return raw P2P hashes/magnets; this addon does not generate or scrape torrent hashes. The current legal free-source adapter returns direct licensed Internet Archive URLs, which do not require debrid.

**Real-Debrid and AllDebrid are not listed as native Nuvio Connected Services providers.** They require a separate compatible stream addon configured with the respective provider's own supported integration. This repository does not collect, store, or proxy debrid API keys. Do not add provider credentials to GitHub files, public URLs, or client-side source code.

This is an initial, deliberately rights-checked stream implementation—not a claim that all four debrid providers or every language/series scraper is already integrated. Existing catalogs remain unchanged.


### Provider identity and poster resolution (v9)

Unmatched source titles are checked against TMDB title/detail pages, IMDb title suggestions and verified IMDb records, and TVmaze series records. Provider IDs embedded in source detail URLs and source URL lists are extracted before title search. A match is accepted only after media type and title identity checks; ambiguous matches remain pending. The artwork worker serves verified poster URLs directly as a fallback if its image proxy cannot fetch the image.
