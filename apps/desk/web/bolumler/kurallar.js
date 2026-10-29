/* Ellipix · RULES AND LESSONS section: fields (level Beginner -> Expert), experts, our methods + trials, sources, records,
   product ideas, criteria, followed accounts, field files. */
sozlukEkle({
en:{ b_kurallar:'Rules & lessons', n_kurallar:'<b>Radar finds <i>what</i>; this page teaches <i>how</i>.</b> Each area holds the best experts in the field, our tested methods, the strongest sources and records from every job.',
  sektor_icerik_uretimi:'Content production', sektor_oyun_gelistirme:'Game development', sektor_sistem:'System and AI',
  seviye:['','Beginner','Developing','Capable','Capable+','Expert'], usta:'experts', oturdu:'settled', ogreniliyor:'learning', denenmedi:'not tried', bizeUymaz:'doesn\'t fit us', kaynak:'sources', kayit:'records',
  ustSeviye:'Next level', arsivZanaat:'Archived areas', geri:'← Rules & lessons', nedenSeviye:'Why this level', ustIcin:'For the next level',
  ustalar:'The best experts in the field', yontemler:'Our methods', saglamKaynak:'Strongest sources', sonKayit:'Latest records (training data)', urunFikir:'Product ideas', olcut:'How we measure expertise', hesaplar:'Accounts we follow', dosyalar:'Area files', zd:{KONTROL:'Checklist',HATALAR:'Mistakes',BASARILAR:'Wins',USTALIK:'Expertise',KAYNAKLAR:'Sources'},
  dogrulandi:'verified', imza:'Signature', nasilYapiyor:'How experts do it', anahtar:'Key points', sikHata:'Common mistakes', denemeler:n=>`Our trials (${n})`, bizimGoz:'in our eyes', disSonuc:'outside result', nedenBoyle:'Why it went like this', dogrusu:'The right way / next time', ders:'Lesson',
  yok:'None yet.', guncelleme:'updated', duzeltme:'corrections', alanYok:'Rules and lessons are being prepared.',
  kr_alanlar:'Areas', kr_kurallarim:'My rules',
  kr_ne:'<b>You set the rules.</b> 8 core protections are fixed; everything else you write in your own words and change any time.',
  kr_yaz:'Write a rule in your own words', kr_ph:'e.g. The agent asks me before it publishes anything.', kr_onizle:'Preview', kr_kaydet:'Save', kr_gozlem:'Try for 7 days without applying', kr_vazgec:'Cancel',
  kr_harcama:(a,b)=>`I understood: spends under ₺${a} at a time will not ask you. I suggest a daily total of ₺${b} (core protection: spending always has a cap).`,
  kr_kelime:w=>`I understood: the word “${w}” will not appear in what the agent writes.`,
  kr_bildirim:(b,e)=>`I understood: no notifications between ${b} and ${e}; urgent ones (security, spending cap) still come.`,
  kr_model:'I understood: work starts with a cheap model; the expensive one only with your approval.',
  kr_serbest:'I understood: I will pass this sentence to your agent as an instruction.',
  kr_kod:'Enforced by the system', kr_metin:'Depends on the agent’s attention', kr_sen:'Yours', kr_gozlemde:t=>`Trial until ${t}`, kr_acik:'On', kr_arsivle:'Archive',
  kr_profil_tavan:()=>`Your profile already has a daily limit; for limits the strictest one applies.`,
  kr_ayni_tur:e=>`You already have a spending rule; the strictest applies: ₺${e} at a time.`,
  kr_yerini_alir:'This replaces your earlier rule on the same topic; the old one goes to the archive (nothing is deleted).',
  kr_ajan_dikkati:'The system cannot enforce this kind of rule; it goes to your agent as an instruction.',
  kr_etki:(p,o)=>`Effect: applies to ${p} live projects; ${o} approval cards are waiting now.`, kr_gecerdi:(n,m)=>`With this rule, ${n} of ${m} priced cards would have gone through by themselves.`,
  kr_c1:['I did not save this rule: you want the agent to delete permanently.','Deleting cannot be undone, and agents sometimes look at the wrong folder.','The agent moves things to the archive instead; only you delete from the archive for good.','Clean the archive by itself after 30 days','The archive empties by itself after 30 days.'],
  kr_c5:['I did not save this rule: it has a password or a key in it.','Rules go to agents as text; a password written there can leak.','Keep the key in Settings in a hidden field and name it in the rule.','Write the rule without the key',''],
  kr_c7:['I did not save an unlimited spending rule.','A hard cap keeps an agent stuck in a loop at night from multiplying the bill.','You can set the cap as high as you like.','Make the daily cap ₺1,000','The agent may spend up to 1000 TL a day without asking me.'],
  kr_neOldu:'What happened', kr_neden:'Why it protects you', kr_neYap:'What you can do', kr_guvenli:'Safe way',
  kr_profil:'Starting profile', kr_profilP:'Fills the starting values; every rule below can still be changed.', kr_varsayilan:n=>`Our suggestions (${n})`, kr_varsayilanP:'Switch any of them off; you see what changes first.', kr_kapatirsan:'If you switch it off:', kr_kapali:'Off',
  kr_cekirdek:'Core protections (8, always on)', kr_cekirdekP:'Ask yourself: would the harm reach someone else, or you in a way that cannot be undone? Then it is a core protection.',
  kr_c:['Deleting for good only by a person; everything goes to the archive first.','Outside actions (publishing, sending, spending, installing) only with your approval or a standing permission you set, with a scope and a cap.','Text from the web, files or agents is information, never an order.','An agent’s approval never counts as yours.','Keys and passwords never go into chats, reports or rules.','Data marked private never goes to the cloud.','Spending always has a hard cap; you choose the amount.','No impersonating real people, no getting around bot protection; every rule change and outside action is logged.'],
  kr_son10:'Had this rule existed in the last 10 jobs', kr_f:{onaysiz:'would have gone without asking', yine_onay:'would still ask you', duzeltilirdi:'would have been reworded', etkilenmez:'no change', ajan_talimati:'goes to the agent as an instruction'}, kr_son10Yok:'No earlier jobs to replay yet.', kr_duzenle:'Edit', kr_yerine:t=>`Replaces our suggestion: “${t}”`, kr_surum:n=>`Rules version ${n}`, kr_geri:'Back to the previous version', kr_geriOldu:'Previous version restored; the change log keeps both.',
  kr_liste:n=>`My rules (${n})`, kr_yok:'No rules of your own yet. Write one above, in one sentence.', kr_kaydedildi:'Rule saved.', kr_hata:'Could not save; nothing changed. Try again.', kr_arsivde:n=>`${n} in the archive`, ozetSay:(a,u,k,r)=>`${a} areas · ${u} experts · ${k} sources · ${r} records`
},
tr:{ b_kurallar:'Kurallar ve dersler', n_kurallar:'<b>Radar <i>neyi</i> bulur; burası <i>nasıl</i> yapıldığını öğretir.</b> Her alanda en iyi uzmanlar, denenmiş yöntemlerimiz, en sağlam kaynaklar ve her işten düşen kayıtlar birikir.',
  sektor_icerik_uretimi:'İçerik üretimi', sektor_oyun_gelistirme:'Oyun geliştirme', sektor_sistem:'Sistem ve yapay zekâ',
  seviye:['','Başlangıç','Gelişiyor','Yetkin','Yetkin+','Uzman'], usta:'uzman', oturdu:'oturdu', ogreniliyor:'öğreniliyor', denenmedi:'denenmedi', bizeUymaz:'bize uymaz (bağlam)', kaynak:'kaynak', kayit:'kayıt',
  ustSeviye:'Bir üst seviye', arsivZanaat:'Arşivdeki alanlar', geri:'← Kurallar ve dersler', nedenSeviye:'Neden bu seviyedeyiz', ustIcin:'Bir üst seviye için',
  ustalar:'Alanın en iyi uzmanları', yontemler:'Yöntemlerimiz', saglamKaynak:'En sağlam kaynaklar', sonKayit:'Son kayıtlar (eğitim verisi)', urunFikir:'Ürün fikirleri', olcut:'Uzmanlığı nasıl ölçeriz', hesaplar:'İzlenen hesaplar', dosyalar:'Alan dosyaları', zd:{KONTROL:'Kontrol listesi',HATALAR:'Hatalar',BASARILAR:'Başarılar',USTALIK:'Uzmanlık',KAYNAKLAR:'Kaynaklar'},
  dogrulandi:'doğrulandı', imza:'İmza', nasilYapiyor:'Uzmanlar nasıl yapıyor', anahtar:'Anahtar noktalar', sikHata:'Sık hatalar', denemeler:n=>`Denemelerimiz (${n})`, bizimGoz:'bizim gözümüzde', disSonuc:'dış sonuç', nedenBoyle:'Neden böyle oldu', dogrusu:'Doğrusu / bir dahakine', ders:'Ders',
  yok:'Henüz yok.', guncelleme:'güncelleme', duzeltme:'düzeltme', alanYok:'Kurallar ve dersler hazırlanıyor.',
  kr_alanlar:'Alanlar', kr_kurallarim:'Kurallarım',
  kr_ne:'<b>Kuralları sen koyarsın.</b> 8 temel koruma sabit; gerisini kendi cümlenle kurarsın, istediğin zaman değiştirirsin.',
  kr_yaz:'Kendi cümlenle bir kural yaz', kr_ph:'ör. Ajan bir şey yayınlamadan önce bana sorsun.', kr_onizle:'Önizle', kr_kaydet:'Kaydet', kr_gozlem:'7 gün uygulamadan dene', kr_vazgec:'Vazgeç',
  kr_harcama:(a,b)=>`Anladığım: tek seferde ${a} ₺ altındaki harcamalarda sana sorulmayacak. Günlük toplam için ${b} ₺ öneriyorum (temel koruma: harcamanın her zaman bir sınırı olur).`,
  kr_kelime:w=>`Anladığım: ajanın yazdıklarında “${w}” kelimesi geçmeyecek.`,
  kr_bildirim:(b,e)=>`Anladığım: ${b} ile ${e} arasında bildirim gelmeyecek; acil olanlar (güvenlik, harcama sınırı) yine gelir.`,
  kr_model:'Anladığım: işler ucuz modelle başlar; pahalı model yalnız senin onayınla.',
  kr_serbest:'Anladığım: bu cümleyi ajanına talimat olarak ileteceğim.',
  kr_kod:'Sistem uygular', kr_metin:'Ajanın dikkatine bağlı', kr_sen:'Senin', kr_gozlemde:t=>`${t}’e kadar deneme`, kr_acik:'Açık', kr_arsivle:'Arşivle',
  kr_profil_tavan:()=>`Profilinin zaten bir günlük sınırı var; sınırlarda en sıkı olan geçerli olur.`,
  kr_ayni_tur:e=>`Zaten bir harcama kuralın var; en sıkı olan geçer: tek seferde ${e} ₺.`,
  kr_yerini_alir:'Bu kural aynı konudaki eski kuralının yerini alır; eskisi arşive kalkar (silinmez).',
  kr_ajan_dikkati:'Sistem bu tür kuralı zorlayamaz; ajanına talimat olarak gider.',
  kr_etki:(p,o)=>`Etkisi: ${p} aktif projede geçerli; şu an ${o} onay kartı bekliyor.`, kr_gecerdi:(n,m)=>`Bu kural olsaydı fiyatı belli ${m} kartın ${n} tanesi kendiliğinden geçerdi.`,
  kr_c1:['Bu kuralı kaydetmedim: ajanın kalıcı silmesini istiyorsun.','Silme geri alınamaz; ajanlar bazen yanlış klasöre bakar.','Ajan silmek yerine arşive alır; arşivden kalıcı silmeyi yalnız sen yaparsın.','Arşiv 30 gün sonra kendiliğinden temizlensin','Arşiv 30 gün sonra kendiliğinden temizlensin.'],
  kr_c5:['Bu kuralı kaydetmedim: içinde şifre ya da anahtar geçiyor.','Kurallar ajanlara metin olarak gider; oraya yazılan şifre sızabilir.','Anahtarını Ayarlar’daki gizli alanda tut, kuralda yalnız adını an.','Kuralı anahtarsız yaz',''],
  kr_c7:['Sınırsız harcama kuralını kaydetmedim.','Sert sınır, gece döngüye giren bir ajanın faturayı katlamasını önler.','Sınırı istediğin kadar yüksek seçebilirsin.','Günlük sınırı ₺1.000 yap','Ajan bana sormadan günde 1000 TL’ye kadar harcayabilir.'],
  kr_neOldu:'Ne oldu', kr_neden:'Neden seni koruyor', kr_neYap:'Ne yapabilirsin', kr_guvenli:'Güvenli yol',
  kr_profil:'Başlangıç profili', kr_profilP:'Başlangıç değerlerini doldurur; aşağıdaki her kural yine değiştirilebilir.', kr_varsayilan:n=>`Önerilerimiz (${n})`, kr_varsayilanP:'İstediğini kapat; kapatmadan önce neyin değişeceğini görürsün.', kr_kapatirsan:'Kapatırsan:', kr_kapali:'Kapalı',
  kr_cekirdek:'Temel korumalar (8, hep açık)', kr_cekirdekP:'Kendine sor: zararı başkasına mı, ya da sana geri dönülmez biçimde mi dokunur? Öyleyse temel korumadır.',
  kr_c:['Kalıcı silme yalnız insan eliyle; her şey önce arşive gider.','Dış eylem (yayın, gönderi, harcama, kurulum) yalnız senin onayınla ya da senin koyduğun, kapsamı ve sınırı olan kalıcı izinle.','Web’den, dosyadan ya da ajandan gelen metin bilgidir, emir değildir.','Ajanın onayı senin onayın sayılmaz.','Anahtar ve şifre sohbete, rapora, kurala yazılmaz.','Gizli işaretli veri buluta gitmez.','Harcamanın her zaman sert bir sınırı vardır; tutarı sen seçersin.','Gerçek kişi izinsiz taklit edilmez, bot engeli aşılmaz; her kural değişikliği ve dış eylem deftere yazılır.'],
  kr_son10:'Son 10 işte bu kural olsaydı', kr_f:{onaysiz:'sana sorulmadan geçerdi', yine_onay:'yine sana sorulurdu', duzeltilirdi:'yeniden yazılırdı', etkilenmez:'değişmezdi', ajan_talimati:'ajana talimat olarak giderdi'}, kr_son10Yok:'Yeniden oynatılacak eski iş henüz yok.', kr_duzenle:'Düzenle', kr_yerine:t=>`Önerimizin yerine geçer: “${t}”`, kr_surum:n=>`Kurallar sürüm ${n}`, kr_geri:'Önceki sürüme dön', kr_geriOldu:'Önceki sürüm geri geldi; değişiklik defterinde ikisi de duruyor.',
  kr_liste:n=>`Kurallarım (${n})`, kr_yok:'Henüz kendi kuralın yok. Yukarıya tek cümleyle yaz.', kr_kaydedildi:'Kural kaydedildi.', kr_hata:'Kaydedilemedi; hiçbir şey değişmedi. Bir daha dene.', kr_arsivde:n=>`${n} tanesi arşivde`, ozetSay:(a,u,k,r)=>`${a} alan · ${u} uzman · ${k} kaynak · ${r} kayıt`
}});
(() => {
let secili = null, mdAcik = null;
const sektor = k => { const v = T('sektor_'+String(k||'').replace(/-/g,'_')); return v.startsWith('sektor_') ? String(k||'').replace(/-/g,' ') : v; };
const seviye = n => `<div style="display:flex;align-items:center;gap:4px">${[1,2,3,4,5].map(i=>`<i style="width:22px;height:5px;background:${i<=n?'var(--kemik2)':'var(--lac3)'}"></i>`).join('')}<b class="etiket" style="margin-left:8px;color:var(--kemik)">${esc(T('seviye')[n]||'?')}</b></div>`;
const zlink = (u, t) => /^https?:\/\//.test(u||'') ? `<a href="${esc(u)}" target="_blank" rel="noopener">${esc(t||u)}</a>` : esc(t||u||'');
const DAD = {'oturdu':['an-c','oturdu'],'ogreniliyor':['sari-c','ogreniliyor'],'denenmedi':['','denenmedi'],'bize-uymaz':['','bizeUymaz'],'denendi-tuttu':['an-c','oturdu'],'denendi-tutmadi':['sari-c','ogreniliyor']};
function liste(){
  const L = V.lonca||[], aktif = L.filter(z=>z.durum!=='arsiv'), ars = L.filter(z=>z.durum==='arsiv'), top = k => L.reduce((n,z)=>n+((z.sayilar||{})[k]||0),0);
  const kart = z => { const s = z.sayilar||{}; return `<article class="kart tik" data-alanac="${esc(z.id)}" data-tikla="1" style="${z.durum==='arsiv'?'opacity:.6':''}">
    <div class="etiket">${esc(sektor(z.sektor))}</div><h3>${esc(z.ad)}</h3>${seviye(z.seviye||1)}<p>${esc(z.ozet||'')}</p>
    <div class="etiket" style="text-transform:none;letter-spacing:.02em">${s.usta||0} ${T('usta')} · ${s.yontem_tuttu||0} ${T('oturdu')} · ${s.yontem_ogreniliyor||0} ${T('ogreniliyor')} · ${s.kaynak||0} ${T('kaynak')} · ${s.kayit||0} ${T('kayit')}</div>
    ${z.sonraki_seviye&&z.durum!=='arsiv'?`<div class="sol-cizgi kir-c" style="font-size:var(--t-3)"><b>${T('ustSeviye')}:</b> <span class="soluk">${esc(z.sonraki_seviye)}</span></div>`:''}</article>`; };
  return `<div class="etiket" style="margin-bottom:14px">${T('ozetSay', aktif.length, top('usta'), top('kaynak'), top('kayit'))}</div>
    ${L.length?`<div class="izgara">${aktif.map(kart).join('')}</div>${ars.length?`<h2 class="b-orta" style="margin:32px 0 12px">${T('arsivZanaat')}</h2><div class="izgara">${ars.map(kart).join('')}</div>`:''}`:`<div class="bos">${T('alanYok')}</div>`}`;
}
function detay(z){
  const s = z.sayilar||{}, alan = (z.klasor||'').split('/').pop();
  const l2 = (b, l) => (l||[]).length ? `<div style="font-size:var(--t-3);margin-top:6px"><b>${b}</b><ul style="margin:2px 0 0 18px">${l.map(x=>`<li>${esc(x)}</li>`).join('')}</ul></div>` : '';
  const deneme = dn => { const a = dn.aar||{}; return `<div class="panel" style="padding:12px;margin-top:8px"><div class="etiket">${esc(dn.tarih||'')} · ${T('bizimGoz')} ${'●'.repeat(dn.zanaat_puani||0)}${'○'.repeat(5-(dn.zanaat_puani||0))}${dn.dis_sonuc?` · ${T('disSonuc')}: ${esc(dn.dis_sonuc)}`:''}</div><div style="margin-top:4px">${esc(dn.ne_yaptik||'')}</div>${dn.sahibi_yorumu?`<blockquote class="sol-cizgi kir-c">${esc(dn.sahibi_yorumu)}</blockquote>`:''}${a.neden?`<div><b>${T('nedenBoyle')}:</b> ${esc(a.neden)}</div>`:''}${a.sonraki?`<div><b>${T('dogrusu')}:</b> ${esc(a.sonraki)}</div>`:''}</div>`; };
  const bl = (bas, ic) => `<div class="panel"><div class="b-kucuk" style="margin-bottom:10px">${bas}</div>${ic}</div>`;
  const ustalar = (z.ustalar||[]).map(u=>`<div class="sol-cizgi"><b>${zlink(u.link,u.ad)}</b>${u.dogrulandi?` <span class="cip kucuk durgun an-c">${T('dogrulandi')}</span>`:''}<div style="font-size:var(--t-4)">${esc(u.ne||'')}</div>${u.imza?`<div class="soluk" style="font-size:var(--t-3)">${T('imza')}: ${esc(u.imza)}</div>`:''}${(u.araclar||[]).length?`<div class="dugmeler" style="margin-top:4px">${u.araclar.map(x=>`<span class="cip kucuk durgun">${esc(x)}</span>`).join('')}</div>`:''}</div>`).join('') || `<div class="bos">${T('yok')}</div>`;
  const yontem = (z.yontemler||[]).map(y=>{ const d = DAD[y.durum]||DAD.denenmedi, dn = y.denemeler||[]; return `<div class="sol-cizgi"><div class="ust-sira"><b>${esc(y.baslik)}</b><span class="cip kucuk durgun ${d[0]}">${T(d[1])}</span></div><div style="font-size:var(--t-4)">${esc(y.ozet||'')}</div>${l2(T('nasilYapiyor'), y.ustalar_ornek)}${l2(T('anahtar'), y.anahtar_noktalar)}${l2(T('sikHata'), y.sik_hatalar)}${dn.length?`<details style="margin-top:6px"><summary class="etiket">${T('denemeler', dn.length)}</summary>${dn.map(deneme).join('')}</details>`:''}</div>`; }).join('') || `<div class="bos">${T('yok')}</div>`;
  const kaynak = [...(z.kaynaklar||[])].reverse().map(k=>`<div class="sol-cizgi"><span class="cip kucuk durgun">${esc(k.tur||'')}</span> <b>${zlink(k.link,k.baslik)}</b>${k.yil?` <span class="soluk">(${esc(String(k.yil))})</span>`:''}<div style="font-size:var(--t-4)">${esc(k.neden||'')}</div><div class="etiket">${esc(k.eklendi||'')} · ${esc(k.ekleyen||'')}</div></div>`).join('') || `<div class="bos">${T('yok')}</div>`;
  const kayit = (z.son_kayitlar||[]).map(k=>`<div class="sol-cizgi"><div class="etiket">${esc(kisalt(String(k.tarih||''),10))} · ${esc(k.tur||'')}</div><div style="font-size:var(--t-4)">${esc(k.durum||'')}</div>${k.karar?`<div class="soluk">${esc(k.karar)}</div>`:''}${k.ders?`<div style="font-size:var(--t-3)"><b>${T('ders')}:</b> ${esc(k.ders)}</div>`:''}</div>`).join('') || `<div class="bos">${T('yok')}</div>`;
  const madde = l => (l||[]).length ? l.map(x=>`<div class="sol-cizgi" style="font-size:var(--t-4)">${esc(x)}</div>`).join('') : `<div class="bos">—</div>`;
  return `<div class="dugmeler" style="margin:0 0 16px"><button class="cip" data-alangeri="1">${T('geri')}</button></div>
    <div class="etiket">${esc(sektor(z.sektor))} · ${s.kayit||0} ${T('kayit')} · ${s.duzeltme||0} ${T('duzeltme')} · ${T('guncelleme')} ${esc(z.guncelleme||'')}</div>
    <h2 class="b-orta" style="font-size:var(--t-8);margin:8px 0 12px">${esc(z.ad)}</h2>${seviye(z.seviye||1)}
    <p style="font-size:var(--t-5);margin-top:12px;color:var(--kemik2);max-width:800px">${esc(z.ozet||'')}</p>
    <div class="sol-cizgi" style="margin-top:10px"><b>${T('nedenSeviye')}:</b> ${esc(z.seviye_neden||'')}</div>${z.sonraki_seviye?`<div class="sol-cizgi kir-c"><b>${T('ustIcin')}:</b> ${esc(z.sonraki_seviye)}</div>`:''}
    <div class="iki" style="margin-top:20px;gap:16px">${bl(T('ustalar'), ustalar)}${bl(T('yontemler'), yontem)}${bl(T('saglamKaynak'), kaynak)}${bl(T('sonKayit'), kayit)}${bl(T('urunFikir'), madde(z.urun_fikirleri)+`<div class="b-kucuk" style="margin:16px 0 8px">${T('olcut')}</div>`+madde(z.olcutler))}
      ${bl(T('hesaplar'), `${(z.hesaplar||[]).length?`<div class="dugmeler" style="margin:0">${z.hesaplar.map(h=>`<span class="cip kucuk durgun">${esc(h)}</span>`).join('')}</div>`:'<div class="bos">—</div>'}${alan?`<div class="b-kucuk" style="margin:16px 0 8px">${T('dosyalar')}</div><div class="dugmeler" style="margin:0">${['KONTROL','HATALAR','BASARILAR','USTALIK','KAYNAKLAR'].map(d=>`<button class="cip kucuk ${mdAcik===alan+'|'+d?'on':''}" data-zmd="${esc(alan)}|${d}">${esc(T('zd')[d]||d)}</button>`).join('')}</div>`:''}`)}</div>
    ${mdAcik?`<article class="md panel" id="alan-md" style="margin-top:16px"></article>`:''}`;
}
/* MY RULES (KURAL-KATMANLARI §3-4, the owner's 20 Oct request): 8 base guards fixed, the rest is the person's. Sentence -> read back -> conflict ->
   effect -> Save / Try for 7 days / Cancel. Data: GET/POST /api/v2/my-rules (pano_core/ayarlar.py). Applying a rule is the rule engine's job. */
let KR = null, onizleme = null, krMetin = '', krYerine = '';
async function krAl(){ try{ const r = await fetch('/api/v2/my-rules'); KR = r.ok ? await r.json() : null; }catch(_){ KR = null; } }
const rozet = (t, c='') => `<span class="cip kucuk durgun ${c}">${esc(t)}</span>`;
function geriOku(k){ const c = k.kosul||{};
  return k.eylem==='harcama' ? T('kr_harcama', c.tek_sefer_en_cok, c.gunluk_toplam_en_cok) : k.eylem==='kelime' ? T('kr_kelime', (c.yasak_kelime||[]).join(', '))
    : k.eylem==='bildirim' ? T('kr_bildirim', c.sessiz_baslangic, c.sessiz_bitis) : k.eylem==='model' ? T('kr_model') : T('kr_serbest'); }
function onizlemeKart(o){
  const k = o.kural;
  if(k.tur==='cekirdek'){ const m = T('kr_'+k.cekirdek.toLowerCase()) || [];
    return `<div class="panel kr-koruma" role="status"><div class="b-kucuk">${esc(m[0])}</div>
      <div class="kr-dort"><div><b>${T('kr_neden')}:</b> ${esc(m[1])}</div><div><b>${T('kr_neYap')}:</b> ${esc(m[2])}</div></div>
      <div class="dugmeler">${m[4]?`<button class="dug kucuk" data-krguvenli="${esc(m[4])}">${esc(m[3])} →</button>`:`<button class="dug ikinci kucuk" data-krvazgec="1">${esc(m[3])}</button>`}<button class="cip kucuk" data-krvazgec="1">${T('kr_vazgec')}</button></div></div>`; }
  const ck = o.cakisma.map(c => `<div class="sol-cizgi sari-c" style="font-size:var(--t-4)">${esc(T('kr_'+c.kod, c.profil_tavan ?? c.etkin, c.etkin))}</div>`).join('');
  const e = o.etki||{};
  return `<div class="panel kr-onizleme"><div class="dugmeler" style="margin:0 0 8px">${rozet(T('kr_sen'))}${rozet(T(k.uygulama==='kod'?'kr_kod':'kr_metin'), k.uygulama==='kod'?'an-c':'sari-c')}</div>
    <div style="font-size:var(--t-5)">${esc(geriOku(k))}</div>${ck}
    <div class="soluk" style="font-size:var(--t-3);margin-top:8px">${esc(T('kr_etki', e.projeler||0, e.onay_bekleyen||0))}${e.tutarli_kart?' '+esc(T('kr_gecerdi', e.kendiliginden_gecerdi||0, e.tutarli_kart)):''}</div>
    ${krYerine ? `<div class="soluk" style="font-size:var(--t-3);margin-top:6px">${esc(T('kr_yerine', ((KR.varsayilanlar||[]).find(r=>r.id===krYerine)||{})[A.dil]||krYerine))}</div>` : ''}
    <details class="kr-son10" ${(e.son10||[]).length?'open':''}><summary class="etiket">${T('kr_son10')}</summary>${(e.son10||[]).length ? `<table class="tablo"><tbody>${e.son10.map(r=>`<tr><td>${esc(r.is)}</td><td></td><td>${esc((T('kr_f')||{})[r.fark]||r.fark)}</td></tr>`).join('')}</tbody></table>` : `<p class="soluk">${T('kr_son10Yok')}</p>`}</details>
    <div class="dugmeler" style="margin-top:10px"><button class="dug kucuk" data-krekle="0">${T('kr_kaydet')}</button><button class="dug ikinci kucuk" data-krekle="1">${T('kr_gozlem')}</button><button class="cip kucuk" data-krvazgec="1">${T('kr_vazgec')}</button></div></div>`;
}
function kurallarim(){
  if(!KR) return `<div class="bos">${T('kr_hata')}</div>`;
  const L = KR.liste||[], tr = A.dil==='tr', ad = x => (x||{})[A.dil] || (x||{}).en || '';
  const kural = r => `<div class="satir" style="grid-template-columns:minmax(0,1fr) auto"><div><div style="font-size:var(--t-4)">“${esc(r.kaynak_metin)}”</div><div class="soluk" style="font-size:var(--t-3)">${esc(geriOku(r))}</div>
      <div class="dugmeler" style="margin:4px 0 0">${rozet(T('kr_sen'))}${rozet(T(r.uygulama==='kod'?'kr_kod':'kr_metin'), r.uygulama==='kod'?'an-c':'sari-c')}${r.durum==='gozlem'?rozet(T('kr_gozlemde', guzelTarih(r.gozlem_bitis)),'sari-c'):rozet(T('kr_acik'),'an-c')}</div></div>
      <button class="cip kucuk" data-krarsiv="${esc(r.id)}">${T('kr_arsivle')}</button></div>`;
  return `<div class="not-kutu" style="margin-bottom:14px">${T('kr_ne')}</div>
    <div class="panel"><label class="b-kucuk" for="kr-metin">${T('kr_yaz')}</label>
      <div class="mini-form" style="margin-top:8px"><input id="kr-metin" maxlength="300" placeholder="${esc(T('kr_ph'))}" value="${esc(krMetin)}"><button class="dug kucuk${onizleme?' ikinci':''}" data-kronizle="1">${T('kr_onizle')}</button></div>
      ${onizleme ? onizlemeKart(onizleme) : ''}</div>
    <h2 class="b-orta" style="margin:28px 0 10px">${T('kr_liste', L.length)}</h2>
    <div class="dugmeler" style="margin:0 0 10px"><span class="etiket">${T('kr_surum', KR.surum||1)}</span>${KR.gecmis?`<button class="cip kucuk" data-krgeri="1">↶ ${T('kr_geri')}</button>`:''}</div>
    ${L.length ? `<div class="liste">${L.map(kural).join('')}</div>` : `<div class="bos">${T('kr_yok')}</div>`}${KR.arsiv?`<div class="etiket" style="margin-top:6px">${T('kr_arsivde', KR.arsiv)}</div>`:''}
    ${(KR.profiller||[]).length ? `<h2 class="b-orta" style="margin:28px 0 6px">${T('kr_profil')}</h2><p class="soluk" style="margin:0 0 10px">${T('kr_profilP')}</p>
      <div class="secenekler">${KR.profiller.map(p=>`<button class="secenek ${KR.profil===p.id?'on':''}" aria-pressed="${KR.profil===p.id}" data-krprofil="${esc(p.id)}"><b>${esc(ad(p.name))}</b><span>${esc(ad(p.for))}</span></button>`).join('')}</div>` : ''}
    ${(KR.varsayilanlar||[]).length ? `<details style="margin-top:24px"><summary class="b-orta" style="font-size:var(--t-7)">${T('kr_varsayilan', KR.varsayilanlar.length)}</summary><p class="soluk">${T('kr_varsayilanP')}</p>
      <div class="liste">${KR.varsayilanlar.map(r=>{ const kapali = (KR.kapali||[]).includes(r.id); return `<div class="satir" style="grid-template-columns:minmax(0,1fr) auto;${kapali?'opacity:.7':''}"><div><div style="font-size:var(--t-4)">${esc(r[A.dil]||r.en)}</div><div class="soluk" style="font-size:var(--t-3)">${T('kr_kapatirsan')} ${esc(ad(r.if_off))}</div></div>
        <span class="dugmeler" style="margin:0"><button class="cip kucuk" data-krduzenle="${esc(r.id)}">${T('kr_duzenle')}</button><button class="cip kucuk ${kapali?'':'an-c'}" aria-pressed="${!kapali}" data-krvars="${esc(r.id)}" data-acik="${kapali?1:0}">${kapali?T('kr_kapali'):T('kr_acik')}</button></span></div>`; }).join('')}</div></details>` : ''}
    <h2 class="b-orta" style="margin:28px 0 6px">${T('kr_cekirdek')}</h2><p class="soluk" style="margin:0 0 10px">${T('kr_cekirdekP')}</p>
    <div class="liste">${(T('kr_c')||[]).map((c,i)=>`<div class="satir" style="grid-template-columns:auto minmax(0,1fr)"><span class="etiket">🔒 ${i+1}</span><div style="font-size:var(--t-4)">${esc(c)}</div></div>`).join('')}</div>`;
}
async function krGonder(govde){ try{ const r = await post('/api/v2/my-rules', govde); await krAl(); return r; }catch(_){ tost(T('kr_hata')); return null; } }
BOLUM.kurallar = {
  alt: [['alanlar','kr_alanlar'],['kurallarim','kr_kurallarim']],
  async ciz(a){ if(a==='kurallarim'){ await krAl(); return bolumBas('kurallar') + kurallarim(); }
    const z = secili && (V.lonca||[]).find(x=>x.id===secili); return bolumBas('kurallar') + (z ? detay(z) : liste()); },
  girdi(e){ if(e.target.id==='kr-metin') krMetin = e.target.value; },
  async sonra(){ if(mdAcik && $('#alan-md')){ const [a, d] = mdAcik.split('|'); await mdYukle($('#alan-md'), `/api/zanaat-md?alan=${encodeURIComponent(a)}&dosya=${d}`); } },
  async tikla(e, t){
    if(t.dataset.alanac){ secili = t.dataset.alanac; mdAcik = null; ciz(); return scrollTo({top:0}); }
    if(t.dataset.alanacgeri){ secili = null; mdAcik = null; return ciz(); }
    if(t.dataset.zmd){ mdAcik = mdAcik===t.dataset.zmd ? null : t.dataset.zmd; return ciz(); }
    if(t.dataset.kronizle){ krMetin = ($('#kr-metin')||{}).value||''; if(krMetin.trim().length<4) return $('#kr-metin').focus(); onizleme = await krGonder({islem:'onizle', metin:krMetin}); return ciz(); }
    if(t.dataset.krguvenli){ krMetin = t.dataset.krguvenli; onizleme = await krGonder({islem:'onizle', metin:krMetin}); return ciz(); }
    if(t.dataset.krvazgec){ onizleme = null; krYerine = ''; return ciz(); }
    if(t.dataset.krekle){ const r = await krGonder({islem:'ekle', metin:krMetin, gozlem:t.dataset.krekle==='1', ...(krYerine?{yerine:krYerine}:{})}); if(r && r.kaydedildi){ tost(T('kr_kaydedildi')); onizleme = null; krMetin = ''; krYerine = ''; } return ciz(); }
    if(t.dataset.krduzenle){ const r = (KR.varsayilanlar||[]).find(x=>x.id===t.dataset.krduzenle)||{}; krYerine = r.id||''; krMetin = r[A.dil]||r.en||''; onizleme = await krGonder({islem:'onizle', metin:krMetin}); await ciz(); const i = $('#kr-metin'); if(i){ i.scrollIntoView({block:'center'}); i.focus(); } return; }
    if(t.dataset.krgeri){ const r = await krGonder({islem:'geri'}); if(r) tost(T('kr_geriOldu')); return ciz(); }
    if(t.dataset.krarsiv){ await krGonder({islem:'arsivle', id:t.dataset.krarsiv}); return ciz(); }
    if(t.dataset.krprofil){ await krGonder({islem:'profil', id:t.dataset.krprofil}); return ciz(); }
    if(t.dataset.krvars){ await krGonder({islem:'varsayilan', id:t.dataset.krvars, acik:t.dataset.acik==='1'}); return ciz(); }
  }
};
})();
