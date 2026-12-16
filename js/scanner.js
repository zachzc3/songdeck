/* Song Deck in-page card scanner (beta)
 *
 * SongDeckScanner.open({ accept: fn(id) -> bool, onCard: fn(id), onClose: fn() })
 *   Opens a full-screen camera view inside the page (no new tabs).
 *   Every QR it sees goes through SongDeckScanner.parse(); if that gives a card
 *   id and accept(id) says yes, the camera stops and onCard(id) runs.
 *   QRs that aren't deck cards are ignored and scanning carries on.
 *
 * Decoding: the browser's BarcodeDetector where it exists (Android Chrome),
 * otherwise the vendored jsQR (vendor/jsQR.js, loaded only when needed).
 * iPhone Safari has no BarcodeDetector, so it uses jsQR.
 *
 * The camera is turned off on a hit, on Cancel and when the page is hidden.
 * That matters on iPhone: while the camera is on, Safari can reroute or
 * quieten other audio, so it must be off before a song plays.
 */
(function(){
  "use strict";

  var overlay, video, canvas, ctx, msg, stream = null, loopTimer = null, detector = null;
  var opts = null, busy = false, lastBad = "", jsqrLoading = null;

  // ---------- parsing: full card URL, "s042", or "42"
  function parse(text){
    if(!text) return null;
    text = ("" + text).trim();
    var id = null;
    if(/^https?:\/\//i.test(text)){
      try{
        var u = new URL(text);
        id = u.searchParams.get("s");
        if(!id && u.hash){ // tolerate #s=s042 just in case
          var m = u.hash.match(/[#&]s=([^&]+)/);
          if(m) id = decodeURIComponent(m[1]);
        }
      }catch(e){ return null; }
      if(!id) return null;
    }else{
      id = text;
    }
    return normalizeId(id);
  }
  function normalizeId(id){
    id = ("" + id).trim().toLowerCase();
    var m = id.match(/^s?0*(\d{1,4})$/);
    if(!m) return /^x\d{4,}$/.test(id) ? id : null;
    var n = parseInt(m[1], 10);
    if(!n) return null;
    var s = "" + n;
    while(s.length < 3) s = "0" + s;
    return "s" + s;
  }

  // ---------- UI
  function build(){
    if(overlay) return;
    overlay = document.createElement("div");
    overlay.id = "scanner";
    overlay.innerHTML =
      '<video id="scanvideo" playsinline muted autoplay></video>' +
      '<div class="scanframe"></div>' +
      '<div class="scanmsg" id="scanmsg">Point the camera at a card\'s QR code</div>' +
      '<button class="scancancel" id="scancancel">Cancel</button>';
    document.body.appendChild(overlay);
    video = overlay.querySelector("video");
    msg = overlay.querySelector("#scanmsg");
    overlay.querySelector("#scancancel").onclick = function(){ close(true); };
    canvas = document.createElement("canvas");
    ctx = canvas.getContext("2d", { willReadFrequently: true });
  }
  function say(t){ if(msg) msg.textContent = t; }

  // ---------- decoders
  function getDetector(){
    if(detector !== null) return Promise.resolve(detector);
    if(!("BarcodeDetector" in window)){ detector = false; return Promise.resolve(false); }
    return Promise.resolve(window.BarcodeDetector.getSupportedFormats ? window.BarcodeDetector.getSupportedFormats() : ["qr_code"])
      .then(function(f){
        detector = (f || []).indexOf("qr_code") !== -1 ? new window.BarcodeDetector({ formats: ["qr_code"] }) : false;
        return detector;
      })
      .catch(function(){ detector = false; return false; });
  }
  function loadJsQR(){
    if(window.jsQR) return Promise.resolve();
    if(jsqrLoading) return jsqrLoading;
    jsqrLoading = new Promise(function(resolve, reject){
      var s = document.createElement("script");
      s.src = "./vendor/jsQR.js";
      s.onload = function(){ resolve(); };
      s.onerror = function(){ jsqrLoading = null; reject(new Error("couldn't load the QR reader")); };
      document.head.appendChild(s);
    });
    return jsqrLoading;
  }
  function decodeFrame(){
    if(!video || video.readyState < 2 || !video.videoWidth) return Promise.resolve(null);
    if(detector){
      return detector.detect(video).then(function(codes){
        return codes && codes.length ? codes.map(function(c){ return c.rawValue; }) : null;
      }).catch(function(){ return null; });
    }
    if(!window.jsQR) return Promise.resolve(null);
    // scale down for speed; QR on a card fills a good part of the frame
    var w = video.videoWidth, h = video.videoHeight, max = 720;
    var k = Math.min(1, max / Math.max(w, h));
    canvas.width = Math.round(w * k); canvas.height = Math.round(h * k);
    ctx.drawImage(video, 0, 0, canvas.width, canvas.height);
    var img = ctx.getImageData(0, 0, canvas.width, canvas.height);
    var code = window.jsQR(img.data, img.width, img.height, { inversionAttempts: "dontInvert" });
    return Promise.resolve(code && code.data ? [code.data] : null);
  }

  function tick(){
    if(!stream || busy) return;
    busy = true;
    decodeFrame().then(function(texts){
      busy = false;
      if(!texts || !stream) return;
      for(var i = 0; i < texts.length; i++){
        var id = parse(texts[i]);
        if(id && (!opts.accept || opts.accept(id))){
          var cb = opts.onCard;
          close(false);
          if(navigator.vibrate) try{ navigator.vibrate(40); }catch(e){}
          cb && cb(id);
          return;
        }
        if(texts[i] !== lastBad){
          lastBad = texts[i];
          say(id ? "No card " + id + " in this deck" : "That QR isn't a Song Deck card");
        }
      }
    });
  }

  // ---------- open / close
  function open(o){
    opts = o || {};
    build();
    overlay.classList.add("on");
    document.documentElement.classList.add("scanning");
    lastBad = "";
    say("Starting the camera…");
    if(!navigator.mediaDevices || !navigator.mediaDevices.getUserMedia){
      say("This browser can't use the camera here. Open Classical in a browser with camera access, or choose an online game from Home.");
      return;
    }
    var ready = Promise.all([
      getDetector().then(function(d){ if(!d) return loadJsQR(); }),
      navigator.mediaDevices.getUserMedia({ video: { facingMode: { ideal: "environment" }, width: { ideal: 1280 }, height: { ideal: 720 } }, audio: false })
    ]);
    ready.then(function(res){
      var s = res[1];
      if(!overlay.classList.contains("on")){ stopTracks(s); return; } // cancelled while starting
      stream = s;
      video.srcObject = s;
      video.setAttribute("playsinline", ""); video.muted = true;
      var p = video.play(); if(p && p.catch) p.catch(function(){});
      say("Point the camera at a card's QR code");
      loopTimer = setInterval(tick, 160);
    }).catch(function(err){
      var name = err && err.name;
      if(name === "NotAllowedError" || name === "SecurityError"){
        say("Camera blocked. In Safari: aA menu > Website Settings > Camera > Allow, then try again.");
      }else if(name === "NotFoundError" || name === "OverconstrainedError"){
        say("No camera found on this device.");
      }else{
        say("Couldn't start the scanner" + (err && err.message ? ": " + err.message : "") + ".");
      }
    });
  }
  function stopTracks(s){
    try{ s && s.getTracks().forEach(function(t){ t.stop(); }); }catch(e){}
  }
  function close(cancelled){
    if(loopTimer){ clearInterval(loopTimer); loopTimer = null; }
    stopTracks(stream); stream = null; busy = false;
    if(video){ try{ video.pause(); }catch(e){} video.srcObject = null; }
    if(overlay) overlay.classList.remove("on");
    document.documentElement.classList.remove("scanning");
    var o = opts; opts = null;
    if(cancelled && o && o.onClose) o.onClose();
  }
  function isOpen(){ return !!(overlay && overlay.classList.contains("on")); }

  document.addEventListener("visibilitychange", function(){ if(document.hidden && isOpen()) close(true); });
  window.addEventListener("pagehide", function(){ if(isOpen()) close(true); });

  window.SongDeckScanner = { open: open, close: function(){ close(true); }, isOpen: isOpen, parse: parse, normalizeId: normalizeId };
})();
