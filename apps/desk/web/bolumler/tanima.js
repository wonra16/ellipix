/* Ellipix · How I know you (#271 S3, S5, S6): the person card the agent reads at the start of every session.
   Card, waiting proposals ("this is how I got to know you, add it to your card?"), recent corrections and the growth
   line. Only the person adds, edits, forgets or keeps a line; the agent only proposes. Nothing is deleted: a forgotten
   or edited line goes to the card archive. Every number comes from the memory folder; no data, no line.
   API: GET /api/v2/person-card · POST /api/v2/person-card {islem, ...} (pano_core/kisi_karti.py). */
sozlukEkle({
en:{ b_tanima:'How I know you', n_tanima:'<b>The card your agent reads at the start of every session.</b> It stays on this computer. Your agent only suggests; every line is your yes.',
  kk_buyume:(g,d,l)=>`Knows you for ${g} day${g===1?'':'s'} · ${d} correction${d===1?'':'s'} · ${l} lesson${l===1?'':'s'}`,
  kk_oneriBas:'This is how I got to know you. Add it to your card?', kk_ekle:'Add to my card', kk_hayir:'No', kk_neden:'Why',
  kk_tur:{correction:'from your corrections', lesson:'a lesson that repeated', agent:'your agent noticed'}, kk_tekrar:n=>`${n} times`,
  kk_kart:'Your card', kk_harf:(n,m)=>`${n} / ${m} characters · one screen at most`, kk_bosAlan:n=>`${n} field${n===1?'':'s'} still empty`,
  kk_duzelt:'Edit', kk_doldur:'Fill in', kk_unut:'Forget', kk_kaydet:'Save', kk_vazgec:'Cancel', kk_eski:'old?', kk_eskiNot:'Your agent thinks this may be out of date.', kk_dogru:'Still true',
  kk_ogrenilen:'Learned', kk_yok:'You have no card yet.', kk_yokNasil:'Tell your agent “get to know me”. A 10-minute chat fills the card and you confirm every line.',
  kk_duzeltmeler:'Recent corrections', kk_duzeltmeYok:'No corrections yet. When you tell your agent “no, that is wrong”, it keeps the sentence here and learns from it.',
  kk_radar:'How Radar knows you', kk_radarA:'Radar learns from what you skip, save and follow. See and reset it in Radar › Followed topics.', kk_radarGit:'Open Radar profile',
  kk_nasil:'How does it work?', kk_nasil1:'Your agent reads this card first in every session (Claude Code by hook; Codex and Cursor through AGENTS.md).',
  kk_nasil2:'Once a week it looks at your corrections and lessons. A preference becomes a suggestion here; a lesson that repeats 3 times becomes a suggestion to move it to the card.',
  kk_nasil3:'Forgotten and edited lines move to the archive file next to the card. Nothing is deleted.',
  kk_hata:{kart_dolu:'The card is full (one screen). Forget an old line first.', kart_degisti:'The card changed meanwhile. The page is refreshed; try again.', oneri_yok:'This suggestion was already answered.', bos:'Write something first.', insan_karari:'Only you can do this, from your own browser.'},
  kk_tamam:'Saved to your card',
  kk_butce:'Project memory your agent gets', kk_butceAlt:'Where we left off (.rota/DEVIR.md) and the hand-off your agent reads at the start. Over the limit, the agent gets a shortened copy; the file keeps everything.',
  kk_butceSatir:(a,n,m)=>`${a}: ${n} / ${m} characters`, kk_butceKisa:'shortened for the agent', kk_butceGizli:'private: stays in Ellipix' },
tr:{ b_tanima:'Seni nasıl tanıyorum', n_tanima:'<b>Ajanının her oturumun başında okuduğu kart.</b> Bu bilgisayarda durur. Ajanın yalnız önerir; her satır senin “evet”inle girer.',
  kk_buyume:(g,d,l)=>`Seni ${g} gündür tanıyor · ${d} düzeltme · ${l} ders`,
  kk_oneriBas:'Seni şöyle tanıdım, kartına ekleyeyim mi?', kk_ekle:'Kartıma ekle', kk_hayir:'Hayır', kk_neden:'Neden',
  kk_tur:{correction:'düzeltmelerinden', lesson:'tekrarlayan bir ders', agent:'ajanın fark etti'}, kk_tekrar:n=>`${n} kez`,
  kk_kart:'Kartın', kk_harf:(n,m)=>`${n} / ${m} harf · en çok bir ekran`, kk_bosAlan:n=>`${n} alan henüz boş`,
  kk_duzelt:'Düzelt', kk_doldur:'Doldur', kk_unut:'Unut', kk_kaydet:'Kaydet', kk_vazgec:'Vazgeç', kk_eski:'eski?', kk_eskiNot:'Ajanın bunun eskimiş olabileceğini düşünüyor.', kk_dogru:'Hâlâ doğru',
  kk_ogrenilen:'Öğrendiklerim', kk_yok:'Henüz kartın yok.', kk_yokNasil:'Ajanına “beni tanı” de. 10 dakikalık bir sohbetle kart dolar; her satırı sen onaylarsın.',
  kk_duzeltmeler:'Son düzeltmeler', kk_duzeltmeYok:'Henüz düzeltme yok. Ajanına “hayır, yanlış” dediğinde cümleyi burada tutar ve ondan öğrenir.',
  kk_radar:'Radar seni nasıl tanıyor', kk_radarA:'Radar atladığından, kaydettiğinden ve takip ettiğinden öğrenir. Radar › Takip edilen konular’da görür, sıfırlarsın.', kk_radarGit:'Radar profilini aç',
  kk_nasil:'Nasıl çalışır?', kk_nasil1:'Ajanın her oturumda önce bu kartı okur (Claude Code’da kanca ile; Codex ve Cursor’da AGENTS.md ile).',
  kk_nasil2:'Haftada bir düzeltmelerine ve derslerine bakar. Bir tercih burada öneri olur; 3 kez tekrarlayan ders karta taşınma önerisi olur.',
  kk_nasil3:'Unuttuğun ve düzelttiğin satırlar kartın yanındaki arşiv dosyasına gider. Hiçbir şey silinmez.',
  kk_hata:{kart_dolu:'Kart dolu (bir ekran). Önce eski bir satırı unut.', kart_degisti:'Kart bu arada değişti. Sayfa yenilendi; yeniden dene.', oneri_yok:'Bu öneri zaten cevaplandı.', bos:'Önce bir şey yaz.', insan_karari:'Bunu yalnız sen, kendi tarayıcından yapabilirsin.'},
  kk_tamam:'Kartına kaydedildi',
  kk_butce:'Ajanının aldığı proje hafızası', kk_butceAlt:'Kaldığımız yer (.rota/DEVIR.md) ve ajanının oturum başında okuduğu devir notu. Sınırı aşınca ajana kısaltılmış hali gider; dosya her şeyi tutar.',
  kk_butceSatir:(a,n,m)=>`${a}: ${n} / ${m} harf`, kk_butceKisa:'ajana kısaltılarak gidiyor', kk_butceGizli:'gizli: Ellipix’te kalır' }
});
(() => {
let K = null, duz = null;
const yukle = async () => { try{ const r = await fetch('/api/v2/person-card'); K = r.ok ? await r.json() : null; }catch(_){ K = null; } };
async function yaz(govde){
  const r = await fetch('/api/v2/person-card', {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(govde)});
  const j = await r.json().catch(()=>({}));
  if(j.kapali){ kapaliGoster(j.hata); return false; }
  if(!r.ok || !j.ok){ tost((T('kk_hata')||{})[j.kod] || T('hata')); await yukle(); ciz(); return false; }
  return true;
}
const tarih = s => s ? guzelTarih(String(s).slice(0,10)) : '';

function oneriler(L){
  if(!L.length) return '';
  return `<div class="panel" data-rota="kart-oneri"><div class="b-kucuk" style="margin-bottom:8px">${T('kk_oneriBas')}</div>
    ${L.map(p=>`<div class="sol-cizgi an-c" style="padding:10px 12px;margin-bottom:10px"><div style="font-size:var(--t-4)">${esc(p.text)}</div>
      <div class="etiket" style="margin-top:4px">${esc((T('kk_tur')||{})[p.kind]||'')}${p.count?` · ${T('kk_tekrar', p.count)}`:''}${p.time?` · ${tarih(p.time)}`:''}</div>
      ${p.why?`<div class="soluk" style="font-size:var(--t-3);margin-top:4px">${T('kk_neden')}: ${esc(p.why)}</div>`:''}
      <div class="dugmeler" style="margin-top:8px"><button class="dug kucuk" data-kkekle="${esc(p.id)}">${T('kk_ekle')}</button><button class="dug ikinci kucuk" data-kkhayir="${esc(p.id)}">${T('kk_hayir')}</button></div></div>`).join('')}</div>`;
}
function satir(x){
  const ac = duz === x.i, bas = x.label ? `<span class="etiket">${esc(x.label)}</span>` : '';
  if(ac) return `<form class="satir tek" data-kkform="${x.i}"><div>${bas}<div class="mini-form" style="margin-top:6px"><input id="kk-metin" value="${esc(x.value)}" maxlength="300" aria-label="${esc(x.label||T('kk_duzelt'))}" style="flex:1;min-width:0">
    <button class="dug kucuk" type="submit">${T('kk_kaydet')}</button><button class="dug ikinci kucuk" type="button" data-kkvazgec="1">${T('kk_vazgec')}</button></div></div></form>`;
  if(!x.value) return `<div class="satir" style="grid-template-columns:minmax(0,1fr) auto"><div>${bas}<div class="soluk">—</div></div><div class="sag"><button class="cip kucuk" data-kkduz="${x.i}">${T('kk_doldur')}</button></div></div>`;
  return `<div class="satir" style="display:flex;flex-wrap:wrap;gap:8px 12px;align-items:center"><div style="flex:1 1 220px;min-width:0">${bas}<div style="font-size:var(--t-4);overflow-wrap:anywhere">${esc(x.value)}${x.old?` <span class="cip kucuk durgun sari-c" title="${esc(T('kk_eskiNot'))}">${T('kk_eski')}</span>`:''}</div></div>
    <div class="sag dugmeler" style="margin:0;flex-wrap:wrap;justify-content:flex-end">${x.old?`<button class="cip kucuk" data-kkdogru="${x.i}">${T('kk_dogru')}</button>`:''}<button class="cip kucuk" data-kkduz="${x.i}">${T('kk_duzelt')}</button><button class="cip kucuk" data-kkunut="${x.i}">${T('kk_unut')}</button></div></div>`;
}
function kart(k){
  const dolu = k.satirlar.filter(x=>x.value), bos = k.satirlar.filter(x=>!x.value);
  const boslar = bos.length ? `<details style="margin-top:12px" ${dolu.length?'':'open'}><summary class="etiket">${T('kk_bosAlan', bos.length)}</summary><div class="liste">${bos.map(satir).join('')}</div></details>` : '';
  if(!dolu.length) return `<div class="panel" data-rota="kisi-karti"><div class="b-kucuk">${T('kk_yok')}</div><p class="soluk" style="font-size:var(--t-4);margin-top:6px">${T('kk_yokNasil')}</p>${boslar}</div>`;
  const ana = dolu.filter(x=>!x.learned), ogr = dolu.filter(x=>x.learned);
  return `<div class="panel" data-rota="kisi-karti"><div class="blok-bas"><span class="b-kucuk">${T('kk_kart')}</span><span class="etiket">${T('kk_harf', k.harf, k.sinir)}</span></div>
    <div class="liste">${ana.map(satir).join('')}</div>
    ${ogr.length?`<div class="etiket" style="margin-top:12px">${T('kk_ogrenilen')}</div><div class="liste">${ogr.map(satir).join('')}</div>`:''}${boslar}</div>`;
}
function butce(L){
  if(!L || !L.length) return '';
  const cubuk = (n,m) => `<div style="height:6px;border-radius:99px;background:var(--cizgi);overflow:hidden;margin:4px 0 8px" role="meter" aria-valuemin="0" aria-valuemax="${m}" aria-valuenow="${n}"><div style="height:100%;width:${Math.min(100, Math.round(100*n/m))}%;background:var(--vurgu)"></div></div>`;
  return `<div class="panel" data-rota="hafiza-butcesi"><div class="b-kucuk">${T('kk_butce')}</div><p class="soluk" style="font-size:var(--t-3);margin:4px 0 8px">${T('kk_butceAlt')}</p>
    ${L.map(p=>p.gizli ? `<div class="etiket" data-butce="${esc(p.ad)}">${esc(p.ad)} · ${T('kk_butceGizli')}</div>`
      : `<div data-butce="${esc(p.ad)}"><div class="etiket">${T('kk_butceSatir', esc(p.ad), p.paket, p.paket_sinir)}${p.kisaldi?` · ${T('kk_butceKisa')}`:''}</div>${cubuk(p.paket, p.paket_sinir)}</div>`).join('')}</div>`;
}
function duzeltmeler(L){
  return `<div class="panel"><div class="b-kucuk" style="margin-bottom:6px">${T('kk_duzeltmeler')}</div>
    ${L.length ? `<div class="liste">${L.map(c=>`<div class="satir tek"><div><div class="etiket">${tarih(c.time)}</div><div class="alt" style="color:var(--kemik2);overflow-wrap:anywhere">${esc(c.text)}</div></div></div>`).join('')}</div>` : `<p class="soluk" style="font-size:var(--t-4)">${T('kk_duzeltmeYok')}</p>`}</div>`;
}

BOLUM.tanima = {
  ciz(){
    if(!K) return bolumBas('tanima') + `<div class="bos">…</div>`;
    const b = K.buyume;
    return bolumBas('tanima') + (b ? `<p class="b-orta" data-rota="buyume" style="margin:0 0 16px">${T('kk_buyume', b.gun, b.duzeltme, b.ders)}</p>` : '')
      + oneriler(K.oneriler||[]) + `<div class="iki" style="gap:16px;align-items:start"><div>${kart(K.kart)}</div><div>${duzeltmeler(K.son_duzeltmeler||[])}${butce(K.hafiza_butcesi)}
      <div class="panel"><div class="b-kucuk">${T('kk_radar')}</div><p class="soluk" style="font-size:var(--t-3);margin-top:6px">${T('kk_radarA')}</p><div class="dugmeler"><button class="dug ikinci kucuk" data-git="radar" data-altgit="konular">${T('kk_radarGit')} →</button></div></div>
      <details class="panel rehber"><summary class="etiket">${T('kk_nasil')}</summary><ol style="margin:8px 0 0 18px;font-size:var(--t-4)"><li>${T('kk_nasil1')}</li><li>${T('kk_nasil2')}</li><li>${T('kk_nasil3')}</li></ol></details></div></div>`;
  },
  async sonra(){ if(!K){ await yukle(); ciz(); } },
  async tikla(e, t){
    const d = t.dataset, sat = i => (K.kart.satirlar||[]).find(x=>x.i===+i);
    let ok = null;
    if(d.kkekle) ok = await yaz({islem:'ekle', id:d.kkekle});
    else if(d.kkhayir) ok = await yaz({islem:'reddet', id:d.kkhayir});
    else if(d.kkunut){ const x = sat(d.kkunut); ok = x && await yaz({islem:'unut', satir:x.i, onceki:x.text}); }
    else if(d.kkdogru){ const x = sat(d.kkdogru); ok = x && await yaz({islem:'eski-degil', satir:x.i, onceki:x.text}); }
    else if(d.kkduz){ duz = +d.kkduz; ciz(); const g = $('#kk-metin'); if(g) g.focus(); return; }
    else if(d.kkvazgec){ duz = null; return ciz(); }
    else return;
    if(ok){ tost(T('kk_tamam')); duz = null; await yukle(); ciz(); }
  },
  async gonder(e){
    const f = e.target.closest('[data-kkform]'); if(!f) return;
    const x = (K.kart.satirlar||[]).find(s=>s.i===+f.dataset.kkform), m = $('#kk-metin').value.trim();
    if(!x) return; if(!m){ tost(T('kk_hata').bos); return $('#kk-metin').focus(); }
    if(await yaz({islem:'duzelt', satir:x.i, onceki:x.text, metin:m})){ tost(T('kk_tamam')); duz = null; await yukle(); ciz(); }
  }
};
})();
