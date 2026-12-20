/* GitHub Pages 靜態版存檔：瀏覽器 localStorage（無伺服器）。
   與 Muse 伺服器版差異：進度只存在這台裝置的這個瀏覽器，
   清除瀏覽器資料或換裝置不會同步。存檔時機與伺服器版相同：
   切到背景、關閉頁面時才寫入，移動時不存檔、不輪詢。 */
(function(){
  var KEY="knowledge-island-adventure-save-v1";
  var statusEl=document.getElementById("save-status");
  var save=null;
  try{
    var raw=localStorage.getItem(KEY);
    if(raw) save=JSON.parse(raw);
  }catch(e){ save=null; }
  window.__gameInit(save);
  var last=JSON.stringify(window.__gameSerialize());
  statusEl.textContent=save?"已回到上次進度，繼續冒險！（進度存在這個瀏覽器）"
                            :"新冒險開始！進度會自動存在這個瀏覽器";
  function trySave(){
    try{
      var json=JSON.stringify(window.__gameSerialize());
      if(!json||json===last) return;
      localStorage.setItem(KEY,json);
      last=json;
      statusEl.textContent="進度已存檔，下次打開可以繼續玩";
    }catch(e){
      statusEl.textContent="存檔沒有成功（瀏覽器可能封鎖了本機儲存）";
    }
  }
  document.addEventListener("visibilitychange",function(){
    if(document.visibilityState==="hidden") trySave();
  });
  window.addEventListener("pagehide",trySave);
  window.addEventListener("beforeunload",trySave);
  /* 重新開始（有存檔才顯示，兩段確認） */
  if(save){
    var zone=document.getElementById("reset-zone");
    var btn=document.createElement("button");
    btn.type="button"; btn.className="save-btn"; btn.textContent="重新開始新冒險";
    btn.addEventListener("click",function(){
      zone.innerHTML="";
      var q=document.createElement("span");
      q.textContent="真的要刪掉進度，重新開始嗎？";
      q.style.cssText="font-weight:900;font-size:14px;margin-right:8px";
      var yes=document.createElement("button");
      yes.type="button"; yes.className="save-btn danger"; yes.textContent="是，重新開始";
      yes.addEventListener("click",function(){
        try{ localStorage.removeItem(KEY); }catch(e){}
        location.reload();
      });
      var no=document.createElement("button");
      no.type="button"; no.className="save-btn"; no.textContent="不要，繼續玩";
      no.addEventListener("click",function(){ location.reload(); });
      zone.appendChild(q); zone.appendChild(yes); zone.appendChild(no);
    });
    zone.appendChild(btn);
  }
})();
