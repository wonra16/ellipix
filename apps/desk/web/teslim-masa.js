/* Ellipix desk · d6 delivery page on the project page: pick the outputs (approval screen: what goes, what stays and
   why, masked personal data), seal a version (v1, v2 ... never changed), preview it here, then publish by the
   person's own press. In the cloud the button publishes directly; on the person's computer it hands over the zip
   and opens the cloud's publish page (the desk itself sends nothing). Recipients' "did it work" answers land in the
   project's 8th step (olcumler, kaynak "teslim"). Routes: pano_core.teslim (desk), rota_api.routes_teslim (cloud). */
(() => {
sozlukEkle({
tr:{ ts_bas:'Teslim sayfası', ts_alt:'Seçtiğin çıktılar tek linkte; yeni sürüm aynı linkte görünür, eskileri de açılır. Sen yayınlamadan hiçbir şey dışarı çıkmaz.',
     ts_yeni:'Teslim paketi oluştur', ts_yeniSurum:n=>`Yeni sürüm hazırla (v${n})`, ts_onizle:'Önizle', ts_surumler:'Sürümler',
     ts_onayBas:'Neler gidecek?', ts_onayAlt:'İşaretli dosyalar pakete girer. Çalışma alanı, sohbetler, anahtarlar ve ayar dosyaları hiç gitmez.',
     ts_bos:'Proje klasöründe gönderilebilecek dosya yok. Çıktıları proje klasörüne (ör. cikti/) koy.',
     ts_gitmez:n=>`Gitmeyenler (${n})`, ts_digerN:n=>`${n} dosya desteklenmeyen türde (gösterilmiyor)`,
     ts_neden:{calisma_alani:'çalışma alanı', gizli_dosya:'sohbet, anahtar ya da ayar dosyası', anahtar:'içinde anahtar var'},
     ts_maskeli:'kişisel veri maskelendi', ts_kontrol:g=>`kontrol et: ${g}`, ts_aciklama:'Kısa açıklama', ts_aciklamaPh:'Ne teslim ediyorsun, nasıl kullanılır? (kişisel veri maskelenir)',
     ts_rapor:'Teslim denemesi', ts_raporYok:'Teslim denemesi raporu henüz yok; gelince pakette görünür.',
     ts_muhurle:n=>`v${n} sürümünü mühürle`, ts_vazgec:'Vazgeç', ts_muhurlendi:n=>`v${n} mühürlendi. Önizlemede bak, sonra yayınla.`, ts_secYok:'En az bir dosya seç.',
     ts_erisim:'Kim açabilir?', ts_davetli:'Yalnız linki olanlar', ts_herkes:'Herkes', ts_galeri:'Galeride de göster (varsayılan kapalı)',
     ts_yayinla:n=>`v${n} sürümünü yayınla`, ts_yayinlandi:'Yayınlandı. Link hep aynı kalır.', ts_link:'Link', ts_kopyala:'Kopyala', ts_kopyalandi:'Kopyalandı',
     ts_zip:'Paketi indir (.zip)', ts_bulutaGit:'Bulutta yayınla', ts_yerelNot:'Bu masa senin bilgisayarında. Paketi indir, bulut sayfasında seçip yayınla düğmesine bas.',
     ts_geriAl:'Cevapları al', ts_geriYeni:n=>n ? `${n} yeni cevap projeye işlendi.` : 'Yeni cevap yok.',
     ts_cevaplar:'Teslimi alanlar ne dedi?', ts_cevapYok:'Henüz cevap yok.', ts_yaradi:'İşe yaradı', ts_duzeltme:'Düzeltme lazım', ts_yayinda:'yayında', ts_taslak:'yayında değil',
     ts_kod:{GIZLI_IS:'Bu iş gizli işaretli: teslim sayfası bilgisayardan çıkar, bu yüzden paket oluşmaz.', SIR:'Seçilen bir dosyada anahtar gibi görünen bir şey var; çıkarmadan paket olmaz.', GIZLI:'Seçilenlerde dışarı çıkmaması gereken bir dosya var.', BOS:'En az bir dosya seç.', BAGLI_DEGIL:'Önce bu bilgisayarı Ellipix hesabına bağla (Ayarlar › Hesap).', BULUT:'Buluta şu an ulaşılamadı; biraz sonra dene.', SURUM_VAR:'Bu sürüm zaten yayında; yeni bir sürüm mühürle.'} },
en:{ ts_bas:'Delivery page', ts_alt:'The outputs you pick on one link; a new version shows on the same link, older ones stay open. Nothing leaves until you publish.',
     ts_yeni:'Make a delivery pack', ts_yeniSurum:n=>`Prepare a new version (v${n})`, ts_onizle:'Preview', ts_surumler:'Versions',
     ts_onayBas:'What will go?', ts_onayAlt:'Ticked files go into the pack. The working area, chats, keys and settings files never go.',
     ts_bos:'The project folder has no file that can be delivered. Put the outputs in the project folder (e.g. cikti/).',
     ts_gitmez:n=>`Staying here (${n})`, ts_digerN:n=>`${n} files of an unsupported kind (not shown)`,
     ts_neden:{calisma_alani:'working area', gizli_dosya:'chat, key or settings file', anahtar:'holds a key'},
     ts_maskeli:'personal data masked', ts_kontrol:g=>`check: ${g}`, ts_aciklama:'Short description', ts_aciklamaPh:'What are you delivering, how is it used? (personal data is masked)',
     ts_rapor:'Delivery check', ts_raporYok:'No delivery check report yet; it shows in the pack once there is one.',
     ts_muhurle:n=>`Seal version v${n}`, ts_vazgec:'Cancel', ts_muhurlendi:n=>`v${n} sealed. Look at the preview, then publish.`, ts_secYok:'Pick at least one file.',
     ts_erisim:'Who can open it?', ts_davetli:'Only people with the link', ts_herkes:'Everyone', ts_galeri:'Also show it in the gallery (off by default)',
     ts_yayinla:n=>`Publish version v${n}`, ts_yayinlandi:'Published. The link stays the same.', ts_link:'Link', ts_kopyala:'Copy', ts_kopyalandi:'Copied',
     ts_zip:'Download the pack (.zip)', ts_bulutaGit:'Publish in the cloud', ts_yerelNot:'This desk runs on your computer. Download the pack, pick it on the cloud page and press Publish.',
     ts_geriAl:'Get the answers', ts_geriYeni:n=>n ? `${n} new answers added to the project.` : 'No new answers.',
     ts_cevaplar:'What did the recipients say?', ts_cevapYok:'No answers yet.', ts_yaradi:'It worked', ts_duzeltme:'Needs a fix', ts_yayinda:'live', ts_taslak:'not live',
     ts_kod:{GIZLI_IS:'This work is marked private: a delivery page leaves the computer, so no pack is made.', SIR:'A chosen file holds something that looks like a key; no pack until it is removed.', GIZLI:'The selection holds a file that must not leave.', BOS:'Pick at least one file.', BAGLI_DEGIL:'Link this computer to your Ellipix account first (Settings › Account).', BULUT:'The cloud cannot be reached right now; try again soon.', SURUM_VAR:'This version is already out; seal a new version.'} }
});
const acik = {}, taslak = {};
let ortam = null;  // {bulut: true} in the cloud; {bulut: false, url} on the person's computer
async function ortamAl(){
  if(ortam) return ortam;
  try{ const r = await fetch('/api/v2/account/me'); if(r.ok){ const j = await r.json(), d = j.data || j; if(d.kip === 'yerel') return (ortam = {bulut:false, url:((d.bulut||{}).url || 'https://beta.getrotahq.com').replace(/\/$/, '')}); } }catch(_){ /* not the local install */ }
  try{ const j = await (await fetch('/api/v2/copy')).json(); ortam = {bulut: j.kip === 'bulut' || !!j.bulut_ornek}; }catch(_){ ortam = {bulut:false, url:''}; }
  return ortam;
}
const hataYaz = e => { const k = ((e && e.veri) || {}).kod; return (T('ts_kod') || {})[k] || (e && e.message) || T('hata'); };
async function al(yol){ const r = await fetch(yol), j = await r.json().catch(() => ({})); if(!r.ok) throw Object.assign(new Error(j.hata || T('hata')), {veri:j}); return j; }

function onayEkrani(pid, a, n){
  const iyi = a.dosyalar.filter(x => x.durum !== 'disarida'), kotu = a.dosyalar.filter(x => x.durum === 'disarida');
  const satir = x => `<label class="ts-dosya" style="display:flex;gap:10px;align-items:flex-start;padding:8px 0;border-bottom:1px solid var(--cizgi)">
      <input type="checkbox" data-tsdosya="${esc(x.ad)}" ${x.secili ? 'checked' : ''} style="margin-top:4px">
      <span style="min-width:0"><span style="overflow-wrap:anywhere">${esc(x.ad)}</span> <span class="etiket">${esc(x.tur)} · ${Math.max(1, Math.round(x.boyut/1024))} KB</span>
      ${x.durum === 'maskeli' ? `<span class="cip kucuk durgun" data-test="maskeli">${T('ts_maskeli')}</span>` : ''}
      ${(x.notlar||[]).filter(g => !['tc_kimlik','iban','email','phone','card'].includes(g)).map(g => `<span class="cip kucuk durgun sari-c">${esc(T('ts_kontrol', g))}</span>`).join('')}</span></label>`;
  return `<div class="ts-onay" data-test="teslim-onay" style="margin-top:12px">
    <div class="b-kucuk">${T('ts_onayBas')}</div><p class="soluk" style="font-size:var(--t-4);margin:4px 0 6px">${T('ts_onayAlt')}</p>
    ${iyi.length ? iyi.map(satir).join('') : `<div class="soluk" style="margin:8px 0">${T('ts_bos')}</div>`}
    ${kotu.length || a.diger ? `<details style="margin-top:8px" data-test="gitmeyenler"><summary class="etiket">${T('ts_gitmez', kotu.length)}</summary>
      ${kotu.map(x => `<div class="sol-cizgi" style="font-size:var(--t-3);overflow-wrap:anywhere">${esc(x.ad)} · <span class="kir">${esc((T('ts_neden')||{})[x.neden] || x.neden)}</span></div>`).join('')}
      ${a.diger ? `<div class="etiket" style="margin-top:4px">${T('ts_digerN', a.diger)}</div>` : ''}</details>` : ''}
    <label class="etiket" for="ts-ac-${esc(pid)}" style="display:block;margin-top:12px">${T('ts_aciklama')}</label>
    <textarea id="ts-ac-${esc(pid)}" rows="3" placeholder="${esc(T('ts_aciklamaPh'))}" maxlength="2000" style="margin-top:4px">${esc(taslak[pid] || '')}</textarea>
    <div class="soluk" style="font-size:var(--t-3);margin-top:8px">${a.rapor ? `<b>${T('ts_rapor')}:</b> ${esc(a.rapor.durum || '')} ${esc(a.rapor.ozet || '')}` : T('ts_raporYok')}</div>
    <div class="dugmeler"><button class="dug yesil kucuk" data-tsmuhur="${esc(pid)}" ${iyi.length ? '' : 'disabled'}>${T('ts_muhurle', n)}</button><button class="cip kucuk" data-tsvazgec="${esc(pid)}">${T('ts_vazgec')}</button></div></div>`;
}
function cevaplar(p, id){
  const L = ((p && p.olcumler) || []).filter(x => x.kaynak === 'teslim' && x.paket === id).slice().reverse();
  return `<div class="b-kucuk" style="margin-top:14px">${T('ts_cevaplar')}</div>${L.length ? L.slice(0, 8).map(x => `<div class="sol-cizgi" style="font-size:var(--t-4);margin-top:6px"><span class="cip kucuk durgun ${x.tuttu ? 'an-c' : 'kir-c'}">${T(x.tuttu ? 'ts_yaradi' : 'ts_duzeltme')}</span> <span class="etiket">v${esc(x.surum)} · ${saatTarih(x.tarih)}</span>${x.gercek ? `<div style="margin-top:2px">${esc(x.gercek)}</div>` : ''}</div>`).join('') : `<div class="soluk" style="font-size:var(--t-4)">${T('ts_cevapYok')}</div>`}`;
}
function paketHtml(p, k, o){
  const S = k.surumler || [], son = S[S.length - 1] || {}, id = esc(k.id), y = k.yayin || {}, herkes = k.erisim === 'herkes';
  const yayin = o.bulut
    ? `<button class="dug yesil kucuk" data-tsyayinla="${id}" data-surum="${son.n}">${T('ts_yayinla', son.n)}</button>`
    : `<a class="dug ikinci kucuk" href="/api/v2/delivery/zip?id=${encodeURIComponent(k.id)}&v=${son.n}" download data-test="teslim-zip">${T('ts_zip')}</a>${o.url ? `<a class="cip kucuk" href="${esc(o.url)}/yayinla" target="_blank" rel="noopener">${T('ts_bulutaGit')} ↗</a>` : ''}`;
  return `<div class="ts-paket" data-paket="${id}" style="margin-top:10px">
    <div style="display:flex;flex-wrap:wrap;gap:6px;align-items:center"><span class="etiket">${T('ts_surumler')}:</span>${[...S].reverse().map(s => `<a class="cip kucuk" data-test="teslim-surum" href="/v2/teslim.html?id=${encodeURIComponent(k.id)}&v=${s.n}&dil=${A.dil}" target="_blank" rel="noopener" title="${esc(saatTarih(s.tarih))}">v${s.n}</a>`).join('')}
      <a class="cip kucuk" data-test="teslim-onizle" href="/v2/teslim.html?id=${encodeURIComponent(k.id)}&dil=${A.dil}" target="_blank" rel="noopener">${T('ts_onizle')} ↗</a>
      <span class="cip kucuk durgun ${y.link ? 'an-c' : ''}">${T(y.link ? 'ts_yayinda' : 'ts_taslak')}</span></div>
    ${y.link ? `<div class="mini-form" style="margin-top:8px"><input readonly value="${esc(y.link)}" aria-label="${esc(T('ts_link'))}"><button class="cip kucuk" data-tskopya="${esc(y.link)}">${T('ts_kopyala')}</button></div>` : ''}
    <fieldset style="border:0;margin-top:10px"><legend class="etiket">${T('ts_erisim')}</legend>
      <label style="margin-right:14px"><input type="radio" name="ts-er-${id}" data-tserisim="${id}" value="davetli" ${herkes ? '' : 'checked'}> ${T('ts_davetli')}</label>
      <label style="margin-right:14px"><input type="radio" name="ts-er-${id}" data-tserisim="${id}" value="herkes" ${herkes ? 'checked' : ''}> ${T('ts_herkes')}</label>
      <label><input type="checkbox" data-tsgaleri="${id}" ${k.galeri ? 'checked' : ''} ${herkes ? '' : 'disabled'}> ${T('ts_galeri')}</label></fieldset>
    ${o.bulut ? '' : `<p class="soluk" style="font-size:var(--t-3);margin-top:6px">${T('ts_yerelNot')}</p>`}
    <div class="dugmeler">${yayin}${!o.bulut && o.url ? `<button class="cip kucuk" data-tsgeri="${id}">${T('ts_geriAl')}</button>` : ''}</div>
    ${cevaplar(p, k.id)}</div>`;
}
async function ciz(p){
  const kutu = document.getElementById('ts-' + p.id); if(!kutu) return;
  let a; try{ a = await al('/api/v2/delivery/candidate?proje=' + encodeURIComponent(p.id)); }
  catch(e){ if(((e.veri||{}).kod) === 'GIZLI_IS'){ kutu.hidden = false; kutu.innerHTML = `<h2 class="b-kucuk">${T('ts_bas')}</h2><p class="soluk" style="margin-top:4px">${T('ts_kod').GIZLI_IS}</p>`; } else kutu.hidden = true; return; }
  const o = await ortamAl(), k = a.paketler[0], n = k ? Math.max(...(k.surumler||[]).map(s => s.n), 0) + 1 : 1;
  kutu.hidden = false; kutu.setAttribute('aria-labelledby', 'ts-bas-' + p.id); kutu.dataset.test = 'teslim-kutu';
  kutu.innerHTML = `<h2 class="b-kucuk" id="ts-bas-${esc(p.id)}">${T('ts_bas')}</h2><p class="soluk" style="margin:4px 0 8px;font-size:var(--t-4)">${T('ts_alt')}</p>
    ${k ? paketHtml(p, k, o) : ''}
    ${acik[p.id] ? onayEkrani(p.id, a, n) : `<div class="dugmeler"><button class="dug ${k ? 'ikinci' : ''} kucuk" data-tsac="${esc(p.id)}">${k ? T('ts_yeniSurum', n) : T('ts_yeni')}</button></div>`}`;
  kutu.onclick = e => tikla(e, p);
  kutu.oninput = e => { if(e.target.id === 'ts-ac-' + p.id) taslak[p.id] = e.target.value; };
  kutu.onchange = e => degisti(e, p);
}
async function degisti(e, p){
  const d = e.target.dataset, id = d.tserisim || d.tsgaleri; if(!id) return;
  const kutu = e.target.closest('.ts-paket'), erisim = (kutu.querySelector('[data-tserisim]:checked')||{}).value || 'davetli', g = kutu.querySelector('[data-tsgaleri]');
  try{ await post('/api/v2/delivery/settings', {id, erisim, galeri: erisim === 'herkes' && g.checked});
    const o = await ortamAl(), y = await al('/api/v2/delivery/pack?id=' + encodeURIComponent(id));
    if(o.bulut && y.yayin && y.yayin.link) await fetch(`/api/v2/publish/source/${encodeURIComponent(id)}/ayar`, {method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify({erisim, galeri: erisim === 'herkes' && g.checked})});
  }catch(err){ tost(hataYaz(err)); }
  ciz(p);
}
async function tikla(e, p){
  const t = e.target.closest('button'); if(!t) return; const d = t.dataset;
  try{
    if(d.tsac){ acik[d.tsac] = true; return ciz(p); }
    if(d.tsvazgec){ delete acik[d.tsvazgec]; return ciz(p); }
    if(d.tskopya){ await navigator.clipboard.writeText(d.tskopya).catch(() => {}); return tost(T('ts_kopyalandi')); }
    if(d.tsmuhur){
      const kutu = document.getElementById('ts-' + p.id), dosyalar = [...kutu.querySelectorAll('[data-tsdosya]:checked')].map(x => x.dataset.tsdosya);
      if(!dosyalar.length) return tost(T('ts_secYok'));
      t.disabled = true;
      const r = await post('/api/v2/delivery/create', {proje:p.id, dosyalar, aciklama:taslak[p.id] || ''});
      delete acik[p.id]; delete taslak[p.id]; tost(T('ts_muhurlendi', r.surum)); return ciz(p);
    }
    if(d.tsyayinla){
      t.disabled = true;
      const kutu = t.closest('.ts-paket'), erisim = (kutu.querySelector('[data-tserisim]:checked')||{}).value || 'davetli', galeri = erisim === 'herkes' && kutu.querySelector('[data-tsgaleri]').checked;
      const zip = await (await fetch(`/api/v2/delivery/zip?id=${encodeURIComponent(d.tsyayinla)}&v=${d.surum}`)).blob();
      const r = await fetch(`/api/v2/publish?erisim=${erisim}&galeri=${galeri}`, {method:'POST', headers:{'Content-Type':'application/zip'}, body:zip}), j = await r.json().catch(() => ({}));
      if(!r.ok) throw Object.assign(new Error((j.error||{}).message || T('hata')), {veri:{kod:j.kod}});
      await post('/api/v2/delivery/settings', {id:d.tsyayinla, erisim, galeri, link:j.data.link, surum:j.data.surum});
      tost(T('ts_yayinlandi')); return ciz(p);
    }
    if(d.tsgeri){ const r = await post('/api/v2/delivery/feedback-receive', {id:d.tsgeri}); tost(T('ts_geriYeni', r.yeni)); if(typeof tazele === 'function') await tazele(true); return; }
  }catch(err){ t.disabled = false; tost(hataYaz(err)); }
}
window.teslimMasa = ciz;
})();
