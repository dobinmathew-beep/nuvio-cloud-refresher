# Preview deployment and cutover controls

1. Create a separate Vercel Hobby project linked to this repository with root directory `live-backdrops`.
2. Keep the project's production domain unassigned during preview testing. Do not connect the original ChatGPT-hosted domain.
3. Deploy the `rebuild/live-backdrops-preview-20261129` branch as a preview.
4. Run the existing 160-route verifier against the preview URL, adjusting only the base URL and expected `renderVersion` if the preview intentionally reports its own version.
5. Confirm all 160 status routes, all 160 JPEG routes, all 16 representative JPEG checks, the current Oman date, catalogue membership, series-only separation, combined interleaving and the Tamil centre selection.
6. Verify image bytes and SHA-256 from each preview JPEG against the corresponding status response.
7. Do not merge this project into the production branch or change any existing Nuvio URLs until all checks pass and a separate cutover plan has been approved.

The old `dobin-nuvio-live-backdrops.quickfield138.chatgpt.site` host remains untouched. The new service can preserve the route paths, but it cannot preserve that hostname without access to the original hosting platform's domain controls.
