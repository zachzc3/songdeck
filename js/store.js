/* Song Deck storage (beta)
 *
 * Everything the page remembers on this phone goes through here, so there is
 * one place to change how it's kept. Today it's localStorage only.
 *
 * Keys (shared with the live page, so old settings carry over):
 *   sd_cliplen   clip length ("15" | "30" | "60" | "full")      existing
 *   sd_video     "1" video on, "0" audio only                   existing (the beta no longer
 *                uses it: the video is covered until Flip card, with a per-song Peek)
 *   sd_mode      "classic" | "buckhouse"                         new
 *   sd_played    { ids: [song ids played this game], last: ms }  new (Buckhouse no-repeat list)
 *   sd_game      the game in progress (players, scores, turn); see below      new
 *   sd_undo      { game, song, judge }: the game just before the last scored turn (group games)
 *   sd_theme     "light" | "dark"; missing = follow the phone                  new
 *
 * Events: the page calls SongDeckStore.emit(name, detail) at key moments, and
 * anything can listen with SongDeckStore.on(name, fn). Your local-save layer
 * (js/local-save.js) hooks in here. Event names:
 *   "ready"    { cards, extras }                       deck loaded
 *   "mode"     { mode }                                mode switched
 *   "pick"     { mode, cardId, songId, year, bonus, song }   a song is ready to play
 *   "play"     { songId, cardId, mode }                Play / Replay pressed
 *   "reveal"   { songId, cardId, mode, song }          Flip card pressed
 *   "newgame"  { reason: "button" | "idle" }           played list cleared
 *   "deadvideo"{ songId, code }                        YouTube refused a video
 *   "theme"    { theme: "light"|"dark" }               sun / moon tapped on this phone
 *   "game:start" { game }                              Go pressed, or a rematch
 *   "turn"     { player, round, game }                 a player's turn begins
 *   "score"    { player, field: "points"|"chips", delta, reason, game }
 *              reason: "year" | "title" | "artist" | "steal" | "edit"
 *   "undo"     { game }                                Undo last turn: the game as it was before that turn was scored
 *   "game:end" { winner, game, ended? }                someone reached the target, or End game
 * pick / play / reveal also carry { player } during a game (null in free play).
 *
 * The game itself is saved under sd_game:
 *   { mode, clip, target, turn, round, over, winner, started,
 *     players: [{ id, name, color, icon, clip, points, chips, turns }],
 *     (a player's clip is null = use the game default, "15"|"30"|"60"|"full", or "c<secs>" for custom)
 *     log: [{ at, player, card, song, year, title, artist, stolenBy }] }   (last 300 turns)
 */
(function(){
  "use strict";
  var IDLE_RESET_MS = 8 * 60 * 60 * 1000; // a new game starts after 8 hours with no pick
  var listeners = {};

  function getRaw(key, fallback){
    try{ var v = localStorage.getItem(key); return v === null ? fallback : v; }catch(e){ return fallback; }
  }
  function setRaw(key, value){
    try{ localStorage.setItem(key, value); }catch(e){}
  }
  function getJSON(key, fallback){
    try{ var v = localStorage.getItem(key); return v ? JSON.parse(v) : fallback; }catch(e){ return fallback; }
  }
  function setJSON(key, value){ setRaw(key, JSON.stringify(value)); }

  var Store = {
    getRaw: getRaw, setRaw: setRaw, getJSON: getJSON, setJSON: setJSON,

    mode: function(){
      var m = getRaw("sd_mode", "classic");
      return m === "buckhouse" ? "buckhouse" : "classic";
    },
    setMode: function(m){
      m = m === "buckhouse" ? "buckhouse" : "classic";
      setRaw("sd_mode", m);
      Store.emit("mode", { mode: m });
      return m;
    },

    // ---- Buckhouse played list (no repeats within a game)
    played: function(){
      var p = getJSON("sd_played", null);
      if(!p || !Array.isArray(p.ids)) return { ids: [], last: 0 };
      if(p.last && Date.now() - p.last > IDLE_RESET_MS){
        Store.newGame("idle");
        return { ids: [], last: 0 };
      }
      return p;
    },
    markPlayed: function(id){
      var p = Store.played();
      var i = p.ids.indexOf(id);
      if(i !== -1) p.ids.splice(i, 1); // move to the end so lastPlayed() is right
      p.ids.push(id);
      p.last = Date.now();
      setJSON("sd_played", p);
    },
    lastPlayed: function(){
      var p = Store.played();
      return p.ids.length ? p.ids[p.ids.length - 1] : null;
    },
    newGame: function(reason){
      setJSON("sd_played", { ids: [], last: 0 });
      Store.emit("newgame", { reason: reason || "button" });
    },

    // ---- events
    on: function(name, fn){ (listeners[name] = listeners[name] || []).push(fn); },
    off: function(name, fn){
      var l = listeners[name] || [];
      var i = l.indexOf(fn); if(i !== -1) l.splice(i, 1);
    },
    emit: function(name, detail){
      (listeners[name] || []).slice().forEach(function(fn){
        try{ fn(detail || {}); }catch(e){ if(window.console) console.warn("SongDeckStore listener failed", name, e); }
      });
    }
  };

  window.SongDeckStore = Store;
})();
