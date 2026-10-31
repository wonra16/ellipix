/* Ellipix · ARCHIVE · the old tabs are read here, no record is ever deleted: Questions (answer / change), My tasks (old tasks: I did it, status, note),
   What we did (successes + finished work), Meeting room. */
sozlukEkle({
en:{ b_arsiv:'Archive', n_arsiv:'<b>Older views, nothing deleted.</b> New work now lives in Projects steps, decisions in Work proposals, tools in Knowledge.',
  ar_projects:'Projects', ar_projectNone:'No closed or archived project.', ar_projectOpen:'Open', ar_projectSub:'Closed and archived projects. Open one to read it or reopen it.',
  ar_sorular:'Questions', ar_isler:'My tasks', ar_yaptik:'What we did', ar_toplanti:'Meeting room',
  bo_what:'What it does', bo_price:{free:'Free', paid:'Paid', not_checked:'Price: not checked'}, bo_evidence:'Evidence', bo_noEvidence:'nobody checked it yet', bo_single:'One click: the security check runs first, then you add it.', bo_yourself:n=>`You need to start this one yourself first. ${n}`, bo_connect:'Connect', bo_none:'Not needed', bo_step:'For',
  soruYok:'No questions waiting.', cevapPh:'Write your own answer if you like…', cevapKaydet:'Save answer', cevaplananlar:n=>`Answered (${n})`, degistir:'Change', cevapKaydedildi:'Answer saved.',
  gecikmis:'Overdue', buHafta:'This week', sonra:'Later', raf:n=>`Shelved (${n})`, hepsiBitti:'No tasks waiting.', yapildi:'Done', notlar:n=>`Notes (${n})`, notYaz:'Write note / result', notPh:'What happened? Result, answer or where you got stuck.',
  d_bos:'To do', d_devam:'In progress', d_takildim:'Stuck', basarilar:'Achievements', bitenler:'Finished jobs', gonderiAc:'Open post ↗', metniKopyala:'Copy text', gunGecti:n=>`${n} days late`, bugun:'Today', yarin:'Tomorrow', gunKaldi:n=>`${n} days left`
},
tr:{ b_arsiv:'Arşiv', n_arsiv:'<b>Eski görünümler, hiçbir şey silinmedi.</b> Yeni işler artık Projeler adımlarında, kararlar İş önerilerinde, araçlar Bilgi\'de.',
  ar_projects:'Projeler', 
  ar_sorular:'Sorular', ar_isler:'İşlerim', ar_yaptik:'Yaptıklarımız', ar_toplanti:'Toplantı odası',
  bo_what:'Ne yapar', bo_none:'Gerek yok', 
  soruYok:'Bekleyen soru yok.', cevapPh:'İstersen kendi cevabını yaz…', cevapKaydet:'Cevabı kaydet', cevaplananlar:n=>`Cevaplananlar (${n})`, degistir:'Değiştir', cevapKaydedildi:'Cevabın kaydedildi.',
  gecikmis:'Gecikmiş', buHafta:'Bu hafta', sonra:'Sonra', raf:n=>`Rafa kalkanlar (${n})`, hepsiBitti:'Bekleyen işin yok.', yapildi:'Yapıldı', notlar:n=>`Notlar (${n})`, notYaz:'Not / sonuç yaz', notPh:'Ne oldu? Sonucu, cevabı ya da takıldığın yeri yaz.',
  d_bos:'Yapılacak', d_devam:'Devam ediyor', d_takildim:'Takıldım', basarilar:'Başarılar', bitenler:'Biten işler', gonderiAc:'Gönderiyi aç ↗', metniKopyala:'Metni kopyala', gunGecti:n=>`${n} gün geçti`, bugun:'Bugün', yarin:'Yarın', gunKaldi:n=>`${n} gün kaldı`
}});
(() => {
const notAcik = new Set();
// 28 Oct: a project closed with "Finish the work" lands here too (it was only under Projects' Archive filter)
const KAPALI = ['arsiv','tuttu','tutmadi'];
function projeler(){
  const L = (V.projeler||[]).filter(p=>KAPALI.includes(p.durum)).sort((a,b)=>String((b.sonlandirma||{}).tarih||b.sonuc_tarih||b.baslangic||'').localeCompare(String((a.sonlandirma||{}).tarih||a.sonuc_tarih||a.baslangic||'')));
  return `<div class="soluk" style="margin-bottom:12px">${T('ar_projectSub')}</div>` + (L.length ? `<div class="liste">${L.map(p=>`<div class="satir iki"><div><div class="baslik">${esc(p.ad)}</div><div class="alt">${esc(T('pf_'+p.durum))}${(p.sonlandirma||{}).tarih?' · '+guzelTarih(p.sonlandirma.tarih):''}${(p.sonlandirma||{}).not?' · '+esc(kisalt(p.sonlandirma.not,90)):''}</div></div><div class="sag"><button class="cip kucuk" data-arproje="${esc(p.id)}">${T('ar_projectOpen')} →</button></div></div>`).join('')}</div>` : `<div class="bos">${T('ar_projectNone')}</div>`);
}
/* owner 28 Oct: the agent's "connect this tool?" (connection_propose): what it does, price, evidence, how it starts;
   Connect saves the answer (the agent wakes) and opens the same security check with the card's start filled in */
const proposalOf = s => s.connection_proposal || s['baglanti_oneri'];  // the old name, stored before Tur 25
window.oneriKart = s => { const b = proposalOf(s); if(!b) return '';
  const satir = (k, v) => v ? `<div class="alt"><b>${esc(k)}:</b> ${esc(v)}</div>` : '';
  return `<div class="bo-kart" data-rota="baglanti-oneri">${satir(T('bo_what'), b.ne)}${satir(T('bo_step'), b.adim)}<div class="dugmeler" style="margin:4px 0"><span class="cip kucuk durgun">${esc((T('bo_price') || {})[b.ucret] || b.ucret)}</span><span class="cip kucuk durgun">${esc(T('bo_evidence'))}: ${esc(b.kanit || T('bo_noEvidence'))}</span>${b.link ? `<a class="cip kucuk" href="${esc(b.link)}" target="_blank" rel="noopener noreferrer">${esc(b.ad)} ↗</a>` : ''}</div>${satir(T('bo_evidence'), b.kanit_notu)}<div class="soluk" style="font-size:var(--t-3)">${esc(b.calistir && (b.calistir.komut || b.calistir.uc) ? T('bo_single') : T('bo_yourself', b.nasil || ''))}</div></div>`; };
window.proposalAnswer = async (sid, bagla) => { const s = (V.sorular || []).find(x => x.id === sid); if(!s) return;
  if(!(await kaydet('sorular', sid, {cevap: s.secenekler[bagla ? 0 : 1], cevap_tarih: bugunStr(), durum: 'cevaplandi'}))) return;
  tost(T('cevapKaydedildi')); await tazele(true); if(bagla && window.proposalConnect) window.proposalConnect([proposalOf(s)]); };
function sorular(){
  // an agent's reason in another language is not the person's to read (the desk has no translator for it here)
  const yabanci = s => A.dil === 'tr' && !/[çğıöşüÇĞİÖŞÜ]/.test(s) && /\b(the|needs|and|for|with|this|should)\b/i.test(s);
  const S = (V.sorular||[]).map(s => s.neden && yabanci(s.neden) ? {...s, neden:''} : s), bek = S.filter(s=>s.durum!=='cevaplandi'), cev = S.filter(s=>s.durum==='cevaplandi').reverse();
  return `<div style="display:flex;flex-direction:column;gap:16px">${bek.map(s=> proposalOf(s) ? `<div class="panel" data-soru="${esc(s.id)}"><div style="font-size:var(--t-6);font-weight:600">${esc(s.soru)}</div><div class="soluk" style="margin-top:4px">${esc(s.neden||'')}</div>${window.oneriKart(s)}<div class="dugmeler"><button class="dug kucuk" data-bocevap="${esc(s.id)}" data-bagla="1">${T('bo_connect')}</button><button class="dug ikinci kucuk" data-bocevap="${esc(s.id)}" data-bagla="">${T('bo_none')}</button></div></div>` : `<div class="panel" data-soru="${esc(s.id)}"><div style="font-size:var(--t-6);font-weight:600">${esc(s.soru)}</div><div class="soluk" style="margin-top:4px">${esc(s.neden||'')}</div>
      ${s.devam_secenek&&s.durum!=='cevaplandi'?`<div class="soluk" data-soru-devam>${esc(T('soruDevam', s.devam_secenek))}</div>`:''}
      ${(s.secenekler||[]).length?`<div class="dugmeler">${s.secenekler.map(o=>`<button class="cip" data-secenek="${esc(o)}" data-sid="${esc(s.id)}">${esc(o)}</button>`).join('')}</div>`:''}
      <textarea id="c-${esc(s.id)}" rows="2" placeholder="${esc(T('cevapPh'))}" style="margin-top:10px"></textarea><div class="dugmeler"><button class="dug kucuk" data-cevap="${esc(s.id)}">${T('cevapKaydet')}</button></div></div>`).join('') || `<div class="bos">${T('soruYok')}</div>`}</div>
    <details style="margin-top:20px" ${bek.length?'':'open'}><summary class="b-kucuk">${T('cevaplananlar', cev.length)}</summary><div class="liste" style="margin-top:10px">${cev.map(s=>`<div class="satir iki"><div><div class="baslik">${esc(s.soru)}</div><div class="not-kutu" style="margin-top:6px">${esc(s.cevap)}</div><div class="etiket" style="margin-top:4px">${s.cevap_tarih?guzelTarih(s.cevap_tarih):''}</div></div><button class="cip kucuk" data-yeniden="${esc(s.id)}">${T('degistir')}</button></div>`).join('')}</div></details>`;
}
const tarihCip = (t, bitti) => { if(!t || bitti) return ''; const f = gunFark(t); return f<0?`<span class="cip kucuk durgun kir-c">${T('gunGecti', -f)}</span>`:f===0?`<span class="cip kucuk durgun kir-c">${T('bugun')}</span>`:f===1?`<span class="cip kucuk durgun sari-c">${T('yarin')}</span>`:f<=7?`<span class="cip kucuk durgun sari-c">${T('gunKaldi', f)}</span>`:`<span class="cip kucuk durgun">${guzelTarih(t)}</span>`; };
function gorev(g){
  const ac = notAcik.has(g.id), gid = esc(g.id);
  return `<div class="satir" style="${g.yapildi?'opacity:.6':''}"><button class="tik-yuvarlak ${g.yapildi?'on':''}" data-gtik="${gid}" aria-label="done"><svg viewBox="0 0 24 24"><path d="M5 12l5 5 9-10"/></svg></button>
    <div><div class="baslik">${esc(g.baslik)}</div>${g.aciklama?`<div class="alt">${esc(g.aciklama)}</div>`:''}
      <div class="dugmeler" style="margin-top:6px"><span class="cip kucuk durgun">${esc(g.kategori||'')}</span>${tarihCip(g.son_tarih, g.yapildi)}${g.is_durumu==='takildim'&&!g.yapildi?`<span class="cip kucuk durgun kir-c">${T('d_takildim')}</span>`:''}</div>
      ${ac?`${!g.yapildi?`<div class="dugmeler">${[['','d_bos'],['devam','d_devam'],['takildim','d_takildim']].map(([k,a])=>`<button class="cip kucuk ${(g.is_durumu||'')===k?'on':''}" data-isdurum="${gid}" data-deger="${k}">${T(a)}</button>`).join('')}</div>`:''}${balonlar(g.notlar)}<textarea id="gn-${gid}" rows="2" placeholder="${esc(T('notPh'))}" style="margin-top:8px"></textarea><div class="dugmeler"><button class="dug kucuk" data-gnot="${gid}">${T('kaydet')}</button></div>`:''}</div>
    <div class="sag">${g.link?`<a class="cip kucuk" href="${esc(g.link)}" target="_blank" rel="noopener">${T('gonderiAc')}</a>`:''}${g.kopyala&&!g.yapildi?`<button class="cip kucuk" data-kopyala="${esc(g.aciklama||'')}">${T('metniKopyala')}</button>`:''}<button class="cip kucuk" data-gnotac="${gid}">${ac?T('kapat'):(g.notlar||[]).length?T('notlar', g.notlar.length):T('notYaz')}</button></div></div>`;
}
function isler(){
  const G = V.gorevler||[], acik = G.filter(g=>!g.yapildi).sort((a,b)=>((a.son_tarih?gunFark(a.son_tarih):999)-(b.son_tarih?gunFark(b.son_tarih):999))||((a.oncelik||0)-(b.oncelik||0)));
  const gec = acik.filter(g=>g.son_tarih && gunFark(g.son_tarih)<0), haf = acik.filter(g=>g.son_tarih && gunFark(g.son_tarih)>=0 && gunFark(g.son_tarih)<=7), son = acik.filter(g=>!g.son_tarih || gunFark(g.son_tarih)>7);
  const raf = G.filter(g=>g.yapildi).sort((a,b)=>String(b.yapildi_tarih||'').localeCompare(a.yapildi_tarih||''));
  const grup = (ad, l) => l.length ? `<div class="blok-bas" style="margin-top:20px"><h2 class="b-kucuk">${ad} <span class="kir">${l.length}</span></h2></div><div class="liste">${l.map(gorev).join('')}</div>` : '';
  return (acik.length ? grup(T('gecikmis'), gec) + grup(T('buHafta'), haf) + grup(T('sonra'), son) : `<div class="bos">${T('hepsiBitti')}</div>`)
    + `<details style="margin-top:24px"><summary class="b-kucuk">${T('raf', raf.length)}</summary><div class="liste" style="margin-top:10px">${raf.map(gorev).join('')}</div></details>`;
}
function yaptik(){
  const bas = [...(V.basarilar||[])].sort((a,b)=>String(b.tarih).localeCompare(a.tarih));
  const ol = [...(V.isler||[]).map(i=>({tarih:i.tarih, baslik:i.baslik, alt:i.alan})), ...(V.gorevler||[]).filter(g=>g.yapildi).map(g=>({tarih:g.yapildi_tarih||'', baslik:g.baslik, alt:g.kategori}))].sort((a,b)=>String(b.tarih).localeCompare(a.tarih));
  return `<div class="iki"><div class="panel"><div class="b-orta">${T('basarilar')} <span class="kir">${bas.length}</span></div>${bas.map(b=>`<div class="sol-cizgi an-c" style="margin-top:10px"><div class="etiket">${guzelTarih(b.tarih)}</div><b>${esc(b.baslik)}</b>${b.not?`<div class="soluk" style="font-size:var(--t-4)">${esc(b.not)}</div>`:''}</div>`).join('')}</div>
    <div class="panel"><div class="b-orta">${T('bitenler')} <span class="kir">${ol.length}</span></div>${ol.map(o=>`<div class="sol-cizgi" style="margin-top:10px"><div class="etiket">${guzelTarih(o.tarih)} · ${esc(o.alt||'')}</div><b>${esc(o.baslik)}</b></div>`).join('')}</div></div>`;
}
BOLUM.arsiv = {
  alt: [['projeler','ar_projects'],['sorular','ar_sorular'],['isler','ar_isler'],['yaptik','ar_yaptik'],['toplanti','ar_toplanti']],
  gizli: ['toplanti'],  // Tur 23: an empty meeting room is not a view (SORUNLAR #9); its address still opens
  rozet: () => (V.sorular||[]).filter(s=>s.durum!=='cevaplandi').length,
  sayac: k => k==='projeler' ? (V.projeler||[]).filter(p=>KAPALI.includes(p.durum)).length : k==='sorular' ? (V.sorular||[]).filter(s=>s.durum!=='cevaplandi').length : k==='isler' ? (V.gorevler||[]).filter(g=>!g.yapildi).length : 0,
  ciz(a){ return bolumBas('arsiv') + ({projeler, sorular, isler, yaptik, toplanti:()=> A.klasik === false ? `<div class="panel">${T('betadaYok')}</div>` : `<iframe class="gomulu" src="/toplanti" title="${esc(T('ar_toplanti'))}"></iframe>`}[a] || sorular)(); },
  async tikla(e, t){
    const d = t.dataset;
    if(d.arproje) return window.tuvalAc ? window.tuvalAc(d.arproje) : (window.projeOdak = d.arproje, git('projeler'));  // the same door as the menu's project rows
    if(d.bocevap) return window.proposalAnswer(d.bocevap, !!d.bagla);
    if(d.secenek){ const ta = document.getElementById('c-'+d.sid); if(ta) ta.value = d.secenek; t.parentElement.querySelectorAll('.cip').forEach(b=>b.classList.toggle('on', b===t)); return; }
    if(d.cevap){ const v = ((document.getElementById('c-'+d.cevap)||{}).value||'').trim(); if(!v) return; if(await kaydet('sorular', d.cevap, {cevap:v, cevap_tarih:bugunStr(), durum:'cevaplandi'})){ tost(T('cevapKaydedildi')); await tazele(true); } return; }
    if(d.yeniden){ if(await kaydet('sorular', d.yeniden, {durum:'bekliyor'})) await tazele(true); return; }
    if(d.gtik){ const g = (V.gorevler||[]).find(x=>x.id===d.gtik), y = !g.yapildi; if(await kaydet('gorevler', g.id, {yapildi:y, yapildi_tarih: y ? bugunStr() : ''})){ tost(T('kaydedildi')); await tazele(true); } return; }
    if(d.gnotac){ notAcik.has(d.gnotac) ? notAcik.delete(d.gnotac) : notAcik.add(d.gnotac); return ciz(); }
    if(d.isdurum){ if(await kaydet('gorevler', d.isdurum, {is_durumu:d.deger})){ tost(T('kaydedildi')); ciz(); } return; }
    if(d.gnot){ const m = ((document.getElementById('gn-'+d.gnot)||{}).value||'').trim(); if(!m) return; try{ await post('/api/not', {liste:'gorevler', id:d.gnot, metin:m, ekler:[]}); tost(T('kaydedildi')); await tazele(true); }catch(_){ tost(T('hata')); } }
  }
};
})();
