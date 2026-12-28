/* DJ Z — the tutorial's guide. A DJ in headphones who flies on a record, points at the next thing to press and says what to do.
 *
 * DJZ.show({ side, small, say, cheer }): go to one spot and stay there. He only moves when the next step needs him somewhere else.
 *   side: what to stand beside when there's room at the right (computer, TV). He says `say` in a speech bubble there.
 *   small: what to stand on when there isn't (phone). There's no room for a bubble, so the page shows the same words itself:
 *          <html> has the class "djside" only when the bubble is up, and the page hides its own copy then.
 *   cheer: jump for joy for a moment.
 * DJZ.hide(): gone.
 * DJZ.art: his drawing, for the Learn to play button on home. He stands still there.
 *
 * He and his bubble are hidden from screen readers (the page's own copy isn't) and never in the way of a tap.
 * Drawn facing left, pointing left, so he always stands at the right of things. The styles are in index.html under "DJ Z".
 */
(function(){
  "use strict";
  var ROOM = 160, el = null, now = null, timer = null;
  var ART = '<svg viewBox="0 0 160 150" width="100%" height="100%">' +
    // the record he flies on
    '<g class="ride"><ellipse cx="94" cy="136" rx="56" ry="12" fill="#17171b"/><ellipse cx="94" cy="133" rx="56" ry="12" fill="#2b2b31"/><ellipse cx="94" cy="133" rx="40" ry="8" fill="none" stroke="#4b4b54"/><ellipse cx="94" cy="133" rx="19" ry="4.5" fill="#e2603c"/></g>' +
    // body, and the arm on the decks
    '<path d="M62 122c0-31 9-46 32-46s34 15 34 46z" fill="#7c4dcc"/><path d="M84 78l10 13 11-13z" fill="#5b34a3"/>' +
    // head, hair, face
    '<path d="M86 68h17v13c-5 5-12 5-17 0z" fill="#b9764a"/><circle cx="94" cy="46" r="27" fill="#d08f5f"/>' +
    '<path d="M67 44c-2-24 12-33 28-33 17 0 28 10 26 32-6-3-8-9-9-15-13 6-29 5-37 3-1 6-3 10-8 13z" fill="#2a1a14"/>' +
    '<g class="eyes"><rect x="71" y="41" width="18" height="12" rx="5" fill="#17171b"/><rect x="93" y="41" width="18" height="12" rx="5" fill="#17171b"/><path d="M88 45h6" stroke="#17171b" stroke-width="3"/><path d="M75 45l5 0M97 45l5 0" stroke="#fff" stroke-width="2.4" stroke-linecap="round"/></g>' +
    '<path d="M80 59c5 8 16 8 21 0z" fill="#fff" stroke="#7a4526" stroke-width="1.5" stroke-linejoin="round"/>' +
    // headphones
    '<path d="M66 45C64 3 124 3 122 45" fill="none" stroke="#e2603c" stroke-width="7" stroke-linecap="round"/><rect x="57" y="37" width="13" height="23" rx="6" fill="#e2603c"/><rect x="118" y="37" width="13" height="23" rx="6" fill="#e2603c"/><rect x="60" y="41" width="4" height="15" rx="2" fill="#ffb59c"/><rect x="124" y="41" width="4" height="15" rx="2" fill="#a83c1d"/>' +
    // decks
    '<rect x="54" y="103" width="82" height="24" rx="6" fill="#22222a" stroke="#fff" stroke-width="2"/><g class="plate"><circle cx="70" cy="115" r="8" fill="#0d0d10" stroke="#55555f"/><path d="M70 115l6-3" stroke="#ff9b7d" stroke-width="2"/></g><g class="plate"><circle cx="120" cy="115" r="8" fill="#0d0d10" stroke="#55555f"/><path d="M120 115l6-3" stroke="#ff9b7d" stroke-width="2"/></g>' +
    '<text x="95" y="120" text-anchor="middle" font-family="system-ui,sans-serif" font-weight="900" font-size="13" fill="#fff">DJ Z</text>' +
    '<path d="M121 88c9 4 10 12 3 18" fill="none" stroke="#7c4dcc" stroke-width="11" stroke-linecap="round"/><circle cx="122" cy="107" r="6" fill="#d08f5f"/>' +
    // the pointing arm and its big glove
    '<g class="aim"><g class="arm"><path d="M70 90L44 84" stroke="#7c4dcc" stroke-width="12" stroke-linecap="round"/><path d="M46 70c4 0 7 3 7 7v11c0 6-4 9-10 9h-9c-5 0-8-3-8-7l-18-1c-7 0-7-11 0-11l19-1c2-5 8-7 19-7z" fill="#fff" stroke="#17171b" stroke-width="3" stroke-linejoin="round"/><path d="M27 89h10M29 83h9" stroke="#17171b" stroke-width="2" stroke-linecap="round"/></g></g>' +
    '<g class="tunes" fill="#e2603c" font-family="system-ui,sans-serif" font-weight="800"><text x="134" y="34" font-size="20">♪</text><text x="140" y="66" font-size="17">♫</text></g></svg>';

  function place(jump){
    if(!el || !now) return;
    var root = document.documentElement, W = root.clientWidth, H = window.innerHeight, card = document.getElementById("stage").getBoundingClientRect();
    var side = W - card.right >= ROOM; root.classList.toggle("djside", side);
    var t = document.querySelector(side ? now.side : now.small); if(!t) return;
    el.style.visibility = !side && now.leaves && t.getBoundingClientRect().bottom < 70 ? "hidden" : "";     // scrolled away: he goes too, rather than sit on the choices
    var r = t.getBoundingClientRect(), room = W - Math.max(r.right, card.right) - 12;
    var w = side ? Math.min(210, room) : W < 360 ? 54 : 68, h = w * 150 / 160;
    // his finger is a bit over half way down
    var x = side ? Math.max(r.right, card.right) + 6 : Math.min(r.right + 14, W - 2) - w, y = r.top + r.height / 2 - h * .56;
    var fit = Math.max(46, Math.min(H - h - 4, y));      // he stays on screen, and tips his arm toward anything lower down
    el.style.setProperty("--aim", (y > fit ? -Math.min(62, Math.atan2(y - fit, w * .5) * 57.3) : 0) + "deg");
    if(jump) el.style.transition = "none";
    el.style.width = w + "px"; el.style.height = h + "px"; el.style.transform = "translate(" + Math.round(x) + "px," + Math.round(fit) + "px)";
    var b = el.querySelector(".says"); b.hidden = !side;
    if(side){
      b.style.width = Math.min(room - 26, 290) + "px"; b.style.fontSize = (W >= 1500 ? 19 : 16) + "px";
      b.classList.toggle("under", fit - b.offsetHeight - 14 < 60);      // no room above his head: below him
    }
    if(jump){ el.getBoundingClientRect(); el.style.transition = ""; }
  }
  window.DJZ = {
    art: ART,
    show: function(what){
      if(!el){
        el = document.createElement("div"); el.id = "djz"; el.setAttribute("aria-hidden", "true"); el.innerHTML = '<div class="bob">' + ART + '</div><div class="says"></div>';
        document.documentElement.appendChild(el);   // outside body, which is zoomed on big screens
        el.style.transition = "none"; el.style.transform = "translate(" + window.innerWidth + "px,-60px)"; el.style.width = "68px"; el.getBoundingClientRect(); el.style.transition = "";
      }
      if(!now || now.say !== what.say){
        el.querySelector(".says").innerHTML = what.say;
        clearTimeout(timer); el.classList.toggle("cheer", !!what.cheer);
        if(what.cheer) timer = setTimeout(function(){ if(el) el.classList.remove("cheer"); }, 1600);
      }
      now = what; place();
    },
    hide: function(){ clearTimeout(timer); now = null; document.documentElement.classList.remove("djside"); if(el){ el.remove(); el = null; } }
  };
  function follow(){ if(el) place(true); }
  window.addEventListener("scroll", follow, { passive: true });
  window.addEventListener("resize", follow);
})();
