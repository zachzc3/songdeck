/* ======================================================================
 * LOCAL SAVE LAYER  —  yours to build (left empty on purpose)
 * ======================================================================
 *
 * beta.html loads this file after js/store.js and before the game starts.
 * Nothing in the game depends on it, so you can change it freely.
 *
 * Hook into the game with SongDeckStore.on(eventName, fn). What each event
 * sends is listed at the top of js/store.js. The useful ones for saving games:
 *
 *   SongDeckStore.on("pick",    function(d){ ... });  // a song was chosen (d.cardId, d.songId, d.year, d.bonus, d.mode)
 *   SongDeckStore.on("play",    function(d){ ... });  // Play / Replay
 *   SongDeckStore.on("reveal",  function(d){ ... });  // Flip card (d.song has year, title, artist)
 *   SongDeckStore.on("newgame", function(d){ ... });  // New game, or reset after 8 idle hours
 *   SongDeckStore.on("mode",    function(d){ ... });  // Classic / Buckhouse switched
 *
 * For reading and writing, use SongDeckStore.getJSON(key, fallback) and
 * SongDeckStore.setJSON(key, value) (localStorage, errors swallowed).
 * Pick your own key names starting with "sd_" so they sit with the others,
 * and don't reuse sd_cliplen, sd_video, sd_mode or sd_played.
 *
 * On iPhone, the home screen app and Safari keep separate storage, so a save
 * made in one won't show in the other.
 *
 * Example (delete when you write the real thing):
 *
 *   SongDeckStore.on("reveal", function(d){
 *     var log = SongDeckStore.getJSON("sd_history", []);
 *     log.push({ at: Date.now(), card: d.cardId, song: d.songId, mode: d.mode });
 *     SongDeckStore.setJSON("sd_history", log.slice(-500));
 *   });
 */
(function(){
  "use strict";
  // your code here
})();
