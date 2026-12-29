# Moving Track Record

Serve this directory over HTTPS, including the manifest, service worker, fonts, JS, images and data files. Preserve query strings such as printed card links (?s=) and challenges (?c=). Keep the GitHub Pages URL and its storage available. A redirect of the entire old origin would break access to browser saves.

0. The Move progress links are hidden until the new site is ready. At launch, link transfer.html again from the footer and Settings in index.html and from guide.html.
1. Set the verified destination URL with its trailing slash in js/transfer.js on both sites. Use a separate origin dedicated to Track Record. The sender and receiver check both origin and window identity. Avoid opener isolation on transfer.html. Serve the new site’s 404 and Open Graph links with its own absolute URL. Keep oldSite unchanged.
2. Test on both sites in the same browser. Save a backup in Settings first. At the old site, open Move progress. Check the displayed destination. Approve replacement in the new tab. Check the saved turn, trophies, collection, Daily streak and settings. Direct transfer omits device-specific flags, reported problems and prior restore snapshots. It never deletes the source. Close unrelated game tabs before transfer. File backups remain available for different devices and exclude active games.
3. Test a printed QR code, challenge, install, offline reload, real YouTube playback and camera access on iOS Safari and Android Chrome. Confirm DNS, TLS, referrer behavior for embeds, hosting privacy disclosures and music/embed terms before switching links. Bump the build and cache versions when changing hosts.
4. Run python build/check_deck.py before each release. To enable a sanctioned alternate clip, add an alternate object with yt and optional start (seconds) to the track metadata. Verify matching recordings and start times manually. The current catalog supplies only one video per song.

## Standalone launch
GitHub Pages does not apply _headers. Configure the equivalent response headers if the destination does not use this file. Verify with curl -I and test camera and video embeds. Keep transfer.html compatible with its opener. Verify private support and security inboxes before adding addresses. Until then, bug drafts are copy-only. Never request backups in public reports.
