# Preview deployment and cutover controls

1. The separate Vercel Hobby project is linked to this repository with root directory `live-backdrops`.
2. Vercel runs `npm run build` and publishes the static `public/` directory.
3. The build generates all 160 JPEG files and all 160 matching JSON status files from the same image buffers.
4. The daily 05:00 Asia/Muscat catalogue-cache workflow refreshes all eight catalogue snapshots. Its commit triggers a new Vercel build.
5. The independent audit checks all 160 status routes, all 160 JPEG routes, current Oman date, catalogue membership, series-only separation, combined interleaving, the current movie centre and exact image SHA-256/byte counts.
6. Do not merge this project into the production branch or change any existing Nuvio URLs until all checks pass and a separate cutover has been approved.

The old `dobin-nuvio-live-backdrops.quickfield138.chatgpt.site` host remains untouched. Route paths can be preserved, but the old hostname cannot be retained without access to the original hosting platform's domain controls.

## Default-branch cache refresh

The authoritative daily preview-cache scheduler lives on `main` at
`.github/workflows/live-backdrops-preview-cache.yml`. It runs at 05:00
Asia/Muscat and can also be started manually. It checks out this preview
branch, refreshes all eight IndianRegional movie/series snapshots atomically,
validates the JSON, and commits only the refreshed
`live-backdrops/public/catalog-cache.json` back to this branch. That cache
commit is the input to the Vercel preview build. The branch-local schedule is
not relied on because GitHub scheduled workflows execute from the default
branch.

## Vercel preview-only safety

The Vercel project uses `live-backdrops` as its root directory, Node.js
`22.x`, `npm install`, `npm run build`, and `public` as the output
directory. Its ignored-build-step command explicitly skips
`VERCEL_ENV=production` and permits preview builds only. This project is
therefore a verification preview; it does not replace the existing public
ChatGPT-hosted backdrop URLs. Production cutover remains a separate approval
step.
