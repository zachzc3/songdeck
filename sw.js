/* Know That Beat (Song Deck) service worker — makes the page + data work with no signal.
 * Bump CACHE, and the build in game.html's and index.html's <meta> to match, when you change the page. That clears old copies and tells open tabs to update.
 * Same-origin requests are network-first: phones get the newest page whenever
 * they're online, and the cached copy is the fallback when there's no signal.
 * Note: audio still streams from YouTube and needs a connection to play.
 */
const CACHE = "songdeck-v1.3.0";
const SHELL = [
  "./icons/vinny.svg",
  "./guide.html", "./launch.css", "./news.html", "./transfer.html", "./js/transfer.js",
  "./vendor/fonts/dm-sans.woff2", "./vendor/fonts/space-grotesk.woff2", "./vendor/fonts/ibm-plex-mono.woff2",
  "./", "./index.html", "./game.html", "./manifest.webmanifest",
  "./cards.html", "./manifest-cards.webmanifest",
  "./js/store.js", "./js/scanner.js", "./js/local-save.js", "./js/backup.js", "./js/djz.js", "./js/band.js", "./vendor/jsQR.js",
  "./icons/icon-192.png", "./icons/icon-512.png", "./icons/apple-touch-icon.png",
  "./songs.json", "./extras.json", "./dates.json", "./charts.json", "./tags.json",
];

self.addEventListener("install", (e) => {
  e.waitUntil(
    caches.open(CACHE)
      // one missing file shouldn't stop the install
      .then((c) => Promise.all(SHELL.map((u) => c.add(new Request(u, { cache: "reload" })).catch(() => {}))))
      .then(() => self.skipWaiting())
  );
});

self.addEventListener("activate", (e) => {
  e.waitUntil(
    caches.keys()
      .then((keys) => Promise.all(keys.filter((k) => k.startsWith("songdeck-") && k !== CACHE).map((k) => caches.delete(k))))
      .then(() => self.clients.claim())
  );
});

self.addEventListener("fetch", (e) => {
  if (e.request.method !== "GET") return;
  const url = new URL(e.request.url);
  if (url.origin !== location.origin) return; // let YouTube etc. hit the network

  // network-first, cache as the offline fallback
  e.respondWith(
    fetch(e.request, { cache: "no-cache" })   // GitHub lets browsers keep a page for 10 minutes: always ask if there's a newer one
      .then((res) => {
        if (res && res.ok && !url.search) {
          const copy = res.clone();
          caches.open(CACHE).then((c) => c.put(e.request, copy));
        }
        return res;
      })
      .catch(() =>
        caches.match(e.request, { ignoreSearch: e.request.mode === "navigate" })
          .then((hit) => hit || (e.request.mode === "navigate" ? caches.match("./index.html") : Response.error()))
      )
  );
});
