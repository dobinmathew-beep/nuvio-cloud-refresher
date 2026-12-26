# Daily refresh log — 2026-12-27

[← Current status](../../DAILY_UPDATES.md) · [All dates](../README.md)

All times are Asia/Muscat (Oman). Records begin when this dashboard was installed; earlier checks are available in GitHub Actions.

| Check time | Backdrops + reels | Addon | EPG | Check run |
|---|---|---|---|---|
| 27 Dec 2026, 01:27 | ⚠️ Waiting for retry | 🔄 Refresh running / queued | ✅ Updated | [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52011146623) |
| 27 Dec 2026, 01:24 | ⚠️ Waiting for retry | 🔄 Refresh running / queued | ✅ Updated | [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010756758) |
| 27 Dec 2026, 01:21 | ⚠️ Waiting for retry | 🔄 Retry requested | 🔄 Retry requested | [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010467843) |

## Details for each check

### 27 Dec 2026, 01:27

Trigger: workflow_run. Due cycle: 27 Dec 2026, 00:00.

| Output | Result | Last successful refresh run (Oman) | Last verified cycle / check | Details | Logs |
|---|---|---|---|---|---|
| Backdrops | ❌ Public verification failed | 23 Dec 2026, 19:42 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/51371838062) | 27 Dec 2026, 01:22 | ? layouts; ? image checks | failure · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52009066961) |
| Reels | ✅ Updated | 23 Dec 2026, 19:42 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/51371838062) | 27 Dec 2026, 01:22 | 4 languages; 20 films per reel; this part verified, combined media cycle still pending | failure · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52009066961) |
| Addon | 🔄 Refresh running / queued | 23 Dec 2026, 18:17 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/51352469105) | 26 Dec 2026, 22:00 | 1571 catalog entries; 79 pending matches | in_progress · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010504058) |
| EPG | ✅ Updated | 27 Dec 2026, 01:24 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010514915) | 27 Dec 2026, 01:22 | 598 / 827 channel IDs with listings; 229 unresolved; 74533 programmes. | success · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010514915) |

**Issue:** media: independent public verification failed: backdrops: independent public verification failed

**Issue:** addon: public catalog health report is stale for the current cycle

Media attempt: **failure**; started 27 Dec 2026, 01:09. [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52009066961).

Addon attempt: **in_progress**; started 27 Dec 2026, 01:21. [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010504058).

Epg attempt: **success**; started 27 Dec 2026, 01:22. [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010514915).
### 27 Dec 2026, 01:24

Trigger: repository_dispatch. Due cycle: 27 Dec 2026, 00:00.

| Output | Result | Last successful refresh run (Oman) | Last verified cycle / check | Details | Logs |
|---|---|---|---|---|---|
| Backdrops | ❌ Public verification failed | 23 Dec 2026, 19:42 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/51371838062) | 26 Dec 2026, 21:10 | ? layouts; ? image checks | failure · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52009066961) |
| Reels | ❌ Public verification failed | 23 Dec 2026, 19:42 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/51371838062) | 26 Dec 2026, 21:10 | 4 languages; 20 films per reel | failure · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52009066961) |
| Addon | 🔄 Refresh running / queued | 23 Dec 2026, 18:17 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/51352469105) | 26 Dec 2026, 22:00 | 1571 catalog entries; 79 pending matches | in_progress · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010504058) |
| EPG | ✅ Updated | 27 Dec 2026, 01:24 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010514915) | 27 Dec 2026, 01:22 | 598 / 827 channel IDs with listings; 229 unresolved; 74533 programmes. | success · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010514915) |

**Issue:** media: independent public verification failed: backdrops: independent public verification failed; reels: independent public verification failed

**Issue:** addon: public catalog health report is stale for the current cycle

Media attempt: **failure**; started 27 Dec 2026, 01:09. [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52009066961).

Addon attempt: **in_progress**; started 27 Dec 2026, 01:21. [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010504058).

Epg attempt: **success**; started 27 Dec 2026, 01:22. [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010514915).
### 27 Dec 2026, 01:21

Trigger: workflow_run. Due cycle: 27 Dec 2026, 00:00.

| Output | Result | Last successful refresh run (Oman) | Last verified cycle / check | Details | Logs |
|---|---|---|---|---|---|
| Backdrops | ❌ Public verification failed | 23 Dec 2026, 19:42 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/51371838062) | 26 Dec 2026, 21:10 | ? layouts; ? image checks | failure · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52009066961) |
| Reels | ❌ Public verification failed | 23 Dec 2026, 19:42 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/51371838062) | 26 Dec 2026, 21:10 | 4 languages; 20 films per reel | failure · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52009066961) |
| Addon | 🔄 Retry requested | 23 Dec 2026, 18:17 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/51352469105) | 26 Dec 2026, 22:00 | 1571 catalog entries; 79 pending matches | queued · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010504058) |
| EPG | 🔄 Retry requested | 26 Dec 2026, 23:05 · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/51994083158) | 26 Dec 2026, 23:03 | 598 / 827 channel IDs with listings; 229 unresolved; 66704 programmes. | queued · [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010514915) |

**Issue:** media: independent public verification failed: backdrops: independent public verification failed; reels: independent public verification failed

**Issue:** addon: public catalog health report is stale for the current cycle

Media attempt: **failure**; started 27 Dec 2026, 01:09. [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52009066961).

Addon attempt: **queued**; started 27 Dec 2026, 01:21. [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010504058).

Epg attempt: **queued**; started 27 Dec 2026, 01:22. [Open run and full logs](https://github.com/dobinmathew-beep/nuvio-cloud-refresher/actions/runs/52010514915).
