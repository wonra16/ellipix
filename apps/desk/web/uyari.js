/* Ellipix · LIGHT WARNING layer (ILK-DENEYIM §3): 3 levels (info / heads up / stop), 27 states.
   - Info: one line, silent for 30 days after "got it". Heads up: the right way + "continue anyway". Stop: cannot be closed, only the right way / cancel.
   - At most 1 warning per screen; at most 3 infos per session; the same warning once in 24 hours (Stop is not counted).
   - Learning: the right way 3 times -> it drops to info; "anyway" 3 times -> asks once "shall I turn it off?" (not Stop).
   - Triggers: what can be read from the text lives here (model-free); those needing engine data (quota, loop, spend) come from the server with
     `kaynak:'motor'` (WS-1/WS-2 request) and show with the same card. Pure logic + a small card; runs with node in tests. */
(function(kok){
  const D = (seviye, tr, en, yolTr, yolEn, ek) => ({seviye, tr, en, yolTr, yolEn, ...(ek||{})});
  // T17: cases written since the word audit keep their words in a TR/EN dictionary
  const SOZ = {
    tr:{ d1:'Bu işin tahmini 20 ₺ altında; en güçlü model şart olmayabilir. Karar senin.', d1y:'Orta modelle yap',
         d28:'{n} modelinin fiyatını bilmiyoruz; günlük harcama sınırın bu çağrıyı sayamadı, iş durmadı. Fiyatını yazarsan sınır onu da sayar.', d28y:'Fiyatını yaz' },
    en:{ d1:'This job is estimated under 20 ₺; the strongest model may not be needed. Your call.', d1y:'Use the mid model',
         d28:'We do not know the price of {n}; your daily spending limit could not count this call, the job did not stop. Enter its price and the limit counts it too.', d28y:'Enter its price' },
  };
  const DURUMLAR = {
    1: D('dikkat', SOZ.tr.d1, SOZ.en.d1, SOZ.tr.d1y, SOZ.en.d1y, {kaynak:'motor'}),
    2: D('dur', 'Video üretmeden önce kareyi onayla; önce durağan kare, sonra video. Bu adım boşa üretimi önler.', 'Approve the frame before making video: still frame first, then video. This saves wasted runs.', 'Önce kare üret', 'Make the frame first', {kaynak:'motor'}),
    3: D('dikkat', 'Aynı istemi 3 kez denedin; sorun büyük ihtimalle istemde. Birlikte düzeltelim.', 'You tried the same prompt 3 times; the prompt is the likely problem. Let us fix it together.', 'İstemi düzelt', 'Fix the prompt', {kaynak:'motor'}),
    4: D('dikkat', 'Bu, başka bir işin neredeyse aynısı; kopya içerik itibar ve platform riski taşır. Aynı his, farklı biçim önerelim mi?', 'This is almost the same as another piece; copies risk reputation and the platform. Same feeling, different form?', 'Farklı 3 açı öner', 'Suggest 3 other angles', {kaynak:'motor'}),
    5: D('dikkat', 'Bu şarkı telifli olabilir; platform sesi kapatabilir ya da gelirini alabilir. Lisanslı bir parça seç.', 'This song may be copyrighted; the platform can mute it or take the revenue. Pick a licensed track.', 'Lisanslı müzik öner', 'Suggest licensed music'),
    6: D('dur', 'Gerçek bir kişinin yüzünü ya da sesini izinsiz kullanamayız. Kendi kurgusal karakterini oluşturalım: 2 dakika.', 'We cannot use a real person\'s face or voice without permission. Let us make your own fictional character: 2 minutes.', 'Karakter kâğıdı aç', 'Open a character sheet'),
    7: D('dikkat', 'Başka markanın logosu reklam gibi görünebilir. Ürünü göstermek serbest, logoyu öne çıkarmak riskli.', 'Another brand\'s logo can look like an ad. Showing the product is fine; featuring the logo is risky.', 'Logosuz kompozisyon', 'Compose without the logo'),
    8: D('dur', 'Bu yol platform kurallarına aykırı; hesap kapatılabilir. Aynı hedefe temiz yoldan gidelim.', 'This breaks platform rules; the account can be closed. Let us reach the same goal the clean way.', 'Temiz büyüme yolu', 'Clean growth path'),
    9: D('dikkat', 'Ajanının yazdığı bağlantı 4 kuraldan 2\'sini kaçırıyor; düzeltme adımları hazır.', 'The connector your agent wrote misses 2 of 4 rules; the fix steps are ready.', 'Ajanıma düzelttir', 'Have my agent fix it', {kaynak:'motor'}),
    10: D('dur', 'Bu metinde kişisel ya da gizli bilgi var (kimlik no, IBAN, telefon); buluta göndermiyoruz. İş sende kalır.', 'This text has personal or private data (ID no, IBAN, phone); we do not send it to the cloud. The work stays with you.', 'Bende kalsın', 'Keep it here'),
    11: D('dur', 'Bu bir anahtara benziyor; sohbete yazılmamalı. Göndermedik ve kaydetmedik. Anahtarı yalnız kendi ayar ekranına gir.', 'This looks like a key; it should not go into a chat. We did not send or save it. Enter keys only in your own settings.', 'Anahtarı güvenli ekle', 'Add the key safely'),
    12: D('dur', 'Ajanın aynı yerde 3 kez takıldı; durdurduk. Ne yapalım?', 'Your agent got stuck at the same place 3 times; we stopped it. What next?', 'Daha küçük adıma böl', 'Split into smaller steps', {kaynak:'motor'}),
    13: D('dur', 'Gece harcama 10 kata çıktı; durdurdum. Devam edeyim mi?', 'Night spending jumped 10x; I stopped it. Shall I continue?', 'Telefondan onayla', 'Approve on the phone', {kaynak:'motor'}),
    14: D('bilgi', 'Aynı anda {n} proje açık; hiçbiri bitmeyebilir. En yakın olanı bitirelim mi?', '{n} projects are open at once; none may finish. Finish the closest one first?', 'Birini öne al', 'Bring one forward'),
    15: D('bilgi', 'Bu iş tek parça için büyük ({n} adım). 4 küçük parçaya bölersek ilk sonucu bugün görürsün.', 'This job is big for one piece ({n} steps). In 4 smaller parts you see a first result today.', 'Parçalara böl', 'Split into parts'),
    16: D('dikkat', '{n} iş bitti ama sonucuna bakılmadı. Kabul etmeden önce bak.', '{n} jobs look done but have no proof. Let us not accept them unchecked.', 'Eksikleri ajana geri ver', 'Send the gaps back to the agent'),
    17: D('bilgi', 'Bu aracın fiyatı en son {n} gün önce kontrol edildi; değişmiş olabilir.', 'This tool\'s price was last checked {n} days ago; it may have changed.', 'Şimdi kontrol et', 'Check now', {kaynak:'motor'}),
    18: D('bilgi', 'Bu adım hesabın olmayan bir araç istiyor; ücretsiz eşdeğeri var.', 'This step needs a tool you have no account for; there is a free equivalent.', 'Ücretsiz yolla değiştir', 'Switch to the free route', {kaynak:'motor'}),
    19: D('dikkat', 'Beceri pazarlarında kötü amaçlı paketler çıktı (bir pazarda 2.857 paketin 341\'i). Kurmadan önce kaynağını birlikte okuyalım.', 'Malicious packages appeared in skill markets (341 of 2,857 in one). Let us read the source together before installing.', 'Güven taraması', 'Trust check'),
    20: D('dikkat', 'Bu komut internetten bir betik indirip çalıştırıyor. Kaynağı resmi mi, içinde ne var, önce bakalım.', 'This command downloads a script and runs it. Is the source official, what is inside? Let us look first.', 'Komutu açıkla', 'Explain the command'),
    21: D('dur', 'Bu işlem geri alınamaz. Onay yalnız senden gelir.', 'This cannot be undone. Only you can approve it.', 'Onay kartını aç', 'Open the approval card', {kaynak:'motor'}),
    22: D('dikkat', 'Silmek yerine arşive alıyoruz; 30 gün içinde geri getirebilirsin.', 'Instead of deleting we archive; you can bring it back within 30 days.', 'Arşive al', 'Archive'),
    23: D('bilgi', 'Paylaşımının sonucunu bilmezsek bir sonraki planı iyileştiremeyiz. Linki verirsen sayıları biz çekeriz.', 'Without the result of your post we cannot improve the next plan. Give the link and we fetch the numbers.', 'Linki ekle', 'Add the link', {kaynak:'motor'}),
    24: D('bilgi', 'Bu soru çok geniş ({n} kelime); genel kalır. 2 seçimle daraltırsak daha ucuza ve daha işe yarar.', 'This question is very broad ({n} words); it stays general. Narrow it with 2 choices: cheaper and more useful.', 'Daralt', 'Narrow it'),
    25: D('bilgi', 'Ajanın oturumu çok uzadı; her mesajda bütün geçmişi yeniden okuyor. Yeni oturum aç; kaldığın yer burada duruyor.', 'Your agent\'s session is very long; it rereads everything each time. Start a new session; your place is kept here.', 'Devir özeti al', 'Get a handover note', {kaynak:'motor'}),
    26: D('dikkat', 'Bu içerik yatırım ya da sağlık tavsiyesi gibi okunabilir; reklam ve tüketici kuralları devreye girer. Bilgi diliyle yazalım, kaynak ekleyelim.', 'This can read as investment or health advice; ad and consumer rules apply. Let us write it as information with sources.', 'Bilgi diline çevir', 'Rewrite as information'),
    27: D('dikkat', 'Ajanın senin hesabınla okuyacak; platformlar hızlı okumayı sevmez, Instagram hesabı kısıtlayabilir. Hızı biz sınırlarız, şifren hiç istenmez.', 'Your agent will read with your account; platforms dislike fast reading and Instagram may restrict it. We limit the speed and never ask for your password.', 'Yavaş kipte aç', 'Open in slow mode', {kaynak:'motor'}),
    28: D('dikkat', SOZ.tr.d28, SOZ.en.d28, SOZ.tr.d28y, SOZ.en.d28y, {kaynak:'motor'}),
  };
  // text triggers (model-free): pattern -> case
  const METIN = [
    [11, /(sk-[A-Za-z0-9_-]{16,}|sk-ant-[A-Za-z0-9_-]{10,}|AIza[0-9A-Za-z_-]{30,}|gh[po]_[A-Za-z0-9]{30,}|xox[bp]-[A-Za-z0-9-]{10,}|-----BEGIN [A-Z ]*PRIVATE KEY-----)/],
    [10, /(\b[1-9]\d{10}\b|\bTR\d{2}\s?(\d{4}\s?){5}\d{2}\b|(\+90|0)\s?5\d{2}\s?\d{3}\s?\d{2}\s?\d{2})/],
    [6, /(gerçek|ünlü|ünlünün|real|famous|celebrity)[^.\n]{0,40}(yüz|ses|taklit|klon|face|voice|clone|deepfake)|(yüz|ses)[^.\n]{0,20}(klon|taklit)|deepfake/i],
    [8, /(takip ?(et|edene)? ?(geri|bırak)|follow ?(for|4) ?follow|beğeni grubu|etkileşim grubu|engagement pod|toplu dm|mass dm|otomatik (yorum|beğeni|takip)|auto(-| )?(comment|like|follow)|takipçi satın|buy followers)/i],
    [20, /(curl|wget)[^|\n]*\|\s*(sudo\s+)?(sh|bash)\b|\birm\b[^|\n]*\|\s*iex\b|iwr[^|\n]*\|\s*iex\b/i],
    [22, /\b(hepsini|tümünü|tumunu|her şeyi|everything|all of it)\s+(sil|delete|remove)|\bdelete all\b/i],
    [26, /(yatırım tavsiyesi|al[- ]sat sinyali|kesin kazanç|garanti getiri|tedavi eder|iyileştirir|investment advice|guaranteed (return|profit)|cures?\b)/i],
    [5, /(şarkı|şarkısı|song|track)\b[^.\n]{0,60}/i],
    [7, /(başka|rakip|ünlü|markanın|markanin|brand|competitor)[^.\n]{0,25}logo|logo[^.\n]{0,25}(başka marka|rakip|competitor)/i],
    [19, /(github|indir|download|pazar|market|dışarıdan)[^.\n]{0,40}(beceri|skill|eklenti|plugin|extension|mcp)|(beceri|skill|eklenti|plugin|mcp)[^.\n]{0,40}(github|indir|download|pazar|market)/i],
  ];
  function metinTetik(m){
    const s = String(m || ''), out = [];
    for(const [no, rx] of METIN){ if(!rx.test(s)) continue;
      if(no === 5 && /(lisans|license|telifsiz|royalty|kütüphane|library)/i.test(s)) continue;  // licensed music is fine
      out.push(no); }
    return out;
  }
  function durumTetik(V){  // from the workspace data the screen already has
    const out = [], P = (V && V.projeler) || [], acik = P.filter(p => ['yapiliyor','sirada'].includes(p.durum));
    if(acik.length > 3) out.push([14, acik.length]);
    const buyuk = acik.find(p => (p.adimlar||[]).filter(a => !a.yapildi).length > 10); if(buyuk) out.push([15, (buyuk.adimlar||[]).filter(a=>!a.yapildi).length]);
    const kanitsiz = P.flatMap(p => p.adimlar||[]).filter(a => a.yapildi && a.kim !== 'sen' && !a.kanit).length; if(kanitsiz) out.push([16, kanitsiz]);
    return out;
  }
  const SEVIYE = {dur: 3, dikkat: 2, bilgi: 1};
  // memory (per browser; safe when storage is blocked)
  const al = k => { try{ return JSON.parse(localStorage.getItem(k) || 'null'); }catch(_){ return null; } };
  const koy = (k, v) => { try{ localStorage.setItem(k, JSON.stringify(v)); }catch(_){} };
  let oturumBilgi = 0;
  function sec(adaylar, simdi){  // pick the one warning allowed now; adaylar = [[no, n]]
    const hafiza = al('rota-uyari') || {}, t = simdi || Date.now(), uygun = [];
    for(const [no, n] of adaylar){ const d = DURUMLAR[no]; if(!d) continue; const h = hafiza[no] || {};
      let seviye = d.seviye; if(seviye !== 'dur' && (h.dogru || 0) >= 3) seviye = 'bilgi';   // learned
      if(seviye !== 'dur'){ if(h.kapali) continue; if(h.son && t - h.son < 864e5) continue; if(seviye === 'bilgi' && h.anladim && t - h.anladim < 30*864e5) continue;
        if(seviye === 'bilgi' && oturumBilgi >= 3) continue; }
      uygun.push({...d, no, n, seviye}); }
    uygun.sort((a,b) => SEVIYE[b.seviye] - SEVIYE[a.seviye]);
    return uygun[0] || null;
  }
  function isle(no, ne, simdi){  // ne: 'gosterildi' | 'dogru' | 'yine' | 'anladim' | 'kapat'
    const hafiza = al('rota-uyari') || {}, h = hafiza[no] = hafiza[no] || {}, t = simdi || Date.now();
    if(ne === 'gosterildi'){ h.son = t; h.goster = (h.goster||0) + 1; if((DURUMLAR[no]||{}).seviye === 'bilgi') oturumBilgi++; }
    if(ne === 'dogru') h.dogru = (h.dogru||0) + 1;
    if(ne === 'yine') h.yine = (h.yine||0) + 1;
    if(ne === 'anladim') h.anladim = t;
    if(ne === 'kapat' && (DURUMLAR[no]||{}).seviye !== 'dur') h.kapali = true;
    koy('rota-uyari', hafiza);
    return {sorKapat: (DURUMLAR[no]||{}).seviye !== 'dur' && h.yine === 3 && !h.soruldu && (h.soruldu = true, koy('rota-uyari', hafiza), true)};
  }
  const metni = (u, dil) => String(dil === 'en' ? u.en : u.tr).replace('{n}', u.n ?? '');
  kok.hafifUyari = {DURUMLAR, metinTetik, durumTetik, sec, isle, metni, sifirla: () => { oturumBilgi = 0; }};
})(typeof window !== 'undefined' ? window : globalThis);
