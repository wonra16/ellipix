/* Ellipix · Canvas assistant, the "Who should help?" picker, ghost proposals, notes, Agents and models (WS-3). */
window.TUVAL_MODUL = window.TUVAL_MODUL || [];
TUVAL_MODUL.push(ns => {
"use strict";
const {tavan,S,V,UYE,ASAMA,TIP,LW,NH,UST,KOK,$,tl,esc,trk,uye,dug,gelen,giden,ulasir,baglaDene,uyarilar,kilitli,burada,enIyiAjan,oneriler,bosYer,ciz,sigdir,toast,geriAl,tipVeri,ORNEK,istek,kaydetPlanla} = ns;
/* ---------- Canvas assistant: who helps, ghost change, validation, Apply / Fix / Cancel, one-click undo, Ask the assistant ----------
   The assistant cannot write the canvas freely: it only proposes 5 canvas actions (add, link, assign, move, remove). Each action is validated; applying is the human's job.
   First a rule-based helper on this computer (no model, free) shows a draft at once; the chosen agent gets the real request
   through /api/v2/canvas/assistant: your own agent (MCP) reads it from its inbox and proposes with canvas_propose, a local model
   answers on this computer, the cloud is off in this copy (no charge). Private work is never sent to a non-local agent. */
const ASISTAN={ // group: linked = an agent/key the user connected · local = this computer · cloud = Ellipix
  bulut:{ad:"Ellipix asistanı",alt:"bulut · bu kopyada kapalı",grup:"bulut",tip:"bulut",mal:"bu kopyada kapalı",giz:"bulut",hiz:"hızlı",yerel:false,istek:.04}};
// agents the workspace knows (Settings › Agents): added to the picker, never a key
// what the workspace really has (the main agent from settings, Settings > Agents records); nothing is invented
const KURAL={ad:"Kurallı yardımcı",alt:"model yok · bu bilgisayarda",grup:"",tip:null,mal:"ücretsiz",giz:"dışarı çıkmaz",hiz:"anında",yerel:true,istek:0};
const mcpAd={claude_code:"Claude Code",codex:"Codex",cursor:"Cursor",opencode:"OpenCode"};
function ajanlarAl(){return istek("/api/v2/canvas/agents").then(j=>{((j&&j.ajanlar)||[]).forEach(x=>{ASISTAN[x.id]={ad:x.ad,alt:x.alt,grup:x.grup,tip:x.tip,uc:x.uc,mal:x.yerel?ns.TS("ucretsiz"):x.tip==="mcp"?ns.TS("seninAboneligin"):ns.TS("seninAnahtarinUcretSaglayici"),giz:x.yerel?ns.TS("gizliDisariCikmaz"):"model bulutta",hiz:x.yerel?ns.TS("yavas"):ns.TS("hizli"),yerel:!!x.yerel,istek:0};});
  if(!ASISTAN[V.asistan])V.asistan=Object.keys(ASISTAN).find(k=>ASISTAN[k].grup==="bagli")||Object.keys(ASISTAN).find(k=>ASISTAN[k].grup==="yerel")||null;asistanCiz();});}
const GRUP={bagli:"Bağlı ajanlarım",yerel:"Yerel modeller",bulut:"Ellipix bulutu"};
const EYLEM={ekle:{ad:ns.TS("hkYeniKart"),im:"+",s:""},bagla:{ad:ns.TS("hkBaglanir"),im:"→",s:"o"},ata:{ad:ns.TS("hkYapanDegisir"),im:"@",s:"o"},tasi:{ad:ns.TS("hkSutunDegisir"),im:"↦",s:"o"},kaldir:{ad:ns.TS("hkArsiveGider"),im:"−",s:"s"},adlandir:{ad:ns.TS("hkAdDegisir"),im:"Aa",s:"o"}};
V.asistan="sef";V.sohbet=[];V.baglam=null;V.geriSon=null;
const ORNEK_CUMLE=["Reels için kapak ve metni ajan yapsın, ben onaylayayım","Müzik işini kaldır","Ders notunu Teslim'e taşı","Kurguyu Ece yapsın","Ece ders notunu yapsın","Kapak görsellerini Kurgucu yapsın","Rakipleri araştırsın, bulguları ben seçeyim","Reklama başlamadan onay kapısı ekle"];
// example sentences: the sample flow's own; for a real project they are built from its cards and team
function ornekCumleler(){const en=ns.MASA.dil()==="en";if((S.ipuclari||[]).length)return S.ipuclari; // the template's own hints (Order 4.3)
  if(ORNEK()&&!en)return ORNEK_CUMLE; // in English the examples quote the cards' own words, so the rule helper finds them
  if(en){const acik=S.dugumler.filter(d=>d.durum!=="bitti"&&d.tur!=="not"),ilk=acik[0],ajan=UYE.find(u=>u.tur==="ajan"),kisa=d=>d.baslik.split(/\s+/).slice(0,3).join(" ");
    return[ilk&&ajan&&`${ajan.ad} does ${kisa(ilk)}`,ilk&&`Remove ${kisa(ilk)}`,acik[1]&&`Move ${kisa(acik[1])} to Delivery`,"Research the competitors, I pick the finds","Add a proof step","Add an approval gate before the ad"].filter(Boolean);}const acik=S.dugumler.filter(d=>d.durum!=="bitti"&&d.tur!=="not"),ilk=acik[0],ajan=UYE.find(u=>u.tur==="ajan"),kisa=d=>d.baslik.split(/\s+/).slice(0,3).join(" ");
  return[ilk&&ajan&&`${kisa(ilk)} işini ${ajan.ad} yapsın`,ilk&&`${kisa(ilk)} işini kaldır`,acik[1]&&`${kisa(acik[1])} işini Teslim'e taşı`,ns.TS("rakipleriArastirsinBulgulari"),ns.TS("kaynakAdimiEkle"),ns.TS("reklamaBaslamadanOnayKapisi")].filter(Boolean);}
ajanlarAl();
function ornekCiz(){$("#ornekler").innerHTML=ornekCumleler().map(o=>`<button type="button" data-ornek="${esc(o)}">${esc(o)}</button>`).join("");}
ornekCiz();
$("#ornekler").addEventListener("click",e=>{const b=e.target.closest("[data-ornek]");if(b){$("#soyleGir").value=b.dataset.ornek;soyle(b.dataset.ornek);}});
$("#soyleForm").addEventListener("submit",e=>{e.preventDefault();const m=$("#soyleGir").value.trim();if(m)soyle(m);});
// private context: when the selected work, the chat context or the paused request is private, cloud options lock (in the product the server filters too)
function gizliBag(){const h=V.hayalet;return [dug(V.baglam),dug(V.secili),h&&h.engel?dug(h.gizli):null].find(d=>d&&d.gizli)||null;}
const etk=a=>`<span class="etk"><span class="cip ${a.istek?"sari":"an"}">${a.mal}</span><span class="cip ${a.yerel?"an":""}">${a.giz}</span><span class="cip">${a.hiz}</span></span>`;
function asistanCiz(){const a=ASISTAN[V.asistan]||{ad:ns.TS("bagliAjanYok"),alt:ns.TS("secYaDaAjanlar"),grup:"",mal:"—",giz:"—",hiz:"—",yerel:true,istek:0},g=gizliBag();
  let h=`<div class="secici"><button type="button" class="sec-dug" id="asSecDug" aria-haspopup="listbox" aria-expanded="${!!V.secAcik}"><b>${a.grup==="bagli"?'<i class="nk" title="'+ns.TS("bagli")+'"></i>':""}${esc(a.ad)}<small>${esc(a.alt)}</small></b><span class="ok">▾</span>${etk(a)}</button>`;
  if(V.secAcik){h+=`<div class="sec-liste" id="asListe" role="listbox" aria-label="${ns.TS("asistanSec")}">`;
    Object.keys(GRUP).forEach(gr=>{const ks=Object.keys(ASISTAN).filter(k=>ASISTAN[k].grup===gr);if(!ks.length)return;h+=`<div class="sec-grup etiket">${GRUP[gr]}</div>`;
      ks.forEach(k=>{const x=ASISTAN[k],kil=g&&!x.yerel;h+=`<button type="button" class="sec-sat" role="option" data-as="${k}" aria-selected="${V.asistan===k}" ${kil?"disabled":""}><b>${esc(x.ad)}<small>${esc(x.alt)}</small></b><span>${V.asistan===k?"✓":""}</span>${etk(x)}${kil?`<span class="neden">⊘ Kilitli: '${esc(g.baslik)}${ns.TS("gizliIsYalnizYerel2")}</span>`:""}</button>`;});});
    h+=`<button type="button" class="dug2" id="secAjanEkle" style="margin:8px 6px 4px">+ Ajan ekle (Ayarlar › Ajanlar)</button></div>`;}
  $("#asistanSec").innerHTML=h+`</div>`;}
// the same picker inside the work card: grouped list, cloud off on private work
function modelSelect(d){const v=d.model||(d.gizli?"yerel":V.asistan);return`<select id="fModel">${Object.keys(GRUP).map(gr=>`<optgroup label="${GRUP[gr]}">${Object.keys(ASISTAN).filter(k=>ASISTAN[k].grup===gr).map(k=>{const x=ASISTAN[k],kil=d.gizli&&!x.yerel;return`<option value="${k}" ${k===v?"selected":""} ${kil?"disabled":""}>${esc(x.ad)} · ${x.mal} · ${x.hiz}${kil?" · kilitli (gizli iş)":""}</option>`;}).join("")}</optgroup>`).join("")}</select>`;}
$("#asistanSec").addEventListener("click",e=>{
  if(e.target.closest("#asSecDug")){V.secAcik=!V.secAcik;asistanCiz();return;}
  if(e.target.closest("#secAjanEkle")){V.secAcik=false;asistanCiz();ajanAc();return;}
  const b=e.target.closest("[data-as]");if(!b||b.disabled)return;V.asistan=b.dataset.as;V.secAcik=false;asistanCiz();
  if(V.hayalet&&V.hayalet.engel&&(ASISTAN[V.asistan]||KURAL).yerel)soyle(V.hayalet.metin,true,V.hayalet.sef);else soyleCiz();});
KOK.addEventListener("pointerdown",e=>{if(V.secAcik&&!e.target.closest(".secici")){V.secAcik=false;asistanCiz();}});
asistanCiz();
function dogrula(o){const d=dug(o.id||o.b);if(!d)return"İş bulunamadı";
  if(kilitli(d))return"Bu alana yetkin yok";
  if(o.tur==="ata"){const u=uye(o.yapan);if(!u)return"Böyle bir üye yok";if(u.izin&&!u.izin.includes(d.asama))return`${u.ad} yalnız ${u.izin.map(i=>ASAMA[i]).join(", ")} aşamasında çalışabilir`;if(d.yapan===o.yapan)return"Zaten "+u.ad+" yapıyor";}
  if(o.tur==="kaldir"&&d.durum==="bitti"&&d.kanit)return"Kaynaklı iş asistanla kaldırılamaz";
  if(o.tur==="tasi"&&(o.asama<0||o.asama>=ASAMA.length||o.asama===d.asama))return"Geçersiz aşama";
  if(o.tur==="bagla"&&(!dug(o.a)||ulasir(o.b,o.a)||S.kenarlar.some(k=>k[0]===o.a&&k[1]===o.b)))return"Bağlantı döngü kurar ya da zaten var";
  if(o.tur==="adlandir"&&(!String(o.baslik||"").trim()||o.baslik===d.baslik))return"Aynı ad";
  return null;}
function sefCevap(d){ // Ask the assistant: a rule-based answer from the work context; an answer that is an action becomes a ghost
  const u=uyarilar(d),ops=[];let ad,ds=[],ks=[],anc=null;
  // the owner is always a person (#301); a card with no helper agent gets one suggested (the person stays the owner)
  if(d.tur==="is"&&d.durum!=="bitti"&&!ns.ajanOf(d)&&enIyiAjan(d)){const a=enIyiAjan(d);ops.push({tur:"ata",id:d.id,yapan:a.id});ad=`Bu işte yardımcı yok. ${a.ad} ajanı bu beceride iyi; yardımcı olarak öneriyorum, sahibi yine sensin`;}
  const ke=oneriler().find(o=>o.tur==="kenar"&&o.b===d.id);
  if(u.some(x=>x.k==="Girdisiz")&&ke){ops.push({tur:"bagla",a:ke.a,b:d.id});ad=(ad?ad+". Ayrıca":"Bu iş neyi beklediğini bilmiyor;")+` '${dug(ke.a).baslik}' sonrasına bağlamayı öneriyorum`;}
  if(!ops.length&&d.durum!=="bitti"&&d.tur!=="kanit"&&!giden(d.id).some(x=>dug(x).tur==="kanit")){ds=[{tip:"kanit",baslik:"Kaynak: "+d.baslik.slice(0,30),yapan:"deniz",maliyet:0,gun:.5,bec:"test",kol:0,sat:0}];ks=[[-1,0]];anc=d.id;ad="Sorun görmüyorum. Bitince ne gördüğümüzü kaynaklayan bir adım ekleyelim";}
  if(!ad)ad="Bu iş yolunda; yapılacak bir değişiklik görmüyorum";
  if(d.not)ad=`Notunu okudum ("${d.not.replace(/\*/g,"").slice(0,48)}…"). `+ad; // the note goes to the assistant as context
  return{ad,ds,ks,ops,anc};}
function soyle(metin,tekrar,sef){
  const m=trk(metin),onay=/onay|sec|bak|kontrol|ben|approve|pick|\bi\b|\bme\b/.test(m),bag=dug(V.baglam);
  const isBul=()=>{let en=null,s=0;S.dugumler.forEach(d=>{const p=trk(d.baslik).split(/[^a-z0-9]+/).filter(w=>w.length>3&&m.includes(w.slice(0,5))).length;if(p>s){s=p;en=d;}});return en||bag;};
  const uyeBul=()=>UYE.find(u=>new RegExp("(^|[^a-z])"+trk(u.ad)).test(m));
  let anc=bag||dug(V.secili)||burada()||S.dugumler[S.dugumler.length-1];
  let ad,ds=[],ks=[],ops=[],sefOz=null;const ASAMA_EN=["research","opportun","plan","work","deliver","lesson"];let asI=ASAMA.findIndex(a=>m.includes(trk(a).slice(0,5)));if(asI<0)asI=ASAMA_EN.findIndex(a=>m.includes(a));
  if(sef&&bag){sefOz=sefCevap(bag);({ad,ds,ks,ops}=sefOz);if(sefOz.anc)anc=dug(sefOz.anc);}
  else if(/kaldir|sil|cikar|remove|delete|drop/.test(m)&&isBul()){const d=isBul();ops=[{tur:"kaldir",id:d.id}];ad=`'${d.baslik}' kaldırılsın (arşive gider)`;}
  else if(/tasi|gecir|move/.test(m)&&asI>=0&&isBul()){const d=isBul();ops=[{tur:"tasi",id:d.id,asama:asI}];ad=`'${d.baslik}' ${ASAMA[asI]} aşamasına taşınsın`;}
  else if(uyeBul()&&/yapsin|ata|versin|alsin|ustlen|does|assign|take/.test(m)&&isBul()){const d=isBul(),u=uyeBul();ops=[{tur:"ata",id:d.id,yapan:u.id}];ad=`'${d.baslik}' işini ${u.ad} yapsın`;}
  else if(/reels|kapak|metin|altyazi|video|cover|caption/.test(m)){ad="Reels kapağı ve metni ajanda"+(onay?", onay sende":"");
    ds=[{tip:"ajan",baslik:"Reels kapağı (3 seçenek)",yapan:"kurgucu",maliyet:.4,gun:.5,bec:"gorsel",kol:0,sat:0},{tip:"ajan",baslik:"Reels metni ve altyazı",yapan:"yazar",maliyet:.2,gun:.5,bec:"yazi",kol:0,sat:1}];ks=[[-1,0],[-1,1]];
    if(onay){ds.push({tip:"karar",baslik:"Onay: kapak + metin",yapan:"deniz",maliyet:0,gun:.5,bec:"karar",kol:1,sat:.5});ks.push([0,2],[1,2]);}}
  else if(/arastir|rakip|trend|tara|research|competitor/.test(m)){ad="Araştırma ajanda"+(onay?", seçim sende":"");
    ds=[{tip:"ajan",baslik:"Rakip ve eğilim taraması",yapan:"arastirmaci",maliyet:.3,gun:1,bec:"arastirma",kol:0,sat:0}];ks=[[-1,0]];
    if(onay){ds.push({tip:"karar",baslik:"Bulgulardan seçim",yapan:"deniz",maliyet:0,gun:.5,bec:"karar",kol:1,sat:0});ks.push([0,1]);}}
  else if(/butce|reklam|para|harca|budget|gate|\bad\b/.test(m)){ad="Onay kapısı";
    ds=[{tip:"butce",baslik:"Reklama başlamadan onay",yapan:"deniz",maliyet:0,gun:0,bec:"karar",kol:0,sat:0},{tip:"insan",baslik:"Reklam ayarı (yayını sen yaparsın)",yapan:"deniz",maliyet:0,gun:.5,bec:"teslim",kol:1,sat:0}];ks=[[-1,0],[0,1]];}
  else if(/takvim|instagram|paylasim|plan|calendar|schedule/.test(m)){ad="Paylaşım planı takvimde";
    ds=[{tip:"Instagram",baslik:"Instagram planı · taslak (yayını sen yaparsın)",maliyet:0,gun:0,kol:0,sat:0},{tip:"Takvim",baslik:"Takvim · paylaşım günleri",maliyet:0,gun:0,kol:0,sat:1},{tip:"insan",baslik:"Haftalık paylaşım takvimi",yapan:"deniz",maliyet:0,gun:.5,bec:"plan",kol:1,sat:.5}];ks=[[-1,2],[0,2],[1,2]];}
  else if(/test|kanit|dogrula|proof|check/.test(m)){ad="Kaynak adımı";ds=[{tip:"kanit",baslik:"Kaynak: telefonda ekran görüntüsü",yapan:"deniz",maliyet:0,gun:.5,bec:"test",kol:0,sat:0}];ks=[[-1,0]];}
  else if(bag){sefOz=sefCevap(bag);({ad,ds,ks,ops}=sefOz);if(sefOz.anc)anc=dug(sefOz.anc);}
  else{ad="Genel görev, ajanda"+(onay?", onay sende":"");ds=[{tip:"ajan",baslik:metin.slice(0,42),yapan:"yazar",maliyet:.2,gun:1,bec:"yazi",kol:0,sat:0}];ks=[[-1,0]];
    if(onay){ds.push({tip:"karar",baslik:"Onay",yapan:"deniz",maliyet:0,gun:.5,bec:"karar",kol:1,sat:0});ks.push([0,1]);}}
  if(!anc)ks=ks.filter(k=>k[0]>=0);
  const as=sefOz&&sefOz.anc?anc.asama:anc?Math.min(ASAMA.length-1,anc.asama+(anc.asama<3?1:0)):3,lane=S.dugumler.filter(d=>d.asama===as);
  const by=lane.length?Math.max(...lane.map(d=>d.oy??UST))+NH+70:UST;
  ds.forEach(d=>{const v=tipVeri(d.tip);Object.assign(d,{tur:v.tur,uyg:v.uyg,durum:v.durum,yapan:d.yapan??null,ox:24+d.kol*LW,oy:by+d.sat*(NH+40)});});
  ops.forEach(o=>{o.neden=dogrula(o);o.ok=!o.neden;});
  const a=ASISTAN[V.asistan]||KURAL,ancId=anc&&ks.some(k=>k[0]<0)?anc.id:null;
  // private-marked work never goes to a non-local assistant: stop when the context, anchor or touched work is private
  const gizli=[V.baglam,ancId,...ops.map(o=>o.id||o.b)].map(dug).find(d=>d&&d.gizli);
  if(!tekrar)V.sohbet.push({kim:"sen",metin});
  if(gizli&&!a.yerel){V.hayalet={engel:true,sef,gizli:gizli.id,ad,metin,ds:[],ks:[],ops:[],as};V.sohbet.push({kim:a.ad,metin:`'${gizli.baslik}' gizli işaretli. Bu istek ${ek(a.ad,'e')} gönderilmedi.`});V.geriSon=null;ciz();return;}
  V.hayalet={ad,metin,anc:ancId,as,ds,ks,ops,asistan:V.asistan,cagri:[ns.TS("kuralliYardimciBuBilgisayard")]};V.geriSon=null;
  V.sohbet.push({kim:"Kurallı yardımcı",metin:ad+(ops.some(o=>!o.ok)?" · bir eylem kurala takıldı":"")+"."});
  const dokunulan=[V.baglam,ancId,V.secili,...ops.map(o=>o.id||o.b)].filter(Boolean);
  dokunulan.forEach(id=>{const d=dug(id);if(d&&d.not)V.notGor[id]="Kurallı yardımcı";});if(bag&&bag.not)V.notGor[bag.id]="Kurallı yardımcı";
  ciz();sigdir();ajanaSor(metin,dokunulan,V.hayalet);}
// the chosen agent gets the real request (server checks privacy again; nothing that costs money is called)
async function ajanaSor(metin,ids,h){const a=ASISTAN[V.asistan],k=V.asistan;
  if(!a||!a.tip){V.sohbet.push({kim:"Ellipix",metin:ns.TS("bagliAjanYokYukaridaki")});soyleCiz();return;}
  const j=await istek("/api/v2/canvas/assistant",{proje:ns.PID(),asistan:{tip:a.tip,id:k,uc:a.uc||"",model:a.model||""},metin,ids,gizli:ids.filter(id=>dug(id)&&dug(id).gizli)});
  if(!j||V.hayalet!==h)return;const ekle=t=>{V.sohbet.push({kim:a.ad,metin:t});h.cagri.push(`POST /api/v2/canvas/assistant → ${a.ad} (${a.tip})`);};
  if(j.engel)ekle(j.mesaj);else if(j.kapali||j.ulasilamadi)ekle(j.mesaj+" Kurallı taslak duruyor.");
  else if(j.bekliyor){ekle(j.mesaj);ids.forEach(id=>{const d=dug(id);if(d&&d.not)V.notGor[id]=a.ad;});}
  else if(j.ops&&j.ops.length){ids.forEach(id=>{const d=dug(id);if(d&&d.not)V.notGor[id]=a.ad;});const yeni=opsHayalet(j.ops,h);V.hayalet=yeni;ekle(`${yeni.ds.length+yeni.ops.length} eylem önerdi; tuvalde kesik çizgiyle duruyor.`);ciz();return;}
  soyleCiz();}
// a model's actions (canvas_propose shape) -> the same ghost the person reviews; every action validated here and on apply
function opsHayalet(L,h){const ds=[],ops=[],as=Math.max(0,Math.min(5,h.as));let sat=0;
  const lane=S.dugumler.filter(d=>d.asama===as),alt=lane.length?Math.max(...lane.map(d=>d.oy??UST))+NH+70:UST; // new cards stand below the column, never on a card

  // an agent's card from a sketch brings its pictures (canvas_propose malzeme: the server already made them links)
  const mal=o=>Array.isArray(o.malzeme)?o.malzeme.filter(u=>/^\/api\/ek\?ad=tv-[\w.-]+$/.test(u)).slice(0,8):[];
  L.slice(0,8).forEach(o=>{if(o.op==="add"&&o.title)ds.push(Object.assign({tip:"is",baslik:String(o.title).slice(0,90),yapan:null,maliyet:0,gun:.5,bec:"",tur:"is",durum:"sirada",ox:24,oy:(h.ds[0]?h.ds[0].oy:alt)+(sat++)*(NH+40)},mal(o).length?{malzeme:mal(o)}:{}));
    else if(o.op==="link")ops.push({tur:"bagla",a:o.from,b:o.to});else if(o.op==="assign")ops.push({tur:"ata",id:o.id,yapan:o.to});
    else if(o.op==="move")ops.push({tur:"tasi",id:o.id,asama:+o.stage});else if(o.op==="remove")ops.push({tur:"kaldir",id:o.id});
    else if(o.op==="rename"&&o.title)ops.push({tur:"adlandir",id:o.id,baslik:String(o.title).slice(0,90)});});
  ops.forEach(o=>{o.neden=dogrula(o);o.ok=!o.neden;});return Object.assign({},h,{ds,ks:[],ops,anc:null,as,asistan:V.asistan});}
// 23 Eki #7: "Asistana sor" the desk's Assistant panel opens with the card named in the box; the person writes, then sends
function sefeSor(id){const P=window.parent,d=dug(id);
  if(P&&P!==window&&typeof P.cekmeceAc==="function"&&d){P.cekmeceAc();const g=P.document.getElementById("ck-metin");
    if(g){g.value=`'${d.baslik}' işi hakkında: `;g.focus();g.setSelectionRange(g.value.length,g.value.length);}return;}
  if(ASISTAN.sef)V.asistan="sef";V.baglam=id;asistanCiz();soyle(`'${dug(id).baslik}' için ne önerirsin?`,false,true);$("#soyleGir").value="";$("#soyleGir").placeholder=ns.TS("buIsHakkindaAsistan");}
// T3: every ghost row can be applied or dropped on its own; "Uygula" below applies the rest at once
const tekDug=(t,i)=>`<span class="tek"><button type="button" data-tek="${t}${i}" title="${ns.TS("hkYalnizBunu")}" aria-label="${ns.TS("hkYalnizBunu")}">✓</button><button type="button" data-at="${t}${i}" title="${ns.TS("hkBundanVazgec")}" aria-label="${ns.TS("hkBundanVazgec")}">✕</button></span>`;
function opSatir(o,i){const e=EYLEM[o.tur],d=dug(o.id||o.b);if(!d)return"";
  const ne=o.tur==="ata"?`${esc(d.baslik)} → ${uye(o.yapan).ad}`:o.tur==="tasi"?`${esc(d.baslik)} → ${ASAMA[o.asama]}`:o.tur==="bagla"?`${esc(dug(o.a).baslik)} → ${esc(d.baslik)}`:o.tur==="adlandir"?`${esc(d.baslik)} → ${esc(o.baslik)}`:esc(d.baslik);
  return`<div class="hay-sat ${o.ok?"":"red"}"><span class="im ${o.ok?e.s:"r"}">${o.ok?e.im:"✕"}</span><span>${ne}</span><span class="tekyer">${o.ok?tekDug("o",i):""}</span><small>${o.ok?e.ad:ns.TS("hkOlmaz")+": "+esc(o.neden)}</small></div>`;}
function soyleCiz(){const el=$("#soyleSonuc"),h=V.hayalet,a=ASISTAN[V.asistan]||KURAL;asistanCiz();$("#ornekKut").open=!h;
  // Apply / Fix / Cancel live in this panel: a proposal made while it is closed (side by side, a drawing dropped on the canvas) opens it once, else it waits unreachable (owner 26 Oct)
  if(h&&!h.panelGoster&&!V.panelAcik&&ns.panelAc){h.panelGoster=true;ns.panelAc(true);}
  const b=dug(V.baglam);$("#baglamYer").innerHTML=b?`<div class="baglam">${ns.TS("baglam")} ${esc(b.baslik)}${b.gizli?" · gizli":""}<button type="button" id="baglamKapat" aria-label="${ns.TS("baglamiKaldir")}">✕</button></div>`:"";
  if(b)$("#baglamKapat").onclick=()=>{V.baglam=null;$("#soyleGir").placeholder=ns.TS("ornReelsKapaginiAjan");soyleCiz();};
  $("#sohbet").innerHTML=V.sohbet.slice(-4).map(s=>`<div class="msj ${s.kim==="sen"?"sen":""}"><span class="etiket">${s.kim==="sen"?"Sen":esc(s.kim)}</span>${esc(s.metin)}</div>`).join("");
  if(!h&&V.secenek){const r=V.secenek;el.innerHTML=provaHtml(r.prova)+`<div class="secenekler-yan" style="display:grid;grid-template-columns:repeat(${r.secenekler.length},minmax(0,1fr));gap:8px;margin-top:10px">${r.secenekler.map((o,i)=>`<div class="secenek-kart" style="border:1px solid var(--cizgi2);border-radius:10px;padding:10px"><b>${esc(o.title)}</b>${o.plus?`<div style="font-size:var(--t-3);margin-top:4px">+ ${esc(o.plus)}</div>`:""}${o.minus?`<div class="soluk" style="font-size:var(--t-3)">− ${esc(o.minus)}</div>`:""}${o.better?`<div style="font-size:var(--t-3);margin-top:4px">↑ ${esc(o.better)}</div>`:""}<button class="kab" data-secenek="${i}" style="margin-top:8px">Bunu seç</button></div>`).join("")}</div><div class="dugler"><button class="gec" id="secVazgec">${ns.TS("vazgec")}</button></div>`;
    el.querySelectorAll("[data-secenek]").forEach(b=>{b.onclick=()=>secenekSec(r,+b.dataset.secenek);});$("#secVazgec").onclick=()=>{V.secenek=null;oneriKapat({oneriId:r.id},"vazgecildi");ciz();};return;}
  if(!h&&V.yonlendir){el.innerHTML=`<div class="bagla-yon" id="baglaYon"><p style="margin:10px 0 0">${ns.TS("hkBaglaNot")}</p><div class="dugler"><button class="kab" id="baglaAc">${ns.TS("hkAsistanBagla")}</button><button class="gec" id="baglaGec">${ns.TS("vazgec")}</button></div></div>`;
    $("#baglaAc").onclick=()=>{V.yonlendir=null;ajanAc();soyleCiz();};$("#baglaGec").onclick=()=>{V.yonlendir=null;soyleCiz();};return;}
  if(!h){el.innerHTML=V.geriSon?`<div class="geri-bar"><span>${esc(V.geriSon)}</span><button class="dug2" id="hayGeri">↶ Geri al</button></div>`:"";
    const g=$("#hayGeri");if(g)g.onclick=()=>{V.geriSon=null;geriAl();};return;}
  if(h.engel){const d=dug(h.gizli);el.innerHTML=`<div class="engel" id="hayEngel"><b>Gizli iş: '${esc(d.baslik)}'.</b> ${esc(a.ad)} ${ns.TS(a===ASISTAN.sef||a.tip==="mcp"?"pcAmaModelBulutta":a.tip==="yerel"?"modeliBuradaDegil":"buluttadir")}; gizli işler yalnız bu bilgisayardaki yerel modele gider. Hiçbir şey gönderilmedi.</div>
    <div class="oneri" style="border:0;padding:8px 0 0"><div class="dugler" style="margin:0"><button class="kab" id="yerelDene">Yerel modelle dene</button><button class="gec" id="hayVazgec">${ns.TS("vazgec")}</button></div></div>`;
    $("#yerelDene").onclick=()=>{V.asistan="yerel";asistanCiz();soyle(h.metin,true,h.sef);};$("#hayVazgec").onclick=()=>{V.hayalet=null;ciz();};return;}
  const okOps=h.ops.filter(o=>o.ok),n=h.ds.length+okOps.length;
  const T=ns.TS,gun=x=>x?(x===.5?T("hkYarimGun"):x.toLocaleString(ns.MASA.dil()==="en"?"en-GB":"tr-TR")+" "+T("hkGun")):T("aninda");
  // plain words only (owner 24 Oct): who does it and how long, never an action code or a tool name
  el.innerHTML=provaHtml(h.prova)+`<p style="margin-top:12px"><b>Önerilen değişiklik · ${n} eylem</b>. Tuvalde kesik çizgiyle duruyor${h.anc?`, <b>${esc(dug(h.anc).baslik)}</b> ${ns.TS("sonrasinaBagli")}`:""}; sen uygulayana kadar hiçbir şey değişmez.</p>`+
    h.ds.map((d,i)=>{const y=uye(d.yapan);return`<div class="hay-sat"><span class="im">+</span><span>${esc(d.baslik)}</span><span class="tekyer">${tekDug("d",i)}</span><small>${T("hkYeniKart")} · ${y?esc(y.ad)+(y.tur==="ajan"?" "+T("hkAjanYapar"):""):T("hkYapanYok")} · ${gun(d.gun)}</small></div>`;}).join("")+
    h.ops.map(opSatir).join("")+
    `<div class="kontrol-sat">${T("hkKontrol").replace("{n}",okOps.length+h.ds.length)}${h.ops.length-okOps.length?" "+T("hkOlmayan").replace("{n}",h.ops.length-okOps.length):""} ${T("hkDenenmedi")}</div>
    <div class="hay-ozet">${T("hkOneren")}: ${esc((ASISTAN[h.asistan]||KURAL).ad)}</div>
    <div class="oneri" style="border:0;padding:8px 0 0"><div class="dugler" style="margin:0"><button class="kab" id="hayKabul" ${n?"":"disabled"}>Uygula (${n} değişiklik)</button><button class="gec" id="hayDuzelt" aria-expanded="${!!h.duz}">${ns.TS("duzelt")}</button><button class="gec" id="hayVazgec">${ns.TS("vazgec")}</button></div></div>`+
    (h.duz?`<form id="hayDuzForm" class="duz-form" style="display:flex;gap:8px;margin-top:8px"><input id="hayDuzGir" placeholder="${ns.TS("hkNeyiDuzelteyim")}" aria-label="${ns.TS("hkNeyiDuzelteyim")}" style="flex:1"><button type="submit" class="dug2">${ns.TS("hkGonder")}</button></form>`:"");
  $("#hayKabul").onclick=hayaletKabul;$("#hayVazgec").onclick=()=>{oneriKapat(V.hayalet,"vazgecildi");V.hayalet=null;ciz();};
  el.querySelectorAll("[data-tek],[data-at]").forEach(b=>{b.onclick=()=>{const k=b.dataset.tek||b.dataset.at;tekOge(k[0],+k.slice(1),!!b.dataset.tek);};});
  $("#hayDuzelt").onclick=()=>{h.duz=!h.duz;soyleCiz();if(h.duz)$("#hayDuzGir").focus();};
  if(h.duz)$("#hayDuzForm").onsubmit=e=>{e.preventDefault();const fb=$("#hayDuzGir").value.trim();if(fb)duzelt(h,fb);};}
/* Fix goes back to whoever proposed, with the person's words: an agent's proposal closes and the note lands in that
   agent's inbox (its next canvas_propose answers it); the assistant's own ghost is asked again with the note. */
async function duzelt(h,fb){V.hayalet=null;V.sohbet.push({kim:"sen",metin:fb});
  if(h.oneriId){const j=await istek("/api/v2/canvas/suggestion-close",{id:h.oneriId,durum:"duzelt",not:fb});if(j&&j.ok)V.sohbet.push({kim:h.ad||"Ajan",metin:ns.TS("duzeltmeAjanaGeriGitti")});ciz();return;}
  if(h.yeniden)return h.yeniden(fb);
  soyle(`${h.metin}. ${fb}`,true);V.sohbet.push({kim:"Ellipix",metin:ns.TS("hkYenidenSoruldu")});}
// shared by "Uygula" (all) and the per-row ✓ (one): the same validation again at apply time
const uc=(h,x,ids)=>typeof x==="string"?x:x<0?h.anc:ids[x];
function uygula(h){const ids=h.ds.map(()=>"n"+(S.sayac++));
  h.ds.forEach((d,i)=>{if(d.kart&&ns.tahtaBagla)ns.tahtaBagla(d.kart,ids[i]);if(d.sekil&&ns.cizimBagla)ns.cizimBagla(d.sekil,ids[i]);S.dugumler.push({yazan:"ajan",secim:d.secim,id:ids[i],asama:d.as??h.as,ox:d.ox,oy:d.oy,tur:d.tur,uyg:d.uyg,baslik:d.baslik,...(d.not?{not:d.not}:{}),...(d.malzeme?{malzeme:d.malzeme}:{}),...(d.olcut?{olcut:d.olcut}:{}),yapan:d.yapan,durum:d.durum,maliyet:d.maliyet,tavan:d.tavan,gun:d.gun,bec:d.bec||""});});
  h.ks.forEach(([i,j])=>baglaDene(uc(h,i,ids),uc(h,j,ids)));
  const ml=h.ds.flatMap(d=>d.malzeme||[]);if(ml.length)istek("/api/v2/canvas/material",{proje:ns.PID(),linkler:ml}); // a copy in the project's own folder too
  let n=ids.length;h.ops.forEach(o=>{if(!o.ok||dogrula(o))return;const d=dug(o.id||o.b);n++; // validate again on apply: the canvas may have changed in between
    if(o.tur==="ata")d.yapan=o.yapan;
    else if(o.tur==="adlandir")d.baslik=o.baslik;
    else if(o.tur==="tasi"){d.asama=o.asama;d.ox=24;d.oy=bosYer(o.asama,24,UST);}
    else if(o.tur==="bagla")baglaDene(o.a,o.b);
    else if(o.tur==="kaldir"){S.arsiv=(S.arsiv||[]).concat(d);S.dugumler=S.dugumler.filter(x=>x!==d);S.kenarlar=S.kenarlar.filter(k=>k[0]!==d.id&&k[1]!==d.id);}});
  return{n,ids};}
function uygulandi(n){V.geriSon=`${n} değişiklik uygulandı`;toast(`${n} ${ns.TS("degisiklikUygulandiGeriAl")}`);}
function hayaletKabul(){const h=V.hayalet;if(!h||h.engel)return;oneriKapat(h,"uygulandi");const n=uygula(h).n+(h.uyg||0);
  V.hayalet=null;V.secili=null;uygulandi(n);ciz();}
// t: "d" a new card, "o" a change to an existing one; ok: apply just it, else drop it. The rest stays a ghost.
function tekOge(t,i,ok){const h=V.hayalet;if(!h||h.engel)return;
  if(t==="o"){const o=h.ops[i];if(!o)return;if(ok)h.uyg=(h.uyg||0)+uygula(Object.assign({},h,{ds:[],ks:[],ops:[o]})).n;h.ops.splice(i,1);}
  else{const d=h.ds[i];if(!d)return;const tek=([a,b])=>a===i&&typeof b==="string"||b===i&&(typeof a==="string"||a<0); // links that only need this card
    let yeni=null;if(ok){const r=uygula(Object.assign({},h,{ds:[d],ks:h.ks.filter(tek).map(([a,b])=>[a===i?0:a,b===i?0:b]),ops:[]}));h.uyg=(h.uyg||0)+r.n;yeni=r.ids[0];}
    const m=x=>x===i?yeni:typeof x==="number"&&x>i?x-1:x; // the applied card is now a real id; later ghosts shift down
    h.ds.splice(i,1);h.ks=h.ks.filter(k=>!tek(k)&&(yeni||(k[0]!==i&&k[1]!==i))).map(([a,b])=>[m(a),m(b)]);}
  if(!h.ds.length&&!h.ops.some(o=>o.ok)){oneriKapat(h,h.uyg?"uygulandi":"vazgecildi");V.hayalet=null;if(h.uyg)uygulandi(h.uyg);}
  else if(ok)toast(ns.TS("oneriUygulandi"));
  ciz();}
/* ---------- notes: work and project notes (Markdown), the assistant reads them as context; a private work's note goes only to a local model ---------- */
V.notGor={};
function notBagla(o,alan,gizli,anahtar){const t=$("#fNot"),g=$("#notGor");if(!t)return;
  const yaz=()=>{g.textContent=V.notGor[anahtar]?(gizli?`✓ ${V.notGor[anahtar]} bu notu gördü · gizli: buluta gitmez`:`✓ ${V.notGor[anahtar]} bu notu gördü · bağlam olarak gider`):(o[alan]?"Not kaydedildi · asistan bir sonraki istekte okur":"");};yaz();
  let zt;t.addEventListener("input",()=>{o[alan]=t.value;g.textContent="kaydediliyor…";clearTimeout(zt);zt=setTimeout(()=>{V.notGor[anahtar]=null;kaydetPlanla();yaz();},500);});
  // redraw a moment later: the click that took the focus away (e.g. "Bunu Asistan'a sor") must land on its button first
  t.addEventListener("change",()=>{if(o.id)setTimeout(()=>{if(document.querySelector(`.dugum[data-id="${o.id}"]`))ciz();},250);});}

/* ---------- Agents and models: add, test, defaults. The key never goes from this page to the server and is never written anywhere ---------- */
const SAGLAYICI={
  anthropic:{ad:"Anthropic",alt:"Claude · API anahtarı",tip:"anahtar",ornek:"Claude Sonnet"},openai:{ad:"OpenAI",alt:"GPT · API anahtarı",tip:"anahtar",ornek:"GPT"},
  google:{ad:"Google",alt:"Gemini · API anahtarı",tip:"anahtar",ornek:"Gemini"},openrouter:{ad:"OpenRouter",alt:"çok model · tek anahtar",tip:"anahtar",ornek:"OpenRouter · Llama"},
  deepseek:{ad:"DeepSeek",alt:"API anahtarı",tip:"anahtar",ornek:"DeepSeek"},ollama:{ad:"Ollama",alt:"yerel · uç adresi",tip:"uc",uc:"http://localhost:11434",ornek:"Ollama · Llama 3.2"},
  lmstudio:{ad:"LM Studio",alt:"yerel · uç adresi",tip:"uc",uc:"http://localhost:1234/v1",ornek:"LM Studio"},
  claudecode:{ad:"Claude Code",alt:"kendi ajanın · MCP",tip:"mcp",ornek:"Claude Code (iş bilgisayarı)"},codexmcp:{ad:"Codex",alt:"kendi ajanın · MCP",tip:"mcp",ornek:"Codex"},cursor:{ad:"Cursor",alt:"kendi ajanın · MCP",tip:"mcp",ornek:"Cursor"}};
const ROL=["Genel","Araştırma","Yazı","Kurgu ve görsel","Kod"];
V.ae=null;V.ekSay=0;V.varsay={arastirma:"sef",yazi:"sef",gorsel:"bulut",gizli:"yerel"};try{Object.assign(V.varsay,JSON.parse(localStorage.getItem("ellipix-varsayilan")||"{}"));}catch(_){}V.varsay.gizli=ASISTAN[V.varsay.gizli]&&ASISTAN[V.varsay.gizli].yerel?V.varsay.gizli:"yerel";
function ajanAc(){V.ae={adim:1};ajanCiz();const d=$("#ajanPen");if(!d.open)d.showModal();}
function ajanCiz(){const ae=V.ae,s=ae.sag&&SAGLAYICI[ae.sag];let h=`<span class="etiket">Ayarlar</span><h2>Ajanlar ve modeller</h2>
  <p style="font-size:var(--t-3);color:var(--yazi2)">${ns.TS("burayaEklediginAjanHer")}</p>
  <h3>${ns.TS("bagliOlanlar")}</h3>${Object.entries(ASISTAN).map(([k,a])=>`<div class="ae-sat"><span><b>${esc(a.ad)}</b> <span class="mono" style="color:var(--gri2);font-size:var(--t-2)">${esc(a.alt)}</span></span><span class="cip ${a.yerel?"an":""}">${GRUP[a.grup]}</span><span class="mono" style="font-size:var(--t-2);color:var(--gri2)">${a.anahtar?ns.TS("anahtarBuCihazinAnahtarligin"):a.grup==="bulut"?ns.TS("buKopyadaKapali"):a.yerel?"anahtar gerekmez":ns.TS("mcpCihazOnayi")}</span></div>`).join("")}
  <h3>Ajan ekle · ${ae.adim}/3</h3>`;
  if(ae.adim===1)h+=`<div class="sag-grid">${Object.entries(SAGLAYICI).map(([k,x])=>`<button type="button" data-sag="${k}" class="${ae.sag===k?"on":""}">${x.ad}<small>${x.alt}</small></button>`).join("")}</div>`;
  if(ae.adim===2){h+=`<p style="font-size:var(--t-3)"><b>${s.ad}</b> · ${s.alt}</p>`;
    if(s.tip==="anahtar")h+=`<div class="alan"><label class="etiket" for="aeAnahtar">${ns.TS("apiAnahtari")}</label><input id="aeAnahtar" type="password" autocomplete="off" spellcheck="false" placeholder="sk-… (bu sayfadan sunucuya gitmez)"></div>`;
    else if(s.tip==="uc")h+=`<div class="alan"><label class="etiket" for="aeAnahtar">${ns.TS("ucAdresiBuBilgisayar")}</label><input id="aeAnahtar" value="${s.uc}" autocomplete="off"></div>`;
    else h+=`<div class="ae-not">Ellipix masaüstü uygulamasında Ayarlar › Kurulum › Bağlantılar › “Ajanını bağla”: ne yazılacağını gösterir, onayınla bağlar; anahtar gerekmez.</div><input id="aeAnahtar" type="hidden" value="mcp">`;
    h+=`<div class="ae-not">Anahtar bu pencereden sunucuya gitmez, sayfada ve tarayıcıda tutulmaz; test bitince kutudan silinir. Kalıcı anahtar yalnız bilgisayarının anahtarlığında (Windows Kimlik Bilgisi Yöneticisi, macOS Anahtar Zinciri) durur; sohbete, kayda ve asistana gitmez.</div>
    <div style="display:flex;gap:8px;margin-top:10px"><button type="button" class="dug2" id="aeTest">${ns.TS("baglantiyiTestEt")}</button><button type="button" class="dug2" id="aeIleri" ${ae.test?"":"disabled"}>İleri</button><button type="button" class="dug2" id="aeGeri">Geri</button></div><div id="aeTestSonuc" class="ae-ok">${ae.test||""}</div>`;}
  if(ae.adim===3)h+=`<div class="iki"><div class="alan"><label class="etiket" for="aeAd">Ad</label><input id="aeAd" value="${esc(s.ornek)}"></div><div class="alan"><label class="etiket" for="aeRol">Rol</label><select id="aeRol">${ROL.map(r=>`<option>${r}</option>`).join("")}</select></div></div>
    <div style="display:flex;gap:8px;margin-top:12px"><button type="button" class="dug2" id="aeKaydet" style="border-color:var(--oneri);color:var(--oneri)">Ekle</button><button type="button" class="dug2" id="aeGeri">Geri</button></div>`;
  const op=f=>Object.entries(ASISTAN).filter(([k,a])=>!f||a.yerel).map(([k,a])=>`<option value="${k}">${esc(a.ad)}</option>`).join("");
  h+=`<h3>${ns.TS("varsayilanlarHangiIseHangi")}</h3><div class="varsay">${[["arastirma",ns.TS("arastirma")],["yazi",ns.TS("yazi")],["gorsel",ns.TS("kurguVeGorsel")],["gizli",ns.TS("gizliIsler")]].map(([k,t])=>`<span>${t}</span><select data-vars="${k}">${op(k==="gizli")}</select>`).join("")}</div>
  <p class="maket-not">${ns.TS("gizliIslerListesindeYalniz")}</p>
  <div style="text-align:right;margin-top:12px"><button type="button" class="dug2" id="aeKapat">Kapat</button></div>`;
  $("#ajanIc").innerHTML=h;$("#ajanIc").querySelectorAll("[data-vars]").forEach(x=>x.value=V.varsay[x.dataset.vars]);}
$("#ajanIc").addEventListener("change",e=>{const v=e.target.closest("[data-vars]");if(v){V.varsay[v.dataset.vars]=v.value;try{localStorage.setItem("ellipix-varsayilan",JSON.stringify(V.varsay));}catch(_){}}});
$("#ajanIc").addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;const ae=V.ae;
  if(b.dataset.sag){ae.sag=b.dataset.sag;ae.adim=2;ae.test=null;}
  else if(b.id==="aeTest"){const i=$("#aeAnahtar");if(!i.value.trim()){$("#aeTestSonuc").textContent=ns.TS("onceAnahtariYaDa");return;}
    $("#aeTestSonuc").textContent="Deneniyor…";const s=SAGLAYICI[ae.sag];
    if(s.tip==="anahtar"){const ok=i.value.trim().length>=16;i.value=""; // the key is never kept: not on the page, not in the browser, not sent
      ae.test=ok?"✓ Anahtar biçimi uygun · bu kopya dışarı bağlanmaz, gerçek deneme kapalı · anahtar kaydedilmedi":"";if(!ok){$("#aeTestSonuc").textContent=ns.TS("buBirApiAnahtarina");return;}ajanCiz();return;}
    istek("/api/v2/canvas/agent-test",{tip:s.tip,uc:i.value.trim()}).then(j=>{if(!j)return;ae.test=(j.ok?"✓ ":"✕ ")+j.mesaj;ae.uc=i.value.trim();if(!j.ok){$("#aeTestSonuc").textContent=ae.test;ae.test=null;return;}ajanCiz();});return;}
  else if(b.id==="aeIleri")ae.adim=3;
  else if(b.id==="aeGeri")ae.adim=Math.max(1,ae.adim-1);
  else if(b.id==="aeKaydet"){const s=SAGLAYICI[ae.sag],yerel=s.tip==="uc",ad=$("#aeAd").value.trim()||s.ornek,rol=$("#aeRol").value;
    istek("/api/v2/canvas/agent",{ad,saglayici:ae.sag,rol,uc:yerel?ae.uc||s.uc:""}).then(j=>{if(!j||!j.ok)return;const k=j.ajan.id;
      ASISTAN[k]={ad,alt:s.ad+" · "+rol,grup:yerel?"yerel":"bagli",tip:yerel?"yerel":s.tip==="mcp"?"mcp":"anahtar",uc:yerel?j.ajan.uc:"",mal:yerel?ns.TS("ucretsiz"):s.tip==="mcp"?ns.TS("seninAboneligin"):ns.TS("seninAnahtarinUcretSaglayici"),giz:yerel?ns.TS("gizliDisariCikmaz"):"model bulutta",hiz:yerel?ns.TS("yavas"):ns.TS("hizli"),yerel,istek:0,anahtar:s.tip==="anahtar"};
      toast(`Eklendi: ${ad} · artık her seçicide`);V.ae={adim:1};asistanCiz();ajanCiz();});return;}
  else if(b.id==="aeKapat"){$("#ajanPen").close();return;}
  ajanCiz();});
$("#ajanDug").onclick=ajanAc;

// an agent connected over MCP answers with canvas_propose: its real proposal arrives here and is shown as a ghost
const goruldu=new Set();
/* #328 rehearsal + options (behind the "prova" flag, BDA T2): an agent's big proposal shows its short version first;
   real alternatives come 2-3 side by side and the person picks one; nothing changes until Apply. */
const BAYRAK={};istek("/api/v2/flags").then(j=>{((j&&j.bayraklar)||[]).forEach(f=>{BAYRAK[f.ad]=!!f.acik;});const b=$("#secenekDug");if(b)b.style.display=BAYRAK.prova?"":"none";}).catch(()=>{});
const provaHtml=p=>p&&(p.summary||(p.steps||[]).length)?`<div class="prova-kutu" style="border:1px dashed var(--cizgi2);border-radius:10px;padding:10px 12px;margin-top:10px"><div class="etiket">${ns.TS("provaIsinKisaHali")}</div>${p.summary?`<p style="margin:6px 0">${esc(p.summary)}</p>`:""}${(p.steps||[]).length?`<ol style="margin:4px 0 0 18px">${p.steps.map(x=>`<li>${esc(x)}</li>`).join("")}</ol>`:""}<div class="mono" style="margin-top:6px">${p.cost_tl!=null?"~"+tl(p.cost_tl):""}${p.time?" · "+esc(p.time):""}</div></div>`:"";
function secenekSec(r,i){const o=(r.secenekler||[])[i];if(!o)return;V.secenek=null;
  const b=burada()||S.dugumler[0],tmp={ad:"",metin:r.reason||ns.TS("ajanOnerisi"),anc:null,as:b?b.asama:3,ds:[],ks:[],ops:[],asistan:V.asistan,cagri:[]};
  const h=opsHayalet(wsOps(o.ops),tmp);h.oneriId=r.id;h.prova=r.prova;h.ad=`${r.kimden||"Ajan"} · ${o.title}`;h.cagri=[`canvas_propose · ${r.kimden||"ajan"} · ${r.id} · seçenek ${i+1}`,"Uygulamak senin elinde (canvas_apply yalnız kişi)"];
  V.hayalet=h;V.sohbet.push({kim:"sen",metin:`Seçtim: ${o.title}`});ciz();sigdir();}
function asamaNo(s){if(s==null||s==="")return null;if(!isNaN(+s))return Math.max(0,Math.min(ASAMA.length-1,+s));const t=trk(String(s));const i=ASAMA.findIndex(a=>trk(a).startsWith(t.slice(0,4)));return i<0?null:i;}
function wsOps(ops){return(ops||[]).map(o=>{const d=dug(o.id);
  if(o.op==="assign"){const to=o.to==="sahip"?V.bakan:o.to==="ajan"?(d&&enIyiAjan(d)||{}).id:o.to;return{op:"assign",id:o.id,to};}
  if(o.op==="move")return{op:"move",id:o.id,stage:asamaNo(o.stage)};return o;});}
async function oneriYokla(){const pid=ns.PID();if(!ns.ODA.acik||!pid||V.hayalet||V.secenek)return;
  const j=await istek("/api/v2/canvas/suggestions?proje="+encodeURIComponent(pid));const r=((j&&j.oneriler)||[]).find(x=>!goruldu.has(x.id));if(!r||V.hayalet)return;goruldu.add(r.id);
  if(BAYRAK.prova&&(r.secenekler||[]).length>1){V.secenek=r;V.sohbet.push({kim:r.kimden||"Ajan",metin:(r.reason?r.reason+" · ":"")+ns.TS("hkYolOnerdi").replace("{n}",r.secenekler.length)});ciz();return;}
  const b=burada()||S.dugumler[0],tmp={ad:"",metin:r.reason||ns.TS("ajanOnerisi"),anc:null,as:b?b.asama:3,ds:[],ks:[],ops:[],asistan:V.asistan,cagri:[]};
  const h=opsHayalet(wsOps(r.ops),tmp);h.oneriId=r.id;if(BAYRAK.prova)h.prova=r.prova;h.ad=`${r.kimden||"Ajan"} önerdi`;h.cagri=[`canvas_propose · ${r.kimden||"ajan"} · ${r.id}`,"Uygulamak senin elinde (canvas_apply yalnız kişi)"];
  V.hayalet=h;V.sohbet.push({kim:r.kimden||"Ajan",metin:(r.reason?r.reason+" · ":"")+ns.TS("hkEylemOnerdi").replace("{n}",h.ds.length+h.ops.length)});ciz();sigdir();}
setInterval(oneriYokla,8000);
const oneriKapat=(h,durum)=>{if(h&&h.oneriId)istek("/api/v2/canvas/suggestion-close",{id:h.oneriId,durum});};

/* #336-1 "Polish with the assistant" and #328 "Show options": they come only when the person calls them (#329), from the card
   menu or the two quiet buttons under the box. The brain is the person's own connected assistant (their agent over MCP
   or a model on this computer); with none connected the panel says how to connect one, nothing is invented. */
function beyin(){const ok=k=>ASISTAN[k]&&(ASISTAN[k].tip==="mcp"||ASISTAN[k].tip==="yerel");return ok(V.asistan)?V.asistan:Object.keys(ASISTAN).find(ok)||null;}
async function cagir(kip,id,fb){const d=dug(id),k=beyin();if(ns.panelAc)ns.panelAc(true);
  if(V.hayalet)oneriKapat(V.hayalet,"vazgecildi");V.hayalet=null;V.secenek=null;V.geriSon=null;
  if(!k){V.yonlendir=kip;ciz();return;}V.yonlendir=null;V.asistan=k;const a=ASISTAN[k];
  const ids=d?[d.id]:S.dugumler.map(x=>x.id);
  const metin=(kip==="parlat"?(d?ns.TS("hkIsiParlat"):ns.TS("hkPlaniParlat")):(d?ns.TS("hkIsSecenek"):ns.TS("hkPlanSecenek"))).replace("{ad}",d?d.baslik.slice(0,40):"")+(fb?". "+fb:"");
  V.sohbet.push({kim:"sen",metin});ciz();
  const j=await istek("/api/v2/canvas/assistant",{proje:ns.PID(),asistan:{tip:a.tip,id:k,uc:a.uc||"",model:a.model||""},metin,ids,kip,gizli:ids.filter(i=>dug(i)&&dug(i).gizli)});
  if(!j)return;const ekle=t=>V.sohbet.push({kim:a.ad,metin:t});
  if(j.secenekler){V.secenek={id:null,kimden:a.ad,reason:metin,secenekler:j.secenekler};ekle(ns.TS("hkYolOnerdi").replace("{n}",j.secenekler.length));}
  else if(j.ops&&j.ops.length){const b=d||burada()||S.dugumler[0];
    const h=opsHayalet(wsOps(j.ops),{ad:a.ad,metin,anc:null,as:b?b.asama:3,ds:[],ks:[],ops:[],cagri:[`POST /api/v2/canvas/assistant · ${kip} → ${a.ad} (${a.tip})`]});
    h.yeniden=f=>cagir(kip,id,f);V.hayalet=h;ekle(ns.TS("hkEylemOnerdi").replace("{n}",h.ds.length+h.ops.length));ciz();sigdir();return;}
  else ekle(j.mesaj||ns.TS("hkOnermedi"));
  ciz();}
// the two quiet buttons under the box: polish always, options only with the "prova" flag (Settings › Experimental)
$("#soyleForm").insertAdjacentHTML("afterend",`<div class="cagir-sat" style="display:flex;gap:8px;flex-wrap:wrap;margin-top:8px"><button type="button" class="dug2" id="parlatDug">${ns.TS("hkAsistanlaParlat")}</button><button type="button" class="dug2" id="secenekDug" style="display:none">${ns.TS("hkSecenekGoster")}</button></div>`);
$("#parlatDug").onclick=()=>cagir("parlat",V.baglam||V.secili);$("#secenekDug").onclick=()=>cagir("secenek",V.baglam||V.secili);
function asistanSifirla(){V.sohbet=[];V.baglam=null;V.notGor={};V.secAcik=false;ornekCiz();$("#soyleGir").value="";}

return {hayaletKabul,tekOge,cagir,bayrak:ad=>!!BAYRAK[ad],asistanSecili:()=>ASISTAN[V.asistan]||null,oneriYokla,ajanlarAl,ASISTAN,asistanCiz,modelSelect,sefeSor,soyleCiz,notBagla,ajanAc,asistanSifirla,soyle,dogrula};
});
