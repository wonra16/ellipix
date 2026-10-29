/* Ellipix · Canvas › Kanban: same cards, columns Queued · With agents · Yours · Stuck · Done; no evidence = no Done (WS-3). */
window.TUVAL_MODUL = window.TUVAL_MODUL || [];
TUVAL_MODUL.push(ns => {
"use strict";
const {S,V,KOK,$,esc,uye,dug,uyarilar,UYARI_AD,kilitli,enIyiAjan,ciz,toast} = ns;
/* ---------- Kanban: the same data, status columns; dragging a card = changing its status ---------- */
const KOL=[["sirada","Sırada"],["ajanda","Ajanlarda"],["sende","Sende"],["takilan","Takılan"],["bitti","Bitti"]];
// bug hunt O6: "Yours" = what Today and the card call yours: your own open work, a decision, a card you took over
const benim=d=>d.yapan===ns.benUye().id&&d.durum!=="atlandi";
function kolOf(d){if(d.durum==="bitti")return"bitti";if(uyarilar(d).some(u=>u.t==="hata"))return"takilan";if(d.durum==="calisiyor")return"ajanda";if(d.durum==="bekliyor"||d.durum==="devralindi"||d.tur==="karar"&&d.durum!=="atlandi"||benim(d))return"sende";return"sirada";}
// your own card stays yours in the queue: hand it over with Assign (or drag it to With agents), not to Queued
function kbBirakSen(d,kol){if(kol==="sirada"&&benim(d)){toast(TS("buIsSendeAta"));return;}kbBirak(d,kol);}
function kanbanCiz(){const ks=S.dugumler.filter(d=>d.tur!=="not"),sor=dug(V.kanitSor);
  $("#kanban").innerHTML=(sor?`<div class="kb-sor" id="kbSor"><b>'${esc(sor.baslik)}' kaynaksız.</b> ${ns.TS("bittiYeGecmekIcin")}<input id="kbKanitMetin" placeholder="${ns.TS("kaynakLinkYaDa")}" aria-label="Kaynak" style="flex:1;min-width:180px;padding:7px 9px;border:1px solid var(--zemin4);background:var(--kart)"><button class="dug2" id="kbKanit">Kaynak eklendi, bitir</button><button class="dug2" id="kbVaz">${ns.TS("vazgec")}</button></div>`:"")+
    `<div class="kb">${KOL.map(([k,t])=>{const kk=ks.filter(d=>kolOf(d)===k);return`<div class="kb-kol" data-kol="${k}"><h3>${t}<small class="mono">${kk.length}</small></h3>${kk.map(d=>{const y=uye(d.yapan),u=uyarilar(d);
      return`<div class="kb-kart ${V.canli&&V.canli.id===d.id?"canli":""}" data-id="${d.id}"><b>${esc(d.baslik)}</b><span class="alt">${y?`<span class="rozet ${y.tur}"><span class="av">${y.ad[0]}</span>${y.ad}</span>`:""}${u.map(x=>`<span class="cip ${x.t==="hata"?"hata":x.t==="sari"?"sari":""}">${esc(UYARI_AD[x.k]||x.k)}</span>`).join("")}${d.durum==="bitti"&&d.kanit?'<span class="cip an">KAYNAK</span>':""}${d.not?'<span class="cip">✎ Not</span>':""}</span></div>`;}).join("")}</div>`;}).join("")}</div>
    <p class="etiket" style="margin-top:14px">${ns.TS("tuvalListeVeKanban")}</p>`;
  const k=$("#kbKanit");if(k){k.onclick=()=>{const t=$("#kbKanitMetin").value.trim();if(!t){toast(ns.TS("kaynagiYazLinkDosya"));$("#kbKanitMetin").focus();return;}const d=dug(V.kanitSor);d.kanit=t;d.durum="bitti";V.yeniMuhur=d.id;V.kanitSor=null;toast(`Bitti, kaynaklı: '${d.baslik}'`);ciz();};$("#kbVaz").onclick=()=>{V.kanitSor=null;ciz();};}}
function kbBirak(d,kol){const once=kolOf(d);if(kol===once)return;
  if(d.kart){toast(ns.TS("buIsMotorununKarti"));return;}
  if(V.canli&&V.canli.id===d.id){toast(`${V.canli.kim} ${ns.TS("suAnBunuDuzenliyor2")}`);return;}
  if(kilitli(d)){toast("Bu alana yetkin yok");return;}
  if(kol==="takilan"){toast(ns.TS("takilanKendiligindenDolarSor"));return;}
  if(kol==="bitti"&&!d.kanit&&d.tur!=="uygulama"){V.kanitSor=d.id;kanbanCiz();return;}
  if(kol==="bitti")d.durum="bitti";else if(kol==="sende")d.durum="bekliyor";else if(kol==="sirada")d.durum="sirada";
  else if(kol==="ajanda"){d.durum="calisiyor";if(!(uye(d.yapan)&&uye(d.yapan).tur==="ajan"))d.yapan=enIyiAjan(d).id;d.adim_yazi="ajana verildi";}
  toast(`'${d.baslik}' → ${KOL.find(x=>x[0]===kol)[1]}`);ns.kuralCalistir(d,kol);if(d.asama===4)ns.kuralCalistir(d,"teslim");ciz();}
let kbS=null;
$("#kanban").addEventListener("pointerdown",e=>{const c=e.target.closest(".kb-kart");if(!c||e.button!==0)return;e.preventDefault();kbS={id:c.dataset.id,sx:e.clientX,sy:e.clientY,el:null};try{$("#kanban").setPointerCapture(e.pointerId);}catch(_){}});
$("#kanban").addEventListener("pointermove",e=>{if(!kbS)return;if(!kbS.el&&Math.abs(e.clientX-kbS.sx)+Math.abs(e.clientY-kbS.sy)>5){kbS.el=document.createElement("div");kbS.el.className="ucan kb";kbS.el.textContent=dug(kbS.id).baslik;KOK.appendChild(kbS.el);}
  if(kbS.el){kbS.el.style.left=e.clientX-20+"px";kbS.el.style.top=e.clientY-14+"px";const k=document.elementFromPoint(e.clientX,e.clientY);document.querySelectorAll(".kb-kol").forEach(x=>x.classList.toggle("ust",!!k&&x===k.closest(".kb-kol")));}});
$("#kanban").addEventListener("pointerup",e=>{if(!kbS)return;const s=kbS;kbS=null;if(!s.el){V.secili=s.id;V.kaynak=null;ciz();return;}s.el.remove();
  const k=document.elementFromPoint(e.clientX,e.clientY),kol=k&&k.closest(".kb-kol");document.querySelectorAll(".kb-kol.ust").forEach(x=>x.classList.remove("ust"));if(kol)kbBirakSen(dug(s.id),kol.dataset.kol);});

return {kanbanCiz,kolOf};
});
