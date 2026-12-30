/* Know That Beat / Track Record — save and restore stats.
 *
 * A backup is one line of text: "TR1." + the data as base64url + "." + a check number. The file and the code you copy are the same
 * text, so either one restores on any device. Nothing is sent anywhere. It holds stats, best scores, Daily 10 results,
 * misses, which songs have been heard, each character's accessories, and player names with the character each one last used.
 *
 * read() trusts nothing. Everything is checked and rebuilt, so a cut-off, edited or made-up backup can't put anything odd on the page.
 * Later versions: keep reading TR1 forever, since people will have old files.
 */
(function(){
  "use strict";
  var TAG = "TR1", MAX = 200000, WEARS = ["tophat", "party", "beanie", "shades", "hearts", "stars", "scarf", "bow", "chain"];

  function b64(bin){ return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, ""); }
  function unb64(t){ return atob(t.replace(/-/g, "+").replace(/_/g, "/")); }
  function check(t){ var h = 2166136261; for(var i = 0; i < t.length; i++) h = Math.imul(h ^ t.charCodeAt(i), 16777619); return (h >>> 0).toString(36); }

  // A list of songs as one bit each: s001 is bit 0 of the "s" list, x0001 of the "x" list. Order isn't kept.
  function pack(ids){
    var out = {};
    ["s", "x"].forEach(function(k){
      var bytes = [];
      ids.forEach(function(id){
        if(!/^(s\d{3}|x\d{4})$/.test(id) || id.charAt(0) !== k) return;
        var n = +id.slice(1) - 1; if(n < 0) return;
        while(bytes.length <= n >> 3) bytes.push(0);
        bytes[n >> 3] |= 1 << (n & 7);
      });
      out[k] = b64(String.fromCharCode.apply(null, bytes));
    });
    return out;
  }
  function unpack(o){
    var ids = [];
    ["s", "x"].forEach(function(k){
      if(!o || typeof o[k] !== "string" || o[k].length > 2000) return;
      var bin = unb64(o[k]);
      for(var i = 0; i < bin.length * 8; i++) if(bin.charCodeAt(i >> 3) >> (i & 7) & 1) ids.push(k + ("000" + (i + 1)).slice(k === "s" ? -3 : -4));
    });
    return ids;
  }

  function num(v, max){ return typeof v === "number" && isFinite(v) && v >= 0 && v <= max ? v : null; }
  function obj(v){ return v && typeof v === "object" && !Array.isArray(v) ? v : {}; }
  function pair(v, ratio){   // [right, tried], or [years off, songs] when it isn't a ratio
    var a = Array.isArray(v) ? num(v[0], 1e7) : null, b = Array.isArray(v) ? num(v[1], 1e6) : null;
    return a === null || b === null || b % 1 || (ratio && (a > b || a % 1)) ? [0, 0] : [a, b];
  }
  function when(v){ var n = num(v, Date.now() + 864e5); return n || Date.now(); }

  function clean(d, known){
    d = obj(d);
    var st = obj(d.stats), out = { at: when(d.at), stats: { since: when(st.since), dec: {} }, misses: {}, daily: {}, best: {} };
    Object.keys(obj(st.dec)).forEach(function(k){ var p = pair(st.dec[k], true); if(/^(19|20)\d0$/.test(k) && p[1]) out.stats.dec[k] = p; });
    out.stats.months = {};
    Object.keys(obj(st.months)).filter(function(k){return /^20\d\d-(0[1-9]|1[012])$/.test(k);}).sort().slice(-12).forEach(function(k){
      if(!Array.isArray(st.months[k])) return;
      var rows = st.months[k].slice(-200).filter(function(a){
        return Array.isArray(a) && a.length===3 && typeof a[0]==="string" && /^[sx]\d{3,4}$/.test(a[0]) && known(a[0]) &&
          ["timeline","closest","shazam","streams","billboard"].includes(a[1]) && (a[2]===0 || a[2]===1);
      });
      if(rows.length) out.stats.months[k]=rows;
    });
    out.stats.gen = {};      // by genre, since v131. Older backups have none
    Object.keys(obj(st.gen)).slice(0, 40).forEach(function(k){ var p = pair(st.gen[k], true); if(/^[A-Z][A-Za-z& -]{1,23}$/.test(k) && p[1]) out.stats.gen[k] = p; });
    ["title", "artist", "hilo", "shazam"].forEach(function(k){ out.stats[k] = pair(st[k], true); });
    ["off", "closest"].forEach(function(k){ out.stats[k] = pair(st[k], false); });
    Object.keys(obj(d.misses)).forEach(function(id){
      var m = obj(d.misses[id]), n = num(m.n, 1e5);
      if(known(id) && n && n % 1 === 0) out.misses[id] = { n: n, at: when(m.at) };
    });
    Object.keys(obj(d.daily)).forEach(function(k){
      var r = obj(d.daily[k]), right = num(r.right, 10), day = {};
      if(!/^[1-9]\d{0,4}$/.test(k) || right === null || right % 1) return;
      day.right = right;
      if(/^[0-3]{1,10}$/.test(r.marks)) day.marks = r.marks;
      if(num(r.off, 1e4) !== null) day.off = r.off;
      out.daily[k] = day;
    });
    Object.keys(obj(d.best)).forEach(function(k){
      if(/^(timeline|streams|billboard|closest|shazam)(:[a-z0-9]{1,6})?(\|[a-z]{1,8}:\d{1,4})?(\|half)?(\|pack:[a-z0-9]{1,12})?$/.test(k) && num(d.best[k], 1e5) !== null) out.best[k] = d.best[k];
    });
    out.heard = unpack(d.heard).filter(known);
    out.deck = unpack(d.deck).filter(known);
    out.recent = (Array.isArray(d.recent) ? d.recent : []).filter(function(id){ return typeof id === "string" && known(id); }).slice(0, 20);
    out.favorites = (Array.isArray(d.favorites) ? d.favorites : []).filter(function(f){
      return Array.isArray(f) && typeof f[0] === "string" && f[0] && f[0].length <= 32 && typeof f[1] === "string" && f[1].length <= 16;
    }).slice(0, 64).map(function(f){ return [f[0], f[1]]; });
    // { character number: "tophat shades chain" }. v116 backups have one outfit for the whole band.
    out.costumes = {};
    for(var c = 0; c < 12; c++){
      var w = d.costumes ? obj(d.costumes)[c] : d.costume;
      if(typeof w !== "string" || w.length > 60 || (!d.costumes && !w)) continue;
      out.costumes[c] = w.split(" ").filter(function(k){ return WEARS.indexOf(k) !== -1; }).slice(0, 3).join(" ");
    }
    out.pins = Array.isArray(d.pins) ? d.pins.filter(function(k){return typeof k==="string" && k.length<80;}).slice(0,3) : [];
    out.won = obj(d.won);
    return out;
  }

  // btoa only takes plain letters, and names can have accents or emoji
  function ascii(t){ return t.replace(/[^\x00-\x7f]/g, function(c){ return "\\u" + ("000" + c.charCodeAt(0).toString(16)).slice(-4); }); }

  window.TrackRecordBackup = {
    MAX: MAX,
    write: function(d){
      var body = b64(ascii(JSON.stringify({ at: d.at, stats: d.stats, misses: d.misses, daily: d.daily, best: d.best, heard: pack(d.heard), deck: pack(d.deck), recent: d.recent.slice(0, 20), favorites: d.favorites, pins:d.pins, won:d.won, costumes: d.costumes })));
      return TAG + "." + body + "." + check(body);
    },
    // known(id): is this a song on the site? Gives back { data } or { error }, in words to show.
    read: function(text, known){
      text = String(text || "").replace(/\s+/g, "");   // messaging apps add line breaks
      if(!text) return { error: "Choose your backup file or paste your code first." };
      if(text.length > MAX) return { error: "That’s too big to be a backup from this game." };
      var newer = /^TR(\d+)\./.exec(text), m = /^TR1\.([\w-]+)\.([a-z0-9]+)$/.exec(text);
      if(newer && +newer[1] > 1) return { error: "This backup is from a newer version of the site. Refresh the page and try again." };
      if(!newer) return { error: "That isn’t a backup from this game. A code starts with TR1." };
      if(!m || check(m[1]) !== m[2]) return { error: "This backup isn’t complete. Copy the whole code, or use the file instead." };
      try{ return { data: clean(JSON.parse(unb64(m[1])), known) }; }
      catch(e){ return { error: "This backup can’t be read." }; }
    }
  };
})();
