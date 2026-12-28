/* Vinny, the game's guide (he was called DJ Z before v79, so the code still says djz). To rename him, change NAME.
 * A record with a face and headphones, who flies on another record, points at the next thing to press and says what to do.
 *
 * DJZ.show({ side, small, say, cheer }): go to one spot and stay there. He only moves when the next step needs him somewhere else.
 *   side: what to stand beside when there's room at the right (computer, TV). He says `say` in a speech bubble there.
 *   small: what to stand on when there isn't (phone). There's no room for a bubble, so the page shows the same words itself:
 *          <html> has the class "djside" only when the bubble is up, and the page hides its own copy then.
 *   cheer: jump for joy for a moment.
 * DJZ.hide(): gone.
 * DJZ.name: his name. DJZ.crowned: his drawing with a crown, for the winner's screen.
 * DJZ.art: his drawing, for the Learn to play button on home. He stands still there.
 *
 * He and his bubble are hidden from screen readers (the page's own copy isn't) and never in the way of a tap.
 * Drawn facing left, pointing left, so he always stands at the right of things. The styles are in index.html under "Vinny".
 */
(function(){
  "use strict";
  var NAME = "Vinny", ROOM = 160, el = null, now = null, timer = null;
  var ART = '<svg viewBox="0 0 160 150" width="100%" height="100%">' +
    // the record he flies on
    '<g class="ride"><ellipse cx="94" cy="136" rx="56" ry="12" fill="#17171b"/><ellipse cx="94" cy="133" rx="56" ry="12" fill="#2b2b31"/><ellipse cx="94" cy="133" rx="40" ry="8" fill="none" stroke="#4b4b54"/><ellipse cx="94" cy="133" rx="19" ry="4.5" fill="#e2603c"/></g>' +
    // shirt. The pale edges keep him clear of the dark theme and the purple Learn to play button
    '<path d="M65 126c0-25 9-38 29-38s31 13 31 38z" fill="#7c4dcc" stroke="#fff6e8" stroke-width="2"/><text x="96" y="115" text-anchor="middle" font-family="system-ui,sans-serif" font-weight="900" font-size="13" fill="#fff">' + NAME.toUpperCase() + '</text>' +
    // his head: a record. Only its shine turns, the face keeps still
    '<circle cx="94" cy="50" r="42" fill="#17171b" stroke="#fff6e8" stroke-width="2"/><g class="plate"><circle cx="94" cy="50" r="41" fill="none"/><path d="M94 50L75 14A41 41 0 0 1 94 9zM94 50L113 86A41 41 0 0 1 94 91z" fill="#fff" opacity=".13"/></g>' +
    '<g fill="none" stroke="#45454f" stroke-width="1.5"><circle cx="94" cy="50" r="36"/><circle cx="94" cy="50" r="31"/></g><circle cx="94" cy="50" r="26" fill="#e2603c"/>' +
    '<g class="eyes" fill="#17171b"><ellipse cx="84" cy="46" rx="5" ry="6.5"/><ellipse cx="104" cy="46" rx="5" ry="6.5"/><g fill="#fff"><circle cx="85.5" cy="43.5" r="1.9"/><circle cx="105.5" cy="43.5" r="1.9"/></g></g>' +
    '<path d="M82 57c5 10 19 10 24 0z" fill="#fff" stroke="#17171b" stroke-width="2" stroke-linejoin="round"/>' +
    // headphones
    '<path d="M50 48C48-7 140-7 138 48" fill="none" stroke="#fff6e8" stroke-width="10"/><path d="M50 48C48-7 140-7 138 48" fill="none" stroke="#7c4dcc" stroke-width="7"/><g fill="#7c4dcc" stroke="#fff6e8" stroke-width="1.5"><rect x="42" y="38" width="15" height="28" rx="7"/><rect x="131" y="38" width="15" height="28" rx="7"/></g><rect x="45.5" y="43" width="4" height="17" rx="2" fill="#b79bf0"/>' +
    // the pointing arm and its big glove
    '<g class="aim"><g class="arm"><path d="M70 90L44 84" stroke="#7c4dcc" stroke-width="12" stroke-linecap="round"/><path d="M46 70c4 0 7 3 7 7v11c0 6-4 9-10 9h-9c-5 0-8-3-8-7l-18-1c-7 0-7-11 0-11l19-1c2-5 8-7 19-7z" fill="#fff" stroke="#17171b" stroke-width="3" stroke-linejoin="round"/><path d="M27 89h10M29 83h9" stroke="#17171b" stroke-width="2" stroke-linecap="round"/></g></g>' +
    '<g class="tunes" fill="#e2603c" font-family="system-ui,sans-serif" font-weight="800"><text x="143" y="24" font-size="20">♪</text><text x="142" y="92" font-size="17">♫</text></g></svg>';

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
    name: NAME, art: ART,
    crowned: ART.replace("</svg>", '<path d="M70 4L66-20 81-9 94-26 107-9 122-20 118 4z" fill="#f2c230" stroke="#17171b" stroke-width="2.5" stroke-linejoin="round"/><g fill="#e2603c"><circle cx="94" cy="-5" r="3.5"/><circle cx="80" cy="-3" r="2.5"/><circle cx="108" cy="-3" r="2.5"/></g></svg>'),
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
