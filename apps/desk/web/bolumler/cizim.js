/* Ellipix · Canvas › Drawing: Excalidraw 0.17.6 from our own server (lazy), drawing -> ghost work, canvas -> drawing, shape fix (WS-3). */
window.TUVAL_MODUL = window.TUVAL_MODUL || [];
TUVAL_MODUL.push(ns => {
"use strict";
const {S,V,NW,NH,LW,UST,KOK,MASA,$,trk,toast,gorunumSec,tipVeri,ORNEK,parcaKaydet} = ns;
/* ---------- Drawing area: Excalidraw 0.17.6 (MIT) from our own server (vendor/excalidraw), loaded only when the tab opens; works offline ---------- */
const EXC="/v2/vendor/excalidraw/";
let EX=null;
// the three files download in parallel and still run in order (async=false); before, each waited for the previous one
const yukleSira=L=>Promise.all(L.map(src=>new Promise((ok,no)=>{const e=document.createElement("script");e.src=src;e.async=false;e.onload=ok;e.onerror=no;document.head.appendChild(e);})));
// when the room opens, the browser fetches them at idle priority, so the first click on Drawing does not wait for 1.3 MB
(window.requestIdleCallback||setTimeout)(()=>["react.production.min.js","react-dom.production.min.js","excalidraw.production.min.js"].forEach(f=>{const l=document.createElement("link");l.rel="prefetch";l.as="script";l.href=EXC+f;document.head.appendChild(l);}),{timeout:4000});
const NOTRENK="#ffec99";
function ornekCizim(){const K=(id,x,y,t,tip,bg)=>({type:tip||"rectangle",id,x,y,width:tip==="diamond"?190:170,height:tip==="diamond"?100:70,backgroundColor:bg||"#d0ebff",fillStyle:"solid",label:{text:t}}),
  ks=[K("k1",40,120,"Kanca seç","diamond","#ffd8a8"),K("k2",320,40,"Kapak çek"),K("k3",320,200,"Metin yaz"),K("k4",590,120,"Kurgu 15 sn"),K("k5",850,120,"Yayın paketi")],kb=id=>ks.find(k=>k.id===id);
  return[...ks,okSk(kb("k1"),kb("k2")),okSk(kb("k1"),kb("k3")),okSk(kb("k2"),kb("k4")),okSk(kb("k3"),kb("k4")),okSk(kb("k4"),kb("k5")),
    {type:"rectangle",id:"y1",x:590,y:300,width:190,height:80,backgroundColor:NOTRENK,fillStyle:"solid",label:{text:"Not: müzik lisansı\nunutulmasın"}}];}
// arrow skeleton: from one box's right middle to the other's left middle; the ends are bound to the boxes (move one and the arrow follows)
function okSk(A,B){const x=A.x+A.width,y=A.y+A.height/2,ex=B.x,ey=B.y+B.height/2;return{type:"arrow",x,y,width:ex-x,height:ey-y,start:{id:A.id},end:{id:B.id}};}
function czTema(){return MASA.tema()==="gece"?"dark":"light";}
let CZ=null,czImza=0,czT=0,czBekleyen=null; // saved drawing of the open project (null = not loaded yet)
let CZD={}; // the drawing's pictures the server keeps: {fileId: {mimeType, src}} (src null = on its way)
const czBaslangic=()=>CZ&&CZ.length?CZ:ExcalidrawLib.convertToExcalidrawElements(ORNEK()?ornekCizim():[]);
// every change of the drawing is saved to the project (debounced; deleted shapes are dropped from the saved copy)
function czKaydet(els){const v=ExcalidrawLib.getSceneVersion(els);if(v===czImza)return;czImza=v;clearTimeout(czT);czBekleyen=()=>{czBekleyen=null;CZ=els.filter(e=>!e.isDeleted);parcaKaydet("cizim",CZ);dosyaKaydet();};czT=setTimeout(czBekleyen,800);}
// a picture added to the drawing is saved with it (the server keeps the files the drawing still uses)
function dosyaKaydet(){const ref=new Set(CZ.filter(e=>e.type==="image"&&e.fileId).map(e=>e.fileId)),fs=(EX&&EX.api&&EX.api.getFiles())||{},yeni={};
  CZD=Object.fromEntries(Object.entries(CZD).filter(([id])=>ref.has(id)));
  ref.forEach(id=>{const f=fs[id];if(!CZD[id]&&f&&/^data:image\//.test(f.dataURL||"")){yeni[id]={mimeType:f.mimeType,dataURL:f.dataURL};CZD[id]={mimeType:f.mimeType,src:null};}});
  if(Object.keys(yeni).length)parcaKaydet("cizim_dosya",yeni);}
// the saved pictures come back into the open drawing (Excalidraw wants data: URLs)
async function dosyaYukle(){if(!EX||!EX.api)return;const var_=EX.api.getFiles()||{};
  const L=await Promise.all(Object.entries(CZD).filter(([id,f])=>f.src&&!var_[id]).map(async([id,f])=>{try{const r=await fetch(f.src,{credentials:"same-origin"});if(!r.ok)return null;
    const b=await r.blob(),dataURL=await new Promise(ok=>{const fr=new FileReader();fr.onload=()=>ok(fr.result);fr.readAsDataURL(b);});return{id,mimeType:f.mimeType,dataURL,created:Date.now()};}catch(_){return null;}}));
  const iyi=L.filter(Boolean);if(iyi.length&&EX.api)EX.api.addFiles(iyi);}
ns.bekleyenEkle(()=>{clearTimeout(czT);if(czBekleyen)czBekleyen();});
// shape cleanup: a closed pen line that looks like a rectangle / ellipse / diamond becomes a clean shape (the tldraw/Miro "smart drawing" feel; local, no model)
function sekilTani(ham){if(!ham||ham.length<8)return null;
  const L=[0];for(let i=1;i<ham.length;i++)L.push(L[i-1]+Math.hypot(ham[i][0]-ham[i-1][0],ham[i][1]-ham[i-1][1]));
  const T=L[L.length-1],pts=[];let j=0;for(let k=0;k<64;k++){const u=T*k/63;while(j<L.length-2&&L[j+1]<u)j++;const f=(u-L[j])/((L[j+1]-L[j])||1);pts.push([ham[j][0]+(ham[j+1][0]-ham[j][0])*f,ham[j][1]+(ham[j+1][1]-ham[j][1])*f]);} // equal spacing along the arc: a slowly drawn corner must not outweigh the rest
  const xs=pts.map(q=>q[0]),ys=pts.map(q=>q[1]),x0=Math.min(...xs),y0=Math.min(...ys),w=Math.max(...xs)-x0,h=Math.max(...ys)-y0;if(w<24||h<24)return null;
  const a=ham[0],b=ham[ham.length-1];if(Math.hypot(a[0]-b[0],a[1]-b[1])>.25*Math.hypot(w,h))return null; // leave it alone if it is not closed
  const cx=x0+w/2,cy=y0+h/2,p={rectangle:0,ellipse:0,diamond:0,triangle:0};
  // triangle (apex up): distance to its three sides in the box's own units
  const T3=[[.5,0],[1,1],[0,1]],kenar=(px,py,a,b)=>{const dx=b[0]-a[0],dy=b[1]-a[1],t=Math.max(0,Math.min(1,((px-a[0])*dx+(py-a[1])*dy)/(dx*dx+dy*dy)));return Math.hypot(px-a[0]-t*dx,py-a[1]-t*dy);};
  for(const[x,y]of pts){const nx=Math.abs(x-cx)/(w/2),ny=Math.abs(y-cy)/(h/2);p.rectangle+=Math.min(Math.abs(nx-1),Math.abs(ny-1));p.ellipse+=Math.abs(Math.hypot(nx,ny)-1);p.diamond+=Math.abs(nx+ny-1);
    const ux=(x-x0)/w,uy=(y-y0)/h;p.triangle+=2*Math.min(kenar(ux,uy,T3[0],T3[1]),kenar(ux,uy,T3[1],T3[2]),kenar(ux,uy,T3[2],T3[0]));}
  const tur=Object.keys(p).sort((m,n)=>p[m]-p[n])[0];return p[tur]/64<.12?{type:tur,x:x0,y:y0,width:w,height:h}:null;}
const SEKILAD={get rectangle(){return ns.TS("skDikdortgen");},get ellipse(){return ns.TS("skElips");},get diamond(){return ns.TS("skKaro");},get triangle(){return ns.TS("skUcgen");}};
function czDegisti(els,st){czKaydet(els);if(!EX.sekil||st.draggingElement||st.newElement||st.multiElement)return;EX.gor=EX.gor||new Set();
  const f=els[els.length-1];if(!f||f.type!=="freedraw"||f.isDeleted||EX.gor.has(f.id))return;EX.gor.add(f.id);
  const t=sekilTani(f.points);if(!t){const o=acikTani(f.points);if(!o)return;
    setTimeout(()=>{const [p0,p1]=o.pts,yeni=ExcalidrawLib.convertToExcalidrawElements([{type:o.type,x:f.x+p0[0],y:f.y+p0[1],width:p1[0]-p0[0],height:p1[1]-p0[1],strokeColor:f.strokeColor,strokeWidth:2,roughness:1}]);
      EX.api.updateScene({elements:EX.api.getSceneElements().filter(e=>e.id!==f.id).concat(yeni),commitToHistory:true});toast(`${ns.TS("sekilDuzeltildi")}: ${ACIKAD[o.type]} · ${ns.TS("ctrlZGeriAlir")}`);},0);return;}
  setTimeout(()=>{const sk=t.type==="triangle"?{type:"line",x:f.x+t.x,y:f.y+t.y,points:[[t.width/2,0],[t.width,t.height],[0,t.height],[t.width/2,0]],strokeColor:f.strokeColor,backgroundColor:"transparent",strokeWidth:2,roughness:1}
      :{type:t.type,x:f.x+t.x,y:f.y+t.y,width:t.width,height:t.height,strokeColor:f.strokeColor,backgroundColor:"transparent",strokeWidth:2,roughness:1};const yeni=ExcalidrawLib.convertToExcalidrawElements([sk]);
    EX.api.updateScene({elements:EX.api.getSceneElements().filter(e=>e.id!==f.id).concat(yeni),commitToHistory:true});toast(`${ns.TS("sekilDuzeltildi")}: ${SEKILAD[t.type]} · ${ns.TS("ctrlZGeriAlir")}`);},0);}
function czCiz(){EX.kok.render(React.createElement(ExcalidrawLib.Excalidraw,{excalidrawAPI:a=>{EX.api=a;czDurumImza="";setTimeout(cizimDurum,400);dosyaYukle();},onChange:czDegisti,theme:czTema(),langCode:MASA.dil()==="en"?"en":"tr-TR",
  initialData:{elements:czBaslangic(),scrollToContent:true,libraryItems:KUTUPHANE()},UIOptions:{canvasActions:{loadScene:false,saveToActiveFile:false}}}));}
async function cizimAc(){if(EX)return;EX={};$("#czAlan").innerHTML=`<p class="etiket cz-yuk">${ns.TS("cizimAraciAciliyorExcalidraw")}</p>`;
  try{window.EXCALIDRAW_ASSET_PATH=EXC;await yukleSira([["React","react.production.min.js"],["ReactDOM","react-dom.production.min.js"],["ExcalidrawLib","excalidraw.production.min.js"]].filter(([g])=>!window[g]).map(([,f])=>EXC+f));}
  catch(_){$("#czAlan").innerHTML=`<p class="cz-yuk">${ns.TS("cizimAraciAcilamadiVendor")}</p>`;EX=null;return;}
  $("#czAlan").innerHTML="";EX.sekil=$("#czSekil").getAttribute("aria-pressed")==="true";EX.kok=ReactDOM.createRoot($("#czAlan"));czCiz();}
const czHazir=()=>{if(EX&&EX.api)return true;toast(ns.TS("cizimAraciDahaYukleniyor"));return false;};
// rule-based reading: box = work (diamond = decision), arrow = dependency (a bound end or an end that falls inside a box), yellow = note
function cizimOku(els){els=els.filter(e=>!e.isDeleted);const yazi=id=>{const t=els.find(e=>e.type==="text"&&e.containerId===id);return t?t.text.replace(/\s+/g," ").trim():"";};
  const kutu=els.filter(e=>["rectangle","diamond","ellipse"].includes(e.type)),notlar=kutu.filter(e=>e.backgroundColor===NOTRENK),isler=kutu.filter(e=>e.backgroundColor!==NOTRENK);
  const icinde=p=>isler.find(k=>p[0]>=k.x-12&&p[0]<=k.x+k.width+12&&p[1]>=k.y-12&&p[1]<=k.y+k.height+12);
  const oklar=els.filter(e=>e.type==="arrow").map(o=>{const s=o.points[0],z=o.points[o.points.length-1];
    const a=(o.startBinding&&isler.find(k=>k.id===o.startBinding.elementId))||icinde([o.x+s[0],o.y+s[1]]),b=(o.endBinding&&isler.find(k=>k.id===o.endBinding.elementId))||icinde([o.x+z[0],o.y+z[1]]);
    return a&&b&&a!==b?[isler.indexOf(a),isler.indexOf(b)]:null;}).filter(Boolean);
  // free text written just under a box (within 80px, overlapping it) is that box's detail
  const serbest=els.filter(e=>e.type==="text"&&!e.containerId),alt=k=>serbest.filter(t=>t.y>=k.y+k.height-6&&t.y<=k.y+k.height+80&&t.x<k.x+k.width&&t.x+t.width>k.x).sort((a,b)=>a.y-b.y).map(t=>t.text.replace(/\s+/g," ").trim()).join(" ").slice(0,600);
  return{isler:isler.map(k=>({id:k.id,ad:yazi(k.id)||ns.TS("adsizKutu"),karar:k.type==="diamond",tip:(k.customData||{}).tip,not:alt(k)})),oklar,notlar:notlar.map(k=>yazi(k.id))};}
// els: shapes copied or dragged from the drawing onto the canvas; none = the whole drawing. yer: the drop point {as,ox,oy}
// hazir: a plan already read and approved on the "Find its meaning" screen ({r, uygula}); the same ghost path, applied at once
function cizimdenIs(els,yer,hazir){if(!els&&!hazir){if(!czHazir())return;els=EX.api.getSceneElements();}const r=hazir?hazir.r:cizimOku(els);if(!r.isler.length){toast(ns.TS("cizimdeKutuYokOnce"));return;}
  const der=r.isler.map(()=>0);for(let t=0;t<r.isler.length;t++)r.oklar.forEach(([a,b])=>{der[b]=Math.max(der[b],der[a]+1);});
  const say={},tah=ad=>{const m=trk(ad);return/kurgu|kapak|gorsel|video/.test(m)?"kurgucu":/metin|yaz|altyazi/.test(m)?"yazar":/arastir|rakip/.test(m)?"arastirmaci":null;};
  const ds=r.isler.map((x,i)=>{const sat=der[i],kol=say[sat]=(say[sat]??-1)+1;return{sekil:x.id,not:x.not,tip:x.tip&&x.tip!=="is"?x.tip:x.karar?"karar":"is",baslik:x.ad.slice(0,120),yapan:x.karar?"deniz":tah(x.ad),maliyet:0,gun:.5,bec:x.karar?"karar":"",kol:kol%2,sat:sat+Math.floor(kol/2)*.5,...(x.malzeme&&x.malzeme.length?{malzeme:x.malzeme}:{}),...(x.olcut?{olcut:x.olcut}:{})};});
  V.sohbet.push({kim:"sen",metin:ns.TS("cizimdenIsCikar")});
  const ad=hazir?hazir.ad:`Çizimi okudum: ${ds.length} kutu iş, ${r.oklar.length} ok bağımlılık oldu${r.notlar.length?`; ${r.notlar.length} sarı not iş sayılmadı, bağlam olarak okudum ("${r.notlar[0].slice(0,32)}")`:""}`;
  V.sohbet.push({kim:hazir?hazir.kim:"Kurallı yardımcı",metin:ad+"."});const lane=S.dugumler.filter(d=>d.asama===3),by=lane.length?Math.max(...lane.map(d=>d.oy??UST))+NH+70:UST;
  ds.forEach(d=>{const v=tipVeri(d.tip);Object.assign(d,{tur:v.tur,durum:"sirada",ox:(yer?yer.ox:24)+d.kol*LW,oy:(yer?yer.oy:by)+d.sat*(NH+40)});});
  V.hayalet={ad,metin:ns.TS("cizimdenIsCikar"),anc:null,as:yer?yer.as:3,ds,ks:r.oklar,ops:[],asistan:V.asistan,cizim:true,cagri:[ns.TS("kuralliYardimciCizimiBu")]};V.geriSon=null;
  if(hazir&&hazir.uygula)ns.hayaletKabul();gorunumSec("tuval");}
function tuvaldenCizim(){if(!czHazir())return;const sk=[];S.dugumler.forEach(d=>sk.push({type:d.tur==="karar"?"diamond":"rectangle",id:"t-"+d.id,x:d.x,y:d.y,width:NW,height:NH,backgroundColor:d.tur==="not"?NOTRENK:d.durum==="bitti"?"#d3f9d8":"#d0ebff",fillStyle:"solid",label:{text:d.baslik.slice(0,40)}}));
  S.kenarlar.forEach(([a,b])=>sk.push(okSk(sk.find(k=>k.id==="t-"+a),sk.find(k=>k.id==="t-"+b))));
  EX.api.updateScene({elements:ExcalidrawLib.convertToExcalidrawElements(sk)});EX.api.scrollToContent();toast(`Tuval çizime döküldü: ${S.dugumler.length} kutu, ${S.kenarlar.length} ok`);}
$("#czIs").onclick=()=>ns.anlamAc?ns.anlamAc():cizimdenIs(); // "Find its meaning" (cizim-anla.js); the rule reading stays its fallback
/* drag from the drawing onto the canvas (side by side): the shapes you drag across become ghost work where you drop
   them, and stay where they were in the drawing. Only a real move of selected shapes counts (not a selection box). */
let czSur=null;
const czUstunde=e=>{const r=ns.kap.getBoundingClientRect();return r.width>0&&e.clientX>=r.left&&e.clientX<=r.right&&e.clientY>=r.top&&e.clientY<=r.bottom;};
$("#czAlan").addEventListener("pointerdown",e=>{czSur=e.button===0&&EX&&EX.api?EX.api.getSceneElements().map(x=>Object.assign({},x)):null;},true);
addEventListener("pointermove",e=>{if(!czSur)return;ns.kap.dataset.birak=/^en/.test(document.documentElement.lang)?"Drop: it becomes suggested work":ns.TS("birakIsOnerisiOlur");ns.kap.classList.toggle("cz-birak",czUstunde(e));},true);
addEventListener("pointerup",e=>{const once=czSur;czSur=null;ns.kap.classList.remove("cz-birak");if(!once||!EX||!EX.api||!czUstunde(e))return;
  const sec=EX.api.getAppState().selectedElementIds||{},els=EX.api.getSceneElements(),eski=new Map(once.map(x=>[x.id,x]));
  const ids=new Set(els.filter(x=>sec[x.id]&&eski.has(x.id)&&(eski.get(x.id).x!==x.x||eski.get(x.id).y!==x.y)).map(x=>x.id));
  if(!ids.size)return;
  const al=els.filter(x=>ids.has(x.id)||ids.has(x.containerId));
  setTimeout(()=>EX.api.updateScene({elements:once}),0);  // after Excalidraw finishes its own drop
  const [wx,wy]=ns.dunyaNokta(e.clientX,e.clientY);let as=0;for(let i=ns.LX.length-1;i>=0;i--)if(wx>=ns.LX[i]){as=i;break;}
  cizimdenIs(al,{as,ox:Math.max(8,wx-ns.LX[as]-NW/2),oy:Math.max(64,wy-NH/2)});},true);$("#czYazi").onclick=e=>yaziKipAc(e.currentTarget);$("#czOku").onclick=yaziOku;$("#czTablo").onclick=tabloEkle;
$("#czSekil").onclick=e=>{const b=e.currentTarget,on=b.getAttribute("aria-pressed")!=="true";b.setAttribute("aria-pressed",on);b.textContent=ns.TS(on?"sekilDuzeltAcik":"sekilDuzeltKapali");if(EX)EX.sekil=on;};$("#czDok").onclick=tuvaldenCizim;
$("#czOrnek").onclick=()=>{if(!czHazir())return;EX.api.updateScene({elements:ExcalidrawLib.convertToExcalidrawElements(ornekCizim())});EX.api.scrollToContent();};
// Mermaid flowchart pasted into the drawing becomes boxes and arrows (graph/flowchart TD|LR; [] box, {} decision, () round)
function mermaidOku(t){const m=/^\s*(?:graph|flowchart)\s+(TD|TB|LR|RL|BT)\b/i.exec(t);if(!m)return null;const yon=m[1].toUpperCase(),N=new Map(),E=[];
  const dugum=s=>{const x=/^\s*([\p{L}\p{N}_-]+)\s*(?:\[\(?(.+?)\)?\]|\{(.+?)\}|\(\(?(.+?)\)?\))?\s*$/u.exec(s);if(!x)return null;const id=x[1];
    if(!N.has(id))N.set(id,{id,ad:id,tip:"rectangle"});const n=N.get(id);if(x[2])n.ad=x[2];if(x[3]){n.ad=x[3];n.tip="diamond";}if(x[4]){n.ad=x[4];n.tip="ellipse";}return id;};
  t.split(/\n|;/).slice(1).forEach(sat=>{sat=sat.replace(/%%.*$/,"").trim();if(!sat||/^(classDef|class|style|subgraph|end|linkStyle)\b/.test(sat))return;
    const p=sat.split(/\s*(?:-->|---|-\.->|==>|-\.-)\s*(?:\|([^|]*)\|\s*)?/);
    if(p.length===1){dugum(sat);return;}const ids=[];for(let i=0;i<p.length;i+=2){const id=dugum(p[i]);if(id)ids.push([id,p[i+1]]);}
    for(let i=1;i<ids.length;i++)E.push([ids[i-1][0],ids[i][0],ids[i-1][1]||""]);});
  if(!N.size)return null;const der=new Map([...N.keys()].map(k=>[k,0]));for(let k=0;k<N.size;k++)E.forEach(([a,b])=>der.set(b,Math.max(der.get(b),der.get(a)+1)));
  const say={},yatay=yon==="LR"||yon==="RL",K=[...N.values()].map(n=>{const d=der.get(n.id),s=say[d]=(say[d]??-1)+1,w=n.tip==="diamond"?190:170,h=n.tip==="diamond"?100:70;
    return{type:n.tip,id:"m-"+n.id,x:yatay?d*260:s*230,y:yatay?s*140:d*150,width:w,height:h,backgroundColor:n.tip==="diamond"?"#ffd8a8":"#d0ebff",fillStyle:"solid",label:{text:n.ad}};});
  const kb=id=>K.find(k=>k.id==="m-"+id);
  return K.concat(E.map(([a,b,etk])=>{const A=kb(a),Bn=kb(b);const o=yatay?okSk(A,Bn):{type:"arrow",x:A.x+A.width/2,y:A.y+A.height,width:Bn.x+Bn.width/2-(A.x+A.width/2),height:Bn.y-(A.y+A.height),start:{id:A.id},end:{id:Bn.id}};if(etk)o.label={text:etk};return o;}));}
function mermaidYapistir(t){const sk=mermaidOku(t);if(!sk||!czHazir())return false;const st=EX.api.getAppState(),ox=-st.scrollX+80,oy=-st.scrollY+80;
  sk.forEach(e=>{e.x+=ox;e.y+=oy;});EX.api.updateScene({elements:EX.api.getSceneElements().concat(ExcalidrawLib.convertToExcalidrawElements(sk))});EX.api.scrollToContent();
  toast(`Mermaid şeması çizime döndü: ${sk.filter(e=>e.type!=="arrow").length} kutu, ${sk.filter(e=>e.type==="arrow").length} ok`);return true;}
$("#czAlan").addEventListener("paste",e=>{const t=e.clipboardData&&e.clipboardData.getData("text/plain");if(t&&mermaidOku(t)&&mermaidYapistir(t)){e.preventDefault();e.stopPropagation();}},true);
// table template (Excalidraw's most asked missing piece): a header row and two rows, each cell a box with text
function tabloEkle(){if(!czHazir())return;const st=EX.api.getAppState(),x0=-st.scrollX+100,y0=-st.scrollY+100,W=170,H=54,sk=[];
  for(let r=0;r<3;r++)for(let c=0;c<3;c++)sk.push({type:"rectangle",x:x0+c*W,y:y0+r*H,width:W,height:H,backgroundColor:r?"transparent":"#e9ecef",fillStyle:"solid",strokeWidth:1,roughness:0,label:{text:r?"":`Sütun ${c+1}`}});
  EX.api.updateScene({elements:EX.api.getSceneElements().concat(ExcalidrawLib.convertToExcalidrawElements(sk))});toast(ns.TS("tabloEklendi3Sutun"));}
// a pen draws and a finger pans (Excalidraw's pen mode), switched on by itself the first time a pen touches the drawing
$("#czAlan").addEventListener("pointerdown",e=>{if(e.pointerType==="pen"&&EX&&EX.api&&!EX.api.getAppState().penMode){EX.api.updateScene({appState:{penMode:true}});toast(ns.TS("kalemAlgilandiKalemCizer"));}},true);
// open strokes: a nearly straight one becomes a clean line; a straight shaft with a short hook at the end becomes an arrow
function acikTani(ham){if(!ham||ham.length<6)return null;const a=ham[0],b=ham[ham.length-1],L=Math.hypot(b[0]-a[0],b[1]-a[1]);
  const uz=(p,s,e)=>{const dx=e[0]-s[0],dy=e[1]-s[1],n=Math.hypot(dx,dy)||1;return Math.abs((p[0]-s[0])*dy-(p[1]-s[1])*dx)/n;};
  if(L>=40&&ham.every(p=>uz(p,a,b)<=Math.max(4,.05*L)))return{type:"line",pts:[a,b]};
  // the tip = the point farthest from the start; before it a straight shaft, after it a short return (the arrow head)
  let ti=0,td=0;ham.forEach((p,i)=>{const d=Math.hypot(p[0]-a[0],p[1]-a[1]);if(d>td){td=d;ti=i;}});const tip=ham[ti],kuyruk=ham.slice(ti);
  if(td<60||ti<4||kuyruk.length<3)return null;
  const govde=ham.slice(0,ti+1).every(p=>uz(p,a,tip)<=Math.max(5,.06*td)),geri=Math.max(...kuyruk.map(p=>Math.hypot(p[0]-tip[0],p[1]-tip[1])));
  return govde&&geri>=.08*td&&geri<=.45*td?{type:"arrow",pts:[a,tip]}:null;}
const ACIKAD={get line(){return ns.TS("skCizgi");},get arrow(){return ns.TS("skOk");}};
// handwriting, layer 1: in "write" mode a pen (or a click) opens a real text box there, so the system's own handwriting
// (iPad Scribble, S Pen, Windows Ink) writes into it; Enter puts the text on the drawing
let yaziKip=false;
function yaziKipAc(b){yaziKip=!yaziKip;b.setAttribute("aria-pressed",yaziKip);b.classList.toggle("on",yaziKip);b.title=(yaziKip?ns.TS("elYazisiAcik2"):ns.TS("elYazisiKapali2"))+": kalemle dokununca yazı kutusu açılır";toast(yaziKip?ns.TS("elYazisiAcikKalemle"):ns.TS("elYazisiKapali2"));}
function yaziKutusu(cx,cy){const st=EX.api.getAppState(),z=st.zoom.value,r=$("#czAlan").getBoundingClientRect(),x=(cx-r.left)/z-st.scrollX,y=(cy-r.top)/z-st.scrollY;
  const t=document.createElement("textarea");t.className="el-yazi";t.setAttribute("aria-label",ns.TS("elYazisi"));t.placeholder="Yaz ya da kalemle yaz…";t.style.left=cx+"px";t.style.top=cy+"px";KOK.appendChild(t);setTimeout(()=>t.focus(),0);
  const bitir=ok=>{const v=t.value.trim();t.remove();if(!ok||!v)return;EX.api.updateScene({elements:EX.api.getSceneElements().concat(ExcalidrawLib.convertToExcalidrawElements([{type:"text",x,y,text:v,fontSize:20}]))});toast(ns.TS("yaziCizimeEklendi"));};
  t.addEventListener("keydown",e=>{if(e.key==="Enter"&&!e.shiftKey){e.preventDefault();bitir(true);}if(e.key==="Escape")bitir(false);});t.addEventListener("blur",()=>bitir(true));}
$("#czAlan").addEventListener("pointerdown",e=>{if(!yaziKip||!EX||!EX.api||e.target.closest(".App-toolbar,.Island,button"))return;if(e.pointerType==="touch")return; // a finger still pans
  e.preventDefault();e.stopPropagation();yaziKutusu(e.clientX,e.clientY);},true);
// eraser tip of a pen = eraser while it touches
let silgiOnce=null;
$("#czAlan").addEventListener("pointerdown",e=>{if(e.pointerType==="pen"&&(e.button===5||(e.buttons&32))&&EX&&EX.api){silgiOnce=EX.api.getAppState().activeTool.type;EX.api.setActiveTool({type:"eraser"});}},true);
$("#czAlan").addEventListener("pointerup",()=>{if(silgiOnce&&EX&&EX.api){EX.api.setActiveTool({type:silgiOnce});silgiOnce=null;}},true);
// handwriting, layer 2: the strokes as a picture go to the chosen LOCAL model only; its reading comes back as a ghost text
async function yaziOku(){if(!czHazir())return;const sec=EX.api.getAppState().selectedElementIds||{},els=EX.api.getSceneElements().filter(e=>!e.isDeleted&&e.type==="freedraw"&&(!Object.keys(sec).length||sec[e.id]));
  if(!els.length){toast(ns.TS("onceKalemleYazilmisBir"));return;}
  const a=ns.asistanSecili?ns.asistanSecili():null;if(!a||!a.yerel||!a.uc){toast(ns.TS("elYazisiniYalnizBu"));return;}
  const blob=await ExcalidrawLib.exportToBlob({elements:els,mimeType:"image/png",appState:{exportBackground:true,viewBackgroundColor:"#ffffff"},files:null}),img=await new Promise(r=>{const f=new FileReader();f.onload=()=>r(f.result);f.readAsDataURL(blob);});
  const j=await ns.istek("/api/v2/canvas/handwriting",{proje:ns.PID(),asistan:{tip:"yerel",uc:a.uc,model:a.model||""},gorsel:img});
  if(!j||!j.ok){toast((j&&j.mesaj)||ns.TS("okunamadi"));return;}const x=Math.min(...els.map(e=>e.x)),y=Math.max(...els.map(e=>e.y+e.height))+16;
  EX.api.updateScene({elements:EX.api.getSceneElements().concat(ExcalidrawLib.convertToExcalidrawElements([{type:"text",x,y,text:j.metin,fontSize:18,strokeColor:"#7048e8",opacity:60,customData:{hayalet:true}}]))});
  toast(ns.TS("asistaninOkuduguMetinMor"));}
// library: work-type items (Excalidraw library); dragged onto the drawing, "Make work from the drawing" makes them that kind of work
const KUTUPHANE=()=>[["is",ns.TS("is"),"#d0ebff","rectangle"],["karar","Karar","#ffd8a8","diamond"],["kanit","Kaynak","#d3f9d8","rectangle"],["butce",ns.TS("onayKapisi"),"#fff3bf","rectangle"]].map(([tip,ad,bg,type],i)=>({id:"rota-"+tip,status:"published",created:1,
  elements:ExcalidrawLib.convertToExcalidrawElements([{type,id:"lib-"+tip,x:0,y:0,width:type==="diamond"?190:170,height:type==="diamond"?100:70,backgroundColor:bg,fillStyle:"solid",label:{text:ad},customData:{tip}}])}));
$("#czNot").onclick=()=>{if(!czHazir())return;const st=EX.api.getAppState(),x=-st.scrollX+120,y=-st.scrollY+80;
  EX.api.updateScene({elements:EX.api.getSceneElements().concat(ExcalidrawLib.convertToExcalidrawElements([{type:"rectangle",x,y,width:180,height:80,backgroundColor:NOTRENK,fillStyle:"solid",label:{text:"Not: yaz…"}}]))});toast(ns.TS("yapiskanNotEklendiIs"));};
$("#czDavet").onclick=()=>{const k=$("#czDavetKut");k.innerHTML=k.innerHTML?"":`<div class="cz-davet"><b>${ns.TS("davetEkipKatmaniylaAcilir")}</b> Bu çizim şu an yalnız bu projede kayıtlı ve bu bilgisayarda. Ekip arkadaşını davet edince parolalı, süreli bir oda açılır; davetli uçtan uca şifreli bağlantıyla katılır, sunucu yalnız şifreli baytı görür. Hiçbir şey gönderilmedi. Üründe: davet e-postayla ve süreli, sen çıkarınca bağlantı kapanır.</div>`;};
new MutationObserver(()=>{if(EX&&EX.kok)czCiz();}).observe(document.documentElement,{attributes:true,attributeFilter:["data-tema"]});
// project switch: the open project's drawing (or the sample drawing for the sample flow, empty for a new project)
function cizimYukle(veri,yeni,dosya){CZ=Array.isArray(veri)?veri:null;const D=dosya&&typeof dosya==="object"?dosya:{};CZD=yeni?{...D}:{...CZD,...D};if(!yeni)return;czImza=0;if(EX&&EX.api){EX.api.updateScene({elements:czBaslangic()});EX.api.scrollToContent();czImza=ExcalidrawLib.getSceneVersion(EX.api.getSceneElements());dosyaYukle();}}

// two-way links: a box that became a work card remembers it (customData.is), the card counts its shapes
const czEls=()=>EX&&EX.api?EX.api.getSceneElements():(CZ||[]);
const YESIL="#b2f2bb";
// "Show in drawing": scroll the drawing to the work's shapes, select them and blink them three times
function cizimGoster(id,n=0){if(!EX||!EX.api){if(n<30)setTimeout(()=>cizimGoster(id,n+1),150);return;}
  const els=EX.api.getSceneElements().filter(e=>!e.isDeleted&&e.customData&&e.customData.is===id);if(!els.length)return toast(ns.TS("buIsinCizimdekiKutusu"));
  EX.api.scrollToContent(els,{animate:true});EX.api.updateScene({appState:{selectedElementIds:Object.fromEntries(els.map(e=>[e.id,true]))}});
  const ids=new Set(els.map(e=>e.id)),renk=new Map(els.map(e=>[e.id,e.strokeColor]));let k=0;
  const yak=()=>{const on=k%2===0;EX.api.updateScene({elements:EX.api.getSceneElements().map(e=>ids.has(e.id)?Object.assign({},e,{strokeColor:on?"#0ca678":renk.get(e.id),version:e.version+1,versionNonce:Math.floor(Math.random()*2**31)}):e)});if(++k<6)setTimeout(yak,260);};yak();}
// a linked shape turns green when its work is done, and gets its own colour back if the work reopens
let czDurumImza="";
function cizimDurum(){if(!EX||!EX.api)return;const bitti=new Set(S.dugumler.filter(d=>d.durum==="bitti").map(d=>d.id)),els=EX.api.getSceneElements();
  const imza=els.filter(e=>e.customData&&e.customData.is).map(e=>e.id+(bitti.has(e.customData.is)?1:0)).join();if(imza===czDurumImza)return;czDurumImza=imza;
  let degisti=false;const yeni=els.map(e=>{const c=e.customData;if(!c||!c.is||e.isDeleted)return e;const b=bitti.has(c.is);
    if(b&&!c.yesil){degisti=true;return Object.assign({},e,{backgroundColor:YESIL,fillStyle:"solid",customData:Object.assign({},c,{yesil:true,renk0:e.backgroundColor,dolgu0:e.fillStyle}),version:e.version+1,versionNonce:Math.floor(Math.random()*2**31)});}
    if(!b&&c.yesil){degisti=true;const{yesil,renk0,dolgu0,...geri}=c;return Object.assign({},e,{backgroundColor:renk0||"transparent",fillStyle:dolgu0||"solid",customData:geri,version:e.version+1,versionNonce:Math.floor(Math.random()*2**31)});}
    return e;});if(degisti)EX.api.updateScene({elements:yeni});}
function cizimBagli(id){return czEls().filter(e=>!e.isDeleted&&e.customData&&e.customData.is===id).length;}
function cizimBagla(sekilId,isId){if(EX&&EX.api){EX.api.updateScene({elements:EX.api.getSceneElements().map(e=>e.id===sekilId?Object.assign({},e,{customData:Object.assign({},e.customData,{is:isId}),version:e.version+1,versionNonce:Math.floor(Math.random()*2**31)}):e)});}
  else if(CZ){CZ=CZ.map(e=>e.id===sekilId?Object.assign({},e,{customData:Object.assign({},e.customData,{is:isId})}):e);parcaKaydet("cizim",CZ);}}
return {cizimGoster,cizimDurum,cizimdenIs,acikTani,yaziKutusu,tabloEkle,mermaidOku,mermaidYapistir,cizimBagli,cizimBagla,cizimAc,cizimYukle,cizimOku,sekilTani,EXget:()=>EX,cizimTema:()=>{if(EX&&EX.kok)czCiz();}};
});
