# Preview deployment and cutover controls

1. The separate Vercel Hobby project is linked to this repository with root directory `live-backdrops`.
2. Vercel runs `npm run build` and publishes the static `public/` directory.
3. The build generates all 160 JPEG files and all 160 matching JSON status files from the same image buffers.
4. The daily 05:00 Asia/Muscat catalogue-cache workflow refreshes all eight catalogue snapshots. Its commit triggers a new Vercel build.
5. The independent audit checks all 160 status routes, all 160 JPEG routes, current Oman date, catalogue membership, series-only separation, combined interleaving, the current movie centre and exact image SHA-256/byte counts.
6. Do not merge this project into the production branch or change any existing Nuvio URLs until all checks pass and a separate cutover has been approved.

The old `dobin-nuvio-live-backdrops.quickfield138.chatgpt.site` host remains untouched. Route paths can be preserved, but the old hostname cannot be retained without access to the original hosting platform's domain controls.
