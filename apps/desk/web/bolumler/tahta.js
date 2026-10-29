/* Ellipix · Canvas › Board: infinite board (paste, drop, evidence strings, groups, time line, rule-based detective, board -> work) (WS-3). */
window.TUVAL_MODUL = window.TUVAL_MODUL || [];
TUVAL_MODUL.push(ns => {
"use strict";
const {S,V,NH,LW,UST,KOK,ODA,$,esc,trk,toast,tekerlek,atalet,izEkle,tipVeri,gorunumSec,parcaKaydet} = ns;
/* ---------- Endless board: paste (Ctrl+V), drop (file), source thread, cluster, time strip, assistant detective, work from the board ---------- */
/* The board is saved to the project (cards, threads, clusters); a pasted image is written to the data folder as a file and never goes to the cloud.
   The assistant reads only the cards with an eye (allowed); a locked card stays on this device only. */
const PNK={not:"Not",metin:"Alıntı",gorsel:"Görsel",link:"Bağlantı",video:"Video",x:"X gönderisi",pdf:"PDF",kisi:"Kişi"};
const PNETK=["şüpheli","kaynak","çelişiyor","destekliyor","aynı kişi","zaman"];
const PNRENK=["#C8102E","#0B7366","#533AFD","#B7791F","#50617A"];
const PNYER=["mutfak","salon","bahce","oda","ofis","okul","park","depo","bahçe"];
const PB={kartlar:[],ipler:[],cer:[],v:{tx:40,ty:30,s:.8},sec:new Set(),zaman:false,ses:false,hay:null,arsiv:[],say:1,cevap:null,ad:"",dedAcik:false,fare:null,yay:new Map()};
const pnAz=matchMedia("(prefers-reduced-motion: reduce)").matches;
const pk=id=>PB.kartlar.find(k=>k.id===id);
const pnYeniId=()=>"k"+(PB.say++);
const pnDak=t=>{const m=/(\d{1,2})[:.](\d{2})/.exec(t||"");return m?+m[1]*60+ +m[2]:null;};
const pnHash=s=>{let h=0;for(const c of s)h=(h*31+c.charCodeAt(0))|0;return Math.abs(h);};
const svgUri=s=>"data:image/svg+xml;charset=utf-8,"+encodeURIComponent(s);

// --- sample boards (fiction; no real person or case) ---
const KAVANOZ=svgUri(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 160"><rect width="220" height="160" fill="#F6E7C8"/><rect x="0" y="118" width="220" height="42" fill="#C9A26B"/><rect x="72" y="28" width="76" height="98" rx="14" fill="#DDEFF5" stroke="#7FA8B8" stroke-width="3"/><rect x="66" y="18" width="88" height="16" rx="4" fill="#A0522D"/><circle cx="96" cy="112" r="4" fill="#8B5A2B"/><circle cx="118" cy="116" r="3" fill="#8B5A2B"/><text x="110" y="78" font-family="sans-serif" font-size="13" font-weight="700" fill="#7FA8B8" text-anchor="middle">BOŞ</text></svg>`);
const KIRINTI=svgUri(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 150"><rect width="220" height="150" fill="#E9E1D2"/><rect x="0" y="0" width="110" height="150" fill="#D8CBB5"/><rect x="110" y="0" width="110" height="150" fill="#9CC28A"/><text x="12" y="18" font-family="sans-serif" font-size="11" font-weight="700" fill="#6b5a40">MUTFAK</text><text x="150" y="18" font-family="sans-serif" font-size="11" font-weight="700" fill="#3f6b2e">BAHÇE</text>${[20,42,66,88,108,128,150,172,196].map((x,i)=>`<circle cx="${x}" cy="${110-i*7+(i%2)*6}" r="${3+(i%3)}" fill="#8B5A2B"/>`).join("")}<path d="M150 50 l8 6 l8 -6 l-2 10 l-6 4 l-6 -4z" fill="#6b4a2a" opacity=".7"/></svg>`);
const ILHAM=(c1,c2,y)=>svgUri(`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 220 140"><defs><linearGradient id="g" x1="0" x2="1" y1="0" y2="1"><stop offset="0" stop-color="${c1}"/><stop offset="1" stop-color="${c2}"/></linearGradient></defs><rect width="220" height="140" fill="url(#g)"/><text x="16" y="124" font-family="sans-serif" font-size="15" font-weight="800" fill="#fff">${y}</text></svg>`);
const PNORNEK={
  kurabiye:{ad:"Kayıp kurabiye vakası",cevap:"t1",cer:[{ad:"Şüpheliler",renk:0,x:-20,y:-40,w:820,h:220},{ad:"Kaynaklar",renk:2,x:-20,y:250,w:1240,h:560}],
    kartlar:[
      {id:"t1",tur:"kisi",baslik:"Tarçın",metin:"Kuzen, 9 yaşında. Kurabiyeye bayılır.",renk:"#B7791F",x:0,y:0},
      {id:"t2",tur:"kisi",baslik:"Pofuduk",metin:"Köpek. Bahçede yaşar, burnu çok iyi.",renk:"#0B7366",x:200,y:0},
      {id:"t3",tur:"kisi",baslik:"Mırnav",metin:"Kedi. Kurabiye değil, ton balığı sever.",renk:"#50617A",x:400,y:0},
      {id:"t4",tur:"kisi",baslik:"Vınvın",metin:"Robot süpürge. Her şeyi kaydeder.",renk:"#533AFD",x:600,y:0},
      {id:"e1",tur:"gorsel",baslik:"Kavanoz boş bulundu",metin:"Mutfak · büyükanne fark etti",src:KAVANOZ,tarih:"23:00",x:0,y:290,izin:true},
      {id:"e2",tur:"not",baslik:"Tarçın'ın ifadesi",metin:"\"22:10'da Salon'da çizgi film izliyordum, hiç kalkmadım.\"",tarih:"22:10",x:260,y:290},
      {id:"e3",tur:"metin",baslik:"Vınvın günlüğü",metin:"22:15 · Mutfak: Tarçın'ın tavşanlı terliğine çarptım. Engel atlandı.",tarih:"22:15",x:500,y:290},
      {id:"e4",tur:"gorsel",baslik:"Kırıntı izi",metin:"Mutfak'tan Bahçe'ye doğru",src:KIRINTI,x:760,y:290},
      {id:"e5",tur:"not",baslik:"Komşu kamerası",metin:"Pofuduk 21:00'den beri Bahçe'de kulübesinde uyuyor. Kımıldamadı.",tarih:"21:00",x:1000,y:290},
      {id:"e6",tur:"link",baslik:"Mahalle forumu: kavanoz boş! #kurabiye",metin:"İlk haber: büyükannenin kavanozu boşalmış.",url:"https://mahalle-forumu.example/konu/kavanoz-bos",tarih:"23:05",x:0,y:560},
      {id:"e7",tur:"x",baslik:"@mahalle_haber",metin:"SON DAKİKA: Büyükannenin kurabiyeleri kayıp #kurabiye",url:"https://x.com/mahalle_haber/status/1",tarih:"23:20",x:260,y:560},
      {id:"e8",tur:"video",baslik:"Kurabiye dedektifi canlı #kurabiye",metin:"Tarçın'ın ağabeyinin yayını",url:"https://www.youtube.com/watch?v=kurabiye",tarih:"23:40",x:500,y:560},
      {id:"e9",tur:"pdf",baslik:"Veteriner raporu.pdf",metin:"Kediler kurabiye sevmez · 2 sayfa",tarih:"",x:760,y:560,boyut:"84 KB"}],
    ipler:[["e2","t1","şüpheli"],["e4","e5","zaman"],["e6","e1","kaynak"]]},
  ilham:{ad:"İlham tahtası · içerik üreticisi",cer:[{ad:"Renk",renk:2,x:-20,y:-40,w:520,h:260},{ad:"Kanca fikirleri",renk:0,x:540,y:-40,w:520,h:260}],
    kartlar:[{tur:"gorsel",baslik:"Gün batımı paleti",src:ILHAM("#FF7A59","#7B2FF7","gün batımı"),x:0,y:0,izin:true},{tur:"gorsel",baslik:"Neon gece",src:ILHAM("#0F2027","#2CFFDA","neon"),x:240,y:0,izin:true},
      {tur:"not",baslik:"Kanca 1",metin:"İlk 1 sn: elde boş kavanoz, ses yok.",x:560,y:0},{tur:"video",baslik:"Uzman kurgu örneği",url:"https://www.youtube.com/watch?v=ornek",x:800,y:0},{tur:"link",baslik:"Renk teorisi notu",url:"https://ornek-blog.example/renk",x:560,y:150}],ipler:[]},
  kaynak:{ad:"Kaynak haritası · araştırmacı",cer:[{ad:"Birincil",renk:1,x:-20,y:-40,w:520,h:240}],
    kartlar:[{id:"r1",tur:"pdf",baslik:"Saha anketi.pdf",metin:"n=120 · Mart",boyut:"1,2 MB",x:0,y:0},{id:"r2",tur:"link",baslik:"Rapor özeti #anket",url:"https://ornek-dergi.example/anket",tarih:"09:00",x:240,y:0},
      {id:"r3",tur:"x",baslik:"@arastirmaci",metin:"Anket sonucu şaşırtıcı #anket",url:"https://x.com/arastirmaci/status/2",tarih:"11:30",x:0,y:260},{id:"r4",tur:"not",baslik:"Soru",metin:"Örneklem kim? Kaynağa git.",x:240,y:260}],ipler:[["r2","r1","kaynak"]]},
  firtina:{ad:"Beyin fırtınası · ekip",cer:[{ad:"Oylanacak",renk:3,x:-20,y:-40,w:760,h:220}],
    kartlar:[{tur:"not",baslik:"Fikir: canlı yayın",metin:"Deniz",x:0,y:0},{tur:"not",baslik:"Fikir: 3 soruluk anket",metin:"Ece",x:240,y:0},{tur:"not",baslik:"Fikir: kamera arkası",metin:"Deniz",x:480,y:0},{tur:"metin",baslik:"Kural",metin:"Önce çok fikir, sonra oy. Eleştiri yok.",x:0,y:240}],ipler:[]}};

function pnYukle(ad){const o=PNORNEK[ad];if(PB.kartlar.length)PB.arsiv.push(...PB.kartlar);PB.kartlar=[];PB.ipler=[];PB.cer=[];PB.sec.clear();PB.hay=null;PB.zaman=false;PB.cevap=o.cevap||null;PB.ad=o.ad;const zb=$("#pnZamanDug");if(zb)zb.classList.remove("on");
  o.kartlar.forEach(k=>pnEkle(Object.assign({},k),true));
  o.ipler.forEach(([a,b,e])=>PB.ipler.push({id:"i"+(PB.say++),a,b,etk:e}));
  PB.cer=o.cer.map(c=>Object.assign({id:"c"+(PB.say++)},c));pnCiz();pnSigdir();}
function pnEkle(k,sessiz){k.id=k.id||pnYeniId();k.w=k.w||(k.tur==="not"?200:k.tur==="kisi"?180:220);
  if(k.izin===undefined)k.izin=!(k.tur==="gorsel"||k.tur==="pdf"); // images and files do not go to the assistant by default
  k.r=((pnHash(k.id)%5)-2)*.6;k.dx=k.x;k.dy=k.y;PB.kartlar.push(k);if(!sessiz){pnCiz();pnSes("tik");}return k;}

// --- drawing ---
const pnPin=k=>[k.dx+k.w/2,k.dy+1];
function pnYol(A,B,o){const L=Math.hypot(B[0]-A[0],B[1]-A[1]),sag=Math.min(90,L*.16)+o,cx=(A[0]+B[0])/2,cy=(A[1]+B[1])/2+sag;return{d:`M${A[0]},${A[1]} Q${cx},${cy} ${B[0]},${B[1]}`,m:[(A[0]+2*cx+B[0])/4,(A[1]+2*cy+B[1])/4]};}
function pnKartHtml(k){const tar=k.tarih?`<span class="tar">${esc(k.tarih)}</span>`:"",goz=`<button class="pn-goz" data-goz="${k.id}" title="${k.izin?ns.TS("asistanBuKartiOkur"):ns.TS("yalnizBuCihazdaAsistan")}" aria-label="Asistan izni">${k.izin?"👁":"🔒"}</button>`;
  let ic="";const host=k.url?(()=>{try{return new URL(k.url).hostname.replace(/^www\./,"");}catch(_){return k.url;}})():"";
  if(k.tur==="gorsel")ic=`<img src="${k.src}" alt="${esc(k.baslik)}" loading="lazy"><div class="pn-ic" style="padding:6px 3px 4px"><b>${esc(k.baslik)}</b>${k.metin?`<p>${esc(k.metin)}</p>`:""}</div>`;
  else if(k.tur==="link"||k.tur==="video"||k.tur==="x"){const c=PNRENK[pnHash(host)%PNRENK.length];
    ic=`<div class="pn-onizle" style="background:${k.tur==="x"?"#14171A":k.tur==="video"?"linear-gradient(135deg,#1a1a1a,#5b0f14)":`linear-gradient(135deg,${c},#1A1F36)`}">${k.tur==="video"?`<span class="oyna">▶</span>`:""}${esc(k.tur==="x"?"𝕏 · "+host:host)}</div><div class="pn-ic"><div class="tur">${PNK[k.tur]} · bağlantı${tar}</div><b>${esc(k.baslik)}</b>${k.metin?`<p>${esc(k.metin)}</p>`:""}</div>`;}
  else if(k.tur==="pdf")ic=`<div class="pn-ic"><div class="tur">PDF · yerelde${tar}</div><span class="pn-pdf">PDF</span><b>${esc(k.baslik)}</b><p>${esc(k.metin||"")}${k.boyut?" · "+esc(k.boyut):""}</p></div>`;
  else if(k.tur==="kisi")ic=`<div class="pn-ic"><div class="tur">${ns.TS("kisi")}${tar}</div><span class="av" style="background:${k.renk||"#50617A"}">${esc(k.baslik[0])}</span><b>${esc(k.baslik)}</b><p>${esc(k.metin||"")}</p></div>`;
  else ic=`<div class="pn-ic"><div class="tur">${PNK[k.tur]||"Not"}${tar}</div><b>${esc(k.baslik)}</b><p data-duz="${k.id}">${esc(k.metin||"")}</p></div>`;
  const ise=k.is&&ns.dug(k.is),roz=(k.ilk?`<span class="pn-rozet gercek">${ns.TS("ilkKaynak")}</span>`:"")+(ise?`<button class="pn-is" data-tuvalis="${esc(k.is)}" title="Tuvaldeki işe git">→ Tuvalde: ${esc(ise.baslik.slice(0,28))}</button>`:"");
  return`<div class="pn-kart ${k.tur}${PB.sec.has(k.id)?" sec":""}" data-k="${k.id}" style="width:${k.w}px;transform:translate(${k.dx}px,${k.dy}px) rotate(${k.r}deg)"><span class="pn-pin" data-pin="${k.id}" title="İğneden sürükle: başka karta kırmızı ip"></span>${roz}${ic}${goz}</div>`;}
function pnCiz(){const d=$("#pnDunya");if(!d)return;const H=PB.hay;let h="";
  PB.cer.forEach(c=>{const r=PNRENK[c.renk%PNRENK.length];h+=`<div class="pn-cer" data-c="${c.id}" style="transform:translate(${c.x}px,${c.y}px);width:${c.w}px;height:${c.h}px;border-color:${r};background:${r}0d"><div class="bas" data-cbas="${c.id}" style="background:${r}"><button class="renk" data-crenk="${c.id}" style="background:${r}" title="Rengi değiştir" aria-label="Çerçeve rengi"></button><span spellcheck="false" data-cad="${c.id}" title="Çift tıkla: adını değiştir">${esc(c.ad)}</span></div></div>`;});
  if(PB.zaman){const zs=pnZamanSira();if(zs.length){const x0=zs[0].tx,x1=zs[zs.length-1].tx+220,y=zs[0].ty+250;h+=`<div class="pn-zaman-eks" style="left:${x0}px;top:${y}px;width:${x1-x0}px"></div>`+zs.map(z=>`<span class="pn-tik" style="left:${z.tx+110}px;top:${y+12}px">${esc(z.k.tarih)}</span>`).join("");}}
  h+=`<svg id="pnIp"></svg>`;
  PB.kartlar.forEach(k=>{h+=pnKartHtml(k);});
  if(H)H.kartlar.forEach(k=>{h+=`<div class="pn-kart not hayk" data-hk="${k.id}" style="transform:translate(${k.x}px,${k.y}px)"><div class="pn-ic"><div class="tur">${ns.TS("dedektifOnerisiHayalet")}</div><b>${esc(k.baslik)}</b><p>${esc(k.metin)}</p></div></div>`;});
  d.classList.toggle("cok",PB.kartlar.length>200); // many cards: the browser skips drawing the ones off screen
  d.innerHTML=h;
  if(PB.zaman){const zs=new Set(pnZamanSira().map(z=>z.k.id));PB.kartlar.forEach(k=>{if(!zs.has(k.id))d.querySelector(`[data-k="${k.id}"]`).classList.add("soluk");});}
  if(H)H.rozet.forEach(id=>{const el=d.querySelector(`[data-k="${id}"]`);if(el&&!pk(id).ilk)el.insertAdjacentHTML("beforeend",`<span class="pn-rozet">${ns.TS("ilkKaynak2")}</span>`);});
  pnIpCiz();pnDunyaUygula();pnSecBar();pnDedCiz();pnKaydetPlanla();}
function pnIpCiz(){const svg=$("#pnIp");if(!svg)return;let p="";const d=$("#pnDunya");d.querySelectorAll(".pn-etk").forEach(e=>e.remove());let et="";
  const hepsi=PB.ipler.map(i=>({i,hay:false})).concat(PB.hay?PB.hay.ipler.map(i=>({i,hay:true})):[]);
  hepsi.forEach(({i,hay})=>{const A=pk(i.a),B=pk(i.b)||(PB.hay&&PB.hay.kartlar.find(k=>k.id===i.b));if(!A||!B)return;const pb=B.dx!==undefined?pnPin(B):[B.x+100,B.y+1];
    const y=PB.yay.get(i.id),r=pnYol(pnPin(A),pb,y?y.o:0);p+=`<path data-i="${i.id}" class="${hay?"hay":""}" d="${r.d}"/>`;
    if(i.etk||hay)et+=`<button class="pn-etk${hay?" hay":""}${i.etk==="çelişiyor"&&!hay?" cel":""}" data-etk="${i.id}" style="left:${r.m[0]}px;top:${r.m[1]}px">${esc(i.etk||"?")}</button>`;});
  if(PB.gec)p+=`<path class="gec" d="${pnYol(PB.gec.a,PB.gec.b,0).d}"/>`;
  svg.innerHTML=p;d.insertAdjacentHTML("beforeend",et);}
// while dragging only the related cards and threads update (smooth with 200 cards)
function pnHizli(ids){const d=$("#pnDunya");ids.forEach(id=>{const k=pk(id),el=d.querySelector(`[data-k="${id}"]`);if(el)el.style.transform=`translate(${k.dx}px,${k.dy}px) rotate(${k.r}deg)`;});
  const set=new Set(ids);PB.ipler.forEach(i=>{if(!set.has(i.a)&&!set.has(i.b))return;const el=d.querySelector(`#pnIp path[data-i="${i.id}"]`),y=PB.yay.get(i.id),r=pnYol(pnPin(pk(i.a)),pnPin(pk(i.b)),y?y.o:0);
    if(el)el.setAttribute("d",r.d);const e=d.querySelector(`[data-etk="${i.id}"]`);if(e){e.style.left=r.m[0]+"px";e.style.top=r.m[1]+"px";}});}
function pnDunyaUygula(){const d=$("#pnDunya");if(d)d.style.transform=`translate(${PB.v.tx}px,${PB.v.ty}px) scale(${PB.v.s})`;}
function pnSigdir(){const a=$("#pnAlan");if(!a||!PB.kartlar.length)return;const r=a.getBoundingClientRect();if(!r.width)return;
  const xs=PB.kartlar.map(k=>k.dx).concat(PB.cer.map(c=>c.x)),ys=PB.kartlar.map(k=>k.dy).concat(PB.cer.map(c=>c.y-30)),xe=PB.kartlar.map(k=>k.dx+k.w).concat(PB.cer.map(c=>c.x+c.w)),ye=PB.kartlar.map(k=>k.dy+240).concat(PB.cer.map(c=>c.y+c.h));
  const x0=Math.min(...xs),y0=Math.min(...ys),w=Math.max(...xe)-x0,h=Math.max(...ye)-y0,sagBos=PB.dedAcik&&r.width>900?320:0;
  PB.v.s=Math.max(.2,Math.min(1.1,(r.width-sagBos-60)/w,(r.height-90)/h));PB.v.tx=30-x0*PB.v.s;PB.v.ty=40-y0*PB.v.s;pnDunyaUygula();}
const pnDunyaNokta=(cx,cy)=>{const r=$("#pnAlan").getBoundingClientRect();return[(cx-r.left-PB.v.tx)/PB.v.s,(cy-r.top-PB.v.ty)/PB.v.s];};

// --- thread spring: a damped spring, runs only while something moves ---
let pnYayRaf=0;
function pnDurt(id,g){if(pnAz)return;const y=PB.yay.get(id)||{o:0,v:0};y.v+=g;PB.yay.set(id,y);if(!pnYayRaf)pnYayRaf=requestAnimationFrame(pnYayAdim);}
let pnYaySon=0;
function pnYayAdim(t){const dt=Math.min(.033,pnYaySon?(t-pnYaySon)/1000:.016);pnYaySon=t;const d=$("#pnDunya");let canli=false;
  PB.yay.forEach((y,id)=>{y.v+=(-190*y.o-8*y.v)*dt;y.o+=y.v*dt;if(Math.abs(y.o)<.25&&Math.abs(y.v)<.25){PB.yay.delete(id);y.o=0;}else canli=true;
    const i=PB.ipler.find(x=>x.id===id);if(!i||!pk(i.a)||!pk(i.b))return;const r=pnYol(pnPin(pk(i.a)),pnPin(pk(i.b)),y.o),el=d&&d.querySelector(`#pnIp path[data-i="${id}"]`);if(el)el.setAttribute("d",r.d);
    const e=d&&d.querySelector(`[data-etk="${id}"]`);if(e){e.style.left=r.m[0]+"px";e.style.top=r.m[1]+"px";}});
  pnYayRaf=canli?requestAnimationFrame(pnYayAdim):0;if(!canli)pnYaySon=0;}

// --- sound: optional, off by default, very quiet ---
let pnAC=null;
function pnSes(tip){if(!PB.ses)return;try{pnAC=pnAC||new AudioContext();const t=pnAC.currentTime,o=pnAC.createOscillator(),g=pnAC.createGain();o.connect(g);g.connect(pnAC.destination);
  const f={tik:[520,560,.05],ip:[330,180,.18],kabul:[660,880,.12],cozuldu:[523,1046,.5],hata:[220,180,.2]}[tip]||[440,440,.05];o.type=tip==="ip"?"triangle":"sine";
  o.frequency.setValueAtTime(f[0],t);o.frequency.exponentialRampToValueAtTime(f[1],t+f[2]);g.gain.setValueAtTime(.0001,t);g.gain.exponentialRampToValueAtTime(.06,t+.01);g.gain.exponentialRampToValueAtTime(.0001,t+f[2]+.05);o.start(t);o.stop(t+f[2]+.08);}catch(_){}}

// --- paste and drop ---
function pnKonum(){const a=$("#pnAlan").getBoundingClientRect(),p=PB.fare||pnDunyaNokta(a.left+a.width/2-110,a.top+a.height/2-80);const n=PB.kartlar.length%6;return[p[0]+n*18,p[1]+n*18];}
function pnMetin(t,xy){t=t.trim();if(!t)return null;const [x,y]=xy||pnKonum();
  if(/^https?:\/\/\S+$/i.test(t)){let u;try{u=new URL(t);}catch(_){return pnEkle({tur:"metin",baslik:"Alıntı",metin:t,x,y});}
    const h=u.hostname.replace(/^www\./,""),son=decodeURIComponent(u.pathname.split("/").filter(Boolean).pop()||"").replace(/[-_]+/g," ").replace(/\.\w+$/,"");
    if(/(^|\.)youtube\.com$|^youtu\.be$|vimeo\.com$/.test(h))return pnEkle({tur:"video",baslik:h.includes("vimeo")?"Vimeo videosu":"YouTube videosu",url:t,x,y});
    if(/^(x|twitter)\.com$/.test(h))return pnEkle({tur:"x",baslik:"@"+(u.pathname.split("/")[1]||"gonderi"),metin:ns.TS("xGonderisiCevrimdisiOnizleme"),url:t,x,y});
    if(/\.pdf$/i.test(u.pathname))return pnEkle({tur:"pdf",baslik:son+".pdf",metin:ns.TS("baglantiIndirilmedi"),url:t,x,y});
    return pnEkle({tur:"link",baslik:son?son[0].toLocaleUpperCase("tr")+son.slice(1):h,metin:h,url:t,x,y});}
  const ilk=t.split("\n")[0];return pnEkle({tur:t.length>90?"metin":"not",baslik:ilk.slice(0,60),metin:t.length>60||t.includes("\n")?t:"",x,y});}
function pnDosya(f,xy){const [x,y]=xy||pnKonum();
  if(f.type.startsWith("image/")){const fr=new FileReader();fr.onload=()=>pnGorselKucult(fr.result,src=>pnEkle({tur:"gorsel",baslik:f.name&&f.name!=="image.png"?f.name:ns.TS("yapistirilanGorsel"),metin:ns.TS("yereldeAsistanGormez"),src,x,y}));fr.readAsDataURL(f);return;}
  if(f.type==="application/pdf"||/\.pdf$/i.test(f.name))return pnEkle({tur:"pdf",baslik:f.name,metin:ns.TS("yereldeYuklenmedi"),boyut:Math.max(1,Math.round(f.size/1024))+" KB",x,y});
  if(f.type.startsWith("text/")){f.text().then(t=>pnMetin(t,[x,y]));return;}
  pnEkle({tur:"metin",baslik:f.name,metin:"Dosya · "+Math.round(f.size/1024)+" KB · bu cihazda",x,y});}
// shrink a large image: memory and scrolling stay smooth with 200 cards
function pnGorselKucult(src,cb){const im=new Image();im.onload=()=>{const m=Math.max(im.width,im.height);if(m<=900)return cb(src);const s=900/m,c=document.createElement("canvas");c.width=Math.round(im.width*s);c.height=Math.round(im.height*s);c.getContext("2d").drawImage(im,0,0,c.width,c.height);cb(c.toDataURL("image/jpeg",.86));};im.onerror=()=>cb(src);im.src=src;}
document.addEventListener("paste",e=>{if(!ODA.acik||V.g!=="pano"||(e.target.closest&&e.target.closest("input,textarea,[contenteditable=true]")))return;const cd=e.clipboardData;if(!cd)return;e.preventDefault();
  const fs=[...cd.files];if(fs.length){fs.forEach(f=>pnDosya(f));toast(fs.length+" dosya tahtaya yapıştırıldı · yerelde kalır");return;}
  const k=pnMetin(cd.getData("text/plain")||cd.getData("text/uri-list"));if(k)toast(PNK[k.tur]+" kartı oluşturuldu");});

// --- events ---
let PS=null;
function pnOlaylar(){const a=$("#pnAlan");
  a.addEventListener("dragover",e=>{e.preventDefault();e.dataTransfer.dropEffect="copy";});
  a.addEventListener("drop",e=>{e.preventDefault();const xy=pnDunyaNokta(e.clientX,e.clientY),dt=e.dataTransfer,fs=[...dt.files];
    if(fs.length){fs.forEach((f,i)=>pnDosya(f,[xy[0]+i*24,xy[1]+i*24]));toast(fs.length+" dosya bırakıldı · yerelde kalır, yüklenmez");return;}
    const t=dt.getData("text/uri-list")||dt.getData("text/plain");if(t)pnMetin(t.split("\n").find(s=>s&&!s.startsWith("#"))||t,xy);});
  a.addEventListener("wheel",e=>{if(e.target.closest(".pn-ded"))return;e.preventDefault();if(PB.atalet)PB.atalet.dur();const t=tekerlek(e);
    if(t.kay!==undefined){PB.v.tx-=t.kay;PB.v.ty-=t.kayY;pnDunyaUygula();return;}const f=t.k,r=a.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top,s=Math.max(.15,Math.min(2.5,PB.v.s*f));
    PB.v.tx=mx-(mx-PB.v.tx)*s/PB.v.s;PB.v.ty=my-(my-PB.v.ty)*s/PB.v.s;PB.v.s=s;pnDunyaUygula();},{passive:false});
  a.addEventListener("dblclick",e=>{const p=e.target.closest("[data-duz],[data-cad]");if(p){p.contentEditable="true";p.focus();return;}
    if(e.target===a||e.target.id==="pnDunya"){const [x,y]=pnDunyaNokta(e.clientX,e.clientY);const k=pnEkle({tur:"not",baslik:"Yeni not",metin:"",x:x-100,y:y-30});
      requestAnimationFrame(()=>{const el=$(`[data-duz="${k.id}"]`);if(el){el.contentEditable="true";el.focus();}});}});
  a.addEventListener("focusout",e=>{const p=e.target.closest&&e.target.closest("[data-duz]");if(p){pk(p.dataset.duz).metin=p.innerText.trim();p.contentEditable="false";}
    const c=e.target.closest&&e.target.closest("[data-cad]");if(c){PB.cer.find(x=>x.id===c.dataset.cad).ad=c.innerText.trim()||ns.TS("kume");c.contentEditable="false";}});
  a.addEventListener("pointermove",e=>{if(!PS)PB.fare=pnDunyaNokta(e.clientX,e.clientY);});
  a.addEventListener("pointerdown",e=>{if(e.button!==0&&e.button!==1)return;if(e.target.closest(".pn-ded,.pn-secbar,.pn-mnu,button:not(.pn-pin),[contenteditable=true]"))return;pnMenuKapat();
    const pin=e.target.closest("[data-pin]"),kart=e.target.closest("[data-k]"),cb=e.target.closest("[data-cbas]");const p0=pnDunyaNokta(e.clientX,e.clientY);
    if(PB.atalet){PB.atalet.dur();PB.atalet=null;}
    if(e.button===1||(!pin&&!kart&&!cb&&!e.shiftKey)){PS={t:"kay",iz:[],sx:e.clientX,sy:e.clientY,tx:PB.v.tx,ty:PB.v.ty,oyna:false};a.classList.add("kay");}
    else if(pin){PS={t:"ip",a:pin.dataset.pin};}
    else if(kart){if(PB.zaman){toast(ns.TS("zamanSeridindeKartlarTarihe"));return;}const id=kart.dataset.k;
      if(e.shiftKey){PB.sec.has(id)?PB.sec.delete(id):PB.sec.add(id);pnCiz();return;}
      if(!PB.sec.has(id)){PB.sec.clear();PB.sec.add(id);}
      PS={t:"kart",ids:[...PB.sec],p0,bas:[...PB.sec].map(i=>[pk(i).dx,pk(i).dy]),oyna:false,el:kart};}
    else if(cb){const c=PB.cer.find(x=>x.id===cb.dataset.cbas);const ic=PB.kartlar.filter(k=>k.dx+k.w/2>c.x&&k.dx+k.w/2<c.x+c.w&&k.dy+40>c.y&&k.dy+40<c.y+c.h).map(k=>k.id);
      PS={t:"cer",c,ids:ic,p0,cb:[c.x,c.y],bas:ic.map(i=>[pk(i).dx,pk(i).dy]),oyna:false};}
    else if(e.shiftKey){PS={t:"secim",p0,sx:e.clientX,sy:e.clientY};}
    try{a.setPointerCapture(e.pointerId);}catch(_){}e.preventDefault();});
  let raf=0,son=null;
  a.addEventListener("pointermove",e=>{if(!PS)return;son=e;if(PS.t==="kay")izEkle(PS.iz,e);if(!raf)raf=requestAnimationFrame(()=>{raf=0;pnSurukle(son);});});
  a.addEventListener("pointerup",e=>{if(!PS)return;if(raf){cancelAnimationFrame(raf);raf=0;pnSurukle(e);}const s=PS;PS=null;a.classList.remove("kay");pnBirak(s,e);
    if(s.t==="kay")PB.atalet=atalet(s.iz,()=>[PB.v.tx,PB.v.ty],(x,y)=>{PB.v.tx=x;PB.v.ty=y;pnDunyaUygula();},e.timeStamp);});
  a.addEventListener("click",e=>{const b=e.target.closest("button");if(!b)return;
    if(b.dataset.goz){const k=pk(b.dataset.goz);k.izin=!k.izin;toast(k.izin?`'${k.baslik}' artık asistana gider (yalnız bu kart)`:`'${k.baslik}' yalnız bu cihazda; asistan okumaz`);pnCiz();}
    else if(b.dataset.crenk){const c=PB.cer.find(x=>x.id===b.dataset.crenk);c.renk=(c.renk+1)%PNRENK.length;pnCiz();}
    else if(b.dataset.etk){const r=b.getBoundingClientRect();pnEtkMenu(b.dataset.etk,r.left,r.bottom+4);}
    else if(b.dataset.tuvalis){ns.V.secili=b.dataset.tuvalis;gorunumSec("tuval");}});
  document.addEventListener("keydown",e=>{if(!ODA.acik||V.g!=="pano"||(e.target.closest&&e.target.closest("input,textarea,select,[contenteditable=true],dialog")))return;
    if(e.key==="Escape"){PB.sec.clear();pnMenuKapat();pnCiz();}
    else if((e.key==="Delete"||e.key==="Backspace")&&PB.sec.size){pnArsiv();e.preventDefault();}
    else if(e.key.toLowerCase()==="a"&&(e.ctrlKey||e.metaKey)){PB.sec=new Set(PB.kartlar.map(k=>k.id));pnCiz();e.preventDefault();}});}
// drag frame time is measured when PB.olc is an array (performance check, MK-56)
function pnSurukle(e){const t0=performance.now();pnSurukle0(e);if(PB.olc)PB.olc.push(performance.now()-t0);}
function pnSurukle0(e){const s=PS;if(!s)return;const a=$("#pnAlan");
  if(s.t==="kay"){PB.v.tx=s.tx+e.clientX-s.sx;PB.v.ty=s.ty+e.clientY-s.sy;pnDunyaUygula();return;}
  const p=pnDunyaNokta(e.clientX,e.clientY);
  if(s.t==="kart"||s.t==="cer"){const dx=p[0]-s.p0[0],dy=p[1]-s.p0[1];if(!s.oyna){if(Math.abs(dx)+Math.abs(dy)<3/PB.v.s)return;s.oyna=true;
      s.ids.forEach(i=>{const el=$(`[data-k="${i}"]`);if(el)el.classList.add("kalk");});pnSes("tik");}
    s.ids.forEach((id,j)=>{const k=pk(id);const ox=k.dx;k.dx=k.x=s.bas[j][0]+dx;k.dy=k.y=s.bas[j][1]+dy;
      if(!pnAz)PB.ipler.forEach(i=>{if(i.a===id||i.b===id)pnDurt(i.id,Math.max(-40,Math.min(40,(k.dx-ox)*.9)));});});
    if(s.t==="cer"){s.c.x=s.cb[0]+dx;s.c.y=s.cb[1]+dy;const el=$(`[data-c="${s.c.id}"]`);if(el)el.style.transform=`translate(${s.c.x}px,${s.c.y}px)`;}
    pnHizli(s.ids);return;}
  if(s.t==="ip"){const A=pk(s.a);PB.gec={a:pnPin(A),b:p};const el=document.elementFromPoint(e.clientX,e.clientY),h=el&&el.closest("[data-k]");
    a.querySelectorAll(".pn-kart.hedef").forEach(x=>x.classList.remove("hedef"));if(h&&h.dataset.k!==s.a)h.classList.add("hedef");
    const svg=$("#pnIp");let g=svg.querySelector("path.gec");if(!g){g=document.createElementNS("http://www.w3.org/2000/svg","path");g.setAttribute("class","gec");svg.appendChild(g);}g.setAttribute("d",pnYol(PB.gec.a,PB.gec.b,0).d);return;}
  if(s.t==="secim"){let r=a.querySelector(".pn-secim");if(!r){r=document.createElement("div");r.className="pn-secim";a.appendChild(r);}const R=a.getBoundingClientRect();
    r.style.left=Math.min(s.sx,e.clientX)-R.left+"px";r.style.top=Math.min(s.sy,e.clientY)-R.top+"px";r.style.width=Math.abs(e.clientX-s.sx)+"px";r.style.height=Math.abs(e.clientY-s.sy)+"px";}}
function pnBirak(s,e){const a=$("#pnAlan");
  if(s.t==="kay"){if(Math.abs(e.clientX-s.sx)+Math.abs(e.clientY-s.sy)<4&&PB.sec.size){PB.sec.clear();pnCiz();}return;}
  if(s.t==="kart"||s.t==="cer"){a.querySelectorAll(".pn-kart.kalk").forEach(x=>x.classList.remove("kalk"));if(!s.oyna&&s.t==="kart")pnCiz();
    else if(s.t==="kart"){const ust=new Set(s.ids);PB.kartlar=PB.kartlar.filter(k=>!ust.has(k.id)).concat(PB.kartlar.filter(k=>ust.has(k.id)));pnCiz();} // a card you just put down lies on top
    else if(PB.hay)pnIpCiz();return;}
  if(s.t==="ip"){PB.gec=null;a.querySelectorAll(".pn-kart.hedef").forEach(x=>x.classList.remove("hedef"));const el=document.elementFromPoint(e.clientX,e.clientY),h=el&&el.closest("[data-k]");
    if(h&&h.dataset.k!==s.a){const i=pnIpEkle(s.a,h.dataset.k,"");const r=$(`[data-etk="${i.id}"]`).getBoundingClientRect();pnEtkMenu(i.id,r.left,r.bottom+4);}else pnIpCiz();return;}
  if(s.t==="secim"){const r=a.querySelector(".pn-secim");if(r)r.remove();const p=pnDunyaNokta(e.clientX,e.clientY),x0=Math.min(p[0],s.p0[0]),x1=Math.max(p[0],s.p0[0]),y0=Math.min(p[1],s.p0[1]),y1=Math.max(p[1],s.p0[1]);
    PB.kartlar.forEach(k=>{if(k.dx+k.w>x0&&k.dx<x1&&k.dy+60>y0&&k.dy<y1)PB.sec.add(k.id);});pnCiz();}}
function pnIpEkle(a,b,etk){let i=PB.ipler.find(x=>(x.a===a&&x.b===b)||(x.a===b&&x.b===a));if(i){if(etk)i.etk=etk;pnIpCiz();return i;}
  i={id:"i"+(PB.say++),a,b,etk:etk||"?"};PB.ipler.push(i);pnIpCiz();pnSes("ip");
  if(!pnAz){PB.yay.set(i.id,{o:-Math.min(90,Math.hypot(pk(b).dx-pk(a).dx,pk(b).dy-pk(a).dy)*.16)*.95,v:0});if(!pnYayRaf)pnYayRaf=requestAnimationFrame(pnYayAdim);} // starts taut, springs and sags
  return i;}
function pnEtkMenu(id,x,y){pnMenuKapat();const a=$("#pnAlan"),R=a.getBoundingClientRect(),m=document.createElement("div");m.className="pn-mnu";m.id="pnMnu";
  m.innerHTML=`<span class="etiket">${ns.TS("ipinAnlami")}</span>`+PNETK.map(t=>`<button data-et="${t}">${t}</button>`).join("")+`<button data-et="">etiketsiz</button><button data-et="-" style="color:var(--hata)">${ns.TS("ipiKaldir")}</button>`;
  m.style.left=Math.min(x-R.left,R.width-170)+"px";m.style.top=Math.min(y-R.top,R.height-280)+"px";a.appendChild(m);
  m.onclick=ev=>{const b=ev.target.closest("[data-et]");if(!b)return;const i=PB.ipler.find(z=>z.id===id);if(b.dataset.et==="-")PB.ipler=PB.ipler.filter(z=>z.id!==id);else if(i)i.etk=b.dataset.et;pnMenuKapat();pnIpCiz();};}
function pnMenuKapat(){const m=$("#pnMnu");if(m)m.remove();}
function pnArsiv(){const n=PB.sec.size;PB.arsiv.push(...PB.kartlar.filter(k=>PB.sec.has(k.id)));PB.kartlar=PB.kartlar.filter(k=>!PB.sec.has(k.id));PB.ipler=PB.ipler.filter(i=>pk(i.a)&&pk(i.b));PB.sec.clear();pnCiz();toast(n+" kart arşive kaldırıldı (silinmedi)");}

// --- selection bar: cluster, open work, permission, fail ---
function pnSecBar(){const a=$("#pnAlan");let b=a.querySelector(".pn-secbar");if(!PB.sec.size){if(b)b.remove();return;}if(!b){b=document.createElement("div");b.className="pn-secbar";a.appendChild(b);}
  const ks=[...PB.sec].map(pk).filter(Boolean),kisi=ks.length===1&&ks[0].tur==="kisi"&&PB.cevap;
  b.innerHTML=`<span class="etiket">${ks.length} kart</span><button class="dug2" id="pnCer">${ns.TS("cerceveyeAl")}</button><button class="dug2 ana" id="pnIs">${ns.TS("tuvaleIsAc")}</button><button class="dug2" id="pnArastir">${ns.TS("arastirmaGorevi")}</button><button class="dug2" id="pnIzin">${ks.every(k=>k.izin)?"🔒 Asistandan gizle":ns.TS("asistanaGoster")}</button>${kisi?`<button class="dug2" id="pnFail" style="border-color:var(--pn-ip);color:var(--pn-ip)">Faili bu!</button>`:""}<button class="dug2" id="pnArs">${ns.TS("arsiveKaldir")}</button>`;
  b.querySelector("#pnCer").onclick=pnKume;b.querySelector("#pnIs").onclick=()=>panodanIs(false);b.querySelector("#pnArastir").onclick=()=>panodanIs(true);b.querySelector("#pnArs").onclick=pnArsiv;
  b.querySelector("#pnIzin").onclick=()=>{const hep=ks.every(k=>k.izin);ks.forEach(k=>k.izin=!hep);pnCiz();};
  if(kisi)b.querySelector("#pnFail").onclick=()=>pnFail(ks[0]);}
function pnKume(){const ks=[...PB.sec].map(pk);const x0=Math.min(...ks.map(k=>k.dx))-24,y0=Math.min(...ks.map(k=>k.dy))-30,x1=Math.max(...ks.map(k=>k.dx+k.w))+24,y1=Math.max(...ks.map(k=>k.dy+(k.tur==="gorsel"?250:150)))+20;
  PB.cer.push({id:"c"+(PB.say++),ad:ns.TS("yeniKume"),renk:PB.cer.length%PNRENK.length,x:x0,y:y0,w:x1-x0,h:y1-y0});PB.sec.clear();pnCiz();toast(ns.TS("kumeOlusturulduBasligindanTu"));}
function panodanIs(arastir){const ks=[...PB.sec].map(pk).filter(Boolean);if(!ks.length)return;const as=arastir?0:3,idx=new Map(ks.map((k,i)=>[k.id,i]));
  const tah=ad=>{const m=trk(ad);return/kurgu|kapak|gorsel|video/.test(m)?"kurgucu":/metin|yaz|altyazi/.test(m)?"yazar":/arastir|rakip|kaynak|pdf/.test(m)?"arastirmaci":null;};
  const ks2=PB.ipler.filter(i=>idx.has(i.a)&&idx.has(i.b)).map(i=>[idx.get(i.a),idx.get(i.b)]);
  const lane=S.dugumler.filter(d=>d.asama===as),by=lane.length?Math.max(...lane.map(d=>d.oy??UST))+NH+70:UST;
  const ds=ks.map((k,i)=>{const v=tipVeri("is");return{kart:k.id,tip:"is",tur:v.tur,baslik:((arastir?"Araştır: ":"")+k.baslik).slice(0,48),yapan:arastir?"arastirmaci":tah(k.baslik+" "+k.tur),maliyet:0,gun:.5,bec:"",durum:"sirada",ox:24+(i%2)*LW,oy:by+Math.floor(i/2)*(NH+40)};});
  const giz=ks.filter(k=>!k.izin).length,ad=`Tahtadan ${ds.length} kart → ${ds.length} hayalet ${arastir?ns.TS("arastirmaGorevi2"):ns.TS("is2")}${ks2.length?`, ${ks2.length} ip bağımlılık oldu`:""}${giz?`; ${giz} kartın içeriği asistana gitmedi, yalnız başlığı iş adı oldu`:""}. Kurallı`;
  V.sohbet.push({kim:"sen",metin:arastir?ns.TS("tahtadanArastirmaGoreviAc"):ns.TS("tahtadanIsAc")});V.sohbet.push({kim:"Kurallı yardımcı",metin:ad+"."});
  V.hayalet={ad,metin:ns.TS("tahtadanIsAc"),anc:null,as,ds,ks:ks2,ops:[],asistan:V.asistan,cizim:true,cagri:[ns.TS("kuralliYardimciKartlariBu")]};V.geriSon=null;PB.sec.clear();gorunumSec("tuval");}
function pnFail(k){const a=$("#pnAlan");if(k.id!==PB.cevap){a.classList.remove("pn-salla");void a.offsetWidth;a.classList.add("pn-salla");pnSes("hata");toast(`Kaynak yetmiyor: ${k.baslik} ${ns.TS("icinKaynakIpiYok")}`);return;}
  pnSes("cozuldu");const m=document.createElement("div");m.className="pn-muhur";m.id="pnMuhur";m.innerHTML=`DAVA ÇÖZÜLDÜ<small>Tarçın kurabiyeleri gece Pofuduk'la bahçede paylaşmış (kırıntı izi + Vınvın günlüğü). Ceza: yarın birlikte yeni kurabiye pişirecekler.</small>`;a.appendChild(m);
  if(!pnAz)for(let i=0;i<34;i++){const c=document.createElement("span");c.className="pn-kirinti";c.textContent=i%3?"•":"🍪";c.style.left=Math.random()*100+"%";c.style.setProperty("--dy",a.clientHeight*(.6+Math.random()*.5)+"px");c.style.setProperty("--r",(Math.random()*720-360)+"deg");c.style.animationDelay=Math.random()*.4+"s";if(i%3)c.style.color="#8B5A2B";a.appendChild(c);setTimeout(()=>c.remove(),2400);}
  setTimeout(()=>{const x=$("#pnMuhur");if(x)x.remove();},5200);}

// --- time strip: dated cards line up, smooth transition ---
function pnZamanSira(){const ks=PB.kartlar.filter(k=>pnDak(k.tarih)!==null).sort((a,b)=>pnDak(a.tarih)-pnDak(b.tarih));if(!ks.length)return[];
  const x0=Math.min(...PB.kartlar.map(k=>k.x)),y0=Math.max(...PB.kartlar.map(k=>k.y))+320;return ks.map((k,i)=>({k,tx:x0+i*250,ty:y0}));}
function pnZaman(){PB.zaman=!PB.zaman;$("#pnZamanDug").classList.toggle("on",PB.zaman);const zs=PB.zaman?pnZamanSira():[],hedef=new Map(zs.map(z=>[z.k.id,[z.tx,z.ty]]));
  const bas=PB.kartlar.map(k=>[k.dx,k.dy]),son=PB.kartlar.map(k=>hedef.get(k.id)||[k.x,k.y]);pnCiz();
  const t0=performance.now(),sure=pnAz?0:480,ids=PB.kartlar.map(k=>k.id);
  const adim=t=>{const u=sure?Math.min(1,(t-t0)/sure):1,e=1-Math.pow(1-u,3);PB.kartlar.forEach((k,i)=>{k.dx=bas[i][0]+(son[i][0]-bas[i][0])*e;k.dy=bas[i][1]+(son[i][1]-bas[i][1])*e;});pnHizli(ids);if(u<1)requestAnimationFrame(adim);else{pnCiz();pnSigdir();}};
  requestAnimationFrame(adim);if(PB.zaman)toast(zs.length?`Zaman şeridi: ${zs.length} tarihli kart sıraya dizildi; tarihsizler soluk`:ns.TS("tarihliKartYokKarta"));}

// --- assistant detective: rule-based, reads only allowed cards; ghost first, then approval ---
function pnDedektif(){const ok=PB.kartlar.filter(k=>k.izin),atla=PB.kartlar.length-ok.length;
  const metin=k=>trk((k.baslik||"")+" "+(k.metin||"")),kisiler=PB.kartlar.filter(k=>k.tur==="kisi");
  const bilgi=ok.map(k=>{const m=metin(k),saat=[...((k.baslik||"")+" "+(k.metin||"")).matchAll(/\b([01]?\d|2[0-3])[:.]([0-5]\d)\b/g)].map(x=>+x[1]*60+ +x[2]);if(!saat.length&&pnDak(k.tarih)!==null)saat.push(pnDak(k.tarih));
    return{k,saat,kisi:kisiler.filter(p=>p!==k&&m.includes(trk(p.baslik))).map(p=>p.baslik),yer:[...new Set(PNYER.map(trk).filter(y=>m.includes(y)))]};});
  const H={ipler:[],kartlar:[],rozet:[],liste:[]},var_=(x,y,e)=>PB.ipler.some(i=>((i.a===x&&i.b===y)||(i.a===y&&i.b===x))&&(!e||i.etk===e));
  // 1) contradiction: the same person, within 20 min, in a different place
  for(let i=0;i<bilgi.length;i++)for(let j=i+1;j<bilgi.length;j++){const A=bilgi[i],B=bilgi[j];const ad=A.kisi.find(n=>B.kisi.includes(n));if(!ad||!A.saat.length||!B.saat.length||!A.yer.length||!B.yer.length)continue;
    if(Math.abs(A.saat[0]-B.saat[0])>20||A.yer.some(y=>B.yer.includes(y))||var_(A.k.id,B.k.id,"çelişiyor"))continue;
    const id="h"+(PB.say++),buyuk=s=>({bahce:"Bahçe"}[s]||s[0].toLocaleUpperCase("tr")+s.slice(1));H.ipler.push({id,a:A.k.id,b:B.k.id,etk:"çelişiyor"});
    H.liste.push({id,tur:"Çelişki",metin:`${ad} aynı anda iki yerde: '${A.k.baslik}' ${buyuk(A.yer[0])} diyor, '${B.k.baslik}' ${buyuk(B.yer[0])} diyor (${Math.abs(A.saat[0]-B.saat[0])} dk arayla).`,ipler:[id]});}
  // 2) first source: the earliest of the link cards carrying the same tag (#...) (Radar's first-source rule)
  const etk={};ok.filter(k=>k.url&&pnDak(k.tarih)!==null).forEach(k=>((k.baslik+" "+(k.metin||"")).match(/#[\wçğıöşü]+/gi)||[]).forEach(t=>{t=trk(t);(etk[t]=etk[t]||[]).push(k);}));
  Object.entries(etk).forEach(([t,ks])=>{ks=[...new Set(ks)];if(ks.length<2)return;ks.sort((x,y)=>pnDak(x.tarih)-pnDak(y.tarih));const ilk=ks[0];if(ilk.ilk)return;const ids=[];
    ks.slice(1).forEach(k=>{if(var_(ilk.id,k.id,"kaynak"))return;const id="h"+(PB.say++);H.ipler.push({id,a:ilk.id,b:k.id,etk:"kaynak"});ids.push(id);});H.rozet.push(ilk.id);
    let host="";try{host=new URL(ilk.url).hostname;}catch(_){}
    H.liste.push({id:"r"+ilk.id,tur:"İlk kaynak",metin:`${t} ilk kez ${host} üzerinde ${ilk.tarih}'te çıktı; ${ks.slice(1).map(k=>PNK[k.tur]+" "+k.tarih).join(", ")} ondan sonra geldi.`,ipler:ids,rozet:ilk.id});});
  // 3) missing link: a gap longer than 40 min between dated sources
  const zs=ok.filter(k=>pnDak(k.tarih)!==null).sort((x,y)=>pnDak(x.tarih)-pnDak(y.tarih));let enb=null;
  for(let i=1;i<zs.length;i++){const g=pnDak(zs[i].tarih)-pnDak(zs[i-1].tarih);if(g>=40&&(!enb||g>enb.g)&&!PB.kartlar.some(k=>k.halka===zs[i-1].tarih))enb={g,a:zs[i-1],b:zs[i]};}
  if(enb&&H.liste.length<8){const id="hk"+(PB.say++),x=(enb.a.dx+enb.b.dx)/2,y=Math.max(...PB.kartlar.map(k=>k.dy))+300;
    H.kartlar.push({id,x,y,baslik:`Eksik halka · ${enb.a.tarih} → ${enb.b.tarih}`,metin:`${enb.g} dakika boş. Bu arada ne oldu? Kim gördü, hangi kayıt var?`,halka:enb.a.tarih});
    const i1="h"+(PB.say++);H.ipler.push({id:i1,a:enb.a.id,b:id,etk:"zaman"});H.liste.push({id,tur:"Eksik halka",metin:`${enb.a.tarih} ile ${enb.b.tarih} arası ${enb.g} dk kaynak yok. Bu boşluğa bir soru kartı koyalım mı?`,ipler:[i1],kart:id});}
  // 4) unlinked person
  const bag=kisiler.filter(p=>p.izin&&!PB.ipler.some(i=>i.a===p.id||i.b===p.id));if(bag.length)H.liste.push({id:"bag",tur:"Bağsız",metin:`${bag.map(p=>p.baslik).join(", ")} hiçbir kaynağa bağlı değil. Ya ele, ya iğneden bir kaynağa ip çek.`,ipler:[],bilgi:bag.map(p=>p.id).join(",")});
  H.liste=H.liste.slice(0,8);H.oz=`Kurallı yardımcı okudu: ${ok.length} kart · ${atla} kart izinsiz, okunmadı · bu bilgisayardan çıkmadı`;
  PB.hay=H;PB.dedAcik=true;pnCiz();pnSes("tik");return H;}
function pnDedCiz(){const a=$("#pnAlan");if(!a)return;let d=a.querySelector(".pn-ded");if(!PB.dedAcik){if(d)d.remove();return;}if(!d){d=document.createElement("div");d.className="pn-ded";d.setAttribute("aria-label","Asistan dedektif");a.appendChild(d);}
  const H=PB.hay;d.innerHTML=`<span class="etiket">${ns.TS("dedektifKuralliYardimciBu")}</span><h3>${ns.TS("ipuclari")}</h3>${H?`<div class="oz" id="pnDedOz">${esc(H.oz)}</div>`:""}
    ${H&&H.liste.length?H.liste.map(o=>`<div class="ip" data-o="${o.id}"><i>${o.tur}</i>${esc(o.metin)}<div class="dg">${o.bilgi?`<button class="dug2" data-goster="${o.bilgi}">Göster</button>`:`<button class="dug2 ana" data-kab="${o.id}">Kabul et</button>`}<button class="dug2" data-gec="${o.id}">Geç</button></div></div>`).join("")+(H.liste.some(o=>!o.bilgi)?`<button class="dug2" id="pnHepsi" style="margin-top:6px">Hepsini uygula</button>`:""):`<p class="oz">${H?"Yeni ipucu yok. Kart ekle ya da gizli kartlara 👁 ile izin ver.":ns.TS("taraYaBasCelisen")}</p>`}
    <div class="dg" style="display:flex;gap:6px;margin-top:10px"><button class="dug2" id="pnTara">Yeniden tara</button><button class="dug2" id="pnDedKapat">Kapat</button></div>
    <p class="oz" style="margin-top:8px">${ns.TS("asistanTahtayiKendisiDegisti")}</p>`;
  d.onclick=e=>{const b=e.target.closest("button");if(!b)return;if(b.id==="pnTara")pnDedektif();else if(b.id==="pnDedKapat"){PB.dedAcik=false;PB.hay=null;pnCiz();}else if(b.id==="pnHepsi")H.liste.filter(o=>!o.bilgi).forEach(o=>pnKabul(o.id,true)),pnCiz();
    else if(b.dataset.kab){pnKabul(b.dataset.kab);}else if(b.dataset.gec){pnGec(b.dataset.gec);}else if(b.dataset.goster){PB.sec=new Set(b.dataset.goster.split(","));pnGec("bag");}};}
function pnGec(oid){const H=PB.hay;if(!H)return;const o=H.liste.find(x=>x.id===oid);if(!o)return;H.liste=H.liste.filter(x=>x!==o);H.ipler=H.ipler.filter(i=>!o.ipler.includes(i.id));if(o.kart)H.kartlar=H.kartlar.filter(k=>k.id!==o.kart);if(o.rozet)H.rozet=H.rozet.filter(r=>r!==o.rozet);pnCiz();}
function pnKabul(oid,toplu){const H=PB.hay;const o=H&&H.liste.find(x=>x.id===oid);if(!o)return;
  if(o.kart){const hk=H.kartlar.find(k=>k.id===o.kart);pnEkle({id:hk.id,tur:"not",baslik:hk.baslik,metin:hk.metin,x:hk.x,y:hk.y,halka:hk.halka},true);}
  if(o.rozet)pk(o.rozet).ilk=true;
  H.ipler.filter(i=>o.ipler.includes(i.id)).forEach(i=>{if(pk(i.a)&&pk(i.b))pnIpEkle(i.a,i.b,i.etk);});
  H.liste=H.liste.filter(x=>x!==o);H.ipler=H.ipler.filter(i=>!o.ipler.includes(i.id));if(o.kart)H.kartlar=H.kartlar.filter(k=>k.id!==o.kart);if(o.rozet)H.rozet=H.rozet.filter(r=>r!==o.rozet);
  pnSes("kabul");if(!toplu){pnCiz();toast(o.tur+" kabul edildi · tahtaya işlendi");}}

// --- setup ---
function panoAc(){const s=$("#pano");if(!s.dataset.hazir){s.dataset.hazir="1";
  s.innerHTML=`<div class="pn-bar"><span class="etiket">Tahta · sonsuz</span>
    <select id="pnOrnek" aria-label="${ns.TS("ornekTahta")}"><option value="kurabiye">${ns.TS("kayipKurabiyeVakasiDedektif")}</option><option value="ilham">${ns.TS("ilhamTahtasiIcerikUreticisi")}</option><option value="kaynak">${ns.TS("kaynakHaritasiArastirmaci")}</option><option value="firtina">${ns.TS("beyinFirtinasiEkip")}</option><option value="bos">${ns.TS("bosTahta")}</option></select>
    <button class="dug2" id="pnNot">+ Not</button><button class="dug2" id="pnZamanDug" title="${ns.TS("tarihliKartlariZamanaDiz")}">${ns.TS("zamanSeridi")}</button>
    <button class="dug2 ana" id="pnDedDug" title="${ns.TS("celiskiIlkKaynakEksik")}">🔎 Dedektife sor</button><button class="dug2" id="pnSigdir">${ns.TS("sigdir")}</button>
    <button class="dug2" id="pnCanvas" title="Obsidian ve JSON Canvas uyumlu dosya (.canvas) olarak indir">⇩ JSON Canvas</button>
    <button class="dug2" id="pnSesDug" aria-pressed="false" title="${ns.TS("yumusakSeslerVarsayilanKapal")}">${ns.TS("sesKapali")}</button>
    <span class="bosluk"></span><span class="pn-giz">${ns.TS("ctrlVYapistirDosya")}</span></div>
    <div id="pnAlan" tabindex="0" aria-label="${ns.TS("sonsuzTahtaYapistirBirak")}"><div id="pnDunya"></div></div>`;
  $("#pnOrnek").onchange=e=>{if(e.target.value==="bos"){if(PB.kartlar.length)PB.arsiv.push(...PB.kartlar);PB.kartlar=[];PB.ipler=[];PB.cer=[];PB.hay=null;PB.cevap=null;PB.sec.clear();pnCiz();toast(ns.TS("bosTahtaCtrlV"));}else pnYukle(e.target.value);};
  $("#pnNot").onclick=()=>{const [x,y]=pnKonum();pnEkle({tur:"not",baslik:"Yeni not",metin:ns.TS("ciftTiklaYaz"),x,y});};
  $("#pnZamanDug").onclick=pnZaman;$("#pnDedDug").onclick=()=>{pnDedektif();};$("#pnSigdir").onclick=pnSigdir;
  $("#pnCanvas").onclick=jsonCanvas;
  $("#pnSesDug").onclick=()=>{PB.ses=!PB.ses;const b=$("#pnSesDug");b.textContent=PB.ses?ns.TS("sesAcik"):ns.TS("sesKapali");b.setAttribute("aria-pressed",PB.ses);b.classList.toggle("on",PB.ses);pnSes("kabul");};
  pnOlaylar();if(PB.bekleyen||(!PB.kartlar.length&&ODA.pid==="ornek"&&!PB.ad)){pnYukle(PB.bekleyen||"kurabiye");PB.bekleyen=null;}else{$("#pnOrnek").value=PB.ad&&ODA.pid==="ornek"?"kurabiye":"bos";pnCiz();requestAnimationFrame(pnSigdir);}
  const q=new URLSearchParams(location.search);if(q.get("demo")==="dedektif")setTimeout(()=>{pnDedektif();pnSigdir();},50);}
  else requestAnimationFrame(()=>{pnCiz();});}


// ---------- saving: cards, strings, groups, sample name, answer; pictures become files on the server ----------
let pnSon="",pnT=0,PN_YUKLENDI=false;
const pnVeri=()=>({kartlar:PB.kartlar.map(k=>{const o=Object.assign({},k);delete o.dx;delete o.dy;delete o.r;return o;}),ipler:PB.ipler,cer:PB.cer,ad:PB.ad,cevap:PB.cevap,say:PB.say,arsiv:PB.arsiv.slice(-200)});
function pnKaydetPlanla(){if(!PN_YUKLENDI||PB.zaman)return;const j=JSON.stringify(pnVeri());if(j===pnSon)return;clearTimeout(pnT);pnT=setTimeout(pnGonder,600);}
function pnGonder(){pnT=0;pnSon=JSON.stringify(pnVeri());parcaKaydet("tahta",pnVeri()).then(()=>{});}
ns.bekleyenEkle(()=>{if(pnT){clearTimeout(pnT);pnGonder();}});
function tahtaYukle(veri,yeni){if(!yeni&&PN_YUKLENDI)return;PN_YUKLENDI=false;PB.sec.clear();PB.hay=null;PB.dedAcik=false;PB.zaman=false;
  if(veri&&Array.isArray(veri.kartlar)){PB.kartlar=[];veri.kartlar.forEach(k=>pnEkle(Object.assign({},k),true));PB.ipler=veri.ipler||[];PB.cer=veri.cer||[];PB.ad=veri.ad||"";PB.cevap=veri.cevap||null;PB.say=Math.max(veri.say||1,PB.kartlar.length+1);PB.arsiv=veri.arsiv||[];PN_YUKLENDI=true;pnSon=JSON.stringify(pnVeri());}
  else if(ODA.pid==="ornek"){PB.kartlar=[];PB.ipler=[];PB.cer=[];PB.arsiv=[];const s=$("#pano")&&$("#pano").dataset.hazir;if(s)pnYukle("kurabiye");else PB.bekleyen="kurabiye";PN_YUKLENDI=true;}
  else{PB.kartlar=[];PB.ipler=[];PB.cer=[];PB.cevap=null;PB.ad="";PB.arsiv=[];PN_YUKLENDI=true;pnSon=JSON.stringify(pnVeri());}
  if($("#pano")&&$("#pano").dataset.hazir){const o=$("#pnOrnek");if(o)o.value=ODA.pid==="ornek"&&!veri?"kurabiye":"bos";pnCiz();requestAnimationFrame(pnSigdir);}}

// JSON Canvas 1.0 (jsoncanvas.org, MIT): text/link cards, groups for frames, edges with labels; opens in Obsidian
function jsonCanvasVeri(){const r=v=>Math.round(v),nodes=[],edges=[],nl="\n\n";
  PB.cer.forEach(c=>nodes.push({id:c.id,type:"group",x:r(c.x),y:r(c.y),width:r(c.w),height:r(c.h),label:c.ad}));
  PB.kartlar.forEach(k=>{const n={id:k.id,x:r(k.x),y:r(k.y),width:r(k.w||220),height:k.tur==="gorsel"?240:140};
    if(k.url&&!k.metin)nodes.push(Object.assign(n,{type:"link",url:k.url}));
    else if(k.tur==="gorsel"&&k.src&&!k.src.startsWith("data:"))nodes.push(Object.assign(n,{type:"text",text:`**${k.baslik}**${nl}![](${k.src})`}));
    else nodes.push(Object.assign(n,{type:"text",text:`**${k.baslik||""}**`+(k.metin?nl+k.metin:"")+(k.url?nl+k.url:"")+(k.tarih?nl+k.tarih:"")}));});
  PB.ipler.forEach(i=>{if(pk(i.a)&&pk(i.b))edges.push(Object.assign({id:i.id,fromNode:i.a,toNode:i.b,toEnd:"none",color:"1"},i.etk&&i.etk!=="?"?{label:i.etk}:{}));});
  return{nodes,edges};}
function jsonCanvas(){const b=new Blob([JSON.stringify(jsonCanvasVeri(),null,2)],{type:"application/json"}),a=document.createElement("a");
  a.href=URL.createObjectURL(b);a.download=((PB.ad||"tahta").replace(/[^\p{L}\p{N} _-]+/gu,"").trim()||"tahta")+".canvas";KOK.appendChild(a);a.click();a.remove();setTimeout(()=>URL.revokeObjectURL(a.href),2000);toast(ns.TS("tahtaCanvasDosyasiOlarak"));}
// two-way links: the canvas asks which board cards belong to a work card, and can open one
function tahtaBagli(id){return PB.kartlar.filter(k=>k.is===id);}
function tahtaBagla(kartId,isId){const k=pk(kartId);if(k){k.is=isId;pnKaydetPlanla();}}
function tahtaSec(id){if(!pk(id))return;PB.sec=new Set([id]);pnCiz();const k=pk(id),a=$("#pnAlan");if(a){const r=a.getBoundingClientRect();PB.v.tx=r.width/2-(k.dx+k.w/2)*PB.v.s;PB.v.ty=r.height/2-(k.dy+60)*PB.v.s;pnDunyaUygula();}}
return {jsonCanvasVeri,tahtaBagli,tahtaBagla,tahtaSec,panoAc,tahtaYukle,PB,pk,pnDak,pnEkle,pnCiz,pnSigdir,pnDedektif};
});
