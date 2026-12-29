/* Vinny, the game's guide (he was called DJ Z before v79, so the code still says djz). To rename him, change NAME.
 * A record with headphones, sunglasses, a gold chain and legs, drawn like the band in band.js. He points at the next thing to press and says what to do.
 *
 * DJZ.show({ side, small, say, cheer }): go to one spot and stay there. He only moves when the next step needs him somewhere else.
 *   side: what to stand beside when there's room at the right (computer, TV). He says `say` in a speech bubble there.
 *   small: what to stand on when there isn't (phone). There's no room for a bubble, so the page shows the same words itself:
 *          <html> has the class "djside" only when the bubble is up, and the page hides its own copy then.
 *   cheer: jump for joy for a moment.
 * DJZ.hide(): gone.
 * DJZ.name: his name.
 * DJZ.art: his drawing, for the Learn to play button on home. He stands still there.
 *
 * He and his bubble are hidden from screen readers (the page's own copy isn't) and never in the way of a tap.
 * Drawn facing left, pointing left, so he always stands at the right of things. The styles are in index.html under "Vinny".
 */
(function(){
  "use strict";
  var NAME = "Vinny", ROOM = 160, el = null, now = null, said = null, timer = null;
  var INK = "#221932", PURPLE = "#7c4dcc", GOLD = "#ffcb42", WHITE = "#fffdf1", PALE = "#fff6e8";
  function line(d, w, c){ return '<path d="' + d + '" fill="none" stroke="' + (c || INK) + '" stroke-width="' + w + '"/>'; }
  function shape(d, f, w, c){ return '<path d="' + d + '" fill="' + f + '" stroke="' + (c || INK) + '" stroke-width="' + w + '"/>'; }
  function disc(x, y, r, f, w, c){ return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" fill="' + f + '" stroke="' + (c || INK) + '" stroke-width="' + (w || 0) + '"/>'; }
  function cup(x, f, w, c){ return '<rect x="' + x + '" y="48" width="17" height="33" rx="8" fill="' + f + '" stroke="' + c + '" stroke-width="' + w + '"/>'; }
  var LEGS = "M80 108V130M108 108V130", SHOES = "M84 130H70q-9 1-9 9h24zM104 130h14q9 1 9 9h-24z", BACKARM = "M134 88Q154 92 148 108", BAND = "M44 60C42-4 146-4 144 60",
    ARM = "M66 100Q58 100 48 88", GLOVE = "M44 73c4 0 8 3 8 7v9c0 6-4 9-10 9h-8c-5 0-8-3-8-7l-17-1c-7 0-7-11 0-11l18-1c2-5 7-6 17-5z",
    STAR = "M94 111l3 6 7 1-5 5 1 7-6-3-6 3 1-7-5-5 7-1z";
  function draw(point){
    return '<svg viewBox="0 0 160 150" width="100%" height="100%" stroke-linejoin="round" stroke-linecap="round">' +
    '<ellipse cx="94" cy="143" rx="44" ry="5" fill="' + INK + '" opacity=".18"/>' +
    // a pale edge all round, to keep him clear of the dark theme and of dark or purple buttons
    line(LEGS, 11, PALE) + shape(SHOES, PALE, 7.5, PALE) + line(BACKARM, 11, PALE) + disc(146, 112, 8.5, PALE, 7.5, PALE) + disc(94, 64, 49, PALE, 8, PALE) + line(BAND, 17, PALE) + cup(35, PALE, 7.5, PALE) + cup(136, PALE, 7.5, PALE) + shape(STAR, PALE, 6.5, PALE) +
    // legs, shoes and the arm at his side
    line(LEGS, 7) + shape(SHOES, PURPLE, 3.5) + line(BACKARM, 7) + disc(146, 112, 8.5, WHITE, 3.5) + disc(140, 108, 4, WHITE, 2.5) +
    // the record. Only its shine turns, the face keeps still
    disc(94, 64, 49, "#2a2139", 4) + '<g class="plate"><circle cx="94" cy="64" r="47" fill="none"/><path d="M94 64L72 21A48 48 0 0 1 94 16zM94 64L116 107A48 48 0 0 1 94 112z" fill="#fff" opacity=".16"/></g>' +
    disc(94, 64, 43.5, "none", 1.8, "#5a4d70") + disc(94, 64, 38, "none", 1.8, "#5a4d70") + disc(94, 64, 32, "#ff6b45", 3) +
    // sunglasses and a smirk
    shape("M64 50h60l-3 6q-2 13-13 13-10 0-12-11h-4q-2 11-12 11-11 0-13-13z", INK, 3) + line("M74 55l-3 7M80 55l-3 7M102 55l-3 7", 2.6, "#fff") + line("M81 77q14 9 27-3", 4) +
    // gold chain
    line("M62 101Q94 132 126 101", 8) + line("M62 101Q94 132 126 101", 4, GOLD) + shape(STAR, GOLD, 2.5) +
    // headphones
    line(BAND, 13) + line(BAND, 7, PURPLE) + cup(35, PURPLE, 3.5, INK) + cup(136, PURPLE, 3.5, INK) + line("M41 56v14", 3.5, "#c5adf7") +
    (point ?
    '<g class="aim"><g class="arm">' + shape(GLOVE, PALE, 7.5, PALE) + line(ARM, 7) + shape(GLOVE, WHITE, 3.5) + line("M27 90h9M29 84h8", 2.2) + '</g></g>' :
      line("M53 91Q32 93 36 110",11,PALE) + disc(36,113,9,PALE,7,PALE) +
      line("M53 91Q32 93 36 110",7) + disc(36,113,9,WHITE,3.5) + disc(42,109,4,WHITE,2.5)) +
    '<g class="tunes" fill="#ff6b45" font-family="system-ui,sans-serif" font-weight="800"><text x="145" y="26" font-size="20">♪</text><text x="16" y="46" font-size="17">♫</text></g></svg>';

  }
  var ART = draw(true);
  function place(jump, enter){
    if(!el || !now) return;
    var root = document.documentElement, W = root.clientWidth, H = window.innerHeight, card = document.getElementById("stage").getBoundingClientRect();
    var side = W - card.right >= ROOM; root.classList.toggle("djside", side);
    var t = document.querySelector(side ? now.side : now.small);
    if(!t){ el.style.visibility = "hidden"; return; }
    el.style.visibility = !side && now.leaves && t.getBoundingClientRect().bottom < 70 ? "hidden" : "";     // scrolled away: he goes too, rather than sit on the choices
    var r = t.getBoundingClientRect(), edge = Math.max(r.right, card.right), room = W - edge - 12;
    var w = side ? Math.min(210, Math.max(120, room)) : W < 360 ? 54 : 68, h = w * 150 / 160;
    // his finger is a bit over half way down
    var x = side ? Math.min(edge + 6, W - w - 8) : Math.min(r.right + 14, W - 2) - w, y = r.top + r.height / 2 - h * .56;
    var fit = Math.max(46, Math.min(H - h - 4, y));      // he stays on screen, and tips his arm toward anything lower down
    el.style.setProperty("--aim", (y > fit ? -Math.min(62, Math.atan2(y - fit, w * .5) * 57.3) : 0) + "deg");
    var tx = Math.round(x), ty = Math.round(fit);
    if(jump || enter) el.style.transition = "none";
    el.style.width = w + "px"; el.style.height = h + "px";
    var b = el.querySelector(".says"); b.hidden = !side;
    if(side){
      var bw = Math.min(Math.max(150, W - edge - 24), 290);
      var bx = Math.min(14, W - tx - bw - 12);
      b.style.width = bw + "px";
      b.style.left = bx + "px";
      b.style.setProperty("--tail", Math.max(18, Math.min(bw - 32, Math.round(w * .38 - bx))) + "px");
      b.style.fontSize = (W >= 1500 ? 19 : 16) + "px";
      b.classList.toggle("under", fit - b.offsetHeight - 14 < 60);      // no room above his head: below him
    }
    if(enter){
      el.style.transform = "translate(" + (W + 24) + "px," + ty + "px)";
      el.getBoundingClientRect();
      el.style.transition = "";
      el.style.transform = "translate(" + tx + "px," + ty + "px)";
      return;
    }
    el.style.transform = "translate(" + tx + "px," + ty + "px)";
    if(jump){ el.getBoundingClientRect(); el.style.transition = ""; }
  }
  window.DJZ = {
    name: NAME, art: ART, relaxed: draw(false),
    show: function(what){
      var enter = !el;
      if(enter){
        el = document.createElement("div"); el.id = "djz"; el.setAttribute("aria-hidden", "true"); el.innerHTML = '<div class="bob"></div><div class="says"></div>';
        document.documentElement.appendChild(el);   // outside body, which is zoomed on big screens
      }
      if(enter || !now || !!now.relaxed !== !!what.relaxed) el.querySelector(".bob").innerHTML = what.relaxed ? this.relaxed : ART;
      if(enter || said !== what.say){      // compared with the words on screen: the lesson changes the same object and shows it again
        said = what.say;
        el.querySelector(".says").innerHTML = what.say;
        clearTimeout(timer); el.classList.toggle("cheer", !!what.cheer);
        if(what.cheer) timer = setTimeout(function(){ if(el) el.classList.remove("cheer"); }, 1600);
      }
      now = what; place(false, enter);
    },
    hide: function(){ clearTimeout(timer); now = null; document.documentElement.classList.remove("djside"); if(el){ el.remove(); el = null; } }
  };
  function follow(){ if(el) place(true); }
  window.addEventListener("scroll", follow, { passive: true });
  window.addEventListener("resize", follow);
})();
