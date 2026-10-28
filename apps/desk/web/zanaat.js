/* Ellipix · İÇERİK ZANAATI: 10 kontrol (yukselis-13 "Rota'ya eklenecek 10", karar #228). Modelsiz; her kontrol
   {kod, durum: 'tamam'|'uyari'|'dur'|'bilgi', tr, en} döner. İçerik kartında "İçerik kontrolü" katlamasında görünür.
   Saf mantık: DOM yok, böylece testte node ile çalıştırılır (tests/test_desk_product_face.py). */
(function(kok){
  const fold = s => String(s||'').replace(/[Iİı]/g,'i').toLocaleLowerCase('tr').normalize('NFD').replace(/[̀-ͯ]/g,'');
  const ilkCumle = m => String(m||'').trim().split(/(?<=[.!?…])\s+|\n/)[0] || '';
  const kelime = s => String(s||'').trim().split(/\s+/).filter(Boolean).length;
  const YASAK = /(takip ?(et|edene)? ?(geri|bırak|birak)|follow ?(for|4) ?follow|f4f|s4s|sub ?(4|for) ?sub|beğeni ?(grubu|pod)|begeni ?(grubu|pod)|etkileşim grubu|etkilesim grubu|engagement pod|\bpod\b|takipçi (satın|al)|takipci (satin|al)|buy (followers|likes|views)|beğen(i)? ?(at|yap)?(ana|ene)? (hediye|çekiliş)|like (to|and) win|hesap sat|sell (my )?account|toplu dm|mass dm|otomatik (yorum|beğeni|takip)|auto(-| )?(comment|like|follow))/i;
  const IS_BIRLIGI = /(sponsor|iş ?birliği|is ?birligi|reklam|ücretli|ucretli|hediye edildi|marka ile|brand deal|paid partnership|#ad\b|gifted|promo kod|indirim kodu|discount code)/i;
  const ETIKET = /(#?reklam\b|#?işbirliği|#?isbirligi|iş birliği|is birligi|#ad\b|paid partnership|sponsorlu)/i;
  const YAVAS = /^(merhaba|selam|herkese|bugün (size|sizlere)|hi (everyone|guys)|hello|today i('m| am| will))/i;
  const PLATFORM = {
    instagram: {tr:'Instagram Reels: izlenme süresi, paylaşım ve kaydetme sayılır; ilk 3 saniyede sebep ver.', en:'Instagram Reels: watch time, shares and saves count; give a reason in the first 3 seconds.'},
    tiktok: {tr:'TikTok: tamamlama ve yeniden izleme öne çıkar; döngü kapanışı işe yarar.', en:'TikTok: completion and rewatches lead; a looping ending helps.'},
    youtube: {tr:'YouTube Shorts: izlenme oranı ve kaydırmadan kalma; başlık ve ilk kare birlikte çalışır.', en:'YouTube Shorts: viewed vs swiped away; title and first frame work together.'},
    x: {tr:'X: ilk satır ve yanıtlar; bağlantıyı ilk gönderiye değil yanıta koy.', en:'X: the first line and replies; put the link in a reply, not the first post.'}
  };
  function kontrol(x, ctx){
    x = x || {}; ctx = ctx || {};
    const metin = String(x.metin||''), f = fold(metin), kanca = String(x.kanca || ilkCumle(metin)), out = [];
    const ekle = (kod, durum, tr, en) => out.push({kod, durum, tr, en});
    // 1 cover: centre safe area, readable text (<= 4 words), three crops
    const kap = String(x.kapak_metni || x.kapak || '');
    if(!kap) ekle('kapak', 'bilgi', 'Kapak yazısı yok. Küçük ekranda en çok 4 kelime, ortada; 9:16, 4:5 ve 1:1 kırpmada okunur kalsın.', 'No cover text. On a small screen at most 4 words, centred; readable in 9:16, 4:5 and 1:1 crops.');
    else if(kelime(kap) > 4) ekle('kapak', 'uyari', `Kapak yazısı ${kelime(kap)} kelime; küçük ekranda okunmaz. En çok 4 kelimeye indir, ortaya al.`, `Cover text is ${kelime(kap)} words; unreadable on a phone. Cut to 4 words and centre it.`);
    else ekle('kapak', 'tamam', 'Kapak yazısı kısa; ortada ve 3 kırpmada okunur olduğuna bak.', 'Cover text is short; check it stays centred and readable in 3 crops.');
    // 2 hook scorer: first 2 seconds (first sentence)
    let puan = 0; const kf = fold(kanca);
    if(kelime(kanca) && kelime(kanca) <= 10) puan++;
    if(/\?/.test(kanca)) puan++;
    if(/\d/.test(kanca)) puan++;
    if(/(ama|fakat|yerine|değil|degil|yanlış|yanlis|but|instead|wrong|never|hiç|hic)/.test(kf)) puan++;
    if(!YAVAS.test(kanca.trim())) puan++;
    ekle('kanca', puan >= 3 ? 'tamam' : 'uyari', `Kanca puanı ${puan}/5 (kısa, soru, sayı, karşıtlık, yavaş giriş yok).${puan < 3 ? ' İlk 2 saniyeye bir soru ya da sayı koy.' : ''}`, `Hook score ${puan}/5 (short, question, number, contrast, no slow intro).${puan < 3 ? ' Put a question or a number in the first 2 seconds.' : ''}`);
    // 3 calendar suggestion: from the dates of earlier posts
    const tarihler = (ctx.tarihler||[]).map(t => new Date(String(t).slice(0,10))).filter(d => !isNaN(d)).sort((a,b) => a-b);
    if(tarihler.length >= 2){ const gun = (tarihler[tarihler.length-1] - tarihler[0]) / 864e5 + 1, haftada = tarihler.length / Math.max(1, gun/7);
      ekle('takvim', haftada > 7 ? 'uyari' : 'bilgi', haftada > 7 ? `Haftada ~${Math.round(haftada)} paylaşım; sürdürmek zor. Haftada 3 sabit gün öneriyoruz.` : `Haftada ~${Math.round(haftada*10)/10} paylaşım. 3 sabit gün (ör. Sal, Per, Paz) düzeni en kolay sürer.`, haftada > 7 ? `~${Math.round(haftada)} posts a week; hard to keep up. We suggest 3 fixed days.` : `~${Math.round(haftada*10)/10} posts a week. Three fixed days (e.g. Tue, Thu, Sun) is easiest to keep.`); }
    else ekle('takvim', 'bilgi', 'Takvim için en az 2 paylaşım gerekir; başlangıçta haftada 3 sabit gün öner.', 'A calendar needs at least 2 posts; start with 3 fixed days a week.');
    // 4 platform difference
    const pl = Object.keys(PLATFORM).filter(k => (fold(x.hedef) + ' ' + fold(x.platform||'')).includes(k));
    ekle('platform', 'bilgi', (pl.length ? pl : ['instagram','tiktok','youtube']).map(k => PLATFORM[k].tr).join(' '), (pl.length ? pl : ['instagram','tiktok','youtube']).map(k => PLATFORM[k].en).join(' '));
    // 5 stats post-mortem: read watch time and shares, not views
    const o = x.olcum || {};
    if(o.izlenme != null){ const pay = Number(o.paylasim||0) + Number(o.kaydetme||0), oran = o.izlenme ? pay / o.izlenme : 0;
      ekle('otopsi', oran < 0.01 ? 'uyari' : 'tamam', `İzlenme değil, izleme süresi ve paylaşım oku: paylaşım+kaydetme oranı %${(oran*100).toFixed(1)}.${o.izleme_suresi!=null?` Ortalama izleme ${o.izleme_suresi} sn.`:''}`, `Read watch time and shares, not views: share+save rate ${(oran*100).toFixed(1)}%.${o.izleme_suresi!=null?` Average watch ${o.izleme_suresi} s.`:''}`); }
    else ekle('otopsi', 'bilgi', '48 saat sonra izleme süresi, paylaşım ve kaydetmeyi gir; izlenme tek başına yanıltır.', 'After 48 hours enter watch time, shares and saves; views alone mislead.');
    // 6 account setup checklist (one-off)
    ekle('hesap', ctx.hesapHazir ? 'tamam' : 'bilgi', 'Hesap kurulum listesi: profesyonel hesap, tek cümlelik profil yazısı, tek bağlantı, iletişim düğmesi, kategori.', 'Account checklist: professional account, one-line bio, one link, contact button, category.');
    // 7 story plan: 3 stories + a reply trigger
    ekle('story', 'bilgi', `Story planı: 1 merak ("${kisa(kanca)}"), 2 süreç, 3 soru çıkartması (yanıt tetikler).`, `Story plan: 1 curiosity ("${kisa(kanca)}"), 2 process, 3 question sticker (invites replies).`);
    // 8 collaboration label (Turkish rule from 1 Aug 2026)
    if(IS_BIRLIGI.test(metin) && !ETIKET.test(metin)) ekle('isbirligi', 'uyari', 'İş birliği ya da reklam gibi görünüyor ama etiket yok. Başa "Reklam / İş birliği" yaz.', 'Looks like a paid partnership but has no label. Add "Ad / Paid partnership" at the start.');
    else ekle('isbirligi', 'tamam', IS_BIRLIGI.test(metin) ? 'İş birliği etiketi var.' : 'İş birliği değil; etiket gerekmiyor.', IS_BIRLIGI.test(metin) ? 'Partnership label present.' : 'Not a partnership; no label needed.');
    // 9 retention / edit: a new piece of information per scene, hook in the first 2 seconds
    const sahne = Array.isArray(x.sahneler) ? x.sahneler.length : 0, sure = Number(x.sure_sn || 0);
    if(sahne && sure){ const ort = sure / sahne; ekle('tutma', ort > 5 ? 'uyari' : 'tamam', `Sahne başına ${ort.toFixed(1)} sn${ort > 5 ? '; 5 sn üstü sahnede izleyici kayar, araya yeni bilgi koy.' : '; her sahnede yeni bir bilgi olsun.'}`, `${ort.toFixed(1)} s per scene${ort > 5 ? '; above 5 s viewers swipe, add new information.' : '; give each scene a new piece of information.'}`); }
    else ekle('tutma', 'bilgi', 'Kurgu kartında her sahneye bir yeni bilgi ve ilk 2 saniyede kanca koy.', 'In the edit card give each scene one new piece of information and a hook in the first 2 seconds.');
    // 10 banned-tactic shield: never suggested, never measured
    if(YASAK.test(metin)) ekle('yasakli', 'dur', 'Bu yol platform kurallarına aykırı (etkileşim grubu, takip-bırak, satın alma ya da otomasyon); hesap kapatılabilir. Temiz yoldan gidelim.', 'This breaks platform rules (engagement pods, follow-unfollow, buying or automation); the account can be closed. Let us take the clean route.');
    else ekle('yasakli', 'tamam', 'Platform kuralına aykırı taktik yok.', 'No tactic that breaks platform rules.');
    return out;
  }
  function kisa(s){ s = String(s||''); return s.length > 40 ? s.slice(0, 39) + '…' : s; }
  kok.zanaatKontrol = kontrol;
  kok.zanaatKodlar = ['kapak','kanca','takvim','platform','otopsi','hesap','story','isbirligi','tutma','yasakli'];
})(typeof window !== 'undefined' ? window : globalThis);
