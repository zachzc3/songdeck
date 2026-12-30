/* Set the verified HTTPS destination on both hosts when the new domain is ready.
   Keep this source page at its original URL without a redirect. */
(function(){
  "use strict";
  const oldSite = "https://zachzc3.github.io/songdeck/";
  const newSite = "https://knowthatbeat.com/";
  const status = document.getElementById("status"), button = document.getElementById("move");
  const here = new URL("./", location.href).href;
  if(!newSite || !newSite.startsWith("https://") || ![oldSite,newSite].includes(here)){
    status.textContent = "Direct transfer will open when the new site launches. File backups are available now.";
    return;
  }
  if(self !== top) return;
  const keys = ("sd_cliplen sd_game sd_mode_streams sd_solo_best sd_theme sd_undo tr_cards_game tr_cards_undo tr_auto tr_banter tr_bonus tr_collection tr_compact tr_costume tr_costumes tr_daily tr_daily_game tr_daily_open tr_deck tr_display tr_favorites tr_fx tr_hello_off tr_home_seen tr_modes_wide tr_modes_phone tr_last_group tr_last_solo tr_learned tr_misses tr_mix tr_newscan tr_night tr_pending tr_pending_daily tr_pins tr_recent tr_shuffle tr_source tr_stats tr_tap tr_timers tr_tried tr_tv tr_wake tr_won").split(" ");
  function read(){return Object.fromEntries(keys.map(k=>[k,localStorage.getItem(k)]));}
  function write(data){
    for(const k of keys) if(data[k]===null) localStorage.removeItem(k);
    for(const k of keys) if(data[k]!==null) localStorage.setItem(k,data[k]);
  }
  if(here===oldSite){
    const origin = new URL(newSite).origin;
    let child;
    button.hidden=false;button.style.display="";
    button.textContent="Transfer to "+origin;
    button.onclick=()=>{
      child=window.open(newSite+"transfer.html","_blank");
      status.textContent=child?"Approve the transfer in the new tab.":"Allow pop-ups and try again.";
    };
    window.addEventListener("message",e=>{
      if(!child || e.source!==child || e.origin!==origin) return;
      if(e.data==="ready"){
        try{child.postMessage({type:"progress",data:read()},origin);}
        catch(err){status.textContent="Unable to read this browser’s storage.";}
      }
      if(e.data==="done"){
        try{localStorage.setItem("tr_moved","1");}catch(err){}   /* so index.html stops asking */
        status.textContent="Transfer complete. You can close this tab.";child=null;}
    });
  }else{
    const origin=new URL(oldSite).origin;
    if(!window.opener){
      status.textContent="Begin at the old site. ";
      const link=document.createElement("a");link.href=oldSite+"transfer.html";link.textContent="Open original site";status.append(link);return;
    }
    status.textContent="Waiting for the original site. If nothing happens, start again there or use your backup file.";
    window.addEventListener("message",e=>{
      if(e.source!==window.opener || e.origin!==origin || e.data?.type!=="progress") return;
      const data=e.data.data;
      if(!data || !keys.every(k=>data[k]===null || typeof data[k]==="string")) return;
      if(!data.sd_game && !data.tr_cards_game && !data.tr_daily_game && !data.tr_collection && !data.tr_daily && !data.tr_stats){
        status.textContent="No game history found. Check the browser you used to play.";return;
      }
      button.hidden=false;button.style.display="";button.textContent="Replace progress on this site";
      status.textContent="Progress received from "+origin+".";
      button.onclick=()=>{
        if(!confirm("Replace games and progress on this site with the original browser save?")) return;
        let before;
        try{before=read();write(data);}
        catch(err){
          status.textContent="Storage unavailable. Your original save is safe.";
          if(before) try{write(before);}catch(failure){status.textContent+=" Destination restore incomplete.";}
          return;
        }
        button.disabled=true;window.opener.postMessage("done",origin);location.replace("./");
      };
    });
    window.opener.postMessage("ready",origin);
  }
})();
