# Daily updates

**Backdrops · Reels · Addon · India EPG**

Last checked: **19 Dec 2026, 00:26 Oman time**. [This check’s logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/50381513090)

**Refresh checks:** every 30 minutes. Outputs refresh when their two-hour cycle is due. **Dashboard:** refreshed immediately when a media, addon, or EPG workflow completes, plus the 30-minute watchdog check.

> This is the last saved check, not a live clock. If it is more than 45 minutes old, open Actions to investigate. GitHub and network delays remain possible.

| Output | Status at last check | Last successful refresh run (Oman) | Last verified cycle / check (Oman) | Details | Latest attempt |
|---|---|---|---|---|---|
| Backdrops | ❌ Public verification failed | 19 Dec 2026, 00:23 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/50379119845) | 18 Dec 2026, 18:42 | 160 layouts; 16 image checks | success · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/50379119845) |
| Reels | ❌ Public verification failed | 19 Dec 2026, 00:23 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/50379119845) | 18 Dec 2026, 18:42 | 4 languages; 20 films per reel | success · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/50379119845) |
| Addon | 🔄 Refresh running / queued | 17 Dec 2026, 22:27 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/50124532994) | 18 Dec 2026, 22:00 | 1538 catalog entries; 75 pending matches | in_progress · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/50381175377) |
| EPG | ✅ Updated | 19 Dec 2026, 00:25 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/50381191127) | 19 Dec 2026, 00:24 | 586 / 820 channel IDs with listings; 234 unresolved; 64566 programmes. | success · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/50381191127) |

✅ Updated = verified for the current two-hour cycle. 🔄 Running / retry requested = work is pending. ⚠️ / ❌ = attention or retry needed. The two media outputs share one workflow and both must pass before the combined cycle is complete.

A successful check can keep the same movies or listings when the source has not changed. EPG unresolved channels remain explicit; schedules are never invented.

## Today and past days

- [Today’s detailed timeline](logs/2026-12-19/README.md)
- [Daily history — all saved dates](logs/README.md)
- [All GitHub runs and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions)

## Issues at this check

- media: independent public verification failed: backdrops: independent public verification failed; reels: independent public verification failed
- addon: public catalog health degraded: dobins_ta_series=catalog_release_order_mismatch, dobins_hi_series=catalog_release_order_mismatch

## Useful links

- [Backdrops](https://dobin-nuvio-live-backdrops.quickfield138.chatgpt.site)
- [Reels](https://dobin-nuvio-star-cards.quickfield138.chatgpt.site)
- [Addon](https://the-great-indian-addon.vercel.app)
- [EPG download](https://da.gd/mr8mVT)

Daily records are kept in this repository from dashboard installation onward, with every completed watchdog check, its outcome, public verification details, latest workflow attempts and links to full logs. GitHub controls retention of full Actions logs. No token or authentication header is recorded.

[Repository home](README.md)
