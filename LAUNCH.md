# Moving Know That Beat to knowthatbeat.com

Planned Dec 30, 2026. Steps 1 to 5 are done: knowthatbeat.com is live from the `knowthatbeat` repo. Step 6 (v1.2.0, the forwarding) is ready but not published.

**To publish step 6:** push this to `main`, run Sync and publish in `knowthatbeat`, point the main site's Know That Beat tile at the new address, then scan real cards.

**Never set the custom domain on this repo (songdeck).** The printed QR codes open `zachzc3.github.io/songdeck/?s=...`, so this repo keeps that address for good. The public game gets a second repo with the custom domain.

| Address | Repo | What it does after the move |
| --- | --- | --- |
| `knowthatbeat.com` | new, public | The public game |
| `zachzc3.github.io/songdeck/?s=s001` | songdeck | Printed cards: goes to `cards.html`, as now |
| `zachzc3.github.io/songdeck/?c=...` | songdeck | Old challenge links: go to the new site, code included |
| `zachzc3.github.io/songdeck/` | songdeck | New visitors go to the new site. Players with saved games choose to bring their scores or just play |

## Code changes
- songdeck: the engine moves from `index.html` to `game.html`; `cards.html`, `sw.js`, `build/check_deck.py` and the README follow it. `index.html` becomes the small page that sorts visitors. Its `?s=` hand-off comes first and never goes.
- New repo: same game, no `cards.html`; a `?s=` link there goes back to the old address. Own absolute URLs in the share tags, 404 page and manifest.
- `newSite` set in `js/transfer.js` on both. Shares from the cards site point at the new site.
- songdeck stays the place where edits happen. The new repo needs the same release, plus the weekly song updates (streams, video swaps), copied over automatically.

## Order
1. Create the repo, publish the game there and check it.
2. Verify the domain on the GitHub account, then set it in the new repo's Pages settings. **Only then** change DNS.
3. Porkbun DNS: remove the two parking records. Add A records for `@`: 185.199.108.153, 185.199.109.153, 185.199.110.153, 185.199.111.153. Add CNAME `www` to `zachzc3.github.io`. No wildcard record.
4. Wait for HTTPS (up to 24 hours), then turn on Enforce HTTPS.
5. Test the new site on real phones. The old address still runs the game as before.
6. Switch the old address, scan real cards at once, and update the main site's link.

Undo step 6 by reverting its commit and raising the build and cache version again. Saved games at the old address are never deleted.

## Rehearsed
With both addresses simulated in Chromium: cards s001, s250, s500, s750 and s963 opened the right songs, a challenge link kept its code, a new visitor was sent on, and saved data moved with the original kept. Not covered: real phones, installed home-screen apps, offline use, YouTube playback, camera.

An app installed on an iPhone home screen can keep its own storage, so those players may need Settings, Save a backup, then Restore on the new site.

---

# Earlier notes on moving

Serve this directory over HTTPS, including the manifest, service worker, fonts, JS, images and data files. Preserve query strings such as printed card links (?s=) and challenges (?c=). Keep the GitHub Pages URL and its storage available. A redirect of the entire old origin would break access to browser saves.

0. The Move progress links are hidden until the new site is ready. At launch, link transfer.html again from the footer and Settings in index.html and from guide.html.
1. Set the verified destination URL with its trailing slash in js/transfer.js on both sites. Use a separate origin dedicated to Track Record. The sender and receiver check both origin and window identity. Avoid opener isolation on transfer.html. Serve the new site’s 404 and Open Graph links with its own absolute URL. Keep oldSite unchanged.
2. Test on both sites in the same browser. Save a backup in Settings first. At the old site, open Move progress. Check the displayed destination. Approve replacement in the new tab. Check the saved turn, trophies, collection, Daily streak and settings. Direct transfer omits device-specific flags, reported problems and prior restore snapshots. It never deletes the source. Close unrelated game tabs before transfer. File backups remain available for different devices and exclude active games.
3. Test a printed QR code, challenge, install, offline reload, real YouTube playback and camera access on iOS Safari and Android Chrome. Confirm DNS, TLS, referrer behavior for embeds, hosting privacy disclosures and music/embed terms before switching links. Bump the build and cache versions when changing hosts.
4. Run python build/check_deck.py before each release. To enable a sanctioned alternate clip, add an alternate object with yt and optional start (seconds) to the track metadata. Verify matching recordings and start times manually. The current catalog supplies only one video per song.

## Standalone launch
GitHub Pages does not apply _headers. Configure the equivalent response headers if the destination does not use this file. Verify with curl -I and test camera and video embeds. Keep transfer.html compatible with its opener. Verify private support and security inboxes before adding addresses. Until then, reports open GitHub. To switch to email, fill in email and security in REPORT in index.html, and update the Privacy section of guide.html. Never request backups in public reports.
