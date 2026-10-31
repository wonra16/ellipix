/* Ellipix · CONTENT section · the old "Content · X": Content desk (ready post, reply/follow suggestion, copy, I shared it + link, Skip,
   follow-ups to what got attention, shared posts + 48 h / 7 day measurement) and the X account (goal rings, views per post, measurement table).
   Sharing is always in the owner's hands; Ellipix only records. */
sozlukEkle({
en:{ b_icerik:'Content', n_icerik:'<b>Posts and videos in the pipeline.</b> Ready drafts, what you shared, and how it did after 48 h / 7 days. Publishing is always yours.',
  zn_bas:n=>n?`Content check · ${n} to look at`:'Content check · all clear', zn_kapak:'Cover', zn_kanca:'Hook', zn_takvim:'Calendar', zn_platform:'Platform', zn_otopsi:'Stats', zn_hesap:'Account', zn_story:'Story', zn_isbirligi:'Partnership label', zn_tutma:'Retention', zn_yasakli:'Platform rules',
  ic_masa:'Content desk', ic_fikir:'Ideas', ic_plan:'Plan desk', ic_x:'X account',
  if_alt:'Idea cards from Radar and the content desk ("Make content"). On the one you like press "Open as a job".', if_isAc:'Open as a job', if_acilar:'Ready angles, not written for this topic. The job\'s plan and your agent make them specific.', if_yok:'No idea cards yet: Radar > Strongest finds / Trending now > "Make content with this".',
  if_baglam:'Why now', if_araclar:'Tools we have', if_oneri:'Better tool to add', if_plan:'Short production plan', if_sec:'Pick this idea', if_secili:'✓ Picked (goes with Apply)', if_kanca:'Hook', if_izle:'Why watch', if_paylas:'Why share', if_takip:'Why follow', if_estetik:'Look', if_hazirlaniyor:'Being prepared…', if_masada:'Sent to content desk', if_usta:'Second check',
  it_kendi:'Your own', it_denedim:'Tried it', it_radar:'Radar · new in TR', it_atolye:'Workshop', it_bozuldu:'It broke', it_nasil:'How I made it', it_anket:'Question / poll', it_yanit:'Reply idea', it_takip:'Follow idea',
  masaAlt:(g,e)=>`${g} posts ready · ${e} engagement ideas · refreshed daily at 12:30`, hazirYok:'No ready post right now; the desk prepares them daily at 12:30.',
  oneriSaat:s=>`suggested ${s}`, hedef:'target', yanit1:'1st reply', nedenSimdi:'Why now', medya:'Media', kopyala:'Copy text', kopyala1:'Copy 1st reply',
  takipEttim:'✓ Followed', yanitladim:'✓ Replied', linkPh:'After posting, paste the X link', paylastim:'Shared', atla:'Skip',
  devam:'Follow-ups for posts that got attention', etkilesim:'Today\'s engagement (replies and follows)', paylasilan:'Shared and measured',
  olcum:(i,b,k,y)=>`${i} views · ${b} likes · ${k} saves · ${y} replies`, olcumBek:'measurement pending (48 h)', gun7:'(7 days)', sa48:'(48 h)',
  kaydedildi48:'Saved; measured after 48 hours.', linkGerek:'Paste the X post link', isaretlendi:'Marked.',
  dogrulanmis:'Verified followers', gosterim90:'90-day impressions', hedefN:n=>`target ${n}`, gonderiBasi:'Impressions per post', olcumler:'Measurements', olcumYok:'No measurements yet.',
  tarih:'Date', gonderi:'Post', gosterim:'Impr.', begeni:'Likes', yanit:'Replies', sonGuncelleme:'Last update', gelirHedef:'Goal: X\'s creator revenue program.',
  urun:'Product', deneyen_usta:'Tried by: the agent (ana ajan)', deneyen_sahibi:'Tried by: you ✓', deneyen_kimse:'Nobody tried it yet', senDene:'This post says "I tried it" but YOU have not tried it. Try it first:', denemeYok:'No trial list yet — the content desk will add one.',
  benDenedim:'✓ I tried it', denemeNotPh:'What did you see? (optional)', atlaNeden:'Why skip? (required — the desk learns from it)', atlaGonder:'Skip with this reason', notPh:'Note (optional)', klasor:'📂 Show in folder', buyut:'Open large', kapat:'Close', nedenGerek:'Write why you skip.', denemedin:'Try it first, then press "I tried it".'
},
tr:{ b_icerik:'İçerik', n_icerik:'<b>Hattaki gönderi ve videolar.</b> Hazır taslaklar, paylaştıkların ve 48 sa / 7 gün sonraki sonuçlar. Paylaşım her zaman senin elinde.',
  zn_bas:n=>n?`İçerik kontrolü · ${n} şeye bak`:'İçerik kontrolü · sorun yok', zn_kapak:'Kapak', zn_kanca:'Kanca', zn_takvim:'Takvim', zn_platform:'Platform', zn_otopsi:'İstatistik', zn_hesap:'Hesap', zn_story:'Story', zn_isbirligi:'İş birliği etiketi', zn_tutma:'Tutma', zn_yasakli:'Platform kuralı',
  ic_masa:'İçerik masası', ic_fikir:'Fikirler', ic_plan:'Plan masası', ic_x:'X hesabı',
  if_alt:'Radar’dan gelen içerik fikri kartları ("Bununla içerik yap"). Beğendiğinde "Bunu iş olarak aç" de.', if_isAc:'Bunu iş olarak aç', if_acilar:'Bunlar hazır açılar, bu konuya özel yazılmadı. Konuya özel hale işin planı ve ajanın getirir.', if_yok:'Henüz fikir kartı yok: Radar > En güçlü bulgular / Gündem > "Bununla içerik yap".',
  if_baglam:'Neden şimdi', if_araclar:'Elimizdeki araçlar', if_oneri:'Eklenecek daha iyi araç', if_plan:'Kısa yapım planı', if_sec:'Bu fikri seç', if_secili:'✓ Seçildi (Uygula ile gider)', if_kanca:'Kanca', if_izle:'Neden izlesin', if_paylas:'Neden paylaşsın', if_takip:'Neden takip etsin', if_estetik:'Görünüm', if_hazirlaniyor:'Hazırlanıyor…', if_masada:'İçerik Masası’na gitti', if_usta:'İkinci kontrol',
  it_kendi:'Senin işin', it_denedim:'Denedim', it_radar:'Radar · TR\'de yeni', it_atolye:'Atölye', it_bozuldu:'Bozuldu', it_nasil:'Nasıl yaptım', it_anket:'Soru/anket', it_yanit:'Yanıt önerisi', it_takip:'Takip önerisi',
  masaAlt:(g,e)=>`Hazır ${g} gönderi · ${e} etkileşim · her gün 12:30'da yenilenir`, hazirYok:'Şu an hazır gönderi yok; İçerik Masası her gün 12:30\'da hazırlar.',
  oneriSaat:s=>`önerilen ${s}`, hedef:'hedef', yanit1:'1. yanıt', nedenSimdi:'Neden şimdi', medya:'Medya', kopyala:'Metni kopyala', kopyala1:'1. yanıtı kopyala',
  takipEttim:'✓ Takip ettim', yanitladim:'✓ Yanıtladım', linkPh:'Paylaşınca X linkini yapıştır', paylastim:'Paylaştım', atla:'Atla',
  devam:'İlgi gören gönderilerin devamı', etkilesim:'Bugünün etkileşimi (yanıt ve takip)', paylasilan:'Paylaşılanlar ve ölçüm',
  olcum:(i,b,k,y)=>`${i} izlenme · ${b} beğeni · ${k} kayıt · ${y} yanıt`, olcumBek:'ölçüm bekliyor (48 sa)', gun7:'(7 gün)', sa48:'(48 sa)',
  kaydedildi48:'Kaydedildi, 48 saat sonra ölçülecek.', linkGerek:'X gönderi linkini yapıştır', isaretlendi:'Tamam, işaretlendi.',
  dogrulanmis:'Doğrulanmış takipçi', gosterim90:'90 günlük gösterim', hedefN:n=>`hedef ${n}`, gonderiBasi:'Gönderi başına gösterim', olcumler:'Ölçümler', olcumYok:'Henüz ölçüm yok.',
  tarih:'Tarih', gonderi:'Gönderi', gosterim:'Gösterim', begeni:'Beğeni', yanit:'Yanıt', sonGuncelleme:'Son güncelleme', gelirHedef:'Hedef: X\'in içerik geliri programı.',
  urun:'Ürün', deneyen_usta:'Deneyen: ajan (ana ajan)', deneyen_sahibi:'Deneyen: sen ✓', deneyen_kimse:'Henüz kimse denemedi', senDene:'Bu gönderi "denedim" diyor ama SEN denemedin. Paylaşmadan önce sen dene:', denemeYok:'Deneme listesi yok; İçerik Masası ekleyecek.',
  benDenedim:'✓ Ben denedim', denemeNotPh:'Ne gördün? (isteğe bağlı)', atlaNeden:'Neden atlıyorsun? (zorunlu; İçerik Masası bundan öğrenir)', atlaGonder:'Bu nedenle atla', notPh:'Not (isteğe bağlı)', klasor:'📂 Klasörde göster', buyut:'Büyük aç', kapat:'Kapat', nedenGerek:'Neden atladığını yaz.', denemedin:'Önce sen dene, sonra "Ben denedim"e bas.'
}});
(() => {
const it = t => T('it_'+t) !== 'it_'+t ? T('it_'+t) : t;
/* 20 Oct spec E: product + clickable link on top, who tried it, media opens, skip with a reason, shared with a note */
const atlaAcik = new Set();
function urunBul(x){
  const metin = [x.urun_link, x.yanit1, x.kaynak].join(' ');
  let link = x.urun_link || (metin.match(/https?:\/\/(?!x\.com|twitter\.com)[^\s)·]+/)||[])[0] || '';
  if(!link){ const m = String(x.yanit1||'').match(/(?:Araç|Ürün|Tool)\s*:\s*([\w.-]+\.[a-z]{2,}[^\s]*)/i); if(m) link = 'https://' + m[1]; }
  const ad = x.urun || (String(x.metin||'').match(/(?:denedim|aracı|araç)[:\s]+([A-ZÇĞİÖŞÜ][\w\s-]{2,40}?)[.,\n]/)||[])[1] || (link ? link.replace(/^https?:\/\//,'').split('/')[0] : '');
  return {ad: (ad||'').trim(), link};
}
function medyaYol(p){ const s = String(p||'').replace(/\\/g,'/'); const m = s.match(/STUDYO\/(paylasim|projeler)\/(.+)$/); return m ? {k:m[1], p:m[2]} : null; }
function medyaHtml(x){
  if(!x.medya) return '';
  return String(x.medya).split(/[;|]| \+ /).map(s=>s.trim()).filter(Boolean).slice(0,4).map(s=>{ const y = medyaYol(s);
    if(!y) return `<div class="soluk" style="font-size:var(--t-3)">${T('medya')}: ${esc(s)}</div>`;
    const u = `/api/v2/file?k=${y.k}&p=${encodeURIComponent(y.p)}`, vid = /\.(mp4|mov|webm)$/i.test(y.p);
    return `<div style="display:inline-block;margin:8px 8px 0 0;vertical-align:top">${vid?`<video src="${u}" controls preload="metadata" style="max-width:260px;max-height:200px;border:1px solid var(--cizgi)"></video>`:`<img src="${u}" alt="" data-medyabuyut="${esc(u)}" style="max-width:260px;max-height:200px;border:1px solid var(--cizgi);cursor:zoom-in">`}
      <div class="dugmeler" style="margin:4px 0 0">${vid?'':`<button class="cip kucuk" data-medyabuyut="${esc(u)}">${T('buyut')}</button>`}<button class="cip kucuk" data-medyaklasor="${esc(y.k)}|${esc(y.p)}">${T('klasor')}</button></div></div>`; }).join('');
}
function medyaGorucu(u){
  let g = document.getElementById('ic-gor'); if(!g){ g = document.createElement('div'); g.id = 'ic-gor'; document.body.append(g); }
  g.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.8);z-index:95;display:flex;align-items:center;justify-content:center;padding:16px';
  g.innerHTML = `<img src="${esc(u)}" alt="" style="max-width:96vw;max-height:88vh"><button class="dug kucuk" style="position:fixed;top:14px;right:14px">✕ ${T('kapat')}</button>`;
  g.onclick = () => g.remove();
}
const xAdres = h => /^@\w+$/.test(h||'') ? 'https://x.com/'+h.slice(1) : (/^(www\.)?(x|twitter)\.com\//.test(h||'') ? 'https://'+h : h);
/* Content craft (yukselis-13, #228): 10 model-free checks, web/zanaat.js. With a warning or a stop the fold comes open. */
function zanaatKutu(x){
  if(typeof zanaatKontrol !== 'function') return '';
  const L = zanaatKontrol(x, {tarihler:(V.icerik||[]).map(i=>i.paylasim_tarih||i.tarih).filter(Boolean)}), sorun = L.filter(c=>c.durum==='uyari'||c.durum==='dur').length;
  const ik = {tamam:'✓', uyari:'!', dur:'■', bilgi:'i'}, rk = {tamam:'an-c', uyari:'sari-c', dur:'kir-c', bilgi:''};
  return `<details class="zanaat" ${sorun?'open':''}><summary class="etiket">${T('zn_bas', sorun)}</summary><ul class="zanaat-liste">${L.map(c=>`<li data-zanaat="${c.kod}"><span class="cip kucuk durgun ${rk[c.durum]}">${ik[c.durum]} ${esc(T('zn_'+c.kod))}</span> ${esc(A.dil==='tr'?c.tr:c.en)}</li>`).join('')}</ul></details>`;
}
function kart(x){
  const etk = ['yanit','takip'].includes(x.tur), h = x.hedef ? String(x.hedef).split(' ')[0] : '';
  return `<div class="panel">
    <div class="dugmeler" style="margin:0"><b class="b-kucuk">${esc(it(x.tur))}</b>${x.saat?`<span class="cip kucuk durgun">${T('oneriSaat', esc(x.saat))}</span>`:''}${x.dil==='en'?'<span class="cip kucuk durgun">EN</span>':''}${h?`<a class="cip kucuk" href="${esc(xAdres(h))}" target="_blank" rel="noopener">${esc(x.tur==='takip'?h:T('hedef'))} ↗</a>`:''}</div>
    ${(() => { const u = urunBul(x); return u.ad||u.link ? `<div class="sol-cizgi an-c" style="margin-top:10px;font-size:var(--t-4)"><b>${T('urun')}:</b> ${esc(u.ad||'')} ${u.link?`<a class="cip kucuk" href="${esc(u.link)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(u.link.replace(/^https?:\/\//,''),60))} ↗</a>`:''}</div>` : ''; })()}
    ${etk?'':`<div style="margin-top:8px;font-size:var(--t-3)"><b>${T('deneyen_'+(x.deneyen||'usta'))}</b>${x.deneme_notu?` · ${esc(x.deneme_notu)}`:''}</div>
      ${x.tur==='denedim' && x.deneyen!=='sahibi' ? `<div class="sol-cizgi sari-c" style="margin-top:6px;font-size:var(--t-3)"><b>${T('senDene')}</b>${(x.deneme_adimlari||[]).length?`<ol style="margin:6px 0 0 18px">${x.deneme_adimlari.map(a=>`<li>${esc(a)}</li>`).join('')}</ol>`:`<div class="soluk">${T('denemeYok')}</div>`}
        <div class="mini-form" style="margin-top:6px"><input id="dn-${x.no}" placeholder="${esc(T('denemeNotPh'))}"><button class="dug yesil kucuk" data-bendenedim="${x.no}">${T('benDenedim')}</button></div></div>` : ''}`}
    <div style="white-space:pre-wrap;font-size:var(--t-5);margin-top:12px;line-height:1.55">${linkli(x.metin)}</div>
    ${x.yanit1?`<div class="sol-cizgi" style="margin-top:12px"><div class="etiket">${T('yanit1')}</div><div style="white-space:pre-wrap;font-size:var(--t-4)">${linkli(x.yanit1)}</div></div>`:''}
    ${x.taze?`<div class="soluk" style="font-size:var(--t-3);margin-top:8px">${T('nedenSimdi')}: ${esc(x.taze)}</div>`:''}
    ${medyaHtml(x)}${zanaatKutu(x)}
    <div class="dugmeler"><button class="cip kucuk" data-kopyala="${esc(x.metin)}">${T('kopyala')}</button>${x.yanit1?`<button class="cip kucuk" data-kopyala="${esc(x.yanit1)}">${T('kopyala1')}</button>`:''}</div>
    <div class="mini-form" style="flex-wrap:wrap">${etk?`<button class="dug yesil kucuk" data-yaptim="${x.no}">${x.tur==='takip'?T('takipEttim'):T('yanitladim')}</button>`:`<input data-paylink="${x.no}" placeholder="${esc(T('linkPh'))}"><input data-paynot="${x.no}" placeholder="${esc(T('notPh'))}"><button class="dug kucuk" data-paylastim="${x.no}" ${x.tur==='denedim'&&x.deneyen!=='sahibi'?`title="${esc(T('denemedin'))}"`:''}>${T('paylastim')}</button>`}<button class="dug ikinci kucuk" data-atlaac="${x.no}">${T('atla')}</button></div>
    ${atlaAcik.has(x.no)?`<div class="mini-form" style="margin-top:6px"><input id="at-${x.no}" placeholder="${esc(T('atlaNeden'))}"><button class="dug ikinci kucuk" data-atla="${x.no}">${T('atlaGonder')}</button></div>`:''}
    ${typeof kartIs==='function' ? kartIs('icerik:'+x.no, (urunBul(x).ad||String(x.metin||'').split('\n')[0]).slice(0,80)) : ''}</div>`;
}
function fikirler(){
  const L = (V.hizli||[]).filter(x=>x.mod==='icerik').slice().reverse();
  if(!L.length) return `<div class="bos">${T('if_yok')}</div>`;
  const s = (k, v) => v ? `<div style="font-size:var(--t-3);margin-top:3px"><b>${T(k)}:</b> ${esc(v)}</div>` : '';
  return `<div class="soluk" style="margin-bottom:12px;font-size:var(--t-4)">${T('if_alt')}</div>` + L.map(x=>{ const f = x.fikir||{}, ad = f.kart_adlari||{}, depo = Object.fromEntries((V.depo||[]).map(d=>[d.id, d.ad]));
    if(x.durum!=='bitti') return `<div class="panel"><b>${esc(x.kaynak_bulgu?.baslik||x.metin)}</b> · <span class="cip kucuk durgun sari-c">${x.durum==='hata'?esc(x.hata||'hata'):T('if_hazirlaniyor')}</span></div>`;
    return `<div class="panel"><div class="ust-sira"><span class="etiket">${saatTarih(x.tarih)}</span>${x.usta&&x.usta.durum?`<span class="cip kucuk durgun ${x.usta.durum==='bekliyor'?'sari-c':'an-c'}" title="${esc(x.usta.not||'')}">${T('if_usta')}: ${esc(x.usta.durum)}</span>`:''}${x.masaya_gitti?`<span class="cip kucuk durgun an-c">${T('if_masada')}</span>`:''}</div>
      <div class="b-orta" style="font-size:var(--t-6);margin-top:4px" data-ifkaynak>${esc(f.konu||x.metin)}</div>${f.acilar?`<div class="soluk" style="font-size:var(--t-3);margin-top:4px">${T('if_acilar')}</div>`:''}
      ${f.baglam?`<div class="sol-cizgi" style="font-size:var(--t-3);margin-top:8px"><b>${T('if_baglam')}:</b> ${esc(kisalt(f.baglam.neden_simdi||'',600))} ${f.baglam.link?`<a class="cip kucuk" href="${esc(f.baglam.link)}" target="_blank" rel="noopener noreferrer">↗</a>`:''}</div>`:''}
      ${(f.araclar||[]).length?`<div style="margin-top:8px;font-size:var(--t-3)"><b>${T('if_araclar')}:</b> ${f.araclar.map(a=>`<button class="cip kucuk" data-ifkart="${esc(depo[a.kart]||ad[a.kart]||a.kart)}" title="${esc(a.ne_icin||'')}">📌 ${esc(kisalt(depo[a.kart]||ad[a.kart]||a.kart,40))}</button>`).join(' ')}</div>`:''}
      ${f.onerilen&&f.onerilen.ad?`<div style="margin-top:6px;font-size:var(--t-3)"><b>${T('if_oneri')}:</b> ${esc(f.onerilen.ad)} · ${esc(f.onerilen.neden||'')} ${f.onerilen.ucretsiz?`(${esc(f.onerilen.ucretsiz)})`:''}</div>`:''}
      <div class="izgara" style="margin-top:10px">${(f.fikirler||[]).map((z,n)=>`<article class="kart" style="${x.secim===n?'outline:2px solid var(--an, #2bb673)':''}"><div class="ust-sira"><span class="cip kucuk durgun">${esc(z.tur||'')}</span></div>
        <h3 style="font-size:var(--t-5)">${esc(z.baslik||'')}</h3><p style="font-size:var(--t-3)">${esc(z.anlatim||'')}</p>${s('if_kanca', z.kanca)}${s('if_estetik', z.estetik)}${s('if_izle', z.neden_izlesin)}${s('if_paylas', z.neden_paylassin)}${s('if_takip', z.neden_takip)}
        <div class="alt-sira"><button class="dug kucuk" data-ifproje="${esc(JSON.stringify({kaynak:{tur:'radar', id:x.kaynak_id||x.id, baslik:f.konu||x.metin||'', url:(x.kaynak_bulgu||{}).url||(f.baglam||{}).link||'', metin:[(x.kaynak_bulgu||{}).neden, (x.kaynak_bulgu||{}).ozet, (f.baglam||{}).neden_simdi].filter(Boolean).join('\n')}, fikir:{baslik:z.baslik||''}}))}">${T('if_isAc')}</button></div></article>`).join('')}</div>
      ${f.plan?`<div class="sol-cizgi an-c" style="font-size:var(--t-3);margin-top:10px"><b>${T('if_plan')}:</b> ${esc(f.plan.zincir||'')} · ${esc(f.plan.maliyet||'')}${f.plan.sahibi?`<div>${esc(f.plan.sahibi)}</div>`:''}</div>`:''}
      <div class="dugmeler" style="margin-top:6px">${(f.kaynaklar||[]).slice(0,4).map(u=>`<a class="cip kucuk" href="${esc(u)}" target="_blank" rel="noopener noreferrer">${esc(kisalt(u.replace(/^https?:\/\//,''),40))} ↗</a>`).join('')}</div>
      ${typeof planDugme==='function' ? `<div class="dugmeler" style="margin-top:8px">${planDugme({baslik:'İçerik fikri: '+(f.konu||x.metin||'')+(x.secim>=0&&(f.fikirler||[])[x.secim]?' · seçilen: '+f.fikirler[x.secim].baslik:''), url:(f.baglam||{}).link||'', id:'icfikir:'+x.id, ozet:(f.baglam||{}).neden_simdi||''})}</div>` : ''}</div>`; }).join('');
}
function masa(){
  const L = V.icerik||[], hazir = L.filter(x=>x.durum==='hazir'), dev = L.filter(x=>x.durum==='devam-oneri'), pay = L.filter(x=>x.durum==='paylasildi').slice(-12).reverse();
  const gon = hazir.filter(x=>!['yanit','takip'].includes(x.tur)), etk = hazir.filter(x=>['yanit','takip'].includes(x.tur));
  const olc = x => { const o = x.olcum7g || x.olcum48; return `<div class="satir iki"><div><div class="etiket">${guzelTarih(String(x.paylasim_tarih||'').slice(0,10))} · ${esc(it(x.tur||''))}</div><div class="baslik" style="margin-top:4px">${x.link?`<a href="${esc(x.link)}" target="_blank" rel="noopener" style="text-decoration:none">${esc(kisalt((x.metin||'').split('\n')[0],100))} ↗</a>`:esc(kisalt((x.metin||'').split('\n')[0],100))}</div><div class="alt">${o?T('olcum', o.izlenme??'?', o.begeni??'?', o.kayit??'?', o.yanit??'?')+' '+(x.olcum7g?T('gun7'):T('sa48')):T('olcumBek')}</div></div>${x.ilgi==='yuksek'?'<span class="cip kucuk durgun an-c">★</span>':'<span></span>'}</div>`; };
  return `<div class="etiket" style="margin-bottom:14px">${T('masaAlt', gon.length, etk.length)}</div>
    <div style="display:flex;flex-direction:column;gap:16px">${gon.length?gon.map(kart).join(''):`<div class="bos">${T('hazirYok')}</div>`}</div>
    ${dev.length?`<h2 class="b-orta" style="margin:32px 0 12px">${T('devam')}</h2>${dev.map(x=>`<div class="sol-cizgi soluk">${linkli(x.metin)}</div>`).join('')}`:''}
    ${etk.length?`<h2 class="b-orta" style="margin:32px 0 12px">${T('etkilesim')}</h2><div style="display:flex;flex-direction:column;gap:16px">${etk.map(kart).join('')}</div>`:''}
    ${pay.length?`<h2 class="b-orta" style="margin:32px 0 12px">${T('paylasilan')}</h2><div class="liste">${pay.map(olc).join('')}</div>`:''}`;
}
function xHesap(){
  const x = V.x||{}, m = V.metrikler||[], sayi = v => +String(v||'').replace(/\D/g,'')||0, maks = Math.max(1, ...m.map(r=>sayi(r.gosterim)));
  const halka = (d, h, ad) => { const ok = d!=null && d!=='', o = ok ? Math.min(1, d/h) : 0, C = 2*Math.PI*48;
    return `<div class="panel" style="display:flex;gap:20px;align-items:center"><svg viewBox="0 0 118 118" width="110" height="110" aria-hidden="true"><circle cx="59" cy="59" r="48" fill="none" stroke="var(--lac3)" stroke-width="10"/><circle cx="59" cy="59" r="48" fill="none" stroke="var(--kir)" stroke-width="10" stroke-dasharray="${C}" stroke-dashoffset="${C*(1-o)}" transform="rotate(-90 59 59)"/><text x="59" y="67" text-anchor="middle" style="font-family:var(--baslik-font)" font-weight="650" font-size="26" fill="#ECE8E1">${ok?Math.round(o*100)+'%':'?'}</text></svg>
      <div><div class="b-kucuk">${ad}</div><div class="sayi-dev" style="font-size:var(--t-8);line-height:1.15">${ok?Number(d).toLocaleString(A.dil==='tr'?'tr-TR':'en-US'):'—'}</div><div class="etiket">${T('hedefN', Number(h).toLocaleString(A.dil==='tr'?'tr-TR':'en-US'))}</div></div></div>`; };
  return `<div class="etiket" style="margin-bottom:14px">${x.hesap?'@'+esc(String(x.hesap).replace(/^@/,''))+' · ':''}${T('sonGuncelleme')}: ${guzelTarih(x.guncelleme)}</div>
    <div class="iki" style="gap:16px">${halka(x.dogrulanmis_takipci, x.hedef_takipci||500, T('dogrulanmis'))}${halka(x.gosterim_90g, x.hedef_gosterim||500000, T('gosterim90'))}</div>
    <div class="not-kutu" style="margin:16px 0">${esc(x.not||'')} ${T('gelirHedef')}</div>
    <div class="iki" style="gap:16px">
      <div class="panel"><div class="b-kucuk">${T('gonderiBasi')}</div>${m.length?`<div style="display:flex;flex-direction:column;gap:10px;margin-top:14px">${m.map(r=>{ const g = sayi(r.gosterim); return `<div style="display:grid;grid-template-columns:minmax(0,1fr) 72px;gap:4px 12px;align-items:center"><div style="font-size:var(--t-3);overflow:hidden;text-overflow:ellipsis;white-space:nowrap" title="${esc(r.gonderi)}">${esc(r.gonderi)}</div><div class="etiket" style="text-align:right">${g?g.toLocaleString(A.dil==='tr'?'tr-TR':'en-US'):'?'}</div><div style="grid-column:1/-1;height:4px;background:var(--lac3)"><div style="height:100%;width:${Math.max(1,g/maks*100)}%;background:var(--kemik2)"></div></div></div>`; }).join('')}</div>`:`<div class="bos" style="margin-top:10px">${T('olcumYok')}</div>`}</div>
      <div class="panel"><div class="b-kucuk">${T('olcumler')}</div><div class="tablo" style="margin-top:10px"><table><tr><th>${T('tarih')}</th><th>${T('gonderi')}</th><th>${T('gosterim')}</th><th>${T('begeni')}</th><th>${T('yanit')}</th></tr>${m.map(r=>`<tr><td>${guzelTarih(r.tarih)}</td><td>${esc(r.gonderi)}</td><td>${esc(r.gosterim)}</td><td>${esc(r.begeni)}</td><td>${esc(r.yanit)}</td></tr>`).join('')}</table></div></div>
    </div>`;
}
BOLUM.icerik = {
  alt: [['masa','ic_masa'],['fikirler','ic_fikir'],['plan','ic_plan'],['x','ic_x']],  /* 20 Oct: Plan desk (plan.js) */
  rozet: () => (V.icerik||[]).filter(x=>x.durum==='hazir').length,
  sayac: k => k==='masa' ? (V.icerik||[]).filter(x=>x.durum==='hazir').length : k==='plan' ? (V.planlar||[]).filter(x=>['soru','hazir'].includes(x.durum)).length : 0,
  ciz(a){ return bolumBas('icerik') + (a==='x' ? xHesap() : a==='fikirler' ? fikirler() : a==='plan' && window.planMasasi ? planMasasi() : masa()); },
  async tikla(e, t){
    const d = t.dataset;
    try{
      if(d.ifkart){ window.depoAra = d.ifkart; return git('bilgi', 'kaynaklar'); }
      if(d.medyabuyut) return medyaGorucu(d.medyabuyut);
      if(d.medyaklasor){ const [k, p] = d.medyaklasor.split('|'); await post('/api/v2/folder-open', {k, p}); return; }
      if(d.bendenedim){ await post('/api/icerik', {no:+d.bendenedim, islem:'denedim', not:(document.getElementById('dn-'+d.bendenedim)||{}).value||''}); tost(T('kaydedildi')); return tazele(true); }
      if(d.atlaac){ const n = +d.atlaac; atlaAcik.has(n) ? atlaAcik.delete(n) : atlaAcik.add(n); await ciz(); const i = document.getElementById('at-'+n); if(i) i.focus(); return; }
      if(d.paylastim){ const link = (document.querySelector(`[data-paylink="${d.paylastim}"]`)||{}).value||'', not = (document.querySelector(`[data-paynot="${d.paylastim}"]`)||{}).value||''; try{ await post('/api/icerik', {no:+d.paylastim, islem:'paylastim', link, not}); }catch(err){ return tost(err.message); } tost(T('kaydedildi48')); return tazele(true); }
      if(d.yaptim){ await post('/api/icerik', {no:+d.yaptim, islem:'yaptim'}); tost(T('isaretlendi')); return tazele(true); }
      if(d.atla){ const m = ((document.getElementById('at-'+d.atla)||{}).value||'').trim(); if(m.length < 3) return tost(T('nedenGerek')); await post('/api/icerik', {no:+d.atla, islem:'atla', metin:m}); atlaAcik.delete(+d.atla); return tazele(true); }
    }catch(err){ tost(d.paylastim ? T('linkGerek') : (err && err.message && err.message.length < 160 ? err.message : T('hata'))); }  /* 20 Oct: the server's open reason (e.g. the card is not in the list) shows */
  }
};
})();
