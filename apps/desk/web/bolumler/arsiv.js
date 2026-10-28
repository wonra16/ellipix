/* Ellipix · ARŞİV · eski sekmeler burada okunur, hiçbir kayıt silinmez: Sorular (cevapla / değiştir), İşlerim (eski görevler: yaptım, durum, not),
   Yaptıklarımız (başarılar + biten işler), Toplantı odası. */
sozlukEkle({
en:{ b_arsiv:'Archive', n_arsiv:'<b>Older views, nothing deleted.</b> New work now lives in Projects steps, decisions in Work proposals, tools in Knowledge.',
  ar_sorular:'Questions', ar_isler:'My tasks', ar_yaptik:'What we did', ar_toplanti:'Meeting room',
  soruYok:'No questions waiting.', cevapPh:'Write your own answer if you like…', cevapKaydet:'Save answer', cevaplananlar:n=>`Answered (${n})`, degistir:'Change', cevapKaydedildi:'Answer saved.',
  gecikmis:'Overdue', buHafta:'This week', sonra:'Later', raf:n=>`Shelved (${n})`, hepsiBitti:'All tasks done.', yapildi:'Done', notlar:n=>`Notes (${n})`, notYaz:'Write note / result', notPh:'What happened? Result, answer or where you got stuck.',
  d_bos:'To do', d_devam:'In progress', d_takildim:'Stuck', basarilar:'Achievements', bitenler:'Finished jobs', gonderiAc:'Open post ↗', metniKopyala:'Copy text', gunGecti:n=>`${n} days late`, bugun:'Today', yarin:'Tomorrow', gunKaldi:n=>`${n} days left`
},
tr:{ b_arsiv:'Arşiv', n_arsiv:'<b>Eski görünümler, hiçbir şey silinmedi.</b> Yeni işler artık Projeler adımlarında, kararlar İş önerilerinde, araçlar Bilgi\'de.',
  ar_sorular:'Sorular', ar_isler:'İşlerim', ar_yaptik:'Yaptıklarımız', ar_toplanti:'Toplantı odası',
  soruYok:'Bekleyen soru yok.', cevapPh:'İstersen kendi cevabını yaz…', cevapKaydet:'Cevabı kaydet', cevaplananlar:n=>`Cevaplananlar (${n})`, degistir:'Değiştir', cevapKaydedildi:'Cevabın kaydedildi.',
  gecikmis:'Gecikmiş', buHafta:'Bu hafta', sonra:'Sonra', raf:n=>`Rafa kalkanlar (${n})`, hepsiBitti:'Bütün işler bitti. Helal.', yapildi:'Yapıldı', notlar:n=>`Notlar (${n})`, notYaz:'Not / sonuç yaz', notPh:'Ne oldu? Sonucu, cevabı ya da takıldığın yeri yaz.',
  d_bos:'Yapılacak', d_devam:'Devam ediyor', d_takildim:'Takıldım', basarilar:'Başarılar', bitenler:'Biten işler', gonderiAc:'Gönderiyi aç ↗', metniKopyala:'Metni kopyala', gunGecti:n=>`${n} gün geçti`, bugun:'Bugün', yarin:'Yarın', gunKaldi:n=>`${n} gün kaldı`
}});
(() => {
const notAcik = new Set();
function sorular(){
  const S = V.sorular||[], bek = S.filter(s=>s.durum!=='cevaplandi'), cev = S.filter(s=>s.durum==='cevaplandi').reverse();
  return `<div style="display:flex;flex-direction:column;gap:16px">${bek.map(s=>`<div class="panel" data-soru="${esc(s.id)}"><div style="font-size:var(--t-6);font-weight:600">${esc(s.soru)}</div><div class="soluk" style="margin-top:4px">${esc(s.neden||'')}</div>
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
  alt: [['sorular','ar_sorular'],['isler','ar_isler'],['yaptik','ar_yaptik'],['toplanti','ar_toplanti']],
  gizli: ['toplanti'],  // Tur 23: an empty meeting room is not a view (SORUNLAR #9); its address still opens
  rozet: () => (V.sorular||[]).filter(s=>s.durum!=='cevaplandi').length,
  sayac: k => k==='sorular' ? (V.sorular||[]).filter(s=>s.durum!=='cevaplandi').length : k==='isler' ? (V.gorevler||[]).filter(g=>!g.yapildi).length : 0,
  ciz(a){ return bolumBas('arsiv') + ({sorular, isler, yaptik, toplanti:()=> A.klasik === false ? `<div class="panel">${T('betadaYok')}</div>` : `<iframe class="gomulu" src="/toplanti" title="${esc(T('ar_toplanti'))}"></iframe>`}[a] || sorular)(); },
  async tikla(e, t){
    const d = t.dataset;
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
