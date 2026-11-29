# Nuvio Live Backdrops — independent preview renderer

This project is intentionally isolated under \`live-backdrops/\`. It does not modify the existing ChatGPT-hosted site, Nuvio Star Cards, Great Indian Addon, EPG, poster workflows, or their deployment configuration.

## Compatibility contract

- Languages: Hindi, Tamil, Malayalam, Telugu.
- Collections: \`movies\`, \`series\`, \`combined\`.
- 160 status routes: 10 styles for Movies and Series, 20 styles for Combined.
- JPEG route: \`/backdrops/{language}/{kind}/{style}.jpg\`.
- Status route: \`/status/{language}/{kind}/{style}.json\`.
- The first eligible movie in the matching IndianRegional movie catalogue is the centre title. IMDb and TMDB IDs are accepted for backdrops.
- Series-only collections contain series only. Combined collections interleave movies and series.
- Status responses preserve the fields checked by the existing verifier: language, kind, style, Oman-local day, state, catalogue identity, SHA-256, byte count, render version, centre movie, centre slot and title list.

## Hosting

Designed for a separate Vercel Hobby project rooted at this directory. No database, Render service, ImageKit storage, paid API, or extra persistent datastore is required. Vercel serves the static gallery and caches generated JPEG/status responses at its CDN.

## Local checks

\`\`\`sh
npm install
npm run check
npm test
\`\`\`

## Preview-only policy

Do not change the original \`dobin-nuvio-live-backdrops.quickfield138.chatgpt.site\` site or its DNS. Do not redirect Nuvio clients. Production migration requires a full independent endpoint audit and an explicit later cutover.
