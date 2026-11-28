# India EPG

EPG refreshes run when the two-hour Muscat cycle is due. The repository watchdog checks every 30 minutes and dispatches a catch-up only when the published guide is stale. This avoids a second scheduled refresh check for the same cycle.
Use **Actions → India EPG daily refresh → Run workflow** for an extra manual refresh.

Permanent player URL: https://da.gd/mr8mVT

The workflow fetches the latest IPTV-org India playlist, canonical channel database,
six provider mapping registries and additional independently maintained guide feeds, including IPTV-org, provider-specific Airtel/Dish/Jio/SunDirect/YuppTV/ZEE5 feeds, mitthu786 combined/JioTV/Tata Play/Sun NXT guides, and M3U Edit's IN1, IN4, Dish TV and Tata Play guides. Every current
channel is reconsidered. Only confident identities with usable future programmes
are included. HD, regional and digital variants stay separate. No invented schedules.

The six published guide/report files are stored atomically on the existing public
EPG host. The crosscheck report records every confident identity match, including
channels whose matched provider has no usable future schedule; the matching report
also records how many guide feeds were checked for each playlist channel. Schedule
gap filling uses secondary providers only for non-overlapping programme intervals. `/status.json` identifies the verified GitHub workflow run. Each Actions
run also retains its downloadable guide and audit reports for 14 days. Failed input
downloads, invalid guides and coverage drops over 20% preserve the last valid feed.
The workflow retries up to three times and fails visibly if it cannot complete. Off-peak checks and the watchdog catch up an overdue morning or afternoon cycle.

Authentication uses a short-lived GitHub-signed OIDC identity restricted by the
host to this repository ID, owner ID, main branch and exact workflow path. No
ChatGPT execution, ChatGPT credential, personal access token or repository secret
is needed. Forks and pull-request jobs cannot publish.

Source listings are supplied by upstream guide providers; broadcast accuracy and
complete coverage cannot be guaranteed. Unresolved channels are listed explicitly
in `Unresolved_Channels.csv`.
