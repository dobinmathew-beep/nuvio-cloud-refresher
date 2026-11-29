# Nuvio Live Backdrops — independent static renderer

This project is intentionally isolated under `live-backdrops/`. It does not modify the existing ChatGPT-hosted site, Nuvio Star Cards, Great Indian Addon, EPG, poster workflows, or their deployment configuration.

## Compatibility contract

- Languages: Hindi, Tamil, Malayalam, Telugu.
- Collections: `movies`, `series`, `combined`.
- 160 status routes: 10 styles for Movies and Series, 20 styles for Combined.
- JPEG route: `/backdrops/{language}/{kind}/{style}.jpg`.
- Status route: `/status/{language}/{kind}/{style}.json`.
- The first eligible movie in the matching IndianRegional movie catalogue is the centre title. IMDb and TMDB IDs are accepted for backdrops.
- Series-only collections contain series only. Combined collections interleave movies and series.
- Status files include language, kind, style, Oman-local day, state, catalogue identity, SHA-256, byte count, render version, deployment SHA, centre movie, centre slot and title list.

## Static hosting architecture

Vercel builds all 160 JPEGs and 160 matching JSON status files during deployment. The output is served as static CDN assets; requests do not invoke a serverless renderer. The build reuses the same generated image buffer for its JPEG and status file, so the SHA-256 and byte count match exactly.

A daily GitHub Actions workflow refreshes eight last-good catalogue snapshots at 05:00 Asia/Muscat. A successful snapshot commit triggers a new Vercel build. If the live catalogue is unavailable during the build, the renderer uses the saved snapshot.

No database, Render service, ImageKit storage, paid API, or extra persistent datastore is required.

## Local checks

```sh
npm install
npm run check
npm test
npm run build
```

## Preview-only policy

Do not change the original `dobin-nuvio-live-backdrops.quickfield138.chatgpt.site` site or its DNS. Do not redirect Nuvio clients. Production migration requires a full independent endpoint audit and a separate approved cutover.
