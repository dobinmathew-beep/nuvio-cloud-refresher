# Daily updates

**Backdrops · Reels · Addon · India EPG**

Last checked: **29 Nov 2026, 03:30 Oman time**. [This check’s logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/46201888665)

**Refresh checks:** every 30 minutes. Outputs refresh when their two-hour cycle is due. **Dashboard:** refreshed immediately when a media, addon, or EPG workflow completes, plus the 30-minute watchdog check.

> This is the last saved check, not a live clock. If it is more than 45 minutes old, open Actions to investigate. GitHub and network delays remain possible.

| Output | Status at last check | Last successful refresh run (Oman) | Last verified cycle / check (Oman) | Details | Latest attempt |
|---|---|---|---|---|---|
| Backdrops | ❌ Public verification failed | 29 Nov 2026, 01:34 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/46191617894) | 29 Nov 2026, 03:21 | ? layouts; ? image checks; \[{"status": "tamil/movies/cascade", "error": "saved featured selection is stale: tt18933846 != current catalog head tmdb:1822586"}, {"status": "tamil/movies/wall", "error": "saved featured selection is stale: tt18933846 != current catalog head tmdb:1822586"}, {"status": "tamil/movies/spotlight", "error": "saved featured selection is stale: tt18933846 != current catalog head tmdb:1822586"}, {"status": "tamil/movies/filmstrip", "error": "saved featured selection is stale: tt18933846 != current catalog head tmdb:1822586"}, {"status": "tamil/movies/ribbon", "error": "saved featured selection is stale: tt18933846 != current catalog head tmdb:1822586"}\] | failure · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/46201131271) |
| Reels | ✅ Updated | 29 Nov 2026, 01:34 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/46191617894) | 29 Nov 2026, 03:21 | 4 languages; 20 films per reel; this part verified, combined media cycle still pending | failure · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/46201131271) |
| Addon | ✅ Updated | 29 Nov 2026, 03:28 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/46201266730) | 29 Nov 2026, 02:00 | 1094 catalog entries; 64 pending matches | success · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/46201266730) |
| EPG | ✅ Updated | 29 Nov 2026, 03:21 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/46201131254) | 29 Nov 2026, 03:20 | 617 / 856 channel IDs with listings; 239 unresolved; 67073 programmes. | success · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/46201131254) |

✅ Updated = verified for the current two-hour cycle. 🔄 Running / retry requested = work is pending. ⚠️ / ❌ = attention or retry needed. The two media outputs share one workflow and both must pass before the combined cycle is complete.

A successful check can keep the same movies or listings when the source has not changed. EPG unresolved channels remain explicit; schedules are never invented.

## Today and past days

- [Today’s detailed timeline](logs/2026-11-29/README.md)
- [Daily history — all saved dates](logs/README.md)
- [All GitHub runs and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions)

## Issues at this check

- media: independent public verification failed: backdrops: \[{"status": "tamil/movies/cascade", "error": "saved featured selection is stale: tt18933846 != current catalog head tmdb:1822586"}, {"status": "tamil/movies/wall", "error": "saved featured selection is stale: tt18933846 != current catalog head tmdb:1822586"}, {"status": "tamil/movies/spotlight", "error": "saved featured selection is stale: tt189338

## Useful links

- [Backdrops](https://dobin-nuvio-live-backdrops.quickfield138.chatgpt.site)
- [Reels](https://dobin-nuvio-star-cards.quickfield138.chatgpt.site)
- [Addon](https://the-great-indian-addon.vercel.app)
- [EPG download](https://da.gd/mr8mVT)

Daily records are kept in this repository from dashboard installation onward, with every completed watchdog check, its outcome, public verification details, latest workflow attempts and links to full logs. GitHub controls retention of full Actions logs. No token or authentication header is recorded.

[Repository home](README.md)
