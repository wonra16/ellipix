/* Ellipix · Tuval › Takvim: days follow the links and each card's duration (critical path marked) (WS-3). */
window.TUVAL_MODUL = window.TUVAL_MODUL || [];
TUVAL_MODUL.push(ns => {
"use strict";
const {S,$,esc,KOK} = ns;
function takvimCiz(z){
  const gunler={};S.dugumler.forEach(d=>{const g=Math.floor(z.es[d.id]||0);(gunler[g]=gunler[g]||[]).push(d);});
  const son=Math.max(3,...Object.keys(gunler).map(Number));let h=`<div class="tk">`;
  for(let g=0;g<=son;g++){h+=`<div class="tk-gun" data-g="${g}"><b>${g+1}${ns.TS("gun2")}</b><div class="kartlar">${(gunler[g]||[]).map(d=>`<span class="tk-kart ${z.yol.has(d.id)?"yol":""}">${esc(d.baslik)} <span class="cip">${d.durum==="bitti"?"bitti":d.gun.toLocaleString("tr-TR")+" gün"}</span></span>`).join("")||'<span class="etiket" style="padding:8px">'+ns.TS("bos")+'</span>'}</div></div>`;}
  // Trello lesson: the inbox (things caught from anywhere) is dragged onto a day; it becomes work there, with a clash warning
  // sahibi #22: a bare link first and a cut word read as raw data: the words first, the site after, cut at a word
  const okunur=t=>{t=String(t||"");const m=t.match(/^(https?:\/\/\S+)\s*[·|:–-]?\s*(.*)$/s);if(m){let h=m[1];try{const u=new URL(m[1]);h=(u.hostname.replace(/^www\./,"")+u.pathname).replace(/\/$/,"").split("/").slice(0,3).join("/");}catch(_){}t=m[2]?`${m[2]} · ${h}`:h;}
    if(t.length<=80)return t;const k=t.slice(0,80),b=k.lastIndexOf(" ");return(b>40?k.slice(0,b):k).replace(/[\s,.;:(·-]+$/,"")+"…";};
  const plan=new Set(S.dugumler.map(d=>d.gelen_id).filter(Boolean)),gelen=(((ns.MASA.veri()||{}).inbox)||[]).filter(x=>x&&x.durum==="bekliyor"&&!plan.has(x.id)).slice(0,30);
  $("#takvim").innerHTML=`<div class="tk-ust"><div class="tk-gelen"><span class="etiket">${ns.TS("gelenKutusuGuneSurukle")}</span>${gelen.map(x=>`<span class="tk-kart" data-gelen="${esc(x.id)}" title="Bir güne sürükle: o gün iş olur">${esc(okunur(x.metin))}</span>`).join("")||'<span class="etiket" style="padding:6px">'+ns.TS("bos")+'</span>'}</div>`+h+`</div></div><p class="etiket" style="margin-top:14px">${ns.TS("gunlerBagimliliklardanHesapl")}</p>`;
}
let tkS=null;
$("#takvim").addEventListener("pointerdown",e=>{const c=e.target.closest("[data-gelen]");if(!c||e.button!==0)return;e.preventDefault();tkS={id:c.dataset.gelen,ad:c.textContent,sx:e.clientX,sy:e.clientY,el:null};try{$("#takvim").setPointerCapture(e.pointerId);}catch(_){}});
$("#takvim").addEventListener("pointermove",e=>{if(!tkS)return;if(!tkS.el&&Math.abs(e.clientX-tkS.sx)+Math.abs(e.clientY-tkS.sy)>5){tkS.el=document.createElement("div");tkS.el.className="ucan kb";tkS.el.textContent=tkS.ad;KOK.appendChild(tkS.el);}
  if(tkS.el){tkS.el.style.left=e.clientX-20+"px";tkS.el.style.top=e.clientY-14+"px";const k=document.elementFromPoint(e.clientX,e.clientY);KOK.querySelectorAll(".tk-gun").forEach(x=>x.classList.toggle("ust",!!k&&x===k.closest(".tk-gun")));}});
$("#takvim").addEventListener("pointerup",e=>{if(!tkS)return;const s=tkS;tkS=null;if(s.el)s.el.remove();KOK.querySelectorAll(".tk-gun.ust").forEach(x=>x.classList.remove("ust"));
  const k=document.elementFromPoint(e.clientX,e.clientY),gun=k&&k.closest(".tk-gun");if(!s.el||!gun)return;const g=+gun.dataset.g,z=ns.zaman(),dolu=S.dugumler.filter(d=>Math.floor(z.es[d.id]||0)===g&&d.durum!=="bitti").length;
  const d=ns.yeniDugum("is",{sessiz:true});d.baslik=s.ad.slice(0,120);d.plan_gun=g;d.gelen_id=s.id;d.gun=1;ns.ciz();
  ns.toast(dolu>=3?`Çakışma: ${g+1}. gün zaten ${dolu} iş var. Yine de eklendi; istersen başka güne taşı.`:`Gelen kutusundan ${g+1}. güne eklendi`);});

return {takvimCiz};
});
